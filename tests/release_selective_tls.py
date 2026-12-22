"""Opt-in offline Xray test. Only the TLS ClientHello can identify the destination.

Local TCP listeners model capture tags without opening a device. All egresses
terminate at separate loopback HTTPS fixtures. No CONNECT, DNS or external media.
"""

import hashlib
import http.client
import http.server
import json
import os
import socket
import ssl
import subprocess
import time
from contextlib import ExitStack

import pytest
import release_selective_loopback as policy
from test_generator import _build
from test_zapret2 import Harness

from docs.helpers.freepool_lifecycle import LOOPBACK, ports, serving, xray_running
from xgw import zapret2
from xgw.generator import builder
from xgw.watch import checks, shadow
from xgw.xraycore.api import ApiClient

# Share the binary digest, offline-only and source import guards with the CONNECT test.
local_xray = policy.xray

PAGE = "www.youtube.com"
MEDIA = "r1.googlevideo.com"
# A literal IP verifies the IP SAN and suppresses SNI, even with an encrypted Host: PAGE.
NAMES = (
    PAGE, MEDIA, "youtubei.googleapis.com", "www.youtube-nocookie.com",
    "www.example.org", "youtube.com.example.org", LOOPBACK, "assets.youtube.com",
)
SPAN = 65536
TOTAL = 4 * SPAN
FILES = {tag: hashlib.shake_256(tag.encode()).digest(TOTAL) for tag in "VYD"}


class _Origin(http.server.ThreadingHTTPServer):
    def __init__(self, tls, marker):
        super().__init__((LOOPBACK, 0), _RangeHandler)
        self.tls = tls
        self.content = FILES[marker]

    def get_request(self):
        raw, peer = super().get_request()
        raw.settimeout(5)
        try:
            return self.tls.wrap_socket(raw, server_side=True), peer
        except BaseException:
            raw.close()
            raise


class _RangeHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        start = TOTAL - SPAN if self.path == "/seek" else 0
        end = start + SPAN - 1
        observed_name = getattr(self.connection, "fixture_sni", None)
        if (self.path not in ("/start", "/seek", "/shifted")
                or self.headers.get("Range") != f"bytes={start}-{end}"
                or self.headers.get("Host") != (observed_name or PAGE)
                or self.headers.get("X-Fixture-Name") != (observed_name or LOOPBACK)):
            self.send_error(400)
            return
        if self.path == "/shifted":
            # Same length and status, wrong offset. The probe must reject the headers.
            start += 1
            end += 1
        self.send_response(206)
        self.send_header("Content-Length", str(SPAN))
        self.send_header("Content-Range", f"bytes {start}-{end}/{TOTAL}")
        self.end_headers()
        if self.path != "/shifted":
            self.wfile.write(self.server.content[start:end + 1])


def _record_sni(sock, name, context):
    sock.fixture_sni = name


def _contexts(root):
    # This one-use certificate is trusted only by the fixture client.
    cert, key = root / "origin.pem", root / "origin.key"
    names = [f"DNS:{name}" for name in NAMES if name != LOOPBACK]
    names.append(f"IP:{LOOPBACK}")
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.sni_callback = _record_sni
    client = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
             "-subj", "/CN=localhost", "-addext", "subjectAltName=" + ",".join(names),
             "-out", str(cert), "-keyout", str(key)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15,
        )
        server.load_cert_chain(cert, key)
        client.load_verify_locations(cafile=str(cert))
    finally:
        key.unlink(missing_ok=True)
        cert.unlink(missing_ok=True)
    return server, client


def _read(client, port, name, path):
    start = TOTAL - SPAN if path == "/seek" else 0
    end = start + SPAN - 1
    headers = {"Host": PAGE if name == LOOPBACK else name, "Range": f"bytes={start}-{end}"}
    headers["X-Fixture-Name"] = name
    with (
        socket.create_connection((LOOPBACK, port), timeout=5) as raw,
        client.wrap_socket(raw, server_hostname=name) as sock,
    ):
        sock.sendall(checks._request("GET", path, headers, "xgw-fixture"))
        if path == "/seek":
            # XGW probes only the prefix. Check a nonzero offset independently.
            with http.client.HTTPResponse(sock) as response:
                response.begin()
                assert response.status == 206 and response.length == SPAN
                assert response.getheader("Content-Range") == f"bytes {start}-{end}/{TOTAL}"
                body = response.read()
        else:
            result = checks._read_response(
                sock, silence=5, deadline=time.monotonic() + 10, keep_body=SPAN,
                exact_range=zapret2.PROBE_BYTES,
            )
            if path == "/shifted":
                assert not result.ok and result.status == 206
                assert result.kind == "range" and result.phase == "headers"
                return result.kind
            assert result.ok and result.range_verified and result.downloaded == SPAN
            body = result.body
    matches = [tag for tag, data in FILES.items() if body == data[start:end + 1]]
    assert len(matches) == 1, (name, path, len(body))
    return matches[0]


