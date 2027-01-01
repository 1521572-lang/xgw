"""Интеграционный тест Xray API на живом процессе.

Запускается только при XGW_XRAY_BIN=<путь к xray> (dev/стенд), поднимает
реальный Xray с api/metrics и прогоняет ado/adi/adrules/rmo/rmi/bi/lso/lsi.
Подтверждает фактический синтаксис CLI (пункт «проверить на месте», раздел 4).
"""

import base64
import copy
import datetime
import hashlib
import json
import os
import time
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from ports import free_port

from docs.helpers import xray_restart_sections
from docs.helpers.freepool_lifecycle import (
    EchoServer,
    connect_proxy,
    exchange,
    ports,
    routing_config,
    serving,
)
from docs.helpers.singbox_loopback_handoff import https_origin
from xgw.apply.applier import Applier
from xgw.config import Config
from xgw.generator import builder
from xgw.generator import singbox as sb
from xgw.paths import Paths, atomic_write_json
from xgw.xraycore import metrics
from xgw.xraycore.api import ApiClient, ApiError, BalancerInfo, parse_balancer_info
from xgw.xraycore.service import ProcessXrayService

XRAY_BIN = os.environ.get("XGW_XRAY_BIN", "")

pytestmark = pytest.mark.skipif(
    not XRAY_BIN or not Path(XRAY_BIN).exists(),
    reason="нет XGW_XRAY_BIN — интеграционный тест API пропущен",
)

FAKE_PBK = base64.urlsafe_b64encode(b"\x11" * 32).rstrip(b"=").decode()


def _outbound(tag: str, port: int) -> dict:
    return {
        "tag": tag,
        "protocol": "vless",
        "settings": {
            "vnext": [
                {
                    "address": "127.0.0.1",
                    "port": port,
                    "users": [
                        {
                            "id": "11111111-2222-3333-4455-666666666661",
                            "encryption": "none",
                        }
                    ],
                }
            ]
        },
        "streamSettings": {"network": "tcp", "security": "reality",
                           "realitySettings": {"serverName": "www.example.org",
                                               "publicKey": FAKE_PBK}},
    }


@pytest.fixture(scope="module")
def runtime(tmp_path_factory):
    api_port, metrics_port, socks_port = free_port(), free_port(), free_port()
    config = {
        "log": {"loglevel": "warning"},
        "api": {
            "tag": "api",
            "listen": f"127.0.0.1:{api_port}",
            "services": ["HandlerService", "RoutingService", "StatsService"],
        },
        "inbounds": [
            {"tag": "socks-in", "protocol": "socks", "listen": "127.0.0.1",
             "port": socks_port, "settings": {"udp": False}},
        ],
        "outbounds": [
            _outbound("proxy-test-aaaa", 443),
            _outbound("proxy-test-bbbb", 443),
            {"tag": "direct", "protocol": "freedom"},
        ],
        "routing": {
            "rules": [{"type": "field", "network": "tcp,udp", "outboundTag": "direct"}],
            "balancers": [
                {"tag": "auto", "selector": ["proxy-"], "strategy": {"type": "random"}},
                {"tag": "empty", "selector": ["missing-"], "strategy": {"type": "random"}},
            ],
        },
    }
    _ = metrics_port
    config_path = tmp_path_factory.mktemp("xgw-itest") / "config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    service = ProcessXrayService(Path(XRAY_BIN), config_path, grace=10)
    service.start()
    client = ApiClient(Path(XRAY_BIN), server=f"127.0.0.1:{api_port}", timeout=5)
    # ждём готовности API
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            client.balancer_info("auto")
            break
        except ApiError:
            time.sleep(0.3)
    else:
        service.stop()
        pytest.fail("API не поднялся за 10 с")
    yield client
    service.stop()


