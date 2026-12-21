"""Reference data for the disposable release stand. No access to an installed gateway."""

from __future__ import annotations

import json

DAY_SECONDS = 86400
SPENT = 123456
DURATION = 0.125
BUDGET_KEY = "zapret2_probe_budget"
CHECK_KEY = "netcheck"


def markers(day: int) -> dict[str, str]:
    return {
        BUDGET_KEY: json.dumps({"day": day, "bytes": SPENT}),
        CHECK_KEY: json.dumps({"took": DURATION}),
    }


def verify(state: dict, rows: dict[str, str], day: int | None) -> str:
    """Compare the HTTP view with the original fixture, even across a UTC day boundary."""
    expected = {} if day is None else markers(day)
    if rows != expected:
        raise ValueError("fixture metadata changed")
    if ("pin" not in state or state["pin"] is not None or state.get("events_read_failed")
            or not isinstance(state.get("events"), list)):
        raise ValueError("unexpected pin or unreadable events")
    check = state.get("netcheck")
    saved = {} if day is None else {"took": DURATION}
    if check != {**saved, "running": False} or check["running"] is not False:
        raise ValueError("saved diagnostic mismatch")
    current = int(state["now"] // DAY_SECONDS)
    if day is not None and current < day:
        raise ValueError("guest clock moved before the fixture day")
    card = state["zapret2"]
    budget = card.get("probe_budget")
    spent = SPENT if day == current else 0
    limit = card["daily_probe_mb"] * 1024 * 1024
    expected_budget = {
        "spent_bytes": spent,
        "limit_bytes": limit,
        "remaining_bytes": max(0, limit - spent),
        "resets_at": (current + 1) * DAY_SECONDS,
    }
    if budget != expected_budget or not all(type(v) is int for v in budget.values()):
        raise ValueError("probe budget mismatch")
    if day is None:
        return "EMPTY"
    return "PRESERVED" if day == current else "NEXT_DAY"
