"""Применение нового конфига Xray без разрыва соединений (раздел 6.7).

Xray не умеет перечитывать конфиг, поэтому:
- изменились только outbounds / probe-inbounds / routing → API:
  adi/ado → adrules → rmo/rmi, соединения не рвутся;
- изменились dns / burstObservatory / policy / api / основные inbounds →
  полный перезапуск: сразу в состояниях ALL_DEAD и XRAY_DOWN (urgent),
  иначе в restart_window или по force_now (xgw apply --now);
  изменение inbound'а перехвата (tproxy-in, tproxy-in6, tun-in,
  на который указывает системный прокси) — всегда сразу: пока Xray не перезапущен с
  ним, правила вели бы трафик в никуда (см. net/capture.py);
- ошибка любого вызова API → полный перезапуск с новым конфигом по тем же
  правилам; незавершённое применение оставляет метку неопределённого состояния,
  до подтверждённого восстановления через API больше ничего не применяется;
- Xray не поднялся за 15 с после перезапуска → откат на last-good.

Все операции — под файловой блокировкой; файлы пишутся атомарно.
"""

from __future__ import annotations

import contextlib
import datetime
import hashlib
import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from .. import log
from ..generator.builder import BALANCER_TAG, excluded_tags
from ..generator.diff import apply_plan, diff_configs
from ..generator.validate import find_xray, validate_config
from ..net import cmd, tun
from ..net.capture import capture_inbounds
from ..paths import (
    Paths,
    atomic_write_bytes,
    atomic_write_json,
    atomic_write_text,
    cleanup_apply_temps,
    file_lock,
)
from ..xraycore import metrics
from ..xraycore.api import ApiClient, ApiError
from ..xraycore.service import XrayService, XrayServiceError

RESTART_WAIT_SECONDS = 15.0
Validator = Callable[[dict], "tuple[bool | None, str]"]
# A short digest survives journal token masking and identifies the bytes just written.
WRITE_FINGERPRINT_LENGTH = 20


class ApplySource(StrEnum):
    APPLY = "apply"
    API_ONLY = "api_only"
    DAEMON_REBUILD = "daemon_rebuild"
    DAEMON_PENDING = "daemon_pending"
    ZAPRET2_ROUTE = "zapret2_route"
    YOUTUBE_ROUTE = "youtube_route"
    SINGBOX_GENERATION = "singbox_generation"
    API_RECOVERY = "api_recovery"
    RECONCILE_WINDOW = "reconcile_window"
    WATCHDOG = "watchdog"


@dataclass
class ApplyOutcome:
    # api | restart | restart_deferred | unchanged | rejected | rollback | failed
    mode: str
    ops: list[str] = field(default_factory=list)
    detail: str = ""


def in_restart_window(window: str, now: datetime.time) -> bool:
    """«04:00-05:00» — окно планового перезапуска (учитывает переход через полночь).

    Формат проверяет config._validate; сюда битое окно попасть не должно, а если
    попало — перезапуск не откладываем навсегда.
    """
    try:
        start_s, end_s = window.split("-")
        start = datetime.time.fromisoformat(start_s.strip())
        end = datetime.time.fromisoformat(end_s.strip())
    except ValueError:
        return True
    if start <= end:
        return start <= now <= end
    return now >= start or now <= end  # окно через полночь


