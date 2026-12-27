"""Simulate local watchdog observations without waiting or consulting systemd."""

import json
import sys
from types import SimpleNamespace

import pytest

from docs.helpers import release_archive_window_readiness as check

DAEMON = check.DaemonIdentity("private-invocation", 321, 1000)
PENDING = "SYSTEMD_RELOAD_PENDING"
CHANGED = "SYSTEMD_DAEMON_CHANGED_DURING_READ"
UNKNOWN = "SYSTEMD_DAEMON_STATE_UNCONFIRMED"
GAP = "XGW_HEALTH_OBSERVATION_GAP"
REGRESSED = "XGW_HEALTH_TIME_REGRESSED"
IDENTITY = "XGW_MEMBER_IDENTITIES_UNCONFIRMED"


def snapshot(t):
    return {
        "updated": 2000 + t, "since": 1500, "daemon": True, "state": "HEALTHY",
        "capture": {"mode": "on", "lifecycle": "connected"},
        "xray": {"ok": True}, "pending_restart": False, "assembly": {"state": "idle"},
        "members": [{"fingerprint": "private-first", "tag": "private-tag", "alive": True},
                    {"tag": "private-second", "alive": True}],
        "watchdog": {"phase": "complete", "tick_failed_at": None, "health_observed": 500 + t},
    }


@pytest.fixture
def observe(monkeypatch, tmp_path):
    clock = SimpleNamespace(t=0)
    clock.monotonic = lambda: 500 + clock.t
    clock.time = lambda: 2000 + clock.t

    def sleep(seconds):
        assert seconds == 10 and clock.t < 1800
        clock.t += seconds

    clock.sleep = sleep
    monkeypatch.setattr(check, "time", clock)
    monkeypatch.setattr(check.files, "readiness", lambda *_: {"state": "BASELINE"})
    monkeypatch.setattr(check.files, "registered_units", lambda *_, **kw: {
        "missing": [], "modified": [], "differences": {"installed_unreadable": []},
    })
    monkeypatch.setattr(check.files, "release_bundle_status",
                        lambda *_: {"source": "VALID", "target": "MATCH"})
    monkeypatch.setattr(check, "desktop_entrypoints",
                        lambda *_: {"launcher": "MATCH", "desktop_file": "MATCH"})
    monkeypatch.setattr(check, "session_desktop_entrypoint", lambda *_: {"state": "MATCH"})

    def run(make=snapshot, *, before=DAEMON, after=DAEMON, pending=False, stable=True,
            end_delay=0, strict=False):
        times = []
        clock.t = 0

        def read(root):
            assert root == tmp_path
            times.append(clock.t)
            return make(clock.t)

        def identities():
            yield before
            clock.t += end_delay
            yield after

        def registration():
            issues = {key: [] for key in check.SYSTEMD_BLOCKERS}
            if pending:
                issues["reload_pending"] = list(check.SYSTEMD_FRAGMENTS)
            return issues

        monkeypatch.setattr(check, "daemon_identity", identities().__next__)
        monkeypatch.setattr(check, "systemd_registration", registration)
        monkeypatch.setattr(check.runtime, "read_snapshot", read)
        result = check.assess(
            tmp_path, tmp_path, tmp_path, inspect_systemd=True, recheck_systemd=True,
            inspect_unit_directives=True, inspect_desktop_entrypoints=True,
            desktop_data_dirs=(tmp_path,), require_measured_health=True,
            require_stable_health=stable, strict_window=strict,
        )
        assert not list(tmp_path.iterdir())
        assert "private" not in json.dumps(result)
        if stable:
            window = result["health_window"]
            assert window["stable"] is (window["reason"] is None)
            assert window["stable"] or window["reason"] in result["blocked_by"]
        return result, times

    return run


