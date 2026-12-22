"""Verify concurrent media and ordinary HTTPS in Selective or after worker failure."""

import argparse
import json
import os
import sys
import time
from itertools import pairwise
from pathlib import Path

from docs.helpers.selective_flow_evidence import _subscription_confirmed, seek_flow_window
from docs.helpers.selective_media_evidence import MIN_MEDIA_BYTES, number, read_intervals, read_rows
from xgw.desync import route_evidence, vpn_access, vpn_control
from xgw.desync.experiment import private_path
from xgw.watch import checks
from xgw.zapret2 import OUT

CONTROL_HOST = "example.org"
BODY_LIMIT = 128 * 1024
US = vpn_access.MICROSECONDS


def _complete(record):
    size = record["bytes"]
    return (record["complete"] is True and type(record["http"]) is int and record["http"] == 200
            and type(size) is int and 0 < size < BODY_LIMIT)


def sample(port, output):
    """Make one fixed HTTPS request only on explicit opt-in. Never save the body."""
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("invalid_port")
    fd = os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        sockets = []
        start = time.time_ns() // 1000
        response = checks.http_get_via_proxy(
            "127.0.0.1", port, f"https://{CONTROL_HOST}/", timeout=5, silence=3,
            max_total=8, min_body=1, max_bytes=BODY_LIMIT, on_connect=sockets.append,
        )
        end = time.time_ns() // 1000
        source = sockets[0] if len(sockets) == 1 else None
        record = {"start_us": start, "end_us": end, "source": source, "host": CONTROL_HOST,
                  "http": response.status, "bytes": response.downloaded, "complete": response.ok}
        json.dump(record, stream, allow_nan=False)
    return {"ok": _complete(record) and source is not None, "https_complete": _complete(record)}


def _read_control(path):
    private_path(path)
    with path.open("rb") as stream:
        raw = stream.read(4097)
    if len(raw) > 4096:
        raise ValueError("control_size")
    return json.loads(raw)


def _connection(record):
    source = record["source"]
    start, end = record["start_us"], record["end_us"]
    if (record["host"] != CONTROL_HOST or not isinstance(source, list) or len(source) != 2
            or source[0] != "127.0.0.1" or type(source[1]) is not int or not 1 <= source[1] <= 65535
            or type(start) is not int or type(end) is not int or not 0 < end - start <= 10 * US):
        raise ValueError("invalid_control")
    return vpn_access.Connection(start, end, tuple(source), (CONTROL_HOST, 443), "http-in", "")


def _comparable(snapshots, *, selective):
    # The short counter sample must be nested in the player's capture, on both clocks.
    for row in snapshots:
        if not number(row["unix"]) or row["client_zapret2_rule"] is not selective:
            return False
    for first, last in pairwise(snapshots):
        route_evidence.deltas(first, last)
        elapsed = (last["monotonic_ns"] - first["monotonic_ns"]) / 1e9
        wall = last["unix"] - first["unix"]
        if wall <= 0 or abs(wall - elapsed) > 1:
            return False
    return True


def _overlap_observed_at(window, first, last, connection):
    # Count only a qualified player socket. A burst on a different small connection
    # or background growth on the same outbound is insufficient.
    intervals = read_intervals(window, first["unix"], last["unix"])
    observed = []
    for spans in intervals.values():
        received = 0
        for start, end, count in spans:
            if start * US < connection.end and end * US > connection.start:
                received += count
                if received >= MIN_MEDIA_BYTES:
                    observed.append(end)
                    break
    return min(observed, default=None)


