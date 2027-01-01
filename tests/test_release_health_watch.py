"""Passive observation on synthetic snapshots. Never call systemd or wait in real time."""

import json
import subprocess
import sys
from types import SimpleNamespace

import pytest
from test_release_stable_health import snapshot

from docs.helpers import release_health_watch as watch

DAEMON = watch.window.DaemonIdentity("a" * 32, 123, 1500)


@pytest.fixture
def replay(monkeypatch):
    clock = SimpleNamespace(t=0)
    clock.time = lambda: 2000 + clock.t
    clock.monotonic = lambda: 500 + clock.t

    def sleep(seconds):
        assert 0 < seconds <= 10
        clock.t += seconds

    clock.sleep = sleep
    monkeypatch.setattr(watch, "time", clock)
    monkeypatch.setattr(watch.window, "time", clock)
    monkeypatch.setattr(watch.subprocess, "run", lambda *_a, **_kw: pytest.fail("unexpected I/O"))

    def run(rows, *, before=DAEMON, after=DAEMON, gap=False, wait_for_idle_start=False,
            wait_for_profile_quiet=False, profile_trace=False, wait_for_recovery=False,
            wait_for_stable_roster=False, swap_trace=False, roster_quiet_s=None,
            restart_after_completion_gap=False):
        clock.t = 0
        inputs = iter(rows)
        limit = "IDLE_START_LIMIT" if wait_for_idle_start else "DURATION"
        if wait_for_profile_quiet:
            limit = "PROFILE_QUIET_LIMIT"
        if wait_for_recovery or wait_for_stable_roster or swap_trace:
            limit = "RECOVERY_LIMIT"
        monkeypatch.setattr(watch, limit, (len(rows) - 1) * 10)
        monkeypatch.setattr(watch.window, "daemon_identity", iter([before, after]).__next__)

        def read(root):
            assert str(root) == "/"
            if gap and clock.t:
                clock.t += 10
            return next(inputs)

        monkeypatch.setattr(watch.window, "_read_snapshot", read)
        data = watch.observe(journal=False, wait_for_idle_start=wait_for_idle_start,
                             wait_for_profile_quiet=wait_for_profile_quiet,
                             profile_trace=profile_trace,
                             wait_for_recovery=wait_for_recovery,
                             wait_for_stable_roster=wait_for_stable_roster,
                             swap_trace=swap_trace, roster_quiet_s=roster_quiet_s,
                             restart_after_completion_gap=restart_after_completion_gap)
        assert "private" not in json.dumps(data) and DAEMON.invocation not in json.dumps(data)
        assert data["journal"] == {"status": "SKIPPED"} and "ready" not in data
        return data

    return run


def _profile_snapshot(t):
    row = snapshot(t)
    row["assembly"]["builds"] = 10
    for member in row["members"]:
        member.setdefault("fingerprint", member["tag"])
        member["profile"] = "private-base"
    row["spares"] = [{"fingerprint": "private-spare", "profile": "private-base"}]
    return row


def test_profile_trace_follows_degraded_start_through_recovery(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30)]
    for row in rows[:2]:
        row["members"][0]["alive"] = False
        row["state"] = "DEGRADED"
        row["assembly"]["state"] = "ready"
    for row in rows[2:]:
        row["assembly"]["builds"] += 1
        row["spares"][0]["profile"] = "private-alternate"
    result = replay(rows, profile_trace=True)
    assert result["status"] == "OBSERVED" and not result["start_fresh_check"]
    assert result["completed_states"] == {"DEGRADED": 2, "HEALTHY": 2}
    assert result["events"] == {"dead_to_alive": 1}
    activity = result["profile_activity"]
    assert activity["samples"] == 4 and activity["builds"] == 1
    assert activity["changes"] == {"spares": 1}
    assert activity["unavailable_complete_reads"] == 2 and activity["unavailable_distinct"] == 1
    assert activity["unavailable_with_profile_changes"] == 0


def test_profile_trace_distinguishes_repeated_failure_and_profile_overlap(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30, 40)]
    for row in rows[1::2]:
        row["members"][0]["alive"] = False
        row["state"] = "DEGRADED"
    for row in rows[2:]:
        row["members"][0]["profile"] = "private-alternate"
    result = replay(rows, profile_trace=True)
    assert result["events"]["failed_again_after_recovery"] == 1
    assert result["profile_activity"]["unavailable_with_profile_changes"] == 1
    assert result["profile_activity"]["unavailable_distinct"] == 1
    assert not result["start_fresh_check"]


def test_profile_trace_does_not_count_removed_dead_member_as_recovery(replay):
    first, second = _profile_snapshot(0), _profile_snapshot(10)
    first["state"] = "DEGRADED"
    first["members"][0]["alive"] = False
    second["members"][0]["fingerprint"] = "private-replacement"
    result = replay([first, second], profile_trace=True)
    assert result["events"] == {"roster_changes": 1, "removed_while_dead": 1}
    assert result["profile_activity"]["unavailable_with_profile_changes"] == 0


def test_roster_trace_spare_replaces_live_member_before_first_measurement(replay):
    first, changed, measured = [_profile_snapshot(t) for t in (0, 10, 20)]
    for row in (changed, measured):
        leaving = row["members"][0]
        row["members"][0] = dict(row["spares"][0], alive=None)
        row["spares"][0] = leaving
    measured["members"][0]["alive"] = True
    result = replay([first, changed, measured], profile_trace=True)
    assert result["roster_transitions"] == [{
        "from_us": 0, "to_us": 10_000_000, "added": {"unmeasured": 1},
        "removed": {"alive": 1}, "retained": {"alive": 1},
        "added_from_spares": 1, "removed_to_spares": 1, "next_complete": {"alive": 1},
    }]
    assert result["events"]["roster_changes"] == 1 and not result["start_fresh_check"]


def test_roster_trace_separates_retained_unmeasured_from_missing_value(replay):
    first, last = _profile_snapshot(0), _profile_snapshot(10)
    last["members"][0]["fingerprint"] = "private-new"
    del last["members"][0]["alive"]
    last["members"][1]["alive"] = None
    change, = replay([first, last], profile_trace=True)["roster_transitions"]
    assert change["added"] == {"unknown": 1} and change["retained"] == {"unmeasured": 1}
    assert change["added_from_spares"] == change["removed_to_spares"] == 0
    assert change["next_complete"] is None


def test_roster_trace_keeps_successive_changes_separate(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30)]
    rows[1]["members"][0].update(fingerprint="private-new", alive=None)
    for row in rows[2:]:
        row["members"][0].update(fingerprint="private-other", alive=False)
    changes = replay(rows, profile_trace=True)["roster_transitions"]
    assert len(changes) == 2 and changes[0]["next_complete"] == {"absent": 1}
    assert changes[1]["removed"] == {"unmeasured": 1}
    assert changes[1]["added"] == changes[1]["next_complete"] == {"dead": 1}


def test_roster_trace_ignores_checks_rewrites_and_order(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30)]
    rows[1]["watchdog"]["phase"] = "checks"
    # Both intermediate writes retain the last completed measurement.
    for row in rows[1:3]:
        row["watchdog"]["health_observed"] = rows[0]["watchdog"]["health_observed"]
        row["members"][0]["fingerprint"] = "private-transient"
    rows[-1]["members"].reverse()
    result = replay(rows, profile_trace=True)
    assert result["status"] == "OBSERVED" and result["completed"] == 2
    assert result["checkpoints"] == result["repeated"] == 1
    assert result["roster_transitions"] == [] and not result["events"]


def test_roster_trace_discards_changes_after_interrupted_observation(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20)]
    rows[1]["members"][0]["fingerprint"] = "private-new"
    rows[2]["spares"][0]["fingerprint"] = rows[2]["members"][0]["fingerprint"]
    result = replay(rows, profile_trace=True)
    assert result["reason"] == "XGW_PROFILE_ROSTER_UNCONFIRMED"
    assert result["roster_transitions"] == [] and not result["start_fresh_check"]


def test_roster_trace_never_changes_the_recovery_gate(replay):
    first, last = _profile_snapshot(0), _profile_snapshot(10)
    last["members"][0].update(fingerprint="private-new", alive=None)
    result = replay([first, last], wait_for_recovery=True)
    assert result["reason"] == "XGW_MEMBERS_CHANGED" and not result["start_fresh_check"]
    assert "roster_transitions" not in result


def test_profile_trace_keeps_checkpoint_failures_separate(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20)]
    rows[1]["watchdog"]["phase"] = "checks"
    rows[1]["state"] = "DEGRADED"
    rows[1]["members"][0]["alive"] = False
    result = replay(rows, profile_trace=True)
    assert result["checkpoint_failures"] == {"alive": 1, "pending": 0}
    assert result["profile_activity"]["unavailable_complete_reads"] == 0
    assert result["member_episodes"] == []
    assert not result["start_fresh_check"]


def test_profile_trace_never_grants_start_even_after_healthy_window(replay):
    rows = [_profile_snapshot(t) for t in range(0, 401, 10)]
    result = replay(rows, profile_trace=True)
    assert result["status"] == "OBSERVED" and result["profile_activity"]["longest_s"] == 390
    assert result["profile_trace_limit_s"] == 400 and not result["start_fresh_check"]


def test_profile_trace_discards_evidence_across_daemon_change(replay):
    rows = [_profile_snapshot(t) for t in (0, 10)]
    rows[0]["members"][0]["alive"] = False
    rows[0]["state"] = "DEGRADED"
    result = replay(rows, profile_trace=True, after=DAEMON._replace(pid=124))
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    activity = result["profile_activity"]
    assert activity["samples"] == activity["unavailable_distinct"] == 0
    assert result["roster_transitions"] == []
    assert result["member_episodes"] == []


def test_member_episodes_group_repeated_failures_and_keep_rotation_evidence(replay):
    rows = [_profile_snapshot(t) for t in range(0, 61, 10)]
    for index in (1, 2, 4):
        row = rows[index]
        row["state"] = "DEGRADED"
        row["members"][0].update(alive=False, dead_since=2010 if index < 3 else 2040)
        row["selection"] = {"spares_ok": 1, "paths": 1, "rotation_decision": "no_plan"}
    rows[2]["members"].reverse()
    rows[5]["watchdog"]["phase"] = "checks"
    result = replay(rows, profile_trace=True)
    first, second = result["member_episodes"][0]
    assert len(result["member_episodes"]) == 1 and not result["start_fresh_check"]
    assert first == {
        "previous": "alive", "first_dead_s": 10, "last_dead_s": 20, "end_s": 30,
        "duration_s": 20, "dead_reads": 2, "outcome": "recovered", "decisions": {"no_plan": 2},
        "last_dead_age_s": 10, "eligible_spares": 1, "eligible_paths": 1,
    }
    assert second["duration_s"] == 20 and second["dead_reads"] == 1
    assert second["last_dead_age_s"] == 0 and second["outcome"] == "recovered"


