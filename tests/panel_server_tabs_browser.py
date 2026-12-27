"""Verify server tab keyboard behavior in a real browser against the loopback demo."""

from __future__ import annotations

import argparse
import hashlib
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from panel_demo import build

from xgw.watch.panel import new_login


def open_demo(
    page, panel, baseline: Path | None = None, *,
    pool_read: Callable[[int], tuple[int, dict]] | None = None,
    pool_state: dict | None = None,
    state_overrides: dict | None = None,
) -> tuple[list[str], list[str], list[str]]:
    base = f"http://127.0.0.1:{panel.port}"
    reads, writes, errors = [], [], []
    assets = {}
    responses = {}
    target = base + "/?login=" + new_login(panel.paths)
    if baseline is not None:
        # page.route only sees the first URL in a redirect chain. Keep the
        # real session cookie, then navigate to the control as a fresh request.
        login = page.request.get(target, max_redirects=0)
        try:
            if login.status != 303 or login.headers.get("location") != "/":
                raise ValueError(f"unexpected demo login response: {login.status}")
        finally:
            login.dispose()
        target = base + "/"
        assets[target] = (baseline / "index.html", "text/html")
        assets[base + "/app.js"] = (baseline / "app.js", "text/javascript")
        # Older release checks supply only the HTML and script.
        if (baseline / "app.css").is_file():
            assets[base + "/app.css"] = (baseline / "app.css", "text/css")

        def capture(response):
            if response.url in assets:
                responses[response.url] = response

        page.on("response", capture)

    def route_demo(route):
        request = route.request
        url = urlsplit(request.url)
        if not request.url.startswith(base + "/"):
            route.abort()
        elif request.method not in ("GET", "HEAD"):
            writes.append(request.method)
            route.abort()
        elif request.url in assets:
            path, mime = assets[request.url]
            route.fulfill(path=path, content_type=f"{mime}; charset=utf-8")
        elif url.path == "/api/state":
            response = route.fetch()
            try:
                status = response.status
                state = response.json()
            finally:
                response.dispose()
            state["free_pool"] = pool_state if pool_state is not None else {
                "mode": "observe", "summary": {"region": "EU", "computed_at": 42},
            }
            if state_overrides is not None:
                state.update(state_overrides)
            route.fulfill(status=status, json=state)
        elif url.path == "/api/pool":
            reads.append(url.path)
            status, data = (pool_read(len(reads)) if pool_read is not None
                            else (200, {"mode": "observe", "region": "EU", "servers": []}))
            route.fulfill(status=status, json=data)
        else:
            route.continue_()

    page.on("pageerror", lambda error: errors.append(type(error).__name__))
    page.route("**/*", route_demo)
    with page.expect_response(lambda response: response.url == base + "/api/state" and response.ok):
        page.goto(target, wait_until="domcontentloaded")
    if baseline is not None:
        digests = []
        for address, (path, _) in assets.items():
            response = responses.get(address)
            if response is None or response.status != 200:
                raise ValueError(f"missing baseline response: {path.name}")
            actual = response.body()
            if actual != path.read_bytes():
                raise ValueError(f"wrong baseline response: {path.name}")
            digests.append(f"{path.name}={hashlib.sha256(actual).hexdigest()}")
        print(f"BASELINE_ASSETS=PASS FILES={len(assets)}", *digests, flush=True)
    return reads, writes, errors


def check_baseline(page, panel, baseline: Path) -> None:
    from playwright.sync_api import expect

    reads, writes, errors = open_demo(page, panel, baseline)
    subs, pool = page.locator("#tab-subs"), page.locator("#tab-pool")
    subs.focus()
    with page.expect_response("**/api/pool"):
        page.keyboard.press("ArrowRight")
    expect(pool).to_be_focused()
    expect(pool).to_have_attribute("aria-selected", "true")
    expect(page.locator("#pool-card")).to_be_visible()
    assert reads == ["/api/pool"] and not writes and not errors
    print("BASELINE=REPRODUCED ARROW_OPENS_POOL=YES", flush=True)


