"""Дробление ClientHello (0.1.11): сборка конфига, применение через API и решения демона.

Ссылки и адреса — фейковые (tests/links.py). Модель DPI в тестах демона: запасной
«заблокирован» — без дробления скан не проходит (CONNECT_FAIL), с дроблением проходит.
Настоящий Xray дробит ClientHello на стенде (tests/stand/test_stand.py).
"""

import os
from pathlib import Path

import links
import pytest
from test_daemon import Harness, _started

from xgw import engine
from xgw.config import Config
from xgw.generator import fragment as fragmenting
from xgw.generator import profiles, validate
from xgw.generator.builder import (
    applied_nodes,
    build,
    engine_profile_assignments,
    fragmented_fingerprints,
    select_nodes,
)
from xgw.generator.diff import apply_plan, diff_configs
from xgw.model import raw_to_node
from xgw.parsers.common import parse_links_text
from xgw.paths import Paths
from xgw.watch.scan import ScanResult

LINKS = [links.VLESS_REALITY, links.VLESS_WS, links.VLESS_KCP, links.VLESS_TCP_HTTP]
HOSTS = {"de.example.com": ["203.0.113.11"]}


def _nodes(link_list=LINKS):
    raws, _meta, _warnings = parse_links_text("\n".join(link_list), "test")
    return [raw_to_node(raw, "test") for raw in raws]


def _build(cfg: Config, nodes, fragment=(), *, profile_of=None):
    cfg.filters.max_members = 2
    return build(cfg, select_nodes(nodes, cfg), hosts=HOSTS, probe_password="P" * 32,
                 fragment=fragment, profile_of=profile_of)


def _by_name(nodes, name):
    return next(node for node in nodes if node.name.endswith(name))


def _outbound(config, tag):
    return next(item for item in config["outbounds"] if item["tag"] == tag)


# --- сборка конфига ------------------------------------------------------------------


def test_chosen_servers_dial_through_the_fragment_outbound():
    nodes = _nodes()
    reality, kcp = _by_name(nodes, "NL-1"), _by_name(nodes, "FR-2")
    cfg = Config()
    result = _build(cfg, nodes, fragment={reality.fingerprint, kcp.fingerprint})
    config = result.config
    info = {item.fingerprint: item for item in result.nodes}
    # REALITY поверх TCP — через дробление; mKCP идёт по UDP, ClientHello у него нет.
    assert info[reality.fingerprint].fragment and not info[kcp.fingerprint].fragment
    sockopt = _outbound(config, info[reality.fingerprint].tag)["streamSettings"]["sockopt"]
    assert sockopt == {"mark": cfg.capture.mark_bypass, "domainStrategy": "UseIPv4",
                       "dialerProxy": "fragment"}
    assert "dialerProxy" not in _outbound(config, info[kcp.fingerprint].tag)[
        "streamSettings"]["sockopt"]
    assert _outbound(config, "fragment") == {
        "tag": "fragment", "protocol": "freedom",
        "settings": {"domainStrategy": "UseIPv4", "fragment": {
            "packets": "tlshello", "length": "5-20", "interval": "5-15"}},
        # Сокет создаёт этот outbound — ему и метка «мимо перехвата».
        "streamSettings": {"sockopt": {"mark": cfg.capture.mark_bypass}},
    }
    assert config["outbounds"][0]["tag"].startswith("proxy-")  # первый — по-прежнему сервер
    # Режим читается из применённого конфига — так он переживает обновление подписки.
    assert fragmented_fingerprints(config, nodes) == {reality.fingerprint}
    assert [item.fragment for item in applied_nodes(config, nodes)] == [
        item.fragment for item in result.nodes
    ]


def test_without_fragmented_servers_there_is_no_fragment_outbound():
    config = _build(Config(), _nodes()).config
    assert all(item["tag"] != "fragment" for item in config["outbounds"])
    assert fragmented_fingerprints(config, _nodes()) == set()