def test_member_episodes_exclude_checkpoints_and_republished_measurements(replay):
    rows = [_profile_snapshot(t) for t in range(0, 41, 10)]
    for row in rows[1:4]:
        row["state"] = "DEGRADED"
        row["members"][0]["alive"] = False
    rows[1]["watchdog"]["phase"] = "checks"
    rows[3]["watchdog"]["health_observed"] = rows[2]["watchdog"]["health_observed"]
    result = replay(rows, profile_trace=True)
    episode, = result["member_episodes"][0]
    assert episode["first_dead_s"] == episode["last_dead_s"] == 20
    assert episode["duration_s"] == 20 and episode["dead_reads"] == 1
    assert result["checkpoint_failures"] == {"dead": 1, "pending": 0}
    assert result["repeated"] == 1


def test_member_episodes_distinguish_replacement_unknown_and_open_episodes(replay):
    rows = [_profile_snapshot(t) for t in range(0, 51, 10)]
    for row in rows[1:]:
        row["members"][0]["fingerprint"] = "private-replacement"
    for row in rows[::2]:
        row["state"] = "DEGRADED"
        row["members"][0]["alive"] = False
    rows[3]["members"][0]["alive"] = None
    rows[5]["members"][0]["alive"] = False
    result = replay(rows, profile_trace=True)
    removed, replacement = result["member_episodes"]
    assert removed[0]["outcome"] == "absent" and removed[0]["duration_s"] is None
    assert [episode["outcome"] for episode in replacement] == ["unmeasured", "open"]
    assert replacement[-1]["end_s"] is None and replacement[-1]["duration_s"] is None
    assert replacement[-1]["dead_reads"] == 2
    assert not result["events"].get("dead_to_alive")


def test_member_episodes_do_not_assign_one_age_to_multiple_failures(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20)]
    rows[1]["state"] = "DEGRADED"
    for member in rows[1]["members"]:
        member.update(alive=False, dead_since=2000)
    result = replay(rows, profile_trace=True)
    assert len(result["member_episodes"]) == 2
    for group in result["member_episodes"]:
        episode, = group
        assert episode["last_dead_age_s"] is None and episode["outcome"] == "recovered"
        assert episode["decisions"] == {"unknown": 1}


def test_member_episodes_discard_unconfirmed_recovery_across_gap(replay):
    rows = [_profile_snapshot(t) for t in range(0, 201, 10)]
    rows[0]["state"] = "DEGRADED"
    rows[0]["members"][0]["alive"] = False
    for row in rows[1:-1]:
        row["watchdog"]["phase"] = "checks"
    result = replay(rows, profile_trace=True)
    assert result["reason"] == "XGW_HEALTH_OBSERVATION_GAP"
    assert result["member_episodes"] == [] and not result["events"].get("dead_to_alive")
    assert not result["start_fresh_check"]


def test_profile_trace_stops_on_missing_assembly_data(replay):
    row = _profile_snapshot(10)
    del row["assembly"]
    result = replay([_profile_snapshot(0), row], profile_trace=True)
    assert result["reason"] == "XGW_ASSEMBLY_COUNT_UNCONFIRMED" and not result["start_fresh_check"]


def _swap_spare(row):
    leaving = row["members"][0]
    row["members"][0] = dict(row["spares"][0], alive=True)
    row["spares"][0] = leaving


def test_swap_trace_keeps_checkpoint_change_even_if_composition_returns(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30)]
    rows[1]["watchdog"]["phase"] = "checks"
    rows[1]["assembly"]["state"] = "building"
    rows[1]["members"][0]["fingerprint"] = "private-unseen"
    result = replay(rows, swap_trace=True)
    assert result["status"] == "OBSERVED" and not result["start_fresh_check"]
    assert result["last"]["elapsed_s"] == 20 and result["roster_transitions"] == []
    change, returned = result["swap_attempts"]
    assert change["kind"] == "checkpoint" and change["assembly_state"] == "building"
    assert change["before_kind"] == "complete"
    assert change["from_us"] == 0 and change["to_us"] == 10_000_000
    assert change["added"] == change["removed"] == 1 and not change["paired"]
    assert change["from_spares"] == change["to_spares"] == 0
    assert change["next_complete"]["same_roster"] is False
    assert returned["kind"] == "complete" and returned["next_complete"] is None


def test_swap_trace_separates_paired_changes_from_unconfirmed_roles(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30, 40)]
    for row in rows[1:]:
        _swap_spare(row)
    for row in rows[2:]:
        row["members"][0]["fingerprint"] = "private-unseen"
    rows[2]["watchdog"]["phase"] = "checks"
    rows[3]["members"][0]["alive"] = None
    result = replay(rows, swap_trace=True)
    first, second = result["swap_attempts"]
    assert first["paired"] and first["from_spares"] == first["to_spares"] == 1
    assert not second["paired"] and second["from_spares"] == second["to_spares"] == 0
    assert second["next_complete"]["same_roster"] is True
    assert second["next_complete"]["members"] == {"alive": 1, "dead": 0, "unmeasured": 1}
    assert result["last"]["elapsed_s"] == 30 and not result["start_fresh_check"]


@pytest.mark.parametrize("role", ["new_member", "missing_spare", "multiple"])
def test_swap_trace_explains_rejected_exchange(replay, role):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    if role == "new_member":
        changed["members"][0]["fingerprint"] = "private-unseen"
    elif role == "missing_spare":
        changed["spares"].clear()
    else:
        changed["members"][1]["fingerprint"] = "private-second-new"
    result = replay([first, changed], swap_trace=True)
    change, = result["swap_attempts"]
    assert not change["paired"] and change["next_complete"] is None
    assert change["from_spares"] == int(role != "new_member")
    assert change["to_spares"] == int(role != "missing_spare")
    assert change["added"] == change["removed"] == (2 if role == "multiple" else 1)
    assert not result["start_fresh_check"]


def test_swap_trace_uses_all_reads_without_granting_a_quiet_window(replay):
    rows = [_profile_snapshot(t) for t in range(0, 401, 10)]
    for row in rows[10:]:
        _swap_spare(row)
    rows[10]["watchdog"]["health_observed"] = rows[9]["watchdog"]["health_observed"]
    result = replay(rows, swap_trace=True)
    change, = result["swap_attempts"]
    assert change["kind"] == "repeat" and change["paired"]
    assert change["next_complete"]["same_roster"] and result["last"]["elapsed_s"] == 400
    assert result["profile_trace_limit_s"] == 400 and not result["start_fresh_check"]


def test_swap_trace_drops_evidence_on_daemon_restart(replay):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    result = replay([first, changed], swap_trace=True, after=DAEMON._replace(pid=124))
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert result["swap_attempts"] == result["roster_transitions"] == []


def test_swap_trace_cli_is_diagnostic_only(monkeypatch, capsys):
    def observe(*, journal, swap_trace):
        assert journal and swap_trace
        return {"status": "OBSERVED", "start_fresh_check": False}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--rotation-journal", "--swap-trace"])
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == 0
    assert json.loads(capsys.readouterr().out) == {"status": "OBSERVED", "start_fresh_check": False}


@pytest.mark.parametrize("role", ["new_member", "missing_spare", "multiple"])
def test_wait_evidence_retains_rejected_checkpoint(replay, role):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    changed["watchdog"]["phase"] = "checks"
    changed["assembly"]["state"] = "building"
    if role == "new_member":
        changed["members"][0]["fingerprint"] = "private-unseen"
    elif role == "missing_spare":
        changed["spares"].clear()
    else:
        changed["members"][1]["fingerprint"] = "private-second-new"
    result = replay([first, changed, _profile_snapshot(20)], wait_for_stable_roster=True)
    assert result["reason"] == "XGW_MEMBERS_CHANGED" and not result["start_fresh_check"]
    assert result["last"]["elapsed_s"] == 10 and result["roster_resets"] == 0
    assert result["profile_activity"]["samples"] == 1
    assert result["events"].get("roster_changes", 0) == 0
    change, = result["swap_attempts"]
    assert change["kind"] == "checkpoint" and change["assembly_state"] == "building"
    assert change["from_spares"] == int(role != "new_member")
    assert change["to_spares"] == int(role != "missing_spare")
    assert change["added"] == change["removed"] == (2 if role == "multiple" else 1)
    assert not change["paired"] and change["next_complete"] is None


def test_wait_evidence_distinguishes_accepted_and_rejected_reads(replay):
    rows = [_profile_snapshot(t) for t in (0, 10, 20, 30)]
    for row in rows[1:]:
        _swap_spare(row)
    rows[1]["watchdog"]["phase"] = "checks"
    rows[3]["watchdog"]["health_observed"] = rows[2]["watchdog"]["health_observed"]
    rows[3]["members"][0]["fingerprint"] = "private-new"
    result = replay(rows, wait_for_stable_roster=True)
    accepted, rejected = result["swap_attempts"]
    assert accepted["paired"] and accepted["next_complete"]["same_roster"]
    assert rejected["kind"] == "repeat" and not rejected["paired"]
    assert result["roster_resets"] == 1 and result["last_roster_reset_s"] == 10
    assert result["reason"] == "XGW_MEMBERS_CHANGED" and not result["start_fresh_check"]


def test_wait_evidence_does_not_credit_swap_or_repeat(replay):
    rows = [_profile_snapshot(t) for t in range(0, 341, 10)]
    for row in rows[1:]:
        _swap_spare(row)
    rows[2]["watchdog"]["health_observed"] = rows[1]["watchdog"]["health_observed"]
    result = replay(rows, wait_for_stable_roster=True)
    change, = result["swap_attempts"]
    assert change["paired"] and change["next_complete"]["offset_us"] == 30_000_000
    assert result["last"]["elapsed_s"] == 330 and result["start_fresh_check"]
    assert result["profile_activity"]["current_s"] == 300


def test_wait_evidence_does_not_infer_roles_from_malformed_spares(replay):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    changed["spares"].append(changed["spares"][0])
    result = replay([first, changed], wait_for_stable_roster=True)
    assert result["reason"] == "XGW_PROFILE_ROSTER_UNCONFIRMED"
    assert result["swap_attempts"] == [] and not result["start_fresh_check"]


def test_wait_evidence_is_empty_for_an_unchanged_roster(replay):
    rows = [_profile_snapshot(t) for t in range(0, 311, 10)]
    result = replay(rows, wait_for_stable_roster=True)
    assert result["swap_attempts"] == [] and result["roster_resets"] == 0
    assert result["last"]["elapsed_s"] == 310 and result["start_fresh_check"]
    assert result["member_episodes"] == []


def test_roster_episodes_track_recurring_failures_before_quiet_period(replay):
    rows = [_profile_snapshot(t) for t in range(0, 661, 10)]
    for row in (rows[1], rows[3]):
        row["state"] = "DEGRADED"
        row["members"][0]["alive"] = False
        row["selection"] = {"spares_ok": 1, "paths": 1, "rotation_decision": "no_plan"}
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600)
    group, = result["member_episodes"]
    assert [episode["outcome"] for episode in group] == ["recovered", "recovered"]
    assert [episode["decisions"] for episode in group] == [{"no_plan": 1}, {"no_plan": 1}]
    assert result["events"]["failed_again_after_recovery"] == 1
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 640
    assert result["profile_activity"]["current_s"] == 600


