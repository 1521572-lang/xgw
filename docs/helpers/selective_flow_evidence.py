"""Match private mpv TCP endpoints to accepted routes in the existing Xray journal."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from docs.helpers.selective_media_evidence import (
    MAX_LOG_ROWS,
    MIN_MEDIA_BYTES,
    number,
    read_intervals,
    read_log,
    read_rows,
)
from xgw.desync import route_evidence
from xgw.net.capture import CAPTURE_TAGS
from xgw.xraycore.access import endpoint, journal_identity, parse_accepted
from xgw.zapret2 import OUT

XRAY_UNIT = "xgw-xray.service"
MAX_CAPTURE_SECONDS = 180


def _qualified_flows(player, start, end):
    intervals = read_intervals(player, start, end)
    return {key for key, spans in intervals.items()
            if sum(count for _, _, count in spans) >= MIN_MEDIA_BYTES}


def media_flows(player, start, end):
    flows = _qualified_flows(player, start, end)
    if any(row.get("extra_read") is True for row in player):
        # A missed extra read must not erase a valid pair of playback ticks.
        # Keep fast-only flows too, and never add bytes from overlapping pairs.
        ticks = [row for row in player if row.get("extra_read") is not True]
        flows.update(_qualified_flows(ticks, start, end))
    endpoints = defaultdict(set)
    first_seen = {}
    for row in player:
        observed = row.get("socket_unix")
        if not number(observed) or not start <= observed <= end:
            continue
        for sample in row.get("sockets", []):
            key = sample["peer_ip"], sample["socket"]
            if key not in flows:
                continue
            local = sample.get("local_endpoint")
            endpoints[key].add(endpoint(local) if local else None)
            first_seen[key] = min(first_seen.get(key, observed), observed)
    return flows, endpoints, first_seen


def access_records(journal, snapshot, start, end):
    boot, pid = journal_identity(snapshot["xray_epoch"])
    records = defaultdict(list)
    for row in journal:
        if ((row.get("_SYSTEMD_UNIT"), row.get("_BOOT_ID"), row.get("_PID"))
                != (XRAY_UNIT, boot, pid)):
            continue
        when = int(row.get("__REALTIME_TIMESTAMP", "0")) / 1_000_000
        message = row.get("MESSAGE")
        if not start <= when <= end or not isinstance(message, str):
            continue
        accepted = parse_accepted(message)
        if accepted is None or accepted.inbound not in CAPTURE_TAGS:
            continue
        try:
            source, target = endpoint(accepted.source), endpoint(accepted.target)
        except ValueError:
            continue
        group = snapshot["tags"].get(accepted.outbound, {}).get("group")
        records[source, target].append(
            (when, group if group in route_evidence.GROUPS else "other")
        )
    return records


def _match_flows(player, journal, before, after, *, include_record_counts=False):
    start = player[0].get("capture_started_unix") if player else None
    begin = before["unix"]
    end = after["unix"]
    if not number(start) or not begin <= start < end <= begin + MAX_CAPTURE_SECONDS:
        return {"state": "inconclusive", "reason": "capture_window"}
    flows, endpoints, first_seen = media_flows(player, start, end)
    records = access_records(journal, before, start, end)
    grouped = Counter()
    unmatched = Counter()
    flow_keys = {}
    for key in sorted(flows):
        sources = endpoints[key]
        if len(sources) != 1 or None in sources:
            unmatched["local_endpoint_unconfirmed"] += 1
            continue
        (source,) = sources
        flow_keys[key] = source, (key[0], 443)
    uses = Counter(flow_keys.values())
    for key, endpoints_key in flow_keys.items():
        candidates = records.get(endpoints_key, ())
        if uses[endpoints_key] > 1 or len(candidates) > 1:
            unmatched["ambiguous"] += 1
        elif not candidates or candidates[0][0] > first_seen[key] + 2.5:
            unmatched["no_access_record"] += 1
        else:
            grouped[candidates[0][1]] += 1
    result = {
        "state": "observed" if grouped else "inconclusive",
        "qualified_flows": len(flows),
        "groups": dict(grouped),
        "unmatched": dict(unmatched),
        "client_zapret2_rule": before["client_zapret2_rule"],
    }
    if include_record_counts:
        result["capture_accept_records"] = dict(Counter(
            group for entries in records.values() for _, group in entries
        ))
    return result


def analyze(player, journal, before, after, *, observe_applied_change=False):
    if len(journal) >= MAX_LOG_ROWS:
        return {"state": "inconclusive", "reason": "journal_limit"}
    if any("socket_reads" in row for row in player):
        player = _capture_rows(player, before, after)
    try:
        route_evidence.deltas(before, after)
    except route_evidence.EvidenceError as exc:
        result = {"state": "inconclusive", "reason": "snapshots_incomparable",
                  "snapshot_reason": str(exc), **exc.details()}
        if (observe_applied_change and exc.details().get("field") == "applied_config"
                and type(before["monotonic_ns"]) is int and type(after["monotonic_ns"]) is int
                and 0 < before["monotonic_ns"] < after["monotonic_ns"]
                and all(snap["tags"].get(OUT, {}).get("group") == "zapret2"
                        for snap in (before, after))):
            # The reserved tag is meaningful within one Xray epoch. A changed
            # window can't establish which VPN endpoint was behind other tags.
            # Keep the primary window verdict and expose only exact journal matches.
            selected = {**before, "tags": {OUT: {"group": "zapret2"}}}
            matches = _match_flows(player, journal, selected, after, include_record_counts=True)
            if "qualified_flows" in matches:
                total = matches["qualified_flows"]
                accepted = matches["groups"].get("zapret2", 0)
                result["logged_zapret2"] = {
                    "accepted_flows": accepted, "unconfirmed_flows": total - accepted,
                    "qualified_flows": total,
                    "accepted_other_outbound_flows": matches["groups"].get("other", 0),
                    "unmatched": matches["unmatched"],
                    "capture_accept_records": matches["capture_accept_records"],
                }
        return result
    return _match_flows(player, journal, before, after, include_record_counts=observe_applied_change)


def _consistent_sockets(sockets, peers, counts):
    if not isinstance(sockets, list):
        return False
    seen = set()
    for sample in sockets:
        cookie, received = sample["socket"], sample["bytes_received"]
        if not isinstance(cookie, str) or not cookie or cookie in seen:
            return False
        if peers.setdefault(cookie, sample["peer_ip"]) != sample["peer_ip"]:
            return False
        seen.add(cookie)
        if received is None:
            continue
        if type(received) is not int or received < counts.get(cookie, 0):
            return False
        counts[cookie] = received
    return True


def _capture_rows(player, before, after):
    """Tie the early socket trace to the same host clock as the longer mpv trace."""
    begin, end = before["unix"], after["unix"]
    start = player[0]["capture_started_unix"]
    if (not all(map(number, (begin, start, end)))
            or not begin <= start < end <= begin + MAX_CAPTURE_SECONDS):
        return []
    # Both snapshots and mpv use the gateway's CLOCK_MONOTONIC. Reject a clock
    # step or an unrelated time base larger than one usable sample interval.
    offset = begin - before["monotonic_ns"] / 1e9
    if abs(end - after["monotonic_ns"] / 1e9 - offset) > 2.5:
        return []
    last = start
    counts = {}
    peers = {}
    window = []
    for row in player:
        at = row["unix"]
        if not number(at) or at < last or abs(at - row["mono"] - offset) > 2.5:
            return []
        if at > end:
            break
        extra = row.get("socket_reads", [])
        if (row.get("capture_started_unix") != start or not isinstance(extra, list)
                or len(extra) > 9 or (extra and row.get("eligible_phase") is not True)):
            return []
        last = at
        for read in (row, *extra):
            if not isinstance(read, dict):
                return []
            left, right = read.get("socket_start_unix"), read.get("socket_unix")
            if not number(left) or not number(right) or not last <= left <= right:
                return []
            if right > end:
                return window
            last = right
            sockets = read.get("sockets")
            if not _consistent_sockets(sockets, peers, counts):
                return []
            # Keep socket reads separate from playback ticks and inherit the
            # verified phase from the enclosing player observation.
            window.append({
                "capture_started_unix": start, "eligible_phase": row.get("eligible_phase"),
                "socket_start_unix": left, "socket_unix": right, "sockets": sockets,
                "extra_read": read is not row,
            })
    return window


def _route_verdict(flow, expected):
    groups = flow.get("groups", {})
    allowed = {"zapret2"} if expected == "selective" else {"xray", "sing-box"}
    if set(groups) - allowed:
        return "UNEXPECTED_ROUTE"
    if flow["state"] != "observed" or not groups:
        return "INCONCLUSIVE"
    if flow["client_zapret2_rule"] is not (expected == "selective"):
        return "RULE_MISMATCH"
    if flow["unmatched"] or sum(groups.values()) != flow["qualified_flows"]:
        return "PARTIAL"
    return "SELECTIVE_CONFIRMED" if expected == "selective" else "VPN_CONFIRMED"


def seek_flow(summary, samples, journal, before, after, expected):
    result, _ = seek_flow_window(summary, samples, journal, before, after, expected)
    return result


def _subscription_confirmed(window, journal, before, after, *, counter_pair=None):
    from xgw.desync import vpn_control

    # Only called after deltas() validated both snapshots. Preserve all access
    # records (including duplicates), but credit only the actual active tags.
    # A busy subscription elsewhere on the same core cannot qualify a pool flow.
    first, last = counter_pair if counter_pair is not None else (before, after)
    active = {tag: item for tag, item in before["tags"].items()
              if tag.startswith(("proxy-", "spare-"))
              and vpn_control._counter_activity(first, last, tag)}
    checked = _match_flows(window, journal, {**before, "tags": active}, after)
    return _route_verdict(checked, "vpn") == "VPN_CONFIRMED"


def seek_flow_window(summary, samples, journal, before, after, expected):
    """Keep the original socket rows in memory for a concurrent HTTPS control."""
    # Older standalone diagnostic archives do not include the playback helper.
    from docs.helpers.headless_playback import replay_with_samples

    if expected not in ("vpn", "selective", "subscription"):
        raise ValueError("invalid_route")
    playback, player = replay_with_samples(summary, samples, require_seek_window=300)
    window = []
    if playback["seek_evidence"] != "verified":
        flow = {"state": "inconclusive", "reason": "seek_unconfirmed"}
    elif any(type(snap.get("client_zapret2_rule")) is not bool for snap in (before, after)):
        flow = {"state": "inconclusive", "reason": "invalid_rule"}
    elif window := _capture_rows(player, before, after):
        flow = analyze(window, journal, before, after)
    else:
        flow = {"state": "inconclusive", "reason": "capture_window"}
    verdict = _route_verdict(flow, expected)
    if expected == "subscription":
        flow["subscription_verified"] = verdict == "VPN_CONFIRMED" and _subscription_confirmed(
            window, journal, before, after
        )
        if verdict == "VPN_CONFIRMED" and not flow["subscription_verified"]:
            verdict = "SUBSCRIPTION_UNCONFIRMED"
    return {
        **flow, "seek_evidence": playback["seek_evidence"],
        "playback_verified": playback["playback_verified"], "flow_seek": verdict,
        "ok": playback["ok"] and verdict in ("VPN_CONFIRMED", "SELECTIVE_CONFIRMED"),
    }, window


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--seek-summary", type=Path,
                        help="Also verify a private 300 s playback summary after a 480 s seek")
    parser.add_argument("--expect-route", choices=("vpn", "selective", "subscription"),
                        help="Check matched early sockets. Subscription requires bidirectional "
                             "activity on every matched subscription outbound")
    parser.add_argument("--observe-applied-change", action="store_true",
                        help="Report exact zapret2 journal matches in an otherwise inconclusive window")
    args = parser.parse_args()
    if (args.seek_summary is None) != (args.expect_route is None):
        parser.error("--seek-summary and --expect-route must be supplied together")
    if args.seek_summary and args.observe_applied_change:
        parser.error("--observe-applied-change is diagnostic only")
    try:
        before = route_evidence._read_snapshot(args.before)
        after = route_evidence._read_snapshot(args.after)
        journal = read_rows(sys.stdin.buffer)
        if args.seek_summary:
            result = seek_flow(args.seek_summary, args.player, journal, before, after,
                               args.expect_route)
        else:
            result = analyze(read_log(args.player), journal, before, after,
                             observe_applied_change=args.observe_applied_change)
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError):
        print(json.dumps({"state": "inconclusive", "reason": "invalid_evidence"}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if args.seek_summary is None or result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