@pytest.mark.parametrize("suppress", [True, False])
@pytest.mark.parametrize("strategy", ["UseIP", "UseIPv4"])
def test_xray_intercepted_dns_rejects_non_address_queries_locally(tmp_path, suppress, strategy):
    import socket
    import struct

    from links import VLESS_REALITY

    from docs.helpers.freepool_lifecycle import xray_running
    from xgw.fetch import _dns_query
    from xgw.generator import builder
    from xgw.model import raw_to_node
    from xgw.parsers.common import parse_links_text

    cfg = Config()
    cfg.dns.query_strategy = strategy
    cfg.dns.suppress_doh_discovery = suppress
    loopback = "127.0.0.1"
    hosts = dict.fromkeys(
        ("ready.example.test", "_dns.resolver.arpa", "use-application-dns.net"),
        ("192.0.2.17", "2001:db8::17"),
    )
    raws, _, _ = parse_links_text(VLESS_REALITY, "fixture")
    selection = builder.select_nodes([raw_to_node(raws[0], "fixture")], cfg)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as upstream:
        upstream.bind((loopback, 0))
        upstream_port = upstream.getsockname()[1]
        cfg.dns.proxy_servers = cfg.dns.direct_servers = [f"{loopback}:{upstream_port}"]
        generated = builder.build(cfg, selection, hosts=hosts).config
        outbound = next(item for item in generated["outbounds"] if item["tag"] == "dns-out")
        port = free_port()
        config = {
            "dns": generated["dns"],
            "inbounds": [{
                "tag": "dns-in", "protocol": "tunnel", "listen": loopback, "port": port,
                "settings": {"address": loopback, "port": upstream_port, "network": "tcp,udp"},
            }],
            "outbounds": [outbound],
        }
        with (
            xray_running(Path(XRAY_BIN).resolve(), tmp_path, "dns-policy", config, port),
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client,
        ):
            client.connect((loopback, port))
            client.settimeout(0.25)
            query = _dns_query("ready.example.test")
            deadline = time.monotonic() + 4
            while True:
                try:
                    client.send(query)
                    assert client.recv(4096)[:2] == query[:2]
                    break
                except (ConnectionRefusedError, TimeoutError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.02)
            client.settimeout(2)
            for name, qtype, rcode in (
                ("use-application-dns.net", 1, 3 if suppress else 0),
                ("_dns.resolver.arpa", 28, 3 if suppress else 0),
                ("_dns.resolver.arpa", 64, 5),
                ("generic.example.test", 65, 5),
                ("generic.example.test", 16, 5),
                ("generic.example.test", 15, 5),
                ("generic.example.test", 33, 5),
                ("17.2.0.192.in-addr.arpa", 12, 5),
            ):
                query = _dns_query(name, qtype)
                client.send(query)
                reply = client.recv(4096)
                assert reply[:2] == query[:2]
                flags, _, answers = struct.unpack_from(">HHH", reply, 2)
                expects_answer = rcode == 0 and (qtype == 1 or strategy == "UseIP")
                assert (flags & 15, answers) == (rcode, int(expects_answer)), (name, qtype)
        upstream.setblocking(False)
        with pytest.raises(BlockingIOError):
            upstream.recv(4096)