def test_roster_episodes_keep_open_failure_on_timeout(replay):
    rows = [_profile_snapshot(t) for t in range(0, 61, 10)]
    for row in rows[2:]:
        row["state"] = "DEGRADED"
        row["members"][0]["alive"] = False
    rows[3]["watchdog"]["phase"] = "checks"
    result = replay(rows, wait_for_stable_roster=True)
    episode, = result["member_episodes"][0]
    assert episode["outcome"] == "open" and episode["dead_reads"] == 4
    assert episode["duration_s"] is None and episode["end_s"] is None
    assert result["reason"] == "XGW_PROFILE_QUIET_TIMEOUT" and not result["start_fresh_check"]


def test_roster_episodes_distinguish_replacement_from_recovery(replay):
    rows = [_profile_snapshot(t) for t in range(0, 341, 10)]
    rows[1]["state"] = "DEGRADED"
    rows[1]["members"][0]["alive"] = False
    for row in rows[2:]:
        _swap_spare(row)
    result = replay(rows, wait_for_stable_roster=True)
    episode, = result["member_episodes"][0]
    assert episode["outcome"] == "absent" and episode["duration_s"] is None
    assert result["roster_resets"] == 1 and result["last"]["elapsed_s"] == 330
    assert not result["events"].get("dead_to_alive") and result["start_fresh_check"]


def test_roster_episodes_do_not_cross_measurement_gaps(replay):
    rows = _completion_gap_rows(960)
    rows[10]["state"] = "DEGRADED"
    rows[10]["members"][0]["alive"] = False
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600,
                    restart_after_completion_gap=True)
    episode, = result["member_episodes"][0]
    assert episode["outcome"] == "gap" and episode["duration_s"] is None
    assert not result["events"].get("dead_to_alive")
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 950


def test_roster_episodes_discard_unverified_process_or_roster(replay):
    first, failed, changed = [_profile_snapshot(t) for t in (0, 10, 20)]
    failed["state"] = "DEGRADED"
    failed["members"][0]["alive"] = False
    changed["members"][0]["fingerprint"] = "private-unconfirmed"
    rejected = replay([first, failed, changed], wait_for_stable_roster=True)
    assert rejected["reason"] == "XGW_MEMBERS_CHANGED" and rejected["member_episodes"] == []
    restarted = replay([first, failed], wait_for_stable_roster=True, after=DAEMON._replace(pid=124))
    assert restarted["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert restarted["member_episodes"] == [] and not restarted["start_fresh_check"]


def test_member_episodes_stable_roster_requests_health_transition_timeline(replay, monkeypatch):
    rows = iter([_profile_snapshot(t) for t in range(0, 311, 10)])
    monkeypatch.setattr(watch, "RECOVERY_LIMIT", 310)
    monkeypatch.setattr(watch.window, "_read_snapshot", lambda root: next(rows))
    monkeypatch.setattr(watch.window, "daemon_identity", lambda: DAEMON)
    entry = _entry(2_005_000_000, "HEALTHY: DEGRADED → HEALTHY: private")
    monkeypatch.setattr(watch.subprocess, "run", lambda *a, **kw: SimpleNamespace(stdout=entry))
    result = watch.observe(journal=True, wait_for_stable_roster=True)
    assert result["start_fresh_check"] and "private" not in json.dumps(result)
    assert result["journal"]["counts"]["failure_timeline"] == [
        {"offset_us": 5_000_000, "event": "health_transition", "previous": "DEGRADED",
         "current": "HEALTHY"},
    ]


def test_wait_evidence_discards_swap_after_journal_restart(replay, monkeypatch):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    rows = iter([first, changed])
    monkeypatch.setattr(watch, "RECOVERY_LIMIT", 10)
    monkeypatch.setattr(watch.window, "_read_snapshot", lambda root: next(rows))
    monkeypatch.setattr(watch.window, "daemon_identity", iter([DAEMON, DAEMON, None]).__next__)
    monkeypatch.setattr(watch, "rotation_counts", lambda *_a, **_kw: {"status": "OBSERVED"})
    result = watch.observe(journal=True, wait_for_stable_roster=True)
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert result["journal"] == {"status": "SKIPPED"} and not result["start_fresh_check"]
    assert result["swap_attempts"] == [] and result["roster_resets"] == 0
    assert result["last_roster_reset_s"] is None and result["profile_activity"]["samples"] == 0


def test_stable_roster_waits_for_two_unmeasured_completions_then_full_window(replay):
    rows = [_profile_snapshot(t) for t in range(0, 431, 10)]
    for row in rows[10:]:
        _swap_spare(row)
    for row in rows[10:12]:
        row["members"][0]["alive"] = None
    result = replay(rows, wait_for_stable_roster=True)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 420
    assert result["roster_resets"] == result["events"]["roster_changes"] == 1
    assert result["last_roster_reset_s"] == 100
    assert result["blockers"]["complete"]["unmeasured"] == 2
    assert result["profile_activity"]["current_s"] == 300


def test_stable_roster_excludes_swap_and_repeated_measurement(replay):
    rows = [_profile_snapshot(t) for t in range(0, 421, 10)]
    for row in rows[10:]:
        _swap_spare(row)
    rows[11]["watchdog"]["health_observed"] = rows[10]["watchdog"]["health_observed"]
    result = replay(rows, wait_for_stable_roster=True)
    assert result["repeated"] == 1 and result["roster_resets"] == 1
    assert result["last"]["elapsed_s"] == 420 and result["start_fresh_check"]


def test_stable_roster_handles_checkpoint_without_double_reset(replay):
    rows = [_profile_snapshot(t) for t in range(0, 421, 10)]
    for row in rows[10:]:
        _swap_spare(row)
    rows[10]["watchdog"]["phase"] = "checks"
    rows[11]["watchdog"]["health_observed"] = rows[10]["watchdog"]["health_observed"]
    result = replay(rows, wait_for_stable_roster=True)
    assert result["checkpoints"] == result["roster_resets"] == 1
    assert result["last"]["elapsed_s"] == 420 and result["start_fresh_check"]


def test_stable_roster_never_combines_intervals_across_two_swaps(replay):
    rows = [_profile_snapshot(t) for t in range(0, 601, 10)]
    for row in rows[20:40]:
        _swap_spare(row)
    result = replay(rows, wait_for_stable_roster=True)
    assert result["reason"] == "XGW_PROFILE_QUIET_TIMEOUT" and not result["start_fresh_check"]
    assert result["roster_resets"] == 2 and result["last_roster_reset_s"] == 400
    assert result["profile_activity"]["longest_s"] == 190


@pytest.mark.parametrize("fault", ["new_member", "missing_spare", "cardinality", "capture"])
def test_stable_roster_rejects_unconfirmed_swaps_and_other_faults(replay, fault):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    if fault == "new_member":
        changed["members"][0]["fingerprint"] = "private-unseen"
    elif fault == "missing_spare":
        changed["spares"].clear()
    elif fault == "cardinality":
        changed["members"].pop()
    else:
        changed["capture"]["mode"] = "off"
    result = replay([first, changed], wait_for_stable_roster=True)
    expected_reason = "XGW_CAPTURE_NOT_ON" if fault == "capture" else "XGW_MEMBERS_CHANGED"
    assert result["reason"] == expected_reason
    assert result["roster_resets"] == 0 and not result["start_fresh_check"]


def test_stable_roster_discards_swap_after_daemon_restart(replay):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    result = replay([first, changed], wait_for_stable_roster=True, after=DAEMON._replace(pid=124))
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert result["roster_resets"] == 0 and result["last_roster_reset_s"] is None
    assert result["swap_attempts"] == []
    assert not result["start_fresh_check"]


def test_stable_roster_requires_opt_in_even_for_confirmed_swap(replay):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    _swap_spare(changed)
    result = replay([first, changed], wait_for_recovery=True)
    assert result["reason"] == "XGW_MEMBERS_CHANGED" and not result["start_fresh_check"]
    assert "roster_resets" not in result


def test_stable_roster_cli_uses_only_passive_observation(monkeypatch, capsys):
    def observe(*, journal, wait_for_stable_roster, roster_quiet_s, restart_after_completion_gap):
        assert journal and wait_for_stable_roster and roster_quiet_s is None
        assert not restart_after_completion_gap
        return {"status": "BLOCKED", "start_fresh_check": False}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(
        sys, "argv", ["health-watch", "--rotation-journal", "--wait-for-stable-roster"]
    )
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == 3
    assert json.loads(capsys.readouterr().out) == {"status": "BLOCKED", "start_fresh_check": False}


def test_roster_quiet_restarts_after_repeated_loss_of_same_member(replay):
    rows = [_profile_snapshot(t) for t in range(0, 1241, 10)]
    since = rows[0]["since"]
    for index, row in enumerate(rows):
        if index in (1, 2, 61, 62):
            since = row["updated"]
        row["since"] = since
        if index in (1, 61):
            row["state"] = "DEGRADED"
            row["members"][0]["alive"] = False
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 1230
    assert result["events"]["failed_again_after_recovery"] == 1
    assert result["profile_activity"]["unavailable_distinct"] == 1
    activity = result["profile_activity"]
    assert activity["current_s"] == activity["required_s"] == 600
    assert result["roster_resets"] == 0


def test_roster_quiet_needs_new_completion_after_extended_interval(replay):
    rows = [_profile_snapshot(t) for t in range(0, 631, 10)]
    rows[61]["watchdog"]["phase"] = "checks"
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 620
    assert result["last"]["kind"] == "complete" and result["profile_activity"]["current_s"] == 610


def test_roster_quiet_does_not_open_preflight_on_short_series(replay):
    rows = [_profile_snapshot(t) for t in range(0, 601, 10)]
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600)
    assert not result["start_fresh_check"] and result["reason"] == "XGW_PROFILE_QUIET_TIMEOUT"
    assert result["profile_quiet_limit_s"] == 600 and result["completed"] == 61
    assert result["profile_activity"]["current_s"] == 590
    assert result["profile_activity"]["required_s"] == 600


def test_roster_quiet_keeps_requested_threshold_after_process_change(replay):
    rows = [_profile_snapshot(t) for t in range(0, 621, 10)]
    result = replay(
        rows, wait_for_stable_roster=True, roster_quiet_s=600, after=DAEMON._replace(pid=124)
    )
    assert not result["start_fresh_check"]
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert result["profile_activity"]["required_s"] == 600
    assert result["profile_activity"]["current_s"] == 0


