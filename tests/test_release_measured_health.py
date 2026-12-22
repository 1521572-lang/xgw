"""The upgrade preflight must distinguish startup HEALTHY from measured service."""

import json
from types import SimpleNamespace

import pytest

from docs.helpers import release_archive_window_readiness as check
from xgw.watch.states import Signals, State, StateMachine

PENDING = "SYSTEMD_RELOAD_PENDING"
UNKNOWN = "XGW_MEMBERS_UNCONFIRMED"
UNMEASURED = "XGW_MEMBERS_UNMEASURED"
UNAVAILABLE = "XGW_MEMBERS_UNAVAILABLE"
STALE = "XGW_HEALTH_OBSERVATION_NOT_FRESH"
BUSY = "XGW_ASSEMBLY_IDLE_UNCONFIRMED"
INCOMPLETE = "XGW_WATCHDOG_INCOMPLETE"
FAILED = "XGW_WATCHDOG_TICK_FAILED"
WATCHDOG = "XGW_WATCHDOG_UNCONFIRMED"


@pytest.fixture
def healthy():
    return {
        "updated": 1_800_000_000.0, "daemon": True, "state": "HEALTHY",
        "capture": {"mode": "on", "lifecycle": "connected"},
        "xray": {"ok": True}, "pending_restart": False,
        "members": [{"alive": True, "tag": f"private-{i}"} for i in range(5)],
        "watchdog": {"phase": "complete", "tick_failed_at": None, "health_observed": 999.5},
        "assembly": {"state": "idle"},
    }


@pytest.fixture
def assess(monkeypatch, tmp_path):
    clock = SimpleNamespace(time=lambda: 1_800_000_001.0, monotonic=lambda: 1000.0)
    monkeypatch.setattr(check, "time", clock)
    identity = check.DaemonIdentity("private-id", 123, clock.time() - 300)
    monkeypatch.setattr(check, "daemon_identity", lambda: identity)
    monkeypatch.setattr(check.files, "readiness", lambda *_: {"state": "BASELINE"})
    monkeypatch.setattr(check.files, "registered_units", lambda *_, **kw: {
        "missing": [], "modified": [], "differences": {"installed_unreadable": []},
    })
    monkeypatch.setattr(check.files, "release_bundle_status",
                        lambda *_: {"source": "VALID", "target": "MATCH"})
    monkeypatch.setattr(check, "desktop_entrypoints",
                        lambda *_: {"launcher": "MATCH", "desktop_file": "MATCH"})
    monkeypatch.setattr(check, "session_desktop_entrypoint", lambda *_: {"state": "MATCH"})

    def observe(data, *, strict=True, pending=False):
        def read(root):
            if data is None:
                raise check.runtime.StateError("private-error")
            return data

        def registration():
            issues = {key: [] for key in check.SYSTEMD_BLOCKERS}
            if pending:
                issues["reload_pending"] = list(check.SYSTEMD_FRAGMENTS)
            return issues

        monkeypatch.setattr(check.runtime, "read_snapshot", read)
        monkeypatch.setattr(check, "systemd_registration", registration)
        before = json.dumps(data)
        result = check.assess(
            tmp_path, tmp_path, tmp_path, inspect_systemd=True, recheck_systemd=True,
            inspect_unit_directives=True, inspect_desktop_entrypoints=True,
            desktop_data_dirs=(tmp_path,), require_measured_health=strict,
        )
        assert before == json.dumps(data) and not list(tmp_path.iterdir())
        assert "private" not in json.dumps(result)
        if strict:
            assert result["snapshot"]["measured_health_required"] is True
        else:
            assert "measured_health_required" not in result["snapshot"]
        return result

    return observe