def test_mode_always_fragments_every_tls_server_and_off_none():
    nodes = _nodes()
    cfg = Config()
    cfg.fragment.mode = "always"
    result = _build(cfg, nodes)
    flags = {item.fingerprint: item.fragment for item in result.nodes}
    assert flags == {
        _by_name(nodes, "NL-1").fingerprint: True, _by_name(nodes, "DE-1").fingerprint: True,
        _by_name(nodes, "FR-2").fingerprint: False, _by_name(nodes, "FR-4").fingerprint: False,
    }
    cfg = Config()
    cfg.fragment.mode = "off"
    result = _build(cfg, nodes, fragment={node.fingerprint for node in nodes})
    assert not any(item.fragment for item in result.nodes)


def test_eligibility():
    assert fragmenting.eligible({"streamSettings": {"security": "reality", "network": "raw"}})
    assert fragmenting.eligible({"streamSettings": {"security": "tls", "network": "xhttp"}})
    assert not fragmenting.eligible({"streamSettings": {"security": "none"}})
    assert not fragmenting.eligible({"streamSettings": {"security": "tls", "network": "kcp"}})
    # XHTTP поверх HTTP/3 — это QUIC.
    assert not fragmenting.eligible({"streamSettings": {
        "security": "tls", "network": "xhttp", "tlsSettings": {"alpn": ["h3"]}}})
    # Звено цепочки из JSON-подписки уже устанавливает соединение через свой outbound.
    assert not fragmenting.eligible({"streamSettings": {
        "security": "tls", "sockopt": {"dialerProxy": "chain-nl-1"}}})


@pytest.mark.skipif(not os.environ.get("XGW_XRAY_BIN"), reason="нужен Xray (XGW_XRAY_BIN)")
def test_xray_accepts_the_config_with_fragmenting():
    # Xray разрешает VLESS без TLS на приватных адресах. Здесь только проверка конфига.
    private_kcp = links.VLESS_KCP.replace("@203.0.113.15:", "@192.168.254.15:")
    private_tcp = links.VLESS_TCP_HTTP.replace("@203.0.113.17:", "@192.168.254.17:")
    nodes = _nodes([links.VLESS_REALITY, links.VLESS_WS, private_kcp, private_tcp])
    result = _build(Config(), nodes, fragment={node.fingerprint for node in nodes})
    assert len(result.nodes) == len(nodes)
    assert fragmented_fingerprints(result.config, nodes) == {
        _by_name(nodes, "NL-1").fingerprint, _by_name(nodes, "DE-1").fingerprint,
    }
    ok, output = validate.validate_config(result.config, Path(os.environ["XGW_XRAY_BIN"]))
    assert ok, output


def test_fragmenting_is_switched_through_the_api_in_the_right_order():
    """Outbound fragment добавляется раньше, чем на него сошлётся заменённый сервер, а
    снимается — после того, как сервер заменён обратно (apply_plan)."""
    nodes = _nodes()
    reality = _by_name(nodes, "NL-1")
    plain = _build(Config(), nodes).config
    split = _build(Config(), nodes, fragment={reality.fingerprint}).config

    class Client:
        def __init__(self):
            self.calls = []

        def add_outbounds(self, items):
            self.calls += [("ado", item["tag"]) for item in items]

        def remove_outbound(self, tag):
            self.calls.append(("rmo", tag))

        def add_inbounds(self, items):
            self.calls += [("adi", item["tag"]) for item in items]

        def remove_inbound(self, tag):
            self.calls.append(("rmi", tag))

        def replace_routing(self, routing):
            self.calls.append(("adrules", ""))

    tag = next(item.tag for item in _build(Config(), nodes).nodes
               if item.fingerprint == reality.fingerprint)
    forward = diff_configs(plain, split)
    assert forward.plan is not None and not forward.restart_reasons  # без перезапуска Xray
    client = Client()
    apply_plan(client, forward.plan)
    assert client.calls == [("ado", "fragment"), ("rmo", tag), ("ado", tag)]
    back = diff_configs(split, plain)
    assert back.plan is not None and not back.restart_reasons
    client = Client()
    apply_plan(client, back.plan)
    assert client.calls == [("rmo", tag), ("ado", tag), ("rmo", "fragment")]


