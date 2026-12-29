"""Мелкие части этапа 2: разбор `xray api bi`, служба с pid-файлом, события,
статус и оценка трафика проверок."""

import contextlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path

import pytest

from xgw.config import Config, Subscription
from xgw.generator.builder import NodeInfo, applied_nodes
from xgw.paths import Paths, atomic_write_bytes
from xgw.store import Store
from xgw.watch import status
from xgw.watch.notify import Notifier
from xgw.xraycore import api as api_module
from xgw.xraycore import service as service_module
from xgw.xraycore.api import ApiClient, ApiError, BalancerInfo, parse_balancer_info
from xgw.xraycore.service import (
    PidfileXrayService,
    ProcessXrayService,
    SystemdXrayService,
    XrayServiceError,
    pid_alive,
)

# --- xray api bi ---------------------------------------------------------------

BI_SELECTED = """  - Selecting Override:
    1
  - Selects:
    1   proxy-de-7de7
"""
BI_PINNED = """  - Selecting Override:
    1   proxy-nl-4657
  - Selects:
    1   proxy-de-7de7
    2   proxy-nl-4657
"""
BI_NOBODY = "  - Selecting Override:\n    1                 \n  - Selects:\n    1\n"


def test_parse_balancer_info():
    assert parse_balancer_info(BI_SELECTED) == BalancerInfo(None, ("proxy-de-7de7",))
    assert parse_balancer_info(BI_PINNED) == BalancerInfo(
        "proxy-nl-4657", ("proxy-de-7de7", "proxy-nl-4657")
    )
    assert parse_balancer_info(BI_NOBODY) == BalancerInfo(None, ())  # живых узлов нет
    assert parse_balancer_info("") == BalancerInfo(None, ())


@pytest.mark.parametrize(("balancer", "expected"), [
    ({}, BalancerInfo(None, ())),
    ({"override": {}, "principleTarget": {}}, BalancerInfo(None, ())),
    ({"override": {"target": "proxy-nl-4657"},
      "principleTarget": {"tag": ["proxy-de-7de7", "proxy-nl-4657"]}},
     BalancerInfo("proxy-nl-4657", ("proxy-de-7de7", "proxy-nl-4657"))),
    ({"override": {"target": "12345678-9abc-4def-8abc-123456789abc"}},
     BalancerInfo("****9abc", ())),
])
def test_balancer_state_reads_structured_result(monkeypatch, balancer, expected):
    def run(argv, timeout):
        assert argv[1:4] == ["api", "bi", "-json"]
        assert argv[-1] == "auto"
        return 0, json.dumps({"balancer": balancer}), "diagnostic on stderr"

    monkeypatch.setattr(api_module, "bounded_run", run)
    assert ApiClient(Path("xray")).balancer_state("auto") == expected


@pytest.mark.parametrize("output", [
    "plain text", "{}", '{"balancer": null}', '{"balancer": {"override": {"target": 0}}}',
    '{"balancer": {"principleTarget": {"tag": "proxy-de"}}}',
    '{"balancer": {"principleTarget": {"tag": [false]}}}',
])
def test_balancer_state_refuses_invalid_structured_result(monkeypatch, output):
    def run(argv, timeout):
        assert argv[3] == "-json"
        return 0, output, ""

    monkeypatch.setattr(api_module, "bounded_run", run)
    with pytest.raises(ApiError, match="не удалось прочитать состояние"):
        ApiClient(Path("xray")).balancer_state("auto")


def test_balancer_state_reads_text_when_older_cli_has_no_json_flag(monkeypatch):
    calls = []

    def run(argv, timeout):
        calls.append(argv[3])
        if argv[3] == "-json":
            return 2, "", "flag provided but not defined: -json\nUsage: xray api bi"
        return 0, BI_PINNED, ""

    monkeypatch.setattr(api_module, "bounded_run", run)
    assert ApiClient(Path("xray")).balancer_state("auto") == parse_balancer_info(BI_PINNED)
    assert calls == ["-json", "-s"]


def test_balancer_state_reads_fresh_text_and_retries_json_on_binary_replace(tmp_path, monkeypatch):
    executable = tmp_path / "xray"
    executable.write_text("old", encoding="utf-8")
    text_states = iter((BI_PINNED, BI_SELECTED))
    calls = []

    def run(argv, timeout):
        requests_json = argv[3] == "-json"
        calls.append(requests_json)
        if not requests_json:
            return 0, next(text_states), ""
        if executable.read_text(encoding="utf-8") == "old":
            return 2, "", "flag provided but not defined: -json"
        return 0, '{"balancer":{"principleTarget":{"tag":["proxy-new"]}}}', ""

    monkeypatch.setattr(api_module, "bounded_run", run)
    client = ApiClient(executable)
    assert client.balancer_state("auto") == parse_balancer_info(BI_PINNED)
    assert client.balancer_state("auto") == parse_balancer_info(BI_SELECTED)
    replacement = tmp_path / "replacement"
    replacement.write_text("new", encoding="utf-8")
    replacement.replace(executable)
    assert client.balancer_state("auto") == BalancerInfo(None, ("proxy-new",))
    assert calls == [True, False, False, True]


def test_balancer_state_keeps_api_errors(tmp_path, monkeypatch):
    executable = tmp_path / "xray"
    executable.touch()
    responses = iter(((1, "", "connection refused"), (0, '{"balancer":{}}', "")))

    def run(argv, timeout):
        assert argv[3] == "-json"
        return next(responses)

    monkeypatch.setattr(api_module, "bounded_run", run)
    client = ApiClient(executable)
    with pytest.raises(ApiError, match="connection refused"):
        client.balancer_state("auto")
    assert client.balancer_state("auto") == BalancerInfo(None, ())


# --- служба с pid-файлом -------------------------------------------------------


def test_systemd_runtime_generation_reads_one_active_invocation(monkeypatch):
    service = SystemdXrayService()
    fields = {"ActiveState": "active", "MainPID": "20", "InvocationID": "a" * 32}

    def show(*args, timeout):
        assert args == ("show", "-p", "ActiveState", "-p", "MainPID", "-p", "InvocationID",
                        "-p", "ExecStart", "-p", "RootDirectory", "-p", "RootImage")
        assert timeout <= 1
        return "\n".join(f"{key}={value}" for key, value in fields.items())

    monkeypatch.setattr(service, "_systemctl", show)
    initial = service.runtime_generation()
    assert initial and service.runtime_generation() == initial
    fields["InvocationID"] = "b" * 32
    restarted = service.runtime_generation()
    assert restarted and restarted != initial
    fields["MainPID"] = "21"
    changed_pid = service.runtime_generation()
    assert changed_pid and changed_pid != restarted
    fields["ActiveState"] = "activating"
    assert service.runtime_generation() is None
    fields.update(ActiveState="active", MainPID="0")
    assert service.runtime_generation() is None
    fields.update(MainPID="21", InvocationID="0" * 32)
    assert service.runtime_generation() is None

    def unavailable(*args, **kwargs):
        raise XrayServiceError("systemctl unavailable")

    monkeypatch.setattr(service, "_systemctl", unavailable)
    assert service.runtime_generation() is None


def test_measurement_generation_uses_binary_content_and_invocation(tmp_path, monkeypatch):
    service = SystemdXrayService()
    binary = tmp_path / "xray"
    runtime = service_module.RuntimeIdentity("same-start", 20, binary)
    monkeypatch.setattr(service, "measurement_runtime", lambda: runtime)
    fingerprint = service_module._binary_fingerprint

    def no_exe_access(path):
        if path == Path("/proc/20/exe"):
            raise PermissionError
        return fingerprint(path)

    monkeypatch.setattr(service_module, "_binary_fingerprint", no_exe_access)
    binary.write_bytes(b"kernel-one")
    key = service_module.measurement_generation(service, binary)
    assert key and service_module.measurement_generation(service, binary) == key

    with binary.open("rb") as original:
        atomic_write_bytes(binary, original.read())
        assert service_module.measurement_generation(service, binary) == key
        atomic_write_bytes(binary, b"kernel-two")
        updated = service_module.measurement_generation(service, binary)
    assert updated and updated != key
    runtime = service_module.RuntimeIdentity("next-start", 20, binary)
    assert service_module.measurement_generation(service, binary) != updated

    binary.unlink()
    os.mkfifo(binary)
    assert service_module.measurement_generation(service, binary) is None
    assert service_module.measurement_generation(service, None) is None


