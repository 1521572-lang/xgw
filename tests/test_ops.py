"""Обслуживание: `xgw logs --export`, `xgw update-xray`, конфиг DHCP и команды CLI этапа 4."""

import io
import json
import logging
import os
import sqlite3
import subprocess
import tarfile
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import fakexray
import links
import pytest
from fakesys import FakeSystem

from xgw import actions, cli, config, engine, logs, managed
from xgw.cli import _sync_panel as REAL_SYNC_PANEL
from xgw.cli import main
from xgw.net import cmd, dnsmasq, lan
from xgw.paths import Paths
from xgw.store import Store
from xgw.xraycore import binary, update
from xgw.xraycore.api import ApiError

REPO = Path(__file__).resolve().parents[1]
UUID = "11111111-2222-3333-4455-666666666661"
BOT_TOKEN = "123456789:AAFakeFakeFakeFakeFakeFakeFakeFakeFake"
SUB_URL = "https://panel.example.com/sub/s3cr3t-subscription-token"
SHORT_PASSWORD = "pa55"


class FakeDaemonLifecycle:
    def prepare_desync_reload(self, cfg) -> bool:
        return True

    def close_desync(self) -> None:
        pass


# --- экспорт логов ------------------------------------------------------------------


def _members(path: Path) -> dict[str, str]:
    with tarfile.open(path, mode="r:gz") as archive:
        return {
            member.name: archive.extractfile(member).read().decode("utf-8")
            for member in archive.getmembers()
        }


def test_log_export_contains_no_secrets(tmp_path):
    paths = Paths(root=tmp_path / "root")
    paths.ensure()
    cfg = config.Config()
    cfg.subscriptions = [config.Subscription(url=SUB_URL, headers={"x-hwid": "hw-1d-77"})]
    cfg.status.token = "page-token-12345"
    # Токен бота Telegram — строка из config.toml прежних версий: в экспорт он не попадает.
    config_text = (
        f'[[subscriptions]]\nurl = "{SUB_URL}"\nheaders = {{ "x-hwid" = "hw-1d-77" }}\n'
        f'[manual]\nlinks = ["{links.FULL_LINKS[0]}"]\n'
        f'[notify]\ntelegram_bot_token = "{BOT_TOKEN}"\n[status]\ntoken = "page-token-12345"\n'
    )
    paths.config_file.write_text(config_text, encoding="utf-8")
    applied = {"outbounds": [
        {"tag": "proxy-nl-1", "protocol": "vless", "settings": {"vnext": [
            {"address": "nl.example.com", "port": 443, "users": [{"id": UUID}]}]}},
        {"tag": "proxy-ss-2", "protocol": "shadowsocks", "settings": {"servers": [
            {"address": "203.0.113.9", "port": 8388, "password": SHORT_PASSWORD}]}},
    ]}
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    paths.status_file.write_text('{"state": "HEALTHY"}', encoding="utf-8")
    paths.panel_token_file.write_text("pnl-tkn-9\n", encoding="ascii")
    store = Store(paths.db_file)
    store.add_event("apply", f"подписка {SUB_URL}")
    store.close()

    def runner(argv, **_kwargs):
        if argv[0] == "journalctl":
            return (
                f"xgw.daemon: узел {UUID} пароль {SHORT_PASSWORD} заголовок hw-1d-77\n"
                f"xray: {links.FULL_LINKS[0]}\nxgw: бот {BOT_TOKEN}, страница page-token-12345\n"
                "sudo: COMMAND=xgw panel, ссылка http://127.0.0.1:8781/?token=pnl-tkn-9\n"
            )
        return f"вывод {' '.join(argv)}\n"

    out_path = tmp_path / "logs.tar.gz"
    names = logs.export(cfg, paths, out_path, runner=runner,
                        diag_text=lambda: f"OK  Конфиг: {SUB_URL}")
    assert names == ["config.toml", "diag.txt", "journal.txt", "network.txt", "state.json",
                     "status.json", "versions.txt", "xray-config.json"]
    members = _members(out_path)
    whole = "\n".join(members.values())
    for secret in (UUID, SHORT_PASSWORD, "hw-1d-77", BOT_TOKEN, "page-token-12345",
                   "s3cr3t-subscription-token", links.FULL_LINKS[0], "pnl-tkn-9"):
        assert secret not in whole, secret
    # Полезное для разбора при этом остаётся.
    assert "****6661" in members["xgw-logs/journal.txt"]
    assert "panel.example.com" in members["xgw-logs/config.toml"]
    assert "nl.example.com" in members["xgw-logs/xray-config.json"]
    assert '"password": "***"' in members["xgw-logs/xray-config.json"]
    assert "вывод ip -br addr" in members["xgw-logs/network.txt"]
    assert out_path.stat().st_mode & 0o777 == 0o600


def test_log_export_masks_errors_and_opens_state_read_only(tmp_path, monkeypatch):
    paths = Paths(root=tmp_path / "root")
    paths.ensure()
    paths.db_file.touch()
    cfg = config.Config()
    cfg.status.token = "secret-export-token"
    secret = cfg.status.token
    opened = []

    def broken_store(path, *, read_only=False):
        opened.append((path, read_only))
        raise sqlite3.OperationalError(secret)

    def broken_diag():
        raise RuntimeError(secret)

    monkeypatch.setattr(logs, "Store", broken_store)
    out = tmp_path / "logs.tar.gz"
    logs.export(cfg, paths, out, config_path=tmp_path / secret, diag_text=broken_diag,
                runner=lambda *args, **kwargs: "")
    assert opened == [(paths.db_file, True)]
    members = _members(out)
    for name in ("config.toml", "state.json", "diag.txt"):
        entry = members[f"xgw-logs/{name}"]
        assert entry.startswith("# ") and secret not in entry


def test_log_export_survives_missing_pieces(tmp_path):
    paths = Paths(root=tmp_path / "root")

    def runner(argv, **_kwargs):
        raise logs.cmd.CommandError(f"{argv[0]}: программа не найдена")

    names = logs.export(None, paths, tmp_path / "x.tar.gz", runner=runner,
                        diag_text=lambda: 1 / 0)
    members = _members(tmp_path / "x.tar.gz")
    assert "config.toml" in names and "не прочитан" in members["xgw-logs/config.toml"]
    assert "программа не найдена" in members["xgw-logs/journal.txt"]
    assert "diag не выполнен" in members["xgw-logs/diag.txt"]


def test_journal_command_covers_all_units():
    args = logs.journal_args(50, follow=True)
    assert args[:2] == ["journalctl", "--no-pager"] and args[-1] == "-f"
    assert [args[i + 1] for i, item in enumerate(args) if item == "-u"] == [
        "xgw-net.service", "xgw-xray.service", "xgw-singbox.service", "xgw.service",
        "xgw-core.service", "xgw-core-recover@xray.service",
        "xgw-core-recover@sing-box.service"]


