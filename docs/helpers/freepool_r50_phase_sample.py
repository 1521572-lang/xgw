"""Inspect saved phases and sample up to three recent timeouts using temporary cores."""

import argparse
import ast
import errno
import ipaddress
import json
import subprocess
import tempfile
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path
from urllib.parse import urlsplit

from docs.helpers.cdn_tcp_observation import INTERVAL, sample_sockets, summarize
from docs.helpers.selective_probe_watch import parse_socket_stats
from xgw import config, engine, fetch, log, marknet
from xgw.freepool import pool, probe, traffic
from xgw.freepool.models import Access, Backend
from xgw.freepool.store import PoolStore
from xgw.generator import validate
from xgw.net import cmd
from xgw.paths import Paths
from xgw.watch.scan import SCAN_CAP_BYTES, body_cap

EGRESS_WINDOW = 72  # Core startup, bounded HTTPS probe and cleanup.
DIRECT_TCP_TIMEOUT = 4.0


def recent_timeouts(cfg, store, now):
    return recent_records(cfg, store, now, verdicts={"TIMEOUT"}, age=86400)


def recent_records(cfg, store, now, *, verdicts, age):
    records = store.candidates()
    result = {}
    for source in cfg.free_pool.providers:
        for variant, _ in store.catalog(source, now):
            if variant.access != Access.FREE or variant.variant_id in result:
                continue
            row = records.get(variant.variant_id, {})
            timestamp = traffic.evidence_time(row.get("checked_at"))
            if row.get("verdict") in verdicts and now - age <= timestamp <= now:
                result[variant.variant_id] = (variant, row, timestamp)
    return sorted(result.values(), key=lambda item: item[2], reverse=True)


def writer_fields(path):
    try:
        module = ast.parse(path.read_text(encoding="utf-8"))
        owner = next(node for node in module.body
                     if isinstance(node, ast.ClassDef) and node.name == "FreePool")
        record = next(node for node in owner.body
                      if isinstance(node, ast.FunctionDef) and node.name == "_record")
    except (OSError, ValueError, SyntaxError, StopIteration):
        return "unknown"
    for item in ast.walk(record):
        if not isinstance(item, ast.Dict):
            continue
        keys = {key.value for key in item.keys
                if isinstance(key, ast.Constant) and isinstance(key.value, str)}
        if {"checked_at", "verdict"} <= keys:
            return "present" if {"stage", "probe_phase", "probe_kind"} <= keys else "missing"
    return "unknown"


def audit(paths, rows):
    summary = Counter()
    for _, record, _ in rows:
        if "stage" not in record or "probe_phase" not in record:
            summary["fields_missing"] += 1
        elif traffic._known(record["probe_phase"], traffic.PROBE_PHASES) != "unknown":
            summary["phase_known"] += 1
        else:
            summary["phase_unknown"] += 1
    print(json.dumps({"timeouts": len(rows), **summary,
                      "installed_writer_fields": writer_fields(
                          paths.lib_dir / "xgw" / "freepool" / "pool.py",
                      )}))


def read_egress(peer, port):
    try:
        listing = cmd.run(
            ["ss", "-HtaOeinp", "state", "big", "dst", "=", f"{peer}:{port}"],
            timeout=1,
        )
        return parse_socket_stats(listing, peer_port=port)
    except (cmd.CommandError, ValueError):
        return {"state": "unavailable", "sockets": []}


def probe_egress(worker, variant, address, mark, xray):
    hosts, reason = probe.server_hosts(variant, worker.cfg, mark, resolve=worker.resolve)
    if reason:
        return probe.Outcome("UNTESTED", stage="endpoint_validation"), {"state": "not_started"}
    peer, port = str(address), variant.port
    baseline = read_egress(peer, port)
    process = None

    def spawn(*args, **kwargs):
        nonlocal process
        process = subprocess.Popen(*args, **kwargs)
        return process

    def read():
        if process is None or process.poll() is not None:
            return {"state": "read", "sockets": []}
        observed = read_egress(peer, port)
        if process.poll() is not None:
            return {"state": "read", "sockets": []}
        return observed

    started = time.monotonic()
    with sample_sockets(read, window=EGRESS_WINDOW, limit=int(EGRESS_WINDOW / INTERVAL)) as samples:
        outcome = probe.check_xray(
            variant, worker.cfg, xray, worker.paths.run / "freepool", spawn=spawn, hosts=hosts,
        )
        finished = time.monotonic()
    if process is None:
        return outcome, {"state": "not_started"}
    tls_timeout = (
        outcome.verdict == "TIMEOUT" and outcome.probe_phase == "tls"
        and outcome.tls_wait is not None and outcome.tls_wait.limit != "before_handshake"
    )
    report = summarize(baseline, samples, peer=peer, pid=process.pid, started=started,
                       finished=finished, tls_timeout=tls_timeout)
    return outcome, report


def direct_tcp(address, port, mark):
    started = time.monotonic()
    try:
        with marknet.connect_marked(address, port, timeout=DIRECT_TCP_TIMEOUT, mark=mark):
            state = "connected"
    except TimeoutError:
        state = "timeout"
    except marknet.MarkUnavailable:
        state = "unavailable"
    except OSError as exc:
        state = {errno.ECONNREFUSED: "refused", errno.ENETUNREACH: "unreachable",
                 errno.EHOSTUNREACH: "unreachable"}.get(exc.errno, "local_error")
    return {"state": state, "elapsed_ms": round((time.monotonic() - started) * 1000)}


def paired_probe(worker, variant, address, mark, xray):
    before = direct_tcp(str(address), variant.port, mark)
    outcome, egress = probe_egress(worker, variant, address, mark, xray)
    after = direct_tcp(str(address), variant.port, mark)
    return outcome, egress, {"before": before, "after": after}