@pytest.mark.parametrize(("strict", "pending", "matches", "expected"), [
    (False, False, False, []),
    (True, False, True, []),
    (True, True, True, [PENDING]),
    (True, False, False, ["REGISTERED_UNITS_OUTSIDE_BASELINE"]),
    (True, True, False, ["REGISTERED_UNITS_OUTSIDE_BASELINE", PENDING]),
])
def test_readable_local_unit_during_stable_health(
    observe, monkeypatch, strict, pending, matches, expected,
):
    names = ["xgw.service"]
    monkeypatch.setattr(check.files, "registered_units", lambda *_, **kw: {
        "modified": names, "missing": [],
        "differences": {"installed_unreadable": [], "matches_baseline": names if matches else []},
    })
    monkeypatch.setattr(check, "unit_directive_changes", lambda *_: {
        names[0]: {"baseline": {}, "release": {}},
    })
    result, _ = observe(strict=strict, pending=pending)
    assert result["blocked_by"] == expected
    assert result["health_window"]["stable"]
    assert result["window_check"]["reload_pending_only"] is (expected == [PENDING])


def _arguments():
    return [
        "readiness", "--root", "/", "--archive", "new", "--sha256", "0" * 64,
        "--baseline-archive", "old", "--baseline-sha256", "1" * 64,
        "--systemd", "--systemd-recheck", "--require-measured-health", "--require-stable-health",
        "--unit-directives", "--desktop-entrypoints", "--session-desktop-entrypoint",
        "--strict-window",
    ]


@pytest.mark.parametrize(("strict", "state", "rc"), [
    (True, "CHECKS_PASSED", 0), (True, "BLOCKED", 3), (True, "INCOMPLETE", 3),
    (False, "BLOCKED", 0),
])
def test_strict_cli_exit_preserves_json(monkeypatch, capsys, strict, state, rc):
    monkeypatch.setattr(check.os, "geteuid", lambda: 1000)
    args = _arguments()
    monkeypatch.setattr(sys, "argv", args if strict else args[:-1])
    monkeypatch.setattr(check, "prepare_archive", lambda *_: None)

    def assess(*_, **kwargs):
        assert kwargs["strict_window"] is strict
        return {"window_check": {"state": state}}

    monkeypatch.setattr(check, "assess", assess)
    assert check.main() == rc
    result = json.loads(capsys.readouterr().out)
    assert result["window_check"]["state"] == state
    assert result["archives"] == {"baseline_sha256": "1" * 64, "upgrade_sha256": "0" * 64}


@pytest.mark.parametrize("missing", [
    "--baseline-archive", "--require-stable-health", "--unit-directives",
    "--desktop-entrypoints", "--session-desktop-entrypoint",
])
def test_strict_cli_rejects_partial_checks(monkeypatch, capsys, missing):
    monkeypatch.setattr(check.os, "geteuid", lambda: 1000)
    args = _arguments()
    if missing == "--baseline-archive":
        args[args.index(missing):args.index("--systemd")] = ["--baseline", "old"]
    else:
        args.remove(missing)
    monkeypatch.setattr(sys, "argv", args)
    with pytest.raises(SystemExit) as exc:
        check.main()
    assert exc.value.code == 2
    assert "--strict-window requires" in capsys.readouterr().err


