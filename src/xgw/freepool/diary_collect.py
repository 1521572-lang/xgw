"""Stream read-only snapshots of the FreePool diary and route as JSON Lines."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from collections.abc import Callable
from math import ceil

from ..paths import Paths
from . import stats
from .diary_window import DAY_SECONDS, MAX_GAP

DEFAULT_INTERVAL = 900
MAX_SAMPLES = 193


def _row(paths: Paths, elapsed: float) -> dict:
    try:
        snapshot = stats.read_snapshot(paths, days=3)
    except (OSError, sqlite3.Error):
        snapshot = None
    route = stats.readiness(stats.read_status(paths), time.time())
    reason = route["reason"]
    state = {
        "status_unavailable": "status_unavailable",
        "status_stale": "status_stale",
        "pool_status_unavailable": "status_unavailable",
    }.get(reason, "ready" if route["ready"] else "not_ready")
    return {"elapsed_s": round(elapsed, 3), "routing": {"state": state, **route},
            "snapshot": snapshot}


def collect(
    paths: Paths, duration: int, interval: int, *, require_ready: bool,
    emit: Callable[[dict], None], clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    """Emit the baseline and deadline samples, skipping missed ticks rather than replaying them."""
    started = clock()
    first = True
    while True:
        elapsed = clock() - started
        row = _row(paths, elapsed)
        emit(row)
        if first and require_ready and (not row["routing"]["ready"] or row["snapshot"] is None):
            return 3
        if elapsed >= duration:
            return 0
        first = False
        finished = clock() - started
        next_tick = max(int(elapsed // interval) + 1, ceil(finished / interval)) * interval
        sleep(max(0, min(duration, next_tick) - finished))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-s", required=True, type=int)
    parser.add_argument("--interval-s", default=DEFAULT_INTERVAL, type=int)
    parser.add_argument("--require-ready", action="store_true",
                        help="stop after the baseline if the diary or route is unavailable")
    args = parser.parse_args(argv)
    if not (1 <= args.duration_s <= DAY_SECONDS and 1 <= args.interval_s <= MAX_GAP
            and 1 + ceil(args.duration_s / args.interval_s) <= MAX_SAMPLES):
        parser.error(f"duration, interval or sample count exceeds bounds ({MAX_SAMPLES} samples)")

    def emit(row: dict) -> None:
        print(json.dumps(row, allow_nan=False, separators=(",", ":")), flush=True)

    return collect(Paths.from_env(), args.duration_s, args.interval_s,
                   require_ready=args.require_ready, emit=emit)


if __name__ == "__main__":
    sys.exit(main())