class Applier:
    def __init__(
        self,
        cfg,
        paths: Paths,
        api: ApiClient,
        service: XrayService,
        *,
        xray_bin: Path | None = None,
        validator: Validator | None = None,
        logger=None,
        now_fn=lambda: datetime.datetime.now().time(),
        wait_seconds: float = RESTART_WAIT_SECONDS,
        runner: cmd.Runner = cmd.run,
    ) -> None:
        self.runner = runner
        self.cfg = cfg
        self.paths = paths
        self.api = api
        self.service = service
        if validator is None:
            binary = xray_bin if xray_bin is not None else find_xray(None, paths)
            validator = lambda config: validate_config(config, binary)  # noqa: E731
        self.validator = validator
        self.log = logger or log.get_logger("apply")
        self.now_fn = now_fn
        self.wait_seconds = wait_seconds

    @contextlib.contextmanager
    def _lock(self):
        with file_lock(self.paths.lock_file):
            cleanup_apply_temps(self.paths)
            yield

    def apply(
        self, new_config: dict, *, urgent: bool = False, force_now: bool = False,
        source: ApplySource = ApplySource.APPLY,
    ) -> ApplyOutcome:
        ok, output = self.validator(new_config)
        if not ok:
            # Без проверки xray run -test конфиг не применяется: Xray продолжает
            # работать на последнем рабочем.
            return ApplyOutcome("rejected", detail=output)
        with self._lock():
            return self._apply_locked(new_config, restart_now=urgent or force_now, source=source)

    def apply_api_only(
        self, new_config: dict, *, base: dict, source: ApplySource = ApplySource.API_ONLY,
    ) -> ApplyOutcome:
        """Только через API (п. 350): Xray не перезапускается ни при каком исходе, вместо этого —
        rejected. base — конфиг, из которого собран new_config: другой на диске — тоже rejected."""
        ok, output = self.validator(new_config)
        if not ok:
            return ApplyOutcome("rejected", detail=output)
        with self._lock():
            if self._read_current() != base:
                return ApplyOutcome("rejected", detail="конфиг изменился во время проверки")
            return self._apply_locked(new_config, restart_now=False, api_only=True, source=source)

    def apply_deferred_hosts(self) -> ApplyOutcome:
        """Перечитать текущий конфиг в окне, сохранив изменения последующих вызовов API."""
        if not in_restart_window(self.cfg.apply.restart_window, self.now_fn()):
            return ApplyOutcome("unchanged")
        current = self._read_current()
        if current is None:
            return ApplyOutcome("rejected", detail="текущий конфиг недоступен")
        ok, output = self.validator(current)
        if not ok:
            return ApplyOutcome("rejected", detail=output)
        with self._lock():
            if (not self.paths.dns_hosts_pending_file.exists()
                    or self.paths.pending_config_file.exists()
                    or self.paths.api_dirty_file.exists()
                    or self._read_current() != current):
                return ApplyOutcome("unchanged")
            # Проверка конфига и ожидание блокировки могут занять остаток окна.
            if not in_restart_window(self.cfg.apply.restart_window, self.now_fn()):
                return ApplyOutcome("unchanged")
            return self._restart(current, current=current, reason="dns.hosts",
                                 source=ApplySource.DAEMON_PENDING)

    def retire_routes(self, new_config: dict, *, base: dict) -> ApplyOutcome:
        """A revoked route must not wait for a scheduled restart or overwrite a newer config."""
        ok, output = self.validator(new_config)
        if not ok:
            return ApplyOutcome("rejected", detail=output)
        with self._lock():
            if self._read_current() != base:
                return ApplyOutcome("rejected", detail="конфиг уже изменился")
            outcome = self._apply_locked(new_config, restart_now=False, api_only=True,
                                         source=ApplySource.API_ONLY)
            if outcome.mode != "rejected":
                return outcome
            return self._apply_locked(new_config, restart_now=True,
                                      source=ApplySource.DAEMON_REBUILD)

    def recover_current(self, new_config: dict, *, base: dict) -> ApplyOutcome:
        """Replace uncertain live API state with a validated on-disk configuration."""
        ok, output = self.validator(new_config)
        if not ok:
            return ApplyOutcome("rejected", detail=output)
        with self._lock():
            if self._read_current() != base or not self.paths.api_dirty_file.exists():
                return ApplyOutcome("rejected", detail="поколение изменилось до восстановления")
            return self._restart(new_config, current=base,
                                 reason="восстановление маршрутов после отказа API",
                                 source=ApplySource.API_RECOVERY)

    def rollback(self, reason: str) -> ApplyOutcome:
        """Откат на last-good по решению watchdog: Xray не поднимается с текущим
        конфигом. Если last-good нет или он совпадает с текущим — откатывать нечего."""
        with self._lock():
            try:
                good = json.loads(self.paths.last_good_file.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return ApplyOutcome("unchanged", detail="last-good отсутствует")
            if good == self._read_current():
                return ApplyOutcome("unchanged", detail="last-good совпадает с текущим конфигом")
            return self._rollback(reason=reason, source=ApplySource.WATCHDOG)

    # --- внутреннее ------------------------------------------------------------

    def _apply_locked(
        self, new_config: dict, *, restart_now: bool, api_only: bool = False,
        source: ApplySource = ApplySource.APPLY,
    ) -> ApplyOutcome:
        current = self._read_current()
        dirty = self.paths.api_dirty_file.exists()
        if api_only:
            if current is None or dirty:
                return ApplyOutcome("rejected", detail="API не готово к смене поколения")
            diff = diff_configs(current, new_config)
            if diff.restart_reasons or diff.plan is None:
                return ApplyOutcome(
                    "rejected", detail="смена поколения потребовала бы restart Xray")
            if current == new_config:
                return ApplyOutcome("unchanged")
            self._mark_dirty()  # также crash между первым API-вызовом и promote
            try:
                ops = apply_plan(self.api, diff.plan)
            except ApiError:
                # Восстановить только затронутые API-объекты. Не перезапускать Xray ради G1.
                try:
                    self._restore_api(current, diff.plan)
                except ApiError:
                    return ApplyOutcome(
                        "failed", detail="исход API неизвестен; оба поколения сохранены")
                self._clear_dirty()
                return ApplyOutcome("rejected", detail="ошибка API; прежние мосты восстановлены")
            self._promote_api(new_config, source, hosts_changed=bool(diff.deferred))
            return ApplyOutcome("api", ops=ops)
        if current is None:
            return self._restart(new_config, current=current, reason="первый запуск", source=source)
        if current == new_config and not dirty:
            self._clear_pending()
            return ApplyOutcome("unchanged")

        diff = diff_configs(current, new_config)
        reasons = list(diff.restart_reasons)
        if dirty:
            reasons.append("состояние Xray не подтверждено после применения")

        if capture_inbounds(current) != capture_inbounds(new_config):
            # Inbound перехвата появился, исчез или изменился: откладывать нельзя.
            # Правила сети следуют новым настройкам, и если ядро останется на старом
            # конфиге, перехваченный трафик уйдёт на порт или в интерфейс, которых у
            # него нет.
            if "изменение inbound перехвата" not in reasons:
                reasons.append("изменение inbound перехвата")
            restart_now = True

        if not reasons and diff.plan is not None:
            self._mark_dirty()
            try:
                ops = apply_plan(self.api, diff.plan)
            except ApiError as exc:
                self.log.error("ошибка API (%s) — нужен полный перезапуск", exc)
                reasons.append("ошибка API")
            else:
                self._promote_api(new_config, source, hosts_changed=bool(diff.deferred))
                return ApplyOutcome("api", ops=ops + diff.deferred)

        if restart_now:
            return self._restart(new_config, current=current,
                                 reason="срочное применение: " + ", ".join(reasons),
                                 source=source)
        if in_restart_window(self.cfg.apply.restart_window, self.now_fn()):
            return self._restart(new_config, current=current,
                                 reason="окно перезапуска: " + ", ".join(reasons),
                                 source=source)
        atomic_write_json(self.paths.pending_config_file, new_config)
        return ApplyOutcome(
            "restart_deferred",
            ops=reasons,
            detail="ожидание окна " + self.cfg.apply.restart_window,
        )

    def _restore_api(self, current, plan):
        incomplete = False
        for kind in ("outbound", "inbound"):
            before = {entry["tag"]: entry for entry in current.get(kind + "s", [])}
            touched = {entry["tag"] for entry in getattr(plan, "add_" + kind + "s")}
            touched.update(entry["tag"] for entry in getattr(plan, "replace_" + kind + "s"))
            touched.update(getattr(plan, "remove_" + kind + "_tags"))
            for tag in sorted(touched):
                try:
                    try:
                        getattr(self.api, "remove_" + kind)(tag)
                    except ApiError:
                        # An error can mean the operation ran but the reply was lost.
                        if tag in self.api.handler_tags(kind):
                            raise
                    if tag in before:
                        getattr(self.api, "add_" + kind + "s")([before[tag]])
                except ApiError:
                    # Continue restoring the other handlers and the previous routing.
                    incomplete = True
        if plan.routing is not None:
            self.api.replace_routing(current.get("routing", {}))
        if incomplete:
            raise ApiError("откат обработчиков Xray не подтверждён")

    def _restart(
        self, config: dict, *, current: dict | None, reason: str, source: ApplySource,
    ) -> ApplyOutcome:
        self._mark_dirty()
        if config == current:
            # Reapplying the on-disk config must preserve its rollback target.
            self._clear_pending()
        else:
            self._promote(config, source=source, method="restart")
        error = self._restart_and_wait()
        if error is None:
            return ApplyOutcome("restart", ops=[f"restart ({reason})"])
        return self._rollback(reason=error, source=source)

    def _prepare_tun(self) -> None:
        """Конфиг с inbound `tun`: интерфейс должен появиться раньше Xray и быть
        постоянным (создан XGW). Созданный самим Xray, он исчезает вместе с ним, а с ним
        и маршрут в него: после перезапуска Xray трафик машины шёл бы в чёрную дыру,
        пока демон не вернёт маршрут."""
        config = self._read_current()
        name = tun.inbound_name(config) if config else None
        if name is None:
            return
        try:
            tun.ensure(name, self.runner)
        except (cmd.CommandError, OSError) as exc:
            self.log.warning(
                "TUN-интерфейс %s не подготовлен (Xray создаст свой, не постоянный): %s", name, exc
            )

    def _restart_and_wait(self) -> str | None:
        """Ждёт API Xray и, если настроен Unix-сокет метрик, его ответ."""
        current = self._read_current() or {}
        endpoint = None
        if metrics.socket_listen(current) is not None:
            try:
                endpoint = metrics.applied_endpoint(current, self.paths.xray_metrics_socket)
            except ValueError as exc:
                return str(exc)
        self._prepare_tun()
        try:
            self.service.restart()
        except XrayServiceError as exc:
            return f"перезапуск не удался: {exc}"
        deadline = time.monotonic() + self.wait_seconds
        while True:
            try:
                # Балансировщик называем явно: без тега `xray api bi` отвечает ошибкой.
                self.api.balancer_info(BALANCER_TAG)
            except ApiError:
                try:
                    # Standalone-маршрутизация собирается без балансировщика (builder
                    # заменяет routing целиком): живость ядра подтверждается любым
                    # ответом API (список outbound-ов), а не наличие `auto`.
                    self.api.list_outbounds()
                except ApiError:
                    if time.monotonic() >= deadline:
                        return f"Xray не поднялся за {self.wait_seconds:.0f} с"
                    time.sleep(0.5)
                    continue
            if endpoint is not None:
                try:
                    remaining = deadline - time.monotonic()
                    metrics.fetch_metrics(endpoint, timeout=max(0.01, min(1.0, remaining)))
                except (OSError, RuntimeError, ValueError):
                    if time.monotonic() >= deadline:
                        return f"сокет метрик Xray не ответил за {self.wait_seconds:.0f} с"
                    time.sleep(0.5)
                    continue
            self.paths.dns_hosts_pending_file.unlink(missing_ok=True)
            self._clear_dirty()
            return None

    def _rollback(self, *, reason: str, source: ApplySource) -> ApplyOutcome:
        last_good = self.paths.last_good_file
        try:
            good_data = last_good.read_bytes()
            good = json.loads(good_data.decode("utf-8"))
        except (OSError, ValueError) as exc:
            self.log.error("%s; откат невозможен: last-good не читается (%s)", reason, exc)
            return ApplyOutcome("failed", detail=f"{reason}; last-good отсутствует или бит")
        if self.cfg.managed.mobile_lists is not True:
            from .. import engine

            rows, complete = engine.load_inventory_snapshot(self.paths)
            blocked = engine.excluded_inventory_ids(rows)
            if excluded_tags(good, blocked, {},
                             all_subscription_routes=engine.mobile_only_inventory(rows, complete)):
                return ApplyOutcome("failed", detail="last-good содержит отключённую группу "
                                                     "«Мобильный интернет»")
        self._mark_dirty()
        self._write_current(good_data, source=source, method="rollback")
        error = self._restart_and_wait()
        if error is not None:
            self.log.error("%s; откат на last-good не помог: %s", reason, error)
            return ApplyOutcome("failed", detail=f"{reason}; после отката: {error}")
        return ApplyOutcome("rollback", detail=reason)

    def _read_current(self) -> dict | None:
        path = self.paths.xray_config_file
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, json.JSONDecodeError) as exc:
            self.log.error("текущий конфиг не читается (%s) — применяю как первый запуск", exc)
            return None
        return loaded if isinstance(loaded, dict) else None

    def _promote_api(self, config: dict, source: ApplySource, *, hosts_changed: bool) -> None:
        self._promote(config, source=source, method="api")
        # Последующие изменения routing не должны потерять отложенные привязки.
        if hosts_changed:
            atomic_write_text(self.paths.dns_hosts_pending_file, "1\n", mode=0o644)
        self._clear_dirty()

    def _promote(self, new_config: dict, *, source: ApplySource, method: str) -> None:
        """Новый конфиг становится текущим, предыдущий — last-good.

        Текущий копируется, а не переносится: между двумя записями конфиг Xray
        не должен пропадать с диска (служба может перезапуститься в любой момент).
        """
        path = self.paths.xray_config_file
        with contextlib.suppress(FileNotFoundError):
            atomic_write_bytes(self.paths.last_good_file, path.read_bytes())
        text = json.dumps(new_config, ensure_ascii=False, indent=2) + "\n"
        self._write_current(text.encode("utf-8"), source=source, method=method)
        self._clear_pending()

    def _write_current(self, data: bytes | str, *, source: ApplySource, method: str) -> None:
        raw = data.encode("utf-8") if isinstance(data, str) else data
        atomic_write_bytes(self.paths.xray_config_file, raw)
        fingerprint = hashlib.sha256(raw).hexdigest()[:WRITE_FINGERPRINT_LENGTH]
        self.log.info("xray_config_write source=%s method=%s fingerprint=%s mono_ns=%d",
                      source.value, method, fingerprint, time.monotonic_ns())

    def _clear_pending(self) -> None:
        self.paths.pending_config_file.unlink(missing_ok=True)

    def _mark_dirty(self) -> None:
        atomic_write_text(self.paths.api_dirty_file, "1\n", mode=0o644)

    def _clear_dirty(self) -> None:
        self.paths.api_dirty_file.unlink(missing_ok=True)