def check_served_assets(page, panel, reference: Path) -> None:
    base = f"http://127.0.0.1:{panel.port}"
    static_files = ("app.css", "app.js", "icon.svg", "zapret2.css", "zapret2.js")
    signed_in = (("/", "index.html"), ("/zapret2", "zapret2.html"),
                 *((f"/{name}", name) for name in static_files))

    def check_bytes(request, path: str, name: str) -> None:
        response = request.get(base + path)
        try:
            if not response.ok or response.body() != (reference / name).read_bytes():
                raise ValueError(f"served asset differs from the release archive: {name}")
        finally:
            response.dispose()

    for path, name in signed_in:
        check_bytes(page.request, path, name)
    with closing(page.context.browser.new_context()) as signed_out:
        check_bytes(signed_out.request, "/", "login.html")
    print(f"SERVED_ASSETS=PASS FILES={len(signed_in) + 1}", flush=True)


def check_candidate(page, panel, reference_ui: Path | None = None) -> None:
    from playwright.sync_api import expect

    reads, writes, errors = open_demo(page, panel)
    if reference_ui is not None:
        check_served_assets(page, panel, reference_ui)
    subs, pool = page.locator("#tab-subs"), page.locator("#tab-pool")
    subscriptions, free_pool = page.locator("#servers-card"), page.locator("#pool-card")
    expect(subscriptions).to_be_visible()
    expect(subscriptions).to_have_accessible_name("Подписки")
    expect(free_pool).to_be_hidden()
    subs.focus()
    page.keyboard.press("ArrowLeft")
    expect(pool).to_be_focused()
    page.keyboard.press("ArrowRight")
    expect(subs).to_be_focused()
    page.keyboard.press("End")
    expect(pool).to_be_focused()
    expect(subs).to_have_attribute("aria-selected", "true")
    expect(free_pool).to_be_hidden()
    assert reads == []
    page.keyboard.press("Tab")
    expect(subscriptions).to_be_focused()
    expect(subs).to_have_attribute("tabindex", "0")
    page.keyboard.press("Shift+Tab")
    expect(subs).to_be_focused()

    page.keyboard.press("End")
    with page.expect_response("**/api/pool"):
        page.keyboard.press("Enter")
    expect(free_pool).to_be_visible()
    expect(free_pool).to_have_accessible_name("Бесплатные серверы")
    expect(pool).to_have_attribute("aria-selected", "true")
    page.keyboard.press("Home")
    expect(subs).to_be_focused()
    expect(free_pool).to_be_visible()
    assert reads == ["/api/pool"]
    page.keyboard.press("Space")
    expect(subscriptions).to_be_visible()
    expect(free_pool).to_be_hidden()
    pool.click()
    expect(free_pool).to_be_visible()
    assert not writes and not errors
    print("CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS", flush=True)


def check_action_tooltips(page, panel) -> None:
    from playwright.sync_api import expect

    page.set_viewport_size({"width": 390, "height": 800})
    reads, writes, errors = open_demo(page, panel)
    refresh = page.locator("#refresh")
    refresh_tip = page.locator("#refresh-tip")
    expect(refresh_tip).to_be_hidden()
    refresh.focus()
    expect(refresh_tip).to_be_visible()
    expect(refresh).to_have_accessible_description("Заново загрузить списки серверов из подписок.")
    expect(refresh).to_have_attribute("aria-describedby", "refresh-tip refresh-wait")
    expect(page.locator("#refresh-wait")).to_have_attribute("role", "status")
    page.keyboard.press("Escape")
    expect(refresh).to_be_focused()
    expect(refresh_tip).to_be_hidden()
    page.locator("#tab-subs").focus()
    refresh.focus()
    expect(refresh_tip).to_be_visible()

    page.locator("#tab-subs").focus()
    scan, scan_tip = page.locator("#scan"), page.locator("#scan-tip")
    scan.hover()
    expect(scan_tip).to_be_visible()
    scan_tip.hover()
    expect(scan_tip).to_be_visible()
    page.keyboard.press("Escape")
    expect(scan_tip).to_be_hidden()
    page.locator("#tab-subs").hover()
    scan.hover()
    expect(scan_tip).to_be_visible()
    bounds = scan_tip.bounding_box()
    assert bounds and 0 <= bounds["x"] < bounds["x"] + bounds["width"] <= 390
    page.locator("#tab-subs").hover()
    expect(scan_tip).to_be_hidden()
    expect(page.locator("#unpin-tip")).to_be_hidden()
    assert not reads and not writes and not errors
    print("TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS", flush=True)


