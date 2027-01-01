"""Демон: шаг watchdog на подменённых сигналах — состояния, обновление подписки,
сканы, замена участников, откат, отложенный перезапуск, закрепление."""

import datetime
import json
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import links
import pytest
from test_nfqws2 import WorkerHost

from xgw import engine, fetch, nfqws2, usage, zapret2
from xgw.apply.applier import ApplyOutcome
from xgw.apply.singbox import SingboxOutcome
from xgw.config import Config, Subscription
from xgw.daemon import MEDIA_RETRY, MEDIA_VERIFY, SERVER_DNS_INTERVAL, Daemon, ShutdownTiming
from xgw.generator import builder, profiles
from xgw.model import raw_to_node
from xgw.parsers.common import parse_links_text
from xgw.paths import Paths, atomic_write_json
from xgw.store import SERVER_HOST_CACHE_TTL, ServerHostCache, Store
from xgw.watch import standalone
from xgw.watch.scan import ScanResult
from xgw.watch.speed import MB, SpeedResult
from xgw.watch.states import Signals, State
from xgw.watch.target import Diagnosis
from xgw.watch.youtube import CHECK_MAX_BYTES, OK, Verdict
from xgw.xraycore import metrics
from xgw.xraycore.api import ApiError, BalancerInfo

ALL_LINKS = [*links.FULL_LINKS, links.TROJAN_INSECURE]


def _inventory(link_list=ALL_LINKS, complete=True) -> engine.Inventory:
    raws, _, _ = parse_links_text("\n".join(link_list), "main")
    quotas = {"main": {"upload": 0, "download": 10**9, "total": 10**12}}
    return engine.Inventory([raw_to_node(raw, "main") for raw in raws], quotas, complete)


class FakeApi:
    def __init__(self):
        self.down = False
        self.calls: list[tuple] = []
        self.state = BalancerInfo(override=None, selects=())

    def balancer_info(self, *balancers):
        if self.down:
            raise ApiError("нет связи")
        return ""

    def balancer_state(self, balancer):
        if self.down:
            raise ApiError("нет связи")
        return self.state

    def pin(self, balancer, tag):
        self.calls.append(("pin", tag))
        self.state = BalancerInfo(override=tag, selects=self.state.selects)

    def unpin(self, balancer):
        self.calls.append(("unpin",))
        self.state = BalancerInfo(override=None, selects=self.state.selects)


class FakeService:
    def __init__(self):
        self.active = True
        self.pending = False  # systemd сам ждёт RestartSec
        self.starts = 0

    def is_active(self):
        return self.active

    def runtime_generation(self):
        return "test-xray" if self.active else None

    def restart_pending(self):
        return self.pending

    def start(self):
        self.starts += 1

    def restart(self):
        self.restarts = getattr(self, "restarts", 0) + 1


class FakeApplier:
    def __init__(self, paths=None):
        self.paths = paths
        self.rollbacks: list[str] = []
        self.rollback_mode = "rollback"
        self.api_only: list[dict] = []
        self.api_only_mode = "api"

    def apply_api_only(self, config, *, base, source=None):
        self.api_only.append(config)
        if self.api_only_mode == "api" and self.paths.xray_config_file.exists():
            assert json.loads(self.paths.xray_config_file.read_text(encoding="utf-8")) == base
            self.paths.xray_config_file.write_text(json.dumps(config), encoding="utf-8")
        return ApplyOutcome(self.api_only_mode)

    def retire_routes(self, config, *, base):
        return self.apply_api_only(config, base=base)

    def rollback(self, reason):
        self.rollbacks.append(reason)
        return ApplyOutcome(self.rollback_mode, detail=reason)


class FakeSingbox:
    """Второе ядро без процесса: конфиг лежит в файле, служба — флаги."""

    def __init__(self, paths: Paths):
        self.paths = paths
        self.is_alive = True
        self.restart_error: str | None = None
        self.restarts = 0
        self.rollbacks: list[str] = []
        self.rollback_mode = "rollback"
        self.reject = ""
        self.applied: list[tuple[dict | None, bool]] = []

    def read(self):
        return engine.read_json(self.paths.singbox_config_file)

    def sync_generation(self):
        pass

    def expected(self):
        return self.read() is not None

    def alive(self):
        return self.is_alive

    def restart(self):
        self.restarts += 1
        if self.restart_error is None:
            self.is_alive = True
        return self.restart_error

    def rollback(self, reason):
        self.rollbacks.append(reason)
        return SingboxOutcome(self.rollback_mode, reason)

    def apply(self, config, *, reload):
        self.applied.append((config, reload))
        current = self.read()
        if config is None:
            if current is None:
                return SingboxOutcome("unchanged")
            if not reload:
                return SingboxOutcome("deferred")
            self.paths.singbox_config_file.unlink()
            return SingboxOutcome("removed")
        if config == current:
            self.paths.singbox_pending_file.unlink(missing_ok=True)
            return SingboxOutcome("unchanged")
        if not reload:
            self.paths.singbox_config_dir.mkdir(parents=True, exist_ok=True)
            atomic_write_json(self.paths.singbox_pending_file, config)
            return SingboxOutcome("deferred")
        if self.reject:
            return SingboxOutcome("rejected", self.reject)
        self.paths.singbox_config_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_json(self.paths.singbox_config_file, config)
        self.paths.singbox_pending_file.unlink(missing_ok=True)
        return SingboxOutcome("started" if current is None else "reloaded")


class Harness(Daemon):
    """Демон, у которого всё внешнее — метрики, проверки, подписки, ядро — подменено."""

    def __init__(
        self, cfg: Config, paths: Paths, *, fragment: str = "off",
        hosts: list[str] | None = None, **kwargs,
    ):
        self.t = time.time()  # и «монотонные», и настенные часы демона; двигаются вручную
        # Дробление ClientHello (0.1.11) проверяют отдельные тесты (fragment="auto"): в
        # остальных запасные с TLS и REALITY, которые не отвечают, иначе проверялись бы ещё
        # и в другом режиме, и сборок конфига было бы больше, чем ждут эти тесты.
        cfg.fragment.mode = fragment
        # Проверочные хосты по кругу (0.1.18) — в своих тестах; в остальных пробы, как прежде,
        # качают один probe.url.
        cfg.probe.urls = list(hosts or [])
        super().__init__(
            cfg, paths, xray_bin=Path("no-such-xray"),
            clock=lambda: self.t, wall=lambda: self.t, **kwargs,
        )
        self.api = FakeApi()
        self.service = FakeService()
        self.applier = FakeApplier(paths)
        self.singbox = FakeSingbox(paths)
        self.singbox_ok = False  # sing-box в тестах включают отдельные тесты (dual-core)
        self.now_time = lambda: datetime.time(12, 0)
        self.observatory: dict | None = {}  # None — метрики недоступны
        self.provider = True
        self.resolver_results: list[dict] = []  # итог проверки резолверов (ТЗ R4a)
        self.derp_error: str | None = None  # DERP напрямую: "" — отвечает, None — нечем проверять
        self.e2e = True
        self.location: str | None = None
        self.via_location: str | None = None  # страна выхода явно через http-in Xray
        self.source = _inventory()
        self.collected: list[bool] = []  # значения via_xray
        self.applied: list[tuple[dict, bool]] = []
        self.apply_mode = "api"
        self.verdicts: dict[str, str] = {}  # probe-тег → вердикт скана
        self.rtt_on = False  # RTT участников (Daemon._rtt_step) — только в своём тесте
        self.shadow: dict[str, str] | None = None  # тег → вердикт теневой пробы (ДОП-3)
        self.default_verdict = "OK"
        self.scanned: list[str] = []
        self.scan_urls: dict[str, str] = {}  # тег → адрес последней проверки
        self.e2e_checks = 0
        self.base_ping = False  # базовый запрос через VPN (проверка «не отвечает probe.url»)
        self.direct = ""  # probe.url напрямую: пусто — отдаётся, иначе класс сбоя
        self.failures: dict[str, ScanResult] = {}  # probe-тег → результат пробы с ошибкой
        self.speeds: dict[str, float | None] = {}  # тег → скорость замера (None — не удался)
        self.default_speed: float | None = 50.0
        self.measured: list[str] = []
        self.small: list[bool] = []  # короткий ли был замер (ТЗ R6)
        self.totals: dict[str, int] = {}  # счётчики трафика участников (uplink + downlink)
        self.during_speed: dict[str, int] = {}
        self._before: set[str] = set()
        self.traffic: int | None = None  # байт через серверы (счётчик Xray); None — нет
        self.downlinks: dict[str, int] = {}  # downlink участников (тег → байт, счётчик Xray)
        self.youtube: dict[str, Verdict] = {}  # тег → итог проверки YouTube (по умолчанию годен)
        self.youtube_checked: list[str] = []

    def _read_observatory(self):
        if self.observatory is None:
            raise OSError("metrics down")
        outbound = {tag: {"downlink": value, "uplink": 0} for tag, value in self.downlinks.items()}
        if self.traffic is not None:
            outbound["proxy-x"] = {"downlink": self.traffic, "uplink": 0}
        self._metrics = {"stats": {"outbound": outbound}} if outbound else {}
        return self.observatory

    def _downlink_now(self, tag):
        return self.downlinks.get(tag)

    def _traffic_now(self, tag):
        # Счётчик трафика сервера (uplink + downlink) до и после замера (ТЗ R5.3): второй вызов
        # видит ещё и трафик клиентов за время замера (during_speed: тег → байт).
        value = self.totals.get(tag)
        if value is None:
            return None
        if tag in self._before:
            self._before.discard(tag)
            self.totals[tag] = value + self.during_speed.get(tag, 0)
            return self.totals[tag]
        self._before.add(tag)
        return value

    def _check_provider(self):
        return self.provider

    def _check_resolvers(self):
        return list(self.resolver_results)  # тесты не ходят в DNS (ТЗ R4a — в своих тестах)

    def _shadow_verdict(self, info):
        """Теневая проба (ДОП-3): по умолчанию её нет — как до 0.2.0, проба на месте."""
        return self.shadow.get(info.tag) if self.shadow is not None else None

    def _rtt_step(self, view, applied, observatory):
        """RTT участников (0.2.0) — в своём тесте: иначе их проверки попадали бы в scanned."""
        if self.rtt_on:
            super()._rtt_step(view, applied, observatory)

    def _check_derp(self):
        return self.derp_error

    def _check_e2e(self):
        self.e2e_checks += 1
        if self.e2e:
            # Сквозная проверка прошла — проверочный хост ответил (watch/hosts.py): так ядро
            # возвращается на probe.url, когда он снова отвечает.
            self.hosts.answered(self.cfg.probe.url)
        return self.e2e

    def _check_leak(self):
        return self.location

    def _exit_via_xray(self):
        return self.via_location

    def _collect(self, via_xray):
        self.collected.append(via_xray)
        return self.source

    def _assemble(self, prefer, reserve=None, profiles=None, reload_singbox=None, *, snapshot=None):
        cfg, inventory, scores, failed = snapshot if snapshot is not None else (
            self.cfg, self.inventory, self._scores_now(), self._singbox_failed,
        )
        return engine.assemble(
            cfg, self.paths, inventory, mark=None, logger=self.log,
            xray_bin=None, check=False, prefer=prefer, scores=scores,
            reserve=reserve,
            profiles=profiles, reload_singbox=reload_singbox,
            singbox_ok=self.singbox_ok and not failed,
        )

    def _apply(self, config, *, urgent, singbox=None, source=None):
        rejected = self._apply_singbox(singbox)
        if rejected is not None:
            return rejected
        if config == engine.read_json(self.paths.xray_config_file):
            return ApplyOutcome("unchanged")
        self.applied.append((config, urgent))
        if self.apply_mode in ("api", "restart"):
            atomic_write_json(self.paths.xray_config_file, config)
            self.paths.pending_config_file.unlink(missing_ok=True)
        return ApplyOutcome(self.apply_mode)

    def _scan(self, info, password, url=None):
        self.scanned.append(info.tag)
        self.scan_urls[info.tag] = url or self.cfg.probe.url
        if "*" in self.failures or info.probe_tag in self.failures:
            failure = self.failures.get(info.probe_tag) or self.failures["*"]
            return ScanResult(info.tag, failure.verdict, failure.bytes_read, failure.seconds,
                              failure.error, failure.kind, failure.status)
        verdict = self.verdicts.get(info.probe_tag, self.default_verdict)
        return ScanResult(info.tag, verdict, 65536 if verdict == "OK" else 16384, 0.5)

    def _base_ping(self, members=(), password=""):
        return self.base_ping

    def _scan_gap(self, seconds):
        """Пауза между плановыми пробами (п. 330): в тестах не ждёт и часов не двигает —
        только запоминается (tests/test_select_robust.py проверяет её отдельно)."""
        self.gaps = [*getattr(self, "gaps", []), seconds]
        return False

    def _speed(self, info, password, *, small=False):
        self.measured.append(info.tag)
        self.small.append(small)
        mbps = self.speeds.get(info.tag, self.default_speed)
        if mbps is None:
            return SpeedResult(None, 16384, 5.0, "тишина 5 с после 16384 байт тела")
        return SpeedResult(mbps, 10_000_000, round(80.0 / mbps, 2))

    def _direct_probe(self):
        return self.direct

    def _youtube_check(self, info, password, *, client, measure):
        self.youtube_checked.append(info.tag)
        return self.youtube.get(info.tag, Verdict(OK, 40.0 if measure else None, 4_000_000))

    # --- удобства для тестов ---

    def tags(self, role: str) -> list[str]:
        config = engine.read_json(self.paths.xray_config_file)
        return [o["tag"] for o in config["outbounds"] if o["tag"].startswith(role + "-")]

    def view(self) -> list:
        return builder.applied_nodes(
            engine.read_json(self.paths.xray_config_file),
            self.inventory.nodes if self.inventory else (),
        )

    def set_alive(self, **overrides: bool) -> None:
        """Все участники живы, кроме перечисленных (тег с «_» вместо «-»)."""
        dead = {tag.replace("_", "-") for tag, alive in overrides.items() if not alive}
        self.observatory = {
            tag: {"alive": tag not in dead, "delay": 0.05} for tag in self.tags("proxy")
        }

    def events(self) -> list[str]:
        store = Store(self.paths.db_file)
        try:
            return [f"{e['kind']}: {e['detail']}" for e in store.recent_events(50)]
        finally:
            store.close()

    def status(self) -> dict:
        return json.loads(self.paths.status_file.read_text(encoding="utf-8"))