@pytest.mark.parametrize(("setting", "ipv6", "aaaa"), [
    ("auto", False, False), ("auto", True, True), ("UseIPv4", True, False),
    ("UseIP", False, True), ("PreferIPv4", False, True), ("AsIs", False, True),
], ids=["auto-v4", "auto-dual", "explicit-v4", "explicit-dual", "legacy-prefer", "legacy-asis"])
def test_xray_dns_query_strategy_on_loopback(tmp_path, setting, ipv6, aaaa):
    import ipaddress
    import socket
    import socketserver
    import struct

    from links import VLESS_REALITY

    from docs.helpers.freepool_lifecycle import xray_running
    from xgw.fetch import _dns_query, _skip_name
    from xgw.generator import builder
    from xgw.model import raw_to_node
    from xgw.parsers.common import parse_links_text

    loopback = "127.0.0.1"
    records = {1: ipaddress.ip_address("192.0.2.17"), 28: ipaddress.ip_address("2001:db8::17")}
    requested = []

    class DnsServer(socketserver.BaseRequestHandler):
        def handle(self):
            query, sock = self.request
            question = _skip_name(query, 12)
            qtype = struct.unpack_from(">H", query, question)[0]
            requested.append(qtype)
            data = records[qtype].packed
            header = query[:2] + struct.pack(">HHHHH", 0x8180, 1, 1, 0, 0)
            answer = b"\xc0\x0c" + struct.pack(">HHIH", qtype, 1, 30, len(data)) + data
            sock.sendto(header + query[12:question + 4] + answer, self.client_address)

    with serving(socketserver.UDPServer((loopback, 0), DnsServer)) as upstream:
        cfg = Config()
        cfg.dns.query_strategy = setting
        cfg.dns.proxy_servers = [f"{loopback}:{upstream}"]
        cfg.routing.direct_domains = []
        raw, _, _ = parse_links_text(VLESS_REALITY, "fixture")
        selection = builder.select_nodes([raw_to_node(raw[0], "fixture")], cfg)
        generated = builder.build(cfg, selection, hosts={}, ipv6=ipv6).config
        port = free_port()
        config = {
            "dns": generated["dns"],
            "inbounds": [{
                "tag": "dns-in", "protocol": "dokodemo-door", "listen": loopback, "port": port,
                "settings": {"address": loopback, "port": upstream, "network": "tcp,udp"},
            }],
            "outbounds": [{"tag": "direct", "protocol": "freedom"},
                          {"tag": "dns-out", "protocol": "dns"}],
            "routing": {
                "domainStrategy": generated["routing"]["domainStrategy"],
                "rules": [{"type": "field", "inboundTag": ["dns-in"], "outboundTag": "dns-out"}],
            },
        }
        with xray_running(Path(XRAY_BIN).resolve(), tmp_path, "dns-strategy", config, port):
            # The TCP readiness check can finish before Xray binds UDP.
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ready:
                ready.connect((loopback, port))
                ready.settimeout(0.25)
                query = _dns_query("ready.example.test")
                deadline = time.monotonic() + 4
                while True:
                    try:
                        ready.send(query)
                        assert ready.recv(4096)[:2] == query[:2]
                        break
                    except (ConnectionRefusedError, TimeoutError):
                        if time.monotonic() >= deadline:
                            raise
                        time.sleep(0.02)
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.settimeout(4)
                client.connect((loopback, port))
                for qtype in records:
                    query = _dns_query(f"type-{qtype}.example.test", qtype)
                    client.send(query)
                    reply = client.recv(4096)
                    assert reply[:2] == query[:2]
                    expected = qtype == 1 or aaaa
                    assert struct.unpack_from(">H", reply, 6)[0] == int(expected)
                    if expected:
                        offset = _skip_name(reply, _skip_name(reply, 12) + 4)
                        kind, cls, _, size = struct.unpack_from(">HHIH", reply, offset)
                        assert (kind, cls) == (qtype, 1)
                        assert reply[offset + 10:offset + 10 + size] == records[qtype].packed
        assert set(requested) == ({1, 28} if aaaa else {1})


def test_balancer_info(runtime):
    info = runtime.balancer_info("auto")
    assert isinstance(info, str) and info.strip()
    initial = parse_balancer_info(info)
    assert set(initial.selects) == {"proxy-test-aaaa", "proxy-test-bbbb"}
    assert runtime.balancer_state("auto") == initial
    assert runtime.balancer_state("empty") == BalancerInfo(None, ())
    assert runtime.balancer_state("empty") == parse_balancer_info(runtime.balancer_info("empty"))

    runtime.pin("auto", "proxy-test-bbbb")
    try:
        pinned = BalancerInfo("proxy-test-bbbb", initial.selects)
        assert runtime.balancer_state("auto") == pinned
        assert parse_balancer_info(runtime.balancer_info("auto")) == pinned
    finally:
        runtime.unpin("auto")
    assert runtime.balancer_state("auto") == initial


