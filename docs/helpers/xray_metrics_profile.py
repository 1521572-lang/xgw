"""Measure read-only Xray traffic queries on an isolated loopback fixture."""

from __future__ import annotations

import argparse
import http.client
import json
import os
import resource
import subprocess
import tempfile
import time
from collections.abc import Iterable
from contextlib import ExitStack, contextmanager
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from statistics import median

from docs.helpers.freepool_lifecycle import LOOPBACK, ProbeOrigin, ports, serving, xray_running
from docs.helpers.r20_metrics_socket_vm import fixture_config
from xgw.paths import Paths
from xgw.xraycore import metrics
from xgw.xraycore.api import bounded_run, server_address

DIRECTIONS = ("uplink", "downlink")
PREFIX = "outbound>>>proxy-"
TARGETS = (16, 128)


def fixture(paths: Paths, tags: tuple[str, ...], proxy: int, origin: int) -> dict:
    conf = fixture_config(paths.xray_metrics_socket)
    conf["inbounds"][0]["tag"] = metrics.INBOUND_TAG
    conf["routing"]["rules"][0]["inboundTag"] = [metrics.INBOUND_TAG]
    conf["api"] = {"tag": "api", "listen": str(paths.xray_api_socket),
                   "services": ["StatsService"]}
    conf["policy"] = {"system": {
        "statsOutboundUplink": True, "statsOutboundDownlink": True,
    }}
    conf["inbounds"].append({
        "tag": "fixture-http", "listen": LOOPBACK, "port": proxy, "protocol": "http",
    })
    for tag in tags:
        conf["outbounds"].append({
            "tag": tag, "protocol": "freedom", "settings": {"redirect": f"{LOOPBACK}:{origin}"},
        })
        conf["routing"]["rules"].append({
            "type": "field", "inboundTag": ["fixture-http"], "domain": [f"full:{tag}.invalid"],
            "outboundTag": tag,
        })
    return conf


def seed_traffic(proxy: int, tags: tuple[str, ...]) -> None:
    for tag in tags:
        conn = http.client.HTTPConnection(LOOPBACK, proxy, timeout=4)
        try:
            conn.request("GET", f"http://{tag}.invalid/trace", headers={"Connection": "close"})
            reply = conn.getresponse()
            if reply.status != 200 or reply.read() != b"loc=DE\n":
                raise RuntimeError(f"loopback request failed for {tag}: HTTP {reply.status}")
        finally:
            conn.close()


def http_counters(paths: Paths, tags: tuple[str, ...]) -> dict:
    snapshot = metrics.fetch_applied(paths)
    counts = metrics.outbound_stats(snapshot)
    if counts is None:
        raise RuntimeError("metrics response has no outbound counters")
    return {tag: {direction: metrics.byte_counter(counts.get(tag, {}).get(direction))
                  for direction in DIRECTIONS} for tag in tags}


def query_counters(binary: Path, endpoint: Path, tags: tuple[str, ...], pattern: str) -> dict:
    rc, stdout, stderr = bounded_run([
        str(binary), "api", "statsquery", "-s", server_address(str(endpoint)),
        "-t", "4", "-pattern", pattern, "-reset=false",
    ], timeout=5.0)
    if rc:
        raise RuntimeError(f"statsquery failed with code {rc}: {stderr.strip()}")
    rows = ((stat["name"], stat.get("value", 0)) for stat in json.loads(stdout)["stat"])
    return collect_counters(rows, tags)


def collect_counters(rows: Iterable[tuple[str, int | str]], tags: tuple[str, ...]) -> dict:
    result: dict[str, dict[str, int]] = {}
    for name, value in rows:
        scope, tag, kind, direction = name.split(">>>")
        if scope != "outbound" or tag not in tags or kind != "traffic" or direction not in DIRECTIONS:
            raise RuntimeError("statsquery returned a counter outside the requested fixture scope")
        if isinstance(value, str) and value.isascii() and value.isdecimal():
            value = int(value)
        count = metrics.byte_counter(value)
        if count is None or direction in result.get(tag, {}):
            raise RuntimeError("statsquery returned a malformed or duplicate counter")
        result.setdefault(tag, {})[direction] = count
    return result


@contextmanager
def open_stats_channel(endpoint: Path):
    # The acceptance task generates these modules from the pinned Xray release proto.
    import command_pb2
    import command_pb2_grpc
    import grpc

    options = (("grpc.enable_retries", 0), ("grpc.enable_http_proxy", 0))
    with grpc.insecure_channel(server_address(str(endpoint)), options=options) as channel:
        grpc.channel_ready_future(channel).result(timeout=5.0)
        stub = command_pb2_grpc.StatsServiceStub(channel)

        def read(tags: tuple[str, ...], pattern: str) -> dict:
            request = command_pb2.QueryStatsRequest(pattern=pattern, reset=False)
            response = stub.QueryStats(request, timeout=4.0)
            return collect_counters(((row.name, row.value) for row in response.stat), tags)

        def sample_allocations() -> tuple[int, int]:
            sample = stub.GetSysStats(command_pb2.SysStatsRequest(), timeout=4.0)
            return sample.TotalAlloc, sample.Mallocs

        yield read, sample_allocations


def server_cpu(pid: int) -> float:
    # Fields 14 and 15 in /proc/<pid>/stat are user and system CPU time in clock ticks.
    fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def client_cpu() -> tuple[float, float]:
    own = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime, children.ru_utime + children.ru_stime


