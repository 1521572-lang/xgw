"""Волна 1 (ASSUMPTIONS п. 330): плановые сканы запасных — с паузой внутри бюджета шага,
срочные и ручные — без паузы, очередь без дубликатов и потерь."""

from collections import deque

import pytest
from test_daemon import Harness, _started

from xgw import engine
from xgw.config import Config
from xgw.daemon import SCAN_BUDGET, SCAN_GAP, SCAN_PACE_KEEP, Daemon
from xgw.generator.builder import NodeInfo
from xgw.paths import Paths
from xgw.watch import status
from xgw.watch.checks import DownloadResult
from xgw.watch.hosts import ProbeHosts
from xgw.watch.scan import ScanPacing, merge_queue, planned_spares, watchdog_slot_limited
from xgw.watch.states import State


@pytest.fixture()
def daemon(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    cfg.speed.sticky = False
    cfg.speed.unlimited_hours = cfg.speed.limited_hours = 0
    instance = Harness(cfg, paths)
    yield instance
    instance.store.close()


def _spares(daemon) -> list[str]:
    return [info.probe_tag for info in daemon.view() if info.role == "spare"]


def _fresh_pace(daemon) -> None:
    """Счётчики темпа — с нуля: первый шаг _started тоже сканировал."""
    daemon._scan_pacing = ScanPacing(SCAN_GAP, SCAN_PACE_KEEP)


def _step(daemon, tick_started=None) -> None:
    daemon._scan_step(daemon.view(), engine.read_json(daemon.paths.xray_config_file), tick_started)


@pytest.mark.parametrize(("everything", "expected"), [
    (False, ["top", "alternative", "tie-first", "tie-second"]),
    (True, ["top", "unknown", "alternative", "tie-first", "tie-second", "zero"]),
])
def test_planned_spares_ranks_and_filters_candidates(everything, expected):
    scores = {
        "member": 10, "tie-second": 2, "alternative": 2, "tie-first": 2,
        "unknown": 3, "zero": 0, "top": 4,
    }
    view = [NodeInfo(tag, tag, tag, 1000, "proxy" if tag == "member" else "spare")
            for tag in scores]
    weights = iter([0.0, 0.3, 0.8, 0.1, 0.0, 0.0, 0.9])
    assert planned_spares(
        view, scores.keys() - {"unknown"}, lambda info: scores[info.fingerprint],
        alternatives={"alternative", "zero"}, everything=everything, tie_break=weights.__next__,
    ) == expected


@pytest.mark.parametrize(("reorder", "expected"), [
    (False, ["member", "spare-a", "profile", "spare-c", "spare-b"]),
    (True, ["member", "profile", "spare-c", "spare-b", "spare-a"]),
])
def test_merge_queue_preserves_pending_order_and_avoids_existing_duplicates(reorder, expected):
    queue = deque(["member", "spare-a", "profile", "spare-c"])
    result = merge_queue(queue, ["spare-c", "spare-b", "spare-a"], reorder=reorder)
    assert list(result) == expected


@pytest.mark.parametrize(("elapsed", "interval", "limited"), [
    (None, 20.0, False),
    (20.0, 0.0, False),
    (15.0, 20.0, False),
    (15.125, 20.0, True),
])
def test_watchdog_slot_requires_less_than_the_minimum_window(elapsed, interval, limited):
    nodes = {
        "spare": NodeInfo("spare", "spare", "spare", 1000, "spare"),
    }
    assert watchdog_slot_limited(
        ["vanished", "spare"], nodes, urgent=set(),
        elapsed=elapsed, interval=interval, min_window=5.0,
    ) is limited


@pytest.mark.parametrize(("query", "measured", "minutes", "room"), [
    ("", None, 15, None),
    ("?bytes=50000", None, 15, pytest.approx(11_808_000, abs=1)),
    ("?bytes=50000", 53_000, 32, pytest.approx(3_168_000, abs=1)),
])
def test_spare_scan_schedule_reserves_budget_for_members_and_devices(
    query, measured, minutes, room,
):
    cfg = Config()
    cfg.probe.url = "https://probe.example.net/sample" + query
    cfg.probe.interval = "30s"
    cfg.probe.scan_spares_minutes = 15
    cfg.probe.max_daily_probe_mb = 180
    cfg.managed.routes = {"fixture-device": "capped"}
    view = [NodeInfo(tag, tag, tag, 1000, "proxy" if tag == "member" else "spare")
            for tag in ("member", "full", "cheap", "unknown", "capped")]
    prices = {"full": 0.0, "cheap": 4.0, "capped": 100.0}

    assert status.spare_scan_schedule(cfg, view, prices, measured) == (minutes, room)


@pytest.mark.parametrize(("spent", "expected"), [(200_000_000, 120), (None, 60)])
def test_daemon_scan_period_uses_ledger_or_keeps_forecast(daemon, monkeypatch, spent, expected):
    daemon.cfg.probe.url = "https://probe.example.net/sample?bytes=50000"
    daemon.cfg.probe.scan_spares_minutes = 60
    daemon.cfg.probe.max_daily_probe_mb = 100
    node = NodeInfo("full", "full", "full", 1000, "spare")
    monkeypatch.setattr(daemon, "_prices", lambda: {"full": 0.0})

    def ledger(_now):
        if spent is None:
            raise OSError("fixture: ledger unavailable")
        return {"by_purpose": {"scan": {"bytes": spent}}}

    monkeypatch.setattr(daemon.store, "scan_bodies_24h", ledger)
    assert daemon._scan_period([node]) == expected
    assert daemon._scan_minutes == expected


def test_scan_pacing_preserves_recent_and_lifetime_counts():
    pacing = ScanPacing(SCAN_GAP, SCAN_PACE_KEEP)
    pacing.record(False, 0.0, idle=None)
    pacing.record(False, 0.0, idle=0.28)
    pacing.record(False, 0.0124, idle=0.3)
    pacing.record(True, 0.1894, idle=0.31)
    for _ in range(SCAN_PACE_KEEP - 2):
        pacing.record(True, 0.2444, idle=0.31499)

    expected = {
        "gap_s": [0.2, 1.5], "planned_gaps_s": [0.24] * 20,
        "planned": 39, "urgent": 1,
        "totals": {
            "planned": 39, "planned_min": 0.189, "planned_max": 0.244, "planned_outside": 1,
            "idle_max": 0.315, "urgent": 2, "urgent_waited": 1,
        },
    }
    snapshot = pacing.snapshot()
    assert snapshot == expected
    snapshot["totals"]["urgent"] = 0
    assert pacing.snapshot() == expected


def test_planned_spares_are_spaced_inside_the_budget(daemon):
    _started(daemon)
    _fresh_pace(daemon)
    gaps = []

    def gap(seconds):
        gaps.append(seconds)
        daemon.t += seconds  # пауза идёт по часам демона и входит в SCAN_BUDGET
        return False

    daemon._scan_gap = gap
    daemon.next_scan = 0.0
    assert daemon.tick() is State.HEALTHY
    assert len(daemon.scanned) == 3 and len(gaps) == 2  # перед первой пробой шага паузы нет
    assert all(SCAN_GAP[0] <= item <= SCAN_GAP[1] for item in gaps)
    pacing = daemon.status()["scan_pacing"]
    # Демон округляет измеренную паузу (разность часов), тест — заданную: на границе сотых
    # они расходятся на 0,01 (отчёт diag-limit: 3 из 18 прогонов) — сравнение с допуском.
    assert pacing["planned_gaps_s"] == pytest.approx(gaps, abs=0.011)
    assert pacing["totals"]["planned"] == 2 and pacing["totals"]["planned_outside"] == 0
    assert pacing["next_planned_in_s"] > 0


def test_urgent_manual_and_degraded_scans_wait_for_nothing(daemon):
    _started(daemon)
    _fresh_pace(daemon)
    daemon.gaps = []
    for tag in _spares(daemon):
        daemon._queue_first(tag, urgent=True)
    daemon._queue_first(_spares(daemon)[0], urgent=True)  # повтор — без дубликата
    assert len(daemon.scan_queue) == 3
    daemon.tick()
    assert len(daemon.scanned) == 3 and daemon.gaps == [] and not daemon._scan_urgent
    totals = daemon._pacing()["totals"]
    assert totals["urgent"] >= 2 and totals["urgent_waited"] == 0
    for state, manual in ((State.HEALTHY, True), (State.DEGRADED, False)):
        daemon.machine.state, daemon._manual_scan = state, manual
        daemon.scan_queue.extend(_spares(daemon))
        _step(daemon)
        assert daemon.gaps == [] and not daemon.scan_queue


def test_no_new_probe_after_the_budget_and_stop_keeps_the_queue(daemon):
    _started(daemon)
    original = daemon._scan
    started = []

    def slow(info, password, url=None):
        started.append(daemon.t)
        daemon.t += 3.0
        return original(info, password, url)

    daemon._scan = slow
    daemon._scan_gap = lambda seconds: (setattr(daemon, "t", daemon.t + seconds), False)[1]
    daemon.next_scan = 0.0
    daemon.tick()
    assert started and all(moment - started[0] < SCAN_BUDGET for moment in started)
    assert len(daemon.scan_queue) == 3 - len(started)  # не начатые ждут следующего шага
    daemon.scan_queue.clear()
    daemon.scan_queue.extend(_spares(daemon))
    daemon._scan_gap = lambda seconds: True  # остановка во время паузы
    _step(daemon)
    assert list(daemon.scan_queue) == _spares(daemon)[1:]  # первая прошла, остальные ждут


@pytest.mark.parametrize(("manual", "expected"), [(False, 1), (True, 2)])
def test_remaining_scan_window_defers_only_planned_spares(daemon, manual, expected):
    _started(daemon)
    spares = _spares(daemon)
    daemon.scan_queue.extend(spares)
    daemon._manual_scan = manual
    original = daemon._scan

    def slow(info, password, url=None):
        daemon.t += 5.0
        return original(info, password, url)

    daemon._scan = slow
    _step(daemon)
    assert list(daemon.scan_queue) == spares[expected:]
    assert daemon._planned_scan_deferred is not manual


@pytest.mark.parametrize("stop", [False, True])
def test_additional_plan_probe_shares_budget_across_hosts_and_requeues(daemon, monkeypatch, stop):
    _started(daemon)
    daemon.cfg.probe.urls.append("https://probe.example.org/data")
    daemon.hosts = ProbeHosts(daemon.cfg, clock=daemon.wall)
    daemon._scan_budget_limited_probes = 0
    first, second, third = _spares(daemon)
    daemon.scan_queue.extend([first, second, third])
    before = daemon.store.scans().get(second)
    initial = daemon.t
    requests = []

    def gap(seconds):
        daemon.t += seconds
        return False

    def probe(_proxy, port, url, *, cancel, **_kwargs):
        requests.append((port, url, cancel))
        if len(requests) == 2:
            return DownloadResult(ok=False, status=403, kind="http")
        if len(requests) == 3:
            assert not cancel.is_set()
            if stop:
                daemon._stop.set()
            else:
                daemon.t = initial + SCAN_BUDGET
            assert cancel.is_set()
            return DownloadResult(ok=False, kind="cancelled", downloaded=100)
        daemon.t += 0.25
        return DownloadResult(ok=True, status=200, downloaded=65536)

    monkeypatch.setattr(daemon, "_scan_gap", gap)
    monkeypatch.setattr(daemon, "_scan_url", lambda _info: None)
    monkeypatch.setattr(daemon, "_scan", Daemon._scan.__get__(daemon))
    monkeypatch.setattr("xgw.watch.scan.http_get_via_proxy", probe)
    _step(daemon)
    assert len(requests) == 3
    assert requests[0][2] is daemon._stop
    assert requests[1][0] == requests[2][0] and requests[1][1] != requests[2][1]
    assert requests[1][2] is requests[2][2] and requests[1][2] is not daemon._stop
    assert daemon._scan_cut is None
    assert daemon._scan_budget_limited_probes == 1
    assert daemon._scan_budget_cancelled is not stop
    assert list(daemon.scan_queue) == [second, third]
    assert daemon.store.scans().get(second) == before
    if not stop:
        _step(daemon)
        assert requests[3][0] == requests[1][0] and requests[3][2] is daemon._stop
        assert not daemon.scan_queue
        assert daemon.store.scans()[second]["verdict"] == "OK"


@pytest.mark.parametrize("priority", ["manual", "urgent", "degraded", "member", "profile_trial"])
def test_additional_probe_keeps_full_timeout_for_priority_work(daemon, monkeypatch, priority):
    _started(daemon)
    first, second, _ = _spares(daemon)
    nodes = daemon.view()
    if priority == "member":
        second = next(info.probe_tag for info in nodes if info.role == "proxy")
    elif priority == "profile_trial":
        spare = next(info for info in nodes if info.probe_tag == second)
        daemon._profile_trial[spare.fingerprint] = object()
        monkeypatch.setattr(daemon, "_profile_note", lambda *_args: None)
    elif priority == "urgent":
        daemon._scan_urgent.add(second)
    elif priority == "manual":
        daemon._manual_scan = True
    else:
        daemon.machine.state = State.DEGRADED
    daemon.scan_queue.extend([first, second])
    observed = []
    original = daemon._scan

    def probe(info, password, url=None):
        observed.append((info.probe_tag, daemon._scan_cut))
        return original(info, password, url)

    monkeypatch.setattr(daemon, "_scan", probe)
    monkeypatch.setattr(daemon, "_scan_gap", lambda _seconds: False)
    _step(daemon)
    assert observed == [(first, None), (second, None)]
    assert not daemon.scan_queue and not daemon._scan_budget_cancelled


def test_busy_watchdog_defers_once_then_scans_one_spare(daemon):
    _started(daemon)
    spares = _spares(daemon)
    daemon.scan_queue.extend(spares)
    daemon.cfg.watchdog.interval_s = 20
    for expected in (0, 1, 1, 2):
        daemon._scan_deferred_for_step = False
        daemon._queue_probe_count = 0
        _step(daemon, daemon.t - 18)
        assert list(daemon.scan_queue) == spares[expected:]
        assert daemon._queue_probe_count == int(not daemon._scan_deferred_for_step)
    assert len(daemon.scanned) == 2


@pytest.mark.parametrize("priority", ["manual", "urgent", "degraded", "member"])
def test_busy_watchdog_preserves_priority_probes(daemon, priority):
    _started(daemon)
    spare = _spares(daemon)[0]
    daemon.cfg.watchdog.interval_s = 20
    if priority == "member":
        member = next(info for info in daemon.view() if info.role == "proxy")
        daemon.scan_queue.extend([member.probe_tag, spare])
    else:
        daemon._queue_first(spare, urgent=priority == "urgent")
        daemon._manual_scan = priority == "manual"
        if priority == "degraded":
            daemon.machine.state = State.DEGRADED
    _step(daemon, daemon.t - 18)
    assert not daemon.scan_queue
    assert daemon.scanned and not daemon._scan_deferred_for_step


def test_emergency_requeue_raises_priority_and_drops_vanished_tags(daemon):
    _started(daemon)
    first, second, third = _spares(daemon)
    daemon.scan_queue.extend([first, second])
    daemon.machine.state = State.ALL_DEAD
    daemon._queue_scan(daemon.view(), daemon.t)
    queue = list(daemon.scan_queue)
    assert sorted(queue) == sorted([first, second, third]) and len(queue) == len(set(queue))
    daemon.scan_queue.appendleft("probe-gone-0000")  # сервера уже нет в конфиге
    _step(daemon)
    assert "probe-gone-0000" not in daemon.scan_queue and len(daemon.scanned) == 3


def test_equal_priority_order_is_shuffled_but_ranked_order_kept(daemon):
    _started(daemon)
    orders = set()
    for _ in range(12):
        daemon.scan_queue.clear()
        daemon._queue_scan(daemon.view(), daemon.t)
        scores = [daemon._score(info) for info in daemon.view() if info.role == "spare"]
        orders.add(tuple(daemon.scan_queue))
        ranked = {info.probe_tag: daemon._score(info) for info in daemon.view()}
        values = [ranked[tag] for tag in daemon.scan_queue]
        assert values == sorted(values, reverse=True)  # рейтинг по-прежнему главнее
    if len(set(scores)) == 1:
        assert len(orders) > 1  # равный рейтинг — порядок меняется от круга к кругу
