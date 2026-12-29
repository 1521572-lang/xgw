"""Read the installed source directory using two synthetic subscriptions and no panel session."""

import sys
from pathlib import Path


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


if __name__ == "__main__":
    root = Path("/opt/xgw/lib")
    desktop = root / "xgw/_desktop"
    sys.path[:0] = [str(root), str(desktop)]
    print(observe(root / "xgw", desktop))
