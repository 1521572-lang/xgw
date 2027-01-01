"""Compare configured rows with fresh Qt choices. Never return provider data."""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from xgw.gui import listing
from xgw.model import blocked_server_name


def compare(state: dict, *, panel: bool) -> list[dict]:
    rows = state["servers"]
    filtered = listing.subscription_rows(state)
    counts = []
    for source in {row.get("source") or "" for row in rows}:
        raw = [row for row in rows if (row.get("source") or "") == source]
        visible = [row for row in filtered if (row.get("source") or "") == source]
        replies = [row for row in visible if listing.subscription_reply(row, state)]
        spares = [row for row in visible if row.get("status") == "spare"]
        members = [row for row in visible if row.get("status") == "member"]
        ids = [row["fingerprint"] for row in raw if row.get("fingerprint")]
        counts.append({
            "rows": len(raw), "source_known": bool(source),
            "enabled_before": sum(r.get("status") in listing.ACTIVE for r in raw)
            if panel else None,
            "duplicate_ids": len(ids) - len(set(ids)),
            "labelled": sum(blocked_server_name(r.get("name")) for r in raw),
            "retained": sum(r.get("skip") == "retained" for r in raw) if panel else None,
            "catalog": len(visible), "responding": len(replies),
            "responding_members": sum(r.get("status") == "member" for r in replies),
            "responding_spares": sum(r.get("status") == "spare" for r in replies),
            "dead_members": sum(r.get("alive") is False for r in members),
            "unmeasured_members": sum(r.get("alive") is None for r in members),
            "spares_without_scan": sum(not r.get("scanned") for r in spares),
            "spares_failed": sum(bool(r.get("scanned")) and r.get("verdict") not in ("OK", "SLOW")
                                 for r in spares),
            "positive_but_not_current": sum(
                r.get("verdict") in ("OK", "SLOW") and not listing.subscription_reply(r, state)
                for r in spares
            ),
            "waiting": sum(r.get("status") == "waiting" for r in visible) if panel else None,
        })
    return sorted(counts, key=lambda item: (item["rows"], item["responding"]), reverse=True)


def main() -> int:
    if os.geteuid() == 0 or sys.argv[1:] not in ([], ["--panel-stdin"]):
        return 2
    panel = bool(sys.argv[1:])
    scope = "panel" if panel else "applied_only"
    try:
        if panel:
            state = json.load(sys.stdin)
        else:
            state = json.loads(Path("/run/xgw/status.json").read_bytes())
            state["servers"] = [
                dict(row, status=role) for key, role in (("members", "member"), ("spares", "spare"))
                for row in state[key]
            ]
        # Re-evaluate at read time. Old saved panel data must never prove current health.
        state["now"] = time.time()
        result = compare(state, panel=panel)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError):
        print(json.dumps({"scope": scope, "status": "UNAVAILABLE"}))
        return 3
    print(json.dumps({"scope": scope, "status": "OBSERVED", "groups": result}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