def test_allow_insecure_from_a_json_subscription_is_not_passed_to_xray():
    nodes = _nodes([links.VLESS_WS])
    nodes[0].outbound["streamSettings"]["tlsSettings"]["allowInsecure"] = True
    config = _build(Config(), nodes).config
    tls = config["outbounds"][0]["streamSettings"]["tlsSettings"]
    assert "allowInsecure" not in tls and tls["serverName"] == "de.example.com"


def test_finalmask_is_an_opt_in_profile_and_is_recovered_from_the_applied_config():
    cfg = Config()
    node, = _nodes([links.VLESS_REALITY])
    profile = profiles.XRAY_FINALMASK
    requested = {node.fingerprint: profile}
    plain = _build(cfg, [node], profile_of=requested)
    assert profile not in profiles.available(node, cfg, [])
    assert plain.nodes[0].profile == profiles.XRAY_DEFAULT
    cfg.fragment.finalmask = True
    avail = profiles.available(node, cfg, [])
    assert avail == [profiles.XRAY_DEFAULT, profiles.XRAY_FRAGMENT, profiles.XRAY_SPLIT, profile]
    assert profiles.ladder("CONNECT_FAIL", profiles.XRAY_DEFAULT, profiles.XRAY_DEFAULT, avail) == [
        profiles.XRAY_FRAGMENT, profiles.XRAY_SPLIT, profile,
    ]
    assert profiles.resolve(node, cfg, [], current=profile) == profile
    assert profiles.resolve(node, cfg, []) == profiles.XRAY_DEFAULT
    masked = _build(cfg, [node], profile_of=requested)
    helper = _outbound(masked.config, fragmenting.FINALMASK_TAG)
    assert helper["streamSettings"]["sockopt"] == {"mark": cfg.capture.mark_bypass}
    assert helper["streamSettings"]["finalmask"]["tcp"] == [{
        "type": "fragment",
        "settings": {"packets": "tlshello", "length": cfg.fragment.length,
                     "delay": cfg.fragment.interval},
    }]
    assert masked.nodes[0].profile == applied_nodes(masked.config, [node])[0].profile == profile
    assert not engine_profile_assignments(masked.config)
    assert "sockopt" not in node.outbound["streamSettings"]
    forward = diff_configs(plain.config, masked.config).plan
    assert [item["tag"] for item in forward.add_outbounds] == [fragmenting.FINALMASK_TAG]
    cfg.fragment.mode = "off"
    disabled = _build(cfg, [node], profile_of=requested)
    assert disabled.config == plain.config
    back = diff_configs(masked.config, disabled.config).plan
    assert back.remove_outbound_tags == [fragmenting.FINALMASK_TAG]


def test_xhttp_xmux_keeps_native_defaults_and_subscription_overrides():
    cfg = Config()
    cfg.xray.xhttp_xmux = {"maxConcurrency": "2-4", "cMaxReuseTimes": "6-9"}
    node, = _nodes([links.VLESS_XHTTP])
    xhttp = node.outbound["streamSettings"]["xhttpSettings"]
    xhttp["headers"] = {"Outer": "untouched"}
    xhttp["extra"]["headers"] = {"Inner": "kept"}
    xhttp["extra"]["xmux"] = {"maxConnections": 2, "cMaxReuseTimes": "11-12"}
    xhttp["extra"]["downloadSettings"] = {
        "network": "splithttp", "security": "tls", "address": "dl.example.com",
        "splithttpSettings": {"headers": {"Download": "kept"}},
    }
    built = _build(cfg, [node]).config["outbounds"][0]["streamSettings"]["xhttpSettings"]
    assert built["headers"] == {"Outer": "untouched"} and "xmux" not in built
    assert built["extra"]["headers"] == {"Inner": "kept"}
    assert built["extra"]["xmux"] == {"maxConnections": 2, "cMaxReuseTimes": "11-12"}
    download = built["extra"]["downloadSettings"]["splithttpSettings"]
    assert download["headers"] == {"Download": "kept"}
    assert download["xmux"] == {
        "maxConcurrency": "2-4", "cMaxReuseTimes": "6-9",
        "hMaxRequestTimes": "600-900", "hMaxReusableSecs": "1800-3000",
    }
    assert "xmux" not in xhttp["extra"]["downloadSettings"]["splithttpSettings"]


