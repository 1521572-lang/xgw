"""Change only the synthetic FreePool state used by the systemd diary acceptance."""

from __future__ import annotations

import argparse
import json
import time
from contextlib import closing
from pathlib import Path

from xgw.freepool import stats
from xgw.paths import Paths, atomic_write_json
from xgw.store import Store

MARKER = ".xgw-diary-fixture"


def write_route(paths: Paths, *, closed: bool = False, stale: bool = False) -> None:
    atomic_write_json(paths.status_file, {
        "daemon": True, "updated": time.time() - (600 if stale else 0),
        "xray": {"ok": True}, "capture": {"mode": "on", "loaded": True, "blocked": False},
        "free_pool": {"mode": "observe", "traffic": {
            "devices": ["fixture-client"], "all": False, "closed": closed,
            "alive": 0 if closed else 1,
        }},
    })


def write_diary(paths: Paths, *, active: int, closed: int, down: int) -> None:
    day = (paths.root / MARKER).read_text(encoding="ascii")
    diary = {day: {"active_s": active, "closed_s": closed}}
    with closing(Store(paths.db_file)) as store:
        store.set_meta(stats.STATS_META, json.dumps(diary))
        store.add_usage(day, [("pool", "fixture-outbound", 0, down, 0)])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("action", choices=("init", "close", "hide", "restore", "stale", "recover"))
    args = parser.parse_args()
    root = args.root
    if (not root.is_absolute() or root != root.resolve() or root.name != "fixture"
            or not root.parent.name.startswith("xgw-m3.") or root.parent.stat().st_mode & 0o077):
        parser.error("fixture requires a new private xgw-m3 workspace")
    paths = Paths(root)
    if args.action == "init":
        root.mkdir(mode=0o700)
        (root / MARKER).write_text(stats.day_of(time.time()), encoding="ascii")
        paths.run.mkdir(parents=True)
        write_diary(paths, active=20, closed=0, down=1024)
        write_route(paths)
        return
    if not (root / MARKER).is_file():
        parser.error("fixture marker absent")
    parked = paths.db_file.with_suffix(".parked")
    if args.action == "close":
        write_diary(paths, active=50, closed=10, down=0)
        write_route(paths, closed=True)
    elif args.action == "hide":
        paths.db_file.rename(parked)
    elif args.action == "restore":
        parked.rename(paths.db_file)
    elif args.action == "stale":
        write_route(paths, closed=True, stale=True)
    elif args.action == "recover":
        write_diary(paths, active=70, closed=10, down=4096)
        write_route(paths)


if __name__ == "__main__":
    main()