def test_roster_quiet_cli_only_extends_stable_roster_wait(monkeypatch, capsys):
    def observe(*, journal, wait_for_stable_roster, roster_quiet_s, restart_after_completion_gap):
        assert journal and wait_for_stable_roster and not restart_after_completion_gap
        return {"status": "OBSERVED", "start_fresh_check": True, "required_s": roster_quiet_s}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(watch, "observe", observe)
    for mode, value in (("--profile-trace", "600"), ("--wait-for-stable-roster", "299"),
                        ("--wait-for-stable-roster", "5391"), ("--wait-for-stable-roster", "5400")):
        monkeypatch.setattr(sys, "argv", ["health-watch", mode, "--roster-quiet-seconds", value])
        with pytest.raises(SystemExit) as exc:
            watch.main()
        assert exc.value.code == 2
    for seconds in (300, 600, 5390):
        monkeypatch.setattr(
            sys, "argv", ["health-watch", "--rotation-journal", "--wait-for-stable-roster",
                          "--roster-quiet-seconds", str(seconds)]
        )
        assert watch.main() == 0
        result = json.loads(capsys.readouterr().out)
        assert result["start_fresh_check"] and result["required_s"] == seconds


def _completion_gap_rows(end, *, resume=340):
    rows = [_profile_snapshot(t) for t in range(0, end + 1, 10)]
    for row in rows[11:resume // 10]:
        row["watchdog"]["phase"] = "checks"
    return rows


def test_completion_gap_does_not_count_checkpoints_as_quiet_time(replay):
    rows = _completion_gap_rows(960)
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600)
    assert result["reason"] == "XGW_HEALTH_OBSERVATION_GAP" and not result["start_fresh_check"]
    assert result["events"]["completion_gaps"] == 1 and result["checkpoints"] == 23
    assert result["completion_gaps"] == [
        {"before_s": 100, "after_s": 340, "read_gap_s": 240, "measurement_gap_s": 240},
    ]
    assert result["last"]["elapsed_s"] == 950 and result["profile_activity"]["current_s"] == 600


def test_completion_gap_restart_requires_fresh_interval_after_recovery(replay):
    result = replay(_completion_gap_rows(960), wait_for_stable_roster=True, roster_quiet_s=600,
                    restart_after_completion_gap=True)
    assert result["status"] == "OBSERVED" and result["start_fresh_check"]
    assert result["events"]["completion_gaps"] == 1 and result["profile_activity"]["resets"] == 1
    assert result["last"]["elapsed_s"] == 950 and result["last"]["kind"] == "complete"
    assert result["profile_activity"]["current_s"] == 600 and not result["roster_resets"]


def test_completion_gap_restart_blocks_short_tail_and_stale_checkpoints(replay):
    for end, expected in ((310, 0), (940, 590)):
        result = replay(_completion_gap_rows(end), wait_for_stable_roster=True, roster_quiet_s=600,
                        restart_after_completion_gap=True)
        assert result["reason"] == "XGW_PROFILE_QUIET_TIMEOUT" and not result["start_fresh_check"]
        assert result["profile_activity"]["current_s"] == expected


def test_completion_gap_restart_discards_both_interrupted_intervals(replay):
    rows = _completion_gap_rows(1340)
    for row in rows[51:73]:
        row["watchdog"]["phase"] = "checks"
    result = replay(rows, wait_for_stable_roster=True, roster_quiet_s=600,
                    restart_after_completion_gap=True)
    assert result["events"]["completion_gaps"] == 2 and result["profile_activity"]["resets"] == 2
    assert [gap["after_s"] for gap in result["completion_gaps"]] == [340, 730]
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 1340


def test_completion_gap_boundary_and_untrusted_clock(replay):
    result = replay(_completion_gap_rows(620, resume=280), wait_for_stable_roster=True,
                    roster_quiet_s=600, restart_after_completion_gap=True)
    assert result["start_fresh_check"] and not result["completion_gaps"]
    assert result["last"]["elapsed_s"] == 610
    blocked = replay(_completion_gap_rows(960), wait_for_stable_roster=True, roster_quiet_s=600,
                     restart_after_completion_gap=True, gap=True)
    assert blocked["reason"] == "OBSERVATION_CLOCK_GAP" and not blocked["start_fresh_check"]


def test_completion_gap_restart_cli_only_for_stable_roster(monkeypatch, capsys):
    def observe(*, journal, wait_for_stable_roster, roster_quiet_s, restart_after_completion_gap):
        assert journal and wait_for_stable_roster
        assert roster_quiet_s == 600 and restart_after_completion_gap
        return {"status": "BLOCKED", "start_fresh_check": False}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(watch, "observe", observe)
    monkeypatch.setattr(
        sys, "argv", ["health-watch", "--profile-trace", "--restart-after-completion-gap"]
    )
    with pytest.raises(SystemExit) as exc:
        watch.main()
    assert exc.value.code == 2
    monkeypatch.setattr(
        sys, "argv", ["health-watch", "--rotation-journal", "--wait-for-stable-roster",
                      "--roster-quiet-seconds", "600", "--restart-after-completion-gap"]
    )
    assert watch.main() == 3 and not json.loads(capsys.readouterr().out)["start_fresh_check"]


def test_recovery_wait_starts_after_healthy_state_transition(replay):
    rows = [_profile_snapshot(t) for t in range(0, 331, 10)]
    for row in rows[:2]:
        row["state"] = "DEGRADED"
        row["members"][0]["alive"] = False
    for row in rows[2:]:
        row["since"] = 2020
    result = replay(rows, wait_for_recovery=True)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 330
    assert result["events"] == {"dead_to_alive": 1}
    assert result["profile_activity"]["current_s"] == 300


def test_recovery_wait_restarts_on_checkpoint_and_requires_new_measurement(replay):
    rows = [_profile_snapshot(t) for t in range(0, 471, 10)]
    rows[15]["watchdog"]["phase"] = "checks"
    rows[15]["members"][0]["alive"] = False
    rows[16]["watchdog"]["health_observed"] = rows[15]["watchdog"]["health_observed"]
    result = replay(rows, wait_for_recovery=True)
    assert result["checkpoint_failures"] == {"alive": 1, "pending": 0}
    assert result["profile_activity"]["resets"] == 1
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 470


def test_recovery_wait_restarts_on_explicit_null(replay):
    rows = [_profile_snapshot(t) for t in range(0, 421, 10)]
    rows[11]["members"][0]["alive"] = None
    result = replay(rows, wait_for_recovery=True)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 420
    assert result["profile_activity"]["resets"] == 1


def test_recovery_wait_excludes_spare_profile_and_hidden_build_changes(replay):
    rows = [_profile_snapshot(t) for t in range(0, 601, 10)]
    for row in rows[10:]:
        row["spares"][0]["profile"] = "private-alternate"
    for row in rows[29:]:
        row["assembly"]["builds"] += 1
    result = replay(rows, wait_for_recovery=True)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 600
    assert result["profile_activity"]["resets"] == 2
    assert result["profile_activity"]["changes"] == {"spares": 1}


def test_recovery_wait_does_not_combine_short_intervals(replay):
    rows = [_profile_snapshot(t) for t in range(0, 601, 10)]
    for row in rows[20::20]:
        row["state"] = "DEGRADED"
        row["members"][0]["alive"] = False
    result = replay(rows, wait_for_recovery=True)
    assert result["reason"] == "XGW_PROFILE_QUIET_TIMEOUT" and not result["start_fresh_check"]
    assert result["profile_activity"]["longest_s"] == 180
    assert result["profile_activity"]["resets"] == 3


@pytest.mark.parametrize(("fault", "reason"), [
    ("capture", "XGW_CAPTURE_NOT_ON"),
    ("missing", "XGW_MEMBERS_UNMEASURED"),
    ("unknown", "XGW_ASSEMBLY_IDLE_UNCONFIRMED"),
    ("roster", "XGW_MEMBERS_CHANGED"),
    ("regression", "XGW_HEALTH_STATE_CHANGED"),
])
def test_recovery_wait_stops_on_unconfirmed_state(replay, fault, reason):
    first, row = _profile_snapshot(0), _profile_snapshot(10)
    row["state"] = "DEGRADED"
    row["members"][0]["alive"] = False
    if fault == "capture":
        row["capture"]["mode"] = "off"
    elif fault == "missing":
        del row["members"][1]["alive"]
    elif fault == "unknown":
        row["assembly"]["state"] = "unknown"
    elif fault == "roster":
        row["members"][1]["fingerprint"] = "private-new"
    else:
        first["since"] = 1900
        row["since"] = 1800
    result = replay([first, row], wait_for_recovery=True)
    assert result["reason"] == reason and not result["start_fresh_check"]


def test_recovery_wait_rejects_process_change_after_quiet_interval(replay):
    rows = [_profile_snapshot(t) for t in range(0, 311, 10)]
    result = replay(rows, wait_for_recovery=True, after=DAEMON._replace(pid=124))
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert not result["start_fresh_check"] and result["profile_activity"]["samples"] == 0


def test_profile_quiet_requires_full_measurement_span(replay):
    rows = [_profile_snapshot(t) for t in range(0, 331, 10)]
    rows[31]["watchdog"]["phase"] = "checks"
    result = replay(rows, wait_for_profile_quiet=True)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 320
    assert result["profile_activity"]["current_s"] == 310
    assert result["profile_activity"]["builds"] == 0


def test_profile_quiet_discards_build_missed_between_snapshots(replay):
    rows = [_profile_snapshot(t) for t in range(0, 471, 10)]
    for row in rows[15:]:
        row["assembly"]["builds"] = 11
    result = replay(rows, wait_for_profile_quiet=True)
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 460
    assert result["profile_activity"]["builds"] == result["profile_activity"]["resets"] == 1


def test_profile_quiet_counts_distinct_nodes_without_disclosing_keys(replay):
    rows = [_profile_snapshot(t) for t in range(0, 351, 10)]
    rows[2]["spares"][0]["profile"] = "private-alternate"
    for row in rows[4:]:
        row["members"][0]["profile"] = "private-alternate"
    result = replay(rows, wait_for_profile_quiet=True)
    activity = result["profile_activity"]
    assert activity["changes"] == {"members": 1, "spares": 2}
    assert activity["distinct"] == {"members": 1, "spares": 1}
    assert result["start_fresh_check"] and result["last"]["elapsed_s"] == 350


def test_profile_quiet_does_not_accumulate_intervals(replay):
    rows = [_profile_snapshot(t) for t in range(0, 601, 10)]
    for index, row in enumerate(rows):
        if index % 15 == 14:
            row["assembly"]["state"] = "ready"
    result = replay(rows, wait_for_profile_quiet=True)
    assert not result["start_fresh_check"] and result["reason"] == "XGW_PROFILE_QUIET_TIMEOUT"
    assert result["profile_activity"]["longest_s"] == 130
    assert result["profile_activity"]["resets"] == 4


@pytest.mark.parametrize(("fault", "reason"), [
    ("regression", "XGW_ASSEMBLY_COUNT_UNCONFIRMED"),
    ("duplicate", "XGW_PROFILE_ROSTER_UNCONFIRMED"),
    ("missing", "XGW_PROFILE_UNCONFIRMED"),
])
def test_profile_quiet_rejects_unconfirmed_activity(replay, fault, reason):
    row = _profile_snapshot(10)
    if fault == "regression":
        row["assembly"]["builds"] = 9
    elif fault == "duplicate":
        row["spares"][0]["fingerprint"] = row["members"][0]["fingerprint"]
    else:
        del row["spares"][0]["profile"]
    result = replay([_profile_snapshot(0), row], wait_for_profile_quiet=True)
    assert result["reason"] == reason and not result["start_fresh_check"]


