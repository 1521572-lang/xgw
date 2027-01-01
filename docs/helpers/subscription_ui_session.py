"""Child of release_subscription_ui. Drive the real widgets and the loopback demo."""

from __future__ import annotations

import os
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

# These keys match panel_demo.LIVE and the disabled entry in panel_demo.MANAGED.
SERVERS = [
    ("a1a1a1a1", "proxy-nl-a1a1", "Active", "main", "member"),
    ("b2b2b2b2", "proxy-de-b2b2", "Белые списки", "main", "member"),
    ("d4d4d4d4", "proxy-se-d4d4", "Offline", "main", "member"),
    ("f6f6f6f6", "spare-pl-f6f6", "Expired", "main", "spare"),
    ("a7a7a7a7", "spare-lv-a7a7", "Slow", "main", "spare"),
    ("0d15ab1e", "", "Disabled", "main", ""),
    ("1234abcd", "", "Waiting", "main", ""),
]
REPLIES = {"Active", "Slow"}
CATALOG = REPLIES | {"Offline", "Expired", "Disabled", "Waiting"}
CONTROL = CATALOG | {"Белые списки"}


def check_names(actual: list[str], expected: set[str]) -> None:
    # A set comparison alone would silently accept duplicate cards after refresh.
    assert sorted(actual) == sorted(expected), (actual, expected)


def check_state(state: dict, control: bool, *, up: bool = True) -> None:
    rows = state["servers"]
    check_names([row["name"] for row in rows], CONTROL if control else CATALOG)
    if not control:
        check_names([row["name"] for row in rows if row.get("responding") is True],
                    REPLIES if up else set())
        assert {r["name"]: r["status"] for r in rows} == {
            "Active": "member", "Offline": "member", "Slow": "spare", "Expired": "spare",
            "Disabled": "disabled", "Waiting": "waiting",
        }


def qt_frame(widget, state: str) -> None:
    from PyQt6.QtWidgets import QApplication

    QApplication.processEvents()
    assert widget.isVisible() and not widget.visibleRegion().isEmpty()
    assert widget.grab().save(f"frames/qt-{state}.png", "PNG")


def qt_help(app, widget, pos, expected: str) -> None:
    """Request the widget's real tooltip and grab just its popup, never the desktop."""
    from PyQt6.QtCore import QEvent, Qt
    from PyQt6.QtGui import QHelpEvent
    from PyQt6.QtWidgets import QToolTip

    event = QHelpEvent(QEvent.Type.ToolTip, pos, widget.mapToGlobal(pos))
    app.sendEvent(widget, event)
    app.processEvents()
    try:
        assert QToolTip.isVisible() and QToolTip.text() == expected
        (popup,) = (w for w in app.topLevelWidgets()
                    if w.isVisible() and w.windowType() == Qt.WindowType.ToolTip)
        qt_frame(popup, "tip")
    finally:
        QToolTip.hideText()


