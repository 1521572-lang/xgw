"""Measure service routes on simulated LAN and gateway. Never contact RustDesk."""

import os
import shutil
import sys
from pathlib import Path

import netns
import pytest
from stand import Stand, wait_for

XRAY = Path(os.environ.get("XGW_XRAY_BIN", ""))

_ECHO = """
import selectors, socket, sys
loop = selectors.DefaultSelector()
for port, kind in [*((p, socket.SOCK_STREAM) for p in range(21115, 21121)),
                   (21116, socket.SOCK_DGRAM)]:
    channel = socket.socket(socket.AF_INET, kind)
    channel.bind((sys.argv[1], port))
    if kind == socket.SOCK_STREAM:
        channel.listen()
    loop.register(channel, selectors.EVENT_READ, kind)
print("READY", flush=True)
while True:
    for key, _ in loop.select():
        sock = key.fileobj
        if key.data == socket.SOCK_STREAM:
            conn, peer = sock.accept()
            with conn:
                conn.settimeout(4)
                if conn.recv(32):
                    conn.sendall(peer[0].encode())
        else:
            data, peer = sock.recvfrom(32)
            sock.sendto(peer[0].encode(), peer)
"""

_CLIENT = """
import socket, sys
for port in range(21115, 21121):
    with socket.create_connection((sys.argv[1], port), timeout=4) as conn:
        conn.sendall(b"hello")
        print(conn.makefile("rb").read().decode(), flush=True)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.settimeout(4)
    sock.sendto(b"hello", (sys.argv[1], 21116))
    print(sock.recv(64).decode(), flush=True)
"""


@pytest.mark.skipif(
    not netns.available() or not XRAY.is_file() or not shutil.which("nft"),
    reason="isolated routing requires Linux root, iproute2, nft and XGW_XRAY_BIN",
)
@pytest.mark.parametrize("direct", [False, True])
def test_service_ports_and_neighbor_have_opposite_routes(tmp_path, direct):
    gateway = Stand(tmp_path / "g", XRAY.resolve(), mode="netns", names=("nl",))
    peer = netns.INET_DNS_IP
    try:
        gateway.start()
        gateway._spawn("service", "inet", [sys.executable, "-c", _ECHO, peer], "READY")
        gateway.set_subscription(gateway.names)
        gateway.write_config(capture=True, extra='\n[zapret2]\nmode = "selective"\n')
        text = gateway.config_file.read_text(encoding="utf-8")
        # Use the fake internet's second IP as an ordinary destination, not a DNS exception.
        text = text.replace(f'direct_servers = ["{peer}"]', "direct_servers = []")
        # Without the opt-in the destination would normally be sent directly.
        policy = ("direct_ips = []\nrustdesk_direct = true" if direct
                  else f'direct_ips = ["{peer}/32"]\nkernel_direct = true')
        text = text.replace("direct_ips = []", policy)
        gateway.config_file.write_text(text, encoding="utf-8")
        for args in (("apply", "--now"), ("enable",)):
            result = gateway.xgw(*args)
            assert result.returncode == 0, result.stderr
        assert wait_for(lambda: gateway.exit_ip("lan") == netns.INET_IP, 25)
        for where in ("gw", "lan"):
            result = gateway.run_in(where, sys.executable, "-c", _CLIENT, peer)
            assert result.returncode == 0, (where, result.stdout, result.stderr)
            seen = result.stdout.splitlines()
            assert len(seen) == 7
            for index, sender in enumerate(seen):
                if direct != (index == 5):  # service ports vs neighboring TCP 21120
                    assert sender == netns.GW_WAN_IP, (where, index, seen)
                else:
                    assert sender in (netns.INET_IP, peer), (where, index, seen)
    finally:
        gateway.stop()
