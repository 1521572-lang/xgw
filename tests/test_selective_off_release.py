from unittest.mock import Mock, call

import pytest

from docs.helpers.selective_off_release import request_off

PROFILE = "hostfakesplit_md5"


def active_card(**changes):
    return {
        "mode": "selective", "state": "active", "fresh": True, "policy_matched": True,
        "configured_strategy": PROFILE, "worker": {"profile": PROFILE, "queue": 200},
        "config_key": "private",
        **changes,
    }


def test_off_request_uses_current_revision_and_brackets_panel_response():
    client = Mock()
    client.request.side_effect = [{"zapret2": active_card()}, {"ok": True, "changed": True}]
    clock = Mock(side_effect=[101.2, 101.22])
    assert request_off(client, profile=PROFILE, queue=200, clock=clock) == {
        "command": "ACCEPTED", "submitted_at": 101.2, "acknowledged_at": 101.22,
    }
    assert client.request.call_args_list == [
        call("/api/state"), call("/api/zapret2/mode", {"mode": "off", "expected": "private"}),
    ]


@pytest.mark.parametrize("changes", [
    {"state": "fallback"}, {"fresh": False}, {"policy_matched": False},
    {"worker": {"profile": PROFILE, "queue": 201}},
    {"configured_strategy": "seqovl"},
])
def test_inactive_or_different_profile_is_not_changed(changes):
    client = Mock()
    client.request.return_value = {"zapret2": active_card(**changes)}
    assert request_off(client, profile=PROFILE, queue=200) == {"command": "ACTIVE_NOT_CONFIRMED"}
    client.request.assert_called_once_with("/api/state")


def test_stale_write_does_not_retry():
    client = Mock()
    client.request.side_effect = [{"zapret2": active_card()}, {"ok": False, "code": "conflict"}]
    assert request_off(client, profile=PROFILE, queue=200) == {"command": "NOT_APPLIED"}
    assert client.request.call_count == 2