def builtin(panel, app, control: bool, review: bool, mobile: bool = False) -> None:
    from PyQt6.QtCore import Qt
    from PyQt6.QtTest import QTest

    from xgw.gui.pages import ServersPage

    if review:
        from xgw.gui import theme

        theme.apply(app, "light")
    client = SimpleNamespace(
        session=object(), act=Mock(), fetch=Mock(), actions=SimpleNamespace(busy=lambda _: False),
    )
    page = ServersPage(SimpleNamespace(client=client))

    def rows(expected):
        app.processEvents()
        check_names([card.name.text() for group in page.groups.values() if group.isVisible()
                     for card in group.cards if card.isVisible()], expected)

    def refresh(up):
        panel.scene = "work" if up else "trouble"
        panel.refresh_status()
        state = panel.state()
        check_state(state, control, up=up)
        page.show_state(state)

    try:
        page.resize(1100, 850)
        page.show()
        refresh(True)
        rows(CONTROL if control else REPLIES)
        if control:
            assert not hasattr(page, "subscription_filter")
            return
        replies, all_rows = (page.subscription_filter.button(i) for i in (0, 1))
        assert replies.isChecked() and replies.toolTip() and all_rows.toolTip()
        group = page.groups["main"]
        assert not group.enable.isVisible() and not group.disable.isVisible()
        if review:
            replies.setFocus(Qt.FocusReason.TabFocusReason)
            qt_frame(page, "responding")
            assert replies.hasFocus()
            qt_help(app, replies, replies.rect().center(), replies.toolTip())
        all_rows.setFocus()
        QTest.keyClick(all_rows, Qt.Key.Key_Space)
        rows(CATALOG)
        assert all_rows.hasFocus() and group.enable.isVisible() and group.disable.isVisible()
        if review:
            qt_frame(page, "all")
        page.search.setText("expired")
        rows({"Expired"})
        page.search.clear()
        page.tab_buttons[1].click()
        assert page.pool_filter.button(0).isChecked()
        page.tab_buttons[0].click()
        refresh(False)
        rows(CATALOG)
        assert all_rows.isChecked()
        replies.click()
        rows(set())
        assert page.empty.isVisible() and "Нет свежих ответов" in page.empty.text()
        if review:
            qt_frame(page, "empty")
        refresh(True)
        rows(REPLIES)
        assert replies.isChecked() and not page.empty.isVisible()
        if mobile:
            page.subscription_filter.button(2).click()
            rows({"main · Белые списки"})
            card, = page.groups["mobile:"].cards
            assert card.choose.isHidden() and page.mobile_toggle.isVisible()
            page.confirm = lambda *_: False
            page.mobile_toggle.click()
            replies.click()
            rows(REPLIES)
    finally:
        page.close()
        client.act.assert_not_called()
        client.fetch.assert_not_called()


def proton(panel, app, control: bool, review: bool, mobile: bool = False) -> None:
    from PyQt6.QtTest import QTest

    from vpn_ui.qt import Qt, QtCore, QtWidgets, Signal
    from vpn_ui.xgw.catalog import POOL, catalog
    from vpn_ui.xgw.sidebar import Sidebar

    class Bridge(QtCore.QObject):
        gateway_changed = Signal()
        section_requested = Signal(str)
        pool_error = ""
        can_select = True
        stale = busy = False

        def __init__(self):
            super().__init__()
            self.pool = {}
            self.fetch_pool, self.select, self.send, self.automatic = Mock(), Mock(), Mock(), Mock()

    def refresh(up):
        panel.scene = "work" if up else "trouble"
        panel.refresh_status()
        state = panel.state()
        check_state(state, control, up=up)
        if review:
            bridge.on_state(state)
        else:
            bridge.state = state
            bridge.sources, bridge.entries = catalog(state, bridge.pool)
            bridge.gateway_changed.emit()

    if review:
        # Use the installed window's own style sheet and layout. Never start a client session.
        from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge
        from vpn_ui.xgw.window import XgwWindow
        from xgw.gui import client, login

        api = GuardedApiClient(None)
        api.act, api.fetch = Mock(), Mock()
        bridge = XgwBridge(api)
        bridge.link = client.LINK_OK
        bridge.fetch_pool, bridge.select = Mock(), Mock()
        bridge.send, bridge.automatic = Mock(), Mock()
        parent = XgwWindow(bridge, login.LoginFlow(api.exchange), Path.cwd() / "session")
        parent.resize(1280, 900)
        refresh(True)
        parent._open_section("subscriptions")
        sidebar = parent.sidebar
    else:
        bridge = Bridge()
        refresh(True)
        parent = QtWidgets.QWidget()
        parent.resize(1100, 900)
        sidebar = Sidebar(bridge, parent)
        sidebar.setGeometry(0, 0, 450, 880)
    tabs, tree = sidebar.filter, sidebar.servers

    def rows(expected):
        app.processEvents()
        assert tree.isVisible()
        check_names([tree.topLevelItem(i).text(0).split("\n")[0]
                     for i in range(tree.topLevelItemCount())], expected)

    try:
        parent.show()
        rows(CONTROL if control else REPLIES)
        if control:
            assert tabs.currentIndex() == 0
            return
        assert tabs.currentIndex() == 1 and tabs.tabToolTip(1)
        tabs.setFocus(Qt.FocusReason.TabFocusReason)
        if review:
            qt_frame(sidebar, "responding")
            assert tabs.hasFocus()
            qt_help(app, tabs, tabs.tabRect(1).center(), tabs.tabToolTip(1))
        QTest.keyClick(tabs, Qt.Key.Key_Left)
        rows(CATALOG)
        assert tabs.hasFocus() and tabs.currentIndex() == 0
        if review:
            qt_frame(sidebar, "all")
        sidebar.search.edit.setText("expired")
        rows({"Expired"})
        sidebar.search.edit.clear()
        pool = next(i for i, source in enumerate(bridge.sources) if source.id == POOL)
        sidebar.sources.setCurrentRow(pool)
        assert tabs.tabData(tabs.currentIndex()) == "responding"
        assert tabs.tabData(1) == "admitted"
        sidebar.sources.setCurrentRow(0)
        refresh(False)
        rows(CATALOG)
        assert tabs.currentIndex() == 0 and tabs.tabData(1) == "responding"
        QTest.mouseClick(tabs, Qt.MouseButton.LeftButton, pos=tabs.tabRect(1).center())
        rows(set())
        assert sidebar.empty.isVisible() and "Нет свежих ответов" in sidebar.empty.text()
        if review:
            qt_frame(sidebar, "empty")
        refresh(True)
        rows(REPLIES)
        assert tabs.currentIndex() == 1 and not sidebar.empty.isVisible()
        if mobile:
            from vpn_ui.xgw.catalog import MOBILE

            index = sidebar.source_picker.findData(MOBILE)
            assert index >= 0
            sidebar.sources.setCurrentRow(index)
            rows({"main · Белые списки"})
            assert sidebar.mobile_toggle.isVisible() and not sidebar.choose.isEnabled()
            sidebar.sources.setCurrentRow(0)
            assert tabs.currentIndex() == 1
            rows(REPLIES)
    finally:
        parent.close()
        if review:
            api.act.assert_not_called()
            api.fetch.assert_not_called()
        for action in (bridge.select, bridge.send, bridge.automatic):
            action.assert_not_called()