def test_xhttp_xmux_without_extra_retains_top_level_transport_fields():
    cfg = Config()
    cfg.xray.xhttp_xmux = {"hMaxRequestTimes": "120-200"}
    node, = _nodes([links.VLESS_XHTTP])
    xhttp = node.outbound["streamSettings"]["xhttpSettings"]
    xhttp.pop("extra")
    xhttp["headers"] = {"Example": "kept"}
    built = _build(cfg, [node]).config["outbounds"][0]["streamSettings"]["xhttpSettings"]
    assert "extra" not in built and built["headers"] == {"Example": "kept"}
    assert built["xmux"] == {
        "maxConnections": "3", "hMaxRequestTimes": "120-200", "hMaxReusableSecs": "1800-3000",
    }


@pytest.mark.skipif(not os.environ.get("XGW_XRAY_BIN"), reason="нужен Xray (XGW_XRAY_BIN)")
def test_xray_accepts_managed_finalmask_and_xhttp_xmux():
    cfg = Config()
    cfg.fragment.finalmask = True
    cfg.xray.xhttp_xmux = {
        "maxConcurrency": "2-4", "cMaxReuseTimes": "4-8",
        "hMaxRequestTimes": "120-240", "hMaxReusableSecs": "60-120",
    }
    nodes = _nodes([links.VLESS_REALITY, links.VLESS_XHTTP])
    requested = dict.fromkeys((node.fingerprint for node in nodes), profiles.XRAY_FINALMASK)
    result = _build(cfg, nodes, profile_of=requested)
    assert {node.profile for node in result.nodes} == {profiles.XRAY_FINALMASK}
    xhttp = next(item["streamSettings"]["xhttpSettings"] for item in result.config["outbounds"]
                 if item.get("streamSettings", {}).get("network") == "xhttp")
    assert xhttp["extra"]["xmux"] == cfg.xray.xhttp_xmux
    ok, output = validate.validate_config(result.config, Path(os.environ["XGW_XRAY_BIN"]))
    assert ok, output


# --- демон ---------------------------------------------------------------------------