def sample(cfg, paths, store, rows, scratch, *, egress_tcp=False, paired_tcp=False):
    mark = engine.bypass_mark(cfg, log.get_logger("r50-sample"))
    target = urlsplit(cfg.probe.url)
    if (cfg.free_pool.mode != "observe" or store.background_paused() or not mark
            or not target.hostname or target.scheme != "https" or target.username is not None
            or not 0 < body_cap(cfg.probe.url) <= SCAN_CAP_BYTES):
        print("SAMPLE=NOT_RUN gateway_policy_or_probe_unavailable")
        return
    xray = validate.find_xray(None, paths)
    cfg = replace(cfg, probe=replace(cfg.probe, trace_url=""))
    if egress_tcp and xray is None:
        print("SAMPLE=NOT_RUN xray_unavailable")
        return
    limits = {Backend.XRAY: 2} if egress_tcp else {Backend.XRAY: 2, Backend.SINGBOX: 1}
    endpoints = set()
    summary = Counter()
    selected = [(entry, "timeout") for entry in rows]
    if paired_tcp:
        healthy = recent_records(
            cfg, store, time.time(), verdicts={"OK", "SLOW"}, age=traffic.FRESH,
        )
        selected.extend((entry, "control") for entry in healthy if entry[0].backend == Backend.XRAY)
    control_attempted = False
    with tempfile.TemporaryDirectory(prefix="r50-", dir=scratch) as directory:
        worker = pool.FreePool(cfg, Paths(Path(directory)))
        for (variant, record, _), group in selected:
            available = not control_attempted if group == "control" else limits.get(variant.backend)
            if not available or variant.credentials_expired(time.time()):
                continue
            if egress_tcp and (variant.transport != "tcp" or not 1 <= variant.port <= 65535):
                continue
            if paired_tcp and not traffic.credentials_match(variant, record):
                continue
            try:
                address = ipaddress.IPv4Address(variant.address)
            except ipaddress.AddressValueError:
                continue
            endpoint = (address, variant.port, variant.transport)
            if not address.is_global or fetch.is_bogon(str(address)) or endpoint in endpoints:
                continue
            egress = None
            if paired_tcp:
                outcome, egress, direct = paired_probe(worker, variant, address, mark, xray)
                print(json.dumps({
                    "group": group, "result": traffic._known(
                        outcome.verdict, traffic.FAILURE_VERDICTS | {"OK", "SLOW"},
                    ), "egress_tcp": egress, "direct_tcp": direct,
                }))
            elif egress_tcp:
                outcome, egress = probe_egress(worker, variant, address, mark, xray)
            else:
                outcome = worker._check_proxy(variant, mark=mark, xray_bin=xray)
            if outcome is None:
                continue
            if group == "control":
                control_attempted = True
            else:
                limits[variant.backend] -= 1
            endpoints.add(endpoint)
            worker._record(variant, outcome)
            if outcome.verdict == "CANCELLED":
                summary[variant.backend, "CANCELLED", "unknown", "unknown", "cancelled"] += 1
                continue
            saved = worker.store.candidates()[variant.variant_id]
            stage = traffic._known(saved["stage"], traffic.FAILURE_STAGES)
            phase = traffic._known(saved["probe_phase"], traffic.PROBE_PHASES)
            kind = traffic._known(saved["probe_kind"], traffic.PROBE_KINDS)
            verdict = traffic._known(saved["verdict"], traffic.FAILURE_VERDICTS | {"OK", "SLOW"})
            if timing := saved.get("tls_wait"):
                print(json.dumps({"backend": variant.backend, "tls_wait": timing}))
            if egress is not None and not paired_tcp:
                print(json.dumps({"backend": variant.backend, "egress_tcp": egress}))
            summary[variant.backend, verdict, stage, phase, kind] += 1
            if not any(limits.values()) and (not paired_tcp or control_attempted):
                break
    if paired_tcp and not control_attempted:
        print("CONTROL=NOT_RUN no_recent_distinct_healthy_xray_tcp")
    if not summary:
        print("SAMPLE=NOT_RUN no_eligible_recent_timeouts")
        return
    for (backend, verdict, stage, phase, kind), count in sorted(summary.items()):
        print(json.dumps({"backend": backend, "verdict": verdict, "stage": stage,
                          "phase": phase, "kind": kind, "count": count}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, metavar="PRIVATE_SCRATCH")
    parser.add_argument("--tls-only", action="store_true")
    parser.add_argument("--egress-tcp", action="store_true")
    parser.add_argument("--paired-tcp", action="store_true")
    args = parser.parse_args()
    if args.egress_tcp and args.sample is None:
        parser.error("--egress-tcp requires --sample")
    if args.paired_tcp and not (args.sample and args.egress_tcp and args.tls_only):
        parser.error("--paired-tcp requires --sample, --egress-tcp and --tls-only")
    paths = Paths.from_env()
    cfg, _ = config.load(paths.config_file)
    store = PoolStore(paths, strict_reads=True)
    rows = recent_timeouts(cfg, store, time.time())
    if args.tls_only:
        rows = [entry for entry in rows if entry[1].get("probe_phase") == "tls"]
    if args.sample is None:
        audit(paths, rows)
    else:
        if paths.root != Path("/") or not args.sample.is_dir():
            parser.error("sample requires the actual gateway and a private scratch directory")
        sample(cfg, paths, store, rows, args.sample, egress_tcp=args.egress_tcp,
               paired_tcp=args.paired_tcp)


if __name__ == "__main__":
    main()