def test_freepool_pin_generation_with_real_xray_restart(tmp_path):
    from test_freepool_traffic import _daemon

    tag = "pool-de-aaaa"
    api_port, socks_port = free_port(), free_port()
    config = {
        "log": {"loglevel": "warning"},
        "api": {
            "tag": "api",
            "listen": f"127.0.0.1:{api_port}",
            "services": ["RoutingService"],
        },
        "inbounds": [{
            "tag": "socks-in", "protocol": "socks", "listen": "127.0.0.1",
            "port": socks_port,
        }],
        "outbounds": [{"tag": tag, "protocol": "blackhole"}],
        "routing": {
            "rules": [{"type": "field", "network": "tcp,udp", "balancerTag": "pool"}],
            "balancers": [{"tag": "pool", "selector": ["pool-"],
                           "strategy": {"type": "random"}}],
        },
    }
    paths = Paths(tmp_path)
    paths.ensure()
    atomic_write_json(paths.xray_config_file, config)
    config_before = paths.xray_config_file.read_bytes()
    mtime = paths.xray_config_file.stat().st_mtime_ns

    binary = Path(XRAY_BIN)
    service = ProcessXrayService(binary, paths.xray_config_file)
    api = ApiClient(binary, server=f"127.0.0.1:{api_port}", timeout=3)
    daemon = _daemon(paths)
    daemon.api, daemon.service = api, service

    def wait_for_override() -> str | None:
        deadline = time.monotonic() + 10
        while True:
            try:
                return api.balancer_state("pool").override
            except ApiError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.1)

    try:
        service.start()
        assert wait_for_override() is None
        live = {tag: {"alive": True}}
        daemon._pool_step(config, live)
        assert api.balancer_state("pool").override == tag
        first_run = daemon._pool_pin_generation
        assert first_run is not None
        first_events = list(daemon.events)

        service.restart()
        assert wait_for_override() is None
        assert daemon._pool_pin_generation == first_run
        daemon._pool_step(config, {})
        assert api.balancer_state("pool").override is None
        daemon._pool_step(config, live)

        assert api.balancer_state("pool").override == tag
        assert daemon._pool_pin_generation not in (first_run, None)
        assert daemon._pool_traffic["tag"] == tag
        assert daemon.events == first_events
        assert paths.xray_config_file.read_bytes() == config_before
        assert paths.xray_config_file.stat().st_mtime_ns == mtime
    finally:
        service.stop()


def test_socks_bridge_matches_uses_real_handler_settings(runtime):
    tag = "bridge-contract"
    password = "test-account"
    outbound = sb.bridge_outbound(22001, "d", password) | {"tag": tag}
    runtime.add_outbounds([outbound])
    try:
        assert runtime.socks_bridge_matches(tag, 22001, "xgw-d", password)
        assert not runtime.socks_bridge_matches(tag, 22002, "xgw-d", password)
        assert not runtime.socks_bridge_matches(tag, 22001, "xgw-d", "wrong-password")
        assert not runtime.socks_bridge_matches("direct", 22001, "xgw-d", password)
    finally:
        runtime.remove_outbound(tag)


def test_add_and_remove_outbound_and_inbound(runtime):
    runtime.add_outbounds([_outbound("proxy-test-cccc", 8443)])
    listing = runtime.list_outbounds()
    assert "proxy-test-cccc" in listing
    assert "proxy-test-cccc" in runtime.handler_tags("outbound")

    probe = {
        "tag": "probe-test-cccc",
        "protocol": "http",
        "listen": "127.0.0.1",
        "port": free_port(),
        "settings": {"accounts": [{"user": "xgw", "pass": "x" * 32}]},
    }
    runtime.add_inbounds([probe])
    assert "probe-test-cccc" in runtime.list_inbounds()
    assert "probe-test-cccc" in runtime.handler_tags("inbound")

    runtime.remove_outbound("proxy-test-cccc")
    assert "proxy-test-cccc" not in runtime.list_outbounds()
    assert "proxy-test-cccc" not in runtime.handler_tags("outbound")
    runtime.remove_inbound("probe-test-cccc")
    assert "probe-test-cccc" not in runtime.list_inbounds()
    assert "probe-test-cccc" not in runtime.handler_tags("inbound")


