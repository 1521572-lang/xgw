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

    def run(rows, *, before=DAEMON, after=DAEMON, gap=False):
        clock.t = 0
        inputs = iter(rows)
        monkeypatch.setattr(watch, "DURATION", (len(rows) - 1) * 10)
        monkeypatch.setattr(watch.window, "daemon_identity", iter([before, after]).__next__)

        def read(root):
            assert str(root) == "/"
            if gap and clock.t:
                clock.t += 10
            return next(inputs)

        monkeypatch.setattr(watch.window, "_read_snapshot", read)
        data = watch.observe(journal=False)
        assert "private" not in json.dumps(data) and DAEMON.invocation not in json.dumps(data)
        assert data["journal"] == {"status": "SKIPPED"} and "ready" not in data
        return data

    return run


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
    def observe(*, journal):
        assert journal is flag
        return {"status": status, "start_fresh_check": False}

    monkeypatch.setattr(watch.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", ["health-watch"] + (["--rotation-journal"] if flag else []))
    monkeypatch.setattr(watch, "observe", observe)
    assert watch.main() == code
    result = json.loads(capsys.readouterr().out)
    assert result == {"status": status, "start_fresh_check": False}
