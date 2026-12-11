"""Замер скорости (watch/speed.py) и загрузка с пределом по объёму и времени — на локальных
фейковых серверах; правила выбора основного; счётчики трафика Xray."""

import socket
import threading
import time
from types import SimpleNamespace

import pytest

from xgw.config import Config
from xgw.watch import speed
from xgw.watch.checks import http_get_via_proxy
from xgw.xraycore.metrics import proxy_traffic

MB = 1_000_000


class Origin(threading.Thread):
    """Локальный «прокси»: на запрос с «/forbidden» в адресе отвечает 403, на остальные —
    телом size байт кусками chunk с паузой pause между ними."""

    def __init__(self, size: int, chunk: int = 65536, pause: float = 0.0):
        super().__init__(daemon=True)
        self.size, self.chunk, self.pause = size, chunk, pause
        self.paths: list[str] = []
        self.stopped = threading.Event()
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(8)
        self.sock.settimeout(0.2)
        self.port = self.sock.getsockname()[1]
        self.start()

    def run(self):
        while not self.stopped.is_set():
            try:
                conn, _ = self.sock.accept()
            except TimeoutError:
                continue
            except OSError:
                return
            self._serve(conn)

    def close(self):
        self.stopped.set()
        self.join(timeout=5)
        self.sock.close()
        assert not self.is_alive(), "speed fixture did not stop"

    def _serve(self, conn: socket.socket):
        try:
            conn.settimeout(2)
            request = conn.recv(65536).decode("latin-1")
            if not request:
                return
            self.paths.append(request.split(" ")[1])
            if "/forbidden" in request.split("\r\n")[0]:
                conn.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
                return
            conn.sendall(f"HTTP/1.1 200 OK\r\nContent-Length: {self.size}\r\n\r\n".encode())
            left = self.size
            while left > 0 and not self.stopped.is_set():
                part = min(self.chunk, left)
                conn.sendall(b"x" * part)
                left -= part
                if self.pause:
                    self.stopped.wait(self.pause)
        except OSError:
            pass
        finally:
            conn.close()


@pytest.fixture()
def origin():
    servers: list[Origin] = []

    def factory(*args, **kwargs) -> Origin:
        server = Origin(*args, **kwargs)
        servers.append(server)
        return server

    yield factory
    for server in servers:
        server.close()


def _cfg(url: str, fallback: str = "", *, max_mb: int = 2, max_seconds: int = 8) -> Config:
    cfg = Config()
    cfg.speed.url, cfg.speed.url_fallback = url, fallback
    cfg.speed.max_mb, cfg.speed.max_seconds = max_mb, max_seconds
    return cfg


def test_download_stops_at_max_bytes_and_counts_as_ok(origin):
    server = origin(10 * MB)
    result = http_get_via_proxy(
        "127.0.0.1", server.port, "http://speed.example/file", max_bytes=MB, timeout=5,
    )
    assert result.ok and MB <= result.downloaded < 10 * MB
    assert result.body_seconds > 0


def test_download_stops_at_max_body_seconds(origin):
    server = origin(10 * MB, chunk=16384, pause=0.05)  # ~320 КБ/с — 10 МБ не успеть
    started = time.monotonic()
    result = http_get_via_proxy(
        "127.0.0.1", server.port, "http://speed.example/file", max_body_seconds=1.0, timeout=5,
    )
    assert result.ok and 0 < result.downloaded < 10 * MB
    assert result.body_time_limited
    assert 1.0 <= result.body_seconds < 2.0 and time.monotonic() - started < 3.0


def test_full_download_reports_body_time(origin):
    server = origin(200_000)
    result = http_get_via_proxy("127.0.0.1", server.port, "http://speed.example/file", timeout=5)
    assert result.ok and result.downloaded == 200_000 and result.body_seconds >= 0


def test_measure_counts_body_throughput(origin):
    server = origin(10 * MB, chunk=65536, pause=0.01)
    node = SimpleNamespace(probe_port=server.port)
    result = speed.measure(node, _cfg("http://speed.example/file"), probe_pass="x")
    assert result.mbps is not None and result.mbps > 0 and not result.error
    assert result.bytes_read >= 2 * MB  # max_mb = 2
    # Скорость — байты тела за время тела.
    assert result.mbps == pytest.approx(result.bytes_read * 8 / result.seconds / MB, rel=0.05)


def test_measure_distinguishes_a_timed_body_from_a_short_file(monkeypatch):
    from xgw.watch.checks import DownloadResult

    result = DownloadResult(ok=True, downloaded=64_000, body_seconds=8)
    monkeypatch.setattr(speed, "http_get_via_proxy", lambda *args, **kwargs: result)
    node, cfg = SimpleNamespace(probe_port=1), _cfg("http://speed.example/file")
    assert speed.measure(node, cfg, probe_pass="x").mbps is None
    result.body_time_limited = True
    assert speed.measure(node, cfg, probe_pass="x").mbps == 0.064
    assert speed.mbps_text(0.016) == "16 кбит/с"