def test_systemd_measurement_distinguishes_loaded_bytes_and_rejects_a_race(tmp_path, monkeypatch):
    service = SystemdXrayService()
    binary = tmp_path / "xray"
    runtime = service_module.RuntimeIdentity("same-start", 20, binary)
    binary.write_bytes(b"installed")
    loaded = tmp_path / "loaded"
    loaded.write_bytes(b"image-v1")
    fingerprint = service_module._binary_fingerprint
    monkeypatch.setattr(service, "measurement_runtime", lambda: runtime)

    def read(path):
        return fingerprint(loaded if path == Path("/proc/20/exe") else path)

    monkeypatch.setattr(service_module, "_binary_fingerprint", read)
    initial = service_module.measurement_generation(service, binary)
    assert initial
    # Моделируем другой образ по /proc/<pid>/exe без записи поверх исполняемого файла.
    atomic_write_bytes(loaded, b"image-v2")
    updated = service_module.measurement_generation(service, binary)
    assert updated and updated != initial

    changed = service_module.RuntimeIdentity("next-start", 21, binary)
    snapshots = iter((runtime, changed))
    monkeypatch.setattr(service, "measurement_runtime", lambda: next(snapshots))
    assert service_module.measurement_generation(service, binary) is None


def test_systemd_measurement_reads_the_path_of_the_running_exec_start(tmp_path, monkeypatch):
    service = SystemdXrayService()
    stock = tmp_path / "stock-xray"
    stock.write_bytes(b"stock")
    alternate = tmp_path / "custom core"
    alternate.write_bytes(b"alternate")
    another = tmp_path / "other core"
    current = [alternate]
    exec_pid = [20]
    extra = []

    def show(*args, timeout):
        start = (f"ExecStart={{ path={current[0]} ; argv[]=xray ; ignore_errors=no"
                 f" ; start_time=[timestamp] ; stop_time=[n/a] ; pid={exec_pid[0]}"
                 " ; code=(null) ; status=0/0 }")
        return "\n".join(("ActiveState=active", "MainPID=20", "InvocationID=" + "a" * 32,
                          start, *(start if row == "duplicate" else row for row in extra)))

    fingerprint_core = service_module._binary_fingerprint

    def installed_only(path):
        if path == Path("/proc/20/exe"):
            raise PermissionError
        return fingerprint_core(path)

    monkeypatch.setattr(service, "_systemctl", show)
    monkeypatch.setattr(service_module, "_binary_fingerprint", installed_only)
    assert service.measurement_runtime().executable == alternate
    key = service_module.measurement_generation(service, stock)
    assert key
    stock.write_bytes(b"stock-changed")
    assert service_module.measurement_generation(service, stock) == key
    alternate.write_bytes(b"alternate-changed")
    assert service_module.measurement_generation(service, stock) != key

    another.write_bytes(alternate.read_bytes())
    snapshot = service.measurement_runtime
    identities = iter((snapshot(), service_module.RuntimeIdentity(
        service.runtime_generation(), 20, another,
    )))
    with monkeypatch.context() as fake:
        fake.setattr(service, "measurement_runtime", lambda: next(identities))
        assert service_module.measurement_generation(service, stock) is None

    exec_pid[0] = 0
    assert service.measurement_runtime().executable is None
    assert service_module.measurement_generation(service, stock) is None
    exec_pid[0] = 20
    for invalid in ("RootImage=/core.raw", "RootDirectory=/different-root", "duplicate"):
        extra[:] = [invalid]
        assert service.measurement_runtime().executable is None
        assert service_module.measurement_generation(service, stock) is None


def test_systemd_measurement_matches_current_argv0_after_reload(tmp_path, monkeypatch):
    binary = tmp_path / "custom core"
    binary.write_bytes(b"fake core")
    proc = tmp_path / "proc"
    proc.mkdir()
    stat = proc / "stat"
    cmdline = proc / "cmdline"
    current = [binary]
    exec_pid = [0]
    service = SystemdXrayService()

    def set_start(ticks):
        stat.write_text("20 (kernel ) name) S " + "0 " * 18 + f"{ticks} 0", encoding="ascii")

    def show(*args, timeout):
        start = (f"ExecStart={{ path={current[0]} ; argv[]=xray ; ignore_errors=no"
                 f" ; start_time=[n/a] ; stop_time=[n/a] ; pid={exec_pid[0]}"
                 " ; code=(null) ; status=0/0 }")
        return "\n".join(("ActiveState=active", "MainPID=20", "InvocationID=" + "a" * 32, start))

    match = service_module._matching_argv0_start
    fingerprint = service_module._binary_fingerprint
    changing = [False]

    def installed_only(path):
        if path == Path("/proc/20/exe"):
            if changing[0]:
                set_start(1235)
            raise PermissionError
        return fingerprint(path)

    monkeypatch.setattr(service, "_systemctl", show)
    monkeypatch.setattr(service_module, "_matching_argv0_start", lambda _, path: match(proc, path))
    monkeypatch.setattr(service_module, "_binary_fingerprint", installed_only)
    set_start(1234)
    cmdline.write_bytes(os.fsencode(binary) + b"\0run\0")
    runtime = service.measurement_runtime()
    assert runtime.executable == binary and runtime.argv0_start_ticks == 1234
    key = service_module.measurement_generation(service, None)
    assert key

    current[0] = tmp_path / "custom"
    current[0].write_bytes(b"other core")
    assert service_module.measurement_generation(service, None) is None
    current[0] = binary
    exec_pid[0] = 21
    assert service_module.measurement_generation(service, None) is None
    exec_pid[0] = 0
    assert service_module.measurement_generation(service, None) == key
    changing[0] = True
    assert service_module.measurement_generation(service, None) is None
    cmdline.unlink()
    assert service_module.measurement_generation(service, None) is None


@pytest.fixture()
def fake_xray(monkeypatch):
    """Вместо xray запускается python-процесс, который просто живёт (или сразу падает)."""
    real_popen = subprocess.Popen
    behaviour = {"code": "import time; time.sleep(120)"}

    def popen(_argv, **kwargs):
        return real_popen([sys.executable, "-c", behaviour["code"]], **kwargs)

    monkeypatch.setattr(service_module.subprocess, "Popen", popen)
    return behaviour


def test_pidfile_service_is_shared_between_processes(tmp_path, fake_xray):
    pid_file = tmp_path / "run" / "xray.pid"
    owner = PidfileXrayService(sys.executable, tmp_path / "config.json", pid_file, grace=3)
    other = PidfileXrayService(sys.executable, tmp_path / "config.json", pid_file, grace=3)
    assert not owner.is_active()
    assert owner.runtime_generation() is None
    owner.start()
    try:
        pid = int(pid_file.read_text())
        assert owner.is_active() and other.is_active()  # «другая команда» видит тот же процесс
        initial = owner.runtime_generation()
        assert initial and other.runtime_generation() == initial
        owner.start()
        assert int(pid_file.read_text()) == pid  # повторный start ничего не запускает
        other.restart()  # перезапуск чужого процесса по pid-файлу
        assert other.is_active() and int(pid_file.read_text()) != pid
        restarted = other.runtime_generation()
        assert restarted and restarted != initial and owner.runtime_generation() == restarted
        assert not pid_alive(pid)
    finally:
        other.stop()
    assert not owner.is_active() and not pid_file.exists()
    assert owner.runtime_generation() is None


def test_owned_process_generation_changes_after_restart(tmp_path, fake_xray):
    service = ProcessXrayService(sys.executable, tmp_path / "config.json", grace=1)
    assert service.runtime_generation() is None
    try:
        service.start()
        initial = service.runtime_generation()
        assert initial and service.runtime_generation() == initial
        service.restart()
        restarted = service.runtime_generation()
        assert restarted and restarted != initial and service.runtime_generation() == restarted
    finally:
        service.stop()
    assert service.runtime_generation() is None