def test_adrules_replaces_routing(runtime):
    routing = {
        "rules": [
            {
                "type": "field",
                "ruleTag": "xgw-test-direct",
                "inboundTag": ["socks-in"],
                "outboundTag": "direct",
            }
        ],
        "balancers": [
            {"tag": "auto", "selector": ["proxy-"], "strategy": {"type": "random"},
             "fallbackTag": "proxy-test-aaaa"}
        ],
    }
    runtime.replace_routing(routing)
    rules = runtime._run("lsrules")
    # adrules заменил правила: наш ruleTag виден, балансировщик жив
    assert "xgw-test-direct" in rules
    assert runtime.balancer_info("auto").strip()


@pytest.mark.parametrize("scenario", [
    "success", "candidate_lost", "rollback_lost", "baseline_lost", "input_changed", "pair_changed",
])
def test_xray_metrics_migration_restart_and_rollback(monkeypatch, scenario):
    binary = Path(XRAY_BIN).resolve()
    api_port, proxy_port, metrics_port = ports(3)
    cfg = Config()
    cfg.zapret2.mode = "standalone"
    # A long pytest temporary path can exceed the Unix socket path limit.
    with TemporaryDirectory(prefix="xgw-it-", dir="/tmp") as root, ExitStack() as stack:
        paths = Paths(Path(root))
        paths.ensure()
        paths.xray_metrics_socket.parent.mkdir()
        origin = stack.enter_context(serving(EchoServer(b"A")))
        baseline = routing_config(proxy_port, api_port, "fixture-origin", origin)
        baseline["metrics"] = {"tag": metrics.TAG, "listen": f"127.0.0.1:{metrics_port}"}
        baseline["stats"] = {}
        projected = builder.build(
            cfg, builder.Selection(), hosts={}, ipv6=False,
            metrics_socket=paths.xray_metrics_socket,
        ).config
        desired = xray_restart_sections.staged_config(
            baseline, projected, paths.xray_metrics_socket,
        )
        original = json.dumps(baseline, indent=2).replace("\n", "\r\n").encode("utf-8")
        paths.xray_config_file.write_bytes(original)
        paths.config_file.write_text("", encoding="utf-8")
        monkeypatch.setattr(xray_restart_sections, "_project", lambda _paths, _cfg: desired)
        pair = paths.root / "pair"
        xray_restart_sections.export_rehearsal(paths, pair)
        manifest_sha256 = hashlib.sha256((pair / "configs.sha256").read_bytes()).hexdigest()

        service = ProcessXrayService(binary, paths.xray_config_file)
        stack.callback(service.stop)
        api = ApiClient(binary, server=f"127.0.0.1:{api_port}", timeout=3)
        applier = Applier(cfg, paths, api, service, xray_bin=binary, wait_seconds=10)

        def assert_runtime(endpoint):
            assert service.is_active()
            assert not paths.api_dirty_file.exists()
            applied = json.loads(paths.xray_config_file.read_bytes())
            assert metrics.applied_endpoint(applied, paths.xray_metrics_socket) == endpoint
            assert isinstance(metrics.fetch_applied(paths).get("stats"), dict)
            with connect_proxy(proxy_port, origin) as flow:
                assert exchange(flow) == b"Ax"

        endpoints = []
        reformatted = original.replace(b"\r\n", b"\n")

        def verify_traffic():
            current = json.loads(paths.xray_config_file.read_bytes())
            endpoint = metrics.applied_endpoint(current, paths.xray_metrics_socket)
            assert_runtime(endpoint)
            endpoints.append(endpoint)
            if scenario == "input_changed":
                paths.xray_config_file.write_bytes(reformatted)
            if scenario == "pair_changed":
                configs = xray_restart_sections._read_rehearsal(pair)
                configs["candidate.json"] += b"\n"
                (pair / "candidate.json").write_bytes(configs["candidate.json"])
                (pair / "configs.sha256").write_bytes(
                    xray_restart_sections._rehearsal_manifest(configs),
                )
            if scenario == "rollback_lost":
                return len(endpoints) == 1
            return scenario != "baseline_lost" and not (
                scenario == "candidate_lost" and endpoint == paths.xray_metrics_socket
            )

        if scenario == "success":
            with pytest.raises(
                xray_restart_sections.ProjectionError, match="WINDOW_METRICS_UNCONFIRMED",
            ):
                xray_restart_sections.verify_window_result(
                    paths, pair, expected_state="baseline", require_metrics=True,
                    manifest_sha256=manifest_sha256,
                )
        service.start()
        original_process = service._proc
        if scenario == "input_changed":
            with pytest.raises(xray_restart_sections.ProjectionError, match="BASELINE_CHANGED"):
                xray_restart_sections.apply_rehearsal(
                    applier, pair, path_ready=verify_traffic, manifest_sha256=manifest_sha256,
                )
            assert paths.xray_config_file.read_bytes() == reformatted
            assert endpoints == [metrics_port] and service._proc is original_process
            assert not paths.last_good_file.exists()
            return

        if scenario == "pair_changed":
            with pytest.raises(
                xray_restart_sections.ProjectionError, match="PAIR_MANIFEST_PIN_MISMATCH",
            ):
                xray_restart_sections.apply_rehearsal(
                    applier, pair, path_ready=verify_traffic, manifest_sha256=manifest_sha256,
                )
            assert endpoints == [metrics_port] and service._proc is original_process
            assert paths.xray_config_file.read_bytes() == original
            assert not paths.last_good_file.exists()
            return

        outcome = xray_restart_sections.apply_rehearsal(
            applier, pair, path_ready=verify_traffic, manifest_sha256=manifest_sha256,
        )
        if scenario == "baseline_lost":
            assert outcome.mode == "rejected" and outcome.detail == "BASELINE_TRAFFIC_UNCONFIRMED"
            assert endpoints == [metrics_port] and service._proc is original_process
            assert paths.xray_config_file.read_bytes() == original
            assert not paths.last_good_file.exists()
            return

        assert service._proc is not original_process
        assert paths.last_good_file.read_bytes() == original
        if scenario == "candidate_lost":
            assert outcome.mode == "rollback" and outcome.detail == "CANDIDATE_TRAFFIC_UNCONFIRMED"
            assert endpoints == [metrics_port, paths.xray_metrics_socket, metrics_port]
        elif scenario == "rollback_lost":
            assert outcome.mode == "failed" and outcome.detail == "ROLLBACK_TRAFFIC_UNCONFIRMED"
            assert endpoints == [metrics_port, paths.xray_metrics_socket, metrics_port]
        else:
            assert outcome.mode == "restart", outcome
            assert endpoints == [metrics_port, paths.xray_metrics_socket]
            assert xray_restart_sections.verify_window_result(
                paths, pair, expected_state="candidate", require_metrics=True,
                manifest_sha256=manifest_sha256,
            ) == {"state": "candidate", "metrics_transport": "unix", "metrics": "confirmed"}
            assert applier.rollback("runtime rehearsal").mode == "rollback"
        assert paths.xray_config_file.read_bytes() == original
        assert xray_restart_sections.verify_window_result(
            paths, pair, expected_state="baseline", require_metrics=True,
            manifest_sha256=manifest_sha256,
        ) == {"state": "baseline", "metrics_transport": "tcp", "metrics": "confirmed"}
        assert_runtime(metrics_port)


