"""Inspect saved phases and sample up to three recent timeouts using temporary cores."""

import argparse
import ast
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
from xgw import config, engine, fetch, log
from xgw.freepool import pool, probe, traffic
from xgw.freepool.models import Access, Backend
from xgw.freepool.store import PoolStore
from xgw.generator import validate
from xgw.net import cmd
from xgw.paths import Paths
from xgw.watch.scan import SCAN_CAP_BYTES, body_cap

EGRESS_WINDOW = 72  # Core startup, bounded HTTPS probe and cleanup.


def recent_timeouts(cfg, store, now):
    records = store.candidates()
    result = {}
    for source in cfg.free_pool.providers:
        for variant, _ in store.catalog(source, now):
            if variant.access != Access.FREE or variant.variant_id in result:
                continue
            row = records.get(variant.variant_id, {})
            timestamp = traffic.evidence_time(row.get("checked_at"))
            if row.get("verdict") == "TIMEOUT" and now - 86400 <= timestamp <= now:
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


def sample(cfg, paths, store, rows, scratch, *, egress_tcp=False):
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
    with tempfile.TemporaryDirectory(prefix="r50-", dir=scratch) as directory:
        worker = pool.FreePool(cfg, Paths(Path(directory)))
        for variant, _, _ in rows:
            if not limits.get(variant.backend, 0) or variant.credentials_expired(time.time()):
                continue
            if egress_tcp and (variant.transport != "tcp" or not 1 <= variant.port <= 65535):
                continue
            try:
                address = ipaddress.IPv4Address(variant.address)
            except ipaddress.AddressValueError:
                continue
            endpoint = (address, variant.port, variant.transport)
            if not address.is_global or fetch.is_bogon(str(address)) or endpoint in endpoints:
                continue
            egress = None
            if egress_tcp:
                outcome, egress = probe_egress(worker, variant, address, mark, xray)
            else:
                outcome = worker._check_proxy(variant, mark=mark, xray_bin=xray)
            if outcome is None:
                continue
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
            if egress is not None:
                print(json.dumps({"backend": variant.backend, "egress_tcp": egress}))
            summary[variant.backend, verdict, stage, phase, kind] += 1
            if not any(limits.values()):
                break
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
    args = parser.parse_args()
    if args.egress_tcp and args.sample is None:
        parser.error("--egress-tcp requires --sample")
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
        sample(cfg, paths, store, rows, args.sample, egress_tcp=args.egress_tcp)


if __name__ == "__main__":
    main()