def test_profile_quiet_discards_activity_across_process_change(replay):
    rows = [_profile_snapshot(0), _profile_snapshot(10)]
    rows[1]["spares"][0]["profile"] = "private-alternate"
    result = replay(rows, wait_for_profile_quiet=True, after=DAEMON._replace(pid=124))
    assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    assert result["profile_activity"]["samples"] == 0 and not result["profile_activity"]["changes"]


def test_profile_quiet_stops_on_member_failure(replay):
    row = _profile_snapshot(10)
    row["members"][0]["alive"] = False
    row["state"] = "DEGRADED"
    result = replay([_profile_snapshot(0), row, _profile_snapshot(20)], wait_for_profile_quiet=True)
    assert result["reason"] == "XGW_GATEWAY_NOT_HEALTHY" and not result["start_fresh_check"]
    assert result["last"]["elapsed_s"] == 10


def test_idle_start_waits_for_distinct_completion_after_assembly(replay):
    rows = [snapshot(t) for t in range(0, 80, 10)]
    for row, state in zip(rows, ("queued", "building", "ready"), strict=False):
        row["assembly"]["state"] = state
    rows[3]["watchdog"]["health_observed"] = 520
    rows[4]["watchdog"]["phase"] = "checks"
    data = replay(rows, wait_for_idle_start=True)
    assert data["start_fresh_check"] and data["last"]["elapsed_s"] == 50
    assert data["repeated"] == data["checkpoints"] == 1
    assert data["last"]["kind"] == "complete" and not data["last"]["issues"]


def test_idle_start_cannot_credit_initial_idle_snapshot(replay):
    rows = [snapshot(t) for t in (0, 10, 20)]
    rows[1]["watchdog"]["health_observed"] = 500
    data = replay(rows, wait_for_idle_start=True)
    assert data["start_fresh_check"] and data["last"]["elapsed_s"] == 20
    assert data["repeated"] == 1


def test_idle_start_stops_at_bound_if_still_busy(replay):
    rows = [snapshot(t) for t in range(0, 601, 10)]
    for row in rows:
        row["assembly"]["state"] = "ready"
    data = replay(rows, wait_for_idle_start=True)
    assert data["idle_start_limit_s"] == data["last"]["elapsed_s"] == 600
    assert data["reason"] == "XGW_IDLE_START_TIMEOUT" and not data["start_fresh_check"]


@pytest.mark.parametrize(("fault", "reason"), [
    ("dead", "XGW_GATEWAY_NOT_HEALTHY"),
    ("unmeasured", "XGW_MEMBERS_UNMEASURED"),
    ("unknown", "XGW_ASSEMBLY_IDLE_UNCONFIRMED"),
    ("roster", "XGW_MEMBERS_CHANGED"),
    ("since", "XGW_HEALTH_STATE_CHANGED"),
])
def test_idle_start_stops_on_other_changes(replay, fault, reason):
    row = _dead(10, checkpoint=True) if fault == "dead" else snapshot(10)
    row["assembly"]["state"] = "ready"
    if fault == "unmeasured":
        row["members"][0]["alive"] = None
    elif fault == "unknown":
        row["assembly"]["state"] = "unknown"
    elif fault == "roster":
        row["members"][0]["fingerprint"] = "private-replacement"
    elif fault == "since":
        row["since"] = 1510
    data = replay([snapshot(0), row, snapshot(20)], wait_for_idle_start=True)
    assert data["reason"] == reason and not data["start_fresh_check"]
    assert data["last"]["elapsed_s"] == 10


def test_replay_advances_virtual_time_in_exact_ten_second_steps(replay):
    ticks = range(0, 1201, 10)
    data = replay([snapshot(t) for t in ticks])
    assert data["status"] == "OBSERVED" and data["start_fresh_check"]
    assert data["completed"] == len(ticks)
    assert [row["elapsed_s"] for row in data["samples"]] == list(ticks)
    assert all(row["age_s"] == row["measurement_age_s"] == 0 for row in data["samples"])


def _dead(t, *, checkpoint=False, since=2000):
    row = snapshot(t)
    row["state"] = "DEGRADED"
    row["members"][0].update(alive=False, dead_since=since)
    row["selection"] = {"spares_ok": 1, "paths": 1, "rotation_decision": "no_plan"}
    row["spares"] = [{"verdict": "OK", "name": "private-address"}]
    if checkpoint:
        row["watchdog"]["phase"] = "checks"
    return row


@pytest.mark.parametrize(("selection", "bucket"), [
    ({}, "unknown"),
    ({"spares_ok": 0}, "no_spares"),
    ({"spares_ok": 0, "paths": 1}, "unknown"),
    ({"spares_ok": True, "paths": 1}, "unknown"),
    ({"spares_ok": 41, "paths": 32, "other_paths": 31}, "unknown"),
    ({"spares_ok": 40, "paths": 0}, "unknown"),
    ({"spares_ok": 40, "paths": 32}, "paths_only"),
    ({"spares_ok": 40, "paths": 32, "other_paths": 33}, "unknown"),
    ({"spares_ok": 40, "paths": 32, "other_paths": 0}, "shared_paths_only"),
    ({"spares_ok": 40, "paths": 32, "other_paths": 31}, "different_path"),
])
def test_no_plan_evidence_distinguishes_reported_supply(replay, selection, bucket):
    row = _dead(10, since=2003.1)
    row["spares"] = [{"verdict": "OK", "name": "private-address"} for _ in range(40)]
    row["selection"] = dict(selection, rotation_decision="no_plan", note="private-note")
    report = replay([snapshot(0), row])
    assert not report["start_fresh_check"]
    assert report["no_plan_evidence"] == {
        "completions": 1, "dead_member_readings": 1, "multi_dead_completions": 0,
        "reserve": {bucket: 1}, "fully_aged_completions": 1, "max_fully_measured_age_s": 6.9,
    }


def test_no_plan_evidence_counts_shared_completion_once(replay):
    rows = [_dead(t) for t in (0, 10, 20)]
    rows[1]["members"][1].update(alive=False, dead_since=2007)
    rows[1]["selection"]["other_paths"] = 0
    rows[2]["members"][0]["alive"] = True
    rows[2]["members"][1].update(alive=False, dead_since=2007)
    report = replay(rows)
    assert report["no_plan_evidence"] == {
        "completions": 3, "dead_member_readings": 4, "multi_dead_completions": 1,
        "reserve": {"paths_only": 2, "shared_paths_only": 1},
        "fully_aged_completions": 3, "max_fully_measured_age_s": 13,
    }


def test_no_plan_evidence_uses_only_distinct_completions(replay):
    repeat = _dead(10)
    repeat["updated"] = 2020
    repeat["selection"]["spares_ok"] = 0
    report = replay([_dead(0, checkpoint=True), _dead(10), repeat, snapshot(30)])
    evidence = report["no_plan_evidence"]
    assert evidence["completions"] == 1 and evidence["reserve"] == {"paths_only": 1}
    assert evidence["max_fully_measured_age_s"] == 10
    assert report["start_fresh_check"] and report["checkpoint_failures"]["dead"] == 1


@pytest.mark.parametrize("since", [None, 2011, True, "private-value"])
def test_no_plan_evidence_separates_partial_age_coverage(replay, since):
    row = _dead(10)
    row["members"][1].update(alive=False, dead_since=since)
    evidence = replay([snapshot(0), row])["no_plan_evidence"]
    assert evidence["dead_member_readings"] == 2 and evidence["multi_dead_completions"] == 1
    assert evidence["fully_aged_completions"] == 0 and evidence["max_fully_measured_age_s"] is None


def test_no_plan_evidence_skips_other_decisions_and_live_members(replay):
    healthy = snapshot(0)
    healthy["selection"] = {"rotation_decision": "no_plan"}
    row = _dead(10)
    row["selection"]["rotation_decision"] = "rescan_requested"
    report = replay([healthy, row])
    assert report["completed_decisions"] == {"no_plan": 1, "rescan_requested": 1}
    assert report["no_plan_evidence"]["completions"] == 0
    assert not report["no_plan_evidence"]["reserve"] and not report["start_fresh_check"]


def test_no_plan_evidence_discards_data_after_daemon_change(replay):
    report = replay([_dead(0), _dead(10)], after=DAEMON._replace(pid=987))
    assert report["status"] == "BLOCKED" and not report["start_fresh_check"]
    assert report["no_plan_evidence"]["completions"] == 0
    assert report["no_plan_evidence"]["max_fully_measured_age_s"] is None


@pytest.mark.parametrize(("age", "band"), [
    (0, "below"), (6.9, "below"), (287, "below"), (899.9, "below"),
    (900, "boundary"), (900.1, "reached"), (1800, "reached"),
])
def test_no_plan_delay_reference_uses_rounded_status_age(replay, age, band):
    row = _dead(10, since=2010 - age)
    row["selection"]["other_paths"] = 1
    result = replay([snapshot(0), row])
    assert result["no_plan_default_delay"] == {
        "reference_s": 900, "completions": {band: 1}, "different_path": {band: 1},
    }
    assert not result["start_fresh_check"]


@pytest.mark.parametrize("delay", [-1, None, True, 900.5])
def test_no_plan_delay_reference_rejects_non_integer_or_negative_delay(delay):
    with pytest.raises(ValueError, match="invalid reference delay"):
        watch.compare_no_plan_delay([], delay)


def test_no_plan_delay_reference_zero_delay_includes_zero_age(replay):
    report = replay([_dead(0)])
    assert watch.compare_no_plan_delay(report["samples"], 0)["completions"] == {"reached": 1}
    assert report["no_plan_default_delay"]["completions"] == {"below": 1}


def test_no_plan_delay_reference_does_not_infer_member_age_from_another(replay):
    row = _dead(10, since=1000)
    row["members"][1].update(alive=False, dead_since=None)
    row["selection"]["other_paths"] = 1
    report = replay([_dead(0), row])
    assert report["no_plan_default_delay"] == {
        "reference_s": 900, "completions": {"below": 1, "unknown": 1},
        "different_path": {"unknown": 1},
    }
    assert report["no_plan_evidence"]["dead_member_readings"] == 3


def test_no_plan_delay_reference_keeps_path_evidence_in_the_same_read(replay):
    early, late = _dead(0), _dead(10, since=1000)
    early["selection"]["other_paths"] = 1
    late["selection"]["other_paths"] = 0
    report = replay([early, late])
    assert report["no_plan_default_delay"] == {
        "reference_s": 900, "completions": {"below": 1, "reached": 1},
        "different_path": {"below": 1},
    }
    assert not report["start_fresh_check"]