@pytest.mark.parametrize("unknown", [0, 1, 5])
@pytest.mark.parametrize("pending", [False, True])
def test_startup_healthy_and_reload_are_independent(assess, healthy, unknown, pending):
    signals = Signals(total_members=5, alive_members=5 - unknown, unknown_members=unknown)
    assert StateMachine().update(signals).state is State.HEALTHY
    for member in healthy["members"][:unknown]:
        member["alive"] = None
    legacy = assess(healthy, strict=False, pending=pending)
    assert legacy["snapshot"]["ready"] is True
    assert legacy["blocked_by"] == ([PENDING] if pending else [])

    result = assess(healthy, pending=pending)
    reasons = [UNMEASURED] if unknown else []
    assert result["snapshot"]["reasons"] == reasons
    assert result["snapshot"]["ready"] is (unknown == 0)
    assert result["blocked_by"] == reasons + legacy["blocked_by"]
    assert result["window_check"] == {
        "state": "BLOCKED" if pending or unknown else "CHECKS_PASSED",
        "missing_checks": [],
        "reload_pending_only": pending and unknown == 0,
    }


@pytest.mark.parametrize(("members", "issues"), [
    (None, [UNKNOWN]), ([], [UNKNOWN]), ("private", [UNKNOWN]),
    ([{"alive": True}, "private"], [UNKNOWN]), ([{}], [UNMEASURED]),
    ([{"alive": 1}], [UNMEASURED]), ([{"alive": "true"}], [UNMEASURED]),
    ([{"alive": False}], [UNAVAILABLE]),
    ([{"alive": False}, {"alive": None}], [UNMEASURED, UNAVAILABLE]),
    ([{"alive": True}], []),
])
def test_member_rows_cannot_disappear_from_the_check(assess, healthy, members, issues):
    healthy["members"] = members
    result = assess(healthy)
    assert result["blocked_by"] == issues
    assert result["snapshot"]["ready"] is (not issues)


@pytest.mark.parametrize(("stamp", "fresh"), [
    (1000, True), (820, True), (819.99, False), (1000.01, False),
    (0, False), (True, False), ("private", False), (None, False),
    (float("nan"), False), (float("inf"), False),
])
def test_health_age_uses_the_daemons_monotonic_clock(assess, healthy, stamp, fresh):
    healthy["watchdog"]["health_observed"] = stamp
    result = assess(healthy)
    assert result["snapshot"]["snapshot_time_state"] == "fresh"
    assert result["blocked_by"] == ([] if fresh else [STALE])


@pytest.mark.parametrize(("change", "issues"), [
    ({"watchdog": None}, [WATCHDOG]),
    ({"watchdog": {"phase": "complete", "health_observed": 999}}, [WATCHDOG]),
    ({"watchdog": {"phase": "checks", "health_observed": 999, "tick_failed_at": None}},
     [INCOMPLETE]),
    ({"watchdog": {"phase": "complete", "health_observed": 999, "tick_failed_at": 123}},
     [FAILED]),
    ({"assembly": None}, [BUSY]),
    ({"assembly": {"state": "queued"}}, [BUSY]),
    ({"assembly": {"state": "building"}}, [BUSY]),
    ({"assembly": {"state": "ready"}}, [BUSY]),
    ({"updated": 1_799_999_800}, ["XGW_SNAPSHOT_NOT_FRESH"]),
    ({"state": "DEGRADED"}, ["XGW_GATEWAY_NOT_HEALTHY"]),
    ({"pending_restart": True}, ["XGW_RESTART_PENDING"]),
])
def test_incomplete_or_failed_cycles_block_the_window(assess, healthy, change, issues):
    result = assess({**healthy, **change}, pending=True)
    assert result["blocked_by"] == [*issues, PENDING]
    assert result["window_check"]["state"] == "BLOCKED"
    assert result["window_check"]["reload_pending_only"] is False
    assert result["snapshot"]["ready"] is False


def test_unreadable_snapshot_preserves_failure(assess):
    result = assess(None)
    assert result["snapshot"]["ready"] is False
    assert result["blocked_by"] == ["XGW_SNAPSHOT_UNREADABLE"]
    assert result["window_check"]["state"] == "BLOCKED"