def check_browser(page, panel, control: bool, reference: Path, review: bool,
                  mobile: bool = False) -> None:
    from panel_server_tabs_browser import check_served_assets, open_demo
    from playwright.sync_api import expect

    # Only the unrelated FreePool response is simulated by open_demo. The
    # subscription list comes from the installed panel on every poll.
    reads, writes, errors = open_demo(page, panel)
    check_served_assets(page, panel, reference)
    names = page.locator("#groups li.server .row-title > span:first-child")
    replies, all_rows = page.locator("#subs-replies"), page.locator("#subs-all")

    def frame(state):
        if review:
            replies.evaluate("(el) => el.scrollIntoView({block: 'center', behavior: 'instant'})")
            expect(replies).to_be_in_viewport()
            expect(all_rows).to_be_in_viewport()
            if state == "tip":
                expect(page.locator("#subs-all-tip")).to_be_in_viewport()
            page.screenshot(path=f"frames/{page.viewport_size['width']}-{state}.png",
                            animations="disabled")

    def rows(expected):
        expect(names).to_have_count(len(expected), timeout=15_000)
        check_names(names.all_text_contents(), expected)
        expect(page.locator("#groups li.server:visible")).to_have_count(len(expected))

    rows(CONTROL if control else REPLIES)
    if control:
        expect(replies).to_have_count(0)
        assert not reads and not writes and not errors
        return
    expect(replies).to_have_text("Отвечают (2)")
    expect(all_rows).to_have_text("Все (6)")
    expect(replies).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#groups .group-tools:visible")).to_have_count(0)
    replies.scroll_into_view_if_needed()
    frame("responding")
    replies.focus()
    expect(page.locator("#subs-replies-tip")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#subs-replies-tip")).to_be_hidden()
    page.keyboard.press("Tab")
    expect(all_rows).to_be_focused()
    tip = page.locator("#subs-all-tip")
    expect(tip).to_be_visible()
    bounds = tip.bounding_box()
    width = page.viewport_size["width"]
    assert bounds and 0 <= bounds["x"] < bounds["x"] + bounds["width"] <= width
    frame("tip")
    page.keyboard.press("Space")
    rows(CATALOG)
    expect(page.locator("#groups .group-tools:visible")).to_have_count(1)
    if review:
        page.keyboard.press("Escape")
        frame("all")
    with page.expect_response("**/api/pool"):
        page.locator("#tab-pool").click()
    expect(page.locator("#pool-replies")).to_have_attribute("aria-pressed", "true")
    page.locator("#tab-subs").click()
    panel.scene = "trouble"
    expect(replies).to_have_text("Отвечают (0)", timeout=15_000)
    rows(CATALOG)
    expect(all_rows).to_have_attribute("aria-pressed", "true")
    replies.click()
    rows(set())
    expect(page.locator("#servers-empty")).to_contain_text("Нет свежих ответов")
    if review:
        page.keyboard.press("Escape")
        frame("empty")
    panel.scene = "work"
    rows(REPLIES)
    expect(page.locator("#servers-empty")).to_be_hidden()
    expect(replies).to_have_attribute("aria-pressed", "true")
    if mobile:
        group = page.locator("#mobile-box")
        expect(group).to_be_visible()
        group.locator("summary").click()
        expect(group.locator("li.server")).to_have_count(1)
        expect(group.locator(".row-title")).to_contain_text("main · Белые списки")
        expect(group.locator(".choose")).to_have_count(0)
        group.locator("#mobile-toggle").click()
        dialog = page.locator("#confirm-dialog")
        expect(dialog).to_be_visible()
        page.keyboard.press("Escape")
        expect(dialog).to_be_hidden()
        rows(REPLIES)
        expect(replies).to_have_text("Отвечают (2)")
        expect(all_rows).to_have_text("Все (6)")
    assert reads and not writes and not errors


def browser(panel, view: str, control: bool, reference: Path, review: bool,
            mobile: bool = False) -> None:
    from playwright.sync_api import sync_playwright

    panel.start()
    with sync_playwright() as playwright:
        with closing(getattr(playwright, view).launch()) as engine:
            print(f"BROWSER={view} VERSION={engine.version}", flush=True)
            for width in (1280, 390):
                with closing(engine.new_context(viewport={"width": width, "height": 850})) as ctx:
                    page = ctx.new_page()
                    try:
                        check_browser(page, panel, control, reference, review, mobile)
                    finally:
                        # The panel may still be polling /api/state. Let the route
                        # finish reading its response before disposing the context.
                        page.unroute_all(behavior="wait")
                print(f"VIEWPORT={width} RESULT=PASS", flush=True)


def main() -> None:
    if not sys.flags.isolated or not __debug__ or os.geteuid() == 0:
        raise RuntimeError("run via release_subscription_ui as an ordinary user")
    work = Path.cwd()
    lib = work / "prefix/opt/xgw/lib"
    sys.path[:0] = [str(lib), str(lib / "xgw/_desktop"), str(work / "fixtures")]
    import panel_demo as demo

    from xgw.watch import panel as installed

    assert installed.UI_DIR.resolve() == lib / "xgw/ui"
    role, view, *options = sys.argv[1:]
    review = options == ["--review"]
    mobile = options == ["--mobile"]
    assert not options or ((review or mobile) and role == "candidate")
    control = role == "control"
    original = demo.snapshot

    def snapshot(scene, now, excluded):
        state = original(scene, now, excluded)
        for row in state["spares"]:
            row["scanned"] = now - (86400 if row["name"] == "Expired" else 10)
        return state

    with patch.object(demo, "SERVERS", SERVERS), patch.object(demo, "snapshot", snapshot):
        panel = demo.build(work / "demo", 0, "work")
        try:
            check_state(panel.state(), control)
            if mobile:
                state = panel.state()
                row, = state["mobile_servers"]
                assert state["mobile_lists"] is False and row["sources"] == ["main"]
                assert not row.get("tag") and not row.get("responding")
            if view in ("builtin", "proton"):
                from PyQt6.QtWidgets import QApplication

                app = QApplication([])
                assert app.platformName() == "offscreen"
                (builtin if view == "builtin" else proton)(panel, app, control, review, mobile)
            else:
                browser(panel, view, control, work / "unpacked/xgw/src/xgw/ui", review, mobile)
        finally:
            panel.stop()
    for name, module in tuple(sys.modules.items()):
        if name.split(".")[0] in ("xgw", "vpn_ui") and getattr(module, "__file__", None):
            assert Path(module.__file__).resolve().is_relative_to(lib), name
    if mobile:
        print("MOBILE_GROUP=PASS", flush=True)
    print("IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS", flush=True)


if __name__ == "__main__":
    main()