def test_measure_stops_at_the_given_size(origin):
    server = origin(10 * MB, chunk=65536)
    node = SimpleNamespace(probe_port=server.port)
    result = speed.measure(node, _cfg("http://speed.example/file"), probe_pass="x", max_mb=1)
    assert result.mbps is not None and MB <= result.bytes_read < 2 * MB


@pytest.mark.parametrize(("section", "key", "value"), [
    ("speed", "url", "https://speed.example.test/primary"),
    ("speed", "url_fallback", "https://speed.example.test/fallback"),
    ("speed", "max_mb", 15),
    ("speed", "max_seconds", 9),
    ("probe", "user_agent", "example-agent"),
])
def test_measurement_key_tracks_effective_probe_parameters(section, key, value):
    cfg = Config()
    before = speed.measurement_key(cfg, speed.size_mb(cfg, 0.0))
    setattr(getattr(cfg, section), key, value)
    after = speed.measurement_key(cfg, speed.size_mb(cfg, 0.0))
    assert after != before and len(after) == 64
    cfg.speed.unlimited_hours += 1
    cfg.speed.hold_minutes += 1
    assert speed.measurement_key(cfg, speed.size_mb(cfg, 0.0)) == after


def test_limited_servers_download_less():
    """Квоты на замер лимитированного — не больше speed.max_mb, загрузка — не меньше 1 МБ."""
    cfg = Config()  # max_mb = 10
    assert speed.size_mb(cfg, 0.0) == speed.size_mb(cfg, 1.0) == 10
    assert speed.size_mb(cfg, 2.0) == 5 and speed.size_mb(cfg, 10.0) == 1
    assert speed.size_mb(cfg, 50.0) == 1
    assert speed.size_mb(cfg, 100.0) == 0  # x100 — серверы для LTE, не замеряются


def test_spares_download_less_and_classes_have_their_own_period():
    """Issue #1: запасные замеряются тоже — меньшей загрузкой (speed.spare_mb, их десятки);
    безлимитные — раз в speed.unlimited_hours, лимитированные — раз в limited_hours."""
    cfg = Config()  # max_mb = 10, spare_mb = 3
    assert speed.size_mb(cfg, 0.0, spare=True) == 3 and speed.size_mb(cfg, 10.0, spare=True) == 1
    assert speed.size_mb(cfg, 100.0, spare=True) == 0
    # С 0.1.18 безлимитные тоже раз в 6 ч (решение заказчика 24.10.2026, config.Speed).
    assert speed.every_hours(cfg, 0.0) == 6 and speed.every_hours(cfg, 1.0) == 6
    assert speed.every_hours(cfg, 100.0) == 0
    cfg.speed.unlimited_hours = 0
    assert speed.every_hours(cfg, 0.0) == 0 and speed.every_hours(cfg, 10.0) == 6


def test_measure_falls_back_when_the_main_address_refuses(origin):
    server = origin(3 * MB)
    node = SimpleNamespace(probe_port=server.port)
    cfg = _cfg("http://speed.example/forbidden", "http://cdn.example/big.js")
    result = speed.measure(node, cfg, probe_pass="x")
    assert result.mbps is not None
    assert [path.split("/", 3)[-1] for path in server.paths] == ["forbidden", "big.js"]


def test_measure_reports_errors(origin):
    small = origin(100_000)
    node = SimpleNamespace(probe_port=small.port)
    result = speed.measure(node, _cfg("http://speed.example/file"), probe_pass="x")
    assert result.mbps is None and "слишком мал" in result.error

    refused = origin(3 * MB)
    node = SimpleNamespace(probe_port=refused.port)
    result = speed.measure(node, _cfg("http://speed.example/forbidden"), probe_pass="x")
    assert result.mbps is None and "403" in result.error


def _candidate(tag: str, mbps=None, delay=None) -> speed.Candidate:
    return speed.Candidate(tag=tag, key=tag, name=tag.upper(), mbps=mbps, delay_ms=delay)


def test_best_prefers_measured_speed_then_delay():
    assert speed.best([]) is None
    mixed = [_candidate("a", 30), _candidate("b", 90), _candidate("c", None, 10)]
    assert speed.best(mixed).tag == "b"
    assert speed.best([_candidate("a", None, 200), _candidate("b", None, 80)]).tag == "b"
    assert speed.best([_candidate("a", None, None), _candidate("b", None, 80)]).tag == "b"


def test_choose_main_prefers_ready_candidates_and_reports_pending_measurements():
    ready = _candidate("ready", 30)
    cooling = _candidate("cooling", 90)
    unmeasured = _candidate("unmeasured", delay=10)
    candidates = [ready, cooling, unmeasured]
    cooldown = {"ready": 100.0, "cooling": 101.0, "unmeasured": 102.0}

    assert speed.choose_main(candidates, cooldown, 100.0) == (ready, True)
    assert speed.choose_main(candidates[:2], cooldown, 101.0) == (cooling, False)
    assert speed.choose_main([], cooldown, 100.0) == (None, False)


