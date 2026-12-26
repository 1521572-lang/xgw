"""Verify the actual DoH peer and the absence of DNS on port 53 outside the test LAN."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import netns
import pytest
from stand import HERE, Stand, wait_for

XRAY = Path(os.environ.get("XGW_XRAY_BIN", ""))


@pytest.mark.skipif(
    not netns.available() or not XRAY.is_file()
    or not all(shutil.which(name) for name in ("node", "nft", "openssl")),
    reason="isolated DoH requires Linux root, iproute2, nft, Node.js, OpenSSL and XGW_XRAY_BIN",
)
def test_strict_lan_dns_uses_doh_and_never_falls_back_to_port_53(tmp_path, monkeypatch):
    cert, key = tmp_path / "ca.pem", tmp_path / "ca.key"
    subprocess.run([
        "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=doh-stand", "-addext", f"subjectAltName=IP:{netns.INET_IP}",
        "-keyout", str(key), "-out", str(cert),
    ], check=True, capture_output=True, timeout=20)
    monkeypatch.setenv("SSL_CERT_FILE", str(cert))
    gateway = Stand(tmp_path / "g", XRAY.resolve(), mode="netns", names=("nl",))
    bypass = ("--bind", netns.LAN_BYPASS_IP)

    def query(label, server, *options):
        return gateway.lan("dns", server, label + ".stand.test", "--timeout", "4", *options)

    def expect_answer(label, server, address, *options):
        reply = query(label, server, *options)
        # lan_client.main adds timing metadata to both replies and errors.
        assert "error" not in reply, (label, reply)
        assert reply.get("answers") == [address], (label, reply)
        assert reply.get("from") == server, (label, reply)

    def no_plain_dns(stage):
        result = gateway.run_in("inet", "nft", "-j", "list", "counter", "inet", "proof", "plain")
        assert result.returncode == 0, result.stderr
        counters = [row["counter"]["packets"] for row in json.loads(result.stdout)["nftables"]
                    if "counter" in row]
        assert counters == [0], (stage, counters)
        print(f"DNS_STAGE={stage} PLAIN_53=0", flush=True)

    def expect_unavailable(name, server, *options, allow_empty):
        reply = query(name, server, *options)
        # Only a running Xray can send an empty reply after the DoH outage.
        if allow_empty and "error" not in reply:
            assert reply.get("answers") == [], (name, reply)
            assert reply.get("from") == server, (name, reply)
        else:
            assert "answers" not in reply and reply.get("error", "").startswith(
                ("TimeoutError:", "ConnectionRefusedError:", "ConnectionResetError:")
            ), (name, reply)

    def expect_blocked(stage):
        for label, src in (("normal", ()), ("bypass", bypass)):
            for protocol, transport in (("udp", ()), ("tcp", ("--tcp",))):
                name = f"{stage}-{label}-{protocol}"
                for suffix, server in (("", netns.INET_IP), (".direct", netns.GW_LAN_IP)):
                    expect_unavailable(name + suffix, server, *src, *transport,
                                       allow_empty=stage == "offline")
        no_plain_dns(stage)

    try:
        gateway.start()
        doh = gateway._spawn("doh", "inet", [
            "node", str(HERE / "doh_h2.cjs"), str(cert), str(key), netns.INET_IP, netns.GW_WAN_IP,
        ], "READY")
        observer = tmp_path / "observer.nft"
        observer.write_text("""table inet proof {
    counter plain { }
    chain prerouting {
        type filter hook prerouting priority 0; policy accept;
        meta l4proto { tcp, udp } th dport 53 counter name plain drop
    }
}
""", encoding="ascii")
        loaded = gateway.run_in("inet", "nft", "-f", str(observer))
        assert loaded.returncode == 0, loaded.stderr
        gateway.set_subscription(gateway.names)
        gateway.write_config(capture=True, direct_domains=("domain:direct.stand.test",))
        text = gateway.config_file.read_text(encoding="utf-8")
        prefix, rest = text.split("[dns]\n")
        _, suffix = rest.split("[xray]\n")
        base = f"https://{netns.INET_IP}:8443"
        gateway.config_file.write_text(prefix + f"""[dns]
protection = "strict"
proxy_servers = ["{base}/vpn"]
direct_servers = ["{base}/direct"]
bootstrap = ["{base}/bootstrap"]
bootstrap_extra = []

[xray]
""" + suffix, encoding="utf-8")
        for args in (("apply", "--now"), ("enable",)):
            result = gateway.xgw(*args)
            assert result.returncode == 0, result.stderr
        assert wait_for(lambda: gateway.exit_ip("lan") == netns.INET_IP, 25)
        assert gateway.exit_ip("lan", *bypass) == netns.GW_WAN_IP
        for i, transport in enumerate(((), ("--tcp",))):
            server = ("1.1.1.1", "8.8.8.8")[i]
            for label, src in (("normal", ()), ("bypass", bypass)):
                expect_answer(f"{label}-{i}", server, "192.0.2.41", *src, *transport)
                expect_answer(f"{label}-{i}.direct", netns.GW_LAN_IP, "192.0.2.42",
                              *src, *transport)
        log = gateway.tail("doh", 100)
        assert "DOH /vpn 2" in log and "DOH /direct 2" in log and "WRONG_PATH" not in log
        no_plain_dns("online")
        doh.terminate()
        doh.wait(timeout=10)
        expect_blocked("offline")
        assert gateway.xray_service().is_active()
        gateway.xray_service().stop()
        assert not gateway.xray_service().is_active()
        expect_blocked("stopped")
        assert gateway.xgw("disable").returncode == 0
        expect_blocked("disabled")
    finally:
        gateway.stop()