def check_pool_status(page, panel) -> None:
    from playwright.sync_api import expect

    def pool_read(count):
        if count == 1:
            return 503, {"error": "fixture"}
        return 200, {"mode": "observe", "region": "EU", "servers": []}

    reads, writes, errors = open_demo(page, panel, pool_read=pool_read)
    tab = page.locator("#tab-pool")
    notice = page.locator("#pool-empty")
    tab.focus()
    with page.expect_response(lambda response: response.url.endswith("/api/pool")
                              and response.status == 503):
        tab.click()
    expect(notice).to_have_attribute("role", "status")
    expect(notice).to_have_text("Не удалось загрузить список. Панель повторит запрос.")
    expect(notice).to_be_visible()
    expect(notice).to_contain_text("Источники ещё не дали серверов", timeout=15_000)
    expect(tab).to_be_focused()
    assert reads == ["/api/pool", "/api/pool"] and not writes and not errors
    print("POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS", flush=True)


def check_pool_replies(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    page.set_viewport_size({"width": 390, "height": 800})
    times = {"now": 20000, "updated": 19910}
    flow = {"all": True, "tag": "main", "server": "Участник", "manual": "down", "servers": [
        {"id": "live", "alive": True, "delay_ms": 23, "tag": "main", "mbps": 17},
        {"id": "down", "alive": False, "delay_ms": 1, "tag": "other"},
    ]}
    summary = {"region": "EU", "computed_at": 1, "traffic": flow}
    row = {"source": "vpnbook", "protocol": "vless", "checked_at": 19996, "verdict": "OK",
           "delay_ms": 40, "why": ""}
    data = {"mode": "on", "region": "EU", "servers": [
        {**row, "id": "old", "name": "Устаревший", "checked_at": 9199, "why": "давно"},
        {**row, "id": "edge", "name": "На границе", "checked_at": 9200},
        {**row, "id": "live-id", "name": "Участник", "delay_ms": 99, "checked_at": 100},
        {**row, "id": "down-id", "name": "Молчит"},
        {**row, "id": "waiting", "name": "Ожидает", "verdict": "", "checked_at": None,
         "delay_ms": None, "why": "ещё не проверен"},
        {**row, "id": "slow", "name": "Другой источник", "source": "vpngate",
         "verdict": "SLOW", "delay_ms": 12, "why": "нет допуска"},
    ]}
    reads, writes, errors = open_demo(
        page, panel, baseline, pool_read=lambda _: (200, data),
        pool_state={"mode": "on", "summary": summary, "pin": "down-id"},
        state_overrides=times,
    )
    tab = page.locator("#tab-pool")
    tab.click()
    groups = page.locator("#pool-groups")
    rows = groups.locator("li.server")
    replies, catalog = page.locator("#pool-replies"), page.locator("#pool-all")
    if baseline is not None:
        expect(rows).to_have_count(6)
        expect(groups.get_by_text("Устаревший", exact=True)).to_be_visible()
        expect(replies).to_have_count(0)
        assert reads == ["/api/pool"] and not writes and not errors
        print("POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES", flush=True)
        return

    expect(replies).to_have_attribute("aria-pressed", "true")
    expect(replies).to_have_text("Отвечают (3)")
    expect(catalog).to_have_text("Все (6)")
    expect(rows).to_have_count(3)
    expect(rows.locator(".delay")).to_have_text(["12 мс", "23 мс", "40 мс"])
    expect(rows.first).to_contain_text("VPN Gate")
    expect(rows.first.locator("button")).to_have_count(0)
    expect(rows.locator(".speed")).to_have_text(["17 Мбит/с"])
    expect(groups.get_by_role("button", name="Автовыбор")).to_be_visible()
    for button in (replies, catalog):
        button.focus()
        tip = page.locator(f"#{button.get_attribute('aria-describedby')}")
        expect(tip).to_be_visible()
        bounds = tip.bounding_box()
        assert bounds and 0 <= bounds["x"] < bounds["x"] + bounds["width"] <= 390
        page.keyboard.press("Escape")
        expect(tip).to_be_hidden()
        expect(button).to_be_focused()
    page.keyboard.press("Space")
    expect(catalog).to_have_attribute("aria-pressed", "true")
    expect(rows).to_have_count(6)
    expect(groups.locator(".group")).to_have_count(2)
    expect(groups.get_by_text("Ожидает", exact=True)).to_be_hidden()
    groups.locator(".pool-more:visible > summary").first.click()
    expect(groups.get_by_text("Ожидает", exact=True)).to_be_visible()
    replies.click()
    expect(rows).to_have_count(3)
    choice = groups.get_by_role("button", name="Выбрать На границе")
    choice.focus()
    expect(choice).to_be_focused()
    times["now"] += 1
    expect(replies).to_have_text("Отвечают (1)", timeout=15_000)
    expect(tab).to_be_focused()
    expect(rows.locator(".delay")).to_have_text(["12 мс"])
    times["now"] += 10800
    expect(replies).to_have_text("Отвечают (0)", timeout=15_000)
    expect(groups).to_contain_text("Свежих замеров задержки пока нет")
    expect(groups.get_by_role("button", name="Автовыбор")).to_be_visible()
    assert reads == ["/api/pool"] and not writes and not errors
    print("POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS "
          "MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS", flush=True)


def check_pool_tooltip_focus(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    page.set_viewport_size({"width": 390, "height": 800})
    reads, writes, errors = open_demo(page, panel, baseline)
    page.locator("#tab-pool").click()
    replies, catalog = page.locator("#pool-replies"), page.locator("#pool-all")
    first, second = page.locator("#pool-replies-tip"), page.locator("#pool-all-tip")
    expect(replies).to_be_visible()
    replies.focus()
    expect(first).to_be_visible()
    # Keep the pointer over the next button while dismissing the current tip.
    catalog.hover()
    expect(replies).to_be_focused()
    expect(second).to_be_visible()
    page.keyboard.press("Escape")
    expect(first).to_be_hidden()
    expect(second).to_be_hidden()
    expect(replies).to_be_focused()
    page.keyboard.press("Tab")
    expect(catalog).to_be_focused()
    expect(page.locator("#pool-all:hover")).to_have_count(1)
    expect(replies).to_have_attribute("aria-pressed", "true")
    if baseline is not None:
        expect(second).to_be_hidden()
        assert reads == ["/api/pool"] and not writes and not errors
        print("POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN", flush=True)
        return

    expect(second).to_be_visible()
    expect(first).to_be_hidden()
    page.keyboard.press("Escape")
    expect(second).to_be_hidden()
    expect(catalog).to_be_focused()
    page.keyboard.press("Shift+Tab")
    expect(replies).to_be_focused()
    expect(first).to_be_visible()
    expect(second).to_be_hidden()
    page.keyboard.press("Tab")
    expect(catalog).to_be_focused()
    expect(page.locator("#pool-all:hover")).to_have_count(1)
    expect(second).to_be_visible()
    expect(first).to_be_hidden()
    expect(catalog).to_have_attribute("aria-pressed", "false")
    assert reads == ["/api/pool"] and not writes and not errors
    print("POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1 NO_WRITES=PASS",
          flush=True)


def check_pool_focus_refresh(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    summary = {"region": "EU", "computed_at": 1, "traffic": {"all": True}}
    data = {"mode": "observe", "region": "EU", "servers": [{
        "id": "test-eu-1", "name": "Первый", "source": "vpngate", "protocol": "sstp",
        "verdict": "OK", "checked_at": 19999, "delay_ms": 10,
    }]}
    reads, writes, errors = open_demo(
        page, panel, baseline,
        pool_read=lambda _: (200, data), pool_state={"mode": "observe", "summary": summary},
        state_overrides={"now": 20000, "updated": 20000},
    )
    tab = page.locator("#tab-pool")
    choice = page.get_by_role("button", name="Выбрать Первый")
    tab.click()
    expect(choice).to_be_visible(timeout=15_000)
    choice.focus()
    expect(choice).to_be_focused()
    summary["computed_at"] = 2
    data["servers"][0]["delay_ms"] = 21
    expect(page.locator("#pool-groups")).to_contain_text("21 мс", timeout=15_000)
    if baseline is not None:
        expect(choice).not_to_be_focused()
        assert not writes and not errors
        print("POOL_FOCUS_BASELINE=REPRODUCED", flush=True)
        return
    expect(choice).to_be_focused()

    summary["computed_at"] = 3
    servers = data["servers"]
    data["servers"] = []
    expect(choice).to_have_count(0, timeout=15_000)
    expect(tab).to_be_focused()

    refresh = page.locator("#pool-refresh")
    refresh.focus()
    summary["computed_at"] = 4
    data["servers"] = servers
    expect(choice).to_be_visible(timeout=15_000)
    expect(refresh).to_be_focused()
    assert len(reads) == 4 and not writes and not errors
    print("POOL_FOCUS=PASS SAME_ACTION=PASS FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS",
          flush=True)


def check_subscription_focus_refresh(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    row = {
        "tag": "proxy-eu-1234", "fingerprint": "12345678", "name": "Проверочный",
        "status": "member", "source": "Подписка стенда", "priority": "medium", "alive": True,
    }
    reads, writes, errors = open_demo(
        page, panel, baseline, state_overrides={"servers": [row], "sources": [row["source"]]},
    )
    priority = page.get_by_role("combobox", name="Приоритет Проверочный")
    expect(priority).to_be_visible(timeout=15_000)
    priority.focus()
    expect(priority).to_be_focused()
    row["priority"] = "high"
    expect(priority).to_have_value("high", timeout=15_000)
    if baseline is not None:
        expect(priority).not_to_be_focused()
        assert not reads and not writes and not errors
        print("SUBS_FOCUS_BASELINE=REPRODUCED", flush=True)
        return
    expect(priority).to_be_focused()

    row["status"] = "skipped"
    expect(priority).to_have_count(0, timeout=15_000)
    expect(page.locator("#tab-subs")).to_be_focused()
    assert not reads and not writes and not errors
    print("SUBS_FOCUS=PASS SAME_CONTROL=PASS FALLBACK=PASS NO_WRITES=PASS", flush=True)


def check_subscription_dialog_focus(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    sub = {
        "name": "Проверочная", "host": "first.example.test", "servers": 1,
        "secure": True, "managed": True,
    }
    state = {"subscriptions": [sub], "links": []}
    reads, writes, errors = open_demo(page, panel, baseline, state_overrides=state)
    edit = page.get_by_role("button", name="Изменить подписку Проверочная")
    editor = page.locator("#edit-sub-dialog")
    edit.press("Enter")
    expect(editor).to_be_visible()
    agent = editor.get_by_label("User-Agent")
    agent.fill("Draft/1.0")
    sub["host"] = "changed.example.test"
    expect(page.locator("#subs")).to_contain_text("changed.example.test", timeout=15_000)
    expect(agent).to_have_value("Draft/1.0")
    expect(agent).to_be_focused()
    page.keyboard.press("Escape")
    expect(editor).to_be_hidden()
    if baseline is not None:
        expect(edit).not_to_be_focused()
        assert not reads and not writes and not errors
        print("SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED", flush=True)
        return
    expect(edit).to_be_focused()
    sub["host"] = "after-escape.example.test"
    expect(page.locator("#subs")).to_contain_text("after-escape.example.test", timeout=15_000)
    expect(edit).to_be_focused()

    remove = page.get_by_role("button", name="Убрать подписку Проверочная")
    confirm = page.locator("#confirm-dialog")
    remove.press("Enter")
    expect(confirm).to_be_visible()
    state["subscriptions"] = []
    expect(page.locator("#subs")).not_to_contain_text("Проверочная", timeout=15_000)
    confirm.get_by_role("button", name="Отмена").click()
    expect(confirm).to_be_hidden()
    add = page.locator("#add-text")
    expect(add).to_be_focused()
    state["subscriptions"] = [sub]
    expect(page.locator("#subs")).to_contain_text("after-escape.example.test", timeout=15_000)
    expect(add).to_be_focused()
    assert not reads and not writes and not errors
    print("SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS",
          flush=True)


def check_link_dialog_focus(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    one = {"id": "0123456789ab", "label": "Первый", "managed": True}
    other = {"id": "fedcba987654", "label": "Другой", "managed": True}
    state = {"links": [one, other]}
    reads, writes, errors = open_demo(page, panel, baseline, state_overrides=state)
    links = page.locator("#links li")
    confirm = page.locator("#confirm-dialog")
    first = links.filter(has_text="Первый").get_by_role("button", name="Убрать ссылку сервера")
    first.press("Enter")
    expect(confirm).to_be_visible()
    one["label"] = "Обновлённый"
    state["links"] = [other, one]
    updated = links.filter(has_text="Обновлённый")
    expect(updated).to_have_count(1, timeout=15_000)
    confirm.get_by_role("button", name="Отмена").click()
    expect(confirm).to_be_hidden()
    remove = updated.get_by_role("button", name="Убрать ссылку сервера")
    if baseline is not None:
        expect(remove).not_to_be_focused()
        assert not reads and not writes and not errors
        print("SOURCE_LINK_FOCUS_BASELINE=REPRODUCED", flush=True)
        return
    expect(remove).to_be_focused()

    one["label"] = "После опроса"
    target = links.filter(has_text="После опроса")
    expect(target.get_by_role("button", name="Убрать ссылку сервера")).to_be_focused(timeout=15_000)
    outside = page.locator("#add-text")
    outside.focus()
    state["links"] = [other]
    expect(target).to_have_count(0, timeout=15_000)
    expect(outside).to_be_focused()
    assert not reads and not writes and not errors
    print("SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS",
          flush=True)


def check_device_focus_refresh(page, panel, baseline: Path | None = None) -> None:
    from playwright.sync_api import expect

    device = {"mac": "02:00:00:00:00:01", "ip": "192.0.2.11", "name": "Устройство стенда"}
    other = {"mac": "02:00:00:00:00:02", "ip": "192.0.2.12", "name": "Второе устройство"}
    recording = {"name": "demo.pcap", "label": "Запись стенда", "ended": 1,
                 "bytes": 1000, "packets": 1}
    state = {"lan": {"interface": "demo0"}, "devices": [device, other],
             "records": {"files": [recording]}, "kernel_direct": {}}
    reads, writes, errors = open_demo(page, panel, baseline, state_overrides=state)
    card = page.locator("#devices-card")
    route = card.get_by_role("combobox", name="Сервер для устройства Устройство стенда")
    expect(route).to_be_visible(timeout=15_000)
    route.focus()
    expect(route).to_be_focused()
    device["name"] = "Новое имя"
    renamed = card.get_by_role("combobox", name="Сервер для устройства Новое имя")
    expect(renamed).to_be_visible(timeout=15_000)
    if baseline is not None:
        expect(renamed).not_to_be_focused()
    else:
        expect(renamed).to_be_focused()

    recorded = page.locator("#records").get_by_role("listitem").filter(has_text="Запись стенда")
    download = recorded.get_by_role("link", name="Скачать запись")
    download.focus()
    expect(download).to_be_focused()
    recording["label"] = "Обновлённая запись"
    updated = page.locator("#records").get_by_role("listitem").filter(has_text="Обновлённая запись")
    updated_download = updated.get_by_role("link", name="Скачать запись")
    expect(updated_download).to_be_visible(timeout=15_000)
    if baseline is not None:
        expect(updated_download).not_to_be_focused()
        assert not reads and not writes and not errors
        print("DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST", flush=True)
        return

    expect(updated_download).to_be_focused()
    state["records"] = {"files": []}
    heading = page.locator("#devices-title")
    expect(heading).to_be_focused(timeout=15_000)

    direct = card.get_by_role("combobox", name="Российские адреса устройства Новое имя")
    direct.focus()
    expect(direct).to_be_focused()
    state["kernel_direct"] = {"reason": "Недоступно в стенде"}
    expect(direct).to_be_disabled(timeout=15_000)
    expect(heading).to_be_focused()

    renamed.focus()
    expect(renamed).to_be_focused()
    state["devices"] = [other]
    expect(renamed).to_have_count(0, timeout=15_000)
    expect(heading).to_be_focused()

    outside = page.locator("#add-text")
    outside.focus()
    other["name"] = "Устройство после опроса"
    remaining = card.get_by_role("switch", name="VPN для устройства Устройство после опроса")
    expect(remaining).to_be_visible(timeout=15_000)
    expect(outside).to_be_focused()

    remaining.focus()
    expect(remaining).to_be_focused()
    state["lan"] = {}
    expect(card).to_be_hidden(timeout=15_000)
    expect(page.locator("#usage-title")).to_be_focused()
    assert not reads and not writes and not errors
    print("DEVICE_FOCUS=PASS SAME_DEVICE=PASS SAME_RECORD=PASS RECORD_REMOVED=PASS "
          "CONTROL_DISABLED=PASS DEVICE_REMOVED=PASS OUTSIDE_FOCUS=PASS LAN_REMOVED=PASS "
          "NO_WRITES=PASS", flush=True)


def main() -> None:
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=("firefox", "chromium"), default="firefox")
    parser.add_argument("--baseline", type=Path, required=True,
                        help="Directory containing index.html and app.js from the old revision")
    parser.add_argument("--reference-ui", type=Path,
                        help="Directory of extracted release assets for byte comparison over HTTP")
    parser.add_argument("--pool-focus-baseline", type=Path,
                        help="Directory with the panel resources before the focus fix")
    parser.add_argument("--pool-replies-baseline", type=Path,
                        help="Directory with the panel resources before the response filter")
    parser.add_argument("--pool-tooltip-baseline", type=Path,
                        help="Directory with the filter before the tooltip focus fix")
    parser.add_argument("--subscription-focus-baseline", type=Path,
                        help="Directory with the panel assets before subscription focus retention")
    parser.add_argument("--source-focus-baseline", type=Path,
                        help="Also test focus after source dialogs against these older assets")
    parser.add_argument("--device-focus-baseline", type=Path,
                        help="Also test device and recording list focus against these older assets")
    args = parser.parse_args()
    baselines = (args.baseline, args.pool_focus_baseline, args.pool_replies_baseline,
                 args.pool_tooltip_baseline, args.subscription_focus_baseline,
                 args.source_focus_baseline, args.device_focus_baseline)
    for baseline in baselines:
        if baseline is not None:
            for name in ("index.html", "app.js"):
                if not (baseline / name).is_file():
                    parser.error(f"baseline asset missing: {baseline / name}")

    with TemporaryDirectory(prefix="xgw-panel-tabs-browser-") as directory:
        panel = build(Path(directory), 0, "work")
        panel.start()
        try:
            with sync_playwright() as playwright:
                engine = getattr(playwright, args.browser)
                with closing(engine.launch()) as browser:
                    print(f"BROWSER={engine.name} VERSION={browser.version}", flush=True)
                    failures = []

                    def run(check, *params, control=False):
                        # A broken control must not mask the candidate in another context.
                        role = "BASELINE" if control else "CANDIDATE"
                        case = f"CASE={check.__name__} ROLE={role}"
                        try:
                            with closing(browser.new_context()) as context:
                                page = context.new_page()
                                try:
                                    check(page, panel, *params)
                                finally:
                                    page.unroute_all(behavior="wait")
                        except Exception as exc:
                            exc.add_note(case)
                            failures.append(exc)
                            print(f"{case} RESULT=FAIL ERROR={type(exc).__name__}", flush=True)
                        else:
                            print(f"{case} RESULT=PASS", flush=True)

                    run(check_baseline, args.baseline, control=True)
                    run(check_candidate, args.reference_ui)
                    run(check_action_tooltips)
                    run(check_pool_status)
                    for check, baseline in (
                        (check_pool_replies, args.pool_replies_baseline),
                        (check_pool_tooltip_focus, args.pool_tooltip_baseline),
                        (check_pool_focus_refresh, args.pool_focus_baseline),
                        (check_subscription_focus_refresh, args.subscription_focus_baseline),
                    ):
                        if baseline is not None:
                            run(check, baseline, control=True)
                        run(check)
                    for check, baseline in (
                        (check_subscription_dialog_focus, args.source_focus_baseline),
                        (check_link_dialog_focus, args.source_focus_baseline),
                        (check_device_focus_refresh, args.device_focus_baseline),
                    ):
                        if baseline is not None:
                            run(check, baseline, control=True)
                            run(check)
                    if failures:
                        raise ExceptionGroup("Browser checks failed", failures)
        finally:
            panel.stop()


if __name__ == "__main__":
    main()