class Dpi(Harness):
    """Демон за «провайдером с DPI»: blocked — probe-теги серверов, которые отвечают только
    с дроблением ClientHello; dead — не отвечают никак."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, fragment="auto", **kwargs)
        self.refresh_wait = None  # Проверки профиля читают итог готовой сборки.
        self.blocked: set[str] = set()
        self.dead: set[str] = set()
        self.modes: list[tuple[str, bool]] = []  # (probe-тег, с дроблением ли) каждого скана

    def _scan(self, info, password, url=None):
        self.scanned.append(info.tag)
        self.modes.append((info.probe_tag, info.fragment))
        if info.probe_tag in self.dead:
            return ScanResult(info.tag, "TIMEOUT", 0, 10.0, "таймаут")
        if info.probe_tag in self.blocked and not info.fragment:
            return ScanResult(info.tag, "CONNECT_FAIL", 0, 0.1, "соединение сброшено")
        return ScanResult(info.tag, "OK", 65536, 0.5)

    def spare(self, index: int = 0):
        return [info for info in self.view() if info.role == "spare"][index]

    def mode(self, fingerprint: str) -> bool:
        return next(info.fragment for info in self.view() if info.fingerprint == fingerprint)


@pytest.fixture()
def dpi(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    cfg.speed.sticky = False
    # Плановые замеры без основного идут (ASSUMPTIONS п. 325): здесь их нет, как прежде.
    cfg.speed.unlimited_hours = cfg.speed.limited_hours = 0
    # Вторая ступень дробления в Xray (0.1.18) — в своих тестах: здесь лестница, как до неё.
    cfg.fragment.split = False
    return Dpi(cfg, paths)


def _rescan(daemon: Dpi) -> None:
    """Плановый скан запасных — на следующем шаге."""
    daemon.next_scan = daemon.t
    daemon.next_refresh = daemon.t + 3600  # подписку на этом шаге не обновлять


def test_spare_that_answers_only_with_fragmenting_gets_it_and_keeps_it(dpi):
    _started(dpi)
    spare = dpi.spare()
    dpi.blocked.add(spare.probe_tag)
    _rescan(dpi)
    dpi.tick()  # скан без дробления не прошёл — сервер переключён на дробление и ждёт скана
    assert dpi.mode(spare.fingerprint) is True
    assert len(dpi.applied) == 1 and not dpi.applied[0][1]  # через API, не срочно
    assert spare.probe_tag not in dpi._fresh_scans()  # по старому скану в работу не возьмут
    dpi.tick()  # скан с дроблением прошёл
    assert dpi.modes[-1] == (spare.probe_tag, True)
    assert dpi._fresh_scans()[spare.probe_tag]["verdict"] == "OK"
    name = next(node.name for node in dpi.inventory.nodes
                if node.fingerprint == spare.fingerprint)
    assert (
        f"fragment: «{name}» ({spare.tag}) отвечает только с дроблением ClientHello — оно включено"
        in dpi.events()
    )
    assert next(entry for entry in dpi.status()["spares"]
                if entry["tag"] == spare.tag)["fragment"] is True
    # Обновление подписки и новый демон (перезапуск службы) режим не сбрасывают.
    dpi._rebuild(None, urgent=False, reason="обновление подписки")
    assert dpi.mode(spare.fingerprint) is True
    again = Dpi(dpi.cfg, dpi.paths)
    again.inventory = dpi.inventory
    assert again.mode(spare.fingerprint) is True


def test_spares_with_one_name_are_told_apart_by_tag_in_events(dpi):
    """Перепроверка 0.1.18 (25.10.2026): двенадцать серверов «🚀Авто | Лучший сервер» одной
    подписки в событиях обхода выглядели как один сервер, эскалация которого идёт каждую
    минуту. В событии после имени — тег сервера."""
    _started(dpi)
    first, second = dpi.spare(0), dpi.spare(1)
    for node in dpi.inventory.nodes:
        if node.fingerprint in (first.fingerprint, second.fingerprint):
            node.name = "🚀Авто | Лучший сервер"
    dpi.blocked.update((first.probe_tag, second.probe_tag))
    _rescan(dpi)
    dpi.tick()  # без дробления не ответили — обоим включено дробление
    dpi.tick()  # с дроблением ответили
    for spare in (first, second):
        assert (
            f"fragment: «🚀Авто | Лучший сервер» ({spare.tag}) отвечает только с дроблением "
            "ClientHello — оно включено" in dpi.events()
        ), spare.tag


def test_fragmenting_that_does_not_help_is_undone_and_retried_after_six_hours(dpi):
    _started(dpi)
    spare = dpi.spare()
    dpi.dead.add(spare.probe_tag)
    _rescan(dpi)
    dpi.tick()
    assert dpi.mode(spare.fingerprint) is True
    dpi.tick()  # и с дроблением не отвечает — прежний режим возвращается тем же шагом
    assert dpi.mode(spare.fingerprint) is False and len(dpi.applied) == 2
    assert any("не отвечает и с дроблением ClientHello — оно выключено" in event
               for event in dpi.events())
    dpi.t += 3600
    _rescan(dpi)
    dpi.tick()  # снова не отвечает, но пробовали меньше FRAGMENT_RETRY назад
    assert len(dpi.applied) == 2 and dpi.mode(spare.fingerprint) is False
    dpi.t += 5 * 3600 + 60
    _rescan(dpi)
    dpi.tick()
    assert dpi.mode(spare.fingerprint) is True and len(dpi.applied) == 3


def test_fragmented_spare_is_tried_without_it_after_a_calm_streak(dpi):
    """ТЗ R1.3 (0.1.18): сервер на дроблении пробуется без него, когда прошёл
    fragment.calm_probes проверок подряд (20) и пробыл на дроблении не меньше
    fragment.calm_hours (12 ч) — дробление тратит процессор сервера и чуть скорости. До 0.1.18 —
    раз в сутки, сколько бы проверок ни было."""
    _started(dpi)
    spare = dpi.spare()
    dpi.blocked.add(spare.probe_tag)
    _rescan(dpi)
    dpi.tick()
    dpi.tick()
    assert dpi.mode(spare.fingerprint) is True
    dpi.blocked.clear()  # провайдер перестал блокировать
    for _ in range(19):  # 19 проверок за 12 ч 40 мин — проверок мало
        dpi.t += 2400
        _rescan(dpi)
        dpi.tick()
    assert dpi.mode(spare.fingerprint) is True and dpi._calm[spare.fingerprint] == 19
    dpi.t += 2400
    _rescan(dpi)
    dpi.tick()  # двадцатая и больше 12 ч — пробуется без дробления
    assert dpi.mode(spare.fingerprint) is False
    dpi.tick()
    assert any("отвечает и без дробления ClientHello — оно выключено" in event
               for event in dpi.events())
    assert dpi.mode(spare.fingerprint) is False


def test_twenty_quick_checks_are_not_enough_without_twelve_hours(dpi):
    """И наоборот: 20 проверок подряд за пару часов — мало времени, дробление остаётся."""
    _started(dpi)
    spare = dpi.spare()
    dpi.blocked.add(spare.probe_tag)
    _rescan(dpi)
    dpi.tick()
    dpi.tick()
    dpi.blocked.clear()
    for _ in range(25):
        dpi.t += 300
        _rescan(dpi)
        dpi.tick()
    assert dpi.mode(spare.fingerprint) is True and dpi._calm[spare.fingerprint] >= 20


def test_dead_member_gives_way_to_a_spare_that_answers_only_with_fragmenting(dpi):
    """Провайдер блокирует запасные по SNI: участник умер — его место занимает запасной,
    которому шлюз сам включил дробление, и в участниках дробление у него остаётся."""
    dpi.cfg.filters.rotate_after_min = 0
    _started(dpi)
    spares = [info for info in dpi.view() if info.role == "spare"]
    dpi.blocked.update(info.probe_tag for info in spares)
    victim = dpi.tags("proxy")[0]
    dpi.set_alive(**{victim.replace("-", "_"): False})
    _rescan(dpi)
    for _ in range(6):
        dpi.tick()
        if victim not in dpi.tags("proxy"):
            break
    assert victim not in dpi.tags("proxy")
    newcomer = next(info for info in dpi.view() if info.role == "proxy"
                    and info.fingerprint in {spare.fingerprint for spare in spares})
    assert newcomer.fragment is True


def test_a_member_is_fragmented_in_place_and_mode_off_switches_nobody(dpi):
    """ТЗ R1 (0.1.18): при глушении по всей сети (ядро считает мёртвыми и других участников)
    участник, который без дробления не отвечает (CONNECT_FAIL), не списывается — ему на месте
    включают дробление ClientHello, и он остаётся в работе. Одиночный отказ при живых других —
    замена сразу (анти-ТСПУ 2.0, test_tspu). При fragment.mode = "off" не переключают никого."""
    _started(dpi)
    member = next(info for info in dpi.view() if info.role == "proxy")
    dpi.set_alive(**{
        tag.replace("-", "_"): False for tag in dpi.tags("proxy") if tag != member.tag
    })
    dpi.blocked.add(member.probe_tag)
    dpi.vetted.clear()  # первая проверка участника — снова
    _rescan(dpi)
    dpi.tick()
    assert dpi.mode(member.fingerprint) is True  # дробление на месте, без замены
    assert member.tag in dpi.tags("proxy") and member.tag not in dpi.bad_members
    assert dpi.applied[-1][1] is True  # срочно: трафик через него ждёт
    dpi.tick()  # с дроблением отвечает — так и остаётся
    assert dpi.mode(member.fingerprint) is True and member.tag in dpi.tags("proxy")
    assert any("отвечает только с дроблением ClientHello — оно включено" in event
               for event in dpi.events())
    dpi.cfg.fragment.mode = "off"
    spare = dpi.spare()
    dpi.blocked.add(spare.probe_tag)
    applied = len(dpi.applied)
    _rescan(dpi)
    dpi.tick()
    assert dpi.mode(spare.fingerprint) is False
    assert dpi._profile_wanted == {} and dpi._profile_trial == {}
    assert len(dpi.applied) >= applied


def test_engine_keeps_fragmenting_from_the_applied_config(dpi):
    _started(dpi)
    spare = dpi.spare()
    assembly = engine.assemble(
        dpi.cfg, dpi.paths, dpi.inventory, mark=None, logger=dpi.log, xray_bin=None,
        check=False, fragment={spare.fingerprint},
    )
    dpi._apply(assembly.result.config, urgent=False)
    again = engine.assemble(
        dpi.cfg, dpi.paths, dpi.inventory, mark=None, logger=dpi.log, xray_bin=None,
        check=False,
    )
    assert fragmented_fingerprints(again.result.config, dpi.inventory.nodes) == {
        spare.fingerprint}


def test_xhttp_http3_follows_the_xray_selector():
    """T02: HTTP/3 у XHTTP — только TLS с alpn ровно ["h3"]; splithttp — тот же XHTTP."""
    def stream(**extra):
        return {"streamSettings": {"security": "tls", "network": "xhttp", **extra}}

    assert fragmenting.eligible(stream(tlsSettings={"alpn": ["h2", "h3"]}))
    assert fragmenting.eligible(stream(tlsSettings={"alpn": "h3,h2"}))
    assert not fragmenting.eligible(stream(tlsSettings={"alpn": "h3"}))
    assert not fragmenting.eligible(stream(network="splithttp", tlsSettings={"alpn": ["h3"]}))
    assert fragmenting.eligible({"streamSettings": {
        "security": "reality", "network": "xhttp", "tlsSettings": {"alpn": ["h3"]}}})
    # У других транспортов alpn h3 не уводит соединение с TCP.
    assert fragmenting.eligible({"streamSettings": {
        "security": "tls", "network": "ws", "tlsSettings": {"alpn": ["h3"]}}})

    from types import SimpleNamespace

    from xgw.daemon import _over_tcp

    def node(**extra):
        return SimpleNamespace(protocol="vless", keep_tag="", outbound=stream(**extra))

    assert _over_tcp(node(tlsSettings={"alpn": ["h2", "h3"]}))
    assert not _over_tcp(node(network="splithttp", tlsSettings={"alpn": ["h3"]}))


def _xhttp_with_download_legs():
    def leg(address, **extra):
        return {"address": address, "port": 443, "network": "xhttp", "security": "tls", **extra}

    return {
        "tag": "proxy-x", "protocol": "vless",
        "streamSettings": {
            "network": "xhttp", "security": "reality",
            "xhttpSettings": {
                "downloadSettings": leg("dl.example.com"),
                "extra": {"downloadSettings": leg("dl2.example.com", security="reality")},
            },
            "splithttpSettings": {"downloadSettings": leg("127.0.0.1")},
        },
    }


def test_fragment_profile_covers_separate_xhttp_download_legs():
    """T01: отдельный канал загрузки XHTTP идёт через тот же профиль дробления и сохраняет
    метку шлюза; мост к 127.0.0.1, QUIC-канал и чужая цепочка не трогаются."""
    from xgw.generator.builder import _apply_sockopt

    outbound = _xhttp_with_download_legs()
    xhttp = outbound["streamSettings"]["xhttpSettings"]
    h3 = {"address": "h3.example.com", "network": "xhttp", "security": "tls",
          "tlsSettings": {"alpn": ["h3"]}}
    chained = {"address": "c.example.com", "security": "tls",
               "sockopt": {"dialerProxy": "chain-nl-1"}}
    xhttp["downloadSettings"]["xhttpSettings"] = {"downloadSettings": h3}
    xhttp["extra"]["downloadSettings"]["xhttpSettings"] = {"downloadSettings": chained}
    _apply_sockopt(outbound, 255)
    assert fragmenting.eligible(outbound)
    fragmenting.enable(outbound, fragmenting.SPLIT_TAG)

    stream = outbound["streamSettings"]
    assert stream["sockopt"]["dialerProxy"] == fragmenting.SPLIT_TAG
    for leg in (xhttp["downloadSettings"], xhttp["extra"]["downloadSettings"]):
        assert leg["sockopt"] == {"mark": 255, "domainStrategy": "UseIPv4",
                                  "dialerProxy": fragmenting.SPLIT_TAG}
    assert "sockopt" not in stream["splithttpSettings"]["downloadSettings"]
    assert "dialerProxy" not in h3["sockopt"]
    assert chained["sockopt"]["dialerProxy"] == "chain-nl-1"
    assert fragmenting.split_used(outbound) and not fragmenting.used(outbound)


@pytest.mark.parametrize("tag", [fragmenting.TAG, fragmenting.SPLIT_TAG, fragmenting.FINALMASK_TAG])
def test_finalmask_is_preserved_in_main_and_xhttp_download_streams(tag):
    outbound = _xhttp_with_download_legs()
    stream = outbound["streamSettings"]
    xhttp = stream["xhttpSettings"]
    mask = {"tcp": [{"type": "fragment"}]}
    stream["finalmask"] = mask
    assert not fragmenting.eligible(outbound)
    fragmenting.enable(outbound, tag)
    assert stream["finalmask"] == mask and "sockopt" not in stream

    del stream["finalmask"]
    xhttp["extra"]["downloadSettings"]["finalmask"] = mask
    fragmenting.enable(outbound, tag)
    assert fragmenting.dialer(outbound) == tag
    assert xhttp["downloadSettings"]["sockopt"]["dialerProxy"] == tag
    masked = xhttp["extra"]["downloadSettings"]
    assert masked["finalmask"] == mask and "sockopt" not in masked


def test_phone_config_drops_gateway_mark_on_download_legs():
    from xgw.generator import phone

    outbound = _xhttp_with_download_legs()
    from xgw.generator.builder import _apply_sockopt

    _apply_sockopt(outbound, 255)
    fragmenting.enable(outbound)
    phone._strip_mark(outbound)
    for leg in fragmenting.download_legs(outbound["streamSettings"]):
        assert "mark" not in (leg.get("sockopt") or {})
    assert outbound["streamSettings"]["sockopt"]["dialerProxy"] == fragmenting.TAG


def test_one_udp_path_rule_for_alternatives_and_direct_tcp_check():
    """C07: VLESS по mKCP и XHTTP-h3 — путь UDP и для выбора запасного «по другому пути», и
    для прямой TCP-проверки; XHTTP с ["h2", "h3"] — TCP в обоих местах."""
    from types import SimpleNamespace

    from xgw.daemon import Daemon, _over_tcp, _transport

    def node(fingerprint, protocol="vless", **stream):
        outbound = {"streamSettings": stream} if stream else None
        return SimpleNamespace(fingerprint=fingerprint, protocol=protocol, keep_tag="",
                               outbound=outbound)

    nodes = [
        node("tcp", network="tcp", security="reality"),
        node("kcp", network="kcp"),
        node("h3", network="xhttp", security="tls", tlsSettings={"alpn": ["h3"]}),
        node("h2h3", network="splithttp", security="tls", tlsSettings={"alpn": ["h2", "h3"]}),
        node("hy2", protocol="hysteria2"),
        node("anytls", protocol="anytls"),
    ]
    paths = {item.fingerprint: _transport(item) for item in nodes}
    assert paths == {"tcp": "tcp", "kcp": "udp", "h3": "udp", "h2h3": "tcp", "hy2": "udp",
                     "anytls": "tcp"}
    for item in nodes:
        assert not _over_tcp(item) or paths[item.fingerprint] == "tcp"
    assert [item.fingerprint for item in nodes if _over_tcp(item)] == ["tcp", "h2h3", "anytls"]

    def info(fingerprint, role):
        return SimpleNamespace(fingerprint=fingerprint, role=role, profile="xray:default")

    fake = SimpleNamespace(inventory=SimpleNamespace(nodes=nodes))
    view = [info("tcp", "proxy"), *(info(item.fingerprint, "spare") for item in nodes[1:])]
    assert Daemon._alternatives(fake, view) == {"kcp", "h3", "hy2"}