def test_pidfile_stop_does_not_wait_for_a_zombie(tmp_path, fake_xray):
    """Xray запущен одной командой, остановлен другой: пока родитель его не снял,
    процесс остаётся в таблице (зомби), но живым считаться не должен — иначе
    остановка ждала бы весь grace."""
    pid_file = tmp_path / "xray.pid"
    owner = PidfileXrayService(sys.executable, tmp_path / "config.json", pid_file, grace=6)
    other = PidfileXrayService(sys.executable, tmp_path / "config.json", pid_file, grace=6)
    owner.start()
    pid = int(pid_file.read_text())
    started = time.monotonic()
    other.stop()
    assert time.monotonic() - started < 4
    assert not pid_alive(pid)
    deadline = time.monotonic() + 3
    while owner._proc is not None and time.monotonic() < deadline:
        assert not owner.is_active()
        time.sleep(0.05)
    assert owner._proc is None  # родитель снял свой процесс


def test_pidfile_service_reports_instant_crash(tmp_path, fake_xray):
    fake_xray["code"] = "import sys; print('failed to load config'); sys.exit(23)"
    service = PidfileXrayService(sys.executable, tmp_path / "config.json", tmp_path / "xray.pid")
    with pytest.raises(XrayServiceError, match="сразу после запуска"):
        service.start()
    assert not service.is_active()
    assert "failed to load config" in service.log_file.read_text()  # причина — в логе рядом


def test_process_service_says_why_xray_exited(tmp_path, fake_xray):
    fake_xray["code"] = "import sys; sys.exit('failed to load config')"
    service = ProcessXrayService(sys.executable, tmp_path / "config.json", grace=5)
    reason = "сразу после запуска: failed to load config"
    with pytest.raises(XrayServiceError, match=reason) as caught:
        service.start()
    assert "\n" not in str(caught.value) and not service.is_active()


def test_status_line_tells_whether_ipv6_is_captured():
    capture = {"mode": "on", "lan_if": "lan0", "lan": True, "local": True, "bypass": [],
               "loaded": True}
    assert status.render_capture(capture) == "Перехват: включён — сеть lan0 и эта машина"
    line = status.render_capture({**capture, "ipv6": True})
    assert line == "Перехват: включён — сеть lan0 и эта машина с IPv6"
    # Строка остаётся подстрокой прежней: на неё опираются остальные проверки.
    assert "Перехват: включён — сеть lan0 и эта машина" in line
    both = status.render_capture({**capture, "ipv6": True, "tun": True})
    assert both == "Перехват: включён — сеть lan0 и эта машина через TUN с IPv6"
    assert status.render_capture({**capture, "tun": True}).endswith("эта машина через TUN")


def test_server_list_shows_priority_levels_only_when_they_are_set():
    member = {"tag": "proxy-nl-aaaa", "alive": True, "delay_ms": 80, "name": "NL-1",
              "priority": "medium"}
    spare = {"tag": "spare-de-bbbb", "verdict": None, "name": "DE-1", "priority": "medium"}
    plain = status.render_servers({"members": [member], "spares": [spare], "tier": "medium"})
    assert "уровень" not in plain and "[средний]" not in plain
    assert "NL-1 [xray]" in plain  # ядро и профиль обхода показываются всегда (0.1.12)
    text = status.render_servers({
        "members": [{**member, "priority": "high"}], "spares": [{**spare, "priority": "low"}],
        "tier": "high",
    })
    assert "Участники балансировщика (1) — лучшие по рейтингу, приоритет в нём — вес:" in text
    assert "NL-1 [высокий]" in text and "DE-1 [низкий]" in text


def test_status_line_names_the_tun_when_only_the_interface_is_not_ready():
    capture = {"mode": "on", "lan_if": "lan0", "lan": True, "local": True, "bypass": [],
               "loaded": False, "tun_problem": ""}
    assert status.render_capture(capture).endswith("ПРАВИЛА НЕ ЗАГРУЖЕНЫ (sudo xgw enable)")
    problem = "у интерфейса xgwtun0 нет адреса 169.254.10.1/32 или он не поднят"
    line = status.render_capture({**capture, "tun_problem": problem})
    assert line.endswith(f"ИНТЕРФЕЙС TUN НЕ ГОТОВ: {problem} (sudo xgw net up)")
    assert "ПРАВИЛА НЕ ЗАГРУЖЕНЫ" not in line


def test_pid_alive():
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        assert pid_alive(proc.pid)
    finally:
        proc.terminate()
        proc.wait(timeout=5)
    assert not pid_alive(proc.pid)
    assert not pid_alive(0)


# --- события -------------------------------------------------------------------


def test_notifier_rate_limits_per_kind(tmp_path):
    now = {"t": 1000.0}
    sent: list[tuple[str, str]] = []
    notifier = Notifier(
        tmp_path / "state.db", 10, sinks=[lambda kind, text: sent.append((kind, text))],
        clock=lambda: now["t"],
    )
    assert notifier.event("DEGRADED", "часть серверов недоступна", notify=True) is True
    assert notifier.event("DEGRADED", "снова", notify=True) is False  # не чаще раза в 10 минут
    assert notifier.event("ALL_DEAD", "живых нет", notify=True) is True  # другой тип — сразу
    assert notifier.event("apply", "применено через API") is False  # просто запись
    now["t"] += 601
    assert notifier.event("DEGRADED", "опять", notify=True) is True
    assert [kind for kind, _text in sent] == ["DEGRADED", "ALL_DEAD", "DEGRADED"]
    store = Store(tmp_path / "state.db")
    assert len(store.recent_events(10)) == 5  # в журнал событий попадает всё
    store.close()


def test_notifier_masks_secrets_and_survives_bad_sink(tmp_path):
    def broken(_kind, _text):
        raise RuntimeError("получатель недоступен")

    notifier = Notifier(tmp_path / "state.db", 0, sinks=[broken])
    uuid = "11111111-2222-3333-4455-666666666661"
    assert notifier.event("config", f"битый узел vless://{uuid}@203.0.113.1:443", notify=True)
    store = Store(tmp_path / "state.db")
    detail = store.recent_events(1)[0]["detail"]
    store.close()
    assert uuid not in detail and "vless://***" in detail


# --- оценка трафика и статус ---------------------------------------------------


def test_probe_budget_matches_spec_example():
    """Раздел 6.8: 5 участников, 64 КиБ, 30 с — около 0,94 ГБ в сутки."""
    cfg = Config()
    cfg.probe.url = "https://probe.example.net/blob?bytes=65536"
    budget = status.probe_budget(cfg, members=5, spares=0)
    assert budget.probes == 5 * 65536 * 2880 == 943_718_400
    assert budget.total == budget.probes  # сквозная проверка считается отдельно
    assert status.budget_warnings(cfg, budget, {}) == []

    # 60 запасных раз в час — ~1038 МБ, больше лимита: с 0.2.0 (ДОП-4) скан реже — пробы
    # ядра первыми, а скан запасных в остатке лимита.
    with_spares = status.probe_budget(cfg, members=5, spares=60)
    assert with_spares.scan_minutes > 60
    assert with_spares.scans == int(60 * 65536 * 1440 / with_spares.scan_minutes)
    assert with_spares.total <= cfg.probe.max_daily_probe_mb * status.MB
    assert status.budget_warnings(cfg, with_spares, {}) == []
    cfg.probe.interval = "10s"  # одни пробы ядра — ~2,8 ГБ: тут уже предупреждение
    warnings = status.budget_warnings(cfg, status.probe_budget(cfg, members=5, spares=60), {})
    assert len(warnings) == 1 and "больше лимита 1024" in warnings[0]


def test_probe_budget_of_the_default_url_fits_the_daily_limit():
    """Файл пробы по умолчанию — 57 620 байт: 5 участников укладываются в 1024 МБ в
    сутки вместе со сканом шестидесяти пяти запасных (так было на живой машине)."""
    cfg = Config()
    budget = status.probe_budget(cfg, members=5, spares=65)
    assert budget.size == 57_620 and budget.measured is False
    assert budget.probes == 5 * 57_620 * 2880 == 829_728_000
    assert budget.scans == 65 * 57_620 * 24
    assert budget.total / status.MB < cfg.probe.max_daily_probe_mb
    assert status.budget_warnings(cfg, budget, {}) == []
    assert budget.everything == budget.probes + budget.scans + budget.e2e