def test_logs_shutdown_json_validates_normalizes_and_omits_raw_messages(monkeypatch, capsys):
    def row(payload, stamp="1764504000123456"):
        return json.dumps({
            "MESSAGE": "2026-11-30 00:00:00 INFO xgw: shutdown=" + json.dumps(payload),
            "__REALTIME_TIMESTAMP": stamp, "_HOSTNAME": "private machine",
        })

    current = {
        "result": "error", "total_s": 1.9,
        "phases_s": {"usage": 0.02, "diary": 0.03, "background": 0.84},
        "failed_phases": ["usage", "diary"], "private_exception": "private detail",
    }
    legacy = {"result": "complete", "total_s": 0.3, "phases_s": {"store": 0.0}}
    sample = "\n".join((
        row(current),
        row(legacy, stamp="1764504000000000"),
        row({**current, "total_s": float("nan")}),
        row({**current, "total_s": False}),
        row({**current, "phases_s": {"diary": 9.0}}),
        row({**current, "failed_phases": [[]]}),
        row(current, stamp="not a timestamp"),
        row(current, stamp="99999999999999999999999999999999999999999999999999"),
        "{malformed",
    ))

    def journal(argv, *, capture_output, text, encoding, check, timeout, env):
        assert capture_output and text and encoding == "utf-8" and not check and timeout == 15
        assert env["LC_ALL"] == "C"
        assert argv[:4] == ["journalctl", "--no-pager", "--reverse", "--output=json"]
        assert argv[-3:] == ["--lines", "1000", "_SYSTEMD_UNIT=xgw.service"]
        assert any(arg.startswith("--grep=") and "shutdown=" in arg for arg in argv)
        return subprocess.CompletedProcess(argv, 0, sample, "")

    def unexpected_config(*_):
        pytest.fail("a journal query must not load the gateway config")

    monkeypatch.setattr(config, "load", unexpected_config)
    monkeypatch.setattr(logs.subprocess, "run", journal)
    assert main(["logs", "--shutdown", "--json", "-n", "1200"]) == 0
    out = capsys.readouterr().out
    assert "private" not in out
    table = json.loads(out)
    first, second = table["records"]
    assert first["at_utc"].endswith(".123Z") and second["at_utc"].endswith(".000Z")
    assert first["failed_phases"] == ["usage", "diary"] and second["failed_phases"] is None
    assert first["phases_s"] == {"usage": 0.02, "diary": 0.03, "background": 0.84}
    assert table["skipped"] == 7


@pytest.mark.parametrize(("rc", "stderr", "status"), [
    (1, "", 0), (1, "private detail about journal permissions", 1),
    (0, "private detail about journal permissions", 1),
])
def test_logs_shutdown_distinguishes_no_matches_from_journal_errors(
    monkeypatch, capsys, rc, stderr, status,
):
    def empty_journal(argv, **_):
        return subprocess.CompletedProcess(argv, rc, "", stderr)

    monkeypatch.setattr(logs.subprocess, "run", empty_journal)
    assert main(["logs", "--shutdown"]) == status
    result = capsys.readouterr()
    if status:
        assert "журнал остановок XGW не прочитан" in result.err
        assert "private detail" not in result.err
    else:
        assert "нет замеров" in result.out


@pytest.mark.parametrize(("exception", "message"), [
    (subprocess.TimeoutExpired("private command", 15, output=b"private data"), "превысил 15 с"),
    (FileNotFoundError("private path"), "не найден в PATH"),
    (PermissionError(13, "private executable"), "errno=13"),
    (UnicodeDecodeError("utf-8", b"\\xff", 0, 1, "private data"), "некорректный UTF-8"),
])
def test_logs_shutdown_reports_subprocess_failure_without_raw_output(
    monkeypatch, capsys, exception, message,
):
    def journal(*args, **kwargs):
        raise exception

    monkeypatch.setattr(logs.subprocess, "run", journal)
    assert main(["logs", "--shutdown", "--json"]) == 1
    result = capsys.readouterr()
    assert result.out == ""
    assert message in result.err and "private" not in result.err


def test_logs_shutdown_since_limits_journal_query(monkeypatch, capsys):
    def journal(argv, **_):
        assert argv[-2:] == ["--since=24 hours ago", "_SYSTEMD_UNIT=xgw.service"]
        return subprocess.CompletedProcess(argv, 1, "", "")

    monkeypatch.setattr(logs.subprocess, "run", journal)
    assert main(["logs", "--shutdown", "--json", "--since", "24 hours ago"]) == 0
    assert json.loads(capsys.readouterr().out) == {"records": [], "skipped": 0}


def test_logs_shutdown_invocation_keeps_unit_filter_and_period(monkeypatch, capsys):
    invocation_id = "12ab" * 8

    def journal(argv, **_):
        assert argv[-3:] == ["--since=today", f"_SYSTEMD_INVOCATION_ID={invocation_id}",
                             "_SYSTEMD_UNIT=xgw.service"]
        return subprocess.CompletedProcess(argv, 1, "", "")

    monkeypatch.setattr(logs.subprocess, "run", journal)
    assert main(["logs", "--shutdown", "--json", "--since", "today",
                 "--invocation-id", invocation_id.upper()]) == 0
    assert json.loads(capsys.readouterr().out) == {"records": [], "skipped": 0}


@pytest.mark.parametrize("invocation_id", ["", "1" * 31, "f" * 33, "g" * 32, "0" * 32])
def test_logs_shutdown_rejects_invalid_invocation_before_journal_query(
    monkeypatch, capsys, invocation_id,
):
    def unexpected_journal(*_args, **_kwargs):
        pytest.fail("invalid invocation ID must not query the journal")

    monkeypatch.setattr(logs.subprocess, "run", unexpected_journal)
    assert main(["logs", "--shutdown", "--invocation-id", invocation_id]) == 2
    assert "InvocationID" in capsys.readouterr().err


@pytest.mark.parametrize(("flags", "message"), [
    (["--shutdown", "-f"], "используется"),
    (["--shutdown", "--out", "out"], "используется"),
    (["--json"], "используются"),
    (["--since", "today"], "используются"),
    (["--invocation-id", "1" * 32], "используются"),
    (["--shutdown", "--since", ""], "непустое начало"),
])
def test_logs_shutdown_rejects_incompatible_modes(capsys, flags, message):
    assert main(["logs", *flags]) == 2
    assert message in capsys.readouterr().err


# --- обновление Xray ----------------------------------------------------------------


class Updater:
    def __init__(self, tmp_path: Path, monkeypatch) -> None:
        self.paths = Paths(root=tmp_path)
        self.paths.ensure()
        self.cfg = config.Config()
        self.name = self.paths.xray_bin.name
        self.paths.xray_dir.mkdir(parents=True)
        self.paths.xray_bin.write_bytes(b"old httpMethod")
        (self.paths.xray_dir / "geoip.dat").write_bytes(b"old-geo")
        self.paths.xray_config_file.write_text('{"outbounds": []}', encoding="utf-8")
        self.release = binary.Release("v26.4.13", {"x": "y"})
        self.new_bytes = b"new httpMethod"
        self.verdict = (True, "")
        self.api_ok = [True]
        self.restarts = 0
        self.stops = 0
        self.out: list[str] = []
        self.downloads = 0
        versions = {b"old": (26, 3, 27), b"new": (26, 4, 13), b"anc": (25, 6, 8)}
        monkeypatch.setattr(
            update.binary, "installed_version",
            lambda path: versions.get(Path(path).read_bytes()[:3]),
        )
        monkeypatch.setattr(update.validate, "validate_config", lambda *args: self.verdict)
        monkeypatch.setattr(update.engine, "bypass_mark", lambda cfg, logger: None)
        updater = self

        class Service:
            def restart(self):
                updater.restarts += 1

            def stop(self):
                updater.stops += 1
                # Останавливают ядро раньше, чем трогают его каталог.
                assert updater.paths.xray_bin.read_bytes() == b"old httpMethod"

        class Api:
            def balancer_info(self, tag):
                # Отвечает ли ядро — зависит от того, какой бинарник сейчас на месте.
                index = min(updater.restarts - 1, len(updater.api_ok) - 1)
                if not updater.api_ok[index]:
                    raise ApiError("нет связи с ядром")

        monkeypatch.setattr(update.engine, "make_service", lambda *args: Service())
        monkeypatch.setattr(update.engine, "make_api", lambda *args: Api())

    def download(self, dest, version, *, release=None, **_route):
        self.downloads += 1
        dest.mkdir(parents=True)
        (dest / self.name).write_bytes(self.new_bytes)
        (dest / "geoip.dat").write_bytes(b"new-geo")
        return release.tag, dest / self.name

    def run(self) -> int:
        return update.update_xray(
            self.cfg, self.paths, out=self.out.append,
            get_release=lambda version, **route: self.release, download=self.download, wait=0.0,
        )

    def leftovers(self) -> list[str]:
        return sorted(item.name for item in self.paths.opt.iterdir())


