"""Read the installed FreePool models in a fresh interpreter, without Qt or network I/O."""

import inspect
import sys
from pathlib import Path


def observe(package: Path, desktop: Path) -> str:
    from vpn_ui.xgw import catalog
    from xgw.gui import listing

    assert Path(listing.__file__).resolve() == package / "gui/listing.py"
    assert Path(catalog.__file__).resolve() == desktop / "vpn_ui/xgw/catalog.py"
    assert catalog.listing is listing
    now = 1_800_000_000
    row = {"source": "fixture", "name": "fixture", "verdict": "OK",
           "checked_at": now - 10800, "delay_ms": 120, "why": ""}
    pool = {"servers": [
        dict(row, id="measured"),
        dict(row, id="slow", verdict="SLOW", delay_ms=42, why="restricted"),
        dict(row, id="old", checked_at=now - 10801, delay_ms=10, why="expired"),
        dict(row, id="core-1", checked_at=None, delay_ms=None, verdict=""),
        dict(row, id="down-2", delay_ms=25),
        dict(row, id="pending", checked_at=None, delay_ms=None, verdict="", why="pending"),
    ]}
    flow = {"tag": "current", "servers": [
        {"id": "core-", "tag": "current", "alive": True, "delay_ms": 31},
        {"id": "down-", "tag": "other", "alive": False, "delay_ms": 6},
    ]}
    summary = {"traffic": flow, "computed_at": 1}
    state = {"now": now, "updated": now - 90,
             "free_pool": {"mode": "observe", "pin": "old", "summary": summary}}
    legacy = "responding_only" not in inspect.signature(listing.pool_groups).parameters
    for tick in (now, now + 1):
        snapshot = dict(state, now=tick)
        (full,) = listing.pool_groups(snapshot, pool)
        _, entries = catalog.catalog(snapshot, pool)
        by_id = {entry.id.removeprefix("pool:"): entry for entry in entries}
        assert len(full.items) == len(entries) == len(by_id) == 6
        assert by_id["old"].chosen and not by_id["slow"].choosable
        if legacy:
            assert {key: item.delay for key, item in by_id.items()} == {
                item["id"]: item["delay_ms"] for item in pool["servers"]
            }
            continue
        (group,) = listing.pool_groups(snapshot, pool, responding_only=True)
        sidebar = catalog.filtered(entries, catalog.POOL, "", "responding", "delay")
        expected = [("core-1", 31), ("slow", 42), ("measured", 120)] if tick == now else []
        assert group.total == 6 and group.replies == len(expected)
        assert [(item.id, item.reply_ms) for item in group.items] == expected
        assert [(item.id.removeprefix("pool:"), item.delay) for item in sidebar] == expected
        assert all(not item.choosable for item in group.items if item.id == "slow")
    return "FRESH_ONLY" if not legacy else "V020"


if __name__ == "__main__":
    root = Path("/opt/xgw/lib")
    ui = root / "xgw/_desktop"
    sys.path[:0] = [str(root), str(ui)]
    print(observe(root / "xgw", ui))
