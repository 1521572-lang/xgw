"""Удаление XGW: `sudo xgw uninstall` (раздел 6.9).

Возвращает систему в исходное состояние по журналу установки: службы, таблицы
nftables и правила маршрутизации, dnsmasq, профили NetworkManager, sysctl, сон,
правила ufw, панель по tailnet (Tailscale Serve), если её включил XGW. Каждый шаг
выполняется независимо от остальных: сбой одного не мешает вернуть остальное, а журнал
при сбое остаётся — удаление можно повторить.
"""

from __future__ import annotations

import contextlib
import shutil
from collections.abc import Callable
from pathlib import Path

from . import cores, log, managed, tray, usage
from . import tailscale as ts
from .config import Config
from .install import DAEMON_STOP_WAIT, FP_UNIT, SINGBOX_USER, UNIT_FILES, XRAY_USER, Journal
from .net import cmd, dnsmasq, nm, sleep, sysctl, ufw
from .net.capture import Capture
from .paths import Paths
from .watch.panel_status_runtime import USER as PANEL_READ_USER

# Что остаётся в журнале после отката неудачной установки: это установка не
# откатывает, а при повторном запуске должна помнить, что было до неё.
_KEPT_AFTER_ROLLBACK = (
    "packages", "user_created", "singbox_user_created", "fp_users_created", "dnsmasq",
    "panel_read_user_created",
)


