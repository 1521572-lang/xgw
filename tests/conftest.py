import json
import logging
import os
import sys
import time
import types
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import pytest  # noqa: E402

GOLDEN_DIR = Path(__file__).parent / "fixtures" / "golden"
PORTABLE = False
PORTABLE_TESTS = {"test_desync_schema.py", "test_zapret2_panel.py", "test_geodat.py",
                  "test_gui_server_data.py", "test_desync_experiment.py", "test_desync_worker.py",
                  "test_desync_standalone.py", "test_desync_shadow.py", "test_desync_cache.py",
                  "test_desync_event_socket.py", "test_desync_tournament.py",
                  "test_desync_flowseal.py", "test_desync_route_evidence.py",
                  "test_youtube_telemetry.py", "test_zapret2.py", "test_zapret2_management.py",
                  "test_selective_probe_watch.py", "test_desync_jobs.py",
                  "test_desync_monitor_budget.py", "test_desync_monitor_expiry.py",
                  "test_desync_monitor_recovery.py",
                  "test_desync_monitor_policy.py", "test_desync_monitor_queue.py",
                  "test_desync_vpn_control.py", "test_desync_lan_control.py",
                  "test_selective_admission.py", "test_standalone_cdn_compare.py",
                  "test_acceptance_gate.py", "test_freepool_stats.py",
                  "test_freepool_sources.py", "test_freepool_candidates.py",
                  "test_freepool_background.py"}


@pytest.fixture(scope="session")
def qapp():
    """Keep the same Qt runtime when pytest moves between UI modules."""
    widgets = pytest.importorskip("PyQt6.QtWidgets")
    return widgets.QApplication.instance() or widgets.QApplication([])


@pytest.fixture
def close_qt(qapp):
    """Close test-owned Qt objects before the next test can change app-wide state."""
    from PyQt6 import QtCore, sip

    def close(owner, *owned):
        try:
            if not sip.isdeleted(owner):
                owner.close()
        finally:
            for obj in (owner, *owned):
                if not sip.isdeleted(obj):
                    obj.deleteLater()
                    QtCore.QCoreApplication.sendPostedEvents(obj, QtCore.QEvent.Type.DeferredDelete)

    return close


def pytest_addoption(parser):
    parser.addoption("--portable", action="store_true", help="Run only OS-free batch-1 tests")


def _forbidden(*args, **kwargs):
    raise AssertionError("portable tests must not call OS/network operations")


def pytest_configure(config):
    global PORTABLE
    PORTABLE = config.getoption("--portable")
    if PORTABLE:
        if not config.args or any(Path(arg.split("::")[0]).name not in PORTABLE_TESTS
                                  for arg in config.args):
            pytest.exit("--portable requires explicit batch-1 test filenames", returncode=4)
        # Import-only stubs; attempting a Linux operation fails, never succeeds silently.
        if sys.platform == "win32":
            for name, methods in (("fcntl", ("flock",)), ("pwd", ("getpwnam", "getpwuid")),
                                  ("grp", ("getgrnam", "getgrgid"))):
                module = types.ModuleType(name)
                for method in methods:
                    setattr(module, method, _forbidden)
                if name == "fcntl":
                    module.LOCK_EX, module.LOCK_NB, module.LOCK_UN = 2, 4, 8
                sys.modules[name] = module
    elif not sys.platform.startswith("linux"):
        pytest.exit("системные тесты XGW требуют Linux (шлюз Ubuntu 24.04 LTS)", returncode=4)


@pytest.fixture(autouse=True)
def _portable_guard(monkeypatch):
    if PORTABLE:
        monkeypatch.setattr("subprocess.Popen", _forbidden)
        monkeypatch.setattr("os.system", _forbidden)
        monkeypatch.setattr("socket.create_connection", _forbidden)
        monkeypatch.setattr("socket.socket.connect", _forbidden)
        monkeypatch.setattr("socket.socket.connect_ex", _forbidden)
        monkeypatch.setattr("xgw.net.cmd.run", _forbidden)


@pytest.fixture(autouse=True)
def _isolate_xgw_logging(monkeypatch):
    """Return the application logger and registered secrets to their pre-test state."""
    from xgw import log

    logger = logging.getLogger("xgw")
    handlers, level, propagate = logger.handlers[:], logger.level, logger.propagate
    monkeypatch.setattr(log, "_secrets", set())
    yield
    for handler in logger.handlers:
        if handler not in handlers:
            handler.close()
    logger.handlers[:] = handlers
    logger.setLevel(level)
    logger.propagate = propagate


