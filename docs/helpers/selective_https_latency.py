"""Collect and compare two bounded HTTPS schedules from the same probe client."""
from __future__ import annotations

import argparse
import ipaddress
import json
import math
import subprocess
import time
from collections import Counter
from pathlib import Path

from docs.helpers.nfq_http_fixture import summarize

TARGETS = {
    "page": ("www.youtube.com", "/t/terms", 200),
    "cdn": ("redirector.googlevideo.com", "/generate_204", 204),
}
REQUESTS_PER_TARGET = 20
REQUEST_TIMEOUT_S = 6
INTERVAL_S = REQUEST_TIMEOUT_S + 1
MAX_START_LAG_S = 0.5
MAX_BODY = 131_072


def fetch(target, peer):
    host, path, status = TARGETS[target]
    try:
        result = subprocess.run(
            ["curl", "-q", "--noproxy", "*", "--proto", "=https", "--silent", "--show-error",
             "--connect-timeout", "3", "--max-time", "5", "--max-filesize", str(MAX_BODY),
             "--resolve", f"{host}:443:{peer}", "--output", "/dev/null",
             "--write-out", "%{http_code} %{size_download} %{time_total} %{remote_ip}",
             f"https://{host}{path}"],
            capture_output=True, text=True, timeout=REQUEST_TIMEOUT_S, check=False,
        )
        code, size, seconds, address = result.stdout.split()
        size, elapsed_ms = int(size), float(seconds) * 1000
        if (result.returncode != 0 or int(code) != status or address != peer
                or not math.isfinite(elapsed_ms) or not 0 <= elapsed_ms <= 6000):
            return None
        if (target == "cdn" and size != 0) or (target == "page" and not 0 < size <= MAX_BODY):
            return None
        return elapsed_ms, size
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def collect(peers, *, request=fetch, clock=time.monotonic, sleep=time.sleep):
    samples = {target: [] for target in TARGETS}
    started = clock()
    max_lag_s = 0.0
    for index, target in enumerate(tuple(TARGETS) * REQUESTS_PER_TARGET):
        due = started + index * INTERVAL_S
        remaining = due - clock()
        if remaining > 0:
            sleep(remaining)
        lag = clock() - due
        max_lag_s = max(max_lag_s, lag)
        if lag > MAX_START_LAG_S:
            break
        samples[target].append(request(target, peers[target]))
    return {
        "peers": peers,
        "samples": samples,
        "interval_s": INTERVAL_S,
        "max_start_lag_ms": round(max_lag_s * 1000),
    }


def _metrics(samples):
    durations = [item[0] if item is not None else None for item in samples]
    sizes = Counter(item[1] for item in samples if item is not None)
    return {
        **summarize(durations, 0),
        "received_bytes": sum(size * count for size, count in sizes.items()),
        "response_sizes": sorted(sizes),
        "size_counts": sizes,
    }


def compare(reference, selected):
    phases = {"off": reference, "selective": selected}
    groups = {
        phase: {target: _metrics(run["samples"][target]) for target in TARGETS}
        for phase, run in phases.items()
    }
    complete = all(group["succeeded"] == group["attempted"] == REQUESTS_PER_TARGET
                   for phase in groups.values() for group in phase.values())
    intervals = {phase: run.get("interval_s", 0.75) for phase, run in phases.items()}
    matched = (intervals["off"] == intervals["selective"]
               and reference["peers"] == selected["peers"]
               and all(groups["off"][target]["size_counts"]
                       == groups["selective"][target]["size_counts"] for target in TARGETS))
    for phase in groups.values():
        for group in phase.values():
            del group["size_counts"]
    result = {
        "result": "COMPARABLE_CLIENT_TIMES" if complete and matched else "PARTIAL",
        "groups": groups,
        "interval_s": intervals,
        "max_start_lag_ms": {phase: run["max_start_lag_ms"] for phase, run in phases.items()},
    }
    if complete and matched:
        result["delta_ms"] = {
            target: {
                key: round(groups["selective"][target][key] - groups["off"][target][key], 3)
                for key in ("p50_ms", "p95_ms")
            }
            for target in TARGETS
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    sample = commands.add_parser("collect")
    sample.add_argument("--page-peer", type=ipaddress.IPv4Address, required=True)
    sample.add_argument("--cdn-peer", type=ipaddress.IPv4Address, required=True)
    summary = commands.add_parser("compare")
    summary.add_argument("reference", type=Path)
    summary.add_argument("selected", type=Path)
    args = parser.parse_args()
    if args.action == "collect":
        if not all(addr.is_global and not addr.is_multicast for addr in (
            args.page_peer, args.cdn_peer,
        )):
            parser.error("public IPv4 peers are required")
        print(json.dumps(collect({"page": str(args.page_peer), "cdn": str(args.cdn_peer)})))
    else:
        off, active = (json.loads(path.read_text(encoding="utf-8"))
                       for path in (args.reference, args.selected))
        print(json.dumps(compare(off, active), sort_keys=True))


if __name__ == "__main__":
    main()