def _config(current, tag, listener, api_port, origins):
    inbound = next(item for item in current["inbounds"] if item["tag"] == tag)
    sniff = inbound["sniffing"]
    assert sniff["enabled"] and sniff["routeOnly"] and "tls" in sniff["destOverride"]
    config = policy._config(policy._routing(current), {tag: listener}, api_port, origins)
    # Use the generated sniffing policy with a fixed numeric destination for all names.
    config["inbounds"][0].update({
        "protocol": "tunnel", "sniffing": sniff,
        "settings": {
            "network": "tcp", "address": LOOPBACK, "port": 443,
            "allowedNetwork": "tcp", "rewriteAddress": LOOPBACK, "rewritePort": 443,
        },
    })
    return config


@pytest.mark.parametrize(("tag", "tcp_ports"), [
    ("tproxy-in", ["443"]),
    ("tun-in", ["440-450"]),
    ("tproxy-in6", ["8443"]),
])
def test_local_tls_ranges(local_xray, tmp_path, tag, tcp_ports):
    revision = os.environ["XGW_ROUTE_SET"]
    assert revision in ("reference", "candidate", "archive")
    assert zapret2.PROBE_BYTES == SPAN
    h = Harness()
    h.cfg.routing.cloudflare_tcp_ports = tcp_ports
    h.cfg.routing.direct_domains = ["full:assets.youtube.com"]
    h.cfg.zapret2.youtube_transport_probe = True
    h.cfg.zapret2.probe_urls = [
        f"https://{PAGE}/t/terms", f"https://{MEDIA}/generate_204",
    ]
    assert not zapret2.validate(h.cfg) and zapret2.configured(h.cfg)
    _, _, nodes = _build()
    h.current = builder.build(
        h.cfg, builder.Selection(members=nodes.members), hosts={}, probe_password="P" * 32,
        ipv6=True, containers_tun=True,
    ).config
    h.step(0)
    assert not zapret2.active(h.current)
    server, client = _contexts(tmp_path)
    with ExitStack() as stack:
        origins = {
            out: stack.enter_context(serving(_Origin(server, marker)))
            for out, marker in (("proxy-local", "V"), (zapret2.OUT, "Y"), ("direct", "D"))
        }
        api_port, listener = ports(2)
        before = _config(h.current, tag, listener, api_port, origins)
        proc = stack.enter_context(xray_running(local_xray, tmp_path, "tls", before, api_port))
        shadow._wait_port(listener, time.monotonic() + 6, proc)
        api = ApiClient(local_xray, server=f"{LOOPBACK}:{api_port}", timeout=5)

        def observe():
            assert proc.poll() is None
            return {
                path: "".join(_read(client, listener, name, path) for name in NAMES)
                for path in ("/start", "/seek")
            }

        initial = observe()
        h.step(1)
        assert zapret2.active(h.current) and not zapret2.standalone(h.current)
        selected = _config(h.current, tag, listener, api_port, origins)
        policy._change(api, before, selected)
        enabled = observe()
        rejected = _read(client, listener, MEDIA, "/shifted")
        h.runtime.up = False
        h.step(2)
        assert not zapret2.active(h.current) and h.controller.view["reason"] == "worker_down"
        restored = _config(h.current, tag, listener, api_port, origins)
        assert restored == before
        policy._change(api, selected, restored)
        fallback = observe()
        assert proc.poll() is None
    assert proc.poll() is not None
    print("TLS_RANGE", json.dumps({
        "revision": revision, "tag": tag, "before": initial, "active": enabled,
        "fallback": fallback, "shifted": rejected, "changes": 2, "stopped": True,
    }), flush=True)
    baseline = "VVVVVVVD"
    old = revision == "reference" and tag != "tproxy-in6"
    for path in ("/start", "/seek"):
        assert initial[path] == fallback[path] == baseline
        assert enabled[path] == (baseline if old else "YYYYVVVD")
