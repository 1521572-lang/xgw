"""Холодный и тёплый старт с настоящими TLS-резолвером и VPN-выходом стенда."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path

import netns
import pytest
from stand import HERE, Stand, wait_for

from xgw.paths import Paths, atomic_write_json
from xgw.store import SERVER_HOST_CACHE_TTL, ServerHostCache

XRAY_BIN = os.environ.get("XGW_XRAY_BIN", "")
DOH_PORT = 8443

pytestmark = pytest.mark.skipif(
    not netns.available() or not Path(XRAY_BIN).is_file()
    or shutil.which("openssl") is None or shutil.which("nft") is None,
    reason="нужны root, iproute2, OpenSSL, nftables и XGW_XRAY_BIN",
)


def _config(gateway: Stand, resolver: str, *, probe_host: str = "") -> None:
    gateway.set_subscription(gateway.names)
    gateway.write_config(max_members=1, refresh_minutes=60, probe_host=probe_host)
    text = gateway.config_file.read_text(encoding="utf-8")
    bootstrap = f'bootstrap = ["udp://{gateway.inet_ip}:{gateway.dns_port}"]'
    assert text.count(bootstrap) == 1
    gateway.config_file.write_text(text.replace(
        bootstrap, f"bootstrap = {json.dumps([resolver])}\nbootstrap_extra = []",
    ), encoding="utf-8")


def _hosts(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["dns"]["hosts"]


def test_vpn_server_dns_refreshes_over_tls_and_survives_warm_restart(tmp_path, monkeypatch):
    resolver = f"https://{netns.INET_IP}:{DOH_PORT}/dns-query"
    xray = Path(XRAY_BIN)
    cert = tmp_path / "doh.pem"
    key = tmp_path / "doh.key"
    subprocess.run([
        "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=stand-doh", "-addext", f"subjectAltName=IP:{netns.INET_IP}",
        "-keyout", str(key), "-out", str(cert),
    ], check=True, capture_output=True, timeout=20)
    monkeypatch.setenv("SSL_CERT_FILE", str(cert))

    with ExitStack() as cleanup:
        warm = Stand(tmp_path / "w", xray, mode="netns", names=("nl",))
        cleanup.callback(warm.stop)
        warm.start()
        server = warm.servers["nl"]
        warm_paths = Paths(warm.root)
        cache = ServerHostCache(warm_paths.cache_dir)
        source = f"udp://{warm.inet_ip}:{warm.dns_port}"
        _config(warm, source)
        initial = warm.xgw("apply", "--now")
        assert initial.returncode == 0, initial.stdout + initial.stderr
        assert _hosts(warm_paths.xray_config_file)[server.domain] == [netns.INET_IP]
        assert not cache.path.exists()

        # Второй адрес ведёт к тому же тестовому VPN-серверу после перезапуска.
        updated = netns.INET_DNS_IP
        mode = tmp_path / "relay.mode"
        mode.write_text("pass", encoding="ascii")
        warm._spawn("relay-updated", "inet", [
            sys.executable, str(HERE / "freeze_relay.py"),
            "--listen", f"{updated}:{server.relay_port}",
            "--upstream", f"127.0.0.1:{server.listen_port}",
            "--mode-file", str(mode),
        ], "READY")
        doh = warm._spawn("doh", "inet", [
            sys.executable, str(HERE / "doh_origin.py"), "--host", netns.INET_IP,
            "--port", str(DOH_PORT), "--answer", updated, "--vpn-peer", netns.INET_IP,
            "--cert", str(cert), "--key", str(key),
        ], "READY")
        _config(warm, resolver)
        daemon = warm.start_daemon()
        assert wait_for(lambda: cache.addresses().get(server.domain) == [updated], 210, step=1), (
            daemon.poll(), warm.tail("daemon", 40), warm.tail("doh", 20),
        )

        daemon.terminate()
        daemon.wait(timeout=20)
        doh.terminate()
        doh.wait(timeout=10)
        warm.xray_service().stop()
        restarted = warm.xgw("apply", "--now")
        assert restarted.returncode == 0, restarted.stdout + restarted.stderr
        assert _hosts(warm_paths.xray_config_file)[server.domain] == [updated]
        warm.xray_service().stop()

        # Age only the isolated fixture. The applied config is still recent and contains
        # the same IP, but must not renew an expired DNS answer in a new CLI process.
        applied = warm_paths.xray_config_file.read_bytes()
        expired = json.loads(cache.path.read_text(encoding="utf-8"))
        expired[server.domain]["ts"] -= SERVER_HOST_CACHE_TTL + 1
        atomic_write_json(cache.path, expired, mode=0o600)
        assert not cache.addresses()
        generated = warm.xgw("generate")
        assert generated.returncode == 0, generated.stdout + generated.stderr
        assert server.domain not in _hosts(warm_paths.generated_config_file)
        assert warm_paths.xray_config_file.read_bytes() == applied

        cold = Stand(tmp_path / "c", xray, mode="netns", names=warm.names,
                     servers=warm.servers, _topology=warm._topology)
        cleanup.callback(cold.stop)
        cold_paths = Paths(cold.root)
        assert not cold_paths.xray_config_file.exists()
        assert not ServerHostCache(cold_paths.cache_dir).path.exists()
        _config(cold, resolver, probe_host="origin.stand.test")
        generated = cold.xgw("generate")
        assert generated.returncode == 0, generated.stdout + generated.stderr
        assert server.domain not in _hosts(cold_paths.generated_config_file)
        diagnosis = cold.xgw("diag")
        assert "DNS_BLOCKED: прямой WAN отвечает" in diagnosis.stdout, diagnosis.stdout
