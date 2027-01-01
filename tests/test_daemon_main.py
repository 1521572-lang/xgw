"""Основной сервер (0.1.9): демон выбирает самый быстрый из серверов в работе, закрепляет
его в ядре и держит, пока он работает; при отказе сразу передаёт трафик живому."""

import json
import threading
from dataclasses import replace

import pytest
from test_daemon import FakeApi, Harness, _inventory

from xgw import engine, zapret2
from xgw.apply.rotation import PendingPromotion
from xgw.config import Config
from xgw.daemon import MAIN_COOLDOWN, PROMOTE_WAIT, checks_interval
from xgw.paths import Paths, atomic_write_json
from xgw.store import Store
from xgw.watch import standalone
from xgw.watch.scan import ScanResult
from xgw.watch.speed import SpeedResult
from xgw.watch.states import State
from xgw.xraycore.api import BalancerInfo


class StickyApi(FakeApi):
    """Ядро, которое помнит закрепление (bo / bo -r), как настоящее."""

    def pin(self, balancer, tag):
        super().pin(balancer, tag)
        self.state = BalancerInfo(override=tag, selects=self.state.selects)

    def unpin(self, balancer):
        super().unpin(balancer)
        self.state = BalancerInfo(override=None, selects=self.state.selects)


def _free_inventory() -> engine.Inventory:
    """Те же серверы, но подписка безлимитная: скорость замеряется."""
    limited = _inventory()
    return engine.Inventory(limited.nodes, {}, True)


def _config() -> Config:
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    # Расписание issue #1 (все живые — раз в час): эти тесты — про него. Реже, как с 0.1.18 по
    # умолчанию, и контроль скорости — в своих тестах.
    cfg.speed.unlimited_hours = 1
    cfg.speed.spare_hours = 0
    cfg.speed.guard = False
    return cfg


def _make(paths: Paths, source=None) -> Harness:
    instance = Harness(_config(), paths)
    instance.api = StickyApi()
    instance.source = source or _free_inventory()
    # Запасные (и участники без своей цифры) медленные: основной выбирается из участников.
    # Перевод быстрого запасного в работу — в своих тестах.
    instance.default_speed = 5.0
    return instance