@pytest.fixture()
def daemon(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []  # без сети: домены серверов в тестах не резолвим
    # Основной сервер (0.1.9) проверяется отдельно (test_daemon_main.py): здесь ядро само
    # выбирает сервер, как до него, и вызовы API в тестах прежние.
    cfg.speed.sticky = False
    # Плановые замеры без основного идут (ASSUMPTIONS п. 325): здесь их нет, как прежде.
    cfg.speed.unlimited_hours = cfg.speed.limited_hours = 0
    instance = Harness(cfg, paths)
    yield instance
    instance.store.close()


def _started(daemon: Harness) -> Harness:
    """Демон после первого шага: конфиг собран и применён, запасные проверены,
    участники живы."""
    daemon.tick()
    daemon.set_alive()
    daemon.applied.clear()
    daemon.collected.clear()
    daemon.scanned.clear()
    return daemon


def _finish_queued_rotation(daemon: Harness) -> None:
    """Пройти очередь сборки и дождаться готового результата между шагами."""
    queued = daemon._build_next
    assert queued is not None and queued.reason == "замена участника"
    daemon.tick()
    job = daemon._build
    assert job is not None and job.request.reason == "замена участника"
    assert job.done.wait(5)
    daemon.tick()


def test_first_tick_builds_and_starts(daemon):
    assert daemon.tick() is State.HEALTHY
    assert len(daemon.applied) == 1 and daemon.applied[0][1] is True  # первый запуск — срочно
    assert daemon.collected == [False]  # Xray ещё нет — подписка напрямую
    assert len(daemon.tags("proxy")) == 2 and len(daemon.tags("spare")) == 3
    status = daemon.status()
    assert status["daemon"] is True and status["state"] == "HEALTHY"
    assert [member["alive"] for member in status["members"]] == [None, None]  # проб ещё не было
    assert all(member["name"] for member in status["members"])


def test_healthy_tick_scans_spares_and_writes_status(daemon):
    daemon.tick()
    # Первый скан — сразу; вместе с запасными один раз проверяются и сами участники.
    assert sorted(daemon.scanned) == sorted(daemon.tags("proxy") + daemon.tags("spare"))
    _started(daemon)
    assert daemon.tick() is State.HEALTHY
    assert daemon.applied == []  # подписка не изменилась — применять нечего
    assert daemon.scanned == []  # следующий скан — только через scan_spares_minutes
    status = daemon.status()
    assert {spare["verdict"] for spare in status["spares"]} == {"OK"}
    assert all(member["alive"] for member in status["members"])
    assert status["quota"]["main"]["total"] == 10**12
    daemon.t += daemon.cfg.probe.scan_spares_minutes * 60 * 1.3
    daemon.next_refresh = daemon.t + 3600
    daemon.tick()
    assert len(daemon.scanned) == 3


def test_scan_does_not_block_watchdog(daemon):
    """Скан идёт порциями в пределах бюджета времени шага."""
    _started(daemon)
    original = daemon._scan

    def slow(info, password, url=None):
        daemon.t += 5.0  # каждый скан «занимает» 5 с
        return original(info, password, url)

    daemon._scan = slow
    daemon.next_scan = 0.0  # пора сканировать заново
    daemon.tick()
    assert len(daemon.scanned) == 1 and daemon._planned_scan_deferred
    assert {"core_metrics", "provider_check", "end_to_end", "probe_target", "scan_queue"} <= (
        daemon._tick_detail_spent.keys()
    )
    daemon.tick()
    assert len(daemon.scanned) == 2  # на дополнительную плановую пробу не хватило окна
    daemon.tick()
    assert len(daemon.scanned) == 3


def test_dead_member_is_replaced_after_rotate_after_min(daemon, monkeypatch):
    def forbid_system_proxy(*args, **kwargs):
        raise AssertionError("сборка проверила системный HTTP-вход Xray из теста")

    monkeypatch.setattr(engine, "socket", SimpleNamespace(create_connection=forbid_system_proxy))
    _started(daemon)
    victim, survivor = daemon.tags("proxy")
    daemon.set_alive(**{victim.replace("-", "_"): False})

    assert daemon.tick() is State.DEGRADED
    assert daemon.applied == []  # мёртв меньше rotate_after_min (15 мин) — ждём
    daemon.t += 14 * 60
    daemon.tick()
    assert daemon.applied == []
    daemon.t += 2 * 60
    daemon.tick()
    daemon.tick()
    assert len(daemon.applied) == 1 and daemon.applied[0][1] is False
    members = daemon.tags("proxy")
    assert victim not in members and survivor in members
    assert victim.replace("proxy-", "spare-") in daemon.tags("spare")
    assert any(event.startswith("rotation:") for event in daemon.events())


def _fingerprint(daemon: Harness, tag: str) -> str:
    return next(info.fingerprint for info in daemon.view() if info.tag == tag)


def _by_level(daemon: Harness) -> tuple[str, list[str]]:
    """Первый тик с одним сервером высокого уровня (обычно он был бы запасным):
    его отпечаток и отпечатки остальных (средних) серверов."""
    nodes = sorted(node.fingerprint for node in _inventory().nodes if not node.keep_tag)
    high = nodes[-1]
    daemon.cfg.managed.priority = {high: "high"}
    _started(daemon)
    return high, [fp for fp in nodes if fp != high]


def _stranded_events(daemon: Harness) -> list[str]:
    return [e for e in daemon.events() if e.startswith("rotation:") and "заменить некем" in e]


def test_dead_member_with_a_spare_of_its_class_keeps_the_usual_text(daemon):
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    victim = daemon.tags("proxy")[0]
    daemon.set_alive(**{victim.replace("-", "_"): False})
    assert daemon.tick() is State.DEGRADED
    status = daemon.status()
    assert status["action"] == "часть серверов недоступна — замена на запасные"
    assert status["stranded"] == "" and not _stranded_events(daemon)


def _mixed_inventory() -> engine.Inventory:
    """Первые два сервера — подписки «main» с лимитом трафика, остальные — безлимитной «free»."""
    raws, _, _ = parse_links_text("\n".join(ALL_LINKS), "main")
    nodes = [raw_to_node(raw, "main" if index < 2 else "free") for index, raw in enumerate(raws)]
    quotas = {"main": {"upload": 0, "download": 10**9, "total": 10**12}}
    return engine.Inventory(nodes, quotas, True)


def test_limited_servers_kept_in_work_by_priority_are_warned_about(daemon):
    """«Высокий» стоит у лимитированных серверов, а безлимитные живы, но уровнем ниже:
    трафик тратит квоту только из-за приоритета (испытание 24.10.2026: четыре сервера x10
    «высокий», 34 живых безлимитных). Предупреждение — в статусе и одно событие; сервер
    выбран вручную — совет и про «Автовыбор»."""
    daemon.source = _mixed_inventory()
    limited = [
        node.fingerprint for node in daemon.source.nodes
        if node.source == "main" and not node.keep_tag
    ]
    daemon.cfg.managed.priority = dict.fromkeys(limited, "high")
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    assert {_fingerprint(daemon, tag) for tag in daemon.tags("proxy")} == set(limited)
    daemon.tick()
    unlimited = len(daemon.tags("spare"))
    warning = daemon.status()["class_warning"]
    assert warning == (
        "в работе — лимитированные серверы x1 уровня «высокий», а живые безлимитные серверы "
        f"({unlimited}) стоят уровнем ниже, «средний»: приоритет важнее стоимости, и трафик "
        "тратит квоту подписки (x1). Если так не задумано, верните серверам в работе уровень "
        "«средний»."
    )
    daemon.tick()
    assert [e for e in daemon.events() if e.startswith("priority: в работе — лимитированные")] \
        == [f"priority: {warning}"]
    text = __import__("xgw.watch.status", fromlist=["render_status"]).render_status(
        daemon.status()
    )
    assert f"Внимание: {warning}" in text
    daemon.store.set_meta("pin", json.dumps({"tag": daemon.tags("proxy")[0], "until": None}))
    daemon.tick()
    assert daemon.status()["class_warning"].endswith(
        "верните серверам в работе уровень «средний» и нажмите «Автовыбор»: пока сервер выбран "
        "вручную, шлюз серверы в работе на другой класс не меняет."
    )
    assert len([e for e in daemon.events() if e.startswith("priority: в работе")]) == 1


def test_class_warning_needs_fresh_live_unlimited_servers_of_a_lower_level():
    from xgw.watch.status import class_warning

    cfg = Config()
    now = 2_000_000_000.0
    members = [{"priority": "medium", "cost": 10.0}]
    spares = [{"priority": "low", "cost": 0.0, "verdict": "OK", "scanned": now - 60}]
    text = class_warning(cfg, members, spares, None, now)
    assert text.startswith("в работе — лимитированные серверы x10 уровня «средний»")
    assert text.endswith("Если так не задумано, поставьте безлимитным уровень «средний».")
    assert class_warning(cfg, members, [{**spares[0], "verdict": "TIMEOUT"}], None, now) == ""
    # Скан старше двух периодов scan_spares_minutes — не в счёт, как и у замены участников.
    stale = {**spares[0], "scanned": now - 3 * 3600}
    assert class_warning(cfg, members, [stale], None, now) == ""
    # В работе безлимитные — квоту не тратят, предупреждать не о чем.
    assert class_warning(cfg, [{"priority": "high", "cost": 0.0}], spares, None, now) == ""
    # Безлимитный того же уровня — класс лучше: на него шлюз перейдёт сам.
    same = {**spares[0], "priority": "medium"}
    assert class_warning(cfg, members, [same], None, now) == ""


def test_frozen_spares_are_not_promoted(daemon):
    daemon.cfg.filters.rotate_after_min = 0
    daemon.default_verdict = "FROZEN"
    _started(daemon)
    victim = daemon.tags("proxy")[0]
    daemon.set_alive(**{victim.replace("-", "_"): False})
    for _ in range(3):
        assert daemon.tick() is State.DEGRADED
    assert daemon.applied == []  # менять не на кого
    assert victim in daemon.tags("proxy")


def test_stale_scans_trigger_rescan_before_rotation(daemon):
    """Менять пора, а сканы устарели: сначала внеочередной скан, потом замена."""
    daemon.cfg.filters.rotate_after_min = 0
    _started(daemon)
    daemon.t += 3 * 3600  # сканы трёхчасовой давности не в счёт
    daemon.next_scan = daemon.t + 3600  # и плановый скан не скоро
    daemon.next_refresh = daemon.t + 3600
    daemon.scanned.clear()
    victim = daemon.tags("proxy")[0]
    daemon.set_alive(**{victim.replace("-", "_"): False})
    daemon.tick()
    assert daemon.applied == [] and daemon.scanned == []  # на этом шаге скан только заказан
    assert daemon.status()["selection"]["rotation_decision"] == "rescan_requested"
    daemon.refresh_wait = None  # Сверяем применённую замену после повторного скана.
    daemon.tick()
    assert len(daemon.scanned) == 3
    assert len(daemon.applied) == 1 and victim not in daemon.tags("proxy")


def test_all_dead_refreshes_directly_and_rotates_at_once(daemon):
    _started(daemon)
    daemon.refresh_wait = None
    daemon.next_refresh = daemon.t + 3600
    old_members, spares = daemon.tags("proxy"), daemon.tags("spare")
    daemon.set_alive(**{tag.replace("-", "_"): False for tag in old_members})

    assert daemon.tick() is State.ALL_DEAD
    assert daemon.collected == [False]  # внеочередное обновление — напрямую, мимо Xray
    # и внеочередной скан: каждый запасной проверен на этом же шаге (вместе с упавшими
    # участниками; запасные — до смены состояния и ещё раз сканом ALL_DEAD)
    assert set(spares) <= set(daemon.scanned)
    # Запрос замены на том же шаге, без ожидания rotate_after_min.
    assert daemon.applied == []
    assert daemon._build_next is not None and daemon._build_next.urgent
    _finish_queued_rotation(daemon)
    assert len(daemon.applied) == 1
    assert daemon.applied[0][1] is True
    assert not set(old_members) & set(daemon.tags("proxy"))
    assert any(event.startswith("ALL_DEAD:") for event in daemon.events())
    # пока все мертвы, подписка не опрашивается на каждом шаге
    assert len(daemon.collected) == 1


def test_e2e_failures_lead_to_all_dead(daemon):
    """Участники по метрикам живы, но загрузка через http-in не идёт."""
    _started(daemon)
    daemon.e2e = False
    states = [daemon.tick() for _ in range(3)]
    assert states == [State.HEALTHY, State.HEALTHY, State.ALL_DEAD]  # fail_threshold = 3
    daemon.e2e = True
    assert daemon.tick() is State.HEALTHY


def test_xray_down_waits_for_systemd_restart(daemon):
    """Третий аудит 0.2.0: пока systemd сам ждёт RestartSec, демон не добавляет свой start
    (StartLimitBurst), а откат на last-good идёт как обычно."""
    _started(daemon)
    daemon.observatory = None
    daemon.api.down = True
    daemon.service.active, daemon.service.pending = False, True
    assert daemon.tick() is State.XRAY_DOWN
    assert daemon.tick() is State.XRAY_DOWN
    assert daemon.service.starts == 0 and len(daemon.applier.rollbacks) == 1
    daemon.service.pending = False  # systemd сдался (или служба остановлена) — поднять самим
    daemon.tick()
    assert daemon.service.starts == 1


def test_xray_down_restarts_then_rolls_back_once(daemon):
    _started(daemon)
    daemon.observatory = None
    daemon.api.down = True
    daemon.service.active = False

    assert daemon.tick() is State.XRAY_DOWN
    assert daemon.service.starts == 1 and daemon.applier.rollbacks == []
    assert daemon.e2e_checks == 1  # при лежащем Xray сквозная проверка не запускается
    assert daemon.tick() is State.XRAY_DOWN
    assert len(daemon.applier.rollbacks) == 1  # после двух неудач — откат на last-good
    daemon.tick()
    assert len(daemon.applier.rollbacks) == 1  # один откат на инцидент
    assert any(event.startswith("rollback:") for event in daemon.events())

    daemon.api.down = False  # метрик нет, но API отвечает — ядро живо
    assert daemon.tick() is State.HEALTHY
    daemon.api.down = True
    daemon.tick()
    daemon.tick()
    assert len(daemon.applier.rollbacks) == 2  # новый инцидент — новый отсчёт


def test_wan_down_keeps_quiet(daemon):
    _started(daemon)
    daemon.provider = False
    daemon.next_refresh = 0.0
    checks_before = daemon.e2e_checks
    assert daemon.tick() is State.WAN_DOWN
    assert daemon.collected == [] and daemon.scanned == []  # ни подписок, ни сканов
    assert daemon.e2e_checks == checks_before


def test_incomplete_subscription_is_not_applied(daemon):
    """Подписку получить не удалось даже из кэша — её серверы из ядра не убираем."""
    _started(daemon)
    before = daemon.tags("proxy") + daemon.tags("spare")
    daemon.source = _inventory(links.FULL_LINKS[:1], complete=False)
    daemon.next_refresh = 0.0
    daemon.refresh_wait = None
    daemon.tick()
    assert daemon.applied == []
    assert daemon.tags("proxy") + daemon.tags("spare") == before
    assert any(event.startswith("subscription:") for event in daemon.events())


def test_subscription_change_is_applied_on_refresh(daemon):
    _started(daemon)
    daemon.source = _inventory(links.FULL_LINKS)  # один сервер пропал из подписки
    daemon.next_refresh = 0.0
    daemon.refresh_wait = None
    daemon.tick()
    assert len(daemon.applied) == 1 and daemon.collected == [True]  # Xray жив — через него
    assert len(daemon.tags("proxy")) + len(daemon.tags("spare")) == 4


def test_rejected_config_raises_event(daemon):
    _started(daemon)
    before = daemon.paths.xray_config_file.read_bytes()
    daemon.source = _inventory(links.FULL_LINKS)
    daemon.next_refresh = 0.0
    daemon.apply_mode = "rejected"
    daemon.refresh_wait = None
    daemon.tick()
    assert any("apply:" in event and "отклонён" in event for event in daemon.events())
    assert daemon.paths.xray_config_file.read_bytes() == before


def test_pending_restart_waits_for_window(daemon):
    _started(daemon)
    pending = engine.read_json(daemon.paths.xray_config_file)
    pending["policy"]["levels"]["0"]["connIdle"] = 999
    atomic_write_json(daemon.paths.pending_config_file, pending)
    daemon.apply_mode = "restart"

    daemon.tick()
    assert daemon.applied == []  # 12:00 — вне окна 04:00–05:00
    assert daemon.status()["pending_restart"] is True
    daemon.now_time = lambda: datetime.time(4, 30)
    daemon.tick()
    assert [config for config, _urgent in daemon.applied] == [pending]
    assert not daemon.paths.pending_config_file.exists()


def test_deferred_dns_waits_for_window_and_core_update(daemon, monkeypatch):
    _started(daemon)
    daemon.paths.dns_hosts_pending_file.touch()
    apply_hosts = Mock(return_value=ApplyOutcome("unchanged"))
    monkeypatch.setattr(daemon.applier, "apply_deferred_hosts", apply_hosts, raising=False)
    daemon.tick()
    assert daemon.status()["pending_restart"] is True
    daemon.now_time = lambda: datetime.time(4, 30)
    monkeypatch.setattr("xgw.daemon.cores.job_active", lambda *_: True)
    daemon.tick()
    apply_hosts.assert_not_called()
    monkeypatch.setattr("xgw.daemon.cores.job_active", lambda *_: False)
    daemon.tick()
    apply_hosts.assert_called_once_with()


def test_pending_restart_is_urgent_when_all_dead(daemon):
    _started(daemon)
    pending = engine.read_json(daemon.paths.xray_config_file)
    pending["policy"]["levels"]["0"]["connIdle"] = 999
    atomic_write_json(daemon.paths.pending_config_file, pending)
    daemon.apply_mode = "restart"
    daemon.set_alive(**{tag.replace("-", "_"): False for tag in daemon.tags("proxy")})
    daemon.tick()
    assert daemon.applied == [(pending, True)]  # ALL_DEAD — перезапуск сразу, окна не ждём


def test_rejected_pending_is_dropped(daemon):
    _started(daemon)
    atomic_write_json(daemon.paths.pending_config_file, {"broken": True})
    daemon.apply_mode = "rejected"
    daemon.now_time = lambda: datetime.time(4, 30)
    daemon.tick()
    assert not daemon.paths.pending_config_file.exists()
    daemon.applied.clear()
    daemon.tick()
    assert daemon.applied == []  # отклонённый конфиг не перепроверяется на каждом шаге


def test_pin_expires_and_is_restored_after_apply(daemon):
    _started(daemon)
    target = daemon.tags("proxy")[0]
    daemon.store.set_meta("pin", json.dumps({"tag": target, "until": daemon.t + 60}))

    pending = engine.read_json(daemon.paths.xray_config_file)
    pending["policy"]["levels"]["0"]["connIdle"] = 999
    atomic_write_json(daemon.paths.pending_config_file, pending)
    daemon.apply_mode = "restart"  # перезапуск сбросит закрепление в ядре
    daemon.now_time = lambda: datetime.time(4, 30)
    daemon.tick()
    assert daemon.api.calls == [("pin", target)]  # …поэтому оно выставляется заново
    assert daemon.status()["pin"]["tag"] == target

    daemon.t += 61
    daemon.tick()
    assert daemon.api.calls[-1] == ("unpin",)
    assert daemon.store.get_meta("pin") == ""
    assert daemon.status()["pin"] is None
    daemon.tick()
    assert daemon.api.calls.count(("unpin",)) == 1
    assert sum(event.startswith("pin: [watchdog:expired] ") for event in daemon.events()) == 1


def test_leak_is_checked_only_with_capture(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.dns.bootstrap = []
    cfg.filters.exclude_regex = ""
    capture = {"on": False, "reapplied": 0}

    def reapply():
        capture["reapplied"] += 1

    daemon = Harness(cfg, paths, capture_active=lambda: capture["on"], reapply_capture=reapply)
    try:
        _started(daemon)
        daemon.location = "RU"
        assert daemon.tick() is State.HEALTHY  # перехват выключен — выход в RU не утечка
        capture["on"] = True
        assert daemon.tick() is State.LEAK
        assert capture["reapplied"] == 1
        daemon.location = "NL"
        daemon.t += 400  # следующая проверка утечки — через 5 минут
        assert daemon.tick() is State.HEALTHY
    finally:
        daemon.store.close()


def test_budget_warning_is_reported_once(daemon):
    daemon.cfg.probe.interval = "10s"  # 2 участника × 57 620 Б × 8640 ≈ 1 ГБ в сутки
    daemon.cfg.probe.max_daily_probe_mb = 900
    _started(daemon)
    daemon.tick()
    daemon.tick()
    budget_events = [event for event in daemon.events()
                     if event.startswith("budget:") and "лимита" in event]
    assert len(budget_events) == 1
    assert daemon.status()["budget"]["warnings"]


def test_run_survives_failing_tick(daemon):
    """Исключение в одном шаге не останавливает демон."""
    stop = threading.Event()
    calls = {"count": 0}

    def tick():
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("сбой шага")
        stop.set()
        return State.HEALTHY

    daemon.tick = tick
    daemon.cfg.watchdog.interval_s = 0
    daemon.run(stop)
    assert calls["count"] == 2
    daemon.store = Store(daemon.paths.db_file)  # run() закрыл хранилище — для teardown


def test_pin_is_dropped_when_node_leaves_balancer(daemon):
    _started(daemon)
    daemon.store.set_meta("pin", json.dumps({"tag": "proxy-zz-0000", "until": daemon.t + 600}))
    daemon.source = _inventory(links.FULL_LINKS)
    daemon.next_refresh = 0.0
    daemon.tick()
    assert daemon.api.calls == []  # закреплять нечего: такого сервера нет
    assert daemon.store.get_meta("pin") == ""
    assert any(event.startswith("pin: [watchdog:removed] ") for event in daemon.events())


def test_hung_xray_is_restarted_when_nothing_to_roll_back(daemon):
    """Служба числится запущенной, но не отвечает, а last-good совпадает с текущим
    конфигом: откат ничего не даст — демон перезапускает службу сам."""
    _started(daemon)
    daemon.observatory = None
    daemon.api.down = True
    daemon.applier.rollback_mode = "unchanged"
    daemon.tick()
    assert daemon.service.starts == 0  # служба «активна» — запускать нечего
    daemon.tick()
    assert daemon.service.restarts == 1
    daemon.tick()
    assert daemon.service.restarts == 1  # один раз на инцидент
    assert any("служба перезапущена" in event for event in daemon.events())


def test_failed_subscription_is_retried_sooner_but_not_every_tick(daemon):
    daemon.source = engine.Inventory([], {}, False)  # ни серверов, ни кэша
    daemon.tick()
    daemon.tick()
    daemon.tick()
    assert daemon.collected == [False]  # один опрос, а не на каждом шаге
    daemon.t += 150  # повтор — через пару минут, а не через refresh_minutes (час)
    daemon.source = _inventory()
    assert daemon.tick() is State.HEALTHY
    assert len(daemon.collected) == 2 and len(daemon.applied) == 1


# --- перехват: слежение за правилами, fail_mode = open, утечка -------------------


class FakeCapture:
    """Перехват на подменённом ядре: режим, загружены ли правила, история вызовов."""

    def __init__(self):
        self.state = "on"
        self.is_loaded = True
        self.fail = False
        self.calls: list[str] = []
        self.problem = ""  # какого inbound'а нет в применённом конфиге Xray
        self.blocked = False  # при problem: hold = "block" — трафик заблокирован
        self.tun_issue = ""  # что не так с интерфейсом TUN
        self.lan_issue = ""  # пакеты устройств сети не доходят до Xray (Capture.lan_path)
        self.lan_fixed_by_up = True  # загрузка правил заново это чинит

    def mode(self):
        return self.state

    def loaded(self):
        self.calls.append("loaded?")
        return self.is_loaded

    def up(self):
        self.calls.append("up")
        if self.fail:
            raise RuntimeError("nft: программа не найдена")
        self.is_loaded = True
        self.tun_issue = ""
        if self.lan_fixed_by_up:
            self.lan_issue = ""
        return self.state

    def tun_problem(self):
        self.calls.append("tun?")
        return self.tun_issue

    def actions(self) -> list[str]:
        """Что демон делал с правилами (без чтений состояния)."""
        return [call for call in self.calls if not call.endswith("?")]

    def open(self):
        self.calls.append("open")
        self.state = "open"
        return self.state

    def close(self):
        self.calls.append("close")
        self.state = "on"
        return self.state

    def describe(self, *, check=True):
        return {"mode": self.state, "lan_if": "lan0", "lan": True, "local": True,
                "bypass": [], "fail_mode": "closed", "loaded": None,
                "inbound_missing": self.problem if self.state == "on" else "",
                "blocked": bool(self.problem) and self.blocked and self.state == "on"}

    def inbound_problem(self):
        self.calls.append("problem?")
        return self.problem

    def lan_path(self):
        self.calls.append("lan?")
        return self.lan_issue


@pytest.fixture()
def guarded(tmp_path, monkeypatch):
    """Демон шлюза с перехватом; возвращает (демон, перехват)."""
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    capture = FakeCapture()
    instance = Harness(cfg, paths, capture=capture)
    _started(instance)
    yield instance, capture
    instance.store.close()


@pytest.mark.parametrize("service_state", ["running", "stopped", "restart_pending"])
def test_standalone_tick_closes_direct_route_until_xray_and_worker_recover(
    guarded, monkeypatch, service_state,
):
    daemon, capture = guarded
    daemon.cfg.zapret2.mode = "standalone"
    daemon.cfg.zapret2.engine = "auto"
    daemon.cfg.zapret2.strategy = "hostfakesplit_md5"
    monkeypatch.setattr(standalone.processes, "stopped", lambda _slot: True)
    monkeypatch.setattr(engine, "containers_tun", lambda _cfg: False)
    runtime = Mock()
    runtime.alive.return_value = False
    daemon._zapret2 = zapret2.Controller(daemon.store, runtime)

    def direct_route():
        return zapret2.active(engine.read_json(daemon.paths.xray_config_file))

    assert daemon.tick() is State.DEGRADED
    assert daemon.status()["standalone_path"] == "standalone"
    assert not direct_route()
    runtime.start.assert_called_once_with(daemon.cfg)
    runtime.gate.assert_called_once_with()
    runtime.alive.return_value = True
    assert daemon.tick() is State.HEALTHY
    assert direct_route()
    runtime.gate.assert_called_with(zapret2.STANDALONE_LEASE)

    runtime.reset_mock()
    daemon.observatory = None
    daemon.service.active = service_state == "running"
    daemon.service.pending = service_state == "restart_pending"
    assert daemon.tick() is State.DEGRADED
    assert not direct_route()
    assert daemon._zapret2.view["reason"] == "xray_down"
    assert runtime.method_calls == [call.gate(), call.stop()]
    assert capture.mode() == "on"
    assert daemon.down_ticks == 1
    assert daemon.service.starts == int(service_state == "stopped")
    assert getattr(daemon.service, "restarts", 0) == 0
    if service_state == "running":
        for _ in range(2):
            assert daemon.tick() is State.DEGRADED
            assert not direct_route()
        assert daemon.service.restarts == 1

    daemon.service.active = True
    daemon.service.pending = False
    daemon.observatory = {}
    runtime.alive.return_value = False
    assert daemon.tick() is State.DEGRADED
    assert daemon.down_ticks == 0
    assert not direct_route()
    assert daemon._zapret2.view["reason"] == "nfqueue"
    runtime.alive.return_value = True
    assert daemon.tick() is State.HEALTHY
    assert direct_route()
    assert daemon._zapret2.view["without_vpn"] is True


def test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot(
    guarded, monkeypatch,
):
    daemon, _capture = guarded
    config_file = daemon.paths.xray_config_file
    normal = config_file.read_bytes()
    daemon.cfg.zapret2.mode = "standalone"
    daemon.cfg.zapret2.strategy = "hostfakesplit_md5"
    runtime = Mock()
    runtime.alive.return_value = False
    daemon._zapret2 = zapret2.Controller(daemon.store, runtime)
    monkeypatch.setattr(standalone.processes, "stopped", lambda _slot: True)
    monkeypatch.setattr(engine, "containers_tun", lambda _cfg: False)
    monkeypatch.setattr(daemon.singbox, "sync_generation", lambda: None)
    daemon.tick()
    assert daemon.status()["standalone_path"] == "standalone"
    assert zapret2.standalone(engine.read_json(config_file))

    daemon.cfg.zapret2.mode = "off"
    with monkeypatch.context() as restoring:
        restoring.setattr(daemon, "_finish_build", lambda: True)
        daemon.tick()
    assert daemon.status()["standalone_path"] == "vpn_restoring"
    assert daemon.status()["zapret2"]["reason"] == "vpn_requested"
    assert not daemon.status()["members"]

    config_file.write_bytes(normal)
    daemon.tick()
    assert "standalone_path" not in daemon.status()


def test_bootstrap_checks_capture_before_fetch(guarded, monkeypatch):
    daemon, capture = guarded
    daemon.paths.xray_config_file.write_bytes(b"\xff")
    capture.is_loaded = False
    daemon.next_refresh = 0
    attempts = []

    def refresh(*args, **kwargs):
        attempts.append(capture.is_loaded)

    monkeypatch.setattr(daemon, "_refresh", refresh)
    daemon.tick()
    assert attempts == [True]
    assert daemon.status()["capture"]["loaded"] is True


def test_daemon_reloads_missing_rules(guarded):
    """Чужой flush ruleset или перезапуск nftables: правила пропали — демон их возвращает."""
    daemon, capture = guarded
    assert capture.actions() == [] and daemon.status()["capture"]["loaded"] is True
    capture.is_loaded = False
    daemon.tick()
    assert capture.actions() == ["up"]
    restored = [event for event in daemon.events() if "загружены заново" in event]
    assert restored
    assert daemon.status()["capture"]["mode"] == "on"
    daemon.tick()
    assert capture.actions() == ["up"]  # правила на месте — больше ничего не делает


def test_guard_reloads_rules_after_a_conncheck_update(guarded):
    from xgw.net import conncheck

    daemon, capture = guarded
    capture.is_loaded = False
    with daemon._conncheck_lock:
        daemon._conncheck_generation += 1  # фоновый поиск больше не заменит эту запись
        daemon._conncheck_found = (
            {"host": "check.example.org", "port": 80, "ips": ["1.1.1.1"]},
        )
    daemon.tick()
    assert conncheck.read(daemon.paths) == (("1.1.1.1",), 80)
    assert capture.actions() == ["up"]
    assert daemon.status()["capture"]["loaded"] is True
    assert not any("загружены заново" in event for event in daemon.events())

    capture.is_loaded = False  # отдельная потеря правил, когда адрес проверки прежний
    daemon.tick()
    assert capture.actions() == ["up", "up"]
    assert daemon.status()["capture"]["loaded"] is True
    assert any("загружены заново" in event for event in daemon.events())


def test_daemon_names_the_tun_without_an_address(guarded):
    """Интерфейс TUN без адреса (его пересоздал сам Xray, отчёт 0.1.4, G7): демон загружает
    правила заново — это готовит интерфейс — и называет причину, а не «правила пропали»."""
    daemon, capture = guarded
    capture.is_loaded = False
    capture.tun_issue = "у интерфейса xgwtun0 нет адреса 169.254.10.1/32 или он не поднят"
    daemon.tick()
    assert capture.actions() == ["up"]
    repaired = [
        event for event in daemon.events()
        if "нет адреса 169.254.10.1/32" in event and "подготовлен заново" in event
    ]
    assert repaired
    assert not any("загружены заново" in event for event in daemon.events())


def test_daemon_repairs_lan_path(guarded):
    """Issue #1: правила на месте, а пакеты устройств сети гибнут до Xray — демон загружает
    правила заново (маршрут throw) в том же шаге и пишет событие без уведомления."""
    daemon, capture = guarded
    capture.lan_issue = "пакеты устройств сети lan0 не доходят до Xray"
    daemon.tick()
    assert capture.actions() == ["up"]
    restored = [event for event in daemon.events() if "интернет в сети снова есть" in event]
    assert restored
    assert daemon.status()["capture"]["lan_problem"] == ""
    assert daemon.status()["capture"]["lifecycle"] == "connected"


def test_daemon_reports_dead_lan_path(guarded):
    """Загрузка заново не помогла: событие с уведомлением — одно на причину, причина в
    статусе (панель и `xgw status` не показывают «всё в порядке»), перехват — «закрыт»."""
    daemon, capture = guarded
    problem = "пакеты устройств сети lan0 не доходят до Xray: ядро их отбрасывает"
    capture.lan_issue, capture.lan_fixed_by_up = problem, False
    for _ in range(3):
        daemon.tick()
    alerts = [event for event in daemon.events() if "нет интернета у устройств сети" in event]
    assert len(alerts) == 1 and problem in alerts[0]
    snapshot = daemon.status()["capture"]
    assert snapshot["lan_problem"] == problem
    assert snapshot["lifecycle"] == "blocked" and snapshot["lifecycle_reason"] == problem
    capture.lan_issue = ""
    daemon.tick()
    assert any("снова выходят в интернет" in event for event in daemon.events())
    assert daemon.status()["capture"]["lan_problem"] == ""


@pytest.mark.parametrize("failed", [False, True])
def test_failed_capture_reports_guard_separately(guarded, failed):
    daemon, capture = guarded
    capture.is_loaded, capture.fail = False, True

    def restore():
        if failed:
            raise RuntimeError("nft: EINVAL")
        return "restored"

    capture.restore_guard = restore
    daemon.tick()
    data = daemon.status()["capture"]
    assert data["capture_failed"] and data["loaded"] is False
    assert data["guard_recovery"] == ("failed" if failed else "restored")
    assert data["lifecycle"] == ("open" if failed else "blocked")
    capture.fail = False
    daemon.tick()
    assert daemon.status()["capture"]["loaded"]
    assert not daemon.status()["capture"].get("capture_failed")


def test_rules_failure_is_reported_once(guarded):
    daemon, capture = guarded
    capture.is_loaded, capture.fail = False, True
    for _ in range(3):
        assert daemon.tick() is State.HEALTHY  # сбой сети шаг watchdog не роняет
    assert capture.actions() == ["up"] * 3  # попытки продолжаются
    failures = [event for event in daemon.events() if "не загружены" in event]
    assert len(failures) == 1 and "nft" in failures[0]  # а событие — одно на причину


def test_fail_open_removes_capture_while_xray_is_down(guarded):
    daemon, capture = guarded
    daemon.cfg.capture.fail_mode = "open"
    daemon.observatory, daemon.api.down = None, True  # Xray не отвечает
    daemon.tick()
    daemon.t += 30
    daemon.tick()
    assert "open" not in capture.calls  # меньше минуты — перехват держится
    daemon.t += 31
    daemon.tick()
    assert capture.calls.count("open") == 1 and capture.state == "open"
    daemon.t += 20
    daemon.tick()
    assert capture.calls.count("open") == 1  # уже снят
    assert daemon.status()["capture"]["mode"] == "open"

    daemon.api.down = False
    daemon.set_alive()
    daemon.tick()
    assert capture.actions()[-1] == "close" and capture.state == "on"
    events = daemon.events()
    assert any("временно снят" in event for event in events)
    assert any("перехват возвращён" in event for event in events)


def test_fail_closed_keeps_capture_while_xray_is_down(guarded):
    daemon, capture = guarded
    daemon.observatory, daemon.api.down = None, True
    for _ in range(5):
        daemon.t += 60
        assert daemon.tick() is State.XRAY_DOWN
    assert capture.actions() == [] and capture.state == "on"  # трафик никуда не уходит


def test_short_xray_outage_does_not_open_capture(guarded):
    daemon, capture = guarded
    daemon.cfg.capture.fail_mode = "open"
    daemon.observatory, daemon.api.down = None, True
    daemon.tick()
    daemon.t += 40
    daemon.api.down = False
    daemon.set_alive()
    daemon.tick()  # Xray вернулся — отсчёт сброшен
    daemon.observatory, daemon.api.down = None, True
    daemon.t += 40
    daemon.tick()
    assert "open" not in capture.calls


def test_tailscale_goes_direct_while_xray_is_down(guarded):
    """tailscale.route = "vpn" (Т1): шаг сообщает перехвату, отвечает ли Xray, — с первого
    же шага без Xray, не дожидаясь минуты fail_mode; перекладка — событие в журнале."""
    daemon, capture = guarded
    moves: list[bool] = []

    def tailscale_direct(xray_down: bool) -> str:
        changed = bool(moves) and moves[-1] != xray_down
        moves.append(xray_down)
        if not changed:
            return ""
        return ("Xray не отвечает — Tailscale идёт напрямую, мимо VPN" if xray_down
                else "Xray отвечает — Tailscale снова идёт через VPN")

    capture.tailscale_direct = tailscale_direct
    daemon.tick()
    assert moves == [False]
    daemon.observatory, daemon.api.down = None, True
    daemon.tick()
    assert moves == [False, True] and capture.actions() == []  # правила не перезагружались
    daemon.api.down = False
    daemon.set_alive()
    daemon.tick()
    assert moves[-1] is False
    events = daemon.events()
    assert any("Tailscale идёт напрямую" in event for event in events)
    assert any("Tailscale снова идёт через VPN" in event for event in events)


def test_leak_reloads_rules_only_when_own_traffic_is_captured(guarded):
    daemon, capture = guarded
    daemon.location = "RU"
    daemon.t += 400
    assert daemon.tick() is State.LEAK
    assert capture.actions() == ["up"]
    assert any(event.startswith("leak:") for event in daemon.events())

    # capture.local = false: обычный сокет шлюза ходит напрямую по праву — это не утечка.
    daemon.cfg.capture.local = False
    daemon.t += 400
    assert daemon.tick() is State.HEALTHY
    assert capture.actions() == ["up"]


# --- уведомления и перечитывание конфига (этап 4) ---


def test_state_change_reaches_the_sinks_once_per_kind(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    sent: list[tuple[str, str]] = []
    instance = Harness(cfg, paths, sinks=[lambda kind, text: sent.append((kind, text))])
    try:
        _started(instance)
        assert sent == []  # в HEALTHY уведомлять не о чем
        instance.observatory, instance.api.down = None, True
        assert instance.tick() is State.XRAY_DOWN
        assert [kind for kind, _ in sent] == ["XRAY_DOWN"]
        assert "HEALTHY → XRAY_DOWN" in sent[0][1]
        instance.tick()
        assert len([kind for kind, _ in sent if kind == "XRAY_DOWN"]) == 1
    finally:
        instance.store.close()


def test_run_returns_when_the_config_file_changes(daemon):
    import threading

    stop = threading.Event()
    ticks: list[int] = []
    daemon.tick = lambda: ticks.append(1) or State.HEALTHY
    daemon.cfg.watchdog.interval_s = 0
    daemon.store = type("Closed", (), {"close": lambda self: ticks.append(-1)})()
    daemon.run(stop, changed=lambda: len(ticks) >= 2)
    assert ticks == [1, 1, -1] and not stop.is_set()


def test_nfqws2_uses_applied_engine_profiles_including_freepool(daemon, monkeypatch):
    daemon.cfg.zapret2.engine = "auto"
    daemon.capture_info = {"mode": "on"}
    calls = []

    def step(_cfg, applied, *, active, cancel):
        calls.append((set(applied), active))

    monkeypatch.setattr(daemon._nfqws2, "step", step)
    tagged = {
        "proxy-de-abcd": profiles.NFQ_SEQOVL,
        "pool-de-1982": profiles.NFQ_DISORDER,
        "probe-de-1afe": profiles.NFQ_HOSTFAKESPLIT,
        "unused": profiles.NFQ_HOSTFAKESPLIT,
    }
    outbounds = [
        {"tag": tag, "streamSettings": {"sockopt": {"dialerProxy": profiles.nfq_tag(profile)}}}
        for tag, profile in tagged.items()
    ]
    outbounds.append({"tag": "spare-de-1afe", "protocol": "freedom"})
    applied = {"outbounds": outbounds}
    assert builder.engine_profile_assignments(applied) == {
        "proxy-de-abcd": profiles.NFQ_SEQOVL,
        "pool-de-1982": profiles.NFQ_DISORDER,
    }
    daemon._nfq_step(applied)
    daemon._nfq_step(applied, selected_route=True)
    assert calls == [
        ({profiles.NFQ_SEQOVL, profiles.NFQ_DISORDER}, True),
        (set(), False),
    ]


def test_nfqws2_recovers_offload_before_xray_config_exists(daemon, monkeypatch):
    host = WorkerHost()
    journal = daemon.paths.run / nfqws2.OFFLOAD_JOURNAL

    def runner(args, **kwargs):
        if args == ["ip", "-j", "link", "show", "dev", "test0"]:
            return '[{"ifname":"test0","ifindex":7,"address":"02:00:00:00:00:07"}]'
        return host.run(args, **kwargs)

    nfqws2.Offload(runner, journal=journal).disable("test0")
    runtime = daemon._nfqws2.runtime
    monkeypatch.setattr(runtime, "runner", runner)
    monkeypatch.setattr(runtime.offload, "runner", runner)
    monkeypatch.setattr(daemon, "_refresh", lambda *_args, **_kwargs: None)
    assert daemon.cfg.zapret2.engine == "off"
    assert not daemon.paths.xray_config_file.exists()

    host.active = True
    daemon.tick()
    assert daemon._nfq_view == {"state": "fallback", "reason": "offload_restore"}
    assert journal.exists() and host.flags != host.initial_flags

    host.active = False
    daemon.tick()
    assert daemon._nfq_view == {"state": "off", "reason": "off"}
    assert not journal.exists() and host.flags == host.initial_flags
    assert not daemon.paths.xray_config_file.exists()
    assert host.starts == host.stops == 0


def test_nfqws2_survives_reload_and_closes_on_shutdown(daemon, monkeypatch):
    from unittest.mock import Mock

    controller = daemon._nfqws2
    close = Mock(wraps=controller.close)
    monkeypatch.setattr(controller, "close", close)
    stop = threading.Event()
    daemon.run(stop, changed=lambda: True)
    close.assert_not_called()
    successor = _second(daemon, lambda cfg: setattr(cfg.zapret2, "engine_profile", "hostfakesplit"))
    try:
        assert successor._nfqws2 is controller
        step = Mock()
        monkeypatch.setattr(controller, "step", step)
        daemon._nfq_step(None)
        daemon.close_desync()
        step.assert_not_called()
        close.assert_not_called()
        successor._nfq_step(None)
        assert step.call_args.kwargs["cancel"] is successor._stop
        stop.set()
        successor.run(stop)
        close.assert_called_once_with()
    finally:
        successor.store.close()


# --- запросы из панели ---------------------------------------------------------


def test_refresh_request_is_served_on_the_next_tick(daemon):
    _started(daemon)
    daemon.tick()
    assert daemon.collected == []  # до срока обычный шаг подписки не трогает
    daemon.request_refresh()
    assert daemon.refresh_pending and daemon.poke.is_set()
    daemon.refresh_wait = None
    daemon.tick()
    assert daemon.collected == [True] and not daemon.refresh_pending


def test_manual_refresh_waits_for_wan_and_runs_on_recovery(daemon):
    _started(daemon)
    daemon.refresh_wait = None
    daemon.provider = False
    reason = "Обновление подписок ждёт подключения к интернету."

    for _ in range(2):
        daemon.request_refresh()
        assert daemon.tick() is State.WAN_DOWN
        assert daemon.refresh_pending and daemon._fetch is None
        assert daemon.collected == [] and daemon.t < daemon.next_refresh
        assert daemon.status()["refresh_wait"] == reason

    daemon.provider = True
    assert daemon.tick() is State.HEALTHY
    assert daemon.collected == [True]
    assert not daemon.refresh_pending and daemon.refresh_wait_reason == ""
    assert "refresh_wait" not in daemon.status()
    daemon.tick()
    assert daemon.collected == [True]


def test_refresh_waits_through_a_tick_that_applies_a_config(daemon, monkeypatch):
    _started(daemon)
    daemon.tick()
    daemon.request_refresh()

    with monkeypatch.context() as installing:
        installing.setattr(daemon, "_finish_build", lambda: True)
        daemon.tick()
    assert daemon.refresh_pending and daemon.collected == []

    daemon.refresh_wait = None
    daemon.request_refresh()
    daemon.tick()
    daemon.tick()
    assert daemon.collected == [True] and not daemon.refresh_pending


def _slow_collect(daemon: Harness) -> threading.Event:
    """Опрос подписок, который ждёт, пока тест не откроет ворота."""
    gate = threading.Event()
    collect = daemon._collect
    daemon._collect = lambda via_xray: gate.wait(5) and collect(via_xray)
    daemon.refresh_wait = 0.05
    return gate


def test_refresh_waits_for_the_previous_completed_poll_to_be_applied(daemon):
    _started(daemon)
    gate = _slow_collect(daemon)
    daemon.next_refresh = 0.0
    try:
        daemon.tick()
        assert daemon.refresh_pending and daemon.collected == []
        poll = daemon._fetch
        assert poll is not None
        gate.set()
        assert poll.done.wait(5)
        daemon.request_refresh()

        daemon.tick()
        assert daemon.refresh_pending and daemon.collected == [True]

        daemon.refresh_wait = None
        daemon.tick()
        assert not daemon.refresh_pending and daemon.collected == [True, True]
    finally:
        gate.set()


def test_slow_subscription_poll_runs_outside_the_step(daemon):
    """Отчёты audit6b и audit6c: шаг с обновлением подписки длился 90–135 с, из них опрос
    37–68 с, и всё это время watchdog не замечал упавших серверов. Опрос — в фоне: шаг ждёт
    его не дольше refresh_wait, второй опрос, пока идёт первый, не начинается, а итог
    применяет первый шаг после конца опроса (демон будится сразу)."""
    _started(daemon)
    gate = threading.Event()
    tick_thread = threading.current_thread()
    collect = daemon._collect

    def blocked_collect(via_xray):
        assert threading.current_thread() is not tick_thread
        assert gate.wait(30), "шаги watchdog не отпустили фоновый опрос"
        return collect(via_xray)

    daemon._collect = blocked_collect
    daemon.refresh_wait = 0.05
    daemon.source = _inventory(links.FULL_LINKS)  # один сервер пропал из подписки
    daemon.next_refresh = 0.0
    try:
        daemon.tick()
        poll = daemon._fetch
        assert poll is not None and not poll.done.is_set()
        daemon.request_refresh()
        daemon.poke.clear()
        daemon.tick()
        assert daemon._fetch is poll and not poll.done.is_set()
        assert daemon.collected == [] and daemon.applied == [] and daemon.refresh_pending
    finally:
        gate.set()
    assert poll.done.wait(5) and daemon.poke.wait(5)
    daemon.refresh_wait = None  # Сборку проверяем по применённому результату.
    daemon.tick()
    assert daemon.collected == [True] and len(daemon.applied) == 1
    assert len(daemon.tags("proxy")) + len(daemon.tags("spare")) == 4
    assert not daemon.refresh_pending


def test_settings_change_during_a_subscription_poll(daemon):
    """Настройки перечитаны, пока опрос подписок шёл в фоне: источники прежние — итог опроса
    применяет новый демон, не опрашивая подписки заново; источники сменились — опрос прежних
    отменяется, а новый демон опрашивает новые."""
    _started(daemon)
    gate = _slow_collect(daemon)
    daemon.source = _inventory(links.FULL_LINKS)
    daemon.next_refresh = 0.0
    daemon.tick()
    job = daemon._fetch
    second = _second(daemon, lambda cfg: None)
    try:
        assert second._fetch is job and second.refresh_pending
        gate.set()
        assert job.done.wait(5)
        second.refresh_wait = None
        second.tick()
        assert daemon.collected == [True] and second.collected == []
        assert second.inventory is job.inventory and len(second.applied) == 1
        assert not second.refresh_pending
        again = _slow_collect(second)
        second.next_refresh = 0.0
        second.tick()
        dropped = second._fetch
        third = _second(second, lambda cfg: cfg.manual.links.append(links.SS_PLAIN))
        try:
            assert dropped.cancel.is_set() and third._fetch is None
            assert not third.refresh_pending  # плановый опрос не становится ручным
            third.refresh_wait = None
            third.tick()
            assert third.collected == [True]  # источники изменились — опрос сразу
        finally:
            again.set()
            third.store.close()
    finally:
        second.store.close()


@pytest.mark.parametrize("finished", [False, True])
def test_manual_refresh_survives_a_source_change_during_a_subscription_poll(
    daemon, monkeypatch, finished,
):
    _started(daemon)
    gate = _slow_collect(daemon)
    daemon.source = _inventory(links.FULL_LINKS)
    daemon.request_refresh()
    daemon.tick()
    old_poll = daemon._fetch
    assert old_poll is not None and old_poll.asked and not daemon._requests.pending("refresh")
    try:
        if finished:
            gate.set()
            assert old_poll.done.wait(5)
        successor = _second(daemon, lambda cfg: cfg.manual.links.append(links.SS_PLAIN))
        try:
            assert old_poll.cancel.is_set() and successor._fetch is None
            assert successor.refresh_pending
            if not finished:
                gate.set()
                assert old_poll.done.wait(5)

            successor.set_alive()
            successor.refresh_wait = None
            successor.next_refresh = successor.t + 3600
            hold = Mock(wraps=successor._hold_new)
            monkeypatch.setattr(successor, "_hold_new", hold)
            successor.tick()
            assert successor.collected == [True] and not successor.refresh_pending
            assert successor.inventory is successor.source
            assert successor.inventory is not old_poll.inventory
            hold.assert_called_once_with(successor.source, admit=True)
        finally:
            successor.store.close()
    finally:
        gate.set()


def test_spares_are_scanned_once_the_subscription_arrives_after_a_restart(daemon):
    """Демон перезапущен: подписка приходит из фонового опроса не в первом шаге — круг сканов
    запасных ждёт её, а не следующего срока через час (до неё цены запасных неизвестны, и
    _queue_scan пропустил бы их всех)."""
    _started(daemon)
    restarted = Harness(daemon.cfg, daemon.paths)
    try:
        restarted.t = daemon.t
        restarted.set_alive()
        gate = _slow_collect(restarted)
        restarted.tick()
        assert restarted.inventory is None and restarted.scanned == []
        gate.set()
        assert restarted.poke.wait(5)
        restarted.tick()
        assert set(restarted.tags("spare")) <= set(restarted.scanned)
    finally:
        restarted.store.close()


def test_scan_request_checks_the_spares_now(daemon):
    _started(daemon)
    daemon.tick()
    assert daemon.scanned == []
    daemon.request_scan()
    assert daemon.scan_pending
    daemon.tick()
    assert sorted(daemon.scanned) == sorted(daemon.tags("spare")) and not daemon.scan_pending


def test_scan_request_repeats_are_coalesced_until_the_last_probe_finishes(daemon, monkeypatch):
    from xgw.daemon import SCAN_BUDGET

    _started(daemon)
    daemon.tick()
    spares = sorted(daemon.tags("spare"))
    original_scan = daemon._scan
    last_probe = []

    def request_during_probe(info, password, url=None):
        if info.tag in spares:
            assert daemon.scan_pending and not daemon.scan_wait
            daemon.request_scan()
            if not daemon.scan_queue:
                last_probe.append(info.tag)
            if not daemon.scanned:
                daemon.t += SCAN_BUDGET + 1
        return original_scan(info, password, url)

    daemon.request_scan()
    with monkeypatch.context() as during:
        during.setattr(daemon, "_scan", request_during_probe)
        daemon.tick()
        assert len(daemon.scanned) == 1 and daemon.scan_pending
        daemon.request_scan()
        daemon.tick()
    assert sorted(daemon.scanned) == spares and len(last_probe) == 1
    assert not daemon.scan_pending

    daemon.tick()
    assert sorted(daemon.scanned) == spares
    daemon.request_scan()
    daemon.tick()
    assert sorted(daemon.scanned) == sorted(spares * 2) and not daemon.scan_pending


def test_scan_request_waits_for_wan_and_runs_on_recovery(daemon):
    _started(daemon)
    spares = sorted(daemon.tags("spare"))
    assert spares
    daemon.provider = False
    daemon.request_scan()

    assert daemon.tick() is State.WAN_DOWN
    assert daemon.scan_pending and daemon.scanned == [] and not daemon.scan_queue
    assert daemon.scan_wait == "Проверка запасных ждёт подключения к интернету."
    assert daemon.status()["scan_wait"] == daemon.scan_wait
    daemon.request_scan()
    assert daemon.tick() is State.WAN_DOWN
    assert daemon.scan_pending and daemon.scanned == []

    daemon.provider = True
    daemon.tick()
    daemon.tick()
    assert sorted(daemon.scanned) == spares and not daemon.scan_pending
    assert daemon.scan_wait == ""
    assert "scan_wait" not in daemon.status()
    daemon.tick()
    assert sorted(daemon.scanned) == spares


def test_started_manual_scan_waits_for_probe_target_and_continues(daemon, monkeypatch):
    from xgw.daemon import SCAN_BUDGET

    _started(daemon)
    daemon.tick()
    original_scan = daemon._scan

    def slow_scan(info, password, url=None):
        daemon.t += SCAN_BUDGET + 1
        return original_scan(info, password, url)

    daemon.request_scan()
    with monkeypatch.context() as first:
        first.setattr(daemon, "_scan", slow_scan)
        daemon.tick()
    remaining = list(daemon.scan_queue)
    assert remaining and len(daemon.scanned) == 1 and daemon.scan_pending

    daemon.probe_target = "пробный адрес недоступен"
    with monkeypatch.context() as outage:
        outage.setattr(daemon, "_probe_target", lambda _view, _applied, signals, _now: signals)
        daemon.tick()
    assert list(daemon.scan_queue) == remaining and len(daemon.scanned) == 1
    assert daemon.scan_pending and daemon._manual_scan
    assert daemon.scan_wait == "Проверка запасных ждёт восстановления адреса проб."
    assert daemon.status()["scan_wait"] == daemon.scan_wait
    assert daemon.status()["selection"]["rotation_decision"] == "probe_target_unavailable"

    def check_while_busy(info, password, url=None):
        assert daemon.scan_pending
        return original_scan(info, password, url)

    monkeypatch.setattr(daemon, "_scan", check_while_busy)
    daemon.tick()
    assert sorted(daemon.scanned) == sorted(daemon.tags("spare"))
    assert not daemon.scan_pending and not daemon.scan_wait
    assert "scan_wait" not in daemon.status()


@pytest.mark.parametrize("action", ["refresh", "scan"])
def test_queued_server_request_waits_for_the_vpn_path(daemon, monkeypatch, action):
    _started(daemon)
    daemon.tick()
    config_file = daemon.paths.xray_config_file
    vpn_config = config_file.read_bytes()
    monkeypatch.setattr(standalone, "tick", lambda *_args: State.DEGRADED)
    getattr(daemon, f"request_{action}")()

    daemon.cfg.zapret2.mode = "standalone"
    assert daemon.tick() is State.DEGRADED
    assert getattr(daemon, f"{action}_pending")
    if action == "refresh":
        assert daemon.refresh_wait_reason == "Обновление подписок ждёт возврата VPN."

    daemon.cfg.zapret2.mode = "off"
    atomic_write_json(config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    assert daemon.tick() is State.DEGRADED
    assert getattr(daemon, f"{action}_pending")
    wait = daemon.refresh_wait_reason if action == "refresh" else daemon.scan_wait
    assert "ждёт возврата VPN" in wait
    assert daemon.collected == [] and daemon.scanned == []

    config_file.write_bytes(vpn_config)
    daemon.refresh_wait = None
    daemon.tick()
    assert not getattr(daemon, f"{action}_pending")
    if action == "refresh":
        assert daemon.collected == [True]
        assert daemon.refresh_wait_reason == ""
    else:
        assert sorted(daemon.scanned) == sorted(daemon.tags("spare"))


def test_pause_between_ticks_ends_on_a_request_a_change_or_a_stop(daemon):
    stop = threading.Event()
    started = time.monotonic()
    daemon.poke.set()
    daemon._sleep(stop, lambda: False, 60.0)
    assert not daemon.poke.is_set()
    daemon._sleep(stop, lambda: True, 60.0)
    stop.set()
    daemon._sleep(stop, lambda: False, 60.0)
    assert time.monotonic() - started < 5


# --- остановка посреди шага (отчёт 0.1.15, Д2) ---------------------------------------


def _run_once(daemon: Harness, stop: threading.Event) -> list[int]:
    """run до остановки; сколько шагов он успел. Хранилище run закрывает — открыть снова."""
    ticks: list[int] = []
    tick = daemon.tick
    daemon.tick = lambda: ticks.append(1) or tick()
    daemon.run(stop)
    daemon.store = Store(daemon.paths.db_file)
    return ticks


@pytest.mark.parametrize("has_snapshot", [True, False])
def test_watchdog_failure_preserves_last_snapshot_until_tick_recovers(
    daemon, monkeypatch, has_snapshot,
):
    snapshot = {"updated": 123.0, "state": "HEALTHY", "watchdog": {"phase": "complete"}}
    if has_snapshot:
        atomic_write_json(daemon.paths.status_file, snapshot)
    stop = threading.Event()
    samples = []
    failed_at = daemon.wall()

    def read():
        return json.loads(daemon.paths.status_file.read_bytes())

    def tick():
        if not samples:
            raise RuntimeError("private exception text")
        daemon._write_status([], None, False, checkpoint=True)
        assert read()["watchdog"]["tick_failed_at"] == failed_at
        daemon._write_status([], None, False)
        return daemon.machine.state

    def sleep(*_args):
        samples.append(read())
        if len(samples) == 2:
            stop.set()

    monkeypatch.setattr(daemon, "tick", tick)
    monkeypatch.setattr(daemon, "_sleep", sleep)
    assert _run_once(daemon, stop) == [1, 1]
    failed, recovered = samples
    assert failed["watchdog"]["tick_failed_at"] == failed_at
    assert "private exception text" not in json.dumps(failed)
    if has_snapshot:
        assert failed["updated"] == snapshot["updated"]
        assert failed["state"] == snapshot["state"]
        assert failed["watchdog"]["phase"] == "complete"
    else:
        assert "updated" not in failed and "state" not in failed
    assert recovered["watchdog"]["tick_failed_at"] is None
    assert recovered["watchdog"]["phase"] == "complete"


def test_daemon_stop_records_phases_from_the_first_signal(daemon, monkeypatch):
    now = [0.0]
    stop = threading.Event()
    timing = ShutdownTiming(stop, clock=lambda: now[0])
    with timing.cleanup("reload"):
        now[0] += 1
    assert timing.phases == {}

    def spend(seconds):
        now[0] += seconds

    def tick():
        timing.request()
        spend(1)
        timing.request()  # subsequent signals must not reset the baseline
        spend(1)
        return daemon.machine.state

    monkeypatch.setattr(daemon, "tick", tick)
    monkeypatch.setattr(daemon, "_sleep", lambda *args: None)
    monkeypatch.setattr(daemon, "close_desync", lambda **kwargs: spend(0.5))
    monkeypatch.setattr(daemon, "_drain_background_on_stop", lambda: spend(3))
    monkeypatch.setattr(daemon.meter, "flush", lambda *_: spend(0.1))
    monkeypatch.setattr(daemon.diary, "flush", lambda **kwargs: spend(0.2))
    close = daemon.store.close

    def close_store():
        close()
        spend(0.1)

    monkeypatch.setattr(daemon.store, "close", close_store)
    daemon.run(stop, shutdown=timing)
    daemon.store = Store(daemon.paths.db_file)
    assert timing.phases == {
        "finish_tick": 2.0, "retire_desync": 0.5, "background": 3.0,
        "usage": 0.1, "diary": 0.2, "store": 0.1,
    }


@pytest.mark.parametrize("stopping", [True, False], ids=["stop", "reload"])
def test_daemon_preserves_pending_traffic_at_exit(daemon, monkeypatch, stopping):
    daemon.t = datetime.datetime(2026, 12, 12, 12).timestamp()
    monkeypatch.setattr(daemon.meter, "clock", lambda: daemon.t)
    monkeypatch.setattr(daemon.meter, "runner", None)
    monkeypatch.setattr(daemon, "close_desync", lambda **_: None)

    def metrics(up, down):
        return {"stats": {"outbound": {"direct": {"uplink": up, "downlink": down}}}}

    assert not daemon.meter.step(daemon.store, metrics(100, 200), None, ())
    daemon.t += 15
    assert not daemon.meter.step(daemon.store, metrics(115, 225), None, ())
    day = usage.today(lambda: daemon.t)
    assert daemon.store.usage_since(day) == []

    def unexpected_command(*_args, **_kwargs):
        pytest.fail("the final write must only use pending samples")

    monkeypatch.setattr(daemon.meter, "runner", unexpected_command)
    stop = threading.Event()
    timing = ShutdownTiming(stop)
    if stopping:
        timing.request()
    daemon.run(stop, changed=lambda: True, shutdown=timing)
    daemon.store = Store(daemon.paths.db_file)

    expected = [{"kind": usage.DIRECT, "key": usage.DIRECT, "up": 15, "down": 25, "billed": 0}]
    assert ("usage" in timing.phases) is stopping
    assert timing.failed_phases == []
    assert daemon.store.usage_since(day) == (expected if stopping else [])
    assert daemon.meter.flush(daemon.store) is (not stopping)
    assert daemon.store.usage_since(day) == expected


def test_stop_attempts_background_drain_and_store_close_after_an_early_error(daemon, monkeypatch):
    import sqlite3

    stop = threading.Event()
    timing = ShutdownTiming(stop)
    observed = []
    with pytest.raises(RuntimeError, match="reload"), timing.cleanup("before_signal"):
        raise RuntimeError("reload")
    assert timing.failed_phases == []

    def close_desync(**_kwargs):
        observed.append("retire_desync")
        raise RuntimeError("private details")

    def fail_save(*_args):
        observed.append("diary")
        raise sqlite3.OperationalError("private database path")

    def fail_usage(*_args):
        observed.append("usage")
        raise sqlite3.OperationalError("private usage database path")

    daemon.diary.days()
    daemon.diary._dirty = True
    original_store = daemon.store
    monkeypatch.setattr(original_store, "set_meta", fail_save)
    monkeypatch.setattr(daemon, "close_desync", close_desync)
    monkeypatch.setattr(daemon, "_drain_background_on_stop", lambda: observed.append("background"))
    monkeypatch.setattr(daemon.meter, "flush", fail_usage)

    timing.request()
    daemon.run(stop, shutdown=timing)
    daemon.store = Store(daemon.paths.db_file)
    assert observed == ["retire_desync", "background", "usage", "diary"]
    assert timing.failed_phases == ["retire_desync", "usage", "diary"]
    assert set(timing.phases) == {
        "finish_tick", "retire_desync", "background", "usage", "diary", "store",
    }
    with pytest.raises(sqlite3.ProgrammingError):
        original_store.conn.execute("PRAGMA quick_check")


def test_daemon_stop_waits_for_background_release_before_flushing(daemon, monkeypatch):
    from types import SimpleNamespace

    stop, freepool_done = threading.Event(), threading.Event()
    dns_cancel, dns_done = threading.Event(), threading.Event()
    daemon._provider_dns_refresh = SimpleNamespace(cancel=dns_cancel, done=dns_done)

    def finish_after(event, done):
        if event.wait(5):
            done.set()

    daemon._freepool_thread = freepool = threading.Thread(
        target=finish_after, args=(stop, freepool_done), daemon=True,
    )
    dns = threading.Thread(target=finish_after, args=(dns_cancel, dns_done), daemon=True)
    freepool.start()
    dns.start()

    def flush(*, force):
        assert force and freepool_done.is_set() and dns_done.is_set()
        assert not freepool.is_alive()

    monkeypatch.setattr(daemon.diary, "flush", flush)
    try:
        stop.set()
        assert _run_once(daemon, stop) == []
    finally:
        stop.set()
        dns_cancel.set()
        freepool.join(5)
        dns.join(5)


def test_daemon_stop_uses_one_deadline_for_pending_workers(daemon, monkeypatch, caplog):
    from types import SimpleNamespace

    import xgw.daemon as module

    clock = [10.0]
    waits = []

    def wait(timeout):
        waits.append(timeout)
        clock[0] += timeout

    monkeypatch.setattr(module.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(module, "BACKGROUND_STOP_GRACE", 3.0)
    worker = SimpleNamespace(is_alive=lambda: True, join=wait)
    daemon._freepool_thread = worker
    daemon._netmon = SimpleNamespace(thread=worker)
    daemon._fetch = SimpleNamespace(done=SimpleNamespace(wait=wait, is_set=lambda: False))
    daemon._drain_background_on_stop()
    assert waits == [3.0, 0.0, 0.0]
    assert "3.000 с, не завершились: freepool, netmon, subscriptions" in caplog.text


def test_daemon_reload_keeps_background_handoff_without_waiting(daemon, monkeypatch):
    from types import SimpleNamespace

    dns_cancel = threading.Event()
    daemon._provider_dns_refresh = SimpleNamespace(cancel=dns_cancel)
    closing = []

    monkeypatch.setattr(daemon, "close_desync", lambda *, keep_engine: closing.append(keep_engine))
    monkeypatch.setattr(daemon, "_drain_background_on_stop", lambda: pytest.fail("reload waited"))
    daemon.run(threading.Event(), changed=lambda: True)
    daemon.store = Store(daemon.paths.db_file)
    assert dns_cancel.is_set()
    assert closing == [True]


def test_stop_during_scans_ends_the_step_at_once(daemon):
    """SIGTERM посреди сканов: прерванный скан не записывается, следующие не начинаются,
    run возвращается сразу после этого шага (на машине шаг доделывался 79 с)."""
    _started(daemon)
    stop = threading.Event()
    original = daemon._scan

    def scan(info, password, url=None):
        if not daemon.scanned:
            return original(info, password, url)
        stop.set()  # остановка приходит во время второго скана
        daemon.scanned.append(info.tag)
        return ScanResult(info.tag, "CANCELLED", 0, 0.3, "прервано", "cancelled")

    daemon._scan = scan
    daemon.next_scan = 0.0
    assert _run_once(daemon, stop) == [1]
    assert len(daemon.scanned) == 2  # третий запасной не сканировался
    assert "CANCELLED" not in {entry["verdict"] for entry in daemon.store.scans().values()}


def test_stop_during_a_refresh_does_not_start_an_apply(daemon):
    """Остановка пришла, пока опрашивались подписки: новый конфиг не применяется — начатое
    применение не прерывается, а systemd ждать его не обязан."""
    _started(daemon)
    stop = threading.Event()
    before = engine.read_json(daemon.paths.xray_config_file)
    daemon.source = _inventory(links.FULL_LINKS)  # один сервер пропал из подписки
    collect = daemon._collect
    daemon._collect = lambda via_xray: stop.set() or collect(via_xray)
    daemon.next_refresh = 0.0
    assert _run_once(daemon, stop) == [1]
    assert daemon.collected == [True] and daemon.applied == []
    assert engine.read_json(daemon.paths.xray_config_file) == before


@pytest.mark.parametrize("nfq_engine", ["off", "auto"])
def test_stop_during_a_subscription_poll_ends_it_at_once(daemon, monkeypatch, nfq_engine):
    """SIGTERM, пока подписка ждёт ответа: ожидание прерывается, следующая подписка не
    запрашивается, и прерванный опрос — не сбой подписки (ни события, ни ошибки в панели,
    ни нового списка серверов). На машине такая остановка ждала таймаутов запроса."""
    daemon.cfg.zapret2.engine = nfq_engine
    _started(daemon)
    daemon.cfg.subscriptions = [Subscription(name="main", url="https://subs.example.org/a"),
                                Subscription(name="second", url="https://subs.example.org/b")]
    daemon._collect = lambda via_xray: Daemon._collect(daemon, via_xray)
    monkeypatch.setattr(engine, "healthy_http_in", lambda _cfg: None)
    stop = threading.Event()
    shutdown = ShutdownTiming(stop)
    asked: list[str] = []
    timing: dict[str, float | bool] = {}

    def fake(url, **kwargs):
        asked.append(url)
        shutdown.request()  # тот же отсчёт от первого сигнала, что у CLI
        cancel = kwargs.get("cancel")
        timing["cancel_set"] = cancel is not None and cancel.is_set()
        began = time.monotonic()
        cancelled = cancel is not None and cancel.wait(5)
        timing["cancel_wait_s"] = time.monotonic() - began
        timing["cancelled"] = cancelled
        if cancelled:
            raise fetch.Cancelled
        raise fetch.FetchError("timed out")

    close = daemon._nfqws2.close

    def timed_close():
        began = time.monotonic()
        try:
            close()
        finally:
            timing["nfqws2_close_s"] = time.monotonic() - began

    monkeypatch.setattr(daemon._nfqws2, "close", timed_close)
    monkeypatch.setattr(engine.fetch, "fetch_subscription", fake)
    inventory_before = engine.inventory_file(daemon.paths).read_bytes()
    daemon.next_refresh = 0.0
    sequence = daemon._loop_sequence
    started = time.monotonic()
    daemon.run(stop, shutdown=shutdown)
    returned = time.monotonic()
    # Запуск шага до сигнала и повторное открытие SQLite тестом учитываем отдельно.
    daemon.store = Store(daemon.paths.db_file)
    reopened = time.monotonic()
    assert shutdown.requested_at is not None
    stop_s = returned - shutdown.requested_at
    timing.update(
        before_stop_s=shutdown.requested_at - started, stop_s=stop_s,
        reopen_s=reopened - returned, total_s=reopened - started,
    )
    details = {
        "engine": nfq_engine, **timing, "phases_s": shutdown.phases,
        "failed_phases": shutdown.failed_phases,
    }
    print("POLL_STOP", json.dumps(details, sort_keys=True))
    assert daemon._loop_sequence == sequence + 1 and daemon._tick_failed_at is None, details
    assert not shutdown.failed_phases, details
    phases = {"finish_tick", "retire_desync", "background", "usage", "diary", "store"}
    assert phases <= shutdown.phases.keys() and "nfqws2_close_s" in timing, details
    assert timing["cancel_set"] and timing["cancelled"], details
    assert asked == ["https://subs.example.org/a"]
    assert daemon.applied == [] and daemon._sub_failing_since is None
    assert daemon.store.get_meta("sub_errors") in (None, "", "{}")
    assert not any(event.startswith("subscription") for event in daemon.events())
    assert engine.inventory_file(daemon.paths).read_bytes() == inventory_before
    assert 0 <= stop_s < 2, details


def test_stop_leaves_a_pending_config_for_the_next_start(daemon):
    """Отложенный конфиг в окне перезапуска, а демон останавливается: Xray не
    перезапускается, файл ждёт следующего запуска."""
    _started(daemon)
    pending = engine.read_json(daemon.paths.xray_config_file)
    pending["policy"]["levels"]["0"]["connIdle"] = 999
    atomic_write_json(daemon.paths.pending_config_file, pending)
    daemon.apply_mode = "restart"
    daemon.now_time = lambda: datetime.time(4, 30)
    stop = threading.Event()
    daemon.tick = lambda tick=daemon.tick: stop.set() or tick()  # SIGTERM в начале шага
    daemon.run(stop)
    daemon.store = Store(daemon.paths.db_file)
    assert daemon.applied == [] and daemon.paths.pending_config_file.exists()


def test_probes_get_the_stop_event(daemon, monkeypatch):
    """Сканы и замеры скорости получают событие остановки: их ожидание сети прерывается
    (watch/checks.py), а не тянется до таймаута."""
    from xgw.watch import scan, speed

    _started(daemon)
    info = daemon.view()[0]
    seen: dict[str, threading.Event] = {}

    def cancelled_scan(*_args, cancel, **_kwargs):
        seen["scan"] = cancel
        return ScanResult(info.tag, "CANCELLED", 0, 0.0, kind="cancelled")

    def cancelled_speed(*_args, cancel, **_kwargs):
        seen["speed"] = cancel
        return SpeedResult(None, error="cancelled")

    monkeypatch.setattr(scan, "scan_node", cancelled_scan)
    monkeypatch.setattr(speed, "measure", cancelled_speed)
    stop = threading.Event()
    daemon.tick = lambda: stop.set() or State.HEALTHY
    daemon.run(stop)
    daemon.store = Store(daemon.paths.db_file)
    Daemon._scan(daemon, info, "secret")
    Daemon._speed(daemon, info, "secret")
    assert seen == {"scan": stop, "speed": stop}


def test_server_list_is_saved_for_the_panel_without_keys(daemon):
    _started(daemon)
    servers = engine.load_inventory(daemon.paths)
    assert len(servers) == len(ALL_LINKS)
    assert {server["source"] for server in servers} == {"main"}
    assert all(set(server) == {"fingerprint", "name", "source", "protocol", "core", "skip"}
               for server in servers)
    text = engine.inventory_file(daemon.paths).read_text(encoding="utf-8")
    assert links.FAKE_PBK not in text and "203.0.113." not in text  # ни ключей, ни адресов
    status = daemon.status()
    known = {server["fingerprint"] for server in servers}
    assert {node["fingerprint"] for node in [*status["members"], *status["spares"]]} == known


def _second(daemon: Harness, change) -> Harness:
    """Демон после перечитывания настроек: тот же каталог, изменённый конфиг."""
    import copy

    cfg = copy.deepcopy(daemon.cfg)
    change(cfg)
    second = Harness(cfg, daemon.paths)
    second.t = daemon.t
    second.adopt(daemon)
    return second


@pytest.mark.parametrize("reload", ["settings", "sources", "standalone"])
def test_started_manual_scan_survives_reload(daemon, monkeypatch, reload):
    from xgw.daemon import SCAN_BUDGET

    _started(daemon)
    daemon.tick()
    original_scan = daemon._scan

    def slow_scan(info, password, url=None):
        daemon.t += SCAN_BUDGET + 1
        return original_scan(info, password, url)

    daemon.request_scan()
    with monkeypatch.context() as during:
        during.setattr(daemon, "_scan", slow_scan)
        daemon.tick()
    remaining_queue = list(daemon.scan_queue)
    remaining_spares = set(daemon.tags("spare")) - set(daemon.scanned)
    assert remaining_queue and remaining_spares and len(daemon.scanned) == 1
    assert daemon.scan_pending and daemon._manual_scan

    def change(cfg):
        if reload == "sources":
            cfg.manual.links.append(links.SS_PLAIN)
        elif reload == "standalone":
            cfg.zapret2.mode = "standalone"
        else:
            cfg.notify.min_interval_min += 1

    successor = _second(daemon, change)
    try:
        assert successor.scan_pending
        if reload != "settings":
            assert not successor.scan_queue and successor._requests.pending("scan")
            if reload == "standalone":
                assert "возврата VPN" in successor.scan_wait
            return

        assert list(successor.scan_queue) == remaining_queue
        assert successor._manual_scan and not successor.scan_wait
        assert successor.next_scan == daemon.next_scan
        successor.set_alive()
        for _ in range(4):
            successor.tick()
            if not successor.scan_pending:
                break
        checked = [tag for tag in successor.scanned if tag in daemon.tags("spare")]
        assert sorted(checked) == sorted(remaining_spares) and not successor.scan_pending
        assert list(daemon.scan_queue) == remaining_queue
    finally:
        successor.store.close()


def test_manual_requests_are_kept_when_the_panel_still_calls_the_previous_daemon(daemon):
    daemon.request_scan()
    successor = _second(daemon, lambda cfg: None)
    try:
        assert successor.scan_pending
        successor.poke.clear()
        delivered = threading.Event()

        def panel_request():
            daemon.request_refresh()
            daemon.request_core_check()
            daemon.request_speed()
            daemon.request_speed_one("one")
            daemon.request_speed_one("two")
            daemon.request_speed_one("one")
            delivered.set()

        thread = threading.Thread(target=panel_request, daemon=True)
        thread.start()
        assert delivered.wait(5)
        thread.join(5)
        assert successor.poke.is_set()
        assert successor.refresh_pending and successor.cores_pending and successor.speed_pending
        assert successor.speed_one_pending() == ["one", "two"]
        assert successor._requests.take("scan", "refresh") == {"scan", "refresh"}
        assert not successor.scan_pending and not successor.refresh_pending
        daemon.request_refresh()
        assert successor._requests.take("refresh") == {"refresh"}
        assert successor._requests.take("refresh") == set()
        assert successor._requests.take_speed() == {"one", "two"}
        assert successor._requests.take_speed() == set()
        assert successor._requests.take("cores", "speed") == {"cores", "speed"}
    finally:
        successor.store.close()


_NETMON_DNS = [{"entry": "tls://192.0.2.1", "ok": True, "ms": 5, "error": ""}]


def _vpn_server_dns_scope(daemon):
    daemon.cfg.dns.bootstrap = ["udp://192.0.2.1", "https://192.0.2.2/dns-query"]
    daemon.cfg.dns.bootstrap_extra = []
    addresses = ("a.example.com", "b.example.com", "private.example.com", "unused.example.com")
    daemon.inventory = _inventory([
        f"vless://11111111-2222-3333-4455-6666666666{index:02d}@{address}:443#DE"
        for index, address in enumerate(addresses)
    ])
    nodes = daemon.inventory.nodes
    selection = builder.Selection(members=nodes[:1], spares=nodes[1:3])
    applied = builder.build(daemon.cfg, selection, hosts={
        addresses[0]: ["203.0.113.8"], addresses[1]: ["203.0.113.9"],
        addresses[2]: ["10.0.0.10"], addresses[3]: ["203.0.113.11"],
    }).config
    view = builder.applied_nodes(applied, nodes)
    main = next(info for info in view if info.role == "proxy")
    alive = {main.tag: {"alive": True}}
    return applied, view, alive


def test_vpn_server_dns_uses_only_applied_public_domains_and_pinned_probe(daemon):
    applied, view, alive = _vpn_server_dns_scope(daemon)
    scope = daemon._server_dns_scope(applied, view, alive)
    main = next(info for info in view if info.role == "proxy")
    assert scope is not None
    assert scope.hosts == ("a.example.com", "b.example.com")
    assert scope.proxy.address == ("127.0.0.1", main.probe_port)
    assert scope.proxy.user == builder.PROBE_USER
    assert scope.proxy.password == builder.probe_state(applied)[0]
    assert daemon._server_dns_scope(applied, view, {}) is None
    daemon.cfg.zapret2.mode = "selective"
    assert daemon._server_dns_scope(zapret2.patch(applied, daemon.cfg), view, alive) == scope
    applied["routing"]["rules"].insert(0, {"type": "field", "network": "tcp",
                                          "outboundTag": "direct"})
    assert daemon._server_dns_scope(applied, view, alive) is None


@pytest.mark.parametrize("delay", [15, SERVER_HOST_CACHE_TTL, -1])
def test_vpn_server_dns_age_starts_when_answer_arrives(daemon, monkeypatch, delay):
    applied, view, alive = _vpn_server_dns_scope(daemon)
    scope = daemon._server_dns_scope(applied, view, alive)
    cache = ServerHostCache(daemon.paths.cache_dir, clock=daemon.wall)
    monkeypatch.setattr(fetch, "resolve_domain", lambda *args, **kwargs: ["203.0.113.42"])
    daemon._resolvers_next = daemon._derp_next = float("inf")
    daemon._server_dns_next = daemon.clock()
    daemon._netmon_step(True, server_dns=scope)
    daemon._netmon.thread.join(5)
    assert not daemon._netmon.thread.is_alive()
    observed = daemon.wall()
    daemon._server_dns_next = float("inf")
    daemon.t += delay
    daemon._netmon_step(True, server_dns=scope)
    if delay == 15:
        assert cache.records()["a.example.com"].observed_at == observed
        cache.remember("a.example.com", ["203.0.113.43"])
        cache.remember("a.example.com", ["203.0.113.42"], observed_at=observed)
        assert cache.addresses()["a.example.com"] == ["203.0.113.43"]
    else:
        assert not cache.path.exists()


def test_vpn_server_dns_warms_in_background_in_rotation_and_keeps_good_cache(daemon, monkeypatch):
    applied, view, alive = _vpn_server_dns_scope(daemon)
    scope = daemon._server_dns_scope(applied, view, alive)
    cache = ServerHostCache(daemon.paths.cache_dir, clock=daemon.wall)
    requested = []
    runner_thread = threading.get_ident()

    def resolve(host, entries, *, public_only, proxy, cancel):
        assert threading.get_ident() != runner_thread
        assert proxy == scope.proxy and public_only and cancel is daemon._stop
        assert entries == ["https://192.0.2.2/dns-query"]
        requested.append(host)
        if host == "b.example.com":
            raise fetch.NoSuchDomain("нет ответа с адресом")
        return ["203.0.113.42"]

    monkeypatch.setattr(fetch, "resolve_domain", resolve)
    cache.remember("b.example.com", ["203.0.113.41"])
    daemon._resolvers_next = daemon._derp_next = float("inf")
    daemon._server_dns_next = daemon.clock()
    daemon._netmon_step(False)
    assert daemon._netmon is None
    daemon._netmon_step(True, server_dns=scope)
    daemon._netmon.thread.join(5)
    assert cache.addresses() == {"b.example.com": ["203.0.113.41"]}
    daemon._netmon_step(True, server_dns=scope)
    assert cache.addresses()["a.example.com"] == ["203.0.113.42"]

    daemon.t += SERVER_DNS_INTERVAL
    daemon._netmon_step(True, server_dns=scope)
    daemon._netmon.thread.join(5)
    daemon._netmon_step(True, server_dns=scope)
    assert requested == ["a.example.com", "b.example.com"]
    assert cache.addresses()["b.example.com"] == ["203.0.113.41"]
    assert not engine.quarantined()


@pytest.mark.parametrize("transition", ["reload", "reset", "unhealthy", "stop"])
def test_vpn_server_dns_discards_pending_results_after_path_change(daemon, monkeypatch, transition):
    applied, view, alive = _vpn_server_dns_scope(daemon)
    scope = daemon._server_dns_scope(applied, view, alive)
    daemon._resolvers_next = daemon._derp_next = float("inf")
    daemon._server_dns_next = daemon.clock()
    monkeypatch.setattr(fetch, "resolve_domain", lambda *a, **k: ["203.0.113.42"])
    daemon._netmon_step(True, server_dns=scope)
    daemon._netmon.thread.join(5)
    successor = daemon
    try:
        if transition == "reload":
            successor = _second(daemon, lambda cfg: setattr(cfg.dns, "bootstrap",
                                                            ["tls://192.0.2.3"]))
            successor._resolvers_next = successor._server_dns_next = float("inf")
        elif transition == "reset":
            engine.forget_quarantine()
        elif transition == "stop":
            daemon._stop.set()
        else:
            scope = None
        successor._netmon_step(scope is not None, server_dns=scope)
        cache = ServerHostCache(daemon.paths.cache_dir, clock=daemon.wall)
        assert cache.addresses() == {}
    finally:
        if successor is not daemon:
            successor.store.close()


@pytest.mark.parametrize("finish_before_reload", [True, False], ids=["before", "after"])
def test_netmon_reload_delivers_resolver_result_once(daemon, monkeypatch, finish_before_reload):
    from xgw.watch import resolvers

    entered, release = threading.Event(), threading.Event()

    def check():
        entered.set()
        if release.wait(5):
            return _NETMON_DNS
        return []

    monkeypatch.setattr(daemon, "_check_resolvers", check)
    daemon._resolvers_next = daemon.clock()
    daemon._derp_next = float("inf")
    daemon._netmon_step(True)
    worker = daemon._netmon.thread
    successor = None
    try:
        assert entered.wait(5)
        if finish_before_reload:
            release.set()
            worker.join(5)
            assert not worker.is_alive()
        successor = _second(daemon, lambda cfg: setattr(cfg.speed, "hold_minutes", 10))
        assert daemon._netmon is None and successor._netmon.thread is worker
        assert successor.store.get_meta(resolvers.META) is None
        if not finish_before_reload:
            successor._netmon_step(True)
            assert successor._netmon.thread is worker
            assert successor.store.get_meta(resolvers.META) is None
            release.set()
            worker.join(5)
            assert not worker.is_alive()
        writes = []
        save = successor.store.set_meta

        def record(key, value):
            writes.append((key, threading.get_ident()))
            save(key, value)

        monkeypatch.setattr(successor.store, "set_meta", record)
        successor._netmon_step(True)
        successor._netmon_step(True)
        assert writes == [(resolvers.META, threading.get_ident())]
        saved = resolvers.loads(successor.store.get_meta(resolvers.META))
        assert saved["results"] == _NETMON_DNS
    finally:
        release.set()
        worker.join(5)
        if successor is not None:
            successor.store.close()


def test_netmon_reload_discards_changed_resolver_and_rechecks(daemon, monkeypatch):
    from xgw.watch import resolvers

    monkeypatch.setattr(daemon, "_check_resolvers", lambda: _NETMON_DNS)
    daemon._resolvers_next = daemon.clock()
    daemon._derp_next = float("inf")
    daemon._netmon_step(True)
    worker = daemon._netmon.thread
    worker.join(5)
    assert not worker.is_alive()

    successor = _second(daemon, lambda cfg: setattr(cfg.dns, "bootstrap", ["tls://192.0.2.2"]))
    fresh = [{**_NETMON_DNS[0], "entry": "tls://192.0.2.2"}]
    monkeypatch.setattr(successor, "_check_resolvers", lambda: fresh)
    try:
        successor._netmon_step(True)
        assert successor.store.get_meta(resolvers.META) is None
        successor._netmon.thread.join(5)
        assert not successor._netmon.thread.is_alive()
        successor._netmon_step(True)
        saved = resolvers.loads(successor.store.get_meta(resolvers.META))
        assert saved["results"] == fresh
    finally:
        successor.store.close()


def test_netmon_reload_discards_derp_even_if_policy_returns(daemon, monkeypatch):
    from xgw.watch import resolvers

    monkeypatch.setattr(Daemon, "_derp_wanted", lambda self: self.cfg.tailscale.derp_fallback)
    monkeypatch.setattr(Daemon, "_check_derp", lambda self: "stale")
    monkeypatch.setattr(daemon, "_check_resolvers", lambda: _NETMON_DNS)
    daemon.cfg.tailscale.derp_fallback = True
    daemon._resolvers_next = daemon._derp_next = daemon.clock()
    daemon._netmon_step(True)
    daemon._netmon.thread.join(5)
    assert not daemon._netmon.thread.is_alive()

    disabled = _second(daemon, lambda cfg: setattr(cfg.tailscale, "derp_fallback", False))
    successor = _second(disabled, lambda cfg: setattr(cfg.tailscale, "derp_fallback", True))
    seen = []
    monkeypatch.setattr(successor, "_derp_done", lambda error, _ok: seen.append(error))
    monkeypatch.setattr(successor, "_check_derp", lambda: "fresh")
    try:
        successor._netmon_step(True)
        assert not seen
        assert resolvers.loads(successor.store.get_meta(resolvers.META))["results"] == _NETMON_DNS
        successor._netmon.thread.join(5)
        assert not successor._netmon.thread.is_alive()
        successor._netmon_step(True)
        assert seen == ["fresh"]
    finally:
        disabled.store.close()
        successor.store.close()


@pytest.mark.parametrize("change_trace", [False, True], ids=["compatible", "changed"])
def test_netmon_reload_preserves_wan_result_only_for_its_trace(daemon, monkeypatch, change_trace):
    from xgw.freepool import wan_epoch

    monkeypatch.setattr(engine, "bypass_mark", lambda *_args: 2)
    monkeypatch.setattr(wan_epoch, "route_identity", lambda *_args: "test-wan")
    monkeypatch.setattr(wan_epoch, "public_identity", lambda cfg, *_args: cfg.probe.trace_url)
    daemon.mark = 2
    daemon.cfg.free_pool.mode = "on"
    daemon.cfg.free_pool.wan_public_identity = True
    daemon.cfg.probe.trace_url = "https://old.example.test"
    daemon._resolvers_next = daemon._derp_next = float("inf")
    daemon._pool_wan.observe("test-wan")
    initial_epoch = daemon._pool_wan.current
    daemon._netmon_step(True)
    daemon._netmon.thread.join(5)
    assert not daemon._netmon.thread.is_alive()
    assert daemon._pool_wan.current == initial_epoch

    def change(cfg):
        if change_trace:
            cfg.probe.trace_url = "https://new.example.test"

    successor = _second(daemon, change)
    try:
        successor._pool_wan.observe("test-wan")
        successor._netmon_step(True)
        if change_trace:
            assert successor._pool_wan.current == initial_epoch
            successor._netmon.thread.join(5)
            assert not successor._netmon.thread.is_alive()
            successor._netmon_step(True)
        assert successor._pool_wan.current != initial_epoch
        saved = json.loads(successor.store.get_meta(wan_epoch.META_KEY))
        assert saved["public"] == successor.cfg.probe.trace_url
    finally:
        successor.store.close()


def test_freepool_pin_generation_survives_reload(daemon):
    daemon.cfg.free_pool.mode = "on"
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    alive = {tag: {"alive": True}}
    daemon._pool_step(applied, alive)
    assert daemon._pool_pin_generation == "test-xray"

    second = _second(daemon, lambda cfg: setattr(cfg.speed, "hold_minutes", 10))
    try:
        assert second._pool_pin_generation == "test-xray"
        second._pool_step(applied, alive)
        assert second.api.calls == []
        assert second._pool_traffic["tag"] == tag
    finally:
        second.store.close()


@pytest.mark.parametrize("active", [False, True])
def test_pool_region_reload_only_prioritizes_rebuild_when_pool_carries_traffic(daemon, active):
    _started(daemon)
    daemon.cfg.free_pool.mode = "observe"
    if active:
        daemon.cfg.managed.routes["192.168.50.20"] = "pool"
    second = _second(daemon, lambda cfg: setattr(cfg.free_pool, "region", "US"))
    try:
        assert second._urgent_rebuild == ("бесплатный пул: смена региона" if active else "")
    finally:
        second.store.close()


@pytest.mark.parametrize("pool_active", [True, False], ids=["active", "disabled"])
def test_freepool_wait_survives_reload_only_while_active(daemon, pool_active):
    from xgw.daemon import POOL_WAIT

    daemon.cfg.free_pool.mode = "on"
    daemon._pool_wait_until = daemon.clock() + POOL_WAIT

    def change(cfg):
        cfg.free_pool.mode = "on" if pool_active else "observe"

    second = _second(daemon, change)
    try:
        assert second._pool_wait_until == (daemon._pool_wait_until if pool_active else None)
        if not pool_active:
            third = _second(second, lambda cfg: setattr(cfg.free_pool, "mode", "on"))
            try:
                assert third._pool_wait_until is None
            finally:
                third.store.close()
    finally:
        second.store.close()


@pytest.mark.parametrize("pool_active", [True, False], ids=["active", "disabled"])
def test_freepool_recovery_timing_keeps_urgency_only_for_active_reload(daemon, pool_active):
    daemon.cfg.free_pool.mode = "on"
    daemon._pool_silent = {"pool-de-aaaa": 0.0}
    daemon._pool_refreshed_at = 0.0
    daemon.freepool.urgent = daemon.freepool.members = frozenset({"aaaa"})

    second = _second(
        daemon, lambda cfg: setattr(cfg.free_pool, "mode", "on" if pool_active else "observe"),
    )
    try:
        assert second._pool_refreshed_at == 0.0
        assert second._pool_silent == ({"pool-de-aaaa": 0.0} if pool_active else {})
        assert second.freepool.urgent == second.freepool.members == (
            {"aaaa"} if pool_active else set()
        )
    finally:
        second.store.close()


@pytest.mark.parametrize("change", ["unrelated", "region", "geolocation", "off"])
def test_freepool_worker_publishes_only_for_compatible_reload(daemon, monkeypatch, change):
    daemon.cfg.free_pool.mode = "observe"
    from xgw.freepool import traffic

    pool = daemon.freepool
    pool.refresh_summary()
    previous = pool.cached_summary()
    assert previous is not None

    entered, release = threading.Event(), threading.Event()

    def delayed_summary(*, cfg=None):
        entered.set()
        assert release.wait(5)
        return {"computed_at": 42, "region": cfg.free_pool.region, "ready": 2,
                "geo_source": traffic.geo_source(cfg)}

    def modify(cfg):
        if change == "region":
            cfg.free_pool.region = "US"
        elif change == "geolocation":
            cfg.probe.trace_url = "https://geo.example.invalid/trace"
        elif change == "off":
            cfg.free_pool.mode = "off"
        else:
            cfg.watchdog.interval_s += 1

    monkeypatch.setattr(pool, "summary", delayed_summary)
    monkeypatch.setattr(pool, "refresh_due", lambda **_kwargs: None)
    monkeypatch.setattr(pool, "check_some", lambda **_kwargs: None)
    daemon._freepool_step(daemon.clock(), {})
    worker = daemon._freepool_thread
    assert worker is not None
    second = None
    try:
        assert entered.wait(5)
        second = _second(daemon, modify)
        assert second._freepool_thread is worker
        assert second.freepool is pool
        assert pool.cached_summary() is (previous if change == "unrelated" else None)
        release.set()
        worker.join(5)
        assert not worker.is_alive()
        published = second._pool_summary()
        if change == "unrelated":
            assert published["computed_at"] == 42 and published["ready"] == 2
        else:
            assert published is None and second._freepool_next == 0.0
            second._freepool_step(second.clock(), {})
            successor = second._freepool_thread
            if change != "off":
                assert successor is not None and successor is not worker
                successor.join(5)
                assert not successor.is_alive()
                fresh = second._pool_summary()
                assert fresh["region"] == second.cfg.free_pool.region
                assert fresh["geo_source"] == traffic.geo_source(second.cfg)
            else:
                assert successor is worker and pool.cached_summary() is None
    finally:
        release.set()
        worker.join(5)
        if second is not None:
            second.store.close()


def test_disabled_server_leaves_the_core_without_asking_subscriptions_again(daemon):
    _started(daemon)
    from xgw.generator import builder

    applied = engine.read_json(daemon.paths.xray_config_file)
    member = next(
        info for info in builder.applied_nodes(applied, daemon.inventory.nodes)
        if info.role == "proxy"
    )
    assert len(member.fingerprint) == 8
    second = _second(daemon, lambda cfg: cfg.managed.disabled.append(member.fingerprint))
    second.refresh_wait = None
    try:
        second.tick()
        assert second.collected == []  # подписки заново не запрашивались
        assert len(second.applied) == 1
        tags = [*second.tags("proxy"), *second.tags("spare")]
        assert member.tag not in tags and len(tags) == len(ALL_LINKS) - 1
        assert len(second.tags("proxy")) == 2  # его место занял другой сервер
        listed = {server["fingerprint"] for server in engine.load_inventory(second.paths)}
        assert member.fingerprint in listed  # в списке панели он остаётся — отключённым
        assert any("изменение настроек" in event for event in second.events())
        second.tick()
        assert len(second.applied) == 1  # второй раз пересобирать нечего
    finally:
        second.store.close()


def test_device_server_is_applied_at_once(daemon):
    """Свой сервер устройства (Ф4): первый шаг ставит срочную сборку, готовое правило
    применяется на ближайшем шаге без ожидания окна перезапуска."""
    _started(daemon)
    from xgw.generator import builder

    applied = engine.read_json(daemon.paths.xray_config_file)
    member = next(
        info for info in builder.applied_nodes(applied, daemon.inventory.nodes)
        if info.role == "proxy"
    )
    second = _second(
        daemon, lambda cfg: cfg.managed.routes.update({"192.168.50.20": member.fingerprint}))
    gate, _, _ = _blocked_build(second)
    try:
        second.tick()
        job = second._build
        assert job is not None and job.request.urgent
        assert not second.applied and engine.read_json(second.paths.xray_config_file) == applied

        gate.set()
        assert job.done.wait(5)
        second.tick()
        ((config, urgent),) = second.applied
        assert urgent
        assert {"type": "field", "source": ["192.168.50.20"], "outboundTag": member.tag} in (
            config["routing"]["rules"])
        assert config["burstObservatory"]["subjectSelector"] == ["proxy-"]
        assert any("свой сервер устройства" in event for event in second.events())
        second.tick()
        assert len(second.applied) == 1  # второй раз пересобирать нечего
    finally:
        gate.set()
        if second._build is not None:
            second._build.done.wait(5)
        second.store.close()


def test_new_subscription_is_fetched_at_once(daemon):
    _started(daemon)
    second = _second(daemon, lambda cfg: cfg.manual.links.append(links.SS_PLAIN))
    try:
        second.refresh_wait = None
        second.tick()
        assert second.collected == [True]  # источники изменились — опрос сразу
    finally:
        second.store.close()


def test_subscription_errors_reach_the_status(daemon):
    _started(daemon)
    daemon.refresh_wait = None
    daemon.source.errors = {"main": "HTTP 403"}
    daemon.request_refresh()
    daemon.tick()
    assert daemon.status()["sub_errors"]["main"]["error"] == "HTTP 403"
    daemon.source.errors = {}
    daemon.request_refresh()
    daemon.tick()
    assert daemon.status()["sub_errors"] == {}


def test_no_subscriptions_yet_is_not_an_error(daemon):
    """Установка без подписок: их добавят в панели, уведомлять не о чем."""
    daemon.source = engine.Inventory([], {}, True)
    assert daemon.tick() is State.HEALTHY
    daemon.t += 1000
    daemon.tick()
    assert daemon.applied == [] and daemon.events() == []
    assert daemon.status()["members"] == []


# --- перехват ждёт inbound в Xray --------------------------------------------------


def test_capture_waiting_for_the_inbound_is_reported_once_and_then_turns_on(guarded):
    """Перехват включён, но Xray работает без нужного inbound'а: вместо правил перехвата
    загружен режим «снят». Демон говорит об этом один раз и включает перехват сам, как
    только конфиг применён."""
    daemon, capture = guarded
    capture.problem = "в применённом конфиге Xray нет inbound tun-in для интерфейса xgwtun0"
    for _ in range(3):
        daemon.tick()
    told = [event for event in daemon.events() if "перехват не включён" in event]
    assert len(told) == 1 and "tun-in" in told[0] and "трафик идёт напрямую" in told[0]
    assert capture.actions() == []  # загружено то, что и должно быть: перезагружать нечего
    assert daemon.status()["capture"]["inbound_missing"] == capture.problem

    capture.problem, capture.is_loaded = "", False  # Xray перезапущен с inbound'ом
    daemon.tick()
    assert capture.actions() == ["up"]
    assert any("Xray перезапущен с inbound'ом перехвата — перехват включён" in event
               for event in daemon.events())
    assert not any("загружены заново" in event for event in daemon.events())
    assert daemon.status()["capture"]["inbound_missing"] == ""


def test_blocked_notification_is_sent(guarded):
    """capture.hold = "block": об этом уведомление (оно уходит и в blocked — через http-in
    Xray либо напрямую с меткой 2), и текст честный: трафик не идёт напрямую, он закрыт."""
    daemon, capture = guarded
    capture.problem = "в применённом конфиге Xray нет inbound tproxy-in на порту 12345"
    capture.blocked = True
    daemon.tick()
    daemon.tick()
    told = [event for event in daemon.events() if "перехват не включён" in event]
    assert len(told) == 1 and "tproxy-in" in told[0]
    assert "трафик заблокирован" in told[0] and "напрямую" not in told[0]
    assert daemon.status()["capture"]["blocked"] is True


def test_capture_that_keeps_failing_to_load_is_reported_once(guarded):
    """Причина не уходит (интерфейс TUN так и не появился): демон пробует на каждом
    шаге, а событие — одно, без «правила загружены заново» вдогонку."""
    daemon, capture = guarded
    capture.problem = "TUN-интерфейса xgwtun0 нет в системе"
    capture.is_loaded = False
    capture.up = lambda: capture.calls.append("up") or "off"  # загрузка не помогает
    for _ in range(3):
        daemon.tick()
    assert capture.actions() == ["up"] * 3
    told = [event for event in daemon.events() if event.startswith("capture:")]
    assert len(told) == 1 and "перехват не включён: TUN-интерфейса" in told[0]


def test_new_config_is_applied_before_the_rules_when_capture_waits_for_it(guarded):
    """Настройки изменились так, что правилам нужен inbound, которого у Xray ещё нет.
    Сначала применяется конфиг (Xray перезапускается), и только потом проверяются
    правила: загрузи демон их первым, перехват на это время был бы снят."""
    daemon, capture = guarded
    daemon.refresh_wait = None  # Проверяем порядок применения готовой сборки.
    order: list[str] = []
    original_apply, original_loaded = daemon._apply, capture.loaded

    def apply(config, *, urgent, singbox=None, source=None):
        order.append("apply")
        capture.problem = ""  # Xray перезапущен с новым конфигом
        return original_apply(config, urgent=urgent, singbox=singbox, source=source)

    def loaded():
        order.append("rules")
        return original_loaded()

    daemon._apply, capture.loaded = apply, loaded
    capture.problem = "в применённом конфиге Xray нет inbound tproxy-in на порту 12346"
    daemon.cfg.filters.max_members = 3  # собранный конфиг отличается от применённого
    daemon._rebuild_asked = True
    daemon.tick()
    assert order[:2] == ["apply", "rules"], order

    # Обычный шаг: правила проверяются первыми, а после применения — ещё раз.
    order.clear()
    daemon.cfg.filters.max_members = 2
    daemon._rebuild_asked = True
    daemon.tick()
    assert order == ["rules", "apply", "rules"], order
    order.clear()
    daemon.tick()
    assert order == ["rules"]  # применять нечего — одна проверка за шаг


def test_switched_capture_is_reported_as_turned_on_not_as_lost_rules(guarded):
    """Смена способа перехвата на TUN на живом шлюзе (WIN-03, Ubuntu 24.04): Xray сразу
    перезапущен с новым inbound'ом, правила нового режима загружены. Событие — «перехват
    включён», а не «правила сети не были загружены», будто их кто-то стёр."""
    daemon, capture = guarded
    daemon.refresh_wait = None
    original_apply = daemon._apply

    def apply(config, *, urgent, singbox=None, source=None):
        capture.problem = ""  # Xray перезапущен с новым конфигом
        return original_apply(config, urgent=urgent, singbox=singbox, source=source)

    daemon._apply = apply
    capture.problem = "в применённом конфиге Xray нет inbound tun-in для интерфейса xgwtun0"
    capture.is_loaded = False  # правила нового режима ещё не загружены
    daemon.cfg.filters.max_members = 3  # собранный конфиг отличается от применённого
    daemon._rebuild_asked = True
    daemon.tick()
    assert capture.actions() == ["up"]
    told = [event for event in daemon.events() if event.startswith("capture:")]
    assert told == ["capture: Xray перезапущен с inbound'ом перехвата — перехват включён"]


def test_pending_config_with_a_new_capture_inbound_does_not_wait_for_the_window(daemon):
    """Отложенный конфиг меняет inbound перехвата (здесь появляется tun-in): ждать окна
    04:00–05:00 нельзя — трафик уходил бы в интерфейс, из которого Xray не читает."""
    _started(daemon)
    pending = engine.read_json(daemon.paths.xray_config_file)
    pending["inbounds"].insert(
        0, {"tag": "tun-in", "protocol": "tun", "settings": {"name": "xgwtun0", "mtu": 1500}})
    atomic_write_json(daemon.paths.pending_config_file, pending)
    daemon.apply_mode = "restart"
    daemon.tick()  # 12:00 — вне окна
    assert daemon.applied == [(pending, True)]
    assert not daemon.paths.pending_config_file.exists()


# --- не отвечает сам probe.url ------------------------------------------------------


def _http_403() -> ScanResult:
    return ScanResult("", "CONNECT_FAIL", 0, 0.3, "HTTP 403", "http", 403)


def test_dead_probe_url_is_told_apart_from_dead_servers(daemon, monkeypatch):
    """Адрес пробы отвечает 403 всем: сквозная проверка не проходит, собственные пробы
    падают у участников и запасных одинаково, напрямую — тот же ответ. Серверы при этом
    живы: менять их и внеочередно обновлять подписку незачем."""
    daemon.refresh_wait = None  # Проверяем применённый адрес пробы, а не время сборки.
    daemon.cfg.filters.rotate_after_min = 0
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    daemon.e2e = False
    daemon.failures["*"] = _http_403()
    daemon.direct = "HTTP 403"
    # Ядро тоже считает всех мёртвыми: его пробы идут на тот же адрес.
    daemon.set_alive(**{tag.replace("-", "_"): False for tag in daemon.tags("proxy")})
    members = daemon.tags("proxy")

    # Все участники «мертвы» — проверка сразу, не дожидаясь fail_threshold: иначе шаг
    # ушёл бы в ALL_DEAD со сканом запасных и внеочередным обновлением подписки.
    assert daemon.tick() is State.PROBE_TARGET_UNREACHABLE
    assert sorted(daemon.scanned) == sorted([*members, *daemon.tags("spare")])  # диагностика
    # Ядро переведено на запасной адрес проб — срочно, без окна перезапуска; состав прежний.
    assert len(daemon.applied) == 1 and daemon.applied[0][1] is True
    probes = daemon.applied[0][0]["burstObservatory"]["pingConfig"]["destination"]
    assert probes == daemon.cfg.probe.trace_url and daemon.tags("proxy") == members
    assert daemon.collected == []
    assert any("ядро пробует серверы по" in event for event in daemon.events())
    daemon.applied.clear()
    daemon.scanned.clear()
    for _ in range(4):
        assert daemon.tick() is State.PROBE_TARGET_UNREACHABLE
    assert daemon.applied == [] and daemon.tags("proxy") == members  # замен нет
    assert daemon.collected == []  # подписка не обновляется внеочередно
    assert daemon.scanned == []  # сканы и повторная диагностика — не на каждом шаге

    status = daemon.status()
    assert status["state"] == "PROBE_TARGET_UNREACHABLE"
    warning = (
        "Внимание: пробы всех серверов падают — вероятно, недоступны сами проверочные "
        "хосты (probe.url и probe.urls)"
    )
    assert status["probe_target"].startswith(warning) and "HTTP 403" in status["probe_target"]
    events = [event for event in daemon.events() if event.startswith("PROBE_TARGET_UNREACHABLE:")]
    assert len(events) == 1 and warning in events[0]
    assert "Замена серверов приостановлена" in events[0]
    # Вердикты запасных не затёрты: после возврата адреса замены будут из кого выбирать.
    assert {spare["verdict"] for spare in status["spares"]} == {"OK"}
    text = __import__("xgw.watch.status", fromlist=["render_status"]).render_status(status)
    assert warning in text

    # Проверка запасных по кнопке в это время откладывается — и говорит почему.
    daemon.request_scan()
    daemon.tick()
    assert daemon.scanned == [] and daemon.scan_pending
    assert daemon.scan_wait == "Проверка запасных ждёт восстановления адреса проб."
    daemon.request_scan()
    daemon.tick()
    assert daemon.scanned == [] and daemon.scan_pending
    assert sum("проверка запасных отложена" in event for event in daemon.events()) == 1

    # Раз в пять минут диагностика повторяется: адрес мог вернуться не для всех.
    daemon.t += 301
    daemon.tick()
    assert len(daemon.scanned) == 5  # два участника и три запасных
    assert daemon.scan_pending

    daemon.e2e = True
    daemon.failures.clear()
    daemon.set_alive()
    daemon.applied.clear()
    daemon.scanned.clear()
    queued_spares = Mock(wraps=daemon._queue_scan)
    monkeypatch.setattr(daemon, "_queue_scan", queued_spares)
    queue_members = daemon._queue_members
    queued_before_members = []

    def remember_spares(view):
        queued_before_members.append((set(daemon.scan_queue), {
            item.probe_tag for item in view if item.role == "spare"
        }))
        queue_members(view)

    monkeypatch.setattr(daemon, "_queue_members", remember_spares)
    assert daemon.tick() is State.HEALTHY
    assert daemon.status()["probe_target"] == ""
    assert any("probe.url снова отвечает" in event for event in daemon.events())
    # Ядро вернулось к probe.url.
    assert len(daemon.applied) == 1 and daemon.applied[0][1] is True
    probes = daemon.applied[0][0]["burstObservatory"]["pingConfig"]["destination"]
    assert probes == daemon.cfg.probe.url
    assert daemon.scan_pending
    queued_spares.assert_not_called()

    daemon.tick()
    assert not daemon.scan_pending
    queued_spares.assert_called_once()
    assert queued_spares.call_args.kwargs == {"everything": True}
    assert daemon.next_scan > daemon.t
    queued, expected = queued_before_members[0]
    assert len(queued_before_members) == 1 and queued == expected
    # После отказа адреса проб watchdog также заново проверяет участников.
    assert sorted(daemon.scanned) == sorted([*members, *daemon.tags("spare")])


def test_leak_does_not_hide_a_dead_probe_url(tmp_path, monkeypatch):
    """Живая машина, 14.10: балансировщик выбрал сервер с выходом в RU (LEAK), и тут же
    перестал отвечать probe.url. LEAK стоит в машине состояний выше и заслонял признак:
    пятнадцать минут шли сканы, вердикты запасных портились, а потом шаг ушёл в ALL_DEAD и
    начал менять живые серверы. Теперь сканы и замена ждут по самому признаку."""
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.dns.bootstrap = []
    cfg.filters.exclude_regex = ""
    cfg.filters.max_members = 2
    cfg.filters.rotate_after_min = 0
    daemon = Harness(cfg, paths, capture_active=lambda: True, reapply_capture=lambda: None)
    try:
        _started(daemon)
        members = daemon.tags("proxy")
        daemon.next_refresh = daemon.t + 3600
        daemon.location = daemon.via_location = "RU"  # сервер сам выходит в RU
        daemon.e2e = False
        daemon.failures["*"] = ScanResult("", "CONNECT_FAIL", 0, 0.3, "обрыв", "io", 0)
        daemon.base_ping = True
        daemon.direct = "нет ответа"
        daemon.set_alive(**{tag.replace("-", "_"): False for tag in members})
        daemon.t += 400  # очередная проверка утечки
        assert daemon.tick() is State.LEAK
        assert daemon.probe_target  # признак виден, хоть состояние и LEAK
        daemon.scanned.clear()
        for _ in range(6):
            daemon.t += 20
            assert daemon.tick() is State.LEAK
        assert daemon.scanned == []  # ни сканов, ни повторной диагностики на каждом шаге
        rotations = [event for event in daemon.events() if event.startswith("rotation:")]
        assert rotations == [] and daemon.tags("proxy") == members
        # Утечка прошла, а probe.url всё так же не отвечает: не ALL_DEAD, а
        # PROBE_TARGET_UNREACHABLE — и замен по-прежнему нет.
        daemon.location = daemon.via_location = "NL"
        daemon.t += 400
        assert daemon.tick() is State.PROBE_TARGET_UNREACHABLE
        daemon.t += 301  # перепроверка: ошибки разные, файл не получил никто
        first = next(info.probe_tag for info in daemon.view() if info.role == "proxy")
        daemon.failures = {
            first: ScanResult("", "TIMEOUT", 0, 15.0, "таймаут", "timeout", 0),
            "*": ScanResult("", "CONNECT_FAIL", 0, 0.3, "обрыв", "io", 0),
        }
        assert daemon.tick() is State.PROBE_TARGET_UNREACHABLE
        assert daemon.tags("proxy") == members
    finally:
        daemon.store.close()


def test_server_exiting_at_home_is_replaced_and_not_taken_back(tmp_path, monkeypatch):
    """Самый быстрый сервер подписки сам выходит в RU (у заказчика — на 186 мс): обычный
    сокет и запрос через Xray выходят в RU. Это не пропавшие правила: сервер меняют на
    запасной и обратно не берут. Сообщение — одно на причину, а не каждые 20 секунд."""
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.dns.bootstrap = []
    cfg.filters.exclude_regex = ""
    cfg.filters.max_members = 2
    reapplied = []
    daemon = Harness(
        cfg, paths, capture_active=lambda: True, reapply_capture=lambda: reapplied.append(1)
    )
    try:
        _started(daemon)
        members = daemon.tags("proxy")
        leaking = members[0]
        daemon.api.state = BalancerInfo(override=None, selects=(leaking,))
        daemon.location = daemon.via_location = "RU"
        daemon.t += 400
        daemon.refresh_wait = None  # Сверяем состав после пересборки.
        assert daemon.tick() is State.LEAK
        assert reapplied == []  # правила тут ни при чём
        assert leaking not in daemon.tags("proxy") and len(daemon.tags("proxy")) == 2
        rotation = [event for event in daemon.events() if event.startswith("rotation:")]
        assert len(rotation) == 1 and f"сами выходят в RU: {leaking}" in rotation[0]
        leaks = [event for event in daemon.events() if event.startswith("leak:")]
        expected = f"leak: выход в RU: сервер {leaking} сам выходит в RU — меняю его на запасной"
        assert leaks == [expected]
        # Выход в RU держится до следующей проверки утечки: событий на каждом шаге нет.
        for _ in range(5):
            daemon.t += 20
            daemon.tick()
        assert len([e for e in daemon.events() if e.startswith("leak:")]) == 1
        # Выбывший сервер стал запасным, но назад его не возьмут ни при какой замене.
        fingerprint = next(iter(daemon.home_exits))
        assert fingerprint not in [
            info.fingerprint for info in daemon.view() if info.role == "proxy"
        ]
        daemon.location = daemon.via_location = "NL"
        daemon.t += 400
        assert daemon.tick() is State.HEALTHY

        # Страны в двух пробах различаются, правила проверяются повторно.
        daemon.location = "RU"
        daemon.t += 400
        assert daemon.tick() is State.LEAK and reapplied == [1]
        assert any("показали разные страны" in event for event in daemon.events())

        # Закреплённый вручную сервер не меняется — человеку говорят снять закрепление.
        pinned = daemon.tags("proxy")[0]
        daemon.api.state = BalancerInfo(override=pinned, selects=())
        daemon.via_location = "RU"
        daemon.t += 400
        assert daemon.tick() is State.LEAK and pinned in daemon.tags("proxy")
        assert any("xgw unpin" in event for event in daemon.events())
    finally:
        daemon.store.close()


def test_home_exit_member_is_replaced_after_leak_clears(tmp_path, monkeypatch):
    """Замены не нашлось, LEAK снялся (трафик ушёл на другой сервер), а выходящий в RU сервер
    остался участником: его меняют с обычным кругом сканов, без внеочередных, и не
    трогают состав при ручном выборе."""
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.dns.bootstrap = []
    cfg.filters.exclude_regex = ""
    cfg.filters.max_members = 2
    daemon = Harness(cfg, paths, capture_active=lambda: True, reapply_capture=lambda: None)

    def round_of_scans():
        daemon.next_scan = daemon.t
        for _ in range(60):
            daemon.t += 20
            daemon.tick()
            if not daemon.scan_queue:
                break
        daemon.next_scan = daemon.t + 86400

    try:
        _started(daemon)
        daemon.next_refresh = daemon.t + 86400
        spares = {info.tag for info in daemon.view() if info.role == "spare"}
        bad = ScanResult("", "CONNECT_FAIL", 0, 0.3, "обрыв", "io", 0)
        daemon.failures = {
            info.probe_tag: bad for info in daemon.view() if info.role == "spare"
        }
        round_of_scans()

        leaking = daemon.tags("proxy")[0]
        daemon.api.state = BalancerInfo(override=None, selects=(leaking,))
        daemon.location = daemon.via_location = "RU"
        daemon.t = daemon.next_leak + 1
        assert daemon.tick() is State.LEAK and leaking in daemon.tags("proxy")
        assert daemon.home_exits

        daemon.location = daemon.via_location = "NL"
        daemon.api.state = BalancerInfo(override=None, selects=(daemon.tags("proxy")[1],))
        daemon.scan_queue.clear()
        daemon.t = daemon.next_leak + 1
        assert daemon.tick() is State.HEALTHY and leaking in daemon.tags("proxy")
        daemon.scanned.clear()
        for _ in range(6):
            daemon.t += 61
            assert daemon.tick() is State.HEALTHY
        assert not spares & set(daemon.scanned)  # внеочередных сканов запасных нет

        daemon.failures = {}
        monkeypatch.setattr(daemon, "_manual_active", lambda: True)
        round_of_scans()
        assert leaking in daemon.tags("proxy")  # при ручном выборе состав не меняется

        monkeypatch.setattr(daemon, "_manual_active", lambda: False)
        daemon.t += 20
        # Состав проверяем после применения фоновой сборки.
        daemon.refresh_wait = None
        assert daemon.tick() is State.HEALTHY
        assert leaking not in daemon.tags("proxy")
        rotation = [event for event in daemon.events() if event.startswith("rotation:")]
        assert len(rotation) == 1 and f"сами выходят в RU: {leaking}" in rotation[0]
    finally:
        daemon.store.close()


def test_alternate_host_resets_failure_streak_at_threshold(daemon, monkeypatch):
    _started(daemon)
    threshold = daemon.cfg.watchdog.fail_threshold
    daemon.e2e_streak = threshold
    daemon.dead_since["proxy-test"] = daemon.wall()
    monkeypatch.setattr(daemon, "_diagnose_target", lambda *_: Diagnosis(True, "HTTP 403"))
    monkeypatch.setattr(daemon, "_alternate_host", lambda *_: "https://other.example/probe")
    monkeypatch.setattr(daemon, "_observatory_fallback", Mock())
    signals = Signals(total_members=2, e2e_ok=False, e2e_fail_streak=threshold)
    checked = daemon._probe_target(daemon.view(), {}, signals, daemon.clock())
    assert checked.e2e_ok and checked.e2e_fail_streak == daemon.e2e_streak == 0
    assert checked.alive_members == 0 and checked.unknown_members == 2
    assert not daemon.dead_since
    assert daemon.machine.update(checked).state is State.HEALTHY
    daemon._observatory_fallback.assert_called_once_with(True, "https://other.example/probe")


def test_probe_url_check_waits_for_the_threshold_while_the_core_sees_members_alive(daemon):
    """Ядро ещё считает участников живыми (его пробы реже): один сбой сквозной
    проверки — не повод, ждём fail_threshold шагов подряд."""
    _started(daemon)
    daemon.e2e = False
    daemon.failures["*"] = _http_403()
    daemon.direct = "HTTP 403"
    states = [daemon.tick() for _ in range(3)]
    assert states == [State.HEALTHY, State.HEALTHY, State.PROBE_TARGET_UNREACHABLE]


def test_base_request_through_vpn_confirms_a_dead_probe_url(daemon):
    """Одинаковые таймауты — ещё не довод: так выглядят и мёртвые серверы. Решает
    базовый запрос через VPN: он проходит — значит, не отвечает именно probe.url (а
    напрямую его может и не быть видно вовсе)."""
    _started(daemon)
    daemon.e2e = False
    daemon.failures["*"] = ScanResult("", "TIMEOUT", 0, 15.0, "таймаут", "timeout", 0)
    daemon.direct = "нет ответа"
    daemon.base_ping = True
    states = [daemon.tick() for _ in range(3)]
    assert states[-1] is State.PROBE_TARGET_UNREACHABLE
    target = daemon.status()["probe_target"]
    assert "таймаут" in target and "через VPN другие адреса открываются" in target


def test_dead_servers_are_not_blamed_on_the_probe_url(daemon):
    """Те же таймауты, но через VPN не проходит ничего — это серверы."""
    _started(daemon)
    daemon.e2e = False
    daemon.failures["*"] = ScanResult("", "TIMEOUT", 0, 15.0, "таймаут", "timeout", 0)
    daemon.direct = "нет ответа"  # probe.url напрямую закрыт — на вывод это не влияет
    daemon.base_ping = False
    states = [daemon.tick() for _ in range(3)]
    assert states[-1] is State.ALL_DEAD and daemon.status()["probe_target"] == ""


def test_freeze_is_never_blamed_on_the_probe_url(daemon):
    """Часть тела пришла, затем тишина — адрес пробы отвечает, «заморожены» серверы."""
    _started(daemon)
    daemon.e2e = False
    daemon.failures["*"] = ScanResult(
        "", "FROZEN", 19451, 5.4, "тишина 5 с после 19451 байт тела", "stall", 200)
    daemon.base_ping = True  # мелкие запросы «замороженный» сервер пропускает
    states = [daemon.tick() for _ in range(3)]
    assert states[-1] is State.ALL_DEAD and daemon.status()["probe_target"] == ""


def test_one_working_server_means_the_probe_url_is_fine(daemon):
    _started(daemon)
    daemon.e2e = False
    spare = daemon.tags("spare")[0].replace("spare-", "probe-")
    for info_tag in [*daemon.tags("proxy"), *daemon.tags("spare")]:
        probe_tag = "probe-" + info_tag.split("-", 1)[1]
        if probe_tag != spare:
            daemon.failures[probe_tag] = _http_403()
    daemon.direct, daemon.base_ping = "HTTP 403", True
    states = [daemon.tick() for _ in range(3)]
    assert states[-1] is State.ALL_DEAD  # ошибки не у всех — значит, дело в серверах


# --- первая проверка участников ----------------------------------------------------


def _fail_first_member(daemon: Harness, verdict: str = "FROZEN") -> tuple[dict, dict]:
    """Первый же участник, которого проверит шлюз, получает этот вердикт; остальные
    участники проходят, запасные получают вердикт из второго словаря (ключ spares)."""
    bad: dict[str, bool] = {}
    other = {"spares": "OK"}

    def scan(info, password, url=None):
        daemon.scanned.append(info.tag)
        if info.role == "proxy" and (not bad or info.tag in bad):
            bad[info.tag] = True
            if verdict == "FROZEN":
                return ScanResult(info.tag, verdict, 19451, 5.4,
                                  "тишина 5 с после 19451 байт тела", "stall", 200)
            return ScanResult(info.tag, verdict, 0, 0.4, "TLS: connection reset", "tls", 0)
        if info.role == "spare" and other["spares"] != "OK":
            return ScanResult(info.tag, other["spares"], 16384, 5.0)
        return ScanResult(info.tag, "OK", 65536, 0.5)

    daemon._scan = scan
    return bad, other


@pytest.mark.parametrize("limited", [True, False])
@pytest.mark.parametrize("verdict", ["FROZEN", "CONNECT_FAIL"])
def test_member_failing_the_first_check_is_replaced_at_once(daemon, verdict, limited):
    """Первый состав балансировщика берётся из подписки наугад. Участник, у которого
    собственная проба шлюза показала «заморозку» или отказ в соединении, меняется на
    проверенный запасной сразу — без ожидания rotate_after_min (15 минут) и раньше,
    чем ядро само объявит его мёртвым."""
    if not limited:
        daemon.source.quotas = {}  # подписка о лимите не сообщает — безлимитная
    bad, _other = _fail_first_member(daemon, verdict)
    assert daemon.tick() is State.HEALTHY  # по ядру сведений ещё нет
    (victim,) = bad
    # Первый шаг: участники проверены раньше запасных, замена поставлена в очередь.
    assert daemon.scanned[:2] == [victim, daemon.scanned[1]] and len(daemon.scanned) == 5
    assert len(daemon.applied) == 1 and daemon.bad_members[victim] == verdict
    assert not any(event.startswith("rotation:") for event in daemon.events())
    _finish_queued_rotation(daemon)
    assert len(daemon.applied) == 2
    assert daemon.applied[1][1] is False  # через API, не срочно
    members = daemon.tags("proxy")
    assert victim not in members and len(members) == 2
    assert victim.replace("proxy-", "spare-") in daemon.tags("spare")
    rotation = [event for event in daemon.events() if event.startswith("rotation:")]
    assert len(rotation) == 1 and f"не прошли первую проверку: {victim} — {verdict}" in rotation[0]

    # Дальше — тишина: замена уже прошла скан, заново никого не проверяют и не меняют.
    # Кроме одного: у подписки с лимитом запасные проверяются дешёвым запросом, а он
    # «заморозку» не ловит — новый участник один раз проходит первую проверку probe.url.
    replacement = next(tag for tag in members if tag not in daemon.scanned[:2])
    daemon.scanned.clear()
    daemon.applied.clear()
    daemon.set_alive()
    for _ in range(3):
        assert daemon.tick() is State.HEALTHY
    assert daemon.scanned == ([replacement] if limited else []) and daemon.applied == []
    # Выбывший стал запасным со своим вердиктом — обратно его не возьмут.
    spares = {spare["tag"]: spare["verdict"] for spare in daemon.status()["spares"]}
    assert spares[victim.replace("proxy-", "spare-")] == verdict


@pytest.mark.parametrize("outcome", ["rejected", "rollback"])
def test_failed_rotation_keeps_first_failure_until_apply_succeeds(daemon, outcome):
    bad, _other = _fail_first_member(daemon)
    daemon.tick()
    (victim,) = bad

    daemon.apply_mode = outcome
    _finish_queued_rotation(daemon)
    assert victim in daemon.tags("proxy") and daemon.bad_members[victim] == "FROZEN"
    assert not any(event.startswith("rotation:") for event in daemon.events())
    assert daemon._selection is None

    daemon.apply_mode = "api"
    if outcome == "rollback":
        # После отката новый запрос возникает на первом следующем шаге.
        daemon.refresh_wait = None
        daemon.tick()
    else:
        _finish_queued_rotation(daemon)
    assert victim not in daemon.tags("proxy") and victim not in daemon.bad_members
    assert len([event for event in daemon.events() if event.startswith("rotation:")]) == 1


def test_first_check_waits_for_a_spare_that_passed_the_scan(daemon):
    """Менять не на кого — участник остаётся; появился проверенный запасной — меняется."""
    bad, other = _fail_first_member(daemon)
    other["spares"] = "FROZEN"  # все запасные «заморожены»
    daemon.tick()
    (victim,) = bad
    assert len(daemon.applied) == 1 and victim in daemon.tags("proxy")
    daemon.set_alive(**{victim.replace("-", "_"): False})  # ядро тоже видит, что он мёртв
    assert daemon.tick() is State.DEGRADED and len(daemon.applied) == 1
    other["spares"] = "OK"
    daemon.t += 61  # внеочередной скан — не чаще раза в минуту
    daemon.tick()  # заказан скан запасных
    daemon.refresh_wait = None  # Дожидаемся применения замены после скана.
    daemon.tick()  # скан и замена
    assert victim not in daemon.tags("proxy")


def test_first_check_is_forgotten_when_the_core_reports_the_member_alive(daemon):
    """Сбой первой проверки оказался разовым: ядро считает участника живым."""
    bad, other = _fail_first_member(daemon, "CONNECT_FAIL")
    other["spares"] = "FROZEN"  # менять не на кого
    daemon.tick()
    (victim,) = bad
    assert daemon.bad_members == {victim: "CONNECT_FAIL"}
    daemon.set_alive()
    daemon.tick()
    assert daemon.bad_members == {} and victim in daemon.tags("proxy")


def test_timeout_at_the_first_check_goes_the_usual_way(daemon):
    """Таймаут бывает разовым: такой участник сразу не меняется — за ним следит ядро."""
    bad, _other = _fail_first_member(daemon, "TIMEOUT")
    daemon.tick()
    (victim,) = bad
    assert daemon.bad_members == {} and victim in daemon.tags("proxy")
    assert len(daemon.applied) == 1


def test_reloaded_settings_keep_the_first_check_results(daemon):
    """Настройки перечитаны (новый демон на тех же серверах): участников заново не
    проверяют."""
    _started(daemon)
    successor = Harness(daemon.cfg, daemon.paths)
    try:
        successor.adopt(daemon)
        assert successor.vetted == daemon.vetted and len(successor.vetted) == 2
        successor.set_alive()
        successor.tick()
        assert not [tag for tag in successor.scanned if tag.startswith("proxy-")]
    finally:
        successor.store.close()


def test_reloaded_settings_keep_the_watchdog_state(daemon):
    """Правка настроек посреди ALL_DEAD: новый демон продолжает с того же состояния —
    статус не показывает на шаг HEALTHY, и повторного события ALL_DEAD нет."""
    _started(daemon)
    dead = {tag.replace("-", "_"): False for tag in daemon.tags("proxy")}
    daemon.set_alive(**dead)
    assert daemon.tick() is State.ALL_DEAD
    since = daemon.state_since
    successor = _second(daemon, lambda cfg: setattr(cfg.notify, "min_interval_min", 7))
    try:
        assert successor.machine.state is State.ALL_DEAD and successor.state_since == since
        assert successor.dead_since == daemon.dead_since
        successor.set_alive(**{tag.replace("-", "_"): False for tag in successor.tags("proxy")})
        assert successor.tick() is State.ALL_DEAD
        assert successor.collected == []  # внеочередное обновление уже было — не повторяется
        events = [event for event in successor.events() if event.startswith("ALL_DEAD:")]
        assert len(events) == 1 and "HEALTHY → ALL_DEAD" in events[0]
        assert successor.status()["state"] == "ALL_DEAD"
    finally:
        successor.store.close()


def test_new_probe_url_is_checked_at_once_after_reload(daemon):
    """Не отвечал probe.url, человек вписал другой: новый демон помнит предупреждение и
    на первом же шаге проверяет новый адрес — он отвечает, проверки возобновлены."""
    _started(daemon)
    daemon.e2e = False
    daemon.failures["*"] = _http_403()
    daemon.direct = "HTTP 403"
    daemon.set_alive(**{tag.replace("-", "_"): False for tag in daemon.tags("proxy")})
    assert daemon.tick() is State.PROBE_TARGET_UNREACHABLE
    successor = _second(daemon, lambda cfg: setattr(cfg.probe, "url", "https://example.org/a.woff"))
    try:
        assert successor.machine.state is State.PROBE_TARGET_UNREACHABLE
        assert successor.probe_target == daemon.probe_target and successor.next_target_check == 0
        successor.set_alive()
        assert successor.tick() is State.HEALTHY
        assert successor.probe_target == ""
        texts = successor.events()
        assert any("probe.url снова отвечает" in event for event in texts)
        assert any("PROBE_TARGET_UNREACHABLE → HEALTHY" in event for event in texts)
    finally:
        successor.store.close()


def test_panel_list_names_a_server_whose_domain_is_gone(daemon, monkeypatch):
    """Подписку сохраняют для панели до сборки, а домен уходит в карантин во время неё:
    список перезаписывается — сервер с таким доменом не значится «включённым»."""
    from xgw import fetch

    gone = (
        "vless://11111111-2222-4333-8444-5555555555a1@gone.example.net:443?"
        "type=tcp&security=none#ghost"
    )

    def resolve(name, bootstrap, mark):
        if name == "gone.example.net":
            raise fetch.NoSuchDomain(f"домен {name} не разрешается: такого имени нет (NXDOMAIN)")
        raise fetch.ResolveError(f"тесты не ходят в DNS ({name})")

    monkeypatch.setattr(engine, "resolve_domain", resolve)
    daemon.source = _inventory([*ALL_LINKS, gone])
    daemon.tick()
    listed = {item["name"]: item["skip"] for item in engine.load_inventory(daemon.paths)}
    assert listed["ghost"] == "dns"
    assert [skip for name, skip in listed.items() if name != "ghost"] == [""] * len(ALL_LINKS)


# --- 0.1.8: лимиты подписок, множители и резервный выход ---------------------------

PAID = {"upload": 0, "download": 10**9, "total": 10**12}
MIXED = [("free", "Безлимит 1"), ("free", "Безлимит 2"), ("paid", "x1 Финляндия"),
         ("paid", "x10 🛜 Германия"), ("paid", "x100 LTE")]


def _priced(layout=MIXED) -> engine.Inventory:
    """Серверы ALL_LINKS по возрастанию отпечатка: подписка и имя — из layout. «paid» —
    подписка с лимитом трафика, «free» — без него (заголовка subscription-userinfo нет)."""
    raws, _, _ = parse_links_text("\n".join(ALL_LINKS), "main")
    nodes = sorted((raw_to_node(raw, "main") for raw in raws), key=lambda node: node.fingerprint)
    for node, (source, name) in zip(nodes, layout, strict=True):
        node.source, node.name = source, name
    return engine.Inventory(nodes, {"paid": dict(PAID)}, True)


def _named(daemon: Harness) -> dict[str, str]:
    """Имя сервера → его тег в применённом конфиге."""
    names = {node.fingerprint: node.name for node in daemon.inventory.nodes}
    return {names[info.fingerprint]: info.tag for info in daemon.view()}


def _probe(tag: str) -> str:
    return "probe-" + tag.split("-", 1)[1]


def _fallback(daemon: Harness) -> str:
    config = engine.read_json(daemon.paths.xray_config_file)
    return config["routing"]["balancers"][0]["fallbackTag"]


def _reserve_started(daemon: Harness, layout=MIXED) -> Harness:
    """Первые шаги: конфиг собран, участники проверены, резервный выход перепроверен."""
    daemon.source = _priced(layout)
    _started(daemon)
    daemon.tick()  # перепроверка резервного выхода и кандидатов — дешёвым запросом
    daemon.applied.clear()
    daemon.scanned.clear()
    daemon.next_refresh = daemon.t + 3600
    return daemon


def test_reserve_that_stops_answering_is_replaced_by_the_next_cheapest(daemon):
    daemon.refresh_wait = None  # Проверяем выбор выхода после применения сборки.
    daemon.source = _priced()
    daemon.tick()
    named = _named(daemon)
    x1, x10, x100 = (named[name] for name in ("x1 Финляндия", "x10 🛜 Германия", "x100 LTE"))
    daemon.verdicts[_probe(x1)] = "CONNECT_FAIL"
    daemon.set_alive()
    daemon.applied.clear()
    daemon.tick()  # перепроверка: x1 не ответил — резервным становится x10
    assert _fallback(daemon) == x10.replace("proxy-", "spare-")
    assert len(daemon.applied) == 1 and daemon.applied[0][1] is False  # через API, не срочно
    assert any("резервный сервер — «x10 🛜 Германия» (x10)" in event for event in daemon.events())
    # Безлимитные мертвы, и через резервный трафик не идёт: ALL_DEAD — сразу перепроверка
    # всех кандидатов, x10 тоже не отвечает — резервным становится x100, срочно.
    daemon.next_refresh = daemon.t + 3600
    daemon.verdicts[_probe(x10)] = "TIMEOUT"
    daemon.applied.clear()
    daemon.e2e = False
    daemon.set_alive(**{tag.replace("-", "_"): False for tag in daemon.tags("proxy")})
    assert daemon.tick() is State.ALL_DEAD
    daemon.t += 20
    daemon.tick()
    assert _fallback(daemon) == x100.replace("proxy-", "spare-")
    assert daemon.applied[-1][1] is True
    assert any("резервный сервер — «x100 LTE» (x100)" in event for event in daemon.events())
    names = {node.fingerprint: node.name for node in daemon.inventory.nodes}
    # Лимитированных в балансировщик не взяли: участники — по-прежнему безлимитные.
    assert all(names[_fingerprint(daemon, tag)].startswith("Безлимит")
               for tag in daemon.tags("proxy"))
    # Через x100 трафик пошёл — RESERVE.
    daemon.e2e = True
    daemon.t += 20
    assert daemon.tick() is State.RESERVE
    # Ни один кандидат не отвечает — об этом одно событие, резервный остаётся прежним.
    daemon.verdicts[_probe(x100)] = "CONNECT_FAIL"
    daemon.e2e = False
    for _ in range(4):
        daemon.t += 20
        daemon.tick()
    daemon.t += 301
    daemon.tick()
    daemon.tick()
    notes = [event for event in daemon.events() if "резервного сервера нет" in event]
    assert len(notes) == 1 and _fallback(daemon) == x100.replace("proxy-", "spare-")


def test_dead_probe_url_is_found_while_the_reserve_carries_the_traffic(daemon):
    """probe.url перестал отвечать: ядро считает мёртвыми всех безлимитных, и трафик
    уходит на резервный — сквозная проверка (коротким запросом) при этом проходит. Демон
    всё равно опрашивает участников и, узнав, что не отвечает сам адрес пробы, переводит
    ядро на запасной адрес: трафик возвращается на безлимитные."""
    daemon.refresh_wait = None  # Проверяем применённый адрес пробы, а не время сборки.
    _reserve_started(daemon)
    daemon.failures["*"] = _http_403()
    daemon.direct = "HTTP 403"
    members = daemon.tags("proxy")
    daemon.set_alive(**{tag.replace("-", "_"): False for tag in members})
    assert daemon.tick() is State.PROBE_TARGET_UNREACHABLE
    # Опрошены только участники: лимитированных запасных пробовать probe.url дорого.
    assert sorted(daemon.scanned) == sorted(members)
    probes = daemon.applied[-1][0]["burstObservatory"]["pingConfig"]["destination"]
    assert probes == daemon.cfg.probe.trace_url and daemon.tags("proxy") == members


def test_member_based_base_ping_ignores_the_reserve(daemon, monkeypatch):
    """Базовый запрос «носят ли серверы трафик» идёт через probe-inbound участников, а не
    через http-in: тот при мёртвых участниках понёс бы его через резервный."""
    from xgw.watch import checks

    _reserve_started(daemon)
    seen: list[int] = []

    def get(host, port, url, **kwargs):
        seen.append(port)
        return checks.DownloadResult(ok=False)

    monkeypatch.setattr(checks, "http_get_via_proxy", get)
    members = [info for info in daemon.view() if info.role == "proxy"]
    assert Daemon._base_ping(daemon, members, "pass") is False
    assert seen == [info.probe_port for info in members]
    assert daemon.cfg.xray.http_port not in seen


# --- уведомления: только когда нужно действие человека ------------------------------


def _with_sink(tmp_path, monkeypatch) -> tuple[Harness, list[tuple[str, str]]]:
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    cfg.notify.min_interval_min = 0  # придержка по типу не мешает считать уведомления
    sent: list[tuple[str, str]] = []
    return Harness(cfg, paths, sinks=[lambda kind, text: sent.append((kind, text))]), sent


def test_servers_the_gateway_fixes_itself_are_not_notified(tmp_path, monkeypatch):
    """«Часть серверов недоступна», замена сервера, смена уровня — шлюз справляется сам:
    это события в журнале, без уведомления. «Все серверы недоступны» — уведомление."""
    daemon, sent = _with_sink(tmp_path, monkeypatch)
    try:
        daemon.cfg.filters.rotate_after_min = 0
        _started(daemon)
        victim = daemon.tags("proxy")[0]
        daemon.set_alive(**{victim.replace("-", "_"): False})
        assert daemon.tick() is State.DEGRADED
        daemon.tick()
        events = daemon.events()
        assert any(event.startswith("DEGRADED:") for event in events)
        assert any(event.startswith("rotation:") for event in events)
        assert sent == []
        daemon.set_alive(**{tag.replace("-", "_"): False for tag in daemon.tags("proxy")})
        daemon.next_refresh = daemon.t + 3600
        assert daemon.tick() is State.ALL_DEAD
        assert [kind for kind, _text in sent] == ["ALL_DEAD"]
    finally:
        daemon.store.close()


def test_subscription_failure_is_notified_only_when_it_lasts(tmp_path, monkeypatch):
    daemon, sent = _with_sink(tmp_path, monkeypatch)
    try:
        _started(daemon)
        daemon.refresh_wait = None
        daemon.source = _inventory(complete=False)
        for _ in range(3):
            daemon.next_refresh = 0.0
            daemon.t += 600
            daemon.tick()
        assert sent == []  # 20 минут без подписки — ещё не повод
        assert any("подписки получить не удалось" in event for event in daemon.events())
        for _ in range(5):
            daemon.next_refresh = 0.0
            daemon.t += 600
            daemon.tick()
        texts = [text for kind, text in sent if kind == "subscription"]
        assert len(texts) == 1 and "не обновляются уже 1 ч" in texts[0]
        # Подписка снова получена — следующий долгий сбой уведомит заново.
        daemon.source = _inventory()
        daemon.next_refresh = 0.0
        daemon.tick()
        assert daemon._sub_failing_since is None and not daemon._sub_alerted
    finally:
        daemon.store.close()


def test_xray_version_follows_binary_replacement(daemon, tmp_path, monkeypatch):
    """`xgw update-xray` подменяет бинарник (os.replace) и перезапускает только xgw-xray:
    статус показывает новую версию без перезапуска демона, а `xray version` не
    запускается на каждом шаге (замечание D1 отчёта 0.1.9)."""
    calls: list[str] = []

    def installed_version(path):
        calls.append(str(path))
        text = Path(path).read_text(encoding="utf-8").strip()
        return tuple(int(part) for part in text.split(".")) if text else None

    monkeypatch.setattr("xgw.daemon.binary.installed_version", installed_version)
    xray = tmp_path / "xray"
    xray.write_text("26.3.27", encoding="utf-8")
    daemon.xray_bin = xray
    _started(daemon)
    assert daemon.status()["xray"]["version"] == "26.3.27"
    daemon.tick()
    daemon.tick()
    assert len(calls) == 1
    fresh = tmp_path / "xray.new"
    fresh.write_text("26.10.10", encoding="utf-8")
    fresh.replace(xray)
    daemon.tick()
    assert daemon.status()["xray"]["version"] == "26.10.10"
    assert len(calls) == 2
    # Версию узнать не удалось — спрашиваем снова на следующем шаге, а не запоминаем пустую.
    broken = tmp_path / "xray.broken"
    broken.write_text("", encoding="utf-8")
    broken.replace(xray)
    daemon.tick()
    assert daemon.status()["xray"]["version"] == ""
    after_failure = len(calls)
    assert after_failure > 2
    daemon.tick()
    assert daemon.status()["xray"]["version"] == ""
    after_retry = len(calls)
    assert after_retry > after_failure
    xray.unlink()
    daemon.tick()
    assert daemon.status()["xray"]["version"] == ""
    assert len(calls) == after_retry


# --- 0.1.10: ручной выбор сервера, как в клиентах VPN --------------------------------


def _choose(daemon: Harness, tag: str, until: float | None = None) -> None:
    daemon.store.set_meta("pin", json.dumps(
        {"tag": tag, "name": f"сервер {tag}", "until": until, "since": daemon.t, "down": None}
    ))


def test_a_spare_can_be_chosen_and_the_choice_follows_the_server(daemon):
    """Выбрать можно и запасной: ядро закрепляется на нём, хотя его нет в selector
    балансировщика. Бессрочный выбор не снимается сам; тег в записи сверяется по серверу —
    закрепление на тег, которого нет, остановило бы весь трафик."""
    _started(daemon)
    spare = daemon.tags("spare")[0]
    _choose(daemon, "proxy-" + spare.split("-", 1)[1])  # роль в записи устарела
    daemon.tick()
    assert daemon.api.state.override == spare
    assert json.loads(daemon.store.get_meta("pin"))["tag"] == spare
    assert daemon.status()["pin"]["tag"] == spare and daemon.status()["pin"]["until"] is None
    daemon.t += 10 * 86400
    daemon.api.state = BalancerInfo(override=None, selects=())  # Xray перезапустился
    daemon.tick()
    assert daemon.api.state.override == spare and daemon.store.get_meta("pin")


def test_chosen_server_that_stops_answering_hands_over_to_auto_and_comes_back(
    tmp_path, monkeypatch
):
    """Выбранный запасной не пропускает трафик (сквозная проверка идёт через него) —
    закрепление снимается, трафик ведёт автовыбор; раз в PIN_RECHECK его проверяет
    собственная проба, и когда он ответил, трафик снова через него. И то и другое —
    уведомления: выбор делал человек. В ALL_DEAD шлюз не уходит."""
    daemon, sent = _with_sink(tmp_path, monkeypatch)
    try:
        daemon.cfg.speed.sticky = False
        _started(daemon)
        spare = daemon.tags("spare")[0]
        _choose(daemon, spare)
        daemon.tick()
        assert daemon.api.state.override == spare
        daemon.e2e = False
        daemon.verdicts[_probe(spare)] = "CONNECT_FAIL"
        states = []
        for _ in range(2):
            daemon.t += 20
            states.append(daemon.tick())
        assert State.ALL_DEAD not in states
        pin = json.loads(daemon.store.get_meta("pin"))
        assert pin["down"] and daemon.api.state.override is None
        assert [kind for kind, _text in sent] == ["pin"] and "не отвечает" in sent[0][1]
        daemon.e2e = True  # автовыбор носит трафик
        daemon.scanned.clear()
        for _ in range(8):  # 160 с: проба раз в PIN_RECHECK, сервер всё ещё молчит
            daemon.t += 20
            assert daemon.tick() is State.HEALTHY
        assert daemon.scanned.count(spare) >= 1  # Harness пишет теги серверов
        assert daemon.api.state.override is None and len(sent) == 1
        daemon.verdicts.clear()
        for _ in range(8):
            daemon.t += 20
            daemon.tick()
        assert daemon.api.state.override == spare
        assert not json.loads(daemon.store.get_meta("pin"))["down"]
        assert [kind for kind, _text in sent] == ["pin", "pin"] and "снова отвечает" in sent[1][1]
    finally:
        daemon.store.close()


def test_chosen_member_that_the_core_sees_dead_hands_over_at_once(daemon):
    """Выбранного участника пробует ядро: умер — автовыбор сразу, ожил — снова он."""
    _started(daemon)
    member = daemon.tags("proxy")[0]
    _choose(daemon, member)
    daemon.tick()
    assert daemon.api.state.override == member
    daemon.set_alive(**{member.replace("-", "_"): False})
    daemon.tick()
    assert daemon.api.state.override is None
    assert json.loads(daemon.store.get_meta("pin"))["down"]
    assert daemon.status()["pin"]["down"]  # статус и панель знают: трафик на автовыборе
    daemon.set_alive()
    daemon.tick()
    assert daemon.api.state.override == member
    assert not json.loads(daemon.store.get_meta("pin"))["down"]


# --- события и жизненный цикл перехвата (Ф2) -------------------------------------------


def test_rules_event_restores_rules_right_away(guarded):
    """Чужой flush (событие nft monitor): правила сверяются сразу, посреди паузы — без
    сквозной пробы и прочего шага, а пауза не прерывается."""
    daemon, capture = guarded
    checks = daemon.e2e_checks
    capture.calls.clear()
    capture.is_loaded = False
    daemon.poke.clear()
    daemon.wake("rules")
    began = time.monotonic()
    daemon._sleep(threading.Event(), lambda: False, 0.6)
    assert time.monotonic() - began >= 0.55
    assert capture.actions() == ["up"] and daemon.e2e_checks == checks
    assert any("загружены заново" in event for event in daemon.events())
    # status.json — сразу с итогом: панель и `xgw status` не ждут очередного шага.
    assert any("загружены заново" in row["detail"] for row in daemon.status()["events"])


def test_net_event_starts_the_step_early_but_not_too_often(daemon, monkeypatch):
    _started(daemon)
    stop = threading.Event()
    now = [100.0]

    def advance(seconds):
        now[0] += seconds
        return False

    monkeypatch.setattr(time, "monotonic", lambda: now[0])
    monkeypatch.setattr(stop, "wait", advance)
    daemon.poke.clear()
    daemon.wake("net")
    daemon._sleep(stop, lambda: False, 30)
    assert now[0] == 100.0
    daemon.tick()
    daemon.poke.clear()
    now[0] += 0.25
    daemon.wake("net")  # следующее — не раньше NET_WAKE_PAUSE после шага по событию
    daemon._sleep(stop, lambda: False, 30)
    assert now[0] == 102.0


def test_wake_after_resume_reloads_rules_and_scans(guarded):
    """Пробуждение после сна: правила и маршруты загружаются заново, запасные
    проверяются сразу, а опрос подписки, срок которого прошёл во сне, — на этом же шаге
    (монотонные часы во сне стоят)."""
    daemon, capture = guarded
    capture.calls.clear()
    daemon.scanned.clear()
    daemon.collected.clear()
    slept = 3 * 3600
    daemon.wall = lambda: daemon.t + slept
    daemon.poke.clear()
    daemon.wake("sleep")
    began = time.monotonic()
    daemon._sleep(threading.Event(), lambda: False, 30)
    assert time.monotonic() - began < 1.0
    daemon.tick()
    assert "up" in capture.actions()
    assert daemon.scanned  # запасные — без ожидания scan_spares_minutes
    assert daemon.collected == [True]  # подписка — через Xray, как в обычный срок


def test_watchdog_wake_progress_keeps_first_arrival_and_batch(daemon, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(time, "monotonic", lambda: now[0])
    daemon.wake("net")
    now[0] = 101.0
    daemon.wake("net")
    daemon.wake("private input")
    now[0] = 102.0
    daemon.wake("sleep")
    now[0] = 105.0
    assert daemon._on_wake(120) == 105.0
    daemon._loop_progress("tick", started=105.0)
    progress = daemon.paths.run / "watchdog-step.json"
    record = json.loads(progress.read_bytes())
    assert record["wake"] == {
        "sequence": 1, "received": {"net": 100.0, "sleep": 102.0}, "handling_at": 105.0,
    }
    assert not daemon.paths.status_file.exists()

    daemon.wake("net")
    daemon._on_wake(120)
    daemon._loop_progress("tick", started=105.0)
    second = json.loads(progress.read_bytes())
    assert record["generation"] == second["generation"]
    assert second["wake"]["sequence"] == 2
    assert second["wake"]["received"] == {"net": 105.0}


def test_watchdog_reports_tick_overlap_and_separate_rules_check(daemon, monkeypatch):
    now = [101.0]
    monkeypatch.setattr(time, "monotonic", lambda: now[0])

    def guard():
        now[0] += 1.5

    monkeypatch.setattr(daemon, "_guard_now", guard)
    daemon.wake("net")
    now[0] = 106.0
    daemon.wake("rules")
    daemon._last_step = {"sequence": 2, "started": 100.0, "completed_at": 108.0, "parts_s": {}}
    now[0] = 110.0
    assert daemon._on_wake(120) == 111.5
    daemon._loop_progress("tick", started=111.5)
    record = json.loads((daemon.paths.run / "watchdog-step.json").read_bytes())
    assert record["wake"] == {
        "sequence": 1, "received": {"net": 101.0, "rules": 106.0}, "handling_at": 110.0,
        "last_step_overlap_s": {"net": 7.0, "rules": 2.0}, "rules_check_s": 1.5,
    }


def test_late_probe_under_load_is_not_a_failure(daemon):
    """Канал забит: проба не успела, а через выбранный сервер за 10 с прошло 5 МБ —
    провал не засчитывается, счётчик не растёт."""
    _started(daemon)
    tag = daemon.tags("proxy")[0]
    daemon.api.state = BalancerInfo(override=None, selects=(tag,))
    daemon.downlinks[tag] = 10_000_000

    def late():
        daemon.e2e_checks += 1
        daemon.t += 10  # проба ждала ответа 10 с…
        daemon.downlinks[tag] += 5_000_000  # …а трафик LAN через сервер шёл
        return False

    daemon._check_e2e = late
    for _ in range(4):
        assert daemon.tick() is State.HEALTHY
        daemon.t += 20
    assert daemon.e2e_streak == 0 and daemon.e2e_checks == 5


def test_late_probe_without_traffic_still_counts(daemon):
    _started(daemon)
    tag = daemon.tags("proxy")[0]
    daemon.api.state = BalancerInfo(override=None, selects=(tag,))
    daemon.downlinks[tag] = 10_000_000

    def late():
        daemon.t += 10
        daemon.downlinks[tag] += 100_000  # меньше busy_bytes за окно
        return False

    daemon._check_e2e = late
    for _ in range(3):
        daemon.tick()
        daemon.t += 20
    assert daemon.e2e_streak == 3 and daemon.machine.state is State.ALL_DEAD


@pytest.mark.parametrize("stopping", [False, True])
def test_daemon_closes_fresh_traffic_channel_on_exit(daemon, monkeypatch, stopping):
    reader = Mock()
    monkeypatch.setattr(daemon, "_fresh_traffic", reader)
    stop = threading.Event()
    if stopping:
        stop.set()
    daemon.run(stop, changed=lambda: not stopping)
    reader.close.assert_called_once_with()


def test_fresh_traffic_reader_does_not_replace_observatory(daemon, monkeypatch):
    tag = "proxy-a"
    counters = {"stats": {"outbound": {tag: {"uplink": 2, "downlink": 9}}}}
    health = {"observatory": {tag: {"alive": True, "delay": 10}}}
    reader = Mock()
    reader.read.return_value = counters
    http = Mock(return_value=health)
    monkeypatch.setattr(daemon, "_fresh_traffic", reader)
    monkeypatch.setattr(metrics, "fetch_applied", http)
    assert Daemon._downlink_now(daemon, tag) == 9
    assert Daemon._traffic_now(daemon, tag) == 11
    assert Daemon._read_observatory(daemon) == {tag: {"alive": True, "delay": 0.01}}
    assert reader.read.call_count == 2
    http.assert_called_once_with(daemon.paths)


def test_missing_metrics_do_not_supply_a_fresh_traffic_sample(daemon, monkeypatch):
    _started(daemon)
    tag = daemon.tags("proxy")[0]
    member = SimpleNamespace(tag=tag)
    daemon.api.state = BalancerInfo(override=None, selects=(tag,))
    daemon.downlinks[tag] = 10_000_000
    daemon._signals([member], daemon.t)
    assert daemon._downlinks[tag] == (daemon.t, 10_000_000)

    read_downlink = Mock(return_value=20_000_000)
    monkeypatch.setattr(daemon, "_downlink_now", read_downlink)
    daemon.t += 20
    daemon.observatory = None
    daemon.e2e = False
    signals, _ = daemon._signals([member], daemon.t)

    assert signals.xray_ok and signals.unknown_members == 1
    assert not signals.e2e_ok and signals.e2e_fail_streak == 1
    assert daemon._metrics == {} and daemon._downlinks == {}
    assert daemon._traffic is None and not daemon._busy
    read_downlink.assert_not_called()

    daemon.t += 20
    daemon.set_alive()
    daemon.downlinks[tag] = 30_000_000
    daemon.e2e = True
    signals, _ = daemon._signals([member], daemon.t)
    assert signals.alive_members == 1 and signals.e2e_fail_streak == 0
    assert daemon._downlinks[tag] == (daemon.t, 30_000_000)
    assert not daemon._busy


def test_dead_member_carrying_traffic_is_not_counted_dead(daemon):
    """Ядро сочло выбранного участника мёртвым (его проба опоздала в очереди), а через
    него с прошлого шага идёт трафик: он жив, DEGRADED не ставится."""
    _started(daemon)
    tag = daemon.tags("proxy")[0]
    daemon.api.state = BalancerInfo(override=None, selects=(tag,))
    daemon.downlinks[tag] = 1_000_000
    daemon.tick()
    daemon.t += 20
    daemon.downlinks[tag] += 20_000_000
    daemon.set_alive(**{tag.replace("-", "_"): False})
    assert daemon.tick() is State.HEALTHY
    assert tag not in daemon.dead_since
    daemon.t += 20  # трафик кончился — мёртв как мёртв
    assert daemon.tick() is State.DEGRADED


def test_lifecycle_follows_capture_and_xray(guarded):
    daemon, capture = guarded
    life = lambda: daemon.status()["capture"]["lifecycle"]  # noqa: E731
    assert life() == "connecting"  # первый шаг: ядро ещё не проверило ни одного сервера
    daemon.tick()
    assert life() == "connected"

    daemon.observatory, daemon.api.down = None, True  # Xray не отвечает: fail_mode = closed
    daemon.tick()
    written = daemon.status()["capture"]
    assert written["lifecycle"] == "blocked" and written["lifecycle_reason"] == "Xray не отвечает"
    assert any(
        event.startswith("lifecycle: перехват: работает → заблокирован")
        for event in daemon.events()
    )

    daemon.api.down = False
    daemon.observatory = {}  # Xray перезапущен и ещё не проверил ни одного сервера
    daemon.tick()
    assert life() == "connecting"
    daemon.set_alive()
    daemon.tick()
    assert life() == "connected"

    capture.problem, capture.blocked = "в применённом конфиге Xray нет inbound tproxy-in", True
    daemon.tick()
    written = daemon.status()["capture"]
    assert written["lifecycle"] == "blocked" and "tproxy-in" in written["lifecycle_reason"]
    capture.problem = ""
    capture.state = "off"  # xgw disable
    daemon.tick()
    assert life() == "off"
    kinds = [event.split(":")[0] for event in daemon.events()]
    # В журнал событий — только когда трафик перестаёт или снова начинает идти через VPN:
    # «подключается → работает» после перезапуска Xray туда не пишется.
    assert not any("подключается → работает" in event for event in daemon.events())
    assert kinds.count("lifecycle") == 4


def test_members_dead_during_the_outage_are_unknown_right_after_wan_returns(daemon):
    """Шаг по событию сети идёт сразу, как WAN вернулся, а ядро ещё помнит пробы, которые
    не прошли без связи: исправные серверы не меняются, отсчёт смерти начинается заново."""
    _started(daemon)
    daemon.cfg.filters.rotate_after_min = 0
    tag = daemon.tags("proxy")[0]
    daemon.provider = False
    daemon.set_alive(**{tag.replace("-", "_"): False})
    assert daemon.tick() is State.WAN_DOWN
    daemon.t += 600
    daemon.provider = True  # WAN вернулся, ядро ещё не повторило пробу
    assert daemon.tick() is State.HEALTHY
    assert daemon.applied == [] and tag not in daemon.dead_since
    daemon.t += 20
    assert daemon.tick() is State.DEGRADED  # мёртв и после возврата — уже по-настоящему


def test_dead_device_server_sends_the_device_through_the_main_one(daemon):
    """0.2.0, п. 2.2: свой сервер устройства — запасной — проверяется дешёвым запросом раз в
    DEVICE_CHECK. Две неудачи подряд — правило устройства убирается (идёт основной), адрес — в
    devices-down.json, событие; две удачи — правило возвращается."""
    from xgw import daemon as daemon_module
    from xgw.generator import builder

    _started(daemon)
    applied = engine.read_json(daemon.paths.xray_config_file)
    spare = next(
        info for info in builder.applied_nodes(applied, daemon.inventory.nodes)
        if info.role == "spare"
    )
    second = _second(
        daemon, lambda cfg: cfg.managed.routes.update({"192.168.50.20": spare.fingerprint}))
    second.refresh_wait = None  # Сверяем маршруты после каждой сборки.
    rule = {"type": "field", "source": ["192.168.50.20"], "outboundTag": spare.tag}
    try:
        second.tick()
        assert rule in engine.read_json(second.paths.xray_config_file)["routing"]["rules"]
        second.verdicts[spare.probe_tag] = "CONNECT_FAIL"
        for _ in range(daemon_module.DEVICE_STREAK):
            second.t += daemon_module.DEVICE_CHECK
            second.tick()
        assert engine.devices_down(second.paths) == {"192.168.50.20"}
        assert rule not in engine.read_json(second.paths.xray_config_file)["routing"]["rules"]
        assert any("не отвечает: устройство идёт через основной" in event
                   for event in second.events())
        second.verdicts[spare.probe_tag] = "OK"
        for _ in range(daemon_module.DEVICE_STREAK):
            second.t += daemon_module.DEVICE_CHECK
            second.tick()
        assert engine.devices_down(second.paths) == frozenset()
        assert rule in engine.read_json(second.paths.xray_config_file)["routing"]["rules"]
    finally:
        second.store.close()


# --- 0.2.0: рейтинг вместо классов (issue #2) ---------------------------------------------


def _rated(daemon: Harness, *, high: int = 2, members: int = 3) -> list[str]:
    """Приоритет «высокий» у первых high серверов (по отпечатку); max_members = members.
    Возвращает отпечатки «высоких»."""
    nodes = sorted(node.fingerprint for node in _inventory().nodes if not node.keep_tag)
    daemon.cfg.filters.max_members = members
    daemon.cfg.managed.priority = dict.fromkeys(nodes[:high], "high")
    return nodes[:high]


def test_dead_high_member_is_replaced_by_a_medium_spare(daemon):
    """Issue #2, критерий 1: «высоких» двое при max_members = 3 — третий участник «средний»
    (приоритет не фильтр). Мёртвого «высокого» через rotate_after_min меняет «средний»
    запасной, состояние HEALTHY, «заменить некем» нет."""
    daemon.refresh_wait = None
    high = _rated(daemon)
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    members = daemon.view()
    proxies = [info for info in members if info.role == "proxy"]
    assert len(proxies) == 3 and {info.fingerprint for info in proxies} >= set(high)
    victim = next(info.tag for info in proxies if info.fingerprint == high[0])
    daemon.set_alive(**{victim.replace("-", "_"): False})
    assert daemon.tick() is State.DEGRADED
    assert not daemon._stranded(daemon.view())
    daemon.t += daemon.cfg.filters.rotate_after_min * 60 + 1
    daemon.tick()
    assert victim not in daemon.tags("proxy") and len(daemon.tags("proxy")) == 3
    daemon.set_alive()
    assert daemon.tick() is State.HEALTHY
    assert any(event.startswith("rotation: замена участников") for event in daemon.events())


def test_no_eligible_spare_is_the_only_stranded_case(daemon):
    """«Заменить некем» — только когда ни один запасной не годен (все не прошли скан)."""
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    victim = daemon.tags("proxy")[0]
    for tag in daemon.tags("spare"):
        daemon.verdicts[_probe(tag)] = "CONNECT_FAIL"
    daemon.t += daemon.cfg.probe.scan_spares_minutes * 60 * 1.3
    daemon.set_alive(**{victim.replace("-", "_"): False})
    daemon.tick()
    assert daemon.tick() is State.DEGRADED
    assert daemon._stranded(daemon.view())
    assert daemon.status()["action"].startswith("часть серверов недоступна, а заменить")


def test_pin_does_not_stop_replacing_dead_members(daemon):
    """Issue #2, критерий 5: ручной выбор держит трафик на выбранном и не мешает заменить
    мёртвого участника."""
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    chosen, victim = daemon.tags("proxy")[:2]
    daemon.store.set_meta("pin", json.dumps({"tag": chosen, "until": None}))
    daemon.set_alive(**{victim.replace("-", "_"): False})
    daemon.tick()
    daemon.t += daemon.cfg.filters.rotate_after_min * 60 + 1
    daemon.refresh_wait = None  # Сверяем участников после применения ротации.
    daemon.tick()
    assert chosen in daemon.tags("proxy") and victim not in daemon.tags("proxy")


def test_high_spare_that_answers_again_returns_by_rating(daemon):
    """Перестановка по рейтингу: «высокий» запасной, снова прошедший скан OK, через
    REBALANCE_EVERY встаёт на место слабейшего «среднего» участника (не основного)."""
    from xgw import daemon as daemon_module

    nodes = sorted(node.fingerprint for node in _inventory().nodes if not node.keep_tag)
    daemon.cfg.filters.max_members = 2
    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    spare = next(info for info in daemon.view() if info.role == "spare")
    assert spare.fingerprint in nodes
    daemon.cfg.managed.priority = {spare.fingerprint: "high"}
    daemon.t += daemon_module.REBALANCE_EVERY + 1
    daemon.refresh_wait = None  # Сверяем участников после применения перестановки.
    daemon.tick()
    members = {info.fingerprint for info in daemon.view() if info.role == "proxy"}
    assert spare.fingerprint in members
    assert any("рейтинг" in event and event.startswith("rotation: в работу")
               for event in daemon.events())


@pytest.mark.parametrize(("state", "grace_offset", "expected"), [
    (State.DEGRADED, 0, 7), (State.ALL_DEAD, 0, 0),
    (State.RESERVE, -1, None), (State.RESERVE, 0, 0),
])
def test_no_plan_context_planner_delay_by_state(daemon, monkeypatch, state, grace_offset, expected):
    from xgw import daemon as daemon_module

    _started(daemon)
    daemon.cfg.filters.rotate_after_min = 7
    daemon.state_since = daemon.wall() - (daemon_module.RESERVE_GRACE + grace_offset)
    daemon.next_rescan = daemon.t + 3600
    for tag in daemon.tags("proxy"):
        daemon.dead_since[tag] = daemon.wall() - 10
    delays = []

    def capture(alive, dead_since, verdicts, seconds, members, pairs, cfg, now, **options):
        delays.append(cfg.filters.rotate_after_min)
        return None

    monkeypatch.setattr(daemon_module, "plan_rotation", capture)
    assert not daemon._rotate(daemon.view(), {}, state, daemon.t)
    assert delays == ([] if expected is None else [expected])
    assert daemon._rotation_decision == ("reserve_grace" if expected is None else "no_plan")
    assert daemon.cfg.filters.rotate_after_min == 7


def test_brief_reserve_does_not_bring_in_new_members(daemon):
    """RESERVE короче RESERVE_GRACE — участников не меняют: ядро само вернёт им трафик."""
    from xgw import daemon as daemon_module

    _started(daemon)
    daemon.next_refresh = daemon.t + 3600
    daemon.state_since = daemon.wall()
    assert not daemon._rotate(daemon.view(), {}, State.RESERVE, daemon.t)
    assert daemon_module.RESERVE_GRACE > 0


def test_scans_are_stretched_to_fit_the_daily_limit():
    """ДОП-4: пробы ядра и дешёвые проверки — первыми в probe.max_daily_probe_mb, скан
    запасных — в остатке: не помещается в scan_spares_minutes — реже, и итог в лимите."""
    from xgw.watch import status

    cfg = Config()
    cfg.probe.max_daily_probe_mb = 1024
    size = 57_620
    checks = status.checks_bytes(1, 5)
    relaxed = status.scan_minutes(cfg, 5, 2, 0, size, checks)
    assert relaxed == cfg.probe.scan_spares_minutes
    minutes = status.scan_minutes(cfg, 5, 300, 10, size, checks)
    assert minutes > cfg.probe.scan_spares_minutes
    budget = status.probe_budget(cfg, 5, 300, size, cheap=10, checks=checks)
    assert budget.scan_minutes == minutes and budget.total <= 1024 * status.MB
    cfg.probe.max_daily_probe_mb = 100  # одни пробы ядра больше лимита
    assert status.scan_minutes(cfg, 5, 300, 10, size, checks) == status.MAX_SCAN_MINUTES


# --- сборка конфига в фоне: только изменённый путь, без живой сети -----------------


def _blocked_build(daemon):
    daemon._build_applied = False
    gate = threading.Event()
    entered = threading.Event()
    original = daemon._assemble
    calls = []

    def assemble(*args, **kwargs):
        calls.append(threading.get_ident())
        entered.set()
        assert gate.wait(5)
        return original(*args, **kwargs)

    daemon._assemble = assemble
    return gate, entered, calls


def test_fetch_can_start_again_after_thread_failure(daemon, monkeypatch):
    _started(daemon)
    now = daemon.clock()
    with monkeypatch.context() as patch:
        patch.setattr(threading.Thread, "start", Mock(side_effect=RuntimeError("thread")))
        with pytest.raises(RuntimeError, match="thread"):
            daemon._start_fetch(now, False)
    assert daemon._fetch is None and daemon.next_refresh > now
    job = daemon._start_fetch(now, False)
    assert job.done.wait(5) and job.error is None
    assert daemon.collected == [False]


def test_build_keeps_request_after_thread_failure(daemon, monkeypatch):
    _started(daemon)
    daemon._build_applied = False
    before = daemon._build_count
    with monkeypatch.context() as patch:
        patch.setattr(threading.Thread, "start", Mock(side_effect=RuntimeError("thread")))
        with pytest.raises(RuntimeError, match="thread"):
            daemon._rebuild(None, urgent=True, reason="retry")
    assert daemon._build is None and daemon._build_count == before
    request = daemon._build_next
    assert request is not None and request.urgent
    assert not daemon._finish_build()
    job = daemon._build
    assert job is not None and job.request is request and job.done.wait(5)
    assert job.error is None and daemon._build_count == before + 1
    daemon._finish_build()
    assert daemon._build is None and daemon._build_next is None


def test_background_build_keeps_status_and_applies_in_main(daemon):
    _started(daemon)
    gate, entered, calls = _blocked_build(daemon)
    before = engine.read_json(daemon.paths.xray_config_file)
    main = threading.get_ident()
    applied_in = []
    original = daemon._apply
    daemon._apply = lambda *a, **kw: applied_in.append(threading.get_ident()) or original(*a, **kw)
    callbacks = []
    try:
        started = time.monotonic()
        assert not daemon._rebuild(
            None, urgent=False, reason="test",
            complete={"test": lambda changed: callbacks.append(threading.get_ident())},
        )
        assert entered.wait(1) and time.monotonic() - started < 1
        job = daemon._build
        for _ in range(2):
            daemon.tick()
            assert daemon.status()["assembly"]["state"] == "building"
            assert engine.read_json(daemon.paths.xray_config_file) == before
        assert calls != [main] and not applied_in and not callbacks
        gate.set()
        assert job.done.wait(5)
        daemon.tick()
        assert applied_in == callbacks == [main]
        assert daemon.status()["assembly"]["state"] == "idle"
        assert daemon.status()["assembly"]["outcome"] == "unchanged"
        assert daemon.status()["assembly"]["builds"] == 2  # первый запуск и фоновая сборка
    finally:
        gate.set()
        if daemon._build:
            daemon._build.done.wait(5)


@pytest.mark.parametrize("bridge_ok", [True, False])
def test_pending_singbox_resume_uses_a_busy_watchdog_build(daemon, monkeypatch, bridge_ok):
    from types import SimpleNamespace

    from xgw.apply import singbox_generation as generations
    from xgw.apply import singbox_process as processes

    d = _started(daemon)
    sb_config = {"inbounds": []}
    atomic_write_json(d.paths.singbox_config_file, sb_config)
    processes.write(d.paths, {"active": "legacy", "pending": None, "draining": None,
                              "resume_managed": True})
    monkeypatch.setattr(d.singbox, "alive", lambda: True)
    original_assemble = d._assemble

    def assemble(*args, **kwargs):
        result = original_assemble(*args, **kwargs)
        result.singbox = engine.SingboxChange(config=sb_config, reload=True)
        return result

    monkeypatch.setattr(d, "_assemble", assemble)
    gate, entered, _ = _blocked_build(d)
    callbacks = []
    prepared = []
    regular_applies = []
    original_apply = d._apply

    def apply(*args, **kwargs):
        regular_applies.append(True)
        return original_apply(*args, **kwargs)

    monkeypatch.setattr(d, "_apply", apply)

    def prepare(_core, config, applied, **kwargs):
        prepared.append(config)
        if not bridge_ok:
            raise ValueError("fixture bridge failed")
        return SimpleNamespace(config=config, old=config, xray=dict(applied), parts=(), fields=())

    def finish(*_args):
        processes.write(d.paths, {"active": "blue", "pending": None, "draining": None})
        return ApplyOutcome("api")

    monkeypatch.setattr(generations, "prepare", prepare)
    monkeypatch.setattr(generations, "finish", finish)
    try:
        d._rebuild(None, urgent=False, reason="ordinary",
                   complete={"test": callbacks.append})
        assert entered.wait(2)
        job = d._build
        d.tick()
        assert d._singbox_resume_phase == "waiting_build" and not prepared
        assert d.status()["singbox"]["generations"]["resume_phase"] == "waiting_build"
        gate.set()
        assert job.done.wait(5)
        d.tick()
        assert d._build is job and job.resume_attempt and job.done.wait(5)
        d.tick()
        assert prepared == [sb_config] and len(callbacks) == 1
        assert d._singbox_resume_at > d.t
        if bridge_ok:
            assert processes.read(d.paths)["active"] == "blue"
            assert any("Возврат к поколениям sing-box" in event for event in d.events())
        else:
            assert generations.resume_needed(d.singbox)
            assert regular_applies == [True] and not callbacks[0]
    finally:
        gate.set()
        if d._build:
            d._build.done.wait(5)


@pytest.mark.parametrize("change", ["config", "inventory", "file", "dns_refresh"])
def test_background_build_discards_stale_inputs(daemon, change):
    _started(daemon)
    gate, entered, calls = _blocked_build(daemon)
    try:
        daemon._rebuild(None, urgent=False, reason="test")
        assert entered.wait(1)
        job = daemon._build
        if change == "config":
            daemon.cfg.filters.max_members = 1
        elif change == "inventory":
            daemon.inventory.nodes.pop()
        elif change == "file":
            atomic_write_json(daemon.paths.devices_down_file, {})
        else:
            daemon.request_refresh()
        gate.set()
        assert job.done.wait(5)
        assert not daemon._finish_build()
        assert daemon._build_discarded == 1 and daemon.applied == []
        fresh = daemon._build
        assert fresh is not None and fresh is not job and fresh.done.wait(5)
        daemon._finish_build()
        assert len(calls) == 2
        assert len(daemon.tags("proxy")) == (1 if change == "config" else 2)
    finally:
        gate.set()
        if daemon._build:
            daemon._build.done.wait(5)


def test_background_build_coalesces_and_keeps_latest_request(daemon):
    _started(daemon)
    gate, entered, calls = _blocked_build(daemon)
    done = []
    try:
        daemon._rebuild(None, urgent=False, reason="test")
        assert entered.wait(1)
        first = daemon._build
        daemon._rebuild(None, urgent=False, reason="same")
        assert daemon._build is first and daemon._build_next is None
        prefer = [node.fingerprint for node in daemon.inventory.nodes[-2:]]
        daemon._rebuild(prefer, urgent=True, reason="new",
                        complete={"new": lambda changed: done.append(threading.get_ident())})
        assert daemon._build is first and first.discard and len(calls) == 1
        gate.set()
        assert first.done.wait(5)
        daemon._finish_build()
        assert daemon._build.done.wait(5)
        daemon._finish_build()
        assert len(calls) == 2 and done == [threading.get_ident()]
        assert {info.fingerprint for info in builder.applied_nodes(
            engine.read_json(daemon.paths.xray_config_file), daemon.inventory.nodes)
            if info.role == "proxy"} == set(prefer)
    finally:
        gate.set()
        if daemon._build:
            daemon._build.done.wait(5)


def test_background_build_stop_does_not_apply(daemon):
    _started(daemon)
    gate, entered, _ = _blocked_build(daemon)
    try:
        daemon._rebuild(None, urgent=False, reason="test")
        assert entered.wait(1)
        job = daemon._build
        daemon._stop.set()
        gate.set()
        assert job.done.wait(5)
        assert not daemon._finish_build() and daemon.applied == []
    finally:
        gate.set()
        daemon._stop.clear()


def test_background_build_adopt_waits_for_old_worker(daemon):
    _started(daemon)
    gate, entered, calls = _blocked_build(daemon)
    second = None
    try:
        daemon._rebuild(None, urgent=False, reason="test")
        assert entered.wait(1)
        job = daemon._build
        second = _second(daemon, lambda cfg: setattr(cfg.filters, "max_members", 1))
        assert second._build is job and job.discard
        second.tick()
        assert second._build is job and len(calls) == 1
        gate.set()
        assert job.done.wait(5)
        second.tick()
        if second._build is not None:
            assert second._build.done.wait(5)
            second.tick()
        assert second._build_discarded == 1
        assert len(second.tags("proxy")) == 1 and daemon.applied == []
    finally:
        gate.set()
        if second:
            if second._build:
                second._build.done.wait(5)
            second.store.close()


def test_background_build_error_keeps_working_config(daemon):
    _started(daemon)
    daemon._build_applied = False
    daemon.refresh_wait = None
    before = engine.read_json(daemon.paths.xray_config_file)
    def fail(*args, **kwargs):
        raise engine.EngineError("test failure")
    daemon._assemble = fail
    assert not daemon._rebuild(None, urgent=False, reason="test")
    assert daemon._build is None and daemon.applied == []
    assert engine.read_json(daemon.paths.xray_config_file) == before


def test_background_build_cli_once_waits(daemon):
    _started(daemon)
    daemon._build_applied = False
    daemon.refresh_wait = None
    completed = threading.Event()
    original = daemon._assemble
    def delayed(*args, **kwargs):
        time.sleep(0.15)
        result = original(*args, **kwargs)
        completed.set()
        return result
    daemon._assemble = delayed
    daemon._rebuild(None, urgent=False, reason="test")
    assert completed.is_set() and daemon._build is None


def test_background_build_manual_choice_cancels_old_rotation(daemon):
    _started(daemon)
    gate, entered, _ = _blocked_build(daemon)
    try:
        prefer = [node.fingerprint for node in daemon.inventory.nodes[-2:]]
        daemon._rebuild(prefer, urgent=False, reason="test")
        assert entered.wait(1)
        job = daemon._build
        daemon._save_pin({"tag": daemon.tags("proxy")[0], "until": None, "since": daemon.wall()})
        gate.set()
        assert job.done.wait(5)
        assert not daemon._finish_build() and daemon.applied == []
        assert daemon._build.request.prefer is None
        assert daemon._build.done.wait(5)
        daemon._finish_build()
        assert daemon._manual_pin()["tag"] == daemon.tags("proxy")[0]
    finally:
        gate.set()
        if daemon._build:
            daemon._build.done.wait(5)


def _scheduled_run(daemon, monkeypatch, state, durations, spread=1.0):
    import xgw.daemon as module

    now, starts, sleeps = [0.0], [], []
    stop = threading.Event()
    monkeypatch.setattr(module.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(module, "jitter", lambda seconds: seconds * spread)
    def tick():
        progress = json.loads((daemon.paths.run / "watchdog-step.json").read_text())
        previous = progress["last_step"]
        if starts:
            assert previous["sequence"] == len(starts)
            assert previous["started"] == starts[-1]
            assert previous["completed_at"] == starts[-1] + durations[len(starts) - 1]
        else:
            assert previous is None
        starts.append(now[0])
        now[0] += durations[len(starts) - 1]
        return state
    def sleep(_stop, _changed, seconds):
        sleeps.append(seconds)
        progress = json.loads((daemon.paths.run / "watchdog-step.json").read_text())
        assert progress["phase"] == "sleep"
        assert progress["step_s"] == durations[len(starts) - 1]
        assert progress["last_step"]["sequence"] == len(starts)
        now[0] += seconds
        if len(starts) == len(durations):
            stop.set()
    monkeypatch.setattr(daemon, "tick", tick)
    monkeypatch.setattr(daemon, "_sleep", sleep)
    daemon.cfg.watchdog.interval_s = 20
    _run_once(daemon, stop)
    return starts, sleeps


@pytest.mark.parametrize("state", [State.HEALTHY, State.DEGRADED])
@pytest.mark.parametrize("spread", [1.0, 1.2])
def test_watchdog_schedule_includes_step_work_in_interval(daemon, monkeypatch, state, spread):
    starts, sleeps = _scheduled_run(daemon, monkeypatch, state, [8, 8, 8], spread)
    period = 20 * spread
    assert starts == [0, period, 2 * period] and sleeps == [period - 8] * 3
    assert not daemon.paths.status_file.exists()  # запись хода не притворяется свежим статусом


def test_watchdog_schedule_overrun_does_not_add_wait_or_replay_missed_ticks(daemon, monkeypatch):
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.DEGRADED, [30, 3, 3])
    assert starts == [0, 30, 50] and sleeps == [0, 17, 17]


def test_watchdog_schedule_wan_down_keeps_pause_after_work(daemon, monkeypatch):
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.WAN_DOWN, [8, 8])
    assert starts == [0, 68] and sleeps == [60, 60]


def test_watchdog_schedule_manual_scan_keeps_pause_after_work(daemon, monkeypatch):
    from xgw.daemon import MANUAL_SCAN_PAUSE

    daemon._manual_scan = True
    daemon.scan_queue.append("unused")
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.HEALTHY, [8, 8])
    assert starts == [0, 8 + MANUAL_SCAN_PAUSE] and sleeps == [MANUAL_SCAN_PAUSE] * 2


def test_watchdog_schedule_manual_scan_waiting_for_probe_uses_normal_interval(daemon, monkeypatch):
    daemon._manual_scan = True
    daemon.scan_queue.append("unused")
    daemon.probe_target = "пробный адрес недоступен"
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.HEALTHY, [8, 8])
    assert starts == [0, 20] and sleeps == [12, 12]


def test_watchdog_schedule_while_building_keeps_short_period(daemon, monkeypatch):
    daemon._build_next = object()
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.HEALTHY, [2, 2])
    assert starts == [0, 5] and sleeps == [3, 3]


@pytest.mark.parametrize(("now", "state", "pause"), [
    (10, State.HEALTHY, 2), (22, State.HEALTHY, 20), (10, State.WAN_DOWN, 60),
])
def test_watchdog_shortens_pause_during_selective_start(daemon, monkeypatch, now, state, pause):
    daemon.cfg.zapret2.mode = "selective"
    daemon._zapret2.start_deadline = 21
    monkeypatch.setattr(daemon, "clock", lambda: now)
    starts, sleeps = _scheduled_run(daemon, monkeypatch, state, [0, 0])
    assert starts == [0, pause] and sleeps == [pause, pause]


def test_watchdog_wakes_at_signed_cdn_gate_end(daemon, monkeypatch):
    daemon.cfg.zapret2.mode = "selective"
    daemon._zapret2.cdn_gate_until = 6
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.HEALTHY, [2, 0])
    assert starts == [0, 6] and sleeps == [4, 2]


def test_watchdog_wakes_at_pool_region_deadline(daemon, monkeypatch):
    monkeypatch.setattr(daemon, "wall", lambda: 1_600 + time.monotonic())
    daemon._pool_region_valid_until = 1_606
    starts, sleeps = _scheduled_run(daemon, monkeypatch, State.HEALTHY, [2, 0])
    assert starts == [0, 6] and sleeps == [4, 20]


def test_one_scan_query_and_speed_snapshot_for_both_publications(daemon, monkeypatch):
    _started(daemon)
    queries = []
    original = Store.scans

    def counted(store):
        queries.append(store.path)
        return original(store)

    monkeypatch.setattr(Store, "scans", counted)
    meta = Mock(wraps=daemon.store.get_meta)
    monkeypatch.setattr(daemon.store, "get_meta", meta)
    snapshots = []

    def during_checks(*_args):
        snapshots.append(daemon.status()["watchdog"]["phase"])
        assert daemon._fresh_scans() is daemon._fresh_scans()
        assert daemon._speeds() is daemon._speeds()
        assert daemon._nodes_by_fingerprint() is daemon._nodes_by_fingerprint()

    daemon._scan_step = during_checks
    daemon.tick()
    assert snapshots == ["checks"]
    assert daemon.status()["watchdog"]["phase"] == "complete"
    assert queries == [daemon.store.path]
    assert meta.call_args_list.count(call("speed")) == 1
    assert daemon._tick_reads is None
    daemon.tick()
    assert queries == [daemon.store.path] * 2
    assert meta.call_args_list.count(call("speed")) == 2


def test_tick_refreshes_written_rows_and_expires_scans_without_another_query(daemon, monkeypatch):
    _started(daemon)
    now = daemon.wall()
    tag = "test-snapshot"
    daemon.store.save_scan(tag, "OK", 123, 0.1, ts=now)
    rows = Mock(wraps=daemon.store.scans)
    monkeypatch.setattr(daemon.store, "scans", rows)
    reads = []

    def trace(statement):
        if statement.strip().upper() == "SELECT * FROM SCANS":
            reads.append(statement)

    def exercise():
        assert tag in daemon._fresh_scans()
        daemon._profile_trial["test"] = SimpleNamespace(probe_tag=tag)
        assert tag not in daemon._fresh_scans()
        daemon._profile_trial.clear()
        assert tag in daemon._fresh_scans()
        daemon.t += daemon._scan_minutes * 120 + 121
        assert tag not in daemon._fresh_scans()
        assert rows.call_count == 1
        daemon.store.save_scan(tag, "SLOW", 222, 0.5, ts=daemon.wall())
        assert daemon._fresh_scans()[tag]["verdict"] == "SLOW"
        daemon.store.prune_scans(set())
        assert not daemon._fresh_scans()
        daemon._speeds()
        daemon._save_speeds({tag: {"ts": daemon.wall(), "mbps": 17}})
        assert daemon._speeds()[tag]["mbps"] == 17
        first = daemon.inventory.nodes[0]
        assert daemon._node_of(first.fingerprint) is first
        daemon.inventory = _inventory()
        assert daemon._node_of(first.fingerprint) is daemon.inventory.nodes[0]
        raise RuntimeError("interrupted tick")

    monkeypatch.setattr(daemon, "_run_tick", exercise)
    daemon.store.conn.set_trace_callback(trace)
    try:
        with pytest.raises(RuntimeError, match="interrupted tick"):
            daemon.tick()
    finally:
        daemon.store.conn.set_trace_callback(None)
    assert daemon._tick_reads is None
    assert rows.call_count == 3
    assert len(reads) == 3


def test_balancer_observation_is_shared_only_until_a_pin_or_the_next_tick(daemon, monkeypatch):
    _started(daemon)
    selected = Mock(wraps=daemon._selected)
    state = Mock(wraps=daemon.api.balancer_state)
    monkeypatch.setattr(daemon, "_selected", selected)
    monkeypatch.setattr(daemon.api, "balancer_state", state)

    def observe():
        assert daemon._tick_selected() is None
        assert daemon._tick_selected() is None
        assert selected.call_count == 1 and state.call_count == 1
        daemon._pin_main("new-tag")
        assert state.call_count == 1
        assert daemon._tick_selected()[0] == "new-tag"
        assert state.call_count == 2

    daemon.api.state = BalancerInfo(override=None, selects=())
    monkeypatch.setattr(daemon, "_run_tick", observe)
    daemon.tick()
    daemon.api.down = True
    monkeypatch.setattr(daemon, "_run_tick", daemon._tick_selected)
    assert daemon.tick() is None
    daemon.api.down = False
    assert daemon.tick()[0] == "new-tag"
    assert selected.call_count == 4 and state.call_count == 4


def test_fresh_health_is_published_before_optional_work_without_faking_new_observation(daemon):
    _started(daemon)
    checkpoints = []
    daemon._scan_step = lambda *_args: checkpoints.append(daemon.status()["watchdog"])
    daemon.tick()
    assert len(checkpoints) == 1 and checkpoints[0]["phase"] == "checks"
    final = daemon.status()["watchdog"]
    assert final["phase"] == "complete" and final["health_observed"] is not None
    assert final["health_observed"] == checkpoints[0]["health_observed"]


@pytest.mark.parametrize("stale", [False, True])
def test_generation_prepares_in_background_and_only_fresh_result_switches(
    daemon, monkeypatch, stale,
):
    from types import SimpleNamespace

    from xgw.apply import singbox_generation as generations

    _started(daemon)
    original_assemble = daemon._assemble
    daemon._build_applied = False

    def assemble(*args, **kwargs):
        result = original_assemble(*args, **kwargs)
        result.singbox = engine.SingboxChange(config={"inbounds": []}, reload=True)
        return result

    monkeypatch.setattr(daemon, "_assemble", assemble)
    gate, entered = threading.Event(), threading.Event()
    prepared = SimpleNamespace(xray=engine.read_json(daemon.paths.xray_config_file),
                               parts=(), fields=(), old={}, config={})
    switched, aborted = [], []
    main = threading.get_ident()

    def prepare(*args, rank=None, usable=()):
        assert threading.get_ident() != main
        assert isinstance(rank, dict)  # порядок мостов собран в шаге (отчёт sub-remove)
        entered.set()
        assert gate.wait(5)
        return prepared

    monkeypatch.setattr(generations, "needed", lambda *args: True)
    monkeypatch.setattr(generations, "available", lambda *args: True)
    monkeypatch.setattr(generations, "prepare", prepare)
    monkeypatch.setattr(generations, "finish", lambda *args: (
        switched.append(threading.get_ident()) or ApplyOutcome("api")))
    monkeypatch.setattr(generations, "abort", lambda *args: aborted.append(True))
    try:
        daemon._rebuild(None, urgent=False, reason="generation")
        if not entered.is_set():
            daemon._build.done.wait(5)
            daemon._finish_build()
        assert entered.wait(2)
        job = daemon._build
        daemon.tick()
        assert daemon.status()["assembly"]["state"] == "building" and not switched
        job.discard = stale
        gate.set()
        assert job.done.wait(5)
        daemon._finish_build()
        assert switched == ([] if stale else [main])
        assert bool(aborted) is stale
    finally:
        gate.set()
        if daemon._build is not None:
            daemon._build.done.wait(5)


def test_failed_generation_finish_requeues_request_once(daemon, monkeypatch):
    from xgw.apply import singbox_generation as generations

    _started(daemon)
    daemon._build_applied = False
    daemon.refresh_wait = None
    callback = Mock()
    prepared = SimpleNamespace(xray=engine.read_json(daemon.paths.xray_config_file),
                               parts=(), fields=(), old={}, config={})
    monkeypatch.setattr(generations, "needed", lambda *_: True)
    monkeypatch.setattr(generations, "available", lambda *_: True)
    monkeypatch.setattr(generations, "prepare", lambda *args, **kwargs: prepared)
    finish = Mock(side_effect=[OSError("finish"), ApplyOutcome("unchanged")])
    abort = Mock()
    monkeypatch.setattr(generations, "finish", finish)
    monkeypatch.setattr(generations, "abort", abort)
    daemon._rebuild(None, urgent=True, reason="retry", complete={"done": callback})
    job = daemon._build
    assert job is not None and job.done.wait(5)
    with pytest.raises(OSError, match="finish"):
        daemon._finish_build()
    assert daemon._build is None and daemon._build_next is job.request
    abort.assert_called_once_with(daemon.singbox, prepared)
    callback.assert_not_called()
    assert not daemon._finish_build()
    retry = daemon._build
    assert retry is not None and retry.done.wait(5)
    assert not daemon._finish_build()
    assert retry.done.wait(5)
    assert not daemon._finish_build()
    assert finish.call_count == 2 and daemon._build is None and daemon._build_next is None
    callback.assert_called_once_with(False)


def test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency(daemon, monkeypatch):
    from xgw.apply import singbox_generation as generations

    _started(daemon)
    daemon.cfg.filters.rotate_after_min = 0
    daemon._build_applied = False
    daemon.refresh_wait = None
    victim = daemon.tags("proxy")[0]
    daemon.set_alive(**{victim.replace("-", "_"): False})
    daemon.dead_since[victim] = daemon.wall() - 60
    before = engine.read_json(daemon.paths.xray_config_file)
    view = daemon.view()

    def fail_prepare(*_args, **_kwargs):
        raise ValueError("generation rejected by bridge probe")

    monkeypatch.setattr(generations, "needed", lambda *_args: True)
    monkeypatch.setattr(generations, "available", lambda *_args: True)
    monkeypatch.setattr(generations, "prepare", fail_prepare)
    assert not daemon._rotate(view, daemon.observatory, State.DEGRADED, daemon.clock())
    job = daemon._build
    assert job is not None and job.preparation_started and job.done.wait(5)
    assert not daemon._finish_build()
    assert daemon._build is None and daemon._selection is None
    assert engine.read_json(daemon.paths.xray_config_file) == before
    failure_events = [event for event in daemon.events() if event.startswith("config: замена")]
    assert len(failure_events) == 1

    orders = []

    def rebuild(prefer, **options):
        orders.append((prefer, options["urgent"]))
        return False

    monkeypatch.setattr(daemon, "_rebuild", rebuild)
    daemon.t += 59
    assert not daemon._rotate(view, daemon.observatory, State.DEGRADED, daemon.clock())
    assert daemon._rotation_decision == "prepare_retry_wait"
    assert orders == []
    assert not daemon._rotate(view, daemon.observatory, State.ALL_DEAD, daemon.clock())
    assert daemon._rotation_decision == "request_submitted"
    assert len(orders) == 1 and orders[0][1] is True
    daemon.t += 1
    assert not daemon._rotate(view, daemon.observatory, State.DEGRADED, daemon.clock())
    assert daemon._rotation_decision == "request_submitted"
    assert len(orders) == 2 and orders[1][1] is False


def test_leak_reports_success_only_after_the_rules_are_confirmed(guarded, monkeypatch):
    """п. 347, A-06: при сбое загрузки или без подтверждения события об устранении нет, а
    сообщение о сбое — одно на смену состояния."""
    daemon, capture = guarded
    monkeypatch.setattr(daemon, "_exit_via_xray", lambda: "")

    def leaks():
        return [event for event in daemon.events() if event.startswith("leak:")]

    capture.fail = True
    daemon._handle_leak()
    daemon._handle_leak()
    assert len(leaks()) == 1 and "не подтверждено" in leaks()[0]
    assert "загружены заново" not in leaks()[0]
    assert capture.actions() == ["up", "up"]

    capture.fail = False
    capture.loaded = lambda: False  # загрузка без ошибки, а правил нет
    daemon._handle_leak()
    assert len(leaks()) == 1  # то же состояние

    capture.loaded = lambda: None  # узнать нельзя
    daemon._handle_leak()
    assert len(leaks()) == 1

    capture.loaded = lambda: True
    daemon._handle_leak()
    assert len(leaks()) == 2 and "загружены заново и проверены" in leaks()[0]  # новые — первыми


@pytest.mark.parametrize(("via", "message"), [
    (None, "контроль через Xray не подтвердился"),
    ("NL", "показали разные страны"),
    ("RU", "сервер не определён"),
])
def test_home_exit_without_route_evidence_does_not_claim_bypass(guarded, monkeypatch, via,
                                                                message):
    daemon, capture = guarded
    monkeypatch.setattr(daemon, "_exit_via_xray", lambda: via)
    monkeypatch.setattr(daemon, "_selected", lambda: None)
    daemon._handle_leak()
    leaks = [event for event in daemon.events() if event.startswith("leak:")]
    assert len(leaks) == 1
    assert message in leaks[0] and "путь не установлен" in leaks[0]
    assert "мимо Xray" not in leaks[0] and capture.actions() == ["up"]


# --- п. 348: выход для видео -----------------------------------------------------------------


def _media_ready(daemon, *, mbps=None):
    """Режим best, живые участники и свежие удачные замеры YouTube."""
    daemon.cfg.media.youtube_mode = "best"
    applied = engine.read_json(daemon.paths.xray_config_file)
    view = builder.applied_nodes(applied, daemon.inventory.nodes)
    members = [info for info in view if info.role == "proxy"]
    observatory = {info.tag: {"alive": True, "delay": 0.1} for info in members}
    daemon._youtube = {
        info.fingerprint: {"state": "ok", "fails": 0, "ts": daemon.t,
                           "mbps": (mbps or {}).get(info.tag, 50.0 - index * 30)}
        for index, info in enumerate(members)}
    monkey_prices = {info.fingerprint: 0.0 for info in view}
    daemon._prices = lambda: monkey_prices
    return view, observatory, members


def _media_run(daemon, view, observatory):
    applied = engine.read_json(daemon.paths.xray_config_file)
    daemon._media_step(view, applied, observatory, daemon.t)
    daemon._media_apply(daemon.t)
    return engine.read_json(daemon.paths.xray_config_file)


def test_media_best_is_applied_through_the_api_without_touching_main(daemon):
    _started(daemon)
    view, observatory, members = _media_ready(daemon)
    daemon.main = None
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == (members[0].tag,)
    assert engine.media_tags(daemon.paths) == (members[0].tag,)
    daemon.t += 1
    _media_run(daemon, view, observatory)
    assert daemon._media_view["state"] == "best"
    assert daemon._media_view["samples"][0]["mbps"] == 50.0
    assert not any(kind == "pin" for kind, *_rest in daemon.api.calls)
    assert sum("новые соединения видео" in event for event in daemon.events()) == 1


def test_media_rule_does_not_wait_for_a_config_build(daemon):
    """Отчёт youtube-journal: общая сборка ждала новое поколение sing-box, правило не вставало."""
    _started(daemon)
    builds = daemon._build_count
    view, observatory, members = _media_ready(daemon)
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == (members[0].tag,)
    assert daemon._build_count == builds and len(daemon.applier.api_only) == 1


def test_media_rejected_rule_is_retried_later_and_turns_degraded(daemon):
    _started(daemon)
    view, observatory, _members = _media_ready(daemon)
    daemon.applier.api_only_mode = "rejected"
    _media_run(daemon, view, observatory)
    assert daemon._media_view["state"] == "applying"
    _media_run(daemon, view, observatory)
    assert len(daemon.applier.api_only) == 1  # повтор — не чаще MEDIA_RETRY
    daemon.t += MEDIA_RETRY + 1
    for record in daemon._youtube.values():
        record["ts"] = daemon.t
    _media_run(daemon, view, observatory)
    assert daemon._media_view["state"] == "degraded" and len(daemon.applier.api_only) == 2
    assert builder.applied_media(engine.read_json(daemon.paths.xray_config_file)) == ()


def test_media_rule_is_removed_the_same_way(daemon):
    _started(daemon)
    view, observatory, _members = _media_ready(daemon)
    _media_run(daemon, view, observatory)
    daemon._youtube = {}  # замеров больше нет: правило должно уйти
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == () and engine.media_tags(daemon.paths) == ()
    _media_run(daemon, view, observatory)  # состояние обновляется на следующем шаге
    assert daemon._media_view["state"] == "waiting_for_samples"


def test_media_new_domains_reach_a_running_rule(daemon):
    """Список адресов сменился, серверы те же: правило обновляется без сборки."""
    _started(daemon)
    view, observatory, members = _media_ready(daemon)
    _media_run(daemon, view, observatory)
    daemon.cfg.media.youtube_domains = ["domain:a.example"]
    daemon._media_retry_at = 0.0
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == (members[0].tag,)
    assert builder.applied_media_domains(applied) == ("domain:a.example",)


def test_media_off_has_no_plan_and_builds_nothing(daemon):
    _started(daemon)
    builds = daemon._build_count
    view, observatory, _members = _media_ready(daemon)
    daemon.cfg.media.youtube_mode = "off"
    _media_run(daemon, view, observatory)
    assert daemon._media_view == {"state": "off"} and daemon._build_count == builds
    assert not engine.media_file(daemon.paths).exists()


def test_media_waits_without_samples_and_keeps_the_common_route(daemon):
    _started(daemon)
    view, observatory, _members = _media_ready(daemon)
    daemon._youtube = {}
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == () and daemon._media_view["state"] == (
        "waiting_for_samples")
    assert not any(rule.get("outboundTag") == "direct" and rule.get("domain") == [
        "domain:googlevideo.com"] for rule in applied["routing"]["rules"])


@pytest.mark.parametrize("change,state", [
    (lambda cfg: setattr(cfg.speed, "youtube", False), "disabled_no_measurements"),
    (lambda cfg: setattr(cfg.speed, "youtube_mbps", 0), "disabled_no_measurements"),
])
def test_media_needs_measurements(daemon, change, state):
    _started(daemon)
    view, observatory, _members = _media_ready(daemon)
    change(daemon.cfg)
    daemon._media_step(view, engine.read_json(daemon.paths.xray_config_file), observatory, daemon.t)
    assert daemon._media_view["state"] == state and engine.media_tags(daemon.paths) == ()


def test_media_works_under_a_manual_pin(daemon, monkeypatch):
    _started(daemon)
    view, observatory, members = _media_ready(daemon)
    monkeypatch.setattr(daemon, "_manual_pin", lambda: {"tag": members[1].tag})
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == (members[0].tag,)
    daemon.t += 1
    _media_run(daemon, view, observatory)
    assert daemon._media_view["state"] == "best"
    assert not any(kind == "pin" for kind, *_rest in daemon.api.calls)


def test_manual_youtube_warning_is_silent_while_video_uses_another_exit(daemon, monkeypatch):
    _started(daemon)
    view, _observatory, members = _media_ready(daemon)
    pinned = members[1]
    monkeypatch.setattr(daemon, "_manual_pin", lambda: {"tag": pinned.tag})
    monkeypatch.setattr(daemon, "_youtube_bad", lambda _key: "тормозит на YouTube")
    daemon._media_view = {"state": "best", "tags": [members[0].tag]}
    daemon._youtube_manual(view, pinned, pinned.fingerprint, False)
    assert not any("выбранный вручную" in event for event in daemon.events())
    daemon._media_view = {"state": "off"}
    daemon._youtube_manual(view, pinned, pinned.fingerprint, False)
    assert any("выбранный вручную" in event for event in daemon.events())


def test_media_hold_blocks_a_planned_change_but_not_a_bad_server(daemon):
    _started(daemon)
    view, observatory, members = _media_ready(daemon, mbps={})
    first, second = members[0].tag, members[1].tag
    wall = daemon.t
    daemon._youtube[members[1].fingerprint]["mbps"] = 500.0
    daemon._media_changed_at = wall
    assert daemon._media_wanted(view, observatory, (first,), wall) == ("best", (first,))
    late = wall + daemon.cfg.media.youtube_hold_minutes * 60 + 1
    for record in daemon._youtube.values():
        record["ts"] = late
    assert daemon._media_wanted(view, observatory, (first,), late) == ("best", (second,))
    daemon._youtube[members[0].fingerprint]["state"] = "slow"  # негодный — сразу, без hold
    assert daemon._media_wanted(view, observatory, (first,), wall) == ("best", (second,))


def test_media_sign_refusal_changes_exit_before_hold_and_is_scoped_to_page(daemon, monkeypatch):
    from xgw.watch import youtube

    _started(daemon)
    view, observatory, members = _media_ready(daemon)
    first, second = members[:2]
    daemon.cfg.media.youtube_sign_url = "https://www.youtube.com/watch?v=fixture"
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == (first.tag,)
    daemon._youtube_bg_at = 0
    asked = []

    def check(info, cfg, **kwargs):
        asked.append(info.tag)
        return youtube.REFUSE, 330_000

    monkeypatch.setattr(youtube, "check_sign", check)
    daily_limit = daemon.cfg.media.youtube_daily_probe_mb
    daemon.cfg.media.youtube_daily_probe_mb = 0
    daemon._youtube_step(view, applied, observatory, daemon.t)
    assert not asked
    daemon.cfg.media.youtube_daily_probe_mb = daily_limit
    daemon._youtube_step(view, applied, observatory, daemon.t)
    assert asked == [first.tag]
    assert daemon._media_budget(daemon.t)["bytes"] == 330_000
    record = json.loads(daemon.store.get_meta("youtube"))[first.fingerprint]
    assert record["sign"]["state"] == youtube.REFUSE and record["state"] == OK
    applied = _media_run(daemon, view, observatory)
    assert builder.applied_media(applied) == (second.tag,)
    assert any("YouTube потребовал вход" in event for event in daemon.events())
    assert daemon._media_view["samples"][0]["sign"] == youtube.UNKNOWN
    assert youtube.sign_sample(record, record["sign"]["key"],
                               daemon.t + youtube.SIGN_TTL) is None
    daemon.cfg.media.youtube_sign_url += "2"
    assert daemon._media_wanted(view, observatory, (), daemon.t) == ("best", (first.tag,))


def test_media_exit_is_checked_like_a_carrier(daemon):
    _started(daemon)
    view, observatory, members = _media_ready(daemon)
    applied = json.loads(json.dumps(engine.read_json(daemon.paths.xray_config_file)))
    applied["routing"]["balancers"].append(
        {"tag": "youtube", "selector": [members[1].tag], "fallbackTag": members[1].tag})
    targets = {item[0].tag: item[2] for item in daemon._youtube_targets(view, applied, observatory)}
    assert targets[members[1].tag] is True


def _media_candidates_old(daemon, age):
    """Все участники, кроме несущего трафик, проверены age секунд назад; итог обычных сроков нет."""
    view, observatory, members = _media_ready(daemon)
    applied = engine.read_json(daemon.paths.xray_config_file)
    carrier = daemon._youtube_main_tag(view)
    for info in members:
        if info.tag != carrier:
            daemon._youtube[info.fingerprint]["ts"] = daemon.t - age
    possible = daemon._youtube_targets(view, applied, observatory)
    return view, applied, observatory, carrier, possible


def test_media_extra_checks_are_only_for_best_and_after_the_interval(daemon):
    """п. 353: режим выключен — ни одной дополнительной; срок с разбросом ±20 %."""
    _started(daemon)
    interval = daemon.cfg.media.youtube_check_minutes * 60
    _view, _applied, _obs, _carrier, possible = _media_candidates_old(daemon, interval * 1.21)
    assert len(daemon._media_extras(possible, daemon.t)) == len(
        [item for item in possible if not item[2]]) > 0
    daemon.cfg.media.youtube_mode = "off"
    assert daemon._media_extras(possible, daemon.t) == []
    _view, _applied, _obs, _carrier, possible = _media_candidates_old(daemon, interval * 0.79)
    assert daemon._media_extras(possible, daemon.t) == []


def test_media_due_is_stable_and_backs_off_after_failures(daemon):
    _started(daemon)
    records = daemon._youtube_records()
    wall = 1_000_000.0
    cases = (("aa", 1, 95, 145), ("bb", 3, 383, 577), ("cc", 40, 1439, 2161))
    for key, fails, not_yet, ready in cases:
        records[key] = {"state": "slow", "fails": fails, "ts": wall}
        assert not daemon._media_due(key, wall + not_yet)
        assert daemon._media_due(key, wall + ready)
    moments = {daemon._media_due("aa", wall + 120) for _ in range(5)}
    assert len(moments) == 1  # срок не гуляет от шага к шагу


def test_media_budget_stops_before_overrun_and_survives_restart(daemon):
    _started(daemon)
    interval = daemon.cfg.media.youtube_check_minutes * 60
    _view, _applied, _obs, _carrier, possible = _media_candidates_old(daemon, interval * 1.21)
    limit = daemon.cfg.media.youtube_daily_probe_mb * MB
    wall = daemon.t
    daemon._media_budget(wall)["bytes"] = limit - CHECK_MAX_BYTES
    assert daemon._media_extras(possible, wall)
    daemon._media_budget(wall)["bytes"] += 1
    assert daemon._media_extras(possible, wall) == []
    daemon.cfg.media.youtube_daily_probe_mb = 0
    daemon._media_spent = None
    assert daemon._media_extras(possible, wall) == []
    daemon.cfg.media.youtube_daily_probe_mb = 256
    assert daemon._media_budget(wall + 86400)["bytes"] == 0  # новые сутки


def test_media_extra_check_is_one_per_step_counted_and_persisted(daemon):
    _started(daemon)
    interval = daemon.cfg.media.youtube_check_minutes * 60
    view, applied, observatory, carrier, _possible = _media_candidates_old(daemon, interval * 1.21)
    daemon.youtube_checked.clear()
    daemon._youtube_bg_at = 0.0
    daemon._youtube_step(view, applied, observatory, daemon.t)
    assert len(daemon.youtube_checked) == 1 and daemon.youtube_checked[0] != carrier
    saved = json.loads(daemon.store.get_meta("youtube_media_budget"))
    assert saved["bytes"] == 4_000_000
    daemon._youtube_step(view, applied, observatory, daemon.t)  # YOUTUBE_GAP ещё не прошёл
    assert len(daemon.youtube_checked) == 1
    daemon._media_spent = None
    assert daemon._media_budget(daemon.t)["bytes"] == 4_000_000  # после перезапуска демона
    daemon._media_view = {"state": "best", "tags": [], "samples": []}
    view_status = daemon._media_status()
    assert view_status["probe_mb"] == 4.0 and view_status["probe_limit_mb"] == 256


def test_media_off_does_not_add_a_status_field(daemon):
    _started(daemon)
    assert daemon._media_status() == {"state": "off"}


def test_media_unconfirmed_balancer_is_degraded(daemon):
    _started(daemon)
    view, observatory, members = _media_ready(daemon)
    _media_run(daemon, view, observatory)
    daemon.api.down = True
    daemon._media_verified, daemon._media_verify_at = (), 0.0
    _media_run(daemon, view, observatory)
    assert daemon._media_view["state"] == "degraded"
    assert builder.applied_media(engine.read_json(daemon.paths.xray_config_file)) == (
        members[0].tag,)
    daemon.api.down = False
    daemon.t += MEDIA_VERIFY + 1
    _media_run(daemon, view, observatory)
    assert daemon._media_view["state"] == "best"


def test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death(daemon):
    from test_zapret2 import Runtime

    from xgw import zapret2

    _started(daemon)
    daemon.capture = FakeCapture()
    daemon.cfg.zapret2.mode = "selective"
    daemon.cfg.zapret2.probe_urls = ["https://www.youtube.com/watch?v=test",
                                    "https://cdn.googlevideo.com/video"]
    runtime = Runtime()
    daemon._zapret2.runtime = runtime
    daemon._zapret2.probe = lambda *args: True
    builds = daemon._build_count
    for _ in range(3):
        daemon.t += 1
        daemon.tick()
    assert zapret2.active(engine.read_json(daemon.paths.xray_config_file))
    assert daemon._build_count == builds
    assert len(daemon.applier.api_only) == 2  # каркас, затем проверенный маршрут

    daemon.paths.api_dirty_file.touch()
    assert daemon._zapret2_status(True) == {"state": "unknown", "reason": "route_unconfirmed"}
    daemon.paths.api_dirty_file.unlink()
    assert daemon.status()["zapret2"]["state"] == "active"

    # A successful rebuild starts with the VPN route and skips the controller this tick.
    daemon.refresh_wait = None
    daemon.cfg.routing.direct_domains = ["domain:other.example"]
    daemon._rebuild_asked = True
    daemon.tick()
    rebuilt = engine.read_json(daemon.paths.xray_config_file)
    assert not zapret2.active(rebuilt)
    assert zapret2.patch(rebuilt, daemon.cfg) == rebuilt
    assert daemon.status()["zapret2"] == {"state": "pending", "reason": "route_reconcile"}
    assert daemon.poke.is_set()
    daemon.tick()
    assert zapret2.active(engine.read_json(daemon.paths.xray_config_file))
    assert daemon.status()["zapret2"]["state"] == "active"
    assert len(daemon.applier.api_only) == 3

    runtime.up = False
    daemon.t += 1
    daemon.tick()
    assert not zapret2.active(engine.read_json(daemon.paths.xray_config_file))
    assert daemon._zapret2.view["state"] == "fallback"
    assert daemon._build_count == builds + 1


def test_zapret2_status_waits_for_confirmed_fallback_after_gate_expires(daemon):
    daemon.cfg.zapret2.mode = "selective"
    daemon._zapret2.view = {"state": "active", "reason": "youtube_transport_ok"}
    daemon._zapret2.cdn_gate_until = time.monotonic() - 1
    assert daemon._zapret2_status(True) == {"state": "unknown", "reason": "expired"}


@pytest.mark.parametrize("api_accepts", [True, False])
def test_selective_reload_withdraws_client_rule_before_stopping_worker(
    daemon, monkeypatch, api_accepts,
):
    from test_zapret2 import Runtime

    from xgw import zapret2

    _started(daemon)
    daemon.capture = FakeCapture()
    daemon.cfg.zapret2.mode = "selective"
    daemon.cfg.zapret2.probe_urls = ["https://www.youtube.com/t/terms",
                                    "https://r1.googlevideo.com/videoplayback"]
    runtime = Runtime()
    daemon._zapret2.runtime = runtime
    daemon._zapret2.probe = lambda *args: True
    for _ in range(3):
        daemon.t += 1
        daemon.tick()
    assert runtime.up and zapret2.active(engine.read_json(daemon.paths.xray_config_file))
    apply_route = daemon._zapret2_apply
    runtime.events.clear()

    def withdraw(target, base):
        assert not runtime.events and runtime.up
        assert zapret2.active(base) and not zapret2.active(target)
        assert all(item["tag"] != zapret2.PROBE for item in target["inbounds"])
        runtime.events.append(("withdraw", 0))
        return api_accepts and apply_route(target, base)

    monkeypatch.setattr(daemon, "_zapret2_apply", withdraw)
    daemon.close_desync(keep_engine=True)
    assert runtime.events == [("withdraw", 0), ("gate", 0), ("stop", 0)]
    assert not runtime.up
    assert zapret2.active(engine.read_json(daemon.paths.xray_config_file)) == (not api_accepts)


def test_signed_cdn_deadline_survives_config_reload(daemon):
    settings = daemon.cfg.zapret2
    settings.mode = "selective"
    settings.youtube_transport_probe = True
    expires = int(time.time()) + 30
    settings.probe_urls = ["https://www.youtube.com/t/terms",
                           f"https://r1.googlevideo.com/videoplayback?expire={expires}"]
    expiry = daemon._zapret2._expiry_for(settings)
    second = _second(daemon, lambda cfg: setattr(cfg.filters, "max_members", 1))
    try:
        assert expiry is not None
        assert second._zapret2._expiry_for(second.cfg.zapret2) is expiry
    finally:
        second.store.close()


def test_zapret2_compare_uses_live_member_and_exports_probe_rows(daemon):
    from test_zapret2 import Runtime

    from xgw.watch.checks import DownloadResult

    _started(daemon)
    daemon.capture = FakeCapture()
    daemon.cfg.zapret2.mode = "compare"
    daemon.cfg.zapret2.probe_urls = ["https://www.youtube.com/watch?v=test",
                                    "https://cdn.googlevideo.com/video"]
    applied = engine.read_json(daemon.paths.xray_config_file)
    members = [info for info in builder.applied_nodes(applied) if info.role == "proxy"]
    daemon.observatory = {members[1].tag: {"alive": True, "delay": 0.05}}
    daemon._zapret2.runtime = Runtime()
    ports = []

    def request(_url, port, _password, _agent, _cancel, **kwargs):
        ports.append(port)
        return DownloadResult(True, status=200, downloaded=16384, phase="body")

    daemon._zapret2._request = request
    for _ in range(3):
        daemon.t += 1
        daemon.tick()
    assert ports == [members[1].probe_port, daemon.cfg.zapret2.probe_port] * 2
    comparison = daemon.status()["zapret2"]
    assert comparison["state"] == "compared" and len(comparison["probes"]) == 4
    assert comparison["trace"]["applied"] == 2
    assert engine.read_json(daemon.paths.xray_config_file) == applied