@pytest.fixture(autouse=True)
def _no_github(monkeypatch):
    """Тесты не ходят на GitHub: забытая подмена не должна скачать релиз Xray или sing-box."""
    if PORTABLE:
        return
    monkeypatch.setattr(
        "xgw.xraycore.binary.RELEASES_API", "http://127.0.0.1:9/tests-must-not-reach-github"
    )
    monkeypatch.setattr(
        "xgw.sbcore.binary.RELEASES_API", "http://127.0.0.1:9/tests-must-not-reach-github"
    )


@pytest.fixture(autouse=True)
def _no_core_check(monkeypatch):
    """Демон в тестах сам не проверяет выпуски ядер на GitHub (фоновый поток): её включают
    тесты обновления ядер (test_cores.py)."""
    if not PORTABLE:
        monkeypatch.setattr("xgw.daemon.CORES_FIRST_CHECK", float("inf"))


@pytest.fixture(autouse=True)
def _no_singbox_from_env(monkeypatch):
    """Настоящий sing-box из окружения нужен только живым тестам и стендам: они читают
    XGW_SINGBOX_BIN при импорте модуля и передают его сами. Остальные тесты не должны
    находить его через find_binary и пытаться запустить службу xgw-singbox."""
    monkeypatch.delenv("XGW_SINGBOX_BIN", raising=False)


@pytest.fixture(autouse=True)
def _no_panel(monkeypatch):
    """`xgw run` в тестах не открывает порт панели; сама панель проверяется в test_panel."""
    if not PORTABLE:
        monkeypatch.setattr("xgw.cli._sync_panel", lambda panel, *args, **kwargs: None)


@pytest.fixture(autouse=True)
def _no_nfqws2(monkeypatch):
    """Универсальный движок включают только его тесты с поддельным runtime."""
    if not PORTABLE:
        monkeypatch.setattr("xgw.nfqws2.find_installation", lambda cfg: None)


@pytest.fixture(autouse=True)
def _no_host_conncheck(monkeypatch):
    """Проверка связности в тестах читает NetworkManager только через переданный runner."""
    if PORTABLE:
        return
    from xgw.net import conncheck

    host_runner = conncheck.cmd.run
    target = conncheck.nm_target

    def isolated_target(run=host_runner):
        return None if run is host_runner else target(run)

    monkeypatch.setattr(conncheck, "nm_target", isolated_target)


@pytest.fixture(scope="session")
def _empty_sys_net(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("sys-class-net")


@pytest.fixture(autouse=True)
def _no_docker(monkeypatch, _empty_sys_net):
    """Мостов Docker «нет»: результат тестов не должен зависеть от того, стоит ли Docker на
    машине, где они идут (отчёт 0.1.4, G2). Тесты контейнеров задают свой каталог."""
    if not PORTABLE:
        monkeypatch.setattr("xgw.net.lan.SYS_NET", _empty_sys_net)


@pytest.fixture(autouse=True)
def _no_dns(monkeypatch):
    """Для сборки недоступны прямой DNS и системный Xray. Тесты туннельного DNS
    сами подставляют вход и ответ. Кэш и карантин очищаются между тестами."""
    if PORTABLE:
        yield
        return
    from xgw import engine, fetch

    def offline(name, bootstrap, mark):
        raise fetch.ResolveError(f"тесты не ходят в DNS ({name})")

    monkeypatch.setattr(engine, "resolve_domain", offline)
    monkeypatch.setattr(engine, "healthy_http_in", lambda _cfg: None)
    engine.forget_quarantine()
    engine._hosts_cache.clear()
    yield
    engine.forget_quarantine()
    engine._hosts_cache.clear()


@pytest.fixture
def snapshot_beyond_json_nesting() -> bytes:
    """Return a fresh-looking status document the current JSON decoder rejects."""
    header = json.dumps({"updated": time.time(), "daemon": True, "xray": {"ok": True}})
    for depth in (16_384, 32_768, 65_536, 131_072):
        payload = header[:-1] + ',"extra":' + "[" * depth + "0" + "]" * depth + "}"
        try:
            json.loads(payload)
        except RecursionError:
            return payload.encode("utf-8")
    pytest.fail("JSON decoder accepted all tested nesting depths in the status fixture")


REGEN = os.environ.get("XGW_REGEN_GOLDEN") == "1"


def golden(name: str, payload) -> object:
    """Сверяет payload с golden-файлом; при XGW_REGEN_GOLDEN=1 перезаписывает его."""
    path = GOLDEN_DIR / name
    if REGEN:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        path.write_text(text, encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))
