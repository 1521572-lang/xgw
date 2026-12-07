#!/usr/bin/env python3
"""Compare classic and FinalMask Xray profiles on the same isolated XHTTP path."""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
import uuid
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

from m1_hysteria2_gro_vm import start_process
from m1_udp_gro_vm import gro_topology
from m4a_cake_bench import SERVER_IP, command, in_netns
from xgw.config import XRAY_VERSION, Config
from xgw.generator import fragment

LOOPBACK = "127.0.0.1"
TLS_NAME = "m3-xray.test"
XRAY_PORT = 8443
IPERF_PORT = 5201
PAIRS = 3
STREAMS = 4
STREAM_RATE_MBPS = 10
DURATION_SECONDS = 8
OFFERED_TOLERANCE = 0.10
CLOCK_TICKS = os.sysconf("SC_CLK_TCK")


def write_configs(directory: Path) -> tuple[Path, Path, dict[str, Path]]:
    cert, key = directory / "cert.pem", directory / "key.pem"
    command("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
            "-subj", f"/CN={TLS_NAME}", "-addext", f"subjectAltName=DNS:{TLS_NAME}",
            "-keyout", str(key), "-out", str(cert))
    identity = str(uuid.uuid4())
    http = {"path": "/bench", "mode": "stream-one"}
    transport = {"network": "xhttp", "security": "tls"}
    server = {
        "log": {"loglevel": "warning"},
        "inbounds": [{
            "listen": SERVER_IP, "port": XRAY_PORT, "protocol": "vless",
            "settings": {"clients": [{"id": identity}], "decryption": "none"},
            "streamSettings": {
                **transport,
                "tlsSettings": {"alpn": ["h2"], "certificates": [
                    {"certificateFile": str(cert), "keyFile": str(key)},
                ]},
                "xhttpSettings": http,
            },
        }],
        "outbounds": [{
            "protocol": "freedom",
            "settings": {"finalRules": [
                {"action": "allow", "network": "tcp", "ip": [LOOPBACK], "port": str(IPERF_PORT)},
                {"action": "block"},
            ]},
        }],
    }
    server_path = directory / "server.json"
    server_path.write_text(json.dumps(server), encoding="utf-8")
    cfg = Config()
    paths = {}
    for dialer in (fragment.outbound(cfg), fragment.finalmask_outbound(cfg)):
        tag = dialer["tag"]
        proxy = {
            "protocol": "vless",
            "settings": {"vnext": [{
                "address": SERVER_IP, "port": XRAY_PORT,
                "users": [{"id": identity, "encryption": "none"}],
            }]},
            "streamSettings": {
                **transport,
                "tlsSettings": {"serverName": TLS_NAME, "alpn": ["h2"], "useSystemCA": True},
                "xhttpSettings": {**http, "xmux": {"maxConcurrency": 1}},
            },
        }
        fragment.enable(proxy, tag)
        client = {
            "log": {"loglevel": "warning"},
            "inbounds": [{
                "listen": LOOPBACK, "port": IPERF_PORT, "protocol": "dokodemo-door",
                "settings": {"address": LOOPBACK, "port": IPERF_PORT, "network": "tcp"},
            }],
            "outbounds": [proxy, dialer],
        }
        paths[tag] = directory / f"{tag}.json"
        paths[tag].write_text(json.dumps(client), encoding="utf-8")
    return cert, server_path, paths


def link_state(client: str, router: str, server: str) -> dict:
    return {
        device: {
            "mtu": json.loads(in_netns(namespace, "ip", "-j", "link", "show", "dev", device)
                              .stdout)[0]["mtu"],
            "features": in_netns(namespace, "ethtool", "-k", device).stdout,
        }
        for namespace, device in (
            (client, "wan0"), (router, "fromclient"), (router, "toserver"), (server, "fromrouter"),
        )
    }


def wait_for_listener(namespace: str, process: subprocess.Popen, port: int) -> None:
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline and process.poll() is None:
        if in_netns(namespace, "ss", "-Htln", "sport", "=", f":{port}").stdout.strip():
            return
        time.sleep(0.1)
    raise RuntimeError(f"No listener on TCP port {port} in {namespace}")


def cpu_seconds(process: subprocess.Popen) -> float:
    fields = Path(f"/proc/{process.pid}/stat").read_text().rpartition(") ")[2].split()
    return (int(fields[11]) + int(fields[12])) / CLOCK_TICKS


