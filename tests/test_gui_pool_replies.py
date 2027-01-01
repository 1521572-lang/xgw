"""Ответы бесплатного пула в двух списках Qt. Только локальные фикстуры."""

import os
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from vpn_ui.xgw import catalog
from xgw.gui import listing

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

NOW = 1_800_000_000
LIVE = {"id": "abc", "tag": "live", "alive": True, "delay_ms": 31, "mbps": 11}
ROW = {"id": "abc123", "source": "fixture", "name": "Берлин", "country": "DE",
       "verdict": "OK", "delay_ms": 120, "checked_at": NOW - 10, "why": ""}
OLD = {"checked_at": NOW - 10801, "why": "ждёт перепроверки"}


def state(live=None, updated=NOW, pin="", now=NOW):
    flow = {"tag": "live", "servers": [] if live is None else [live]}
    return {"now": now, "updated": updated, "free_pool": {
        "mode": "observe", "pin": pin, "summary": {
            "region": "ALL", "computed_at": 1, "traffic": flow,
        }}}


def pool(*rows):
    return {"mode": "observe", "region": "ALL", "servers": list(rows)}


# В родителе rank <= 3 достаточно для показа. Оставляем доступ через «Все».
UNMEASURED = [
    OLD, {"delay_ms": None}, {"delay_ms": 0}, {"delay_ms": -1},
    {"delay_ms": True}, {"checked_at": NOW + 1}, {"checked_at": None}, {"delay_ms": "42"},
]


@pytest.mark.parametrize("change", UNMEASURED)
def test_full_catalog_retains_ranked_rows(change):
    (group,) = listing.pool_groups(state(), pool(ROW | change))
    (item,) = group.items
    assert item.id == ROW["id"] and item.rank <= 3


@pytest.mark.parametrize("change", [
    *UNMEASURED, {"delay_ms": float("inf")}, {"delay_ms": float("nan")},
    {"checked_at": float("inf")}, {"checked_at": False}, {"checked_at": 0},
    {"verdict": ""}, {"verdict": "TIMEOUT"}, {"verdict": "REACHABLE"},
])
def test_rejects_missing_or_unsuccessful_measurement(change):
    data, rows = state(), pool(ROW | change)
    (group,) = listing.pool_groups(data, rows, responding_only=True)
    assert group.total == 1 and group.replies == 0 and not group.items
    _, entries = catalog.catalog(data, rows)
    assert len(entries) == 1 and entries[0].delay is None


@pytest.mark.parametrize(("change", "live", "updated", "expected"), [
    ({}, None, NOW, 120),
    ({"verdict": "SLOW", "checked_at": NOW - 10800}, None, NOW, 120),
    ({"checked_at": NOW}, None, None, 120),
    (OLD, LIVE, NOW - 90, 31),
    (OLD, LIVE, NOW - 91, None),
    (OLD, LIVE, NOW + 1, None),
    (OLD, LIVE, None, None),
    ({}, LIVE, NOW - 91, 120),
    ({}, LIVE, NOW, 31),
    ({}, LIVE | {"alive": False}, NOW, None),
    ({}, LIVE | {"alive": False}, NOW - 91, None),
    ({}, LIVE | {"alive": 1}, NOW, None),
    ({}, LIVE | {"alive": "true"}, NOW, None),
    ({}, LIVE | {"delay_ms": None}, NOW, 120),
    ({}, LIVE | {"delay_ms": 0}, NOW, 120),
    ({}, LIVE | {"delay_ms": float("inf")}, NOW, 120),
    (OLD, LIVE | {"delay_ms": -1}, NOW, None),
    (OLD, LIVE | {"id": "other"}, NOW, None),
    ({"verdict": "TIMEOUT"}, LIVE, NOW, 31),
])
def test_two_qt_lists_share_reply_and_expiry(change, live, updated, expected):
    data, rows = state(live, updated), pool(ROW | change)
    (group,) = listing.pool_groups(data, rows, responding_only=True)
    _, entries = catalog.catalog(data, rows)
    matches = catalog.filtered(entries, catalog.POOL, "", "responding", "delay")
    want = [] if expected is None else [expected]
    assert [item.reply_ms for item in group.items] == [item.delay for item in matches] == want
    assert group.replies == len(want)
    if want:
        assert group.items[0].value == f"{expected} мс"
    if updated != NOW and updated != NOW - 90:
        assert entries[0].speed is None and not entries[0].active


@pytest.mark.parametrize("now", [None, 0, False, float("nan"), float("inf")])
def test_requires_gateway_clock(now):
    data, rows = state(LIVE, now=now), pool(ROW)
    (group,) = listing.pool_groups(data, rows, responding_only=True)
    assert not group.items and catalog.catalog(data, rows)[1][0].delay is None