def test_no_plan_delay_reference_skips_incomplete_and_duplicate_reads(replay):
    report = replay([_dead(0, checkpoint=True), _dead(10), _dead(10), snapshot(30)])
    assert report["no_plan_default_delay"]["completions"] == {"below": 1}
    assert report["start_fresh_check"] and report["completed"] == 2


@pytest.mark.parametrize(("state", "band"), [
    ("DEGRADED", "below"), ("ALL_DEAD", "emergency"), ("RESERVE", "emergency"),
    ("HEALTHY", "exception"), ("LEAK", "exception"), ("WAN_DOWN", "unknown"),
    ("XRAY_DOWN", "unknown"), ("PROBE_TARGET_UNREACHABLE", "unknown"),
    ("fixture-private", "unknown"), (None, "unknown"),
])
def test_no_plan_context_classifies_only_ordinary_readings(replay, state, band):
    report = replay([_dead(0)])
    row, = report["samples"]
    row["state"] = state
    row["rotation"]["other_eligible_paths"] = 1
    assert watch.compare_no_plan_delay([row], 900) == {
        "reference_s": 900, "completions": {band: 1}, "different_path": {band: 1},
    }


@pytest.mark.parametrize("state", ["RESERVE", "ALL_DEAD"])
def test_no_plan_context_emergency_does_not_depend_on_age(replay, state):
    row = _dead(0, since=None)
    row["state"] = state
    report = replay([row])
    assert report["no_plan_evidence"]["fully_aged_completions"] == 0
    assert report["no_plan_default_delay"]["completions"] == {"emergency": 1}
    assert not report["start_fresh_check"]


def test_no_plan_context_does_not_transfer_another_states_path(replay):
    first, second = _dead(0), _dead(10, since=1000)
    first["state"] = "RESERVE"
    first["selection"]["other_paths"] = 1
    second["selection"]["other_paths"] = 0
    report = replay([first, second])
    assert report["no_plan_default_delay"] == {
        "reference_s": 900, "completions": {"emergency": 1, "reached": 1},
        "different_path": {"emergency": 1},
    }
    assert report["no_plan_evidence"]["completions"] == 2


def test_no_plan_context_excludes_grace_and_incomplete_readings(replay):
    grace = _dead(0)
    grace["state"] = "RESERVE"
    grace["selection"]["rotation_decision"] = "reserve_grace"
    sample = _dead(20)
    sample["state"] = "RESERVE"
    report = replay([grace, _dead(10, checkpoint=True), sample, sample])
    assert report["no_plan_default_delay"]["completions"] == {"emergency": 1}
    assert not report["start_fresh_check"]


def test_observation_counts_natural_recovery_and_recurrence(replay):
    rows = [snapshot(0), _dead(10, checkpoint=True), _dead(10), _dead(10), snapshot(40),
            _dead(50, since=2049.5), snapshot(60)]
    rows[3]["updated"] = 2030
    rows[4]["members"].reverse()
    result = replay(rows)
    assert result["status"] == "OBSERVED" and result["start_fresh_check"]
    assert result["completed_states"] == {"HEALTHY": 3, "DEGRADED": 2}
    assert result["completed_decisions"] == {"unknown": 3, "no_plan": 2}
    assert (result["completed"], result["checkpoints"], result["repeated"]) == (5, 1, 1)
    assert result["events"] == {
        "alive_to_dead": 2, "dead_to_alive": 2, "failed_again_after_recovery": 1,
    }
    assert result["samples"][1]["rotation"]["decision"] is None
    assert result["samples"][5]["rotation"]["oldest_dead_s"] == 0.5
    assert result["samples"][5]["rotation"]["eligible_spares"] == 1


def test_checkpoint_failure_can_clear_before_completion(replay):
    row = _dead(10, checkpoint=True)
    row["assembly"]["state"] = "ready"
    result = replay([snapshot(0), row, snapshot(20)])
    assert result["checkpoint_failures"] == {"alive": 1, "pending": 0}
    assert result["events"] == {} and result["completed_states"] == {"HEALTHY": 2}


def test_checkpoint_reads_count_one_failure_per_member_until_completion(replay):
    first = _dead(10, checkpoint=True)
    second = _dead(20, checkpoint=True)
    second["members"][1]["alive"] = False
    complete = _dead(30)
    complete["members"].reverse()
    result = replay([snapshot(0), first, second, complete])
    assert result["checkpoint_failures"] == {"alive": 1, "dead": 1, "pending": 0}
    assert result["events"] == {"alive_to_dead": 1}
    assert not result["start_fresh_check"]


@pytest.mark.parametrize("outcome", ["removed", "unmeasured"])
def test_checkpoint_failure_does_not_infer_recovery(replay, outcome):
    complete = snapshot(20)
    if outcome == "removed":
        complete["members"][0]["fingerprint"] = "private-replacement"
    else:
        complete["members"][0]["alive"] = None
    result = replay([snapshot(0), _dead(10, checkpoint=True), complete])
    assert result["checkpoint_failures"] == {outcome: 1, "pending": 0}
    assert "dead_to_alive" not in result["events"]


def test_checkpoint_failure_cannot_cross_completion_gap(replay):
    rows = [snapshot(0), _dead(10, checkpoint=True)]
    for t in range(20, 190, 10):
        row = snapshot(t)
        row["watchdog"]["phase"] = "checks"
        rows.append(row)
    result = replay([*rows, snapshot(190)])
    assert result["checkpoint_failures"] == {"gap": 1, "pending": 0}
    assert result["reason"] == "XGW_HEALTH_OBSERVATION_GAP"


def test_repeat_cannot_resolve_checkpoint_failure(replay):
    repeat = snapshot(20)
    repeat["watchdog"]["health_observed"] = 500
    checkpoint = _dead(10, checkpoint=True)
    checkpoint["watchdog"]["health_observed"] = 500
    result = replay([snapshot(0), checkpoint, repeat])
    assert result["checkpoint_failures"] == {"pending": 1}
    assert result["repeated"] == 1 and not result["start_fresh_check"]


def test_changes_are_not_counted_as_recoveries(replay):
    replacement = snapshot(10)
    # Same text but a tag fallback is not the previous fingerprint.
    replacement["members"][0] = {"tag": "private-first", "alive": True}
    result = replay([_dead(0), replacement])
    assert result["events"] == {"roster_changes": 1, "removed_while_dead": 1}


def test_unknown_measurement_breaks_continuity(replay):
    unknown = snapshot(10)
    unknown["members"][0]["alive"] = None
    data = replay([_dead(0), unknown, snapshot(20), _dead(30)])
    assert data["events"] == {"alive_to_dead": 1}
    assert data["samples"][1]["members"]["unmeasured"] == 1
    assert data["last"]["state"] == "DEGRADED" and not data["start_fresh_check"]


def test_complete_series_of_failures_is_diagnostic_only(replay):
    result = replay([_dead(t) for t in range(0, 1201, 10)])
    assert result["completed"] == 121 and result["status"] == "OBSERVED"
    assert result["last"]["rotation"]["oldest_dead_s"] == 1200
    assert not result["start_fresh_check"] and not result["events"]


@pytest.mark.parametrize("event", ["checkpoint", "rewrite", "roster", "unmeasured", "assembly"])
def test_a_recent_complete_cannot_hide_a_later_problem(replay, event):
    row = snapshot(10)
    row["watchdog"]["phase"] = "checks"
    if event == "checkpoint":
        row = _dead(10, checkpoint=True)
    elif event == "rewrite":
        row["watchdog"].update(phase="complete", health_observed=500, tick_failed_at=2010)
    elif event == "roster":
        row["members"][0]["fingerprint"] = "private-other"
    elif event == "unmeasured":
        row["members"][0]["alive"] = 1
    else:
        row["assembly"]["state"] = "building"
    observed = replay([snapshot(0), row])
    assert observed["completed"] == 1 and not observed["start_fresh_check"]


def test_normal_checkpoint_does_not_count_or_block_fresh_check(replay):
    row = snapshot(10)
    row["watchdog"]["phase"] = "checks"
    data = replay([snapshot(0), row])
    assert data["completed"] == 1 and data["start_fresh_check"]
    assert data["last"]["kind"] == "checkpoint" and data["last_complete"]["elapsed_s"] == 0


@pytest.mark.parametrize(("problem", "reason"), [
    ("missing", "XGW_SNAPSHOT_UNREADABLE"),
    ("invalid", "XGW_WATCHDOG_UNCONFIRMED"),
    ("future", "XGW_SNAPSHOT_NOT_FRESH"),
    ("old", "XGW_HEALTH_OBSERVATION_NOT_FRESH"),
    ("previous", "XGW_DAEMON_SNAPSHOT_UNCONFIRMED"),
    ("regression", "XGW_HEALTH_TIME_REGRESSED"),
    ("duplicate", "XGW_MEMBER_IDENTITIES_UNCONFIRMED"),
    ("no-key", "XGW_MEMBER_IDENTITIES_UNCONFIRMED"),
    ("empty", "XGW_MEMBER_IDENTITIES_UNCONFIRMED"),
    ("schedule", "OBSERVATION_CLOCK_GAP"),
])
def test_invalid_or_discontinuous_evidence_blocks_recheck(replay, problem, reason):
    row = snapshot(10)
    if problem == "missing":
        row = None
    elif problem == "invalid":
        row["watchdog"]["phase"] = "private-unrecognized"
    elif problem == "future":
        row["updated"] = 2011
    elif problem == "old":
        row["watchdog"]["health_observed"] = 300
    elif problem == "previous":
        row["daemon"] = False
    elif problem == "regression":
        row["watchdog"]["health_observed"] = 499
    elif problem == "duplicate":
        row["members"].append(row["members"][0])
    elif problem == "no-key":
        row["members"] = [{"alive": True}]
    elif problem == "empty":
        row["members"] = []
    data = replay([snapshot(0), row], gap=problem == "schedule")
    assert data["reason"] == reason and not data["start_fresh_check"]
    assert data["status"] == "BLOCKED"


@pytest.mark.parametrize(("mode", "reason"), [
    ("none", "NO_COMPLETED_MEASUREMENTS"),
    ("late", "NO_RECENT_COMPLETED_MEASUREMENT"),
    ("gap", "XGW_HEALTH_OBSERVATION_GAP"),
])
def test_watchdog_checkpoints_cannot_fill_a_long_gap(replay, mode, reason):
    rows = [_dead(t, checkpoint=True) for t in range(0, 201, 10)]
    if mode != "none":
        rows[0] = _dead(0)
    if mode == "gap":
        rows[-1] = snapshot(200)
    result = replay(rows)
    assert result["reason"] == reason and not result["start_fresh_check"]
    assert not result["events"].get("dead_to_alive")


@pytest.mark.parametrize("before", [None, DAEMON])
def test_unconfirmed_or_changed_daemon_discards_cross_process_evidence(replay, before):
    result = replay([_dead(0), snapshot(10)], before=before, after=DAEMON._replace(pid=124))
    assert result["status"] == "BLOCKED" and not result["samples"] and not result["events"]