def test_probe_budget_uses_the_measured_size(tmp_path):
    """Размер тела незнакомого probe.url узнаёт сквозная проверка: от него и считается
    расход. Запись относится к своему адресу — после смены probe.url она не годится."""
    store = Store(tmp_path / "state.db")
    cfg = Config()
    cfg.probe.url = "https://files.example.net/sample.bin"
    assert status.probe_budget(cfg, 5, 0).size == status.DEFAULT_PROBE_BYTES  # оценка
    status.remember_probe_size(store, cfg.probe.url, 87_533)
    size = status.measured_probe_size(store, cfg.probe.url)
    assert size == 87_533
    budget = status.probe_budget(cfg, 5, 0, size)
    assert budget.measured and budget.probes == 5 * 87_533 * 2880  # ~1260 МБ в сутки
    assert "больше лимита 1024" in status.budget_warnings(cfg, budget, {})[0]
    assert status.measured_probe_size(store, "https://other.example.net/x") is None
    status.remember_probe_size(store, cfg.probe.url, 0)  # пустое тело — не размер
    assert status.measured_probe_size(store, cfg.probe.url) == 87_533
    store.close()


def test_budget_does_not_advise_cuts_while_the_probe_size_is_a_guess():
    """probe.url не отвечает и размер его неизвестен (ни измерения, ни ?bytes=): расход
    посчитан по 64 КиБ наугад, и советовать по нему урезать проверки нельзя — на живой
    машине так получалось ~1041 МБ «больше лимита» при настоящих 57 620 байтах."""
    cfg = Config()
    cfg.probe.url = "https://127.0.0.1:9999/bad"
    budget = status.probe_budget(cfg, members=5, spares=63)
    assert budget.guessed and budget.total / status.MB > cfg.probe.max_daily_probe_mb
    assert status.budget_warnings(cfg, budget, {}) == []
    tight = {"main": {"upload": 10**9, "download": 95 * 10**9, "total": 100 * 10**9}}
    assert status.budget_warnings(cfg, budget, tight) == []
    spent = {"main": {"upload": 0, "download": 10**12, "total": 10**11}}
    assert status.budget_warnings(cfg, budget, spent) == ["квота подписки «main» исчерпана"]
    summary = status.budget_summary(cfg, budget, {}, 5, 63)
    assert summary["guessed"] is True
    text = "\n".join(status.render_budget(summary))
    assert "наугад: probe.url ещё не ответил ни разу" in text
    # Размер измерен — по нему и решают: с 0.2.0 (ДОП-4) скан запасных реже, а не совет урезать.
    measured = status.probe_budget(cfg, members=5, spares=63, size=65_536)
    assert not measured.guessed and measured.scan_minutes > budget.scan_minutes == 60
    assert status.budget_warnings(cfg, measured, {}) == []


def test_budget_summary_shows_the_month_and_the_share_of_the_quota():
    cfg = Config()
    budget = status.probe_budget(cfg, members=5, spares=65)
    quotas = {"main": {"upload": 0, "download": 10**9, "total": 200 * 10**9}, "free": {}}
    summary = status.budget_summary(cfg, budget, quotas, 5, 65)
    assert summary["total_mb"] == 919.6 and summary["over"] is False
    assert summary["all_mb"] == round(budget.everything / 1e6, 1)
    assert summary["month_gb"] == round(budget.everything * 30 / 1e9, 1) == 35.1
    assert summary["quota_share"] == {"main": 17.5}  # 35,1 ГБ из 200 ГБ
    assert summary["probe_bytes"] == 57_620 and summary["interval_s"] == 30
    text = "\n".join(status.render_budget(summary))
    assert "Трафик проверок: ~920 МБ/сут" in text
    assert "~35.1 ГБ/мес" in text and "проба 57 620 Б (по оценке); участников — 5" in text
    assert "запасных — 65, скан раз в 60 мин" in text
    assert "за месяц это ~17.5 % квоты подписки «main»" in text
    cfg.probe.max_daily_probe_mb = 500
    over = status.budget_summary(cfg, budget, quotas, 5, 65)
    assert over["over"] is True and "больше лимита 500" in over["warnings"][0]


def test_budget_warns_about_quota():
    budget = status.probe_budget(Config(), members=5, spares=0)  # ~944 МБ/сут
    roomy = {"main": {"upload": 0, "download": 10**9, "total": 500 * 10**9}}
    assert status.budget_warnings(Config(), budget, roomy) == []
    tight = {"main": {"upload": 10**9, "download": 95 * 10**9, "total": 100 * 10**9}}
    warnings = status.budget_warnings(Config(), budget, tight)  # остаток 4 ГБ, 10 % = 400 МБ
    assert len(warnings) == 1 and "10 % остатка квоты" in warnings[0]
    spent = {"main": {"upload": 0, "download": 10**12, "total": 10**11}}
    assert "исчерпана" in status.budget_warnings(Config(), budget, spent)[0]
    assert status.budget_warnings(Config(), budget, {"main": {"total": 0}}) == []  # безлимит