def test_window_https_uses_applied_xray_ingress(tmp_path, monkeypatch):
    binary = Path(XRAY_BIN).resolve()
    paths = Paths(tmp_path)
    paths.ensure()
    cfg = Config()
    api_port, cfg.xray.http_port = ports(2)
    with ExitStack() as stack:
        origin = https_origin(tmp_path, stack, monkeypatch)
        cfg.probe.trace_url = f"https://127.0.0.1:{origin}/trace"
        applied = routing_config(cfg.xray.http_port, api_port, "fixture-origin", origin)
        applied["inbounds"][0]["tag"] = "http-in"
        applied["routing"]["rules"][0]["inboundTag"] = ["http-in"]
        atomic_write_json(paths.xray_config_file, applied)
        service = ProcessXrayService(binary, paths.xray_config_file)
        stack.callback(service.stop)
        service.start()
        assert xray_restart_sections.window_https(paths, cfg)
        monkeypatch.delenv("SSL_CERT_FILE")
        assert not xray_restart_sections.window_https(paths, cfg)
        monkeypatch.setenv("SSL_CERT_FILE", str(tmp_path / "https.pem"))
        service.stop()
        assert not xray_restart_sections.window_https(paths, cfg)


@pytest.mark.parametrize("interruption", ["before_disk", "after_disk"])
def test_apply_recovers_interrupted_commit_with_current_config(tmp_path, monkeypatch, interruption):
    binary = Path(XRAY_BIN)
    api_port, proxy_port = free_port(), free_port()
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.apply.restart_window = "03:00-03:30"
    with ExitStack() as stack:
        origin_a = stack.enter_context(serving(EchoServer(b"A")))
        origin_b = stack.enter_context(serving(EchoServer(b"B")))
        current = routing_config(proxy_port, api_port, "proxy-first", origin_a)
        extra = {"tag": "proxy-second", "protocol": "freedom",
                 "settings": {"redirect": f"127.0.0.1:{origin_b}"}}
        current["outbounds"].append(extra)
        desired = copy.deepcopy(current)
        desired["routing"]["rules"][0]["outboundTag"] = "proxy-second"
        atomic_write_json(paths.xray_config_file, current)
        api = ApiClient(binary, server=f"127.0.0.1:{api_port}", timeout=3)
        service = ProcessXrayService(binary, paths.xray_config_file)
        stack.callback(service.stop)
        service.start()
        before = service._proc
        applier = Applier(cfg, paths, api, service, xray_bin=binary,
                          now_fn=lambda: datetime.time(12, 0), wait_seconds=5)
        promote = applier._promote

        def interrupt(config, **kwargs):
            assert paths.api_dirty_file.is_file()
            if interruption == "after_disk":
                promote(config, **kwargs)
            raise OSError("injected interruption")

        with connect_proxy(proxy_port, origin_a) as flow:
            assert exchange(flow) == b"Ax"
        with monkeypatch.context() as inject:
            inject.setattr(applier, "_promote", interrupt)
            with pytest.raises(OSError, match="injected interruption"):
                applier.apply(desired)
        on_disk = current if interruption == "before_disk" else desired
        assert json.loads(paths.xray_config_file.read_bytes()) == on_disk
        assert paths.api_dirty_file.is_file()
        assert service._proc is before and service.is_active()
        with connect_proxy(proxy_port, origin_a) as flow:
            assert exchange(flow) == b"Bx"

        assert applier.apply(on_disk).mode == "restart_deferred"
        assert json.loads(paths.pending_config_file.read_bytes()) == on_disk
        assert paths.api_dirty_file.is_file() and service._proc is before
        applier.now_fn = lambda: datetime.time(3, 15)
        assert applier.apply(on_disk).mode == "restart"
        assert service._proc is not before and service.is_active()
        assert not paths.api_dirty_file.exists() and not paths.pending_config_file.exists()
        if interruption == "after_disk":
            assert json.loads(paths.last_good_file.read_bytes()) == current
        with connect_proxy(proxy_port, origin_a) as flow:
            assert exchange(flow) == (b"Ax" if interruption == "before_disk" else b"Bx")
