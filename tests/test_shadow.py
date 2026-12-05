"""Контракты теневой пробы и проверки отдельного Xray на loopback."""

import json
import os
import socket
import stat
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from xgw.config import Config
from xgw.watch import shadow

XRAY_BIN = os.environ.get("XGW_XRAY_BIN", "")


class _Origin(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"x" * 4096
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


@pytest.fixture
def origin():
    origin = ThreadingHTTPServer(("127.0.0.1", 0), _Origin)
    server = threading.Thread(target=origin.serve_forever, daemon=True)
    server.start()
    try:
        yield origin.server_address[1]
    finally:
        origin.shutdown()
        origin.server_close()
        server.join()


@pytest.mark.skipif(not XRAY_BIN or os.geteuid() == 0,
                    reason="нужен непривилегированный запуск с XGW_XRAY_BIN")
def test_shadow_xray_answers_a_scan_and_stops(tmp_path, origin):
    cfg = Config()
    outbound = shadow.outbound_for({"protocol": "freedom", "settings": {}}, cfg)
    assert outbound is not None and outbound["tag"] == "shadow"
    url = f"http://127.0.0.1:{origin}/probe"
    result = shadow.probe(outbound, cfg, Path(XRAY_BIN), url=url, run_dir=tmp_path)
    assert result.verdict == "OK", result.error
    assert list(tmp_path.iterdir()) == []
    assert shadow.outbound_for(
        {"protocol": "vless", "streamSettings": {"sockopt": {"dialerProxy": "chain-x"}}},
        cfg) is None


@pytest.mark.parametrize("outcome", ["ok", "start_failed", "cancelled", "stop_failed"])
def test_root_probe_uses_an_isolated_unit_and_cleans_credentials(tmp_path, monkeypatch, outcome):
    calls = []
    cancel = threading.Event()
    secret = "synthetic-probe-password"
    cfg = Config()
    outbound = shadow.outbound_for({"protocol": "freedom", "settings": {}}, cfg)
    assert outbound is not None
    monkeypatch.setattr(shadow.os, "geteuid", lambda: 0)
    monkeypatch.setattr(shadow.secrets, "token_urlsafe", lambda _: secret)

    def systemd(argv):
        assert secret not in " ".join(argv)
        calls.append(argv)
        if argv[0].endswith("systemd-run"):
            path = Path(next(arg.split(":", 1)[1] for arg in argv
                             if arg.startswith("--property=LoadCredential=config.json:")))
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
            assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700
            payload = json.loads(path.read_text())
            inbound, = payload["inbounds"]
            assert inbound["listen"] == "127.0.0.1"
            assert inbound["settings"]["accounts"] == [{"user": shadow.SHADOW_USER, "pass": secret}]
            assert payload["outbounds"][0]["streamSettings"]["sockopt"]["mark"] == (
                cfg.capture.mark_bypass
            )
            if outcome == "cancelled":
                cancel.set()
            return int(outcome == "start_failed")
        return int(outcome == "stop_failed")

    def spawn(*args, **kwargs):
        pytest.fail("root must start Xray through systemd")

    def scan(*args, **kwargs):
        assert outcome in ("ok", "stop_failed")
        return shadow.ScanResult("shadow", "OK", 4096, 0.1)

    monkeypatch.setattr(shadow, "_systemd", systemd)
    monkeypatch.setattr(shadow, "scan_node", scan)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        monkeypatch.setattr(shadow, "_free_port", lambda: listener.getsockname()[1])

        def probe():
            return shadow.probe(outbound, cfg, tmp_path / "fake-xray",
                                url="http://127.0.0.1/probe", run_dir=tmp_path,
                                cancel=cancel, spawn=spawn)

        if outcome.endswith("_failed"):
            with pytest.raises(shadow.ShadowError, match="изолированн"):
                probe()
        else:
            assert probe().verdict == {"ok": "OK", "cancelled": "CANCELLED"}[outcome]
    launch, stop = calls
    unit = next(arg.removeprefix("--unit=") for arg in launch if arg.startswith("--unit="))
    assert stop == ["/usr/bin/systemctl", "--no-ask-password", "stop", unit]
    assert "--property=DynamicUser=yes" in launch
    assert "--property=NoNewPrivileges=yes" in launch
    assert "--property=CapabilityBoundingSet=CAP_NET_RAW" in launch
    assert "--property=AmbientCapabilities=CAP_NET_RAW" in launch
    assert launch[-1] == "${CREDENTIALS_DIRECTORY}/config.json"
    assert list(tmp_path.iterdir()) == []


@pytest.mark.skipif(os.environ.get("XGW_TEST_SHADOW_NETNS") != "1",
                    reason="нужна отдельная сеть и разрешённый запуск от root")
def test_live_shadow_systemd_identity_and_packet_mark(tmp_path, origin, monkeypatch):
    assert os.geteuid() == 0 and XRAY_BIN
    netns = Path("/proc/self/ns/net").readlink()
    assert netns != Path("/proc/1/ns/net").readlink(), "нужна отдельная сеть"
    cfg = Config()
    mark = cfg.capture.mark_bypass
    subprocess.run(["nft", "-f", "-"], text=True, check=True, input=(
        "add table inet xgw_test_shadow\n"
        "add chain inet xgw_test_shadow output { type filter hook output priority 0; }\n"
        f"add rule inet xgw_test_shadow output ip daddr 127.0.0.1 tcp dport {origin} "
        f"meta mark {mark} counter\n"
    ))
    systemd = shadow._systemd
    unit = ""
    pid = 0

    def launch(argv):
        nonlocal unit
        if argv[0].endswith("systemd-run"):
            unit = next(arg.removeprefix("--unit=") for arg in argv if arg.startswith("--unit="))
            argv = [*argv[:1], f"--property=NetworkNamespacePath=/proc/{os.getpid()}/ns/net",
                    *argv[1:]]
        return systemd(argv)

    scan = shadow.scan_node

    def inspect(*args, **kwargs):
        nonlocal pid
        pid = int(subprocess.check_output(
            ["systemctl", "show", "--property=MainPID", "--value", unit], text=True, timeout=5,
        ))
        assert pid > 0
        status = Path(f"/proc/{pid}/status").read_text()
        fields = dict(line.split(":", 1) for line in status.splitlines())
        uid = [int(value) for value in fields["Uid"].split()]
        gid = [int(value) for value in fields["Gid"].split()]
        assert len(set(uid)) == len(set(gid)) == 1
        assert min(uid) > 0 and min(gid) > 0
        assert set(map(int, fields["Groups"].split())) <= {gid[0]}
        assert fields["NoNewPrivs"].strip() == "1"
        for field in ("CapEff", "CapPrm", "CapBnd", "CapAmb"):
            assert int(fields[field], 16) == 1 << 13  # CAP_NET_RAW
        credential = Path("run/credentials") / unit / "config.json"
        assert (Path(f"/proc/{pid}/root") / credential).is_file()
        source, = run_dir.glob("shadow-*/config.json")
        for path in (source, Path("/") / credential):
            unreadable = subprocess.run(
                ["/usr/sbin/runuser", "-u", "nobody", "--", "/usr/bin/test", "-r", str(path)],
                timeout=5, check=False,
            )
            assert unreadable.returncode == 1
        return scan(*args, **kwargs)

    monkeypatch.setattr(shadow, "_systemd", launch)
    monkeypatch.setattr(shadow, "scan_node", inspect)
    outbound = shadow.outbound_for({"protocol": "freedom", "settings": {}}, cfg)
    assert outbound is not None
    run_dir = tmp_path / "shadow"
    url = f"http://127.0.0.1:{origin}/probe"
    result = shadow.probe(outbound, cfg, Path(XRAY_BIN), url=url, run_dir=run_dir)
    assert result.verdict == "OK", result.error
    table = json.loads(subprocess.check_output(
        ["nft", "-j", "list", "table", "inet", "xgw_test_shadow"], text=True, timeout=5,
    ))
    counters = [expr["counter"]["packets"] for row in table["nftables"]
                for expr in row.get("rule", {}).get("expr", []) if "counter" in expr]
    assert counters and counters[0] > 0
    assert not Path(f"/proc/{pid}").exists()
    assert not list(run_dir.iterdir())