def _match_control(connection, journal, first, last):
    # Keep the 512-row cut-off for the short window and the independent 5000-row
    # cut-off in seek_flow_window for the entire player journal.
    begin, end = (round(row["unix"] * US) for row in (first, last))
    rows = []
    for row in journal:
        stamp = row.get("__REALTIME_TIMESTAMP")
        if (not isinstance(stamp, str) or not stamp.isascii() or not stamp.isdecimal()
                or len(stamp) > 20):
            return {"state": "journal_unavailable"}
        if begin <= int(stamp) <= end:
            rows.append(row)
    result = vpn_access.match(connection, rows, first, last, include_role=True)
    if result.get("outbound_role") == "subscription":
        # Reuse the exact same match with only active tags eligible in the
        # second snapshot. No raw outbound tag needs to leave the matcher.
        active = {tag: item for tag, item in last["tags"].items()
                  if vpn_control._counter_activity(first, last, tag)}
        checked = vpn_access.match(connection, rows, first, {**last, "tags": active},
                                   include_role=True)
        result["counters_increased"] = checked.get("outbound_role") == "subscription"
    return result


def verify(summary, player, journal, before, first, last, after, control, *, transition=None):
    selective = transition is None
    if not selective:
        from docs.helpers.selective_fallback_evidence import worker_return

        if not worker_return(*transition, before):
            return {"ok": False, "reason": "worker_return_unconfirmed"}
    expected = "selective" if selective else "subscription"
    playback, window = seek_flow_window(summary, player, journal, before, after, expected)
    result = {"ok": False, "playback": playback, "https_complete": _complete(control)}
    if not playback["ok"]:
        return {**result, "reason": "playback_or_route_unconfirmed"}
    if not _comparable((before, first, last, after), selective=selective):
        return {**result, "reason": "incomparable_windows"}
    connection = _connection(control)
    route = _match_control(connection, journal, first, last)
    result["control_route"] = route
    if not result["https_complete"]:
        return {**result, "reason": "https_unconfirmed"}
    if route.get("outbound_role") != "subscription":
        return {**result, "reason": "subscription_unconfirmed"}
    if not route["counters_increased"]:
        return {**result, "reason": "subscription_counters_unconfirmed"}
    if selective:
        if not (first["tags"].get(OUT, {}).get("group") == "zapret2"
                and vpn_control._counter_activity(first, last, OUT)):
            return {**result, "reason": "selective_counters_unconfirmed"}
    elif not _subscription_confirmed(window, journal, before, after, counter_pair=(first, last)):
        return {**result, "reason": "media_counters_unconfirmed"}
    observed = _overlap_observed_at(window, first, last, connection)
    if observed is None:
        return {**result, "reason": "media_overlap_unconfirmed"}
    if not selective:
        # This interval includes launching the player and seeking. It is not
        # the worker failure time or the time of the first delivered packet.
        control_at = transition[2]["evidence"]["vpn_control_at"]
        result["vpn_control_to_media_overlap_s"] = round(observed - control_at, 3)
        result["worker_fallback_verified"] = True
    return {**result, "ok": True, "media_overlap": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    request = commands.add_parser("sample", help="One explicit control via local XGW http-in")
    request.add_argument("--live", action="store_true", required=True)
    request.add_argument("--port", type=int, required=True)
    request.add_argument("--output", type=Path, required=True)
    replay = commands.add_parser("verify", help="Offline Selective replay with journal on stdin")
    fallback = commands.add_parser("fallback", help="Offline worker failure replay with new "
                                   "subscription playback and control, journal on stdin")
    for action in (replay, fallback):
        for option in ("summary", "player", "before", "control-before", "control-after", "after",
                       "control"):
            action.add_argument("--" + option, type=Path, required=True)
    for option in ("active-status", "active-route", "fallback-status"):
        fallback.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "sample":
            result = sample(args.port, args.output)
        else:
            transition = None
            if args.action == "fallback":
                transition = tuple(route_evidence._read_snapshot(path) for path in
                                   (args.active_status, args.active_route, args.fallback_status))
            snapshots = [route_evidence._read_snapshot(path) for path in
                         (args.before, args.control_before, args.control_after, args.after)]
            result = verify(args.summary, args.player, read_rows(sys.stdin.buffer),
                            *snapshots, _read_control(args.control), transition=transition)
    except route_evidence.EvidenceError:
        result = {"ok": False, "reason": "snapshots_incomparable"}
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError,
            RecursionError):
        result = {"ok": False, "reason": "invalid_or_missing_evidence"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