def test_filter_before_formatting_thousands_of_unchecked_rows(monkeypatch):
    make = Mock(wraps=listing._pool_item)
    monkeypatch.setattr(listing, "_pool_item", make)
    rows = [{"id": str(i), "source": "fixture", "why": "в очереди"} for i in range(3100)]
    rows.extend([ROW, ROW | {"id": "two", "source": "second", "country": "JP"}])
    one, two = listing.pool_groups(state(), pool(*rows), "jp", responding_only=True)
    assert (one.total, one.replies, one.items) == (3101, 1, ())
    assert (two.total, two.replies, two.items[0].id) == (1, 1, "two")
    assert make.call_count == 1


@pytest.fixture
def page(qapp, close_qt):
    from xgw.gui.pages import ServersPage

    client = SimpleNamespace(session=object(), act=Mock(), fetch=Mock())
    widget = ServersPage(SimpleNamespace(client=client))
    widget.tab_buttons[1].click()
    try:
        yield widget
        client.fetch.assert_not_called()
    finally:
        close_qt(widget)


def load(page, data, *rows):
    page.show_state(data)
    page._pool_loaded(pool(*rows), "", listing.pool_selection(data))


def visible(page):
    return [card for group in page.pool_groups.values() if not group.isHidden()
            for card in group.cards if not card.isHidden()]


def test_default_filter_order_counts_search_and_manual_choice(page):
    fast = ROW | {"id": "fast", "country": "JP", "name": "Токио", "delay_ms": 42,
                  "why": "не допущен", "verdict": "SLOW"}
    other = ROW | {"id": "other", "checked_at": NOW, "delay_ms": 42}
    load(page, state(), ROW, fast, other, ROW | OLD | {"id": "old"},
         {"id": "unknown", "source": "fixture", "why": "в очереди"})
    replies, all_rows = page.pool_filter.button(0), page.pool_filter.button(1)
    assert replies.isChecked() and replies.text() == "Отвечают (3)"
    assert all_rows.text() == "Все (5)" and replies.toolTip() and all_rows.toolTip()
    cards = visible(page)
    assert [c.item.id for c in cards] == ["other", "fast", "abc123"]
    assert [c.value.text() for c in cards] == ["42 мс", "42 мс", "120 мс"]
    assert cards[1].choose.isHidden() and not cards[2].choose.isHidden()
    page.search.setText("япония")
    assert not visible(page) and "не найдено" in page.pool_filter_note.text()
    page.search.setText("jp")
    all_rows.click()
    assert [c.item.id for c in visible(page)] == ["fast"]
    assert replies.text() == "Отвечают (3)" and all_rows.text() == "Все (5)"
    page.search.clear()
    assert len(visible(page)) == 5
    replies.click()
    page.main.client.act.assert_not_called()
    visible(page)[2].choose.click()
    page.main.client.act.assert_called_once_with("freepool/pin", {"id": "abc123"},
                                                 key="freepool/pin")


def test_pinned_server_expires_without_summary_change(page):
    data = state(LIVE, pin=ROW["id"])
    load(page, data, ROW | OLD)
    assert visible(page)[0].value.text() == "31 мс" and page.pool_unpin.isHidden()
    page.show_state(data | {"now": NOW + 91})
    assert not visible(page) and not page.pool_unpin.isHidden()
    assert "Свежих замеров" in page.pool_filter_note.text()
    assert page.pool_empty.isHidden()
    page.main.client.act.assert_not_called()
    page.pool_unpin.click()
    page.main.client.act.assert_called_once_with("freepool/pin", {"id": ""}, key="freepool/pin")


def test_cached_warning_session_and_disabled_pool(page):
    data = state()
    load(page, data, ROW | OLD)
    page._pool_loaded(None, "fixture", listing.pool_selection(data))
    assert listing.POOL_LAST_RECEIVED in page.pool_empty.text()
    page.pool_filter.button(1).click()
    assert "fixture" in page.pool_empty.text() and len(visible(page)) == 1
    page.main.client.session = object()
    page.show_state(data)
    assert page.pool is None and not visible(page) and page.pool_filter.checkedId() == 0
    assert "Загружаю" in page.pool_empty.text()
    load(page, data)
    assert "Источники" in page.pool_empty.text() and page.pool_filter_note.isHidden()
    page.show_state({"free_pool": {"mode": "off"}})
    assert page.pool_filter.button(0).isHidden() and page.pool_empty.isHidden()
    page.main.client.act.assert_not_called()


def test_limit_after_search_preserves_hidden_pin(page, monkeypatch):
    monkeypatch.setattr("xgw.gui.pages.POOL_SHOWN", 1)
    load(page, state(pin="last"), ROW, ROW | {"id": "last", "name": "Осло", "delay_ms": 220})
    assert len(visible(page)) == 1 and not page.pool_unpin.isHidden()
    assert "Ещё 1" in page.pool_groups["fixture"].more.text()
    page.search.setText("ОСЛО")
    assert visible(page)[0].item.pinned and page.pool_unpin.isHidden()
    assert page.pool_groups["fixture"].more.isHidden()
    page.main.client.act.assert_not_called()
