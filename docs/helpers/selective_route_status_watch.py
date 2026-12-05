"""Observe published Selective status and the applied client rule during a live test."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter

from xgw import zapret2
from xgw.apply.applier import WRITE_FINGERPRINT_LENGTH
from xgw.desync.route_evidence import _read_config
from xgw.paths import Paths

STATES = {"active", "pending", "preparing", "fallback", "off", "blocked", "unknown"}
PROBE_FAILURES = {
    "youtube_page_probe_failed": "page",
    "youtube_cdn_probe_failed": "cdn",
}
REASONS = {
    "route_reconcile", "route_unconfirmed", "probe_inbound", "nfqueue", *PROBE_FAILURES,
}
HEALTH_PHASES = {"checks", "complete"}


def identity(path):
    info = path.stat()
    return info.st_ino, info.st_mtime_ns, info.st_size


def status_row(applied, status, status_is_newer):
    view = status.get("zapret2") or {}
    state, reason = view.get("state"), view.get("reason")
    phase = (status.get("watchdog") or {}).get("phase")
    row = {
        "client_rule": zapret2.active(applied) and not zapret2.standalone(applied),
        "state": state if state in STATES else "unknown",
        "reason": reason if reason in REASONS else None,
        "phase": phase if phase in HEALTH_PHASES else None,
        "status_is_newer": status_is_newer,
    }
    probes = view.get("transport_probes")
    if not isinstance(probes, dict):
        return row
    if state == "fallback" and (target := PROBE_FAILURES.get(reason)):
        probe = probes.get(target)
        if isinstance(probe, dict) and probe.get("ok") is False:
            row["failed_probe"] = {
                field: probe[field] for field in ("started_at", "elapsed_ms", "phase", "kind")
                if field in probe
            }
    if status_is_newer and state == "active" and row["client_rule"]:
        timings = {}
        for target in ("page", "cdn"):
            probe = probes.get(target)
            if isinstance(probe, dict) and probe.get("ok") is True:
                timings[target] = {
                    "started_at": probe.get("started_at"), "elapsed_ms": probe.get("elapsed_ms"),
                }
        if timings:
            row["successful_probes"] = timings
    return row


def observe(paths, seconds, *, write_fingerprints=False):
    config_path, status_path = paths.xray_config_file, paths.status_file
    started = time.monotonic()
    last_stamps = None
    rows = Counter()
    while time.monotonic() < started + seconds:
        try:
            stamps = identity(config_path), identity(status_path)
            if stamps != last_stamps:
                config_bytes = _read_config(config_path)
                config = json.loads(config_bytes)
                status = json.loads(_read_config(status_path))
                if stamps == (identity(config_path), identity(status_path)):
                    observed_mono_ns = time.monotonic_ns() if write_fingerprints else None
                    last_stamps = stamps
                    row = status_row(config, status, stamps[1][1] > stamps[0][1])
                    if write_fingerprints:
                        row["fingerprint"] = hashlib.sha256(
                            config_bytes
                        ).hexdigest()[:WRITE_FINGERPRINT_LENGTH]
                        row["observed_mono_ns"] = observed_mono_ns
                    kind = "sample"
                    if row["status_is_newer"] and not row["client_rule"]:
                        if row["state"] == "active":
                            kind = "active_without_rule"
                        elif row["reason"] == "route_reconcile":
                            kind = "route_reconcile"
                    if row["state"] == "active" and row["client_rule"]:
                        kind = "active_with_rule"
                    rows[kind] += 1
                    print(json.dumps(dict(event=kind, elapsed_s=round(time.monotonic()-started, 3),
                                          observed_unix=time.time(), **row)), flush=True)
        except (OSError, ValueError, AttributeError, TypeError):
            rows["unreadable"] += 1
        time.sleep(0.1)
    end = {"event": "end", "observed_unix": time.time(), "counts": dict(rows)}
    if write_fingerprints:
        end["observed_mono_ns"] = time.monotonic_ns()
    print(json.dumps(end), flush=True)
    return 0 if last_stamps is not None and not rows["active_without_rule"] else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, choices=range(1, 331), metavar="1..300",
                        default=240)
    parser.add_argument("--write-fingerprints", action="store_true",
                        help="include private fingerprints for comparing with configuration logs")
    args = parser.parse_args()
    raise SystemExit(observe(Paths.from_env(), args.seconds,
                             write_fingerprints=args.write_fingerprints))
