"""Check mobile group defaults in the installed code using synthetic rows only."""

import sys
from pathlib import Path


def observe(package: Path, desktop: Path) -> str:
    from vpn_ui.xgw import catalog
    from xgw import config, model
    from xgw.gui import listing

    assert Path(config.__file__).resolve() == package / "config.py"
    assert Path(model.__file__).resolve() == package / "model.py"
    assert Path(listing.__file__).resolve() == package / "gui/listing.py"
    assert Path(catalog.__file__).resolve() == desktop / "vpn_ui/xgw/catalog.py"
    assert catalog.listing is listing
    managed = config.Config().managed
    if not hasattr(managed, "mobile_lists"):
        assert not hasattr(listing, "mobile_rows") and not hasattr(catalog, "MOBILE")
        return "V020"

    assert managed.mobile_lists is False
    for label in ("Белые списки", "БЕЛ. списки", "Списки для мобильного интернета"):
        assert model.blocked_server_name(label)
    assert not model.blocked_server_name("Список серверов")
    now = 1_800_000_000
    row = dict(source="A", sources=["A", "B"], name="БЕЛ. списки", fingerprint="1234abcd",
               tag="proxy-xx-1234", status="member", alive=True, responding=True,
               delay_ms=31, scanned=now)
    state = dict(now=now, updated=now, mobile_servers=[row], mobile_lists=managed.mobile_lists,
                 servers=[dict(row, source="B", name="NL")])
    assert listing.subscription_rows(state) == []
    locked, = listing.mobile_rows(state)
    item = listing.server_item(locked, state)
    assert not item.choosable and not item.editable and not item.measurable
    sources, entries = catalog.catalog(state)
    group, = (source for source in sources if source.id == catalog.MOBILE)
    assert group.name == "Мобильный интернет"
    entry, = entries
    assert entry.source == catalog.MOBILE and not entry.choosable and not entry.responding
    return "LOCKED"


if __name__ == "__main__":
    root = Path("/opt/xgw/lib")
    desktop = root / "xgw/_desktop"
    sys.path[:0] = [str(root), str(desktop)]
    print(observe(root / "xgw", desktop))