def test_journal_filters_by_process_and_time_and_never_echoes_text(monkeypatch):
    def row(stamp, invocation=DAEMON.invocation):
        return json.dumps({"_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": invocation,
                           "__REALTIME_TIMESTAMP": str(stamp),
                           "MESSAGE": "rotation: замена участников: private-address"}).encode()

    def read(cmd, **kwargs):
        assert cmd[0] == "journalctl" and "_SYSTEMD_UNIT=xgw.service" in cmd
        assert "--since=@10" in cmd and "--until=@21" in cmd and kwargs["timeout"] == 15
        return SimpleNamespace(stdout=b"\n".join([
            row(10_000_000), row(19_999_999, "b" * 32), row(20_000_000),
        ]))

    monkeypatch.setattr(watch.subprocess, "run", read)
    report = watch.rotation_counts(DAEMON.invocation, 10, 20)
    assert report["status"] == "OBSERVED"
    assert report["counts"]["events"]["rotation_committed"] == 1
    assert "private" not in json.dumps(report) and DAEMON.invocation not in json.dumps(report)


@pytest.mark.parametrize(("body", "reason"), [
    (None, "UNAVAILABLE"), (b"", "NO_VISIBLE_RECORDS"), (b"bad", "INCOMPLETE"),
    (b"{}\n" * 2001, "TRUNCATED"),
])
def test_unavailable_journal_is_not_zero_events(monkeypatch, body, reason):
    def read(*args, **kwargs):
        if body is None:
            raise subprocess.TimeoutExpired("private", 15)
        return SimpleNamespace(stdout=body)

    monkeypatch.setattr(watch.subprocess, "run", read)
    assert watch.rotation_counts(DAEMON.invocation, 10, 20) == {"status": reason}