def allocations(paths: Paths) -> tuple[int, int]:
    data = metrics.fetch_applied(paths)["memstats"]
    return data["TotalAlloc"], data["Mallocs"]


def measure(read, expected: dict, sample_allocations, pid: int, polls: int) -> dict:
    alloc_bytes, alloc_count = sample_allocations()
    cpu = server_cpu(pid)
    own, child = client_cpu()
    durations = []
    for _ in range(polls):
        started = time.perf_counter_ns()
        actual = read()
        durations.append(time.perf_counter_ns() - started)
        if actual != expected:
            raise RuntimeError("the sampled counters differ from the quiescent fixture")
    cpu_delta = server_cpu(pid) - cpu
    own_after, child_after = client_cpu()
    bytes_after, count_after = sample_allocations()
    return {"polls": polls, "median_us": round(median(durations) / 1000, 3),
            "total_ms": round(sum(durations) / 1e6, 3),
            "server_cpu_ms": round(cpu_delta * 1000, 3),
            "python_cpu_ms": round((own_after - own) * 1000, 3),
            "cli_cpu_ms": round((child_after - child) * 1000, 3),
            "server_alloc_bytes": bytes_after - alloc_bytes,
            "server_alloc_count": count_after - alloc_count}


def profile(binary: Path, root: Path, size: int, polls: int, *, persistent_grpc: bool) -> None:
    tags = tuple(f"proxy-{index:03d}" for index in range(size))
    one = tags[:1]
    paths = Paths(root / str(size))
    paths.ensure()
    paths.xray_metrics_socket.parent.mkdir()
    with ExitStack() as stack:
        origin = stack.enter_context(serving(ThreadingHTTPServer((LOOPBACK, 0), ProbeOrigin)))
        proxy, = ports(1)
        config = fixture(paths, tags, proxy, origin)
        proc = stack.enter_context(xray_running(binary, paths.xray_config_dir, "config", config, proxy))
        seed_traffic(proxy, tags)
        full = partial(http_counters, paths, tags)
        deadline = time.monotonic() + 4
        expected = full()
        while not all(all(value is not None and value > 0 for value in directions.values())
                      for directions in expected.values()):
            if time.monotonic() >= deadline:
                raise RuntimeError("loopback traffic did not fill every fixture counter")
            time.sleep(0.05)
            expected = full()
        single = {one[0]: expected[one[0]]}
        if persistent_grpc:
            reader, sample = stack.enter_context(open_stats_channel(paths.xray_api_socket))
            label = "GRPC"
            if reader((), "outbound>>>proxy-missing>>>") != {}:
                raise RuntimeError("the gRPC response for a missing counter was not empty")
            snapshots = [sample() for _ in range(5)]
            for before, after in zip(snapshots, snapshots[1:]):
                row = {"outbounds": size, "server_alloc_bytes": after[0] - before[0],
                       "server_alloc_count": after[1] - before[1]}
                print("ALLOCATION_BASELINE " + json.dumps(row), flush=True)
            print(f"GRPC_CHANNEL=PASS outbounds={size} missing_counter=empty", flush=True)
        else:
            reader = partial(query_counters, binary, paths.xray_api_socket)
            sample = partial(allocations, paths)
            label = "QUERY"
        operations = [
            ("HTTP_GROUP", full, expected),
            (f"{label}_GROUP", partial(reader, tags, PREFIX), expected),
            ("HTTP_ONE", partial(http_counters, paths, one), single),
            (f"{label}_ONE", partial(reader, one, f"outbound>>>{one[0]}>>>"), single),
        ]
        for name, read, counters in operations:
            if read() != counters:
                raise RuntimeError(f"{name} returned incompatible counters")
        print(f"COUNTER_PARITY=PASS outbounds={size}", flush=True)
        print(f"CPU_TICKS_PER_SECOND={os.sysconf('SC_CLK_TCK')}", flush=True)
        for batch in range(4):
            order = operations[batch:] + operations[:batch]
            for name, read, counters in order:
                row = measure(read, counters, sample, proc.pid, polls)
                row.update(outbounds=size, batch=batch + 1, method=name)
                print("METRICS_PROFILE " + json.dumps(row), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xray", type=Path, required=True)
    parser.add_argument("--polls", type=int, default=128)
    parser.add_argument("--persistent-grpc", action="store_true",
                        help="compare HTTP to one reused gRPC channel using the generated Xray stub")
    args = parser.parse_args()
    if not args.xray.is_absolute() or not args.xray.is_file() or not os.access(args.xray, os.X_OK):
        parser.error("--xray must point to a pinned executable")
    if not 32 <= args.polls <= 256:
        parser.error("--polls must be between 32 and 256")
    if os.geteuid() == 0:
        parser.error("run as an ordinary account in a disposable VM")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=8)
    if {path.name for path in Path("/sys/class/net").iterdir()} != {"lo"}:
        parser.error("start the VM without a network adapter")
    with tempfile.TemporaryDirectory(prefix="xgw-met-profile-", dir="/tmp") as work:
        for size in TARGETS:
            profile(args.xray, Path(work), size, args.polls, persistent_grpc=args.persistent_grpc)
    print("CLEANUP=PASS", flush=True)


if __name__ == "__main__":
    main()