@pytest.fixture()
def paths(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    return paths


@pytest.fixture()
def daemon(paths):
    instance = _make(paths)
    yield instance
    instance.store.close()


def _start(daemon: Harness) -> list[str]:
    """Первый шаг (конфиг собран, всё просканировано), участники живы; теги участников."""
    daemon.tick()
    daemon.set_alive()
    daemon.measured.clear()
    return daemon.tags("proxy")


def _step(daemon: Harness, seconds: float = 20.0) -> State:
    daemon.t += seconds
    return daemon.tick()


def _settle(daemon: Harness, seconds: float = 20.0) -> None:
    """Шаги, пока очередь замеров не опустеет: фоновый замер — один сервер за шаг."""
    for _ in range(30):
        _step(daemon, seconds)
        if not daemon.speed_queue:
            return
    raise AssertionError(f"очередь замеров не опустела: {list(daemon.speed_queue)}")


def _main_events(daemon: Harness) -> list[str]:
    return [event for event in daemon.events() if event.startswith("main:")]


def test_main_is_the_fastest_and_every_live_server_is_measured_hourly(daemon):
    """Issue #1: замеряются все живые серверы — участники и запасные, каждый раз в
    speed.unlimited_hours, а не раунд по участникам раз в 6 часов. Основной — самый быстрый
    по замеру, сразу; между замерами смен нет."""
    first, second = _start(daemon)
    daemon.speeds = {first: 30.0, second: 90.0}
    daemon.observatory[second]["delay"] = 0.2  # по задержке лучше первый
    _step(daemon)
    # Фоновый замер — один сервер за шаг (шаг watchdog не затягивается), участники первыми.
    # Пока второй не замерен, выбор основного предварительный.
    assert daemon.measured == [first]
    assert daemon.main["tag"] == first and daemon.main["basis"] == "delay"
    _step(daemon)
    assert daemon.measured == [first, second]
    assert daemon.main["tag"] == second and daemon.main["basis"] == "speed"
    assert daemon.api.state.override == second
    _settle(daemon)
    spares = daemon.tags("spare")
    assert spares and set(spares) <= set(daemon.measured)  # и запасные
    assert any("остальные ещё замеряются" in event for event in _main_events(daemon))
    measured = len(daemon.measured)
    for _ in range(10):
        _step(daemon)
    assert len(daemon.measured) == measured  # замеры свежие — до срока не повторяются
    daemon.t += 3600 * 1.2  # срок каждого — ×0,8–1,2 (speed.due_factor)
    _settle(daemon)
    assert {first, second, *spares} <= set(daemon.measured[measured:])
    assert daemon.api.calls.count(("pin", second)) == 1  # закреплено один раз


def test_main_is_not_changed_for_a_small_gain_or_before_the_hold(daemon):
    first, second = _start(daemon)
    daemon.speeds = {first: 60.0, second: 50.0}
    _settle(daemon)
    assert daemon.main["tag"] == first and daemon.main["basis"] == "speed"
    # Через 10 минут второй быстрее на 17 % — меньше gain_pct.
    daemon.speeds = {first: 60.0, second: 70.0}
    daemon.t += 600
    daemon.request_speed()
    _step(daemon)
    assert daemon.main["tag"] == first
    # Второй стал быстрее вдвое, но основной держится меньше hold_minutes.
    daemon.speeds = {first: 60.0, second: 120.0}
    daemon.request_speed()
    _step(daemon)
    assert daemon.main["tag"] == first
    # Ждём и окончания удержания, и верхней границы срока фонового замера (×1,2).
    daemon.t += 3600 * 1.2
    _settle(daemon)
    assert daemon.main["tag"] == second and daemon.api.state.override == second


def test_dead_main_is_replaced_at_once_and_not_taken_back(daemon):
    first, second = _start(daemon)
    daemon.observatory[second]["delay"] = 0.2  # по задержке лучше первый
    daemon.speeds = {first: 90.0, second: 30.0}
    for _ in range(3):
        _step(daemon)
    assert daemon.api.state.override == first
    daemon.set_alive(**{first.replace("-", "_"): False})
    assert _step(daemon) is State.DEGRADED
    assert daemon.main["tag"] == second and daemon.api.state.override == second
    assert any("не отвечает пробам ядра" in event for event in _main_events(daemon))
    # Ожил и он быстрее — но основной не скачет назад: держится, пока работает.
    daemon.set_alive()
    for _ in range(5):
        _step(daemon)
    assert daemon.api.state.override == second


def test_failed_download_moves_the_main_and_a_second_failure_hands_back_to_the_core(daemon):
    """Загрузка не прошла через основной — смена сразу. Не прошла и через новый — дело не в
    серверах: закрепление снимается, пока загрузка снова не пройдёт."""
    first, second = _start(daemon)
    daemon.speeds = {first: 90.0, second: 30.0}
    for _ in range(3):
        _step(daemon)
    daemon.e2e = False
    assert _step(daemon) is State.HEALTHY
    assert daemon.api.state.override == second
    _step(daemon)
    assert daemon.main is None and daemon.api.state.override is None
    assert any("дело, похоже, не в серверах" in event for event in _main_events(daemon))
    daemon.e2e = True
    _step(daemon)
    assert daemon.api.state.override is not None
    assert any("снова проходит" in event for event in _main_events(daemon))


def test_manual_pin_wins_and_the_main_returns_after_it(daemon):
    first, second = _start(daemon)
    daemon.speeds = {first: 90.0, second: 30.0}
    for _ in range(3):
        _step(daemon)
    until = daemon.t + 300
    daemon.store.set_meta("pin", json.dumps({"tag": second, "until": until}))
    daemon.api.state = BalancerInfo(override=second, selects=())
    calls = len(daemon.api.calls)
    for _ in range(3):
        _step(daemon)
    assert daemon.api.calls[calls:] == []  # ручное закрепление демон не трогает
    daemon.t = until + 1
    daemon.tick()
    assert daemon.api.state.override == first  # срок вышел — снова основной
    assert ("unpin",) in daemon.api.calls[calls:]


def test_speed_is_measured_while_a_server_is_pinned_by_hand(daemon):
    """Ручной выбор бессрочный (кнопка «Выбрать»): основной не выбирается, но серверы
    замеряются по расписанию и по кнопке — иначе строки серверов остались бы без скорости."""
    first, second = _start(daemon)
    daemon.speeds = {first: 30.0, second: 90.0}
    daemon.store.set_meta("pin", json.dumps({"tag": first, "until": None}))
    daemon.api.state = BalancerInfo(override=first, selects=())
    for _ in range(3):
        _step(daemon)
    assert {first, second} <= set(daemon.measured)
    assert daemon.main is None and daemon.api.state.override == first
    assert ("pin", second) not in daemon.api.calls  # закрепление ручное, его не трогают
    measured = len(daemon.measured)
    daemon.request_speed()
    _step(daemon)
    assert {first, second} <= set(daemon.measured[measured:]) and not daemon.speed_pending
    measured = len(daemon.measured)
    # Выбор сняли — основной сразу по замерам, сделанным при выборе, а не по задержке.
    daemon.store.set_meta("pin", "")
    daemon.api.unpin("balancer")
    _step(daemon)
    assert daemon.main["tag"] == second and daemon.main["basis"] == "speed"
    assert daemon.api.state.override == second and len(daemon.measured) == measured


def test_round_finished_during_a_pin_moves_the_main_when_the_pin_ends(daemon):
    """Замеры прошли при ручном выборе и другой оказался заметно быстрее — основной
    меняется на первом же шаге после снятия выбора."""
    first, second = _start(daemon)
    daemon.speeds = {first: 90.0, second: 30.0}
    for _ in range(3):
        _step(daemon)
    assert daemon.main["tag"] == first
    until = daemon.t + 7200  # дольше speed.hold_minutes
    daemon.store.set_meta("pin", json.dumps({"tag": second, "until": until}))
    daemon.api.state = BalancerInfo(override=second, selects=())
    daemon.speeds = {first: 30.0, second: 90.0}
    daemon.request_speed()
    _step(daemon)
    assert not daemon.speed_pending
    assert daemon.main["tag"] == first and daemon.api.state.override == second
    daemon.t = until + 1
    daemon.tick()
    assert daemon.main["tag"] == second and daemon.api.state.override == second
    assert any("сменён" in event and "90 Мбит/с" in event for event in _main_events(daemon))


def test_x100_servers_are_not_measured_while_pinned(paths):
    """При ручном выборе цена загрузки та же: x100 не замеряются и по кнопке."""
    daemon = _make(paths, source=_inventory())
    try:
        first, _second = _start(daemon)
        prices = daemon._prices()
        daemon._prices = lambda: dict.fromkeys(prices, 100.0)
        daemon.store.set_meta("pin", json.dumps({"tag": first, "until": None}))
        daemon.api.state = BalancerInfo(override=first, selects=())
        daemon.request_speed()
        for _ in range(3):
            _step(daemon)
        assert daemon.measured == [] and not daemon.speed_pending
    finally:
        daemon.store.close()


def test_main_is_released_when_no_member_answers(daemon):
    """Без живых участников закрепление снимается: иначе трафик стоял бы на мёртвом сервере,
    а резервный выход (fallbackTag) не сработал бы — закрепление обходит здоровье."""
    first, second = _start(daemon)
    for _ in range(3):
        _step(daemon)
    assert daemon.api.state.override is not None
    daemon.set_alive(**{first.replace("-", "_"): False, second.replace("-", "_"): False})
    assert _step(daemon) is State.ALL_DEAD
    assert daemon.api.state.override is None and daemon.main is None
    _step(daemon)
    events = [event for event in daemon.events() if event.startswith("main_override:")]
    assert sum(event.startswith("main_override: [balancer:set] ") for event in events) == 1
    assert events[0] == "main_override: [balancer:unpin] Xray снова выбирает сервер"
    assert len(events) == 2


def test_limited_servers_are_measured(paths):
    """Лимитированные x1 замеряются, как безлимитные, но раз в speed.limited_hours."""
    daemon = _make(paths, source=_inventory())  # подписка с лимитом трафика
    try:
        first, second = _start(daemon)
        daemon.speeds = {first: 30.0, second: 90.0}
        _settle(daemon)
        assert {first, second} <= set(daemon.measured)
        assert daemon.main["tag"] == second and daemon.main["basis"] == "speed"
        measured = len(daemon.measured)
        daemon.t += 3600 * 2  # безлимитных было бы пора замерить, лимитированных — нет
        _step(daemon)
        _step(daemon)
        assert len(daemon.measured) == measured
        daemon.t += 3600 * 5.5  # 7,5 ч: срок ×0,8–1,2 от limited_hours (speed.due_factor)
        _settle(daemon)
        assert {first, second} <= set(daemon.measured[measured:])
    finally:
        daemon.store.close()


def test_x100_servers_are_not_measured(paths):
    """x100 — серверы для LTE: замер стоил бы 100 МБ квоты, основной — по задержке."""
    daemon = _make(paths, source=_inventory())
    try:
        first, second = _start(daemon)
        prices = daemon._prices()
        daemon._prices = lambda: dict.fromkeys(prices, 100.0)
        daemon.observatory[first]["delay"] = 0.3
        for _ in range(4):
            _step(daemon)
        assert daemon.measured == []
        assert daemon.main["tag"] == second and daemon.main["basis"] == "delay"
        daemon.request_speed()
        _step(daemon)
        assert daemon.measured == [] and not daemon.speed_pending
    finally:
        daemon.store.close()


def _busy_step(daemon: Harness, seconds: float = 20.0) -> None:
    """Шаг, за который через серверы прошло ~1 МБ/с чужого трафика: канал занят."""
    daemon.traffic += int(seconds * 1_000_000)
    _step(daemon, seconds)


def test_speed_test_waits_while_the_channel_is_busy_but_not_for_ever(daemon):
    """Issue #1: на домашнем шлюзе канал занят почти всегда, и замеры не проходили вовсе.
    Фоновый замер ждёт свободного канала не дольше SPEED_FORCE_AFTER (час), а потом
    проходит с пометкой «канал был занят»."""
    daemon.traffic = 0
    first, second = _start(daemon)
    _busy_step(daemon)
    assert daemon.measured == [] and daemon.main is not None  # основной есть и без замера
    for _ in range(10):
        _busy_step(daemon, 300)  # 50 минут занятого канала
    # Шаг со сканом запасных замер пропускает, не откладывая (_speed_step), а сроки сканов с
    # разбросом: последний шаг мог прийтись на скан — тогда ещё шаг-другой без скана.
    for _ in range(3):
        if daemon.status()["speed"]["deferred"]:
            break
        _busy_step(daemon)
    assert daemon.measured == []
    assert daemon.status()["speed"]["deferred"] is True
    member = next(m for m in daemon.status()["members"] if m["tag"] == first)
    assert member["speed_note"] == "замер отложен: канал занят"
    _busy_step(daemon, 900)
    for _ in range(5):  # по одному серверу за шаг; шаг скана запасных замер пропускает
        if {first, second} <= set(daemon.measured):
            break
        _busy_step(daemon)
    assert {first, second} <= set(daemon.measured)
    record = daemon._speeds()[next(i.fingerprint for i in daemon.view() if i.tag == first)]
    assert record["busy"] is True


def test_speed_button_does_not_wait_for_the_channel(daemon):
    """Замер по кнопке — сразу, и при занятом канале; прогресс «N из M» виден в статусе."""
    daemon.traffic = 0
    first, second = _start(daemon)
    _busy_step(daemon)
    assert daemon.measured == []
    daemon.request_speed()
    _busy_step(daemon)
    everyone = {first, second, *daemon.tags("spare")}
    assert everyone <= set(daemon.measured) and not daemon.speed_pending


@pytest.mark.parametrize("reload", [False, True])
def test_bulk_speed_repeats_join_the_active_round(daemon, monkeypatch, request, reload):
    _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    view = daemon.view()
    observatory = daemon.observatory
    applied = engine.read_json(daemon.paths.xray_config_file)
    targets, _unknown = daemon._speed_targets(view, observatory)
    targets = [info.tag for info in targets]
    assert len(targets) > 1

    daemon._scanned = True
    daemon.request_speed()
    assert daemon._speed_step(view, applied, observatory, daemon.t)
    completed = list(daemon.measured)
    assert len(completed) == 1 and daemon.speed_pending

    if reload:
        successor = _make(daemon.paths)
        request.addfinalizer(successor.store.close)
        successor.t = daemon.t
        successor.adopt(daemon)
        daemon = successor
        assert daemon.speed_pending and daemon.speed_done == 1
    else:
        daemon.measured.clear()

    measure = daemon._speed

    def repeat_during_measurement(info, password, *, small=False):
        assert daemon.speed_pending
        daemon.request_speed()
        return measure(info, password, small=small)

    daemon.request_speed()
    priority = next(tag for tag in reversed(targets) if tag not in completed)
    daemon.request_speed_one(priority)
    daemon._scanned = True
    with monkeypatch.context() as patch:
        patch.setattr(daemon, "_speed", repeat_during_measurement)
        for done in range(2, len(targets) + 1):
            assert daemon._speed_step(view, applied, observatory, daemon.t)
            assert daemon.speed_done == done and daemon.speed_total == len(targets)
    assert daemon.measured[0] == priority and not daemon.speed_one_pending()
    assert sorted(completed + daemon.measured) == sorted(targets)
    assert not daemon.speed_pending

    assert not daemon._speed_step(view, applied, observatory, daemon.t)
    daemon.request_speed()
    daemon._scanned = False
    daemon.measured.clear()
    assert daemon._speed_step(view, applied, observatory, daemon.t)
    assert sorted(daemon.measured) == sorted(targets)
    assert not daemon.speed_pending


def test_free_channel_is_measured_at_once(daemon):
    daemon.traffic = 0
    first, _second = _start(daemon)
    _step(daemon)  # канал свободен
    assert daemon.measured[0] == first


@pytest.mark.parametrize("started", [False, True])
def test_speed_requests_wait_for_wan_and_resume_after_recovery(daemon, started):
    _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    view = daemon.view()
    observatory = daemon.observatory
    applied = engine.read_json(daemon.paths.xray_config_file)
    targets, _unknown = daemon._speed_targets(view, observatory)
    targets = [info.tag for info in targets]
    assert len(targets) > 1

    if started:
        daemon.request_speed()
        daemon._scanned = True
        assert daemon._speed_step(view, applied, observatory, daemon.t)
        assert len(daemon.measured) == 1 and daemon.speed_pending

    completed = list(daemon.measured)
    progress = daemon.speed_progress()
    before = daemon._speeds()
    priority = next(tag for tag in reversed(targets) if tag not in completed)
    daemon.provider = False
    daemon.request_speed()
    daemon.request_speed_one(priority)
    for _ in range(2):
        assert _step(daemon) is State.WAN_DOWN
        assert daemon.speed_pending and daemon.speed_one_pending() == [priority]
        assert daemon.measured == completed and daemon._speeds() == before
        assert daemon.speed_progress() == progress
        snapshot = daemon.status()
        assert snapshot["speed"]["done"] == progress["done"]
        assert snapshot["speed"]["total"] == progress["total"]
        assert snapshot["speed_wait"] == "Замер скорости ждёт подключения к интернету."

    daemon.provider = True
    assert _step(daemon) is State.HEALTHY
    assert daemon.measured[len(completed)] == priority
    assert "speed_wait" not in daemon.status()
    _settle(daemon)
    assert sorted(daemon.measured) == sorted(targets)
    assert not daemon.speed_pending and daemon.speed_one_pending() == []


@pytest.mark.parametrize("kind", ["background", "bulk", "single"])
def test_speed_wait_reports_manual_requests_only_during_wan_loss(daemon, kind):
    if kind == "background":
        daemon.speed_queue.append("probe-1")
    elif kind == "bulk":
        daemon.request_speed()
    else:
        daemon.request_speed_one("proxy-1")

    assert not daemon.speed_wait
    daemon.machine.state = State.WAN_DOWN
    assert bool(daemon.speed_wait) is (kind != "background")


@pytest.mark.parametrize("single", [False, True])
@pytest.mark.parametrize(("phase", "reason"), [
    ("xray", "Замер скорости ждёт восстановления Xray."),
    ("vpn", "Замер скорости ждёт возврата VPN."),
])
def test_speed_wait_explains_route_recovery(daemon, monkeypatch, single, phase, reason):
    first, _second = _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    before = daemon._speeds()
    if single:
        daemon.request_speed_one(first)
    else:
        daemon.request_speed()

    if phase == "xray":
        daemon.observatory = None
        daemon.api.down = True
        assert _step(daemon) is State.XRAY_DOWN
        daemon.api.down = False
        daemon.set_alive()
    else:
        config_file = daemon.paths.xray_config_file
        vpn = config_file.read_bytes()
        applied = engine.read_json(config_file)
        applied["outbounds"].append({"tag": zapret2.DIRECT, "protocol": "freedom"})
        atomic_write_json(config_file, applied)
        with monkeypatch.context() as patch:
            patch.setattr(standalone, "_stop_selected", lambda _daemon: False)
            assert _step(daemon) is State.DEGRADED
        assert daemon.status()["standalone_path"] == "vpn_restoring"
        assert not daemon._standalone_exiting
        config_file.write_bytes(vpn)

    assert daemon.speed_wait == reason and daemon.status()["speed_wait"] == reason
    assert daemon.measured == [] and daemon._speeds() == before
    if single:
        assert daemon.speed_one_pending() == [first]
    else:
        assert daemon.speed_pending

    assert _step(daemon) is State.HEALTHY
    assert first in daemon.measured
    assert not daemon.speed_wait and "speed_wait" not in daemon.status()
    _settle(daemon)
    assert not daemon.speed_one_pending() and not daemon.speed_pending


@pytest.mark.parametrize("separate", [False, True])
def test_bulk_speed_resumes_after_probe_target_failure(daemon, monkeypatch, separate):
    _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    view = daemon.view()
    applied = engine.read_json(daemon.paths.xray_config_file)
    targets, _unknown = daemon._speed_targets(view, daemon.observatory)
    targets = [info.tag for info in targets]
    assert len(targets) > 2

    daemon.request_speed()
    daemon._scanned = True
    assert daemon._speed_step(view, applied, daemon.observatory, daemon.t)
    assert len(daemon.measured) == 1
    progress = daemon.speed_progress()
    member = next(tag for tag in daemon.tags("proxy") if tag not in daemon.measured)

    daemon.probe_target = "пробный адрес недоступен"
    reason = "Общий замер скорости ждёт восстановления адреса проб."
    with monkeypatch.context() as outage:
        outage.setattr(
            daemon, "_probe_target",
            lambda _view, _applied, signals, _now: replace(signals, probe_target_ok=False),
        )
        daemon.request_speed()
        assert _step(daemon) is State.PROBE_TARGET_UNREACHABLE
        assert daemon.speed_pending and daemon.status()["speed_wait"] == reason
        assert daemon.speed_progress() == progress and len(daemon.measured) == 1

        if separate:
            daemon.request_speed_one(member)
            assert _step(daemon) is State.PROBE_TARGET_UNREACHABLE
            assert daemon.measured[-1] == member and len(daemon.measured) == 2
            assert daemon.speed_pending and daemon.status()["speed_wait"] == reason
            assert daemon.speed_done == 2 and daemon.speed_total == len(targets)
            assert not daemon.speed_one_pending()

    daemon.probe_target = ""
    assert _step(daemon) is State.HEALTHY
    assert "speed_wait" not in daemon.status()
    _settle(daemon)
    assert sorted(daemon.measured) == sorted(targets) and not daemon.speed_pending


@pytest.mark.parametrize("outcome", ["answered", "failed", "expired"])
def test_bulk_speed_keeps_unknown_member_until_observatory_updates(daemon, outcome):
    _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    view = daemon.view()
    applied = engine.read_json(daemon.paths.xray_config_file)
    targets, _unknown = daemon._speed_targets(view, daemon.observatory)
    expected = {info.tag for info in targets}

    daemon.request_speed()
    daemon._scanned = True
    assert daemon._speed_step(view, applied, daemon.observatory, daemon.t)
    assert len(daemon.measured) == 1
    waiting = next(info for info in targets
                   if info.role == "proxy" and info.tag not in daemon.measured)

    # При возврате WAN ядро ещё не сообщило исход пробы по одному участнику.
    daemon.provider = False
    assert _step(daemon) is State.WAN_DOWN
    result = daemon.observatory.pop(waiting.tag)
    daemon.provider = True
    _step(daemon)
    assert waiting.probe_tag in daemon.speed_queue and waiting.tag not in daemon.measured
    assert daemon.speed_total == len(expected) and daemon.speed_pending
    assert daemon.status()["speed_wait"] == "Общий замер скорости ждёт результатов проб Xray."

    if outcome == "answered":
        daemon.observatory[waiting.tag] = result
        _step(daemon)
    elif outcome == "failed":
        daemon.observatory[waiting.tag] = {**result, "alive": False}
        _step(daemon)
    else:
        _step(daemon, 2 * checks_interval(daemon.cfg))
    _settle(daemon)

    if outcome != "answered":
        expected.remove(waiting.tag)
    assert sorted(daemon.measured) == sorted(expected)
    assert not daemon.speed_pending and "speed_wait" not in daemon.status()


@pytest.mark.parametrize(
    ("ready_spares", "answered"), [(False, True), (True, True), (False, False)],
)
def test_bulk_speed_starts_before_xray_has_observed_members(
    daemon, monkeypatch, ready_spares, answered,
):
    members = _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    daemon.next_scan = daemon.t + 3600
    if not ready_spares:
        monkeypatch.setattr(daemon, "_fresh_scans", lambda: {})
    confirmed = daemon.observatory.copy()
    targets, _unknown = daemon._speed_targets(daemon.view(), confirmed)
    expected = {info.tag for info in targets}
    waiting = {info.probe_tag for info in targets if info.role == "proxy"}
    assert len(waiting) == len(members) > 0
    if ready_spares:
        assert expected - set(members)

    daemon.observatory.clear()
    daemon.request_speed()
    assert _step(daemon) is State.HEALTHY
    assert waiting <= set(daemon.speed_queue) and daemon.speed_pending
    assert daemon.speed_total == len(expected)
    assert not set(members).intersection(daemon.measured)
    assert daemon.status()["speed_wait"] == "Общий замер скорости ждёт результатов проб Xray."

    if answered:
        daemon.observatory.update(confirmed)
        _step(daemon)
    else:
        _step(daemon, 2 * checks_interval(daemon.cfg))
        expected.difference_update(members)
    _settle(daemon)
    assert sorted(daemon.measured) == sorted(expected)
    assert not daemon.speed_pending and "speed_wait" not in daemon.status()


@pytest.mark.parametrize("sticky", [False, True])
@pytest.mark.parametrize("kind", ["new", "active", "single"])
def test_speed_requests_wait_for_the_tick_after_xray_config_applies(
    daemon, monkeypatch, sticky, kind,
):
    first, _second = _start(daemon)
    _settle(daemon)
    daemon.cfg.speed.sticky = sticky
    daemon.measured.clear()
    daemon.next_scan = daemon.t + 3600
    view = daemon.view()
    applied = engine.read_json(daemon.paths.xray_config_file)
    targets, _unknown = daemon._speed_targets(view, daemon.observatory)
    assert len(targets) > 1

    if kind == "single":
        daemon.request_speed_one(first)
    else:
        daemon.request_speed()
        if kind == "active":
            daemon._scanned = True
            assert daemon._speed_step(view, applied, daemon.observatory, daemon.t)
            assert len(daemon.measured) == 1 and daemon.speed_pending

    before = list(daemon.measured)
    progress = daemon.speed_progress()
    records = daemon._speeds()

    def apply_after_signals():
        daemon.observatory = {}
        return True

    with monkeypatch.context() as change:
        change.setattr(daemon, "_finish_build", apply_after_signals)
        assert _step(daemon) is State.HEALTHY

    assert daemon.measured == before and daemon._speeds() == records
    assert daemon.speed_progress() == progress
    if kind == "single":
        assert daemon.speed_one_pending() == [first]
        expected = [first]
    else:
        assert daemon.speed_pending
        expected = [info.tag for info in targets]

    daemon.set_alive()
    _settle(daemon)
    assert sorted(daemon.measured) == sorted(expected)
    assert not daemon.speed_pending and not daemon.speed_one_pending()


def test_main_survives_a_daemon_restart(paths):
    daemon = _make(paths)
    first, second = _start(daemon)
    daemon.speeds = {first: 30.0, second: 90.0}
    for _ in range(3):
        _step(daemon)
    assert daemon.main["tag"] == second
    events = len(_main_events(daemon))
    daemon.store.close()

    restarted = _make(paths)  # Xray тоже перезапущен: закрепления в ядре нет
    try:
        restarted.t = daemon.t + 20
        restarted.observatory = dict(daemon.observatory)
        restarted.tick()
        assert restarted.api.state.override == second
        assert len(_main_events(restarted)) == events  # тот же основной, без нового выбора
        assert restarted.measured == []  # замеры свежие — раунд по расписанию, не сразу
    finally:
        restarted.store.close()


def test_status_shows_the_main_and_speeds(daemon):
    first, second = _start(daemon)
    daemon.speeds = {first: 30.0, second: 8.5}
    for _ in range(3):
        _step(daemon)
    status = daemon.status()
    assert status["sticky"] is True
    assert status["main"]["tag"] == first and status["main"]["mbps"] == 30.0
    by_tag = {member["tag"]: member for member in status["members"]}
    assert by_tag[first]["main"] and not by_tag[second]["main"]
    assert by_tag[second]["speed_mbps"] == 8.5
    assert status["budget"]["speed_mb"] > 0
    from xgw.watch.status import render_status

    text = render_status(status)
    assert f"Основной сервер: {first}" in text and "30 Мбит/с" in text
    assert "8,5 Мбит/с" in text and "← основной" in text


def test_failed_measurement_is_shown_and_not_repeated_until_the_round(daemon):
    first, second = _start(daemon)
    daemon.speeds = {first: None, second: 40.0}
    for _ in range(6):
        _step(daemon)
    assert daemon.measured.count(first) == 1
    assert daemon.main["tag"] == second  # у первого замер не удался
    member = next(m for m in daemon.status()["members"] if m["tag"] == first)
    assert member["speed_mbps"] is None and "тишина" in member["speed_error"]


@pytest.mark.parametrize("manual", [False, True])
def test_measurement_cut_by_a_stop_is_not_recorded(daemon, manual):
    """Отчёт 0.1.15, Д2: остановка демона прерывает замер скорости. Прерванный замер — не
    неудача сервера: в базу он не попадает, сервер снова в очереди."""
    first, _second = _start(daemon)
    stop = threading.Event()
    before = json.loads(daemon.store.get_meta("speed") or "{}")

    def cut(info, password, *, small=False):
        daemon.measured.append(info.tag)
        stop.set()
        return SpeedResult(None, 4096, 0.4, "проверка прервана: демон останавливается")

    daemon._speed = cut
    if manual:
        daemon.request_speed_one(first)
    daemon.t += 20
    daemon.run(stop)
    daemon.store = Store(daemon.paths.db_file)
    assert daemon.measured == [first]
    assert json.loads(daemon.store.get_meta("speed") or "{}") == before
    queued = next(i.probe_tag for i in daemon.view() if i.tag == first)
    assert queued in daemon.speed_queue
    if manual:
        assert queued in daemon._speed_forced and daemon.speed_one_pending() == [queued]


def test_sticky_off_removes_a_leftover_main_pin(paths):
    """Основной выключили — закрепление от прошлого запуска демон снимает сам."""
    daemon = _make(paths)
    daemon.cfg.speed.sticky = False
    first, _second = _start(daemon)
    assert daemon.api.calls == []
    daemon.store.close()
    again = _make(paths)
    try:
        again.cfg.speed.sticky = False
        again.api.state = BalancerInfo(override=first, selects=())
        again.t = daemon.t + 20
        again.observatory = dict(daemon.observatory)
        again.tick()
        assert again.api.state.override is None
    finally:
        again.store.close()


def test_status_without_sticky(daemon):
    daemon.cfg.speed.sticky = False
    _start(daemon)
    _step(daemon)
    status = daemon.status()
    assert status["sticky"] is False and status["main"] is None
    # Плановые замеры идут и без основного (07.11.2026) — их трафик в оценке суток.
    assert status["budget"]["speed_mb"] > 0
    store = Store(daemon.paths.db_file)
    try:
        assert not store.get_meta("main")
    finally:
        store.close()


def test_servers_of_unknown_price_are_not_measured(daemon):
    """Подписка ещё не сопоставлена с узлами (не получена после запуска) — цена неизвестна,
    и замера нет: сервер мог бы оказаться лимитированным."""
    _start(daemon)
    daemon._prices = lambda: {}
    for _ in range(3):
        _step(daemon)
    assert daemon.measured == [] and daemon.main is not None


def test_faster_spare_is_promoted_and_becomes_the_main(daemon):
    """Самый живой сервер может лежать в запасных (issue #1): запасной быстрее основного на
    gain_pct — после hold_minutes он встаёт в работу вместо слабейшего участника (не
    основного) и, проверенный ядром, становится основным."""
    first, second = _start(daemon)
    fast = daemon.tags("spare")[0]
    fingerprint = next(i.fingerprint for i in daemon.view() if i.tag == fast)
    daemon.speeds = {first: 60.0, second: 30.0, fast: 200.0}
    _settle(daemon)
    assert daemon.main["tag"] == first  # основной держится hold_minutes
    daemon.t += 3600
    for _ in range(30):
        _step(daemon)
        if fingerprint in {i.fingerprint for i in daemon.view() if i.role == "proxy"}:
            break
    members = {i.fingerprint: i.tag for i in daemon.view() if i.role == "proxy"}
    assert fingerprint in members and second not in daemon.tags("proxy")
    assert daemon.main["tag"] == first  # ядро новый участник ещё не проверило
    assert any("встаёт в работу вместо" in event for event in _main_events(daemon))
    daemon.set_alive()
    daemon.speeds[members[fingerprint]] = 200.0
    _step(daemon)
    assert daemon.main["tag"] == members[fingerprint]
    assert daemon.api.state.override == members[fingerprint]
    assert any("из запасных быстрее" in event for event in _main_events(daemon))


@pytest.mark.parametrize(("has_member", "sample", "extra_seconds", "outcome"), [
    (False, None, 0, "waiting"),
    (True, None, 0, "waiting"),
    (True, None, 1, "expired"),
    (True, {}, 0, "rejected"),
    (True, {"alive": True}, 1, "accepted"),
])
def test_pending_promotion_waits_for_kernel_observation(
    daemon, has_member, sample, extra_seconds, outcome,
):
    first, second = _start(daemon)
    nodes = {info.tag: info for info in daemon.view()}
    daemon._set_main(daemon._candidate(nodes[first], {}))
    pending = PendingPromotion(
        nodes[second].fingerprint, "Запасной", daemon.wall() - PROMOTE_WAIT - extra_seconds, first,
    )
    daemon._promoted = pending
    members = [nodes[first], nodes[second]] if has_member else [nodes[first]]
    observatory = {second: sample} if sample is not None else {}

    daemon._take_promoted(members, observatory)

    assert daemon._promoted is (pending if outcome == "waiting" else None)
    assert daemon.main["tag"] == (second if outcome == "accepted" else first)
    assert daemon.main_cooldown.get(pending.fingerprint) == (
        daemon.wall() + MAIN_COOLDOWN if outcome == "rejected" else None
    )


def test_pending_promotion_survives_reload(daemon):
    first, second = _start(daemon)
    nodes = {info.tag: info for info in daemon.view()}
    daemon._set_main(daemon._candidate(nodes[first], {}))
    pending = PendingPromotion(nodes[second].fingerprint, "Запасной", daemon.wall(), first)
    daemon._promoted = pending

    successor = _make(daemon.paths)
    try:
        successor.t = daemon.t
        successor.adopt(daemon)
        assert successor._promoted == pending
        successor._take_promoted([nodes[first], nodes[second]], {second: {"alive": True}})
        assert successor._promoted is None
        assert successor.main["tag"] == second
    finally:
        successor.store.close()


def test_main_is_replaced_by_the_same_country(daemon):
    """Основной отказал: замена ищется той же страны (страна и подписка отказавшего — в
    записи об основном), и событие это называет."""
    first, second = _start(daemon)
    daemon.speeds = {first: 90.0, second: 30.0}
    _step(daemon)
    assert daemon.main["tag"] == first
    country = daemon._node(next(i for i in daemon.view() if i.tag == second)).country
    assert country
    daemon._set_main(daemon._candidate(next(i for i in daemon.view() if i.tag == first), {}))
    daemon.main = {**daemon.main, "country": country, "source": "другая"}
    daemon.set_alive(**{first.replace("-", "_"): False})
    _step(daemon)
    assert daemon.main["tag"] == second
    assert any("той же страны" in event for event in _main_events(daemon))


def test_one_server_is_measured_by_its_own_button(daemon):
    """Пожелание заказчика (отчёт cores 24.10.2026): иконка у скорости сервера замеряет только
    его — сразу, и при занятом канале, без общего замера всех: фоновые замеры по-прежнему
    ждут свободного канала."""
    daemon.traffic = 0
    _first, second = _start(daemon)
    _busy_step(daemon)
    assert daemon.measured == []  # фоновый замер ждёт свободного канала
    spare = daemon.tags("spare")[0]
    spare_fp = next(info.fingerprint for info in daemon.view() if info.tag == spare)
    probe = spare.replace("spare-", "probe-")
    daemon.store.save_scan(probe, "OK", 65536, 2.0, ts=daemon.t - 3600)
    daemon.request_speed_one(spare_fp)
    assert daemon.speed_one_pending() == [spare_fp]
    _busy_step(daemon)
    assert daemon.measured == [spare]
    assert daemon.speed_one_pending() == []
    assert spare_fp in daemon._speeds()
    # Заодно свежая проверка запасного: по ней панель показывает его задержку (пинг).
    assert daemon.store.scans()[probe]["ts"] == daemon.t
    entry = next(item for item in daemon.status()["spares"] if item["tag"] == spare)
    assert entry["delay_ms"] == 500
    # По тегу участника — тоже он один (шаг со сканом запасных замер пропускает).
    daemon.request_speed_one(second)
    for _ in range(3):
        _busy_step(daemon)
        if second in daemon.measured:
            break
    assert daemon.measured == [spare, second]


@pytest.mark.parametrize("diagnosis", ["unreachable", "partial"])
def test_spare_speed_preserves_the_scan_until_probe_target_recovers(daemon, monkeypatch, diagnosis):
    _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    daemon.cfg.speed.unlimited_hours = daemon.cfg.speed.limited_hours = 0
    daemon.next_scan = daemon.t + 3600
    spare = next(info for info in daemon.view() if info.role == "spare")
    daemon.store.save_scan(spare.probe_tag, "OK", 65536, 0.8, ts=daemon.t - 30)
    daemon._note_rtt(spare, ScanResult(spare.tag, "OK", 65536, 0.8, rtt_ms=120))
    saved = daemon.store.scans()[spare.probe_tag]
    samples = []

    def probe(info, _password):
        samples.append(info.tag)
        if daemon.probe_target or daemon._diag_partial:
            return ScanResult(info.tag, "TIMEOUT", 0, 0.9, rtt_ms=900)
        return ScanResult(info.tag, "OK", 65536, 0.3, rtt_ms=50)

    if diagnosis == "unreachable":
        daemon.probe_target = "пробный адрес недоступен"
    else:
        result = ScanResult(spare.tag, "TIMEOUT", 0, 0.2, kind="connect")
        daemon._diag_partial = {spare.tag: (result, daemon.t)}

    monkeypatch.setattr(daemon, "_probe_scan", probe)
    daemon.request_speed_one(spare.fingerprint)
    with monkeypatch.context() as outage:
        outage.setattr(
            daemon, "_probe_target",
            lambda _view, _applied, signals, _now: replace(
                signals, probe_target_ok=diagnosis != "unreachable",
            ),
        )
        _step(daemon)
    assert daemon.measured == [spare.tag] and samples == []
    assert daemon._speeds()[spare.fingerprint]["ts"] == daemon.t
    assert not daemon.speed_one_pending()
    assert daemon.store.scans()[spare.probe_tag] == saved
    assert daemon.rtt_ms(spare.fingerprint) == 120

    daemon.probe_target = ""
    daemon._diag_partial.clear()
    daemon.request_speed_one(spare.fingerprint)
    _step(daemon)
    assert daemon.measured == [spare.tag, spare.tag] and samples == [spare.tag]
    assert daemon.store.scans()[spare.probe_tag]["ts"] == daemon.t
    assert daemon.rtt_ms(spare.fingerprint) == 50


@pytest.mark.parametrize("scheduled", [False, True])
def test_one_server_speed_repeats_join_the_running_measurement(daemon, monkeypatch, scheduled):
    first, second = _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    if not scheduled:
        daemon.cfg.speed.unlimited_hours = daemon.cfg.speed.limited_hours = 0
    before_queue = daemon._measure_queue
    save = daemon._save_speeds
    fingerprint = next(info.fingerprint for info in daemon.view() if info.tag == first)

    def repeat_after_transfer(*args, **kwargs):
        daemon.request_speed_one(first)
        return before_queue(*args, **kwargs)

    def repeat_before_saving(records):
        assert daemon.speed_one_pending() == [fingerprint]
        assert not daemon.speed_pending
        daemon.request_speed_one(first)
        daemon.request_speed_one(fingerprint)
        daemon.request_speed_one(second)
        assert daemon.speed_one_pending() == sorted([fingerprint, second])
        save(records)

    daemon.request_speed_one(fingerprint)
    with monkeypatch.context() as patch:
        patch.setattr(daemon, "_measure_queue", repeat_after_transfer)
        patch.setattr(daemon, "_save_speeds", repeat_before_saving)
        _step(daemon)
    assert daemon.measured == [first]
    assert daemon.speed_one_pending() == [second]

    for _ in range(2):
        _step(daemon)
    assert daemon.measured == [first, second]
    assert not daemon.speed_one_pending()

    daemon.request_speed_one(fingerprint)
    _step(daemon)
    assert daemon.measured == [first, second, first]


def test_one_server_speed_can_be_requested_after_a_result_write_error(daemon, monkeypatch):
    first, _second = _start(daemon)
    _settle(daemon)
    daemon.measured.clear()
    fingerprint = next(info.fingerprint for info in daemon.view() if info.tag == first)
    before = daemon._speeds()

    def fail(_records):
        assert daemon.speed_one_pending() == [fingerprint]
        raise OSError("test result write error")

    daemon.request_speed_one(fingerprint)
    with monkeypatch.context() as patch:
        patch.setattr(daemon, "_save_speeds", fail)
        with pytest.raises(OSError, match="test result write error"):
            _step(daemon)
    assert daemon._speeds() == before and not daemon.speed_one_pending()
    daemon.request_speed_one(fingerprint)
    _step(daemon)
    assert daemon.measured == [first, first] and not daemon.speed_one_pending()
    assert daemon._speeds()[fingerprint]["ts"] == daemon.t


def _scan_every_step(daemon: Harness, spare: str) -> None:
    """Шаг со сканом — как непрерывные пробы профилей у запасных на шлюзе 25.10.2026."""
    daemon.scan_queue.append(spare.replace("spare-", "probe-"))
    _step(daemon)


def test_the_button_works_while_every_step_scans(daemon):
    """Отчёт 0.1.18, дефект 2: сканы шли на каждом шаге, а замер ждал шага без скана —
    кнопка ↻ «крутилась, но не обновляла». Заказанный замер идёт и в шаге со сканом, один."""
    _start(daemon)
    _settle(daemon)
    first, second = daemon.tags("spare")[:2]
    daemon.measured.clear()
    daemon.request_speed_one(first)
    daemon.request_speed_one(second)
    _scan_every_step(daemon, second)
    assert len(daemon.measured) == 1  # в шаге со сканом — один
    _scan_every_step(daemon, first)
    assert sorted(daemon.measured) == sorted([first, second])
    assert daemon.speed_one_pending() == []


def test_background_waits_for_a_scan_free_step_but_not_for_ever(daemon):
    """Фоновый замер ждёт шага без скана не дольше SPEED_SCAN_WAIT, потом идёт — по одному."""
    from xgw.daemon import SPEED_SCAN_WAIT

    _start(daemon)
    _settle(daemon)
    spare = daemon.tags("spare")[0]
    daemon.speed_queue.append(spare.replace("spare-", "probe-"))  # фоновый замер подошёл
    daemon.measured.clear()
    steps = int(SPEED_SCAN_WAIT // 20)
    for _ in range(steps - 1):
        _scan_every_step(daemon, spare)
    assert daemon.measured == []
    for _ in range(3):
        _scan_every_step(daemon, spare)
    assert daemon.measured == [spare]


def test_the_button_measures_a_server_the_background_would_skip(daemon):
    """Запасной не прошёл последний скан, участник не отвечает ядру — фоновый замер их не
    берёт, а кнопку человек нажал нарочно: замер идёт (и честно записывает неудачу)."""
    first, _second = _start(daemon)
    _settle(daemon)
    measured = len(daemon.measured)
    spare = daemon.tags("spare")[0]
    probe = spare.replace("spare-", "probe-")
    daemon.store.save_scan(probe, "FROZEN", 16384, 5.0, "заморозка", ts=daemon.t)
    daemon.speeds[spare] = None
    daemon.request_speed_one(spare)
    _step(daemon)
    assert daemon.measured[measured:] == [spare]
    record = daemon._speeds()[next(i.fingerprint for i in daemon.view() if i.tag == spare)]
    assert record["mbps"] is None and "тишина" in record["error"]
    daemon.set_alive(**{first.replace("-", "_"): False})
    daemon.request_speed_one(first)
    _step(daemon)
    assert daemon.measured[-1] == first
    # Сервера уже нет в конфиге — запрос снимается, ничего не замеряется.
    daemon.request_speed_one("spare-zz-0000")
    _step(daemon)
    assert daemon.measured[-1] == first and daemon.speed_one_pending() == []


def test_main_leaves_a_server_youtube_does_not_pass(daemon):
    """Решение заказчика 31.10.2026: через основной не проходит YouTube две проверки подряд —
    основным становится другой живой участник, с причиной в событии. YouTube плох через всех —
    основной прежний: интернет важнее YouTube."""
    from xgw.watch.youtube import BLOCKED, Verdict

    first, second = _start(daemon)
    daemon.speeds = {first: 30.0, second: 90.0}
    _settle(daemon)
    assert daemon.main["tag"] == second
    daemon.youtube[second] = Verdict(BLOCKED, error="www.youtube.com: TLS: reset")
    daemon.t += daemon.cfg.speed.youtube_minutes * 60  # прошлая проверка основного устарела
    for _ in range(10):
        _step(daemon, 30.0)
        if daemon.main and daemon.main["tag"] == first:
            break
    assert daemon.main["tag"] == first and daemon.api.state.override == first
    assert any("не пропускает YouTube — выбираю другой" in event
               for event in _main_events(daemon))
    daemon.youtube[first] = Verdict(BLOCKED, error="www.youtube.com: TLS: reset")
    daemon.t += daemon.cfg.speed.youtube_minutes * 60
    for _ in range(10):
        _step(daemon, 30.0)
    assert daemon.main["tag"] == first


def test_sticky_off_still_measures_every_live_server_in_the_background(daemon):
    """07.11.2026: основной сервер выключен — скорость в панели застыла на днях давности.
    Сервер по-прежнему выбирает ядро (закрепления нет), а замеры идут по расписанию."""
    daemon.cfg.speed.sticky = False
    first, second = _start(daemon)
    _settle(daemon)
    assert {first, second} <= set(daemon.measured)
    assert set(daemon.tags("spare")) <= set(daemon.measured)
    assert daemon.main is None and daemon.api.state.override is None
    assert _main_events(daemon) == []
    measured = len(daemon.measured)
    for _ in range(5):
        _step(daemon)
    assert len(daemon.measured) == measured
    daemon.t += 3600 * 1.2
    _settle(daemon)
    assert len(daemon.measured) > measured
    assert daemon.api.state.override is None


def test_the_button_works_without_background_speed_measurements(daemon):
    """05.11.2026: при сроках замеров 0 иконка пропадала. Кнопка — просьба человека: сервер
    замеряется и без плановых замеров, а другие серверы фоном не замеряются."""
    _first, second = _start(daemon)
    _settle(daemon)
    daemon.cfg.speed.unlimited_hours = daemon.cfg.speed.limited_hours = 0
    measured = len(daemon.measured)
    for _ in range(3):
        _step(daemon)
    assert daemon.measured[measured:] == []
    daemon.request_speed_one(second)
    _step(daemon)
    assert daemon.measured[measured:] == [second]
    assert daemon.speed_one_pending() == []
    _step(daemon)
    assert daemon.measured[measured:] == [second]


@pytest.mark.parametrize("transition", ["reset", "new_choice", "unpin"])
def test_rustdesk_zapret_change_preserves_only_current_vpn(daemon, monkeypatch, transition):
    first, second = _start(daemon)
    daemon._save_pin({"tag": first, "until": None})
    daemon.api.pin("auto", first)
    base = engine.read_json(daemon.paths.xray_config_file)
    daemon.cfg.zapret2.mode = "selective"
    target = zapret2.patch(base, daemon.cfg, enabled=True)
    original = daemon.applier.apply_api_only

    def change(*args, **kwargs):
        outcome = original(*args, **kwargs)
        daemon.api.unpin("auto")
        if transition == "new_choice":
            daemon.api.pin("auto", second)
        elif transition == "unpin":
            daemon._save_pin(None)
        return outcome

    monkeypatch.setattr(daemon.applier, "apply_api_only", change)
    assert daemon._zapret2_apply(target, base)
    expected = {"reset": first, "new_choice": second, "unpin": None}
    assert daemon.api.state.override == expected[transition]


def test_mobile_groups_persist_after_refresh_and_revoke_stale_routes(daemon):
    from xgw.generator import builder

    original = daemon.source
    node, *others = original.nodes
    mobile = replace(node, name="БЕЛ. списки", source="mobile")
    daemon.source = replace(original, nodes=[mobile, *others])
    daemon.cfg.managed.mobile_lists = True
    _start(daemon)
    applied = engine.read_json(daemon.paths.xray_config_file)
    info = next(row for row in builder.applied_nodes(applied, daemon.source.nodes)
                if row.fingerprint == node.fingerprint)
    daemon._save_pin({"tag": info.tag, "until": None, "name": "старое имя"})
    daemon.api.pin("auto", info.tag)
    atomic_write_json(daemon.paths.pending_config_file, applied)
    assert any(row.get("mobile") for row in engine.load_inventory(daemon.paths))
    successor = _make(daemon.paths, source=daemon.source)
    try:
        successor.t = daemon.t
        successor.api = daemon.api
        successor.adopt(daemon)
        assert successor.refresh_pending and successor.inventory is None
        successor.tick()
        assert not successor.paths.pending_config_file.exists()
        assert successor._pin() is None and successor.api.state.override != info.tag
        for _ in range(3):
            _step(successor)
        assert all(n.fingerprint != node.fingerprint for n in successor.inventory.nodes)
        successor._save_inventory(successor.inventory)
        rows = engine.load_inventory(successor.paths)
        assert any(row["fingerprint"] == node.fingerprint and row.get("mobile") for row in rows)
        assert info.tag not in successor.tags("proxy") + successor.tags("spare")
    finally:
        successor.store.close()


@pytest.mark.parametrize("renamed", [True, False], ids=["relabeled", "replaced"])
def test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route(daemon, renamed):
    first, _second = _start(daemon)
    old_tags = {node.tag for node in daemon.view()}
    assert first in old_tags
    daemon._save_pin({"tag": first, "name": "старое имя", "until": None})
    daemon.api.pin("auto", first)
    old = engine.read_json(daemon.paths.xray_config_file)
    atomic_write_json(daemon.paths.pending_config_file, old)
    daemon.source = replace(daemon.source, nodes=[
        replace(node, name="Список для LTE",
                fingerprint=node.fingerprint if renamed else f"{index:08x}")
        for index, node in enumerate(daemon.source.nodes)
    ])
    daemon.request_refresh()
    _step(daemon)
    _step(daemon)
    # tags() enumerates raw outbounds. Only applied_nodes() excludes the
    # blackhole placeholders required by the existing routing rules.
    assert not daemon.view()
    assert daemon._pin() is None and daemon.api.state.override is None
    assert not daemon.paths.pending_config_file.exists()
    applied = engine.read_json(daemon.paths.xray_config_file)
    by_tag = {row["tag"]: row for row in applied["outbounds"]}
    assert all(by_tag[tag] == {"tag": tag, "protocol": "blackhole", "settings": {}}
               for tag in old_tags)
    assert applied["routing"] == old["routing"]
    assert not daemon.status()["members"] and not daemon.status()["spares"]
    assert daemon.status()["state"] == "ALL_DEAD"
    assert daemon._sub_failing_since is None
    rows = engine.load_inventory(daemon.paths)
    assert rows and all(row.get("mobile") for row in rows)
    # A fresh process must reach the same decision before the next feed arrives.
    restarted = _make(daemon.paths, source=daemon.source)
    try:
        restarted.t = daemon.t
        restarted.tick()
        assert not restarted.view() and restarted._pin() is None
        assert restarted.status()["state"] == "ALL_DEAD"
    finally:
        restarted.store.close()


def test_label_during_partial_refresh_retires_old_pin_and_pending_config(daemon):
    from types import SimpleNamespace

    from xgw.generator import builder

    first, second = _start(daemon)
    daemon._save_pin({"tag": first, "until": None})
    daemon.api.pin("auto", first)
    base = engine.read_json(daemon.paths.xray_config_file)
    atomic_write_json(daemon.paths.pending_config_file, base)
    inventory = daemon.inventory
    view = builder.applied_nodes(base, inventory.nodes)
    key = next(info.fingerprint for info in view if info.tag == first)
    node = next(n for n in inventory.nodes if n.fingerprint == key)
    partial = engine.Inventory([replace(node, name="Белые списки")], complete=False)
    daemon._fetch = SimpleNamespace(error=None, inventory=partial, urgent=False, asked=False)
    assert daemon._refresh_done(daemon.clock(), urgent=False)
    assert daemon.api.state.override is None and daemon._pin() is None
    assert not daemon.paths.pending_config_file.exists()
    assert all(n.fingerprint != key for n in daemon.inventory.nodes)
    applied = engine.read_json(daemon.paths.xray_config_file)
    by_tag = {row["tag"]: row for row in applied["outbounds"]}
    assert by_tag[first]["protocol"] == "blackhole"
    assert by_tag[second]["protocol"] != "blackhole"
    assert first not in {n.tag for n in builder.applied_nodes(applied)}
    assert not daemon._retire_excluded({key}, applied)