class Uninstaller:
    def __init__(
        self,
        cfg: Config | None,
        paths: Paths,
        *,
        runner: cmd.Runner = cmd.run,
        out: Callable[[str], None] = print,
        proc_sys: Path = sysctl.PROC_SYS,
        logger=None,
        which: Callable[[str], str | None] = shutil.which,
    ) -> None:
        self.paths = paths
        self.runner = runner
        self.which = which
        self.out = out
        self.proc_sys = proc_sys
        self.log = logger or log.get_logger("uninstall")
        self.journal = Journal(paths.journal_file)
        self.cfg = cfg if cfg is not None else self._fallback_config()
        self.failed: list[str] = []

    def _fallback_config(self) -> Config:
        """config.toml не читается — метки и таблица берутся из журнала установки."""
        cfg = Config()
        saved = self.journal.get("capture") or {}
        for name in ("mark_proxy", "route_table", "tun_route_table"):
            if isinstance(saved.get(name), int):
                setattr(cfg.capture, name, saved[name])
        if isinstance(saved.get("tun_name"), str) and saved["tun_name"]:
            cfg.capture.tun_name = saved["tun_name"]
        return cfg

    def run(self, *, keep_files: bool = False, purge: bool = False) -> int:
        """keep_files — откат неудачной установки: код, конфиг и состояние остаются."""
        steps: list[tuple[str, Callable[[], str | None]]] = [
            ("службы", self._stop_units),
            ("правила сети", self._rules),
            ("dnsmasq", self._dnsmasq),
            ("NetworkManager", self._nm),
            ("sysctl", self._sysctl),
            ("сон", self._sleep),
            ("ufw", self._ufw),
            ("файлы служб", self._unit_files),
            ("ярлык панели", self._launcher),
            ("значок в трее", self._tray),
        ]
        if not keep_files:
            # Откат неудачной переустановки панель по tailnet не снимает: она нужна дальше.
            steps.append(("Tailscale Serve", self._tailscale))
            steps.append(("пользователь", self._user))
        for name, step in steps:
            try:
                done = step()
            except Exception as exc:  # шаги независимы: сбой одного не мешает остальным
                self.failed.append(name)
                self.log.error("удаление, шаг «%s»: %s", name, exc)
                self.out(f"  ✗ {name}: {exc}")
                continue
            if done:
                self.out(f"  ✓ {done}")
        if keep_files:
            self._trim_journal()
        elif not self.failed:
            try:
                self._files(purge)
            except OSError as exc:
                self.log.error("удаление файлов XGW: %s", exc)
                option = " --purge" if purge else ""
                self.out(f"  ✗ файлы XGW, {exc}")
                self.out(
                    f"Исправьте причину и повторите sudo xgw uninstall{option}. "
                    "Если установленная команда недоступна, используйте ту же версию XGW "
                    "из сохранённой копии."
                )
                return 1
        return self._report(keep_files, purge)

    def _warn(self, warnings: list[str]) -> None:
        for warning in warnings:
            self.out(f"  ! {warning}")

    # --- шаги -------------------------------------------------------------------

    def _stop_units(self) -> str | None:
        present = [unit for unit in UNIT_FILES if (self.paths.systemd_dir / unit).exists()]
        if not present:
            return None
        # Демон первым: иначе он успел бы вернуть правила и перезапустить Xray.
        for unit in reversed(UNIT_FILES):
            if unit == FP_UNIT:
                # Шаблон: останавливаются запущенные поколения бесплатного пула.
                self.runner(["systemctl", "stop", "xgw-fp@*.service"], timeout=60.0,
                            check=False)
                continue
            if unit == cores.BOOT_UNIT:
                if (self.paths.systemd_dir / unit).exists():
                    self.runner(
                        ["systemctl", "stop", *(cores.boot_unit(core) for core in cores.CORES)],
                        timeout=60.0, check=False,
                    )
                continue
            if (self.paths.systemd_dir / unit).exists():
                self.runner(
                    ["systemctl", "disable", "--now", unit], timeout=DAEMON_STOP_WAIT, check=False
                )
        return "службы " + ", ".join(
            unit.removesuffix(".service") for unit in reversed(present)) + " остановлены"

    def _rules(self) -> str | None:
        Capture(
            self.cfg, self.paths, runner=self.runner, logger=self.log, proc_sys=self.proc_sys
        ).down(remove_tun=True)
        # Таблицу учёта трафика (usage.py) ставит демон, а не перехват: её — отдельно.
        with contextlib.suppress(cmd.CommandError):
            usage.remove(self.runner)
        return "таблицы nftables, ip rule, маршрут и интерфейс TUN убраны"

    def _dnsmasq(self) -> str | None:
        """Конфиг своей службы DHCP; у установки до 0.1.4 — ещё и файл в /etc/dnsmasq.d и
        штатная служба dnsmasq.service, которую она настраивала."""
        conf = dnsmasq.conf_path(self.paths)
        record = self.journal.get("dnsmasq")
        legacy = dnsmasq.legacy_conf_path(self.paths).exists()
        if not conf.exists() and record is None and not legacy:
            return None
        conf.unlink(missing_ok=True)
        if record is None and not legacy:
            return f"{conf} удалён"
        return dnsmasq.restore_system(self.paths, record, self.runner)

    def _nm(self) -> str | None:
        lan_record = self.journal.get("nm_lan")
        wan_record = self.journal.get("nm_wan")
        if wan_record and wan_record.get("sysctl"):
            wan_record = None  # профиль WAN не менялся; IPv6 на WAN вернёт шаг sysctl
        if not lan_record and not wan_record:
            return None
        manager = nm.Nm(self.runner)
        if not manager.running():
            raise cmd.CommandError(
                "NetworkManager не запущен — профили не возвращены; запустите его и "
                "повторите удаление"
            )
        done: list[str] = []
        if lan_record:
            self._warn(nm.restore_lan(manager, lan_record))
            done.append(f"профиль {nm.PROFILE} удалён, прежние профили возвращены")
        if wan_record:
            self._warn(nm.restore_wan(manager, wan_record))
            done.append(f"IPv6 в профиле WAN — снова {wan_record.get('ipv6_method', 'auto')}")
        return "; ".join(done)

    def _sysctl(self) -> str | None:
        previous = self.journal.get("sysctl")
        if previous is None and not self.paths.sysctl_file.exists():
            return None
        sysctl.restore(previous or {}, self.paths, self.proc_sys)
        wan = self.journal.get("nm_wan") or {}
        if wan.get("sysctl"):
            return f"sysctl возвращён, IPv6 на {wan.get('device', 'WAN')} — как до установки"
        return "sysctl возвращён"

    def _sleep(self) -> str | None:
        targets = self.journal.get("sleep") or []
        if not targets:
            return None
        sleep.unmask(list(targets), self.runner)
        return "сон размаскирован"

    def _ufw(self) -> str | None:
        rules = self.journal.get("ufw") or []
        before = bool(self.journal.get("ufw_before"))
        if not rules and not before:
            return None
        self._warn(ufw.remove([list(rule) for rule in rules], self.runner))
        if before:
            ufw.remove_tproxy_rule(ufw.before_rules(self.paths.root), self.runner)
        return "правила ufw убраны"

    def _unit_files(self) -> str | None:
        removed = False
        for unit in UNIT_FILES:
            path = self.paths.systemd_dir / unit
            if path.exists():
                path.unlink()
                removed = True
        if not removed:
            return None
        self.runner(["systemctl", "daemon-reload"], timeout=60.0, check=False)
        return "файлы служб удалены"

    def _launcher(self) -> str | None:
        path = self.paths.desktop_file
        if not path.exists():
            return None
        path.unlink()
        if self.journal.get("launcher_dir"):
            with contextlib.suppress(OSError):
                path.parent.rmdir()  # только пустой: чужие ярлыки не трогаются
        return "ярлык панели удалён"

    def _tray(self) -> str | None:
        """Значок в трее (ТЗ R9): автозапуск, файл человека, токен; запущенный значок
        закрывается (его сторож увидит, что XGW больше нет, и закончит)."""
        done = False
        autostart = self.paths.root / tray.AUTOSTART
        if autostart.exists():
            autostart.unlink()
            done = True
            if self.journal.get("tray_autostart_dir"):
                with contextlib.suppress(OSError):
                    autostart.parent.rmdir()
        user_file = self.journal.get("tray_user_file")
        if user_file:
            with contextlib.suppress(FileNotFoundError):
                Path(user_file).unlink()
                done = True
        tray.token_file(self.paths).unlink(missing_ok=True)
        self.runner(["pkill", "-f", f"{self.paths.launcher} tray"], timeout=10.0, check=False)
        return "значок в трее убран" if done else None

    def _tailscale(self) -> str | None:
        """Serve панели по tailnet и Funnel для приложения на телефоне, если их включил XGW
        (флаги в panel.json). Сам tailscaled, вход в tailnet и Tailscale SSH XGW не ставил —
        они остаются как есть."""
        path = managed.path_for(self.paths.config_file)
        data, _error = managed.load(path)
        flags = data["tailscale"]
        steps = [
            (kind, off, setter, what) for kind, off, setter, what in (
                ("serve", ts.serve_off, managed.set_tailscale_serve,
                 f"панель по tailnet (Tailscale Serve, порт {ts.SERVE_PORT})"),
                ("funnel", ts.funnel_off, managed.set_tailscale_funnel,
                 f"адрес для приложения на телефоне (Tailscale Funnel, порт {ts.FUNNEL_PORT})"),
            ) if flags[kind]
        ]
        if not steps:
            return None
        if self.which("tailscale") is None:
            return "Tailscale не установлен — снимать Serve и Funnel нечего"
        done = []
        for kind, off, setter, what in steps:
            try:
                off(self.runner)
            except cmd.CommandError as exc:
                port = ts.SERVE_PORT if kind == "serve" else ts.FUNNEL_PORT
                raise RuntimeError(
                    f"{what}: не снят ({exc}); снимите сами: sudo tailscale {kind} "
                    f"--https={port} off") from exc
            with contextlib.suppress(managed.ManagedError, OSError):
                setter(path, "")
            done.append(what)
        return "; ".join(done) + " — сняты; tailscaled, вход в tailnet и SSH не тронуты"

    def _user(self) -> str | None:
        removed = [str(name) for name in self.journal.get("fp_users_created") or []]
        for name in removed:
            self.runner(["userdel", name], timeout=30.0, check=False)
        if self.journal.get("singbox_user_created"):
            if self.runner(["getent", "passwd", SINGBOX_USER], check=False).strip():
                self.runner(["userdel", SINGBOX_USER], timeout=30.0)
            self.journal.discard("singbox_user_created")
            removed.append(SINGBOX_USER)
        if self.journal.get("panel_read_user_created"):
            if self.runner(["getent", "passwd", PANEL_READ_USER], check=False).strip():
                self.runner(["userdel", PANEL_READ_USER], timeout=30.0)
            self.journal.discard("panel_read_user_created")
            removed.append(PANEL_READ_USER)
        if self.journal.get("user_created"):
            if self.runner(["getent", "passwd", XRAY_USER], check=False).strip():
                self.runner(["userdel", XRAY_USER], timeout=30.0)
            self.journal.discard("user_created")
            removed.append(XRAY_USER)
        if not removed:
            return None
        return ("пользователи " if len(removed) > 1 else "пользователь ") + ", ".join(removed) \
            + " удален" + ("ы" if len(removed) > 1 else "")

    # --- файлы и итог -----------------------------------------------------------

    def _trim_journal(self) -> None:
        kept = {key: self.journal.data[key] for key in _KEPT_AFTER_ROLLBACK if key in self.journal}
        self.journal.data = kept
        with contextlib.suppress(OSError):
            self.journal.save()

    def _files(self, purge: bool) -> None:
        """При отказе оставить код и команду для повтора, пока их удаление не началось."""
        panel_lock = managed.lock_path(managed.path_for(self.paths.config_file))
        targets = [
            (panel_lock, False),
            (self.paths.run, True),
            (self.paths.panel_ipc_dir, True),
            (self.paths.xray_config_dir, True),
            (self.paths.singbox_config_dir, True),
        ]
        if purge:
            targets.append((self.paths.etc, True))
        # В var хранится журнал установки, нужный для повтора после ошибки.
        targets.extend([
            (self.paths.opt, True),
            (self.paths.launcher, False),
            (self.paths.var, True),
        ])
        for target, is_directory in targets:
            try:
                if is_directory:
                    shutil.rmtree(target)
                else:
                    target.unlink(missing_ok=True)
            except OSError as exc:
                if isinstance(exc, FileNotFoundError) and exc.filename in (target, str(target)):
                    continue
                raise OSError(f"{target}: {exc}") from exc
        self.out("  ✓ файлы XGW удалены")

    def _report(self, keep_files: bool, purge: bool) -> int:
        packages = self.journal.get("packages") or []
        if self.failed:
            self.out(
                "Не всё удалось вернуть: " + ", ".join(self.failed) + ". Журнал установки "
                f"сохранён ({self.paths.journal_file}) — исправьте причину и повторите "
                "sudo xgw uninstall."
            )
            return 1
        if keep_files:
            self.out("Сеть возвращена в состояние до установки.")
            return 0
        self.out("XGW удалён, сеть возвращена в состояние до установки.")
        if not purge and self.paths.config_file.exists():
            self.out(
                f"Конфиг оставлен: {self.paths.config_file} (в нём ваша подписка); подписки, "
                "добавленные в панели, — в panel.json рядом. Убрать и их: --purge."
            )
        if packages:
            self.out(
                f"Пакеты, поставленные при установке, оставлены: {', '.join(packages)} "
                f"(убрать: sudo apt remove {' '.join(packages)})."
            )
        return 0