@pytest.mark.parametrize("after", [DAEMON, None], ids=["stable", "restarted"])
def test_roster_trace_journal_uses_same_origin_and_checks_identity(replay, monkeypatch, after):
    first, changed = _profile_snapshot(0), _profile_snapshot(10)
    changed["members"][0]["fingerprint"] = "private-new"
    rows = iter([first, changed])
    monkeypatch.setattr(watch, "DURATION", 10)
    monkeypatch.setattr(watch.window, "_read_snapshot", lambda root: next(rows))
    monkeypatch.setattr(watch.window, "daemon_identity", iter([DAEMON, DAEMON, after]).__next__)
    entry = _entry(2_005_000_000, "rotation: в работу — private")
    monkeypatch.setattr(watch.subprocess, "run", lambda *a, **kw: SimpleNamespace(stdout=entry))
    result = watch.observe(journal=True, profile_trace=True)
    assert not result["start_fresh_check"] and "private" not in json.dumps(result)
    if after is None:
        assert result["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ"
        assert result["journal"] == {"status": "SKIPPED"} and not result["roster_transitions"]
    else:
        change, = result["roster_transitions"]
        event, = result["journal"]["counts"]["timeline"]
        assert event == {"offset_us": 5_000_000, "event": "rating_rebalance_proposed"}
        assert change["from_us"] < event["offset_us"] < change["to_us"]


def test_profile_history_reads_one_recovery_interval(monkeypatch):
    monkeypatch.setattr(watch.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(watch.time, "time", lambda: 8000)

    def read(cmd, **kwargs):
        assert "--since=@1600" in cmd and "--until=@7004" in cmd
        rows = [_entry(1_600_000_000, "сборка конфига начата — private"),
                _entry(1_610_000_000, "конфиг собран в фоне за private"),
                _entry(7_004_000_000, "сборка конфига начата — private")]
        return SimpleNamespace(stdout=b"\n".join(rows))

    monkeypatch.setattr(watch.subprocess, "run", read)
    result = watch.assembly_history(1600, 7004, profile_history=True)
    assert result["status"] == "OBSERVED" and result["counts"]["records"] == 2
    durations = result["counts"]["profile_history"]["durations"]
    assert durations["build_finished"]["total_us"] == 10_000_000
    assert "private" not in json.dumps(result) and DAEMON.invocation not in json.dumps(result)


def test_profile_history_discards_data_after_daemon_change(monkeypatch):
    monkeypatch.setattr(watch.time, "time", lambda: 8000)
    monkeypatch.setattr(watch.window, "daemon_identity", iter([DAEMON, None]).__next__)
    monkeypatch.setattr(watch, "rotation_counts", lambda *_a, **_kw: {"status": "OBSERVED"})
    assert watch.assembly_history(1600, 7004, profile_history=True) == {
        "status": "BLOCKED", "reason": "SYSTEMD_DAEMON_CHANGED_DURING_READ",
    }


@pytest.mark.parametrize(("flag", "end"), [
    ("--profile-history", "7011"), ("--assembly-history", "5201"), ("--member-history", "5201"),
])
def test_profile_history_preserves_independent_limits(monkeypatch, flag, end):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", flag, "1600", end])
    monkeypatch.setattr(
        watch, "assembly_history", lambda *_a, **_kw: pytest.fail("unexpected read")
    )
    with pytest.raises(SystemExit) as exc:
        watch.main()
    assert exc.value.code == 2


def test_cli_profile_history_only_reads_past_events(monkeypatch, capsys):
    def history(start, end, *, profile_history, include_timeline):
        assert (start, end) == (1600, 7004) and profile_history and not include_timeline
        return {"status": "OBSERVED"}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--profile-history", "1600", "7004"])
    monkeypatch.setattr(watch, "assembly_history", history)
    monkeypatch.setattr(watch, "observe", lambda **kw: pytest.fail("unexpected live observation"))
    assert watch.main() == 0
    assert json.loads(capsys.readouterr().out) == {"status": "OBSERVED"}


def test_preparation_history_reads_full_window_without_live_observation(monkeypatch, capsys):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(watch.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(watch.time, "time", lambda: 8000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--preparation-history", "1600", "7000"])
    monkeypatch.setattr(watch, "observe", lambda **kw: pytest.fail("unexpected live observation"))

    def read(cmd, **kwargs):
        assert "--since=@1600" in cmd and "--until=@7000" in cmd
        rows = [
            _entry(1_600_000_000, "сборка конфига начата — private"),
            _entry(1_600_000_001, "подготовка поколения sing-box не выполнена: "
                   "смена поколения потребовала бы перезапуска Xray: секция dns"),
            _entry(1_600_000_002, "config: замена участника: "
                   "поколение sing-box не подготовлено; прежнее сохранено"),
            _entry(7_000_000_000, "сборка конфига начата — private"),
        ]
        return SimpleNamespace(stdout=b"\n".join(rows))

    monkeypatch.setattr(watch.subprocess, "run", read)
    assert watch.main() == 0
    output = capsys.readouterr().out
    assert "private" not in output and DAEMON.invocation not in output
    result = json.loads(output)
    assert result["status"] == "OBSERVED"
    counts = result["counts"]
    assert counts["records"] == 3 and counts["window"]["duration_s"] == 5400
    assert counts["preparation_history"]["by_source"] == {"rotation": 1}
    assert counts["failure_timeline"][0]["sections"] == ["dns"]


def test_preparation_history_rejects_oversized_interval(monkeypatch):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--preparation-history", "1600", "7011"])
    monkeypatch.setattr(
        watch, "assembly_history", lambda *_a, **_kw: pytest.fail("unexpected read")
    )
    with pytest.raises(SystemExit) as exc:
        watch.main()
    assert exc.value.code == 2


def test_preparation_history_discards_data_after_daemon_change(monkeypatch):
    monkeypatch.setattr(watch.window, "daemon_identity", iter([DAEMON, None]).__next__)
    monkeypatch.setattr(watch.time, "time", lambda: 8000)
    monkeypatch.setattr(watch.subprocess, "run",
                        lambda *a, **kw: SimpleNamespace(stdout=_entry(1_600_000_000)))
    assert watch.assembly_history(1600, 7000, preparation_history=True) == {
        "status": "BLOCKED", "reason": "SYSTEMD_DAEMON_CHANGED_DURING_READ",
    }


def test_member_history_reads_one_past_window(monkeypatch, capsys):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(watch.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(watch.time, "time", lambda: 8000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--member-history", "1600", "5200"])
    monkeypatch.setattr(watch, "observe", lambda **kw: pytest.fail("unexpected live observation"))

    def read(cmd, **kwargs):
        assert "--since=@1600" in cmd and "--until=@5200" in cmd
        rows = [_entry(1_600_000_000, "rotation: в работу — private"),
                _entry(1_601_500_000, "apply: перестановка по рейтингу: private"),
                _entry(1_602_000_000, "DEGRADED: HEALTHY → DEGRADED: private"),
                _entry(5_200_000_000, "rotation: замена участников: private")]
        return SimpleNamespace(stdout=b"\n".join(rows))

    monkeypatch.setattr(watch.subprocess, "run", read)
    assert watch.main() == 0
    output = capsys.readouterr().out
    assert "private" not in output and DAEMON.invocation not in output
    result = json.loads(output)
    assert result["status"] == "OBSERVED" and result["counts"]["records"] == 3
    assert result["counts"]["failure_timeline"] == [
        {"offset_us": 2_000_000, "event": "health_transition", "previous": "HEALTHY",
         "current": "DEGRADED"},
    ]
    assert result["counts"]["timeline"] == [
        {"offset_us": 0, "event": "rating_rebalance_proposed"},
        {"offset_us": 1_500_000, "event": "apply", "source": "rating_rebalance_apply",
         "outcome": "unknown"},
    ]


@pytest.mark.parametrize("extra", [["--rotation-journal"], ["--profile-history", "1600", "1700"]])
def test_member_history_rejects_live_and_mixed_modes(monkeypatch, extra):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--member-history", "1600", "1700", *extra])
    monkeypatch.setattr(
        watch, "assembly_history", lambda *_a, **_kw: pytest.fail("unexpected read")
    )
    with pytest.raises(SystemExit) as exc:
        watch.main()
    assert exc.value.code == 2


def test_assembly_history_binds_process_and_exact_end(monkeypatch):
    monkeypatch.setattr(watch.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(watch.time, "time", lambda: 3000)

    def read(cmd, **kwargs):
        assert "--since=@1600" in cmd and "--until=@1700" in cmd
        rows = [_entry(1_600_000_000, "сборка конфига начата — private"),
                _entry(1_690_000_000, "конфиг собран в фоне за private"),
                _entry(1_700_000_000, "сборка конфига начата — private")]
        return SimpleNamespace(stdout=b"\n".join(rows))

    monkeypatch.setattr(watch.subprocess, "run", read)
    result = watch.assembly_history(1600, 1700)
    assert result["status"] == "OBSERVED" and result["counts"]["records"] == 2
    assert result["counts"]["assembly_intervals"]["finished_by_source"] == {"unknown": 1}
    assert "private" not in json.dumps(result) and DAEMON.invocation not in json.dumps(result)


@pytest.mark.parametrize("bounds", [(1400, 1600), (1600, 3100)])
def test_assembly_history_rejects_unconfirmed_interval(monkeypatch, bounds):
    monkeypatch.setattr(watch.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(watch.time, "time", lambda: 3000)
    monkeypatch.setattr(watch, "rotation_counts", lambda *_a, **_kw: pytest.fail("unexpected read"))
    assert watch.assembly_history(*bounds) == {
        "status": "BLOCKED", "reason": "XGW_JOURNAL_WINDOW_UNCONFIRMED",
    }


def test_assembly_history_discards_data_after_daemon_change(monkeypatch):
    monkeypatch.setattr(watch.window, "daemon_identity", iter([DAEMON, None]).__next__)
    monkeypatch.setattr(watch, "rotation_counts", lambda *_a, **_kw: {"status": "OBSERVED"})
    assert watch.assembly_history(1600, 1700) == {
        "status": "BLOCKED", "reason": "SYSTEMD_DAEMON_CHANGED_DURING_READ",
    }


def test_assembly_history_cli_rejects_mixed_modes(monkeypatch, capsys):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--assembly-history", "1600", "1700",
                                       "--wait-for-idle-start"])
    with pytest.raises(SystemExit) as exc:
        watch.main()
    assert exc.value.code == 2 and "--assembly-history" in capsys.readouterr().err


def test_real_root_rejected_before_observation(monkeypatch):
    monkeypatch.setattr(watch.os, "geteuid", lambda: 0)
    monkeypatch.setattr(sys, "argv", ["health-watch"])
    monkeypatch.setattr(watch, "observe", lambda **kw: pytest.fail("must reject root"))
    with pytest.raises(SystemExit) as exc:
        watch.main()
    assert exc.value.code == 2


@pytest.mark.parametrize(("flag", "status", "code"), [
    (False, "OBSERVED", 0), (True, "OBSERVED", 0), (False, "BLOCKED", 3),
])
def test_cli_is_diagnostic_even_on_success(monkeypatch, capsys, flag, status, code):
    def observe(
        *, journal, wait_for_idle_start, wait_for_profile_quiet, profile_trace, wait_for_recovery
    ):
        assert not wait_for_recovery
        assert journal is flag and not wait_for_idle_start
        assert not wait_for_profile_quiet and not profile_trace
        return {"status": status, "start_fresh_check": False}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch"] + (["--rotation-journal"] if flag else []))
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == code
    result = json.loads(capsys.readouterr().out)
    assert result == {"status": status, "start_fresh_check": False}


def test_cli_requests_idle_start_without_granting_readiness(monkeypatch, capsys):
    def observe(
        *, journal, wait_for_idle_start, wait_for_profile_quiet, profile_trace, wait_for_recovery
    ):
        assert not wait_for_recovery
        assert journal and wait_for_idle_start and not wait_for_profile_quiet and not profile_trace
        return {"status": "OBSERVED", "start_fresh_check": True}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(
        sys, "argv", ["health-watch", "--rotation-journal", "--wait-for-idle-start"]
    )
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == 0
    assert json.loads(capsys.readouterr().out) == {"status": "OBSERVED", "start_fresh_check": True}


def test_cli_runs_profile_quiet_as_observation(monkeypatch, capsys):
    def observe(
        *, journal, wait_for_idle_start, wait_for_profile_quiet, profile_trace, wait_for_recovery
    ):
        assert not wait_for_recovery
        assert journal and wait_for_profile_quiet and not wait_for_idle_start and not profile_trace
        return {"status": "OBSERVED", "start_fresh_check": True}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(
        sys, "argv", ["health-watch", "--rotation-journal", "--wait-for-profile-quiet"]
    )
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == 0
    assert json.loads(capsys.readouterr().out) == {"status": "OBSERVED", "start_fresh_check": True}


def test_cli_runs_profile_trace_without_preflight(monkeypatch, capsys):
    def observe(
        *, journal, wait_for_idle_start, wait_for_profile_quiet, profile_trace, wait_for_recovery
    ):
        assert not wait_for_recovery
        assert journal and profile_trace and not wait_for_idle_start and not wait_for_profile_quiet
        return {"status": "OBSERVED", "start_fresh_check": False}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--rotation-journal", "--profile-trace"])
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == 0
    assert json.loads(capsys.readouterr().out) == {"status": "OBSERVED", "start_fresh_check": False}


def test_cli_waits_for_recovered_quiet_without_granting_readiness(monkeypatch, capsys):
    def observe(
        *, journal, wait_for_idle_start, wait_for_profile_quiet, profile_trace, wait_for_recovery
    ):
        assert wait_for_recovery and not journal and not wait_for_idle_start
        assert not wait_for_profile_quiet and not profile_trace
        return {"status": "OBSERVED", "start_fresh_check": True}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch", "--wait-for-recovered-quiet"])
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == 0
    assert json.loads(capsys.readouterr().out) == {"status": "OBSERVED", "start_fresh_check": True}


def test_blockers_are_counted_per_read_kind_and_do_not_grant_readiness(replay):
    busy, unmeasured, dead = snapshot(10), snapshot(20), _dead(30)
    busy["assembly"]["state"] = "building"
    unmeasured["members"][0]["alive"] = None
    unmeasured["assembly"]["state"] = "ready"
    dead["selection"]["rotation_decision"] = "changed_config"
    data = replay([snapshot(0), busy, unmeasured, dead, dead, _dead(50, checkpoint=True)])
    assert data["blockers"] == {
        "complete": {
            "readings": 4, "without_issues": 1, "healthy_with_issues": 2,
            "assembly_not_idle": 2, "assembly_only": 1, "unmeasured": 1,
            "unavailable": 1, "changed_config": 1, "degraded_changed_config": 1,
        },
        "repeat": {"readings": 1, "unavailable": 1},
        "checkpoint": {"readings": 1, "unavailable": 1},
    }
    assert not data["start_fresh_check"]
    data["samples"][0]["issues"] = ["private unknown reason"]
    assert "private" not in json.dumps(watch.summarize_blockers(data["samples"]))


def _entry(stamp, message="private", **changes):
    return json.dumps({
        "_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": DAEMON.invocation,
        "__REALTIME_TIMESTAMP": str(stamp), "MESSAGE": message, **changes,
    }).encode()


def _pages(monkeypatch, pages):
    calls = []

    def read(cmd, **kwargs):
        assert cmd[0] == "journalctl" and "_SYSTEMD_UNIT=xgw.service" in cmd
        assert f"_SYSTEMD_INVOCATION_ID={DAEMON.invocation}" in cmd
        assert f"--lines={watch.JOURNAL_LIMIT + 1}" in cmd
        assert kwargs["check"] and 0 < kwargs["timeout"] <= 15
        bounds = tuple(int(arg.split("@")[1]) for arg in cmd if "=@" in arg)
        calls.append(bounds)
        page = pages[bounds]
        if isinstance(page, Exception):
            raise page
        return SimpleNamespace(stdout=b"\n".join(page))

    monkeypatch.setattr(watch.subprocess, "run", read)
    return calls


def test_dense_window_splits_without_losing_or_doubling_equal_timestamps(monkeypatch):
    # Query [10, 20], exact observation [10.5, 19.5). Both children see 15.
    boundary = _entry(15_000_000, "rotation: замена участников: private")
    left = [_entry(10_499_999), _entry(10_500_000)] + [_entry(12_000_000)] * 1996
    right = [boundary, boundary, _entry(19_499_999, "шаг watchdog завершился ошибкой"),
             _entry(19_500_000), _entry(16_000_000, _SYSTEMD_INVOCATION_ID="b" * 32)]
    calls = _pages(monkeypatch, {
        (10, 20): (left + right)[-2001:], (10, 15): left + right[:2], (15, 20): right,
    })
    result = watch.rotation_counts(DAEMON.invocation, 10.5, 19.5)
    assert calls == [(10, 20), (10, 15), (15, 20)]
    assert result["status"] == "OBSERVED" and result["reads"] == {"requests": 3, "slices": 2}
    counts = result["counts"]
    assert counts["records"] == 2000 and counts["window"]["outside_records"] == 2
    assert counts["events"]["rotation_committed"] == 2
    assert counts["events"]["watchdog_error"] == 1
    assert counts["last_event_age_us"]["rotation_committed"] == 4_500_000
    assert counts["last_recognized_event"] == "watchdog_error"
    assert "private" not in json.dumps(result) and DAEMON.invocation not in json.dumps(result)


def test_dense_subinterval_is_bisected_until_each_page_fits(monkeypatch):
    monkeypatch.setattr(watch, "JOURNAL_LIMIT", 2)
    rows = [_entry(i * 1_000_000) for i in (11, 12, 13, 16, 17)]
    calls = _pages(monkeypatch, {
        (10, 20): rows[-3:], (10, 15): rows[:3], (10, 12): rows[:2],
        (12, 15): rows[1:3], (15, 20): rows[3:],
    })
    result = watch.rotation_counts(DAEMON.invocation, 10, 19)
    assert result["counts"]["records"] == 5
    assert calls == [(10, 20), (10, 15), (10, 12), (12, 15), (15, 20)]
    assert result["reads"] == {"requests": 5, "slices": 3}


@pytest.mark.parametrize(("second", "status"), [
    (subprocess.TimeoutExpired("private", 15), "UNAVAILABLE"),
    (PermissionError("private"), "UNAVAILABLE"),
    ([b"private"], "INCOMPLETE"),
    ([_entry(16_000_000, __REALTIME_TIMESTAMP=None)], "INCOMPLETE"),
    ([_entry(16_000_000, MESSAGE=None)], "INCOMPLETE"),
    ([_entry(16_000_000, _SYSTEMD_INVOCATION_ID=None)], "INCOMPLETE"),
    ([], "INCOMPLETE"),
], ids=["timeout", "access", "malformed", "time", "message", "identity", "lost"])
def test_bad_second_slice_discards_all_counts(monkeypatch, second, status):
    monkeypatch.setattr(watch, "JOURNAL_LIMIT", 1)
    first = _entry(11_000_000, "rotation: замена участников: private")
    _pages(monkeypatch, {
        (10, 20): [first, _entry(16_000_000)], (10, 15): [first], (15, 20): second,
    })
    assert watch.rotation_counts(DAEMON.invocation, 10, 19) == {"status": status}


@pytest.mark.parametrize("limit", ["requests", "deadline", "one_second"])
def test_dense_journal_is_bounded_even_on_repeated_overflow(monkeypatch, limit):
    monkeypatch.setattr(watch, "JOURNAL_LIMIT", 1)
    end = 10.5 if limit == "one_second" else 19
    if limit == "requests":
        monkeypatch.setattr(watch, "JOURNAL_REQUESTS", 1)
    if limit == "deadline":
        ticks = iter([100, 101, 100 + watch.JOURNAL_SECONDS])
        monkeypatch.setattr(watch, "time", SimpleNamespace(monotonic=ticks.__next__))
    calls = _pages(monkeypatch, {(10, int(end) + 1): [_entry(10_000_000)] * 2})
    assert watch.rotation_counts(DAEMON.invocation, 10, end) == {"status": "TRUNCATED"}
    assert len(calls) == 1
