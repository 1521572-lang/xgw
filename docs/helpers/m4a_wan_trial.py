"""Measure one bounded SQM upload trial against an operator-supplied IPv4 peer."""

from __future__ import annotations

import argparse
import ipaddress
import json
import math
import os
import subprocess
import time
from dataclasses import dataclass

from xgw.net.lan import valid_interface

from docs.helpers.m4a_cake_bench import ENV, stop, summarize_ping
from docs.helpers.wan_sqm_snapshot import SYS_NET, Link, read_link

DURATION_SECONDS = 12
PING_COUNT = 20
CONNECT_TIMEOUT_MS = 2000
STREAM_READY_SECONDS = 4
ROOTS = {"fq_codel", "cake"}


class TrialError(RuntimeError):
    """The trial could not establish comparable measurement conditions."""


@dataclass(frozen=True)
class Settings:
    link: Link
    source: str
    via: str | None
    table: str | int | None
    handle: str
    options: dict


def executable(*args: str, timeout: float = 3) -> str:
    return subprocess.check_output(args, timeout=timeout, text=True, env=ENV)


def ipv4_peer(value: str) -> str:
    address = ipaddress.IPv4Address(value)
    if address.is_loopback or address.is_multicast or address.is_link_local or address.is_reserved:
        raise ValueError("invalid_peer")
    if int(address) >> 24 == 0:
        raise ValueError("invalid_peer")
    return str(address)


def read_settings(interface: str, peer: str, discipline: str) -> Settings:
    link = read_link(SYS_NET, interface)
    routes = json.loads(executable("ip", "-j", "-4", "route", "get", peer))
    if (not isinstance(routes, list) or len(routes) != 1
            or not isinstance(routes[0], dict) or routes[0].get("dev") != interface):
        raise TrialError("wrong_route")
    source = ipv4_peer(routes[0].get("prefsrc", ""))
    queues = json.loads(executable("tc", "-j", "-d", "qdisc", "show", "dev", interface))
    if not isinstance(queues, list) or len(queues) != 1 or not isinstance(queues[0], dict):
        raise TrialError("expected_single_queue")
    root = queues[0]
    if root.get("root") is not True or root.get("kind") != discipline:
        raise TrialError("unexpected_root")
    handle = root.get("handle")
    options = root.get("options")
    if not isinstance(handle, str) or not isinstance(options, dict):
        raise TrialError("incomplete_queue")
    return Settings(link, source, routes[0].get("gateway"), routes[0].get("table"), handle, options)


def wait_for_stream(peer: str, port: int, process: subprocess.Popen) -> None:
    deadline = time.monotonic() + STREAM_READY_SECONDS
    while time.monotonic() < deadline and process.poll() is None:
        sockets = executable(
            "ss", "-Htnp", "state", "established", "dst", peer, "dport", "=", f":{port}",
            timeout=1,
        )
        # One TCP connection is control, the second is the single upload stream.
        owner = f"pid={process.pid},"
        if sum(owner in line for line in sockets.splitlines()) >= 2:
            return
        time.sleep(0.1)
    raise TrialError("upload_stream_unavailable")


def measure_load(source: str, peer: str, port: int, offered_mbps: int) -> tuple[float, dict]:
    argv = [
        "iperf3", "-c", peer, "-p", str(port), "-B", source, "-P", "1",
        "-b", f"{offered_mbps}M", "-t", str(DURATION_SECONDS), "-J",
        "--connect-timeout", str(CONNECT_TIMEOUT_MS),
    ]
    with subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=ENV,
    ) as process:
        try:
            wait_for_stream(peer, port, process)
            ping = subprocess.run(
                ["ping", "-4", "-n", "-I", source, "-c", str(PING_COUNT),
                 "-i", "0.2", "-W", "1", peer],
                timeout=8, capture_output=True, text=True, env=ENV, check=False,
            )
            if ping.returncode not in (0, 1):
                raise TrialError("ping_failed")
            if process.poll() is not None:
                raise TrialError("upload_ended_during_ping")
            rtt = summarize_ping(ping.stdout, check_counts=True)
            if rtt["sent"] != PING_COUNT or not 0 <= rtt["received"] <= PING_COUNT:
                raise TrialError("unexpected_ping_budget")
            output, _error = process.communicate(timeout=DURATION_SECONDS + 4)
            if process.returncode:
                raise TrialError("iperf_failed")
        finally:
            stop(process)
    try:
        result = json.loads(output)
        connected, = result["start"]["connected"]
        bps = result["end"]["sum_received"]["bits_per_second"]
        if connected.get("remote_host") != peer or connected.get("local_host") != source:
            raise TrialError("unexpected_iperf_endpoints")
        if type(bps) not in (int, float) or not math.isfinite(bps) or bps <= 0:
            raise TrialError("invalid_throughput")
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as exc:
        raise TrialError("invalid_iperf_result") from exc
    return bps / 1e6, rtt


def measure(
    interface: str, peer: str, port: int, discipline: str, pair: int, offered_mbps: int,
) -> dict:
    if not valid_interface(interface) or interface == "lo":
        raise TrialError("invalid_interface")
    peer = ipv4_peer(peer)
    if not 1 <= port <= 65535 or not 1 <= offered_mbps <= 1000 or pair <= 0:
        raise TrialError("invalid_trial_parameters")
    if discipline not in ROOTS:
        raise TrialError("invalid_discipline")
    before = read_settings(interface, peer, discipline)
    mbps, rtt = measure_load(before.source, peer, port, offered_mbps)
    if read_settings(interface, peer, discipline) != before:
        raise TrialError("interface_or_queue_changed")
    return {
        "pair": pair,
        "discipline": discipline,
        "qdisc": [{"kind": discipline, "root": True}],
        "receive_mbps": mbps,
        "loaded_rtt": rtt,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interface", required=True)
    parser.add_argument("--peer", required=True)
    parser.add_argument("--port", type=int, default=5201)
    parser.add_argument("--discipline", required=True, choices=sorted(ROOTS))
    parser.add_argument("--pair", required=True, type=int)
    parser.add_argument("--offered-mbps", required=True, type=int)
    args = parser.parse_args()
    try:
        if os.geteuid() == 0:
            raise TrialError("unprivileged_trial_required")
        result = measure(
            args.interface, args.peer, args.port, args.discipline, args.pair, args.offered_mbps,
        )
    except TrialError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        return 1
    except (subprocess.SubprocessError, OSError, ValueError, RuntimeError, RecursionError):
        print(json.dumps({"status": "blocked", "reason": "measurement_unavailable"}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