@pytest.fixture()
def updater(tmp_path, monkeypatch):
    return Updater(tmp_path, monkeypatch)


def test_update_replaces_binary_and_restarts(updater):
    assert updater.run() == 0
    assert updater.paths.xray_bin.read_bytes() == b"new httpMethod"
    assert (updater.paths.xray_dir / "geoip.dat").read_bytes() == b"new-geo"
    assert updater.restarts == 1 and updater.leftovers() == ["xray"]
    assert updater.out == ["Xray обновлён и перезапущен: 26.3.27 → 26.4.13"]


def test_update_keeps_xray_running_until_the_restart(updater):
    """Ядро работает на прежнем файле до самого перезапуска: перед заменой файлов его
    не останавливают."""
    assert updater.run() == 0
    assert updater.stops == 0 and updater.restarts == 1
    assert updater.paths.xray_bin.read_bytes() == b"new httpMethod"


def test_update_keeps_the_old_xray_when_files_cannot_be_replaced(updater, monkeypatch):
    real_replace = os.replace

    def locked(source, target):
        if Path(source) == updater.paths.xray_dir:
            raise PermissionError("файл занят другим процессом")
        return real_replace(source, target)

    monkeypatch.setattr(update.os, "replace", locked)
    assert updater.run() == 1
    assert "не заменены" in updater.out[0] and "не тронута" in updater.out[0]
    assert updater.paths.xray_bin.read_bytes() == b"old httpMethod"
    assert updater.restarts == 0 and updater.leftovers() == ["xray"]  # ядро не трогали


def test_update_is_a_no_op_for_the_same_version(updater):
    updater.release = binary.Release("v26.3.27", {"x": "y"})
    assert updater.run() == 0
    assert updater.downloads == 0 and updater.restarts == 0
    assert "уже нужная версия" in updater.out[0]


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (lambda u: setattr(u, "verdict", (False, "unknown field")), "не проходит xray run -test"),
        (lambda u: setattr(u, "new_bytes", b"new without the field"), "нет поля httpMethod"),
        (lambda u: setattr(u, "new_bytes", b"anc httpMethod"), "версия ниже 25.7.23"),
        (lambda u: setattr(u, "new_bytes", b"???"), "бинарник не запускается"),
    ],
)
def test_unsuitable_binary_is_rejected_before_replacing(updater, change, expected):
    change(updater)
    assert updater.run() == 1
    assert expected in updater.out[0] and "не тронута" in updater.out[0]
    assert updater.paths.xray_bin.read_bytes() == b"old httpMethod"
    assert updater.restarts == 0 and updater.leftovers() == ["xray"]


def test_update_returns_the_old_binary_if_the_new_one_does_not_start(updater):
    updater.api_ok = [False, True]  # новая версия молчит, прежняя отвечает
    assert updater.run() == 1
    assert updater.paths.xray_bin.read_bytes() == b"old httpMethod"
    assert (updater.paths.xray_dir / "geoip.dat").read_bytes() == b"old-geo"
    assert updater.restarts == 2 and updater.leftovers() == ["xray"]
    assert "не поднялся" in updater.out[0] and "возвращена версия 26.3.27" in updater.out[0]


def test_update_reports_download_failures(updater):
    def broken(*args, **kwargs):
        raise binary.BinaryError("SHA-256 архива не совпал с .dgst релиза")

    updater.download = broken
    assert updater.run() == 1
    assert "SHA-256" in updater.out[0]
    assert updater.paths.xray_bin.read_bytes() == b"old httpMethod"


def test_has_string_finds_a_needle_across_chunk_borders(tmp_path):
    path = tmp_path / "binary"
    path.write_bytes(b"a" * 1000 + b"httpMethod" + b"b" * 1000)
    for chunk in (7, 64, 1005, 4096):
        assert binary.has_string(path, b"httpMethod", chunk=chunk), chunk
    assert not binary.has_string(path, b"allowedNetwork", chunk=64)
    assert not binary.has_string(tmp_path / "нет", b"httpMethod")


# --- DHCP: файл конфига и аренды ------------------------------------------------------


def _lan_cfg() -> config.Config:
    cfg = config.Config()
    cfg.network.lan_if = "lan0"
    return cfg


def test_dnsmasq_conf_is_written_only_when_changed(tmp_path):
    paths, cfg = Paths(root=tmp_path), _lan_cfg()
    assert dnsmasq.write_conf(cfg, paths) == (True, [])
    path = dnsmasq.conf_path(paths)
    text = path.read_text(encoding="utf-8")
    # bind-dynamic: dnsmasq стартует и тогда, когда у карты ещё нет адреса.
    assert "port=0" in text and "bind-dynamic" in text and "bind-interfaces\n" not in text
    assert dnsmasq.write_conf(cfg, paths) == (False, [])
    cfg.network.dhcp_range = "192.168.50.110,192.168.50.160,6h"
    assert dnsmasq.write_conf(cfg, paths)[0] and "192.168.50.160,6h" in path.read_text("utf-8")
    cfg.network.lan_if = ""  # LAN убрали из конфига — раздавать адреса больше не нужно
    assert dnsmasq.write_conf(cfg, paths) == (True, [])
    assert not path.exists()


def test_leases_are_read_and_sorted_by_address(tmp_path):
    paths = Paths(root=tmp_path)
    assert dnsmasq.read_leases(paths) == []
    path = dnsmasq.leases_path(paths)
    path.parent.mkdir(parents=True)
    path.write_text(
        "1791628983 e2:1a:01:92:72:d5 192.168.50.139 * *\n"
        "² 02:00:00:00:00:31 192.168.50.31 bad-time *\n"
        "1791628983 02:00:00:00:00:32 192.168.50.999 bad-ip *\n"
        "1791628983 02:00:00:00:00:33 2001:db8::33 ipv6 *\n"
        "0 02-00-00-00-00-2A 192.168.50.20 tv 01:02:00:00:00:00:2a\n"
        "duid 00:01:00:01:2a:3b\n"
        "мусор\n",
        encoding="utf-8",
    )
    before = path.read_bytes()
    assert dnsmasq.read_leases(paths) == [
        {"expires": 0, "mac": "02:00:00:00:00:2a", "ip": "192.168.50.20", "name": "tv"},
        {"expires": 1791628983, "mac": "e2:1a:01:92:72:d5", "ip": "192.168.50.139", "name": ""},
    ]
    assert path.read_bytes() == before


