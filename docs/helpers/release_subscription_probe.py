"""Read the installed source directory using two synthetic subscriptions and no panel session."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


def observe(package: Path, desktop: Path) -> str:
    from vpn_ui.xgw import catalog
    from xgw.gui import listing

    assert Path(listing.__file__).resolve() == package / "gui/listing.py"
    assert Path(catalog.__file__).resolve() == desktop / "vpn_ui/xgw/catalog.py"
    assert catalog.listing is listing
    now = 1_800_000_000
    first = dict(name="DE", source="A", fingerprint="11111111", tag="proxy-de-1111",
                 status="member", alive=True, responding=True)
    second = dict(name="NL", source="B", fingerprint="22222222", tag="proxy-nl-2222",
                  status="member", alive=False, responding=False)
    state = dict(now=now, updated=now, sources=["A", "B"], servers=[first, second],
                 subscriptions=[{"name": "A", "servers": 1}, {"name": "B", "servers": 1}])

    def snapshot():
        sources, entries = catalog.catalog(state)
        visible = [s for s in sources if s.id in ("sub:A", "sub:B")]
        assert [s.id for s in visible] == ["sub:A", "sub:B"]
        replies = [entry.source for entry in entries if entry.responding]
        groups = listing.groups(state, responding_only=True)
        return [getattr(s, "position", "") for s in visible], replies, groups

    positions, replies, groups = snapshot()
    assert replies == ["sub:A"]
    numbered = positions == ["1/2", "2/2"]
    if numbered:
        assert [g.source for g in groups] == ["A", "B"] and not groups[1].items
    else:
        assert positions == ["", ""] and [g.source for g in groups] == ["A"]
    second.update(alive=True, responding=True)
    refreshed, replies, groups = snapshot()
    assert refreshed == positions and replies == ["sub:A", "sub:B"]
    assert [g.source for g in groups] == ["A", "B"] and len(groups[1].items) == 1
    return "NUMBERED" if numbered else "LEGACY"


def observe_hidden(package: Path) -> str:
    """Distinguish the old panel from the fix without reading a live inventory."""
    from xgw import config, engine
    from xgw.watch import panel

    assert Path(panel.__file__).resolve() == package / "watch/panel.py"
    assert panel.engine is engine
    cfg = config.Config()
    cfg.subscriptions = [config.Subscription(name="A", url="https://a.example.org/feed")]
    cfg.managed.hidden = {"B": "https://b.example.org/feed"}
    visible = dict(source="A", name="NL", fingerprint="11111111")
    mobile = dict(source="B", name="Белые списки", fingerprint="11111111")
    old_spare = dict(source="B", name="FI", fingerprint="22222222", tag="spare-fi-2222")
    # B is absent from the current settings but present in both the stale feed and core.
    with patch.object(engine, "load_inventory_snapshot", return_value=([visible, mobile], False)):
        rows, removed = panel.Panel._servers(
            SimpleNamespace(paths=None), [], [old_spare], cfg=cfg, include_mobile=True,
        )
    assert not removed
    current, = (row for row in rows if row["source"] == "A")
    assert current["mobile"] and current["skip"] == "label" and not current.get("tag")
    if len(rows) == 1:
        return "FILTERED"
    assert {(row["source"], row["fingerprint"], row["status"]) for row in rows} == {
        ("A", "11111111", "skipped"), ("B", "11111111", "skipped"), ("B", "22222222", "spare"),
    }
    return "LEGACY"


if __name__ == "__main__":
    root = Path("/opt/xgw/lib")
    desktop = root / "xgw/_desktop"
    sys.path[:0] = [str(root), str(desktop)]
    if sys.argv[1:] == ["--hidden"]:
        print(observe_hidden(root / "xgw"))
    else:
        print(observe(root / "xgw", desktop))