def sample(client: str, sender: subprocess.Popen, receiver: subprocess.Popen) -> dict:
    sender_cpu, receiver_cpu = cpu_seconds(sender), cpu_seconds(receiver)
    started = time.monotonic()
    result = command("ip", "netns", "exec", client, "iperf3", "-c", LOOPBACK, "-P", str(STREAMS),
                     "-b", f"{STREAM_RATE_MBPS}M", "-t", str(DURATION_SECONDS), "-J", check=False)
    elapsed = time.monotonic() - started
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        data = {}
    if result.returncode or "error" in data or "end" not in data:
        return {"error": data.get("error") or result.stderr.strip() or "missing iperf3 result",
                "iperf_rc": result.returncode, "wall_s": elapsed}

    sent, received = data["end"]["sum_sent"], data["end"]["sum_received"]
    metrics = {
        "stream_count": len(data["end"]["streams"]),
        "send_mbps": sent["bits_per_second"] / 1e6,
        "receive_mbps": received["bits_per_second"] / 1e6,
        "received_bytes": received["bytes"],
        "retransmits": sent["retransmits"],
        "data_s": received["seconds"],
        "wall_s": elapsed,
        "client_cpu_s": cpu_seconds(sender) - sender_cpu,
        "server_cpu_s": cpu_seconds(receiver) - receiver_cpu,
    }
    if not all(math.isfinite(value) for value in metrics.values()):
        raise RuntimeError("Non-finite measurements in the TCP result")
    if metrics["stream_count"] != STREAMS or metrics["received_bytes"] <= 0:
        raise RuntimeError("iperf3 did not deliver the expected TCP workload")
    return metrics


def comparable(runs: list[dict]) -> bool:
    if any("error" in row for row in runs):
        return False
    rate = STREAMS * STREAM_RATE_MBPS
    expected = {"send_mbps": rate, "received_bytes": rate * 1_000_000 * DURATION_SECONDS / 8,
                "data_s": DURATION_SECONDS}
    for metric, target in expected.items():
        low = min(row[metric] for row in runs)
        high = max(row[metric] for row in runs)
        tolerance = target * OFFERED_TOLERANCE
        if max(abs(low - target), abs(high - target), high - low) > tolerance:
            return False
    return True


def benchmark(xray: str) -> dict:
    results = []
    with TemporaryDirectory(prefix="xgw-m3-xray-") as directory:
        cert, server_config, clients = write_configs(Path(directory))
        client_xray = ("env", f"SSL_CERT_FILE={cert}", xray)
        with gro_topology("xgw-m3-xray") as (client, router, server, _flags):
            before = link_state(client, router, server)
            try:
                in_netns(server, xray, "run", "-test", "-c", str(server_config))
                for config in clients.values():
                    in_netns(client, *client_xray, "run", "-test", "-c", str(config))
                print("CORE_CONFIG=PASS", file=sys.stderr, flush=True)
                with ExitStack() as processes:
                    origin = start_process(processes, server, "iperf3", "-s", "-B", LOOPBACK)
                    wait_for_listener(server, origin, IPERF_PORT)
                    receiver = start_process(processes, server, xray, "run", "-c", str(server_config))
                    wait_for_listener(server, receiver, XRAY_PORT)
                    for pair in range(1, PAIRS + 1):
                        order = tuple(clients) if pair % 2 else tuple(reversed(clients))
                        rows = []
                        for tag in order:
                            with ExitStack() as trial:
                                sender = start_process(trial, client, *client_xray,
                                                       "run", "-c", str(clients[tag]))
                                wait_for_listener(client, sender, IPERF_PORT)
                                rows.append({"profile": tag, **sample(client, sender, receiver)})
                        entry = {"pair": pair, "comparable": comparable(rows), "runs": rows}
                        results.append(entry)
                        print(json.dumps(entry, allow_nan=False), file=sys.stderr, flush=True)
                print("PROCESSES_STOPPED=PASS", file=sys.stderr, flush=True)
            finally:
                after = link_state(client, router, server)
                if after != before:
                    raise RuntimeError("MTU or offload flags changed during the comparison")
                print("LINK_STATE=PASS", file=sys.stderr, flush=True)
    return {"xray_version": XRAY_VERSION, "streams": STREAMS, "stream_rate_mbps": STREAM_RATE_MBPS,
            "duration_s": DURATION_SECONDS, "links": before, "pairs": results}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xray", required=True, type=Path)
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
    if not args.xray.is_absolute():
        parser.error("--xray must be an absolute path")
    xray = str(args.xray)
    try:
        version = command(xray, "version").stdout.split()
        if version[:2] != ["Xray", XRAY_VERSION]:
            parser.error(f"expected Xray {XRAY_VERSION}")
        report = benchmark(xray)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}: {exc.stderr.strip()} {exc.stdout.strip()}") from exc
    print(json.dumps(report, indent=2, allow_nan=False))
    if any("error" in row for pair in report["pairs"] for row in pair["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
