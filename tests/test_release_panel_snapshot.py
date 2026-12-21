import json

import pytest

from docs.helpers import release_panel_snapshot as snapshot

DAY = 20600


def _state(*, current=DAY, seeded=True):
    spent = 123456 if seeded and current == DAY else 0
    return {
        "now": current * 86400 + 0.5,
        "pin": None,
        "events": [],
        "netcheck": {"running": False, "took": 0.125} if seeded else {"running": False},
        "zapret2": {
            "daily_probe_mb": 1,
            "probe_budget": {
                "spent_bytes": spent,
                "limit_bytes": 1048576,
                "remaining_bytes": 1048576 - spent,
                "resets_at": (current + 1) * 86400,
            },
        },
    }


def test_empty_install_and_seeded_metadata():
    assert snapshot.verify(_state(seeded=False), {}, None) == "EMPTY"
    rows = snapshot.markers(DAY)
    assert {key: json.loads(value) for key, value in rows.items()} == {
        "netcheck": {"took": 0.125},
        "zapret2_probe_budget": {"day": DAY, "bytes": 123456},
    }
    assert snapshot.verify(_state(), rows, DAY) == "PRESERVED"
    with pytest.raises(ValueError, match="metadata"):
        snapshot.verify(_state(seeded=False), rows, None)


def test_midnight_resets_display_only():
    after = _state(current=DAY + 1)
    rows = snapshot.markers(DAY)
    assert snapshot.verify(after, rows, DAY) == "NEXT_DAY"
    with pytest.raises(ValueError, match="metadata"):
        snapshot.verify(after, snapshot.markers(DAY + 1), DAY)
    after["zapret2"]["probe_budget"]["spent_bytes"] = 123456
    with pytest.raises(ValueError, match="budget"):
        snapshot.verify(after, rows, DAY)


def test_guest_clock_before_seed():
    with pytest.raises(ValueError, match="clock"):
        snapshot.verify(_state(current=DAY - 1), snapshot.markers(DAY), DAY)


@pytest.mark.parametrize("key", ["netcheck", "zapret2_probe_budget"])
@pytest.mark.parametrize("damaged", [False, True])
def test_bad_row_rejected_even_when_http_unchanged(key, damaged):
    rows = snapshot.markers(DAY)
    if damaged:
        rows[key] = "{"
    else:
        del rows[key]
    with pytest.raises(ValueError, match="metadata"):
        snapshot.verify(_state(), rows, DAY)


@pytest.mark.parametrize("field,value", [
    ("pin", {"tag": "unexpected"}),
    ("events_read_failed", True),
    ("events", None),
    ("netcheck", None),
    ("netcheck", {"running": True, "took": 0.125}),
    ("netcheck", {"running": False, "took": 0.124}),
    ("netcheck", {"running": False, "took": 0.125, "read_failed": True}),
    ("netcheck", {"running": False, "took": 0.125, "save_failed": True}),
    ("netcheck", {"running": False}),
])
def test_http_mismatch_with_unchanged_rows(field, value):
    with pytest.raises(ValueError):
        snapshot.verify({**_state(), field: value}, snapshot.markers(DAY), DAY)


def test_missing_pin_is_not_an_empty_pin():
    state = _state()
    del state["pin"]
    with pytest.raises(ValueError, match="pin"):
        snapshot.verify(state, snapshot.markers(DAY), DAY)


@pytest.mark.parametrize("field", ["limit_bytes", "spent_bytes", "remaining_bytes", "resets_at"])
def test_incorrect_budget_field(field):
    state = _state()
    state["zapret2"]["probe_budget"][field] += 1
    with pytest.raises(ValueError, match="budget"):
        snapshot.verify(state, snapshot.markers(DAY), DAY)


def test_fresh_budget_requires_integer_zero():
    state = _state(seeded=False)
    state["zapret2"]["probe_budget"]["spent_bytes"] = False
    with pytest.raises(ValueError, match="budget"):
        snapshot.verify(state, {}, None)


def test_missing_budget():
    state = _state()
    del state["zapret2"]["probe_budget"]
    with pytest.raises(ValueError, match="budget"):
        snapshot.verify(state, snapshot.markers(DAY), DAY)
