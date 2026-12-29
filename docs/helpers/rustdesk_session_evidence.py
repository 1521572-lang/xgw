"""Verify one privately recorded RustDesk session without opening sockets or querying Xray."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from xgw.desync import route_evidence, vpn_access, vpn_control
from xgw.desync.experiment import private_path
from xgw.net.capture import CAPTURE_TAGS
from xgw.xraycore.access import Accepted, destination, endpoint, journal_identity, parse_accepted

from .selective_media_evidence import number, read_log

STAGES = {"before": False, "selective": True, "restored": False}
PORTS = {"tcp": range(21115, 21120), "udp": (21116,)}
UDP = re.compile(
    r"(?:^|[ \t])from (?:udp:)?(?P<source>\S+) accepted udp:"
    r"(?P<target>[^\s/?#@\\]+) "
    r"\[(?P<inbound>[^\s\[\]]+) (?:->|>>|==>) (?P<outbound>[^\s\[\]]+)\]"
)


def _accepted(message: str, transport: str) -> Accepted | None:
    if transport == "tcp":
        return parse_accepted(message)
    if "\r" in message or "\n" in message:
        return None
    match = UDP.search(message)
    return Accepted(*match.groups()) if match else None


def _outbounds(record: dict, journal: list[dict], epoch: str) -> list[str]:
    """Match the actual client socket and peer. A destination port alone proves nothing."""
    boot, pid = journal_identity(epoch)
    source = endpoint(record["source"])
    target = destination(record["target"])
    transport = record["transport"]
    if target[1] not in PORTS[transport] or record["inbound"] not in CAPTURE_TAGS:
        raise ValueError("invalid_service")
    matches = []
    for row in journal:
        if ((row.get("_SYSTEMD_UNIT"), row.get("_BOOT_ID"), row.get("_PID"))
                != (vpn_access.UNIT, boot, pid)):
            continue
        stamp = row["__REALTIME_TIMESTAMP"]
        if not isinstance(stamp, str) or not re.fullmatch(r"[0-9]{1,20}", stamp):
            raise ValueError("invalid_timestamp")
        if not record["start_us"] <= int(stamp) <= record["end_us"]:
            continue
        accepted = _accepted(row["MESSAGE"], transport)
        if accepted is None or accepted.inbound != record["inbound"]:
            continue
        try:
            if endpoint(accepted.source) == source and destination(accepted.target) == target:
                matches.append(accepted.outbound)
        except ValueError:
            continue
    return matches


def verify(record: dict, journal: list[dict], before: dict, after: dict) -> dict:
    """Return only public enum labels. A route match is distinct from a working session."""
    site, stage, transport = record["site"], record["stage"], record["transport"]
    if (site not in ("gateway", "lan") or stage not in STAGES or transport not in PORTS
            or record["session"] not in ("connected", "failed", "unknown")):
        raise ValueError("invalid_session")
    result = {"site": site, "stage": stage, "transport": transport, "session": record["session"]}
    if len(journal) >= vpn_access.MAX_LOG_ROWS:
        return result | {"route": "journal_limit"}
    try:
        route_evidence.deltas(before, after)
    except route_evidence.EvidenceError:
        return result | {"route": "snapshots_incomparable"}
    if before["client_zapret2_rule"] is not STAGES[stage]:
        return result | {"route": "stage_unconfirmed"}
    start, end = record["start_us"], record["end_us"]
    if not all(number(row["unix"]) for row in (before, after)):
        raise ValueError("invalid_window")
    first, last = (round(row["unix"] * 1_000_000) for row in (before, after))
    elapsed = (after["monotonic_ns"] - before["monotonic_ns"]) / 1000
    if not (type(start) is type(end) is int and first <= start < end <= last
            and 0 < last - first <= 35_000_000 and abs(last - first - elapsed) <= 1_000_000):
        return result | {"route": "window_unconfirmed"}
    matches = _outbounds(record, journal, before["xray_epoch"])
    if len(matches) != 1:
        return result | {"route": "ambiguous" if matches else "no_access_record"}
    tag = matches[0]
    if tag in ("direct", "block"):
        return result | {"route": "direct" if tag == "direct" else "blocked"}
    group = before["tags"].get(tag, {}).get("group")
    if group == "zapret2":
        return result | {"route": "zapret2"}
    if group not in ("xray", "sing-box") or not tag.startswith(("proxy-", "spare-")):
        return result | {"route": "other"}
    if not vpn_control._counter_activity(before, after, tag):
        return result | {"route": "subscription_unconfirmed"}
    return result | {"route": "subscription", "core": group}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("record", "journal", "before", "after"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    try:
        private_path(args.journal)
        result = verify(route_evidence._read_snapshot(args.record), read_log(args.journal),
                        route_evidence._read_snapshot(args.before),
                        route_evidence._read_snapshot(args.after))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):
        result = {"route": "invalid_input"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["route"] == "subscription" and result["session"] == "connected" else 3


if __name__ == "__main__":
    raise SystemExit(main())
