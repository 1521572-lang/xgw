#!/usr/bin/env python3
"""Measure UDP with GRO forwarding off and on in a disposable VM."""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from contextlib import ExitStack, contextmanager
from dataclasses import asdict
from pathlib import Path

from m4a_cake_bench import (
    ENV,
    SERVER_IP,
    command,
    cpu_times,
    in_netns,
    setup,
    stop,
    wait_for_iperf,
)

from xgw.net import cmd
from xgw.nfqws2 import GENERIC_GRO, GRO_LIST, UDP_GRO_FORWARDING, Offload, OffloadFlag

DEVICE = "fromclient"
FEATURES = (GENERIC_GRO, GRO_LIST, UDP_GRO_FORWARDING)
RATES_MBPS = (50, 150, 300)
PAIRS_PER_RATE = 4
DURATION_SECONDS = 6
PAYLOAD_BYTES = 1200
OFFERED_TOLERANCE = 0.10


class FlagsUnavailable(RuntimeError):
    """The synthetic device cannot supply both requested modes."""


def flags(router: str) -> dict[str, OffloadFlag]:
    def run(argv: list[str], *, timeout: float) -> str:
        return cmd.run(["ip", "netns", "exec", router, *argv], timeout=timeout)

    actual = Offload(run).read_udp_gro(DEVICE)
    if actual.keys() != set(FEATURES):
        raise FlagsUnavailable("The synthetic ingress does not expose all three GRO flags")
    return actual


def set_flags(router: str, expected: dict[str, bool]) -> dict[str, OffloadFlag]:
    actual = flags(router)
    changes = []
    for name in FEATURES:
        if actual[name].enabled != expected[name]:
            if actual[name].fixed:
                raise FlagsUnavailable(f"{name} is fixed at {actual[name].enabled}")
            changes.extend((name, "on" if expected[name] else "off"))
    if changes:
        result = command("ip", "netns", "exec", router, "ethtool", "-K", DEVICE, *changes,
                         check=False)
        actual = flags(router)
        if result.returncode or any(actual[name].enabled != expected[name] for name in FEATURES):
            raise FlagsUnavailable(f"The synthetic ingress rejected the requested flags: {actual}")
    return actual


def sample(client: str, offered_mbps: int, *, target: str = SERVER_IP,
           duration_s: int = DURATION_SECONDS, payload_bytes: int = PAYLOAD_BYTES) -> dict:
    before_total, before_idle = cpu_times()
    result = in_netns(client, "iperf3", "-c", target, "-u", "-b", f"{offered_mbps}M",
                      "-l", str(payload_bytes), "-t", str(duration_s), "-J")
    after_total, after_idle = cpu_times()
    data = json.loads(result.stdout)
    if "error" in data:
        raise RuntimeError(f"iperf3: {data['error']}")
    end = data["end"]
    sent, received = end["sum_sent"], end["sum_received"]
    metrics = {
        "send_mbps": sent["bits_per_second"] / 1e6,
        "receive_mbps": received["bits_per_second"] / 1e6,
        "receiver_packet_total": received["packets"],
        "lost_packets": received["lost_packets"],
        "loss_percent": received["lost_percent"],
        "jitter_ms": received["jitter_ms"],
        "vm_cpu_percent": 100 * (1 - (after_idle - before_idle) / (after_total - before_total)),
    }
    if not all(math.isfinite(value) for value in metrics.values()):
        raise RuntimeError("Non-finite measurements in the UDP result")
    if sent["packets"] <= 0:
        raise RuntimeError("iperf3 reported no UDP datagrams sent")
    return metrics | {"iperf_cpu_percent": end.get("cpu_utilization_percent", {})}


def check_pairs(client: str, router: str, *, target: str = SERVER_IP,
                rates_mbps: tuple[int, ...] = RATES_MBPS,
                payload_bytes: int = PAYLOAD_BYTES) -> list[dict]:
    runs = []
    for rate in rates_mbps:
        for pair in range(1, PAIRS_PER_RATE + 1):
            order = (False, True) if pair % 2 else (True, False)
            rows = []
            for enabled in order:
                expected = {GENERIC_GRO: True, GRO_LIST: False, UDP_GRO_FORWARDING: enabled}
                effective = set_flags(router, expected)
                rows.append({"forwarding": enabled, "flags": serialize_flags(effective),
                             **sample(client, rate, target=target, payload_bytes=payload_bytes)})
            comparable = (
                all(abs(row["send_mbps"] / rate - 1) <= OFFERED_TOLERANCE for row in rows)
                and abs(rows[0]["send_mbps"] - rows[1]["send_mbps"]) <= rate * OFFERED_TOLERANCE
            )
            pair_result = {"target_mbps": rate, "pair": pair, "comparable": comparable, "runs": rows}
            runs.append(pair_result)
            print(json.dumps(pair_result, allow_nan=False), file=sys.stderr, flush=True)
    return runs


def serialize_flags(values: dict[str, OffloadFlag]) -> dict:
    return {name: asdict(value) for name, value in values.items()}


@contextmanager
def gro_topology(prefix: str):
    namespaces = tuple(f"{prefix}-{os.getpid()}-{side}" for side in ("tx", "router", "rx"))
    client, router, server = namespaces
    handles = [Path("/run/netns") / name for name in namespaces]
    if any(path.exists() for path in handles):
        raise RuntimeError("A synthetic network namespace already exists")
    try:
        with ExitStack() as cleanup:
            setup(cleanup, namespaces, with_bottleneck=False)
            before = flags(router)
            saved = {name: flag.enabled for name, flag in before.items()}
            try:
                yield client, router, server, before
            finally:
                after = set_flags(router, saved)
                if after != before:
                    raise RuntimeError("The ingress flags did not return to their initial state")
                print("FLAGS_RESTORED=PASS", file=sys.stderr, flush=True)
    finally:
        if any(path.exists() for path in handles):
            raise RuntimeError("Synthetic network namespace cleanup failed")
        print("CLEANUP=PASS", file=sys.stderr, flush=True)


def benchmark() -> dict:
    with gro_topology("xgw-gro") as (client, router, server, before):
        with subprocess.Popen(
            ["ip", "netns", "exec", server, "iperf3", "-s", "-B", SERVER_IP],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ENV,
        ) as receiver:
            try:
                wait_for_iperf(server, receiver)
                pairs = check_pairs(client, router)
            finally:
                stop(receiver)
    saved = serialize_flags(before)
    return {"payload_bytes": PAYLOAD_BYTES, "duration_s": DURATION_SECONDS, "pairs": pairs,
            "initial_flags": saved, "restored_flags": saved}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if os.geteuid() != 0:
        parser.error("run as root inside a dedicated disposable VM")
    command("systemd-detect-virt", "--vm", "--quiet")
    if os.readlink("/proc/self/ns/net") == os.readlink("/proc/1/ns/net"):
        parser.error("start the benchmark in a separate network namespace")
    for tool in ("ip", "ss", "sysctl", "ethtool", "iperf3"):
        if not shutil.which(tool):
            parser.error(f"missing VM tool: {tool}")
    try:
        result = benchmark()
    except FlagsUnavailable as exc:
        print(f"M1_FLAGS=BLOCKED {exc}", file=sys.stderr)
        raise SystemExit(3) from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}: {exc.stderr.strip()}") from exc
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