@pytest.mark.parametrize("pending", [False, True])
def test_distinct_cycles_same_members_with_checkpoints(observe, pending):
    def make(t):
        row = snapshot(t)
        # A check at 20, 50, ... completes ten seconds later and is then republished.
        if t % 30 == 20:
            row["watchdog"]["phase"] = "checks"
            row["members"].reverse()
        else:
            row["watchdog"]["health_observed"] = 500 + max(0, t // 30 * 30 - 10)
        return row

    result, times = observe(make, pending=pending)
    assert times == list(range(0, 331, 10))
    assert result["health_window"] == {
        "stable": True, "reason": None, "required_s": 300, "observed_s": 330,
        "measurement_span_s": 320, "completed": 12, "repeated": 11, "checkpoints": 11,
    }
    assert result["blocked_by"] == ([PENDING] if pending else [])
    assert result["window_check"]["reload_pending_only"] is pending
    assert result["window_check"]["state"] == ("BLOCKED" if pending else "CHECKS_PASSED")


def test_neither_cached_first_result_nor_repeat_at_deadline_earns_time(observe):
    def make(t):
        row = snapshot(t)
        if t == 0:
            row["watchdog"]["health_observed"] -= 100
        if t == 300:
            row["watchdog"]["health_observed"] -= 10
        return row

    result, times = observe(make)
    assert times[-1] == 310
    assert result["health_window"]["observed_s"] == 310
    assert result["health_window"]["measurement_span_s"] == 410
    assert result["health_window"]["repeated"] == 1


@pytest.mark.parametrize(("field", "value", "reason"), [
    ("state", "DEGRADED", "XGW_GATEWAY_NOT_HEALTHY"),
    ("since", 2001, "XGW_HEALTH_STATE_CHANGED"),
    ("since", 999, "XGW_HEALTH_SINCE_UNCONFIRMED"),
    ("since", 2011, "XGW_HEALTH_SINCE_UNCONFIRMED"),
    ("since", True, "XGW_HEALTH_SINCE_UNCONFIRMED"),
    ("updated", 1999, REGRESSED),
    ("pending_restart", True, "XGW_RESTART_PENDING"),
    ("capture", {"mode": "off"}, "XGW_CAPTURE_NOT_ON"),
    ("xray", {"ok": False}, "XGW_XRAY_NOT_CONFIRMED"),
    ("assembly", {"state": "queued"}, "XGW_ASSEMBLY_IDLE_UNCONFIRMED"),
    ("members", [{"alive": True}], IDENTITY),
    ("members", [{"alive": True, "tag": "  "}], IDENTITY),
    ("members", [{"alive": True, "fingerprint": [], "tag": "valid"}], IDENTITY),
    ("members", [{"alive": True, "tag": "same"}] * 2, IDENTITY),
    ("members", [{"alive": True, "tag": "private-first"},
                 {"alive": True, "tag": "private-second"}], "XGW_MEMBERS_CHANGED"),
    ("members", [{"alive": True, "tag": "new"}], "XGW_MEMBERS_CHANGED"),
    ("members", [{"alive": False}], "XGW_MEMBERS_UNAVAILABLE"),
    ("members", [{"alive": None}], "XGW_MEMBERS_UNMEASURED"),
    ("phase", "private-unknown", "XGW_WATCHDOG_INCOMPLETE"),
    ("tick_failed_at", 2002, "XGW_WATCHDOG_TICK_FAILED"),
    ("health_observed", 499, REGRESSED),
    ("health_observed", 329, "XGW_HEALTH_OBSERVATION_NOT_FRESH"),
    ("health_observed", 511, "XGW_HEALTH_OBSERVATION_NOT_FRESH"),
    ("unreadable", None, "XGW_SNAPSHOT_UNREADABLE"),
])
def test_first_failure_is_not_erased_by_later_recovery(observe, field, value, reason):
    def make(t):
        row = snapshot(t)
        if t == 10:
            if field == "unreadable":
                raise check.runtime.StateError("private-error")
            if field == "tick_failed_at":
                row = snapshot(0)  # failure marker preserves updated and health_observed
            if field in row["watchdog"]:
                row["watchdog"][field] = value
            else:
                row[field] = value
        return row

    result, times = observe(make, pending=True)
    assert times == [0, 10]
    assert result["health_window"]["reason"] == reason
    assert result["health_window"]["completed"] == 1
    assert sorted(result["blocked_by"]) == sorted([PENDING, reason])
    assert result["window_check"]["state"] == "BLOCKED"
    assert not result["window_check"]["reload_pending_only"]


@pytest.mark.parametrize(("case", "reason", "stop"), [
    ("rewritten", "XGW_HEALTH_OBSERVATION_NOT_FRESH", 190),
    ("checkpoint-only", "XGW_HEALTH_WINDOW_TIMEOUT", 1800),
    ("no-completions", GAP, 190),
    ("measurement-gap", GAP, 10),
    ("wall-gap", GAP, 10),
    ("failed-checkpoint", "XGW_MEMBERS_UNAVAILABLE", 10),
])
def test_no_false_success_on_stalled_or_partial_observations(observe, case, reason, stop):
    def make(t):
        row = snapshot(t)
        if case == "rewritten":
            row["watchdog"]["health_observed"] = 500
        elif case in ("measurement-gap", "wall-gap"):
            if t == 0:
                if case == "wall-gap":
                    row["updated"] -= 180
                else:
                    row["watchdog"]["health_observed"] -= 180
        elif case == "checkpoint-only" or t:
            row["watchdog"]["phase"] = "checks"
            if case == "failed-checkpoint":
                row["members"][0]["alive"] = False
        return row

    result, times = observe(make)
    assert times[-1] == stop
    assert result["health_window"]["reason"] == reason
    assert result["health_window"]["completed"] == int(case != "checkpoint-only")


@pytest.mark.parametrize(("first", "last", "delay", "reason"), [
    (None, DAEMON, 0, UNKNOWN),
    (DAEMON, None, 0, UNKNOWN),
    (DAEMON, DAEMON._replace(pid=777), 0, CHANGED),
    (DAEMON, DAEMON._replace(invocation="private-new"), 0, CHANGED),
    (DAEMON, DAEMON._replace(started=1200), 0, CHANGED),
    (DAEMON, DAEMON, 181, "XGW_SNAPSHOT_NOT_FRESH"),
])
def test_final_read_must_still_belong_to_current_daemon(observe, first, last, delay, reason):
    result, times = observe(before=first, after=last, end_delay=delay)
    assert times[-1] == (0 if first is None else 300)
    assert result["health_window"]["reason"] == reason
    assert result["window_check"]["state"] == "BLOCKED"


def test_one_shot_is_still_one_read(observe):
    result, times = observe(stable=False)
    assert times == [0] and "health_window" not in result
    assert result["snapshot"]["ready"] and result["blocked_by"] == []


def test_cli_passes_all_guards_to_observer(monkeypatch, capsys):
    monkeypatch.setattr(check.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(sys, "argv", [
        "readiness", "--root", "/", "--archive", "fixture", "--sha256", "0" * 64,
        "--baseline", "fixture", "--systemd", "--systemd-recheck",
        "--require-measured-health", "--require-stable-health",
    ])
    monkeypatch.setattr(check, "prepare_archive", lambda *_: None)
    monkeypatch.setattr(check, "assess", lambda *_args, **kwargs: kwargs)
    assert check.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["inspect_systemd"] and result["recheck_systemd"]
    assert result["require_measured_health"] and result["require_stable_health"]


@pytest.mark.parametrize(("measured", "recheck"), [(False, False), (True, False), (False, True)])
def test_stability_cannot_omit_existing_guards(tmp_path, monkeypatch, capsys, measured, recheck):
    with pytest.raises(ValueError, match="stable health requires"):
        check.assess(tmp_path, tmp_path, tmp_path, inspect_systemd=True,
                     recheck_systemd=recheck, require_measured_health=measured,
                     require_stable_health=True)
    monkeypatch.setattr(check.os, "geteuid", lambda: 1000)
    argv = ["readiness", "--root", "/", "--archive", "missing", "--sha256", "0" * 64,
            "--baseline", "missing", "--systemd", "--require-stable-health"]
    if recheck:
        argv.append("--systemd-recheck")
    if measured:
        argv.append("--require-measured-health")
    monkeypatch.setattr(sys, "argv", argv)
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2
    assert "--require-stable-health requires" in capsys.readouterr().err