def test_collect_status_and_freshness(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    store = Store(paths.db_file)
    store.replace_nodes([
        {"fingerprint": "aaaa1111", "tag": "proxy-nl-aaaa", "role": "proxy", "name": "NL-1",
         "source": "main", "address": "203.0.113.1", "port": 443, "updated": 0},
    ])
    store.save_scan("probe-de-bbbb", "FROZEN", 16384, 5.2, "тишина 5 с после 16384 байт тела")
    # Запасной был в работе, и тогда его замерили.
    store.set_meta("speed", json.dumps({"bbbb2222": {"mbps": 63.4, "error": "", "ts": 1000.0}}))
    store.close()
    view = [
        NodeInfo("aaaa1111", "proxy-nl-aaaa", "probe-nl-aaaa", 20001, "proxy"),
        NodeInfo("cccc3333", "proxy-fr-cccc", "probe-fr-cccc", 20003, "proxy"),
        NodeInfo("bbbb2222", "spare-de-bbbb", "probe-de-bbbb", 20002, "spare"),
    ]
    observatory = {"proxy-nl-aaaa": {"alive": True, "delay": 0.123}}
    snapshot = status.collect_status(
        Config(), paths, view, observatory=observatory, xray_ok=True,
        state="HEALTHY", action="вмешательство не требуется", since=time.time(), daemon=True,
    )
    assert snapshot["members"][0] == {
        "tag": "proxy-nl-aaaa", "fingerprint": "aaaa1111", "name": "NL-1", "source": "main",
        "alive": True,
        "delay_ms": 123, "dead_since": None, "priority": "medium",
        # Подписка «main» о лимите не сообщила — безлимитная: квоту сервер не тратит.
        "multiplier": 1.0, "limited": False, "cost": 0.0,
        # Основным сервер ещё не выбран, скорость не замерялась (0.1.9) — почему, сказано
        # (issue #1: пустое место в панели ничего не объясняло).
        "main": False, "speed_mbps": None, "speed_error": "", "speed_ts": None,
        "speed_busy": False, "speed_note": "ждёт замера",
        "fragment": False,  # без дробления ClientHello (0.1.11)
        "profile": "xray:default", "core": "xray",  # профиль обхода и ядро (0.1.12)
        "protocol": "",
        # 0.1.18: замер не ждёт кнопки, пассивной оценки и суммы замера ещё нет, обход не
        # выучен, «нестабильным по ТСПУ» сервер не отмечен.
        "speed_queued": False, "speed_passive_mbps": None, "speed_passive_ts": None,
        "speed_test_mbps": None, "speed_bg_mbps": None, "escalation": None,
        "unstable_until": None,
        "closed_ts": None,
        # 0.2.0: сетевая задержка (RTT) и рейтинг ещё не посчитаны демоном.
        "rtt_ms": None, "rtt_ts": None, "score": None,
    }
    assert snapshot["reserve"] is None and snapshot["spares"][0]["reserve"] is False
    assert snapshot["tier"] == "medium"
    assert snapshot["members"][1]["alive"] is None  # ядро по узлу ещё ничего не сообщило
    assert snapshot["spares"][0]["verdict"] == "FROZEN" and snapshot["spares"][0]["bytes"] == 16384
    spare = snapshot["spares"][0]
    assert spare["speed_mbps"] == 63.4 and spare["speed_ts"] == 1000.0  # замер, пока был в работе
    assert snapshot["budget"]["total_mb"] > 0 and snapshot["pending_restart"] is False

    status.write_status(paths, snapshot)
    assert status.read_status(paths, max_age=60)["state"] == "HEALTHY"
    assert status.read_status(paths, max_age=-1) is None  # устаревший статус не показываем
    text = status.render_status(snapshot)
    assert "Состояние: HEALTHY" in text and "жив, 123 мс" in text and "нет данных" in text
    assert "FROZEN, 16384 Б" in text


def test_status_summary_uses_applied_roles_after_mobile_retirement(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    previous = {"members": 5, "spares": 2, "dropped": 6, "duplicates": 4, "excluded": 222}
    with contextlib.closing(Store(paths.db_file)) as store:
        store.set_meta("nodes_summary", json.dumps(previous))

    applied = {"outbounds": [
        {"tag": "proxy-nl-aaaa", "protocol": "vless"},
        {"tag": "proxy-de-bbbb", "protocol": "blackhole"},
        {"tag": "proxy-fr-cccc", "protocol": "vless"},
        {"tag": "proxy-fi-dddd", "protocol": "blackhole"},
        {"tag": "proxy-se-eeee", "protocol": "vless"},
        {"tag": "spare-pl-ffff", "protocol": "vless"},
        {"tag": "spare-at-1234", "protocol": "blackhole"},
    ]}
    snapshot = status.collect_status(
        Config(), paths, applied_nodes(applied), observatory=None, xray_ok=True,
    )
    assert len(snapshot["members"]) == 3 and len(snapshot["spares"]) == 1
    assert snapshot["nodes"] == {**previous, "members": 3, "spares": 1}
    assert "Узлов: 3 активных, 1 запасных" in status.render_status(snapshot)
    with contextlib.closing(Store(paths.db_file, read_only=True)) as store:
        assert json.loads(store.get_meta("nodes_summary")) == previous


def test_status_summary_handles_empty_view_and_missing_history(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    with contextlib.closing(Store(paths.db_file)) as store:
        snapshot = status.collect_status(Config(), paths, [], observatory=None, xray_ok=False)
        assert snapshot["nodes"] == {}
        store.set_meta("nodes_summary", json.dumps({"members": 5, "spares": 58, "dropped": 6}))
    snapshot = status.collect_status(Config(), paths, [], observatory=None, xray_ok=False)
    assert snapshot["nodes"] == {"members": 0, "spares": 0, "dropped": 6}


@pytest.mark.parametrize("payload", [
    b"\xff", b"{", b"[]", b'{"updated": null}', b'{"updated": {}}',
    b'{"updated": "invalid"}',
    b'{"updated": NaN}', b'{"updated": 1e309}', b'{"updated": ' + b"9" * 400 + b"}",
])
def test_read_status_ignores_invalid_snapshots_without_writing(tmp_path, payload):
    paths = Paths(root=tmp_path)
    paths.ensure()
    paths.status_file.write_bytes(payload)
    assert status.read_status(paths, max_age=180) is None
    assert status.read_status(paths, max_age=float("inf")) is None
    assert paths.status_file.read_bytes() == payload


def test_status_reader_and_watchdog_handle_json_decoder_limits(
    tmp_path, snapshot_beyond_json_nesting,
):
    paths = Paths(root=tmp_path)
    paths.ensure()
    digits = sys.int_info.str_digits_check_threshold
    payloads = (
        snapshot_beyond_json_nesting,
        b'{"value":' + b"9" * (digits + 1) + b"}",
    )
    previous_limit = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(digits)
    try:
        for payload in payloads:
            paths.status_file.write_bytes(payload)
            assert status.read_status(paths, max_age=180) is None
            assert status.read_status(paths, max_age=float("inf")) is None
            status.set_watchdog_failure(paths, None)
            assert paths.status_file.read_bytes() == payload

            status.set_watchdog_failure(paths, 123.0)
            assert status.read_status(paths, max_age=float("inf")) == {
                "watchdog": {"tick_failed_at": 123.0},
            }
    finally:
        sys.set_int_max_str_digits(previous_limit)


def test_read_status_accepts_legacy_timestamps(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    snapshot = {"updated": str(time.time()), "state": "HEALTHY"}
    status.write_status(paths, snapshot)
    assert status.read_status(paths, max_age=180) == snapshot

    del snapshot["updated"]
    status.write_status(paths, snapshot)
    assert status.read_status(paths, max_age=180) is None
    assert status.read_status(paths, max_age=float("inf")) == snapshot


@pytest.mark.parametrize(("offset", "fresh"), [(1, False), (0, True), (-180, True), (-181, False)])
def test_read_status_checks_both_ends_of_the_timestamp_window(tmp_path, monkeypatch, offset, fresh):
    paths = Paths(root=tmp_path)
    paths.ensure()
    now = 1_800_000_000.0
    monkeypatch.setattr(status.time, "time", lambda: now)
    snapshot = {"updated": now + offset, "state": "HEALTHY"}
    status.write_status(paths, snapshot)
    before = paths.status_file.read_bytes()
    assert status.read_status(paths, max_age=180) == (snapshot if fresh else None)
    assert status.read_status(paths, max_age=float("inf")) == (snapshot if offset <= 0 else None)
    assert paths.status_file.read_bytes() == before


@pytest.mark.parametrize("fields", [
    {"xray": "unavailable"}, {"members": {"tag": "proxy-a"}}, {"spares": [1]},
    {"members": [{"tag": 1}]}, {"spares": [{"tag": ""}]}, {"spares": [{"name": "A"}]},
])
def test_read_status_ignores_invalid_server_sections(tmp_path, fields):
    paths = Paths(root=tmp_path)
    paths.ensure()
    status.write_status(paths, {"updated": time.time(), **fields})
    before = paths.status_file.read_bytes()
    assert status.read_status(paths, max_age=180) is None
    assert status.read_status(paths, max_age=float("inf")) is None
    assert paths.status_file.read_bytes() == before


def test_read_status_preserves_spares_with_missing_or_invalid_measurements(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    now = time.time()
    old = {"tag": "old", "verdict": "FROZEN", "bytes": 1024}
    complete = {"tag": "zero", "verdict": "OK", "bytes": 0, "seconds": 0, "scanned": now}
    empty = {"tag": "empty", "seconds": None, "scanned": None, "verdict": None}
    damaged = {"tag": "broken", "bytes": "bad", "seconds": float("inf"),
               "scanned": 1e30, "delay_ms": -1, "verdict": []}
    snapshot = {"updated": now, "spares": [old, complete, empty, damaged]}
    status.write_status(paths, snapshot)
    before = paths.status_file.read_bytes()
    expected = {**snapshot, "spares": [old, complete, empty, {"tag": "broken"}]}
    assert status.read_status(paths, max_age=180) == expected
    assert status.read_status(paths, max_age=float("inf")) == expected
    assert paths.status_file.read_bytes() == before


def test_read_status_keeps_valid_member_measurements_and_selected_tags(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    now = time.time()
    old = {"tag": "old"}
    valid = {"tag": "live", "alive": True, "delay_ms": 0, "speed_mbps": "8.5", "speed_ts": now}
    damaged = {"tag": "bad", "alive": "yes", "delay_ms": -1, "speed_mbps": "NaN",
               "dead_since": {}, "speed_ts": 1e30}
    for selected, expected_tags in ((["live", {}, "", None, "old"], ["live", "old"]),
                                    (True, []), (None, None)):
        snapshot = {"updated": now, "members": [old, valid, damaged], "selecting": selected}
        status.write_status(paths, snapshot)
        before = paths.status_file.read_bytes()
        expected = {**snapshot, "members": [old, valid, {"tag": "bad"}], "selecting": expected_tags}
        assert status.read_status(paths, max_age=180) == expected
        assert status.read_status(paths, max_age=float("inf")) == expected
        assert paths.status_file.read_bytes() == before


def test_read_status_preserves_independent_route_summaries(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    now = time.time()
    pin = {"tag": "proxy-pinned", "until": now + 600, "down": now}
    main = {"tag": "proxy-main", "mbps": "8.5", "since": now}
    reserve = {"tag": "spare-reserve", "cost": "2.5"}
    cases = (
        ({"pin": pin, "main": main, "reserve": reserve}, {}),
        ({"pin": {**pin, "until": 1e30}, "main": main, "reserve": [reserve]},
         {"pin": None, "reserve": None}),
        ({"pin": pin, "main": {**main, "mbps": "bad", "since": "bad", "name": []},
          "reserve": {**reserve, "cost": "NaN"}},
         {"main": {"tag": "proxy-main"}, "reserve": None}),
        ({"pin": {"tag": "proxy-pinned"}, "main": {"name": "untagged"}, "reserve": reserve},
         {"main": None}),
    )
    for fields, changes in cases:
        snapshot = {"updated": now, "state": "HEALTHY", **fields}
        status.write_status(paths, snapshot)
        before = paths.status_file.read_bytes()
        assert status.read_status(paths, max_age=180) == {**snapshot, **changes}
        assert status.read_status(paths, max_age=float("inf")) == {**snapshot, **changes}
        assert paths.status_file.read_bytes() == before


@pytest.mark.parametrize(("fields", "valid"), [
    ({"capture": []}, False),
    ({"capture": "loaded"}, False),
    ({"singbox": False}, False),
    ({"singbox": ["active"]}, False),
    ({"capture": None, "singbox": None}, True),
    ({"capture": {"mode": "off"}, "singbox": {"installed": True}}, True),
])
def test_read_status_checks_optional_runtime_sections(tmp_path, fields, valid):
    paths = Paths(root=tmp_path)
    paths.ensure()
    snapshot = {"updated": time.time(), **fields}
    status.write_status(paths, snapshot)
    before = paths.status_file.read_bytes()
    expected = snapshot if valid else None
    assert status.read_status(paths, max_age=180) == expected
    assert status.read_status(paths, max_age=float("inf")) == expected
    assert paths.status_file.read_bytes() == before


@pytest.mark.parametrize("capture", [
    {"mode": "bad"},
    {"mode": "on", "loaded": "true"},
    {"mode": "on", "bypass": "192.168.50.20"},
    {"mode": "on", "bypass": ["192.168.50.20", {}]},
    {"mode": "on", "lifecycle_reason": []},
])
def test_read_status_keeps_status_when_capture_details_are_damaged(tmp_path, capture):
    paths = Paths(root=tmp_path)
    paths.ensure()
    snapshot = {"updated": time.time(), "state": "HEALTHY", "capture": capture}
    status.write_status(paths, snapshot)
    before = paths.status_file.read_bytes()
    assert status.read_status(paths, max_age=180) == {**snapshot, "capture": None}
    assert status.read_status(paths, max_age=float("inf")) == {**snapshot, "capture": None}
    assert paths.status_file.read_bytes() == before


@pytest.mark.parametrize(("quota", "valid"), [
    (None, True),
    ({"old": {"download": 1.5e9, "expire": None}, "free": {}}, True),
    ({"main": {"upload": 1, "download": 2, "total": 10, "expire": 1_900_000_000}}, True),
    ([], False),
    ({"main": None}, False),
    ({"main": {"total": "100"}}, False),
    ({"main": {"upload": True}}, False),
    ({"main": {"download": float("inf")}}, False),
    ({"main": {"total": float("nan")}}, False),
    ({"main": {"upload": 10**400}}, False),
    ({"main": {"upload": 10**400, "download": -(10**400)}}, False),
    ({"main": {"upload": 1e308, "download": 1e308}}, False),
    ({"main": {"expire": 1e30}}, False),
])
def test_read_status_checks_subscription_quota(tmp_path, quota, valid):
    paths = Paths(root=tmp_path)
    paths.ensure()
    snapshot = {"updated": time.time(), "quota": quota}
    status.write_status(paths, snapshot)
    before = paths.status_file.read_bytes()
    expected = snapshot if valid else None
    assert status.read_status(paths, max_age=180) == expected
    assert status.read_status(paths, max_age=float("inf")) == expected
    assert paths.status_file.read_bytes() == before


@pytest.mark.parametrize(("fields", "valid"), [
    ({"subscriptions": None, "sub_errors": None}, True),
    ({"subscriptions": [{"name": "old"}], "sub_errors": {"old": None}}, True),
    ({"subscriptions": [{"name": ""}]}, True),
    ({"subscriptions": [{"name": "main", "limited": True, "cache_reason": "offline",
                         "last_ok_ts": 1_800_000_000}],
      "sub_errors": {"main": {"error": "offline"}}}, True),
    ({"subscriptions": {"name": "main"}}, False),
    ({"subscriptions": [None]}, False),
    ({"subscriptions": [{"limited": True}]}, False),
    ({"subscriptions": [{"name": []}]}, False),
    ({"subscriptions": [{"name": "main", "limited": "no"}]}, False),
    ({"subscriptions": [{"name": "main", "cache_reason": ["offline"]}]}, False),
    ({"subscriptions": [{"name": "main", "last_ok_ts": 1e30}]}, False),
    ({"sub_errors": ["offline"]}, False),
    ({"sub_errors": {"main": "offline"}}, False),
    ({"sub_errors": {"main": {"error": True}}}, False),
])
def test_read_status_checks_subscription_diagnostics(tmp_path, fields, valid):
    paths = Paths(root=tmp_path)
    paths.ensure()
    snapshot = {"updated": time.time(), **fields}
    status.write_status(paths, snapshot)
    before = paths.status_file.read_bytes()
    expected = snapshot if valid else None
    assert status.read_status(paths, max_age=180) == expected
    assert status.read_status(paths, max_age=float("inf")) == expected
    assert paths.status_file.read_bytes() == before


def test_read_status_keeps_valid_budget_and_ledger_data(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    forecast = {"total_mb": 10, "probes_mb": 8, "scans_mb": 2, "limit_mb": 20, "e2e_mb": 3}
    ledger = {"bytes": 1200, "attempts": 2, "by_purpose": {"scan": {"bytes": 1200}}}
    actual = {"scan_actual_24h": ledger}
    cases = (
        (None, None),
        (["broken"], {}),
        ({**forecast, "speed_mb": None, **actual}, {**forecast, "speed_mb": None, **actual}),
        ({**forecast, "warnings": "broken", **actual}, actual),
        ({**forecast, "quota_share": {"paid": float("nan")}, **actual}, actual),
        ({**forecast, "probe_bytes": 10**400, **actual}, actual),
        ({**forecast, "scan_actual_24h": {**ledger, "bytes": "bad"}}, forecast),
        ({**forecast, "scan_actual_24h": {**ledger, "quota_bytes": []}}, forecast),
        ({**forecast, "scan_actual_24h": {**ledger, "by_purpose": {"scan": None}}}, forecast),
    )
    for budget, expected in cases:
        snapshot = {"updated": time.time(), "daemon": True, "budget": budget}
        status.write_status(paths, snapshot)
        before = paths.status_file.read_bytes()
        for max_age in (180, float("inf")):
            assert status.read_status(paths, max_age) == {**snapshot, "budget": expected}
        assert paths.status_file.read_bytes() == before


def test_read_status_keeps_valid_network_observations(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    now = time.time()
    active = {"host": "probe.example", "url": "https://probe.example/a", "ok": 2}
    old = {"host": "old.example", "errors": 1}
    responder = {"entry": "tls://192.0.2.1", "ok": True}
    failed = {"entry": "tls://192.0.2.2", "ok": False, "ms": 0}
    cases = (
        (
            {"probe_hosts": {"current": active["url"], "hosts": [
                active, None, old, {"host": "broken", "paused_until": "tomorrow"},
            ]}, "resolvers": {"ts": now, "results": [
                responder, {"entry": "unknown"}, failed, {"entry": "broken", "ok": "no"},
            ]}},
            {"probe_hosts": {"current": active["url"], "hosts": [active, old]},
             "resolvers": {"ts": now, "results": [responder, failed]}},
        ),
        (
            {"probe_hosts": {"current": [], "hosts": "broken"}, "resolvers": ["broken"]},
            {"probe_hosts": {"hosts": []}, "resolvers": {}},
        ),
    )
    for fields, expected in cases:
        snapshot = {"updated": now, "state": "HEALTHY", **fields}
        status.write_status(paths, snapshot)
        before = paths.status_file.read_bytes()
        assert status.read_status(paths, max_age=180) == {**snapshot, **expected}
        assert status.read_status(paths, max_age=float("inf")) == {**snapshot, **expected}
        assert paths.status_file.read_bytes() == before


def test_read_status_keeps_valid_events_in_order(tmp_path):
    paths = Paths(root=tmp_path)
    paths.ensure()
    now = time.time()
    valid = [
        {"ts": now, "kind": "apply", "detail": "current"},
        {"kind": "rotation", "detail": "legacy"},
        {"ts": None, "kind": "probe", "detail": "no timestamp"},
    ]
    bad_ts = ("old", True, float("inf"), float("nan"), 1e30)
    damaged = [
        {"kind": "apply", "detail": "damaged", "ts": ts} for ts in bad_ts
    ] + [None, {"kind": "missing detail"}, {"kind": 1, "detail": "invalid kind"}]
    for rows, expected in ((None, None), ({"bad": "section"}, []),
                           ([valid[0], *damaged, *valid[1:]], valid)):
        snapshot = {"updated": now, "state": "HEALTHY", "events": rows}
        status.write_status(paths, snapshot)
        before = paths.status_file.read_bytes()
        for max_age in (180, float("inf")):
            assert status.read_status(paths, max_age) == {**snapshot, "events": expected}
        assert paths.status_file.read_bytes() == before


def test_status_shows_multipliers_the_reserve_and_the_quota_spent_with_multipliers(
    tmp_path, monkeypatch
):
    """Безлимитные участники, лимитированные запасные с множителями и резервный выход."""
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    rows = [
        ("aaaa1111", "proxy-nl-aaaa", "proxy", "NL безлимит", "free"),
        ("bbbb2222", "spare-de-bbbb", "spare", "x10 🛜 Германия", "paid"),
        ("cccc3333", "spare-fi-cccc", "spare", "Финляндия", "paid"),
        ("dddd4444", "spare-se-dddd", "spare", "Швеция", "free"),
    ]
    store = Store(paths.db_file)
    store.replace_nodes([
        {"fingerprint": fp, "tag": tag, "role": role, "name": name, "source": source,
         "address": "203.0.113.1", "port": 443, "updated": 0}
        for fp, tag, role, name, source in rows
    ])
    store.set_meta("quota", json.dumps({
        "paid": {"upload": 0, "download": 2 * 10**12, "total": 3 * 10**12},
        "free": {"upload": 0, "download": 10**9, "total": 0},
    }))
    store.close()
    applied = {"routing": {"balancers": [{"tag": "auto", "fallbackTag": "spare-fi-cccc"}]}}
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    cfg = Config()
    cfg.subscriptions = [Subscription(name="paid", url="https://203.0.113.9/a"),
                         Subscription(name="free", url="https://203.0.113.9/b"),
                         Subscription(name="silent", url="https://203.0.113.9/c")]
    view = [
        NodeInfo(fp, tag, tag.replace(role, "probe"), 20001 + index, role)
        for index, (fp, tag, role, _name, _source) in enumerate(rows)
    ]
    snapshot = status.collect_status(cfg, paths, view, observatory={}, xray_ok=True)
    spares = {spare["tag"]: spare for spare in snapshot["spares"]}
    assert spares["spare-de-bbbb"]["cost"] == 10.0 and spares["spare-de-bbbb"]["limited"]
    assert spares["spare-fi-cccc"]["reserve"] and not spares["spare-de-bbbb"]["reserve"]
    assert spares["spare-se-dddd"]["cost"] == 0.0
    assert snapshot["reserve"] == {
        "tag": "spare-fi-cccc", "name": "Финляндия", "source": "paid", "multiplier": 1.0,
        "cost": 1.0,
    }
    assert snapshot["subscriptions"] == [
        {"name": "paid", "limited": True}, {"name": "free", "limited": False},
        {"name": "silent", "limited": False},
    ]
    budget = snapshot["budget"]
    # Участник безлимитный: квоту «paid» тратят дешёвые проверки двух лимитированных
    # запасных — x1 и x10 — по расписанию скана (с 0.2.0 они тоже могут встать в работу).
    expected = status.CHEAP_SCAN_BYTES * 24 * (1 + 10)
    # И замеры скорости кандидатов раз в сутки (speed.spare_hours, 0.1.18): x1 качает 3 МБ
    # (speed.spare_mb), x10 — 1 МБ, это 10 МБ квоты.
    expected += 1 * (3 * 1 + 1 * 10) * status.MB
    assert budget["quota_mb"] == {"paid": round(expected / status.MB, 1)}
    assert budget["quota_share"]["paid"] < 0.2 and budget["cheap"] == 2  # 15 МБ в сутки
    assert budget["spares"] == 3  # по расписанию — все три: безлимитный и два дешёвым запросом

    text = status.render_status(snapshot)
    assert "x10 🛜 Германия [x10]" in text and "Финляндия [x1] [xray]  ← резервный выход" in text
    assert "NL безлимит [x" not in text.replace("[xray]", "") and "Швеция [x" not in text.replace(
        "[xray]", "")
    assert "Резервный выход: spare-fi-cccc «Финляндия» (x1)" in text
    assert "Квота «paid»: израсходовано 2000.0 ГБ из 3000.0 ГБ, осталось 1000.0 ГБ" in text
    assert "Квота «free»: израсходовано 1.0 ГБ, лимита нет — безлимитная" in text
    assert "Подписка «silent»: безлимитная" in text


def test_quota_spend_counts_probes_through_limited_members_with_multipliers():
    """Безлимитных нет: участники — лимитированные x10, их пробует ядро и замеряет демон
    (загрузкой 1 МБ); квоту это тратит вдесятеро, а 10 % остатка — повод предупредить."""
    cfg = Config()
    members = [{"fingerprint": f"aaaa000{i}", "source": "paid", "cost": 10.0}
               for i in range(2)]
    spares = [{"fingerprint": "bbbb0000", "source": "paid", "cost": 10.0, "reserve": False}]
    plan = status.scan_plan(cfg, members, spares)
    assert plan.cheap == spares and plan.full == [] and plan.candidates == []
    size = 57_620
    spend = status.quota_spend(cfg, plan, size)
    probes = 2 * size * 86400 / 30 + size * 86400 / cfg.watchdog.interval_s
    scans = status.CHEAP_SCAN_BYTES * 24
    # Замеры по 1 МБ: два участника — раз в speed.limited_hours (6 ч, 4 раза в сутки),
    # запасной — раз в speed.spare_hours (сутки; запасные лимитированных подписок тоже
    # замеряются, issue #1).
    measures = (2 * 4 + 1) * 1 * status.MB
    assert spend == {"paid": int((probes + scans + measures) * 10)}
    budget = status.probe_budget(cfg, 2, 0, size, cheap=1)
    quotas = {"paid": {"upload": 0, "download": 0, "total": 3 * 10**12}}
    share = status.quota_share(budget, quotas, spend)["paid"]
    assert share == round(100.0 * spend["paid"] * 30 / (3 * 10**12), 1)
    tight = {"paid": {"upload": 0, "download": 3 * 10**12 - 10**10, "total": 3 * 10**12}}
    (warning,) = status.budget_warnings(cfg, budget, tight, spend)
    assert warning.startswith("расход квоты на проверки ~") and "«paid»" in warning
    assert status.budget_warnings(cfg, budget, quotas, spend) == []


def test_status_line_says_capture_waits_for_the_inbound():
    capture = {"mode": "on", "lan_if": "", "lan": False, "local": True, "bypass": [],
               "tun": True, "loaded": True,
               "inbound_missing": "в применённом конфиге Xray нет inbound tun-in для "
                                  "интерфейса xgwtun0"}
    line = status.render_capture(capture)
    assert line.startswith("Перехват: НЕ ВКЛЮЧЁН (ожидание применения inbound в Xray) — ")
    assert "tun-in" in line and "трафик идёт напрямую" in line and "xgw apply --now" in line
    # Перехват снят человеком — про inbound говорить незачем.
    assert "СНЯТ (xgw disable)" in status.render_capture({**capture, "mode": "off"})
    assert status.render_capture({**capture, "inbound_missing": ""}) == (
        "Перехват: включён — эта машина через TUN")


def test_status_renders_capture_without_legacy_details():
    assert status.render_capture({"mode": "on", "lan": True}) == "Перехват: включён — сеть"
    assert status.render_capture({"mode": "on", "capture_failed": True}) == (
        "Перехват: ошибка восстановления правил"
    )


def test_status_shows_the_node_summary_and_the_probe_url_warning():
    assert status.render_nodes({}) == ""
    summary = {"members": 5, "spares": 65, "dropped": 4, "duplicates": 12, "excluded": 0,
               "dns": 2}
    line = status.render_nodes(summary)
    assert line.startswith(
        "Узлов: 5 активных, 65 запасных (отброшено 4 недоступных/служебных, "
        "схлопнуто 12 дублей)")
    assert "из отброшенных 2 — домен не разрешается" in line
    assert "отключено или убрано в панели: 3" in status.render_nodes({**summary, "excluded": 3})

    warning = "Внимание: пробы всех серверов падают — вероятно, недоступен сам probe.url (HTTP 403)"
    snapshot = {
        "daemon": True, "state": "PROBE_TARGET_UNREACHABLE", "action": "…", "since": None,
        "xray": {"ok": True, "version": "26.3.27"}, "members": [], "spares": [],
        "nodes": summary, "probe_target": warning,
    }
    text = status.render_status(snapshot)
    assert warning in text and "Узлов: 5 активных, 65 запасных" in text


def test_status_shows_the_capture_lifecycle_from_the_daemon():
    capture = {"mode": "on", "lan_if": "lan0", "lan": True, "local": True, "bypass": [],
               "loaded": True}
    assert status.render_lifecycle(capture) == ""  # демон её не писал
    assert status.render_lifecycle({**capture, "lifecycle": "connected"}) == (
        "Сейчас: перехват работает — трафик идёт через VPN"
    )
    assert status.render_lifecycle(
        {**capture, "lifecycle": "blocked", "lifecycle_reason": "Xray не отвечает"}
    ) == "Сейчас: перехват заблокирован — Xray не отвечает; мимо VPN ничего не уходит"
    text = status.render_status({"capture": {**capture, "lifecycle": "connecting"}, "xray": {}})
    assert "Сейчас: перехват подключается" in text


# --- п. 347, A-02: pid-файл и идентичность процесса ------------------------------------------


@pytest.fixture()
def stranger():
    """Посторонний живой процесс: его номер оказался в pid-файле."""
    kill = os.kill  # подмена в signals снимается позже этой фикстуры
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    time.sleep(0.2)  # exec прошёл
    yield proc
    with contextlib.suppress(ProcessLookupError):
        kill(proc.pid, signal.SIGKILL)
    proc.wait(timeout=5)


@pytest.fixture()
def signals(monkeypatch):
    """Какие сигналы ушли бы процессам (kill и pidfd_send_signal)."""
    sent: list[int] = []
    monkeypatch.setattr(service_module.os, "kill", lambda pid, number: sent.append(number))
    monkeypatch.setattr(service_module.signal, "pidfd_send_signal",
                        lambda fd, number: sent.append(number))
    return sent


def _with_pid(tmp_path, proc, binary=sys.executable):
    service = PidfileXrayService(binary, tmp_path / "config.json", tmp_path / "xray.pid", grace=1)
    service.pid_file.write_text(f"{proc.pid}\n", encoding="ascii")
    return service


def test_reused_pid_with_another_start_time_gets_no_signal(tmp_path, stranger, signals):
    service = _with_pid(tmp_path, stranger)
    identity = asdict(service_module.process_identity(stranger.pid))
    service.identity_file.write_text(
        json.dumps({**identity, "start_ticks": identity["start_ticks"] + 1}), encoding="ascii")
    assert not service.is_active()
    service.stop()
    assert signals == [] and stranger.poll() is None
    assert not service.pid_file.exists() and not service.identity_file.exists()


def test_old_pidfile_of_another_program_gets_no_signal(tmp_path, stranger, signals):
    service = _with_pid(tmp_path, stranger, binary=shutil.which("true"))
    assert not service.is_active()
    service.stop()
    assert signals == [] and stranger.poll() is None


def test_old_pidfile_of_the_same_program_is_stopped(tmp_path, stranger):
    service = _with_pid(tmp_path, stranger)
    assert service.is_active()
    service.stop()
    stranger.wait(timeout=5)
    assert not service.pid_file.exists()


def test_unknown_identity_blocks_signal_and_second_start(tmp_path, stranger, signals, monkeypatch):
    service = _with_pid(tmp_path, stranger)

    def unknown(_pid):
        raise service_module.IdentityUnknown("нет прав")

    monkeypatch.setattr(service_module, "process_identity", unknown)
    assert not service.is_active()
    with pytest.raises(XrayServiceError, match="не удалось проверить"):
        service.stop()
    with pytest.raises(XrayServiceError, match="второй экземпляр"):
        service.start()
    assert signals == [] and service.pid_file.exists()


def test_process_gone_before_pidfd_is_not_signalled(stranger, signals, monkeypatch):
    expected = service_module.process_identity(stranger.pid)

    def gone(_pid):
        raise ProcessLookupError

    monkeypatch.setattr(service_module.os, "pidfd_open", gone)
    monkeypatch.setattr(service_module, "process_identity", lambda pid: None)
    assert service_module.send_signal(expected, signal.SIGTERM) is False
    assert signals == []


def test_identity_is_rechecked_after_pidfd_opens(stranger, signals):
    expected = service_module.process_identity(stranger.pid)
    wrong = service_module.ProcessIdentity(
        expected.pid, expected.start_ticks + 1, expected.exe_dev, expected.exe_ino)
    assert service_module.send_signal(wrong, signal.SIGTERM) is False
    assert signals == []
    assert service_module.send_signal(expected, signal.SIGTERM) is True
    assert signals == [signal.SIGTERM]


def test_zombie_has_no_identity():
    proc = subprocess.Popen([sys.executable, "-c", "pass"])
    deadline = time.monotonic() + 5
    while service_module.process_identity(proc.pid) is not None and time.monotonic() < deadline:
        time.sleep(0.05)  # не снят wait(): зомби
    assert service_module.process_identity(proc.pid) is None
    proc.wait(timeout=5)


def test_start_records_identity_and_own_child_is_reaped(tmp_path, fake_xray):
    service = PidfileXrayService(sys.executable, tmp_path / "config.json", tmp_path / "xray.pid",
                                 grace=3)
    service.start()
    child = service._proc
    recorded = json.loads(service.identity_file.read_text(encoding="ascii"))
    assert recorded["pid"] == child.pid and service.is_active()
    service.stop()
    assert child.returncode is not None and service._proc is None
    assert not service.identity_file.exists()


def test_media_status_line():
    assert status.render_media({"state": "off"}) == "" and status.render_media({}) == ""
    assert "ждёт свежих замеров" in status.render_media({"state": "waiting_for_samples"})
    assert "НЕ ПОДТВЕРЖДЕНО" in status.render_media({"state": "degraded"})
    line = status.render_media({"state": "best", "tags": ["proxy-de-1"], "samples": [
        {"tag": "proxy-de-1", "mbps": 18.0, "age_s": 720}]})
    assert line == "YouTube: отдельный выход для видео — proxy-de-1 (18 Мбит/с, замер 12 мин назад)"