def test_wan_is_the_default_route_interface_unless_configured():
    system, cfg = FakeSystem(), config.Config()
    assert lan.effective_wan(cfg, system) == "wan0"
    cfg.network.wan_if = "ppp0"
    assert lan.effective_wan(cfg, system) == "ppp0"
    cfg.network.wan_if = ""
    system.default_dev = ""
    assert lan.default_route_interface(system) == ""
    system.refuse["ip -j route"] = "нет прав"
    assert lan.default_route_interface(system) == ""


# --- CLI ----------------------------------------------------------------------------


@pytest.fixture()
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "root"))
    monkeypatch.delenv("XGW_XRAY_BIN", raising=False)
    return Paths.from_env()


def test_install_without_config_creates_it_from_the_example(root, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    assert main(["install"]) == 1
    out = capsys.readouterr().out
    assert f"Создан {root.config_file}" in out
    # Команды xgw до первой установки ещё нет — повторять ту же команду из каталога проекта.
    assert "sudo sh packaging/install.sh" in out and "sudo xgw install" not in out
    assert root.config_file.read_text(encoding="utf-8") == (
        REPO / "config.example.toml").read_text(encoding="utf-8")
    assert root.config_file.stat().st_mode & 0o777 == 0o600
    assert not root.journal_file.exists()


def test_install_refuses_foreign_config_path_broken_config_and_no_root(
    root, monkeypatch, capsys, tmp_path
):
    other = tmp_path / "other.toml"
    other.write_text("", encoding="utf-8")
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    assert main(["install", "--config", str(other)]) == 2
    assert "положите конфиг туда" in capsys.readouterr().err
    root.etc.mkdir(parents=True)
    root.config_file.write_text("[network\n", encoding="utf-8")
    assert main(["install"]) == 2
    assert "ошибка чтения TOML" in capsys.readouterr().err
    assert root.config_file.read_text(encoding="utf-8") == "[network\n"  # не перезаписан
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root: sudo xgw …")
    assert main(["install"]) == 1 and main(["uninstall", "--yes"]) == 1


def test_uninstall_asks_before_touching_anything(root, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    monkeypatch.setattr("builtins.input", lambda prompt: "n")
    assert main(["uninstall"]) == 1
    assert "Отменено." in capsys.readouterr().out


def test_diag_runs_without_config_and_reports_it(root, capsys):
    assert main(["diag", "--no-net", "--json"]) == 1
    checks = json.loads(capsys.readouterr().out)
    by_name = {check["name"]: check for check in checks}
    assert by_name["Конфиг"]["level"] == "FAIL"
    assert "конфиг не найден" in by_name["Конфиг"]["text"]
    assert main(["diag", "--no-net"]) == 1
    assert "Итог: OK" in capsys.readouterr().out


def test_other_commands_still_need_a_config(root, capsys):
    assert main(["status"]) == 2
    assert "конфиг не найден" in capsys.readouterr().err


def test_logs_export_command_writes_an_archive(root, tmp_path, capsys):
    root.etc.mkdir(parents=True)
    root.config_file.write_text(
        f'[[subscriptions]]\nurl = "{SUB_URL}"\n', encoding="utf-8"
    )
    out_path = tmp_path / "export.tar.gz"
    assert main(["logs", "--export", "--out", str(out_path)]) == 0
    assert f"архив без секретов: {out_path}" in capsys.readouterr().out
    members = _members(out_path)
    assert "s3cr3t-subscription-token" not in "\n".join(members.values())
    assert "xgw-logs/diag.txt" in members and "xgw-logs/versions.txt" in members


def test_update_xray_command_reports_github_errors(root, monkeypatch, capsys):
    root.etc.mkdir(parents=True)
    root.config_file.write_text("", encoding="utf-8")

    def offline(*args, **kwargs):
        raise binary.BinaryError("GitHub API вернул HTTP 403")

    monkeypatch.setattr(update.binary, "get_release", offline)
    monkeypatch.setattr(update.engine, "bypass_mark", lambda cfg, logger: None)
    assert main(["update-xray"]) == 1
    assert "GitHub API вернул HTTP 403" in capsys.readouterr().out
    assert not root.xray_dir.exists()


def _write_gateway_config(path: Path, max_members: int) -> None:
    path.write_text(
        "[manual]\nlinks = [" + ", ".join(f'"{link}"' for link in links.FULL_LINKS) + "]\n"
        f'[filters]\nexclude_regex = ""\nmax_members = {max_members}\n'
        "[notify]\ndesktop = false\n[dns]\nbootstrap = []\n",
        encoding="utf-8",
    )


@pytest.mark.parametrize(
    "failed_phase", [None, "status_page", "final_desync", "net_events", "panel"],
)
def test_run_reports_time_through_final_cleanup(root, tmp_path, monkeypatch, failed_phase):
    from unittest.mock import Mock

    import xgw.daemon

    config_path = tmp_path / "config.toml"
    _write_gateway_config(config_path, 2)
    monkeypatch.setattr(cli, "_require_xray", lambda paths: tmp_path / "xray")
    monkeypatch.setattr(cli, "capture_for", lambda *_args: SimpleNamespace(configured=True))
    monkeypatch.setattr(cli, "_root_problem", lambda *_args: None)
    monkeypatch.setattr(cli.engine, "bypass_mark", lambda *_args: None)
    signals = {}
    monkeypatch.setattr(
        cli.signal, "signal", lambda name, callback: signals.update({name: callback}),
    )
    status_page, panel, net_events = Mock(), Mock(), Mock()
    closures = {
        "status_page": status_page.stop, "final_desync": Mock(),
        "net_events": net_events.stop, "panel": panel.stop,
    }
    if failed_phase is not None:
        closures[failed_phase].side_effect = RuntimeError("private detail")
    monkeypatch.setattr("xgw.watch.events.NetEvents", lambda *_args, **_kwargs: net_events)
    monkeypatch.setattr("xgw.watch.status_page.StatusPage.from_config", lambda *_args: status_page)
    monkeypatch.setattr(cli, "_sync_panel", lambda *_args: panel)

    class FakeDaemon(FakeDaemonLifecycle):
        def __init__(self, *_args, **_kwargs):
            pass

        def close_desync(self):
            closures["final_desync"]()

        def run(self, stop, changed, *, shutdown):
            signals[cli.signal.SIGTERM](cli.signal.SIGTERM, None)
            shutdown.loop_exited()
            assert stop.is_set()

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    logger = Mock()
    cfg, _ = cli.config.load(config_path)
    args = SimpleNamespace(config_path=config_path, once=False)
    assert cli._cmd_run(args, cfg, root, logger) == int(failed_phase is not None)
    report, = [json.loads(call.args[1]) for call in logger.info.call_args_list
               if call.args[0] == "shutdown=%s"]
    assert report["result"] == ("error" if failed_phase else "complete")
    assert report["failed_phases"] == ([failed_phase] if failed_phase else [])
    assert report["total_s"] >= 0
    assert set(report["phases_s"]) == {"finish_tick", *closures}
    assert "private detail" not in json.dumps(report)
    for close in closures.values():
        close.assert_called_once_with()


def test_daemon_rereads_changed_config_without_restarting(root, tmp_path, monkeypatch):
    """Правка config.toml подхватывается на ходу; с битым файлом демон работает дальше."""
    import xgw.daemon

    config_path = tmp_path / "config.toml"
    _write_gateway_config(config_path, 2)
    monkeypatch.setattr(cli.validate, "find_xray", lambda *args: tmp_path / "xray")
    # Без root демон правилами сети не управляет — и тест их не касается.
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root: sudo xgw …")
    seen: list[int] = []
    adopted: list[int] = []
    scripts = [
        lambda: _write_gateway_config(config_path, 3),  # правка
        lambda: config_path.write_text("[filters\n", encoding="utf-8"),  # опечатка
        None,  # остановка
    ]

    class FakeDaemon(FakeDaemonLifecycle):
        def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
            self.cfg = cfg
            assert capture is None and list(sinks) == []

        def adopt(self, previous) -> None:
            adopted.append(previous.cfg.filters.max_members)

        def run(self, stop: threading.Event, changed, *, shutdown=None) -> None:
            seen.append(self.cfg.filters.max_members)
            assert not changed()
            script = scripts.pop(0)
            if script is None:
                stop.set()
                return
            script()
            stamp = time.time() + 10 * len(seen)
            os.utime(config_path, (stamp, stamp))
            assert changed()

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    assert main(["run", "--config", str(config_path)]) == 0
    assert seen == [2, 3, 3]
    # Новый демон получает прежний: при тех же подписках их незачем запрашивать заново.
    assert adopted == [2, 3]


def test_daemon_detects_atomic_config_replacement_even_during_reload(root, tmp_path, monkeypatch):
    import xgw.daemon

    config_path = tmp_path / "config.toml"
    _write_gateway_config(config_path, 2)
    original_mtime = config_path.stat().st_mtime_ns
    monkeypatch.setattr(cli.validate, "find_xray", lambda *args: tmp_path / "xray")
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root")

    def replace(contents: str) -> None:
        pending = config_path.with_suffix(".new")
        pending.write_text(contents, encoding="utf-8")
        os.utime(pending, ns=(original_mtime, original_mtime))
        pending.replace(config_path)
        assert config_path.stat().st_mtime_ns == original_mtime

    initial = config_path.read_text(encoding="utf-8")
    load = config.load
    seen = []
    adopted = []
    interrupted = False

    def load_with_replacement(path, *args, **kwargs):
        nonlocal interrupted
        cfg, warnings = load(path, *args, **kwargs)
        if cfg.filters.max_members == 3 and not interrupted:
            interrupted = True
            replace("[filters\n")
        return cfg, warnings

    class FakeDaemon(FakeDaemonLifecycle):
        def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
            self.members = cfg.filters.max_members

        def adopt(self, previous) -> None:
            adopted.append(previous.members)

        def run(self, stop, changed, *, shutdown=None) -> None:
            seen.append(self.members)
            if len(seen) == 1:
                assert not changed()
                replace(initial.replace("max_members = 2", "max_members = 3"))
                assert changed()
            elif len(seen) == 2:
                assert changed()  # Файл заменён после чтения принятого TOML.
            elif len(seen) == 3:
                assert not changed()  # Ошибка чтения учтена, действует прежнее значение.
                replace(initial.replace("max_members = 2", "max_members = 4"))
                assert changed()
            else:
                assert not changed()
                stop.set()

    monkeypatch.setattr(config, "load", load_with_replacement)
    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    assert main(["run", "--config", str(config_path)]) == 0
    assert seen == [2, 3, 3, 4]
    assert adopted == [2, 3, 3]


def test_daemon_reloads_capture_rules_after_config_change(root, tmp_path, monkeypatch):
    """Правка bypass_hosts или exclude_cidrs доходит до ядра без команд пользователя."""
    from fakenet import FakeKernel

    import xgw.daemon

    kernel = FakeKernel()
    proc = tmp_path / "proc"
    (proc / "net/ipv4").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0", encoding="ascii")
    real_capture = cli.capture_for
    monkeypatch.setattr(
        cli, "capture_for",
        lambda cfg, paths, **kwargs: real_capture(
            cfg, paths, runner=kernel, proc_sys=proc, time_uids=(), **kwargs),
    )
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    monkeypatch.setattr(cli.validate, "find_xray", lambda *args: tmp_path / "xray")
    config_path = tmp_path / "config.toml"
    _write_gateway_config(config_path, 2)
    fakexray.write(root)  # Xray запущен с inbound'ом перехвата
    runs: list[bool] = []

    class FakeDaemon(FakeDaemonLifecycle):
        def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
            assert capture is not None  # перехват трафика самой машины включён по умолчанию

        def adopt(self, previous) -> None:
            pass

        def run(self, stop: threading.Event, changed, *, shutdown=None) -> None:
            runs.append(bool(kernel.table))
            if len(runs) == 2:
                stop.set()
                return
            with config_path.open("a", encoding="utf-8") as handle:
                handle.write('[capture]\nexclude_cidrs = ["198.51.100.0/24"]\n')
            stamp = time.time() + 10
            os.utime(config_path, (stamp, stamp))

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    assert main(["run", "--config", str(config_path)]) == 0
    # До правки демон правил не трогал (их грузит xgw-net), после — загрузил заново.
    assert runs == [False, True]
    assert "198.51.100.0/24" in kernel.table


def test_apply_on_installed_gateway_syncs_rules_and_dhcp(root, tmp_path, monkeypatch, capsys):
    from fakenet import FakeKernel

    kernel, system = FakeKernel(), FakeSystem()
    proc = tmp_path / "proc"
    (proc / "net/ipv4").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0\n", encoding="ascii")
    real_capture = cli.capture_for
    monkeypatch.setattr(
        cli, "capture_for",
        lambda cfg, paths, **kwargs: real_capture(
            cfg, paths, runner=kernel, proc_sys=proc, time_uids=(), **kwargs),
    )
    monkeypatch.setattr(cli.cmd, "run", system)
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    cfg = _lan_cfg()
    logger = cli.log.get_logger("test")

    cli._sync_network(cfg, root, logger)
    assert not kernel.calls and not system.calls  # XGW не установлен — сеть не трогаем

    root.backup_dir.mkdir(parents=True)
    root.journal_file.write_text("{}", encoding="utf-8")
    fakexray.write(root)  # Xray запущен с inbound'ом перехвата
    cli._sync_network(cfg, root, logger)
    assert "tproxy" in kernel.table
    assert dnsmasq.conf_path(root).exists()
    assert system.calls == [("systemctl", "restart", "xgw-dhcp.service")]
    assert "dnsmasq: настройки DHCP обновлены" in capsys.readouterr().out
    cli._sync_network(cfg, root, logger)
    assert len(system.calls) == 1  # конфиг DHCP не менялся — dnsmasq не перезапускается


def test_engine_config_secrets_cover_tokens_and_headers():
    cfg = config.Config()
    cfg.subscriptions = [config.Subscription(url=SUB_URL, headers={"x-hwid": "hw-1d-77"})]
    cfg.status.token = "page-token"
    assert set(engine.config_secrets(cfg)) == {"page-token", "hw-1d-77"}


def test_archive_members_are_private(tmp_path):
    path = tmp_path / "a.tar.gz"
    logs.write_archive(path, [("a.txt", "текст")])
    with tarfile.open(path, mode="r:gz") as archive:
        member = archive.getmembers()[0]
        assert member.name == "xgw-logs/a.txt" and member.mode == 0o600
        assert archive.extractfile(member).read() == "текст".encode()
    assert io.BytesIO(path.read_bytes()).read(2) == b"\x1f\x8b"


def test_sudo_owner_comes_from_sudo_uid_and_gid_only_for_root(monkeypatch):
    monkeypatch.setattr(logs.os, "geteuid", lambda: 0)
    assert logs.sudo_owner({"SUDO_UID": "1000", "SUDO_GID": "1001"}) == (1000, 1001)
    assert logs.sudo_owner({"SUDO_UID": "1000"}) == (1000, -1)  # группа не меняется
    assert logs.sudo_owner({}) is None  # root без sudo
    assert logs.sudo_owner({"SUDO_UID": "0", "SUDO_GID": "0"}) is None  # sudo от root
    assert logs.sudo_owner({"SUDO_UID": "user", "SUDO_GID": "1"}) is None
    monkeypatch.setattr(logs.os, "geteuid", lambda: 1000)
    assert logs.sudo_owner({"SUDO_UID": "1000", "SUDO_GID": "1000"}) is None


def test_archive_goes_to_the_sudo_user_with_its_members(tmp_path, monkeypatch):
    """`sudo xgw logs --export`: архив и файлы в нём — того, кто вызвал sudo, права 0600."""
    calls = []
    monkeypatch.setattr(logs.os, "fchown", lambda fd, uid, gid: calls.append((uid, gid)))
    path = tmp_path / "a.tar.gz"
    logs.write_archive(path, [("a.txt", "текст"), ("b.txt", "ещё")], owner=(1000, 1001))
    assert calls == [(1000, 1001)]
    assert path.stat().st_mode & 0o777 == 0o600
    with tarfile.open(path, mode="r:gz") as archive:
        members = archive.getmembers()
    assert {(m.uid, m.gid, m.mode) for m in members} == {(1000, 1001, 0o600)}
    calls.clear()
    logs.write_archive(tmp_path / "b.tar.gz", [("a.txt", "текст")])
    assert calls == []  # без sudo владелец не меняется


def test_archive_never_overwrites_an_existing_file(tmp_path, monkeypatch):
    """Под sudo опечатка в --out не должна затереть чужой файл и отдать его пользователю."""
    calls = []
    monkeypatch.setattr(logs.os, "fchown", lambda fd, uid, gid: calls.append((uid, gid)))
    target = tmp_path / "config.toml"
    target.write_text("секретный конфиг\n", encoding="utf-8")
    target.chmod(0o640)
    with pytest.raises(FileExistsError):
        logs.write_archive(target, [("a.txt", "текст")], owner=(1000, 1001))
    assert target.read_text(encoding="utf-8") == "секретный конфиг\n"
    assert target.stat().st_mode & 0o777 == 0o640 and calls == []


def test_archive_does_not_follow_a_symlink(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(logs.os, "fchown", lambda fd, uid, gid: calls.append((uid, gid)))
    target = tmp_path / "config.toml"
    target.write_text("секретный конфиг\n", encoding="utf-8")
    link = tmp_path / "logs.tar.gz"
    link.symlink_to(target)
    with pytest.raises(FileExistsError):
        logs.write_archive(link, [("a.txt", "текст")], owner=(1000, 1001))
    assert target.read_text(encoding="utf-8") == "секретный конфиг\n" and calls == []
    dangling = tmp_path / "new.tar.gz"
    dangling.symlink_to(tmp_path / "created-by-root")
    with pytest.raises(FileExistsError):
        logs.write_archive(dangling, [("a.txt", "текст")])
    assert not (tmp_path / "created-by-root").exists()


def test_unfinished_archive_is_removed(tmp_path):
    def members():
        yield "a.txt", "текст"
        raise OSError("диск переполнен")

    path = tmp_path / "a.tar.gz"
    with pytest.raises(OSError, match="переполнен"):
        logs.write_archive(path, members())
    assert not path.exists()  # повтор с тем же именем не упрётся в «уже существует»


def test_logs_export_command_refuses_an_existing_out(root, tmp_path, capsys, monkeypatch):
    root.etc.mkdir(parents=True)
    root.config_file.write_text(f'[[subscriptions]]\nurl = "{SUB_URL}"\n', encoding="utf-8")
    collected = []
    monkeypatch.setattr(logs, "known_secrets", lambda *args: collected.append(args) or set())
    target = tmp_path / "notes.txt"
    target.write_text("мои заметки\n", encoding="utf-8")
    link = tmp_path / "link.tar.gz"
    link.symlink_to(target)
    for out_path in (target, link):
        assert main(["logs", "--export", "--out", str(out_path)]) == 1
        err = capsys.readouterr().err
        assert f"файл {out_path} уже существует — укажите другое имя" in err, err
    assert target.read_text(encoding="utf-8") == "мои заметки\n"
    assert collected == []  # отказ — до сбора журнала и diag


@pytest.mark.skipif(not hasattr(os, "geteuid") or os.geteuid() != 0, reason="нужен root")
def test_logs_export_command_under_sudo_hands_the_archive_over(root, tmp_path, capsys,
                                                               monkeypatch):
    root.etc.mkdir(parents=True)
    root.config_file.write_text(f'[[subscriptions]]\nurl = "{SUB_URL}"\n', encoding="utf-8")
    monkeypatch.setenv("SUDO_UID", "4321")
    monkeypatch.setenv("SUDO_GID", "4322")
    out_path = tmp_path / "export.tar.gz"
    assert main(["logs", "--export", "--out", str(out_path)]) == 0
    stat = out_path.stat()
    assert (stat.st_uid, stat.st_gid, stat.st_mode & 0o777) == (4321, 4322, 0o600)
    with tarfile.open(out_path, mode="r:gz") as archive:
        assert {(m.uid, m.gid) for m in archive.getmembers()} == {(4321, 4322)}
    assert "архив без секретов" in capsys.readouterr().out


# --- панель: команда, запуск вместе с демоном, первый запуск установки ---------------


def test_panel_command_prints_a_one_time_link(root, capsys):
    from xgw.watch import panel

    root.etc.mkdir(parents=True)
    root.config_file.write_text("[panel]\nport = 8899\n", encoding="utf-8")
    token = panel.ensure_token(root)
    assert main(["panel"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("Панель XGW: http://127.0.0.1:8899/?login=") and token not in out
    code = out.splitlines()[0].split("?login=", 1)[1]
    assert panel.use_login(root, code) and not panel.use_login(root, code)
    assert panel.read_token(root) == token
    root.config_file.write_text("[panel]\nenabled = false\n", encoding="utf-8")
    assert main(["panel"]) == 2
    assert "панель выключена" in capsys.readouterr().err


def test_panel_open_waits_for_the_panel(root, capsys, monkeypatch):
    """`xgw panel --open`: браузер открывается, когда панель уже отвечает."""
    import socket

    from xgw.watch import panel

    opened: list[str] = []
    monkeypatch.setattr(cli.webbrowser, "open", lambda url: opened.append(url) or True)
    monkeypatch.setattr(cli, "PANEL_WAIT", 0.6)
    root.etc.mkdir(parents=True)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        root.config_file.write_text(f"[panel]\nport = {port}\n", encoding="utf-8")
        assert main(["panel", "--open"]) == 0
        (url,) = opened
        assert url.startswith(f"http://127.0.0.1:{port}/?login=")
        assert panel.use_login(root, url.split("?login=", 1)[1])
        assert capsys.readouterr().out == ""
    # Панель не отвечает — браузер с пустой страницей не открывается.
    assert main(["panel", "--open"]) == 1 and len(opened) == 1
    assert "панель не отвечает" in capsys.readouterr().err


def test_panel_login_from_the_shortcut_asks_for_the_admin_password(root, monkeypatch):
    """Пункт «Войти заново» у ярлыка «XGW» запускает `xgw panel --login` от человека:
    config.toml (0600) ему не прочитать, и команда уходит в pkexec — окно пароля Ubuntu."""
    from xgw import desktop

    asked: list[list[str]] = []
    notes: list[str] = []
    answer = [0]
    monkeypatch.setattr(desktop, "is_root", lambda: False)
    monkeypatch.setattr(desktop, "as_admin", lambda argv: asked.append(argv) or answer[0])
    monkeypatch.setattr(desktop, "notify", lambda user, text: notes.append(text))
    assert not root.config_file.exists()  # конфиг до pkexec не читается
    assert main(["panel", "--login"]) == 0
    assert asked == [[str(root.launcher), "panel", "--login"]] and notes == []
    answer[0] = desktop.PKEXEC_DISMISSED
    assert main(["panel", "--login"]) == 1 and notes == []  # окно закрыли — сообщать не о чем
    answer[0] = desktop.PKEXEC_REFUSED
    assert main(["panel", "--login"]) == 1 and "пароль администратора не принят" in notes[-1]

    def no_pkexec(argv):
        raise desktop.DesktopError("нет программы pkexec")

    monkeypatch.setattr(desktop, "as_admin", no_pkexec)
    assert main(["panel", "--login"]) == 1 and "pkexec" in notes[-1]


def test_panel_login_as_root_opens_a_one_time_link_for_the_user(root, monkeypatch, capsys):
    """От root (после pkexec) — одноразовая ссылка входа в браузере того, кто попросил."""
    import socket

    from xgw import desktop
    from xgw.watch import panel

    opened: list[tuple[str, str]] = []
    notes: list[str] = []
    session = [True]
    alice = desktop.User("alice", 1000)
    monkeypatch.setattr(cli, "PANEL_WAIT", 0.6)
    monkeypatch.setattr(desktop, "is_root", lambda: True)
    monkeypatch.setattr(desktop, "invoking_user", lambda: alice)
    monkeypatch.setattr(desktop, "graphical", lambda user: session[0])
    monkeypatch.setattr(desktop, "open_url", lambda user, url: opened.append((user.name, url)))
    monkeypatch.setattr(desktop, "notify", lambda user, text: notes.append(text))
    root.etc.mkdir(parents=True)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        root.config_file.write_text(f"[panel]\nport = {port}\n", encoding="utf-8")
        assert main(["panel", "--login"]) == 0, capsys.readouterr().err
        ((name, url),) = opened
        assert name == "alice" and url.startswith(f"http://127.0.0.1:{port}/?login=")
        assert "token=" not in url and panel.use_login(root, url.split("login=", 1)[1])
        assert "вход выполнен" in capsys.readouterr().out
        session[0] = False  # вошёл только по SSH
        assert main(["panel", "--login"]) == 1 and "нет графического сеанса" in notes[-1]
    session[0] = True
    assert main(["panel", "--login"]) == 1 and "панель не отвечает" in notes[-1]
    monkeypatch.setattr(desktop, "invoking_user", lambda: None)
    assert main(["panel", "--login"]) == 1 and "«Войти заново»" in notes[-1]
    assert len(opened) == 1


def test_gui_login_gives_the_window_a_one_time_code_and_nothing_else(root, monkeypatch, capsys):
    """Кнопка «Войти» окна XGW: pkexec → `xgw panel --gui-login` печатает порт и одноразовый
    код одной строкой JSON (её читает окно); токена панели в выводе нет. От человека без
    pkexec и от самого root кода нет."""
    import json
    import socket

    from xgw import desktop
    from xgw.watch import panel

    monkeypatch.setattr(cli, "PANEL_WAIT", 0.6)
    monkeypatch.setattr(desktop, "is_root", lambda: False)
    assert main(["panel", "--gui-login"]) == 1 and not root.config_file.exists()
    assert "xgw gui" in capsys.readouterr().err
    monkeypatch.setattr(desktop, "is_root", lambda: True)
    monkeypatch.setattr(desktop, "invoking_user", lambda: desktop.User("alice", 1000))
    root.etc.mkdir(parents=True)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        root.config_file.write_text(f"[panel]\nport = {port}\n", encoding="utf-8")
        assert main(["panel", "--gui-login"]) == 0
        out = capsys.readouterr().out
        data = json.loads(out)
        assert data["port"] == port and panel.use_login(root, data["code"])
        assert panel.read_token(root) not in out
        monkeypatch.setattr(desktop, "invoking_user", lambda: None)
        assert main(["panel", "--gui-login"]) == 1 and capsys.readouterr().out == ""


def test_gui_refuses_root_and_explains_missing_pyqt(monkeypatch, capsys):
    """`xgw gui` — только от человека; без PyQt6 — что поставить, а не трассировка."""
    import builtins

    from xgw.gui import app as gui_app

    monkeypatch.setattr(gui_app.os, "geteuid", lambda: 0)
    assert main(["gui"]) == 2 and "не от root" in capsys.readouterr().err
    monkeypatch.setattr(gui_app.os, "geteuid", lambda: 1000)
    real = builtins.__import__

    def no_qt(name, *args, **kwargs):
        if name.startswith("PyQt6"):
            raise ImportError(name)
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_qt)
    monkeypatch.setattr("xgw.desktop.notify", lambda user, text: None)
    assert main(["gui"]) == 2 and "python3-pyqt6" in capsys.readouterr().err


def _free_port() -> int:
    import socket

    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _panel_answers(port: int) -> bool:
    import http.client

    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request("GET", "/")
        return conn.getresponse().status == 200
    except OSError:
        return False
    finally:
        conn.close()


def test_daemon_serves_the_panel_and_keeps_it_across_reloads(root, tmp_path, monkeypatch):
    import xgw.daemon

    port = _free_port()
    config_path = tmp_path / "config.toml"
    config_path.write_text(f"[panel]\nport = {port}\n", encoding="utf-8")
    monkeypatch.setattr(cli.validate, "find_xray", lambda *args: tmp_path / "xray")
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root: sudo xgw …")
    panels: list = []

    def sync(panel, *args, **kwargs):
        panels.append(REAL_SYNC_PANEL(panel, *args, **kwargs))
        return panels[-1]

    monkeypatch.setattr(cli, "_sync_panel", sync)
    answers: list[bool] = []
    daemons: list = []

    class FakeDaemon(FakeDaemonLifecycle):
        def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
            self.poke = threading.Event()
            daemons.append(self)

        def adopt(self, previous) -> None:
            pass

        def run(self, stop: threading.Event, changed, *, shutdown=None) -> None:
            answers.append(_panel_answers(port))
            assert panels[-1].daemon is self  # кнопки панели обращаются к текущему демону
            if len(daemons) == 2:
                stop.set()
                return
            # Подписка добавлена из панели — демон должен это заметить.
            managed.add_subscription(
                managed.path_for(config_path), "https://s.example.org/sub", taken=set())
            assert changed()

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    assert main(["run", "--config", str(config_path)]) == 0
    assert answers == [True, True] and len(daemons) == 2
    assert panels[0] is panels[1]  # панель одна, перечитывание её не перезапускает
    assert panels[0].cfg.managed.subscriptions == ["s.example.org"]
    assert not _panel_answers(port)  # вместе с демоном остановлена и панель


def test_busy_panel_port_does_not_stop_the_daemon(root, tmp_path, monkeypatch, caplog):
    import socket

    import xgw.daemon

    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen(1)
        config_path = tmp_path / "config.toml"
        config_path.write_text(
            f"[panel]\nport = {taken.getsockname()[1]}\n", encoding="utf-8")
        monkeypatch.setattr(cli.validate, "find_xray", lambda *args: tmp_path / "xray")
        monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root: sudo xgw …")
        monkeypatch.setattr(cli, "_sync_panel", REAL_SYNC_PANEL)
        logger = cli.log.get_logger("run")
        monkeypatch.setattr(logger, "handlers", [*logger.handlers, caplog.handler])
        ran: list[bool] = []

        class FakeDaemon(FakeDaemonLifecycle):
            def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
                pass

            def run(self, stop: threading.Event, changed, *, shutdown=None) -> None:
                ran.append(True)
                stop.set()

        monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
        assert main(["run", "--config", str(config_path)]) == 0
    assert ran == [True] and "панель управления не запущена" in caplog.text


def test_first_install_run_asks_about_the_router_and_goes_on(root, monkeypatch, capsys):
    """Запуск человеком в терминале: файл править не нужно — карту спрашивает установка."""
    import xgw.install

    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: True, raising=False)
    monkeypatch.setattr(xgw.install, "choose_lan", lambda: "enp4s0")
    diag_options: list[dict] = []
    monkeypatch.setattr(
        cli, "_run_diag", lambda *args, **kwargs: diag_options.append(kwargs) or []
    )
    seen: list[tuple] = []

    class FakeInstaller:
        def __init__(self, cfg, paths, **kwargs):
            seen.append((cfg.network.lan_if, cfg.subscriptions))

        def run(self, *, assume_yes, force):
            return 0

    monkeypatch.setattr(xgw.install, "Installer", FakeInstaller)
    assert main(["install"]) == 0
    assert seen == [("enp4s0", [])]
    # Состояние прежней установки — не повод для --force: его исправит сама установка.
    assert diag_options == [{"preinstall": True}]
    assert 'lan_if = "enp4s0"' in root.config_file.read_text(encoding="utf-8")
    assert f"Создан {root.config_file}" in capsys.readouterr().out
    # С ключом --yes вопросов нет: файл создан, установка ждёт второго запуска.
    root.config_file.unlink()
    assert main(["install", "--yes"]) == 1 and len(seen) == 1
    assert 'lan_if = ""' in root.config_file.read_text(encoding="utf-8")


def test_reload_keeps_the_old_rules_until_xray_gets_the_new_capture_inbound(
    root, tmp_path, monkeypatch
):
    """Сменили способ перехвата (tproxy → tun), а Xray ещё работает с прежним конфигом.
    Прежние правила с ним согласованы и трафик через VPN носят: при перечитывании
    настроек их не трогают — новые загрузит демон сразу после перезапуска Xray.
    Загрузи их сейчас, трафик машины ушёл бы в интерфейс, из которого никто не читает
    (или, с предохранителем, пошёл бы мимо VPN)."""
    from fakenet import FakeKernel

    import xgw.daemon

    kernel = FakeKernel()
    proc = tmp_path / "proc"
    (proc / "net/ipv4").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0", encoding="ascii")
    real_capture = cli.capture_for
    monkeypatch.setattr(
        cli, "capture_for",
        lambda cfg, paths, **kwargs: real_capture(
            cfg, paths, runner=kernel, proc_sys=proc, time_uids=(), **kwargs),
    )
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    monkeypatch.setattr(cli.validate, "find_xray", lambda *args: tmp_path / "xray")
    config_path = tmp_path / "config.toml"
    _write_gateway_config(config_path, 2)
    fakexray.write(root, fakexray.applied_config(tun=None))  # Xray: только tproxy-in
    cfg, _warnings = cli.config.load(config_path)
    assert cli.capture_for(cfg, root).enable() == "on"  # перехват работает через TPROXY
    before = kernel.table
    seen: list[tuple[str, dict]] = []

    class FakeDaemon(FakeDaemonLifecycle):
        def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
            self.capture = capture

        def adopt(self, previous) -> None:
            pass

        def run(self, stop: threading.Event, changed, *, shutdown=None) -> None:
            seen.append((kernel.table, dict(kernel.links)))
            if len(seen) == 2:
                # Демон применил конфиг (Xray перезапущен с tun-in) и проверил правила.
                fakexray.write(root)
                assert self.capture.loaded() is False
                assert self.capture.up() == "on"
                stop.set()
                return
            with config_path.open("a", encoding="utf-8") as handle:
                handle.write('[capture]\nmethod = "tun"\n')
            stamp = time.time() + 10
            os.utime(config_path, (stamp, stamp))

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    assert main(["run", "--config", str(config_path)]) == 0
    # После правки и до применения конфига: правила прежние, интерфейса TUN ещё нет.
    assert seen[1] == (before, {}) and "tproxy" in before
    assert kernel.links == {"xgwtun0": "tun"}  # а после применения — новые правила
    assert any(route.get("dev") == "xgwtun0" for route in kernel.routes(101))


# --- п. 347, A-08: откат DHCP --------------------------------------------------------------


def _apply_dhcp(paths, cfg, fails):
    """apply_network с systemctl restart, первые fails вызовов которого — ошибка."""
    restarts: list[list[str]] = []

    def run(argv, **_kwargs):
        restarts.append(list(argv))
        if len(restarts) <= fails:
            raise cmd.CommandError("systemctl: сбой")
        return ""

    capture = SimpleNamespace(configured=False, lan_if="lan0")
    done, problems = actions.apply_network(
        cfg, paths, capture, logger=logging.getLogger("t"), runner=run)
    return done, problems, restarts


def test_failed_dhcp_restart_restores_the_previous_config(tmp_path):
    paths, cfg = Paths(root=tmp_path), _lan_cfg()
    dnsmasq.write_conf(cfg, paths)
    path = dnsmasq.conf_path(paths)
    before = path.read_text(encoding="utf-8")
    path.chmod(0o640)
    cfg.network.dhcp_range = "192.168.50.110,192.168.50.160,6h"
    done, problems, restarts = _apply_dhcp(paths, cfg, 1)
    assert path.read_text(encoding="utf-8") == before and path.stat().st_mode & 0o777 == 0o640
    assert len(restarts) == 2 and done == [] and "настройки DHCP возвращены" in problems[0]


def test_failed_dhcp_restart_restores_a_missing_config_as_missing(tmp_path):
    paths, cfg = Paths(root=tmp_path), _lan_cfg()
    _done, problems, restarts = _apply_dhcp(paths, cfg, 1)
    assert not dnsmasq.conf_path(paths).exists() and len(restarts) == 2 and len(problems) == 1


def test_failed_dhcp_rollback_is_reported(tmp_path):
    paths, cfg = Paths(root=tmp_path), _lan_cfg()
    dnsmasq.write_conf(cfg, paths)
    cfg.network.dhcp_range = "192.168.50.110,192.168.50.160,6h"
    _done, problems, _restarts = _apply_dhcp(paths, cfg, 2)
    assert "откат не подтверждён" in problems[0]


def test_unchanged_dhcp_config_is_not_restarted(tmp_path):
    paths, cfg = Paths(root=tmp_path), _lan_cfg()
    dnsmasq.write_conf(cfg, paths)
    assert _apply_dhcp(paths, cfg, 0) == ([], [], [])


def test_unreadable_dhcp_snapshot_changes_nothing(tmp_path, monkeypatch):
    paths, cfg = Paths(root=tmp_path), _lan_cfg()

    def broken(_paths):
        raise OSError("нет доступа")

    monkeypatch.setattr(dnsmasq, "snapshot_conf", broken)
    _done, problems, restarts = _apply_dhcp(paths, cfg, 0)
    assert restarts == [] and not dnsmasq.conf_path(paths).exists() and "не прочитан" in problems[0]