def test_choose_main_uses_previous_exit_even_when_all_candidates_are_cooling():
    fastest = speed.Candidate("fastest", "fastest", mbps=90, country="SE", source="other")
    same_source = speed.Candidate("same", "same", mbps=70, country="DE", source="old")
    same_country = speed.Candidate("country", "country", mbps=40, country="DE", source="new")
    candidates = [fastest, same_source, same_country]
    cooldown = {item.key: 110.0 for item in candidates}

    assert speed.choose_main(candidates, cooldown, 100.0, previous_exit=("DE", "old")) == (
        same_country, False,
    )
    cooldown[fastest.key] = 100.0
    assert speed.choose_main(candidates, cooldown, 100.0, previous_exit=("DE", "old")) == (
        fastest, False,
    )


def test_faster_needs_the_gain():
    main = _candidate("a", 50)
    assert not speed.faster(_candidate("b", 60), main, 30)
    assert speed.faster(_candidate("b", 65), main, 30)
    assert not speed.faster(_candidate("b", None), main, 0)
    assert speed.faster(_candidate("b", 1), _candidate("a", None), 30)  # у основного замера нет
    assert not speed.faster(_candidate("b", 50), main, 0)  # равная скорость — не повод


@pytest.mark.parametrize(("provisional", "elapsed", "mbps", "replace"), [
    (False, 59.5, 65, False),
    (False, 60.0, 65, True),
    (True, 0.0, 65, True),
    (False, 60.0, 64, False),
    (True, 60.0, None, False),
])
def test_faster_replacement_respects_gain_and_hold(provisional, elapsed, mbps, replace):
    current = _candidate("current", 50)
    rival = _candidate("rival", mbps, delay=1)
    assert speed.faster_replacement(
        [rival], current, gain_pct=30, held_s=elapsed, hold_s=60.0, provisional=provisional,
    ) == (rival if replace else None)


def test_faster_replacement_evaluates_only_the_highest_ranked_candidate():
    current = speed.Candidate("current", "current", mbps=50, score=100)
    first = speed.Candidate("first", "first", mbps=80, score=110)
    faster_without_score = _candidate("faster", 100)
    settings = {"gain_pct": 30, "held_s": 60.0, "hold_s": 60.0, "provisional": False}

    assert speed.faster_replacement([faster_without_score], current, **settings) == (
        faster_without_score
    )
    assert speed.faster_replacement([first, faster_without_score], current, **settings) is None
    assert speed.faster_replacement([], current, **settings) is None


def test_texts():
    assert speed.mbps_text(85.4) == "85 Мбит/с"
    assert speed.mbps_text(8.46) == "8,5 Мбит/с"
    assert speed.describe(_candidate("a", 85)) == "«A» (85 Мбит/с)"
    assert speed.describe(_candidate("a", None, 120)) == "«A» (задержка 120 мс)"
    assert speed.describe(speed.Candidate(tag="proxy-a", key="k")) == "proxy-a"


def test_proxy_traffic_sums_only_servers_in_work():
    metrics = {"stats": {"outbound": {
        "proxy-a": {"downlink": 3_000_205, "uplink": 102},
        "proxy-b": {"downlink": 10, "uplink": 0},
        "spare-c": {"downlink": 999, "uplink": 0},  # сканы запасных — не нагрузка
        "direct": {"downlink": 5, "uplink": 5},
    }}}
    assert proxy_traffic(metrics) == 3_000_317
    assert proxy_traffic({"observatory": {}}) is None
    assert proxy_traffic({"stats": {"outbound": {}}}) == 0


def test_outbound_downlinks_are_per_server_in_work():
    from xgw.xraycore.metrics import outbound_downlinks

    metrics = {"stats": {"outbound": {
        "proxy-a": {"downlink": 3000205, "uplink": 102}, "proxy-b": {"uplink": 5},
        "spare-c": {"downlink": 7}, "direct": {"downlink": 9}, "proxy-d": {"downlink": True},
    }}}
    assert outbound_downlinks(metrics) == {"proxy-a": 3000205}
    assert outbound_downlinks({}) == {} and outbound_downlinks({"stats": None}) == {}


def test_replacement_keeps_the_country():
    """Замена отказавшему основному: той же страны из другой подписки, потом той же страны
    (даже медленнее), и только потом — лучший вообще."""
    def item(tag, mbps, country, source):
        return speed.Candidate(tag=tag, key=tag, mbps=mbps, country=country, source=source)

    pool = [item("nl", 200, "NL", "a"), item("de-a", 40, "DE", "a"), item("de-b", 30, "DE", "b")]
    assert speed.best_like(pool, "DE", "a").tag == "de-b"
    assert speed.best_like(pool[:2], "DE", "a").tag == "de-a"
    assert speed.best_like(pool, "FR", "a").tag == "nl"
    assert speed.best_like(pool, "", "").tag == "nl"
