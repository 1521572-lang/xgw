#!/usr/bin/env python3
"""Compare fq_codel and CAKE on a synthetic, rate-limited link inside a VM."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

CLIENT_IP = "192.0.2.2"
SERVER_IP = "198.51.100.2"
WAN_MBPS = 40
ENV = {**os.environ, "LC_ALL": "C"}


def command(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, check=check, timeout=30, text=True, capture_output=True, env=ENV)


def in_netns(namespace: str, *args: str) -> subprocess.CompletedProcess[str]:
    return command("ip", "netns", "exec", namespace, *args)


def qdisc(namespace: str, device: str) -> list[dict]:
    return json.loads(in_netns(namespace, "tc", "-j", "qdisc", "show", "dev", device).stdout)


def setup(cleanup: ExitStack, namespaces: tuple[str, str, str]) -> None:
    client, router, server = namespaces
    for namespace in namespaces:
        command("ip", "netns", "add", namespace)
        cleanup.callback(command, "ip", "netns", "del", namespace)
        command("ip", "-n", namespace, "link", "set", "lo", "up")
    for source, source_if, target, target_if in (
        (client, "wan0", router, "fromclient"),
        (router, "toserver", server, "fromrouter"),
    ):
        command("ip", "link", "add", source_if, "netns", source, "type", "veth",
                "peer", "name", target_if, "netns", target)
    for namespace, device, address in (
        (client, "wan0", f"{CLIENT_IP}/30"),
        (router, "fromclient", "192.0.2.1/30"),
        (router, "toserver", "198.51.100.1/30"),
        (server, "fromrouter", f"{SERVER_IP}/30"),
    ):
        command("ip", "-n", namespace, "addr", "add", address, "dev", device)
        command("ip", "-n", namespace, "link", "set", device, "up")
    command("ip", "-n", client, "route", "add", f"{SERVER_IP}/32", "via", "192.0.2.1")
    command("ip", "-n", server, "route", "add", f"{CLIENT_IP}/32", "via", "198.51.100.1")
    in_netns(router, "sysctl", "-qw", "net.ipv4.ip_forward=1")
    in_netns(router, "tc", "qdisc", "replace", "dev", "toserver",
             "root", "handle", "1:", "htb", "default", "10")
    in_netns(router, "tc", "class", "replace", "dev", "toserver", "parent", "1:",
             "classid", "1:10", "htb", "rate", f"{WAN_MBPS}mbit")
    in_netns(router, "tc", "qdisc", "replace", "dev", "toserver", "parent", "1:10",
             "handle", "10:", "bfifo", "limit", "375000")


def stop(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def wait_for_iperf(namespace: str, process: subprocess.Popen) -> None:
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline and process.poll() is None:
        if in_netns(namespace, "ss", "-Htln", "sport", "=", ":5201").stdout.strip():
            return
        time.sleep(0.1)
    raise RuntimeError("iperf3 server did not start in the synthetic WAN")


def ping(namespace: str, count: int) -> dict:
    result = command("ip", "netns", "exec", namespace, "ping", "-n", "-c", str(count),
                     "-i", "0.1", "-W", "1", SERVER_IP, check=False)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.strip())
    samples = sorted(float(value) for value in re.findall(r"time[=<]([\d.]+) ms", result.stdout))
    summary = re.search(r"(\d+) packets transmitted, (\d+) received", result.stdout)
    if summary is None:
        raise RuntimeError(f"No ping statistics: {result.stdout}")
    sent, received = map(int, summary.groups())
    return {
        "sent": sent,
        "received": received,
        "loss_percent": 100 * (sent - received) / sent,
        "median_ms": statistics.median(samples) if samples else None,
        "p95_ms": samples[math.ceil(0.95 * len(samples)) - 1] if samples else None,
    }


def cpu_times() -> tuple[int, int]:
    fields = Path("/proc/stat").read_text().splitlines()[0].split()
    ticks = [int(value) for value in fields[1:9]]
    return sum(ticks), sum(ticks[3:5])


def traffic(namespace: str, *, under_load: bool = False) -> dict:
    idle = ping(namespace, 15) if under_load else None
    before_total, before_idle = cpu_times()
    with subprocess.Popen(
        ["ip", "netns", "exec", namespace, "iperf3", "-c", SERVER_IP, "-t", "10",
         "-O", "1", "-P", "4", "-J"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, env=ENV,
    ) as process:
        try:
            loaded = None
            if under_load:
                time.sleep(1.5)
                if process.poll() is not None:
                    raise RuntimeError("iperf3 exited before the loaded ping sample")
                loaded = ping(namespace, 40)
                if process.poll() is not None:
                    raise RuntimeError("loaded ping sample outlasted the iperf3 stream")
            output, error = process.communicate(timeout=18)
            if process.returncode:
                raise RuntimeError(error.strip() or output.strip())
        finally:
            stop(process)
    total, idle_ticks = cpu_times()
    summary = json.loads(output)["end"]
    return {
        "receive_mbps": summary["sum_received"]["bits_per_second"] / 1e6,
        "tcp_retransmits": summary["sum_sent"].get("retransmits"),
        "vm_cpu_percent": 100 * (1 - (idle_ticks - before_idle) / (total - before_total)),
        "iperf_cpu_percent": summary.get("cpu_utilization_percent", {}),
        "idle_rtt": idle,
        "loaded_rtt": loaded,
    }


def benchmark() -> dict:
    run_id = os.getpid()
    names = tuple(f"xgw-cake-{run_id}-{side}" for side in ("client", "router", "server"))
    client, router, server = names
    if any((Path("/run/netns") / name).exists() for name in names):
        raise RuntimeError("Synthetic WAN namespaces already exist")
    with ExitStack() as cleanup:
        setup(cleanup, names)
        receiver = subprocess.Popen(
            ["ip", "netns", "exec", server, "iperf3", "-s", "-B", SERVER_IP],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ENV,
        )
        cleanup.callback(stop, receiver)
        wait_for_iperf(server, receiver)
        in_netns(client, "tc", "qdisc", "replace", "dev", "wan0", "root", "fq_codel")
        baseline = qdisc(client, "wan0")
        bottleneck = qdisc(router, "toserver")
        calibration = traffic(client)["receive_mbps"]
        if not WAN_MBPS * 0.75 < calibration <= WAN_MBPS * 1.05:
            raise RuntimeError(f"Unexpected synthetic WAN rate: {calibration:.2f} Mbit/s")
        rate = f"{calibration * 0.95:.2f}mbit"
        runs = []
        for pair in range(1, 4):
            order = ("fq_codel", "cake") if pair % 2 else ("cake", "fq_codel")
            for kind in order:
                options = ("bandwidth", rate, "diffserv4", "nat") if kind == "cake" else ()
                in_netns(client, "tc", "qdisc", "replace", "dev", "wan0", "root", kind, *options)
                queue = qdisc(client, "wan0")
                if not any(row["kind"] == kind and row.get("root") for row in queue):
                    raise RuntimeError(f"Expected {kind} as the synthetic WAN root qdisc")
                runs.append({"pair": pair, "qdisc": queue, **traffic(client, under_load=True)})
        in_netns(client, "tc", "qdisc", "replace", "dev", "wan0", "root", "fq_codel")
        restored = qdisc(client, "wan0")
        if [row["kind"] for row in restored] != [row["kind"] for row in baseline]:
            raise RuntimeError("Failed to restore the baseline qdisc")
    if any((Path("/run/netns") / name).exists() for name in names):
        raise RuntimeError("Synthetic WAN namespace cleanup failed")
    return {"calibration_mbps": calibration, "cake_rate": rate, "bottleneck": bottleneck,
            "baseline": baseline, "runs": runs, "restored": restored, "cleanup": "PASS"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if os.geteuid() != 0:
        parser.error("run as root inside a dedicated disposable VM")
    command("systemd-detect-virt", "--vm", "--quiet")
    for tool in ("ip", "tc", "ss", "ping", "iperf3"):
        if shutil.which(tool) is None:
            parser.error(f"missing VM tool: {tool}")
    try:
        result = benchmark()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}: {exc.stderr.strip()}") from exc
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
