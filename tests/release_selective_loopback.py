"""Opt-in Xray policy test in an offline VM, with every destination mapped to loopback.

HTTP CONNECT carries the original hostname and port to the router. No external DNS,
capture, packet processing, subscriptions or media requests are needed. The listeners
stand in for inbound tags only. This does not measure video playback or TLS sniffing.
"""

import hashlib
import json
import os
import socket
import time
from contextlib import ExitStack
from pathlib import Path

import pytest
from test_generator import _build
from test_zapret2 import Harness

from docs.helpers.freepool_lifecycle import (
    LOOPBACK,
    EchoServer,
    exchange,
    ports,
    serving,
    xray_running,
)
from xgw import zapret2
from xgw.generator import builder, diff
from xgw.watch import shadow
from xgw.xraycore.api import ApiClient

XRAY_SHA256 = "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"
TAGS = ("tproxy-in", "tproxy-in6", "tun-in", "http-in", "socks-in")
# Four selected names, seven subscription controls and an explicit direct exception.
REQUESTS = (
    ("tproxy-in", "www.youtube.com", 443),
    ("tproxy-in6", "r1.googlevideo.com", 443),
    ("tun-in", "youtubei.googleapis.com", 443),
    ("tun-in", "www.youtube-nocookie.com", 443),
    ("tproxy-in", "www.example.org", 443),
    ("tproxy-in6", "notyoutube.com", 443),
    ("tun-in", "youtube.com.example.org", 443),
    ("http-in", "www.youtube.com", 443),
    ("socks-in", "r1.googlevideo.com", 443),
    ("tproxy-in", "www.youtube.com", 8443),
    ("tun-in", "r1.googlevideo.com", 80),
    ("tproxy-in", "assets.youtube.com", 443),
)


@pytest.fixture(scope="module")
def xray():
    binary = Path(os.environ["XGW_XRAY_BIN"])
    assert binary.is_absolute() and os.geteuid() != 0
    assert {name for _, name in socket.if_nameindex()} == {"lo"}
    with binary.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == XRAY_SHA256
    source = Path(__file__).resolve().parents[1] / "src/xgw"
    assert Path(zapret2.__file__).resolve() == source / "zapret2.py"
    assert Path(builder.__file__).resolve() == source / "generator/builder.py"
    return binary


def _routing(config):
    # Keep generated client TCP rules in their exact order. No IP, DNS, service probes
    # or observatory are involved. A single subscription marker makes selection deterministic.
    rules = []
    for rule in config["routing"]["rules"]:
        if "ip" in rule or rule.get("outboundTag") == "dns-out":
            continue
        if "inboundTag" in rule and not set(rule["inboundTag"]).intersection(TAGS):
            continue
        rules.append(rule)
    assert rules[-1]["balancerTag"] == builder.BALANCER_TAG
    return {
        "domainStrategy": "AsIs",
        "rules": rules,
        "balancers": [{"tag": builder.BALANCER_TAG, "selector": ["proxy-"],
                       "strategy": {"type": "random"}}],
    }


def _config(routing, listeners, api_port, origins):
    return {
        "log": {"loglevel": "warning"},
        "api": {"tag": "api", "listen": f"{LOOPBACK}:{api_port}", "services": ["RoutingService"]},
        "inbounds": [
            {"tag": tag, "listen": LOOPBACK, "port": port, "protocol": "http"}
            for tag, port in listeners.items()
        ],
        "outbounds": [
            {"tag": "block", "protocol": "blackhole"},
            *({"tag": tag, "protocol": "freedom", "settings": {"redirect": f"{LOOPBACK}:{port}"}}
              for tag, port in origins.items()),
        ],
        "routing": routing,
    }


def _marker(port, host, target_port):
    address = f"{host}:{target_port}"
    with socket.create_connection((LOOPBACK, port), timeout=5) as client:
        client.sendall(f"CONNECT {address} HTTP/1.1\r\nHost: {address}\r\n\r\n".encode("ascii"))
        with client.makefile("rb", buffering=0) as response:
            assert b" 200 " in response.readline(200)
            for _ in range(32):
                line = response.readline(1024)
                assert line
                if line == b"\r\n":
                    break
            else:
                pytest.fail("incomplete CONNECT response")
        reply = exchange(client)
        assert reply in (b"Vx", b"Yx", b"Dx")
        return chr(reply[0])


def _change(api, previous, current):
    delta = diff.diff_configs(previous, current)
    assert not delta.restart_reasons and delta.plan is not None
    assert diff.apply_plan(api, delta.plan) == ["adrules: routing"]


@pytest.mark.parametrize(("case", "tcp_ports"), [
    ("SINGLE", ["443"]),
    ("RANGE", ["2053", "440-450", "8443"]),
    ("CONTROL", ["2053", "8443"]),
])
def test_local_policy_switch(xray, tmp_path, case, tcp_ports):
    revision = os.environ["XGW_ROUTE_SET"]
    assert revision in ("reference", "candidate", "archive")
    h = Harness()
    h.cfg.routing.cloudflare_tcp_ports = tcp_ports
    h.cfg.routing.direct_domains = ["full:assets.youtube.com"]
    h.cfg.zapret2.youtube_transport_probe = True
    h.cfg.zapret2.probe_urls = [
        "https://www.youtube.com/t/terms", "https://r1.googlevideo.com/generate_204",
    ]
    assert not zapret2.validate(h.cfg) and zapret2.configured(h.cfg)
    _, _, nodes = _build()
    h.current = builder.build(
        h.cfg, builder.Selection(members=nodes.members), hosts={}, probe_password="P" * 32,
    ).config
    h.step(0)
    assert not zapret2.active(h.current)
    with ExitStack() as stack:
        origins = {
            tag: stack.enter_context(serving(EchoServer(marker)))
            for tag, marker in (("proxy-local", b"V"), (zapret2.OUT, b"Y"), ("direct", b"D"))
        }
        api_port, *local = ports(1 + len(TAGS))
        listeners = dict(zip(TAGS, local, strict=True))
        before = _config(_routing(h.current), listeners, api_port, origins)
        proc = stack.enter_context(xray_running(xray, tmp_path, "policy", before, api_port))
        deadline = time.monotonic() + 6
        for port in listeners.values():
            shadow._wait_port(port, deadline, proc)
        api = ApiClient(xray, server=f"{LOOPBACK}:{api_port}", timeout=5)

        def observe():
            assert proc.poll() is None
            return "".join(_marker(listeners[tag], host, port) for tag, host, port in REQUESTS)

        initial = observe()
        h.step(1)  # Harness supplies a successful probe. Only the router is real.
        assert zapret2.active(h.current) and not zapret2.standalone(h.current)
        selected = _config(_routing(h.current), listeners, api_port, origins)
        _change(api, before, selected)
        enabled = observe()
        h.runtime.up = False
        h.step(2)
        assert not zapret2.active(h.current) and h.controller.view["reason"] == "worker_down"
        restored = _config(_routing(h.current), listeners, api_port, origins)
        assert restored == before
        _change(api, selected, restored)
        fallback = observe()
        assert proc.poll() is None
    assert proc.poll() is not None
    print("POLICY", json.dumps({
        "revision": revision, "case": case, "before": initial,
        "active": enabled, "fallback": fallback, "changes": 2, "stopped": True,
    }), flush=True)
    baseline = "V" * 11 + "D"
    assert initial == fallback == baseline
    # The historical implementation put a broad subscription rule before selected HTTPS.
    shadowed = revision == "reference" and case in ("SINGLE", "RANGE")
    assert enabled == (baseline if shadowed else "YYYY" + "V" * 7 + "D")
