#!/usr/bin/env python3
"""Compare UDP GRO forwarding on a synthetic Hysteria 2 path in a disposable VM."""

from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

from m1_udp_gro_vm import (
    DURATION_SECONDS,
    FlagsUnavailable,
    check_pairs,
    gro_topology,
    sample,
    serialize_flags,
)
from m4a_cake_bench import ENV, SERVER_IP, command, in_netns, stop, wait_for_iperf
from xgw.config import SINGBOX_VERSION
from xgw.parsers.hysteria2 import parse
from xgw.sbcore.binary import REVIEWED_SHA256

HY2_PORT = 4433
IPERF_PORT = 5201
LOOPBACK = "127.0.0.1"
TLS_NAME = "m1-gro.test"
RATES_MBPS = (10, 30, 50)
PAYLOAD_BYTES = 1000


def write_configs(directory: Path) -> tuple[Path, Path]:
    certificate = directory / "cert.pem"
    key = directory / "key.pem"
    command("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
            "-subj", f"/CN={TLS_NAME}", "-addext", f"subjectAltName=DNS:{TLS_NAME}",
            "-keyout", str(key), "-out", str(certificate))
    password = secrets.token_hex(24)
    outbound = parse(f"hysteria2://{password}@{SERVER_IP}:{HY2_PORT}?sni={TLS_NAME}").singbox.main
    outbound["tag"] = "tunnel"
    outbound["tls"]["certificate_path"] = str(certificate)
    server = {
        "log": {"level": "warn"},
        "inbounds": [{
            "type": "hysteria2", "listen": SERVER_IP, "listen_port": HY2_PORT,
            "users": [{"name": "bench", "password": password}],
            "tls": {"enabled": True, "alpn": ["h3"], "certificate_path": str(certificate),
                    "key_path": str(key)},
        }],
        "outbounds": [{"type": "direct", "tag": "origin"}],
        "route": {"final": "origin"},
    }
    client = {
        "log": {"level": "warn"},
        "inbounds": [{
            "type": "direct", "listen": LOOPBACK, "listen_port": IPERF_PORT,
            "override_address": LOOPBACK, "override_port": IPERF_PORT,
        }],
        "outbounds": [outbound],
        "route": {"final": "tunnel"},
    }
    paths = directory / "server.json", directory / "client.json"
    for path, config in zip(paths, (server, client), strict=True):
        path.write_text(json.dumps(config), encoding="utf-8")
    return paths


def start_process(cleanup: ExitStack, namespace: str, *argv: str) -> subprocess.Popen:
    errors = cleanup.enter_context(TemporaryFile())
    process = subprocess.Popen(["ip", "netns", "exec", namespace, *argv],
                               stdout=subprocess.DEVNULL, stderr=errors, env=ENV)

    def finish() -> None:
        stop(process)
        errors.seek(0)
        log = errors.read(4096).decode(errors="replace").strip()
        if log:
            print(f"{namespace} {Path(argv[0]).name}: {log}", file=sys.stderr, flush=True)

    cleanup.callback(finish)
    return process


def wait_for_quic(server: str, process: subprocess.Popen) -> None:
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline and process.poll() is None:
        if in_netns(server, "ss", "-Huln", "sport", "=", f":{HY2_PORT}").stdout.strip():
            return
        time.sleep(0.1)
    raise RuntimeError("Hysteria 2 server did not start listening for QUIC")


def benchmark(singbox: str, version: str = SINGBOX_VERSION) -> dict:
    with TemporaryDirectory(prefix="xgw-hy2-gro-") as directory:
        server_config, client_config = write_configs(Path(directory))
        with gro_topology("xgw-hy2-gro") as (client, router, server, before):
            in_netns(server, singbox, "check", "-c", str(server_config))
            in_netns(client, singbox, "check", "-c", str(client_config))
            print("CORE_CONFIG=PASS", file=sys.stderr, flush=True)
            with ExitStack() as processes:
                origin = start_process(processes, server, "iperf3", "-s", "-B", LOOPBACK)
                wait_for_iperf(server, origin)
                receiver = start_process(processes, server, singbox, "run", "-c", str(server_config))
                wait_for_quic(server, receiver)
                sender = start_process(processes, client, singbox, "run", "-c", str(client_config))
                wait_for_iperf(client, sender)
                # The origin listens only on the server's loopback. A UDP reply proves
                # the client-side listener was able to send and receive through QUIC.
                warmup = sample(client, 1, target=LOOPBACK, duration_s=2, payload_bytes=PAYLOAD_BYTES)
                if warmup["receive_mbps"] <= 0:
                    raise RuntimeError("The Hysteria 2 tunnel delivered no UDP during warmup")
                print("TUNNEL_UDP=PASS", file=sys.stderr, flush=True)
                pairs = check_pairs(client, router, target=LOOPBACK, rates_mbps=RATES_MBPS,
                                    payload_bytes=PAYLOAD_BYTES)
            print("PROCESSES_STOPPED=PASS", file=sys.stderr, flush=True)
    saved = serialize_flags(before)
    return {"singbox_version": version, "payload_bytes": PAYLOAD_BYTES,
            "duration_s": DURATION_SECONDS, "warmup": warmup, "pairs": pairs,
            "initial_flags": saved, "restored_flags": saved}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sing-box", required=True, type=Path)
    parser.add_argument("--sing-box-version", default=SINGBOX_VERSION, choices=sorted(REVIEWED_SHA256))
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("run as root inside a dedicated disposable VM")
    command("systemd-detect-virt", "--vm", "--quiet")
    for kind in ("net", "mnt"):
        if os.readlink(f"/proc/self/ns/{kind}") == os.readlink(f"/proc/1/ns/{kind}"):
            parser.error("start the benchmark in separate network and mount namespaces")
    for tool in ("ip", "ss", "sysctl", "ethtool", "iperf3", "openssl"):
        if not shutil.which(tool):
            parser.error(f"missing VM tool: {tool}")
    if not args.sing_box.is_absolute():
        parser.error("--sing-box must be an absolute path")
    singbox = str(args.sing_box)
    try:
        expected = f"sing-box version {args.sing_box_version}"
        if expected not in command(singbox, "version").stdout.splitlines():
            parser.error(f"expected {expected}")
        result = benchmark(singbox, args.sing_box_version)
    except FlagsUnavailable as exc:
        print(f"M1_FLAGS=BLOCKED {exc}", file=sys.stderr, flush=True)
        raise SystemExit(3) from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}: {exc.stderr.strip()}") from exc
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
