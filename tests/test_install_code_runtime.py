import json
import sys
from types import SimpleNamespace

import pytest

from docs.helpers import install_code_runtime as check


def _write(root, path, data):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def _units(active):
    return {slot: ("loaded", "active", 42) if slot == active else ("not-found", "inactive", 0)
            for slot in check.SERVICE}


@pytest.mark.parametrize("slot", ("legacy", "blue", "green"))
def test_runtime_accepts_only_a_consistent_stable_generation(tmp_path, monkeypatch, slot):
    _write(tmp_path, "etc/xgw/config.toml", b"[xray]\nhttp_port = 10900\n")
    _write(tmp_path, "etc/xgw/panel.json", b"{}")
    _write(tmp_path, check.BASE_CONFIG, b"{}")
    generations = {"active": slot, "pending": None, "draining": None, "resume_managed": False}
    _write(tmp_path, "run/xgw/status.json", json.dumps({
        "daemon": True, "updated": 100, "pending_restart": False,
        "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
        "singbox": {"generations": generations},
    }).encode())
    states = {check.SERVICE[name]: state for name, state in _units(slot).items()}
    states.update({name: ("loaded", "active", 100)
                   for name in ("xgw.service", "xgw-xray.service")})
    monkeypatch.setattr(check, "unit_state", states.__getitem__)

    if slot != "legacy":
        _write(tmp_path, check.STATE, json.dumps(generations).encode())
        _write(tmp_path, check.MARKER, b"managed\n")
        active_config = check.BASE_CONFIG.with_name(f"generation-{slot}.json")
        with pytest.raises(check.StateError, match="SINGBOX_ACTIVE_CONFIG_MISSING"):
            check.runtime(tmp_path, 101)
        _write(tmp_path, active_config, b"{}")
        assert check.settings(tmp_path)[check.STATE.as_posix()] != "ABSENT"
    else:
        initial = check.settings(tmp_path)
        assert initial[check.STATE.as_posix()] == initial[check.MARKER.as_posix()] == "ABSENT"
        assert check.runtime(tmp_path, 101) == ("legacy", 10900)
        assert check.settings(tmp_path) == initial
        _write(tmp_path, check.STATE, json.dumps(generations).encode())
        assert check.settings(tmp_path) != initial
    assert check.runtime(tmp_path, 101) == (slot, 10900)


@pytest.mark.parametrize(("state", "marker", "summary", "units", "error"), [
    (None, None, {"active": "blue"}, _units("blue"), "STATE_MISMATCH"),
    (None, b"managed\n", {"active": "legacy"}, _units("legacy"), "MARKER_MISMATCH"),
    (None, None, {"active": "legacy"}, _units("blue"), "EXPECTED_UNIT_INACTIVE"),
    (None, None, {"active": "legacy", "resume_managed": True}, _units("legacy"), "TRANSITION"),
    ({"active": "blue", "draining": {"slot": "green"}}, b"managed\n",
     {"active": "blue"}, _units("blue"), "TRANSITION"),
    (None, None, {"active": "legacy"},
     {**_units("legacy"), "green": ("loaded", "active", 43)}, "OTHER_UNIT_PRESENT"),
])
def test_runtime_rejects_partial_or_contradictory_state(state, marker, summary, units, error):
    with pytest.raises(check.StateError, match=error):
        check.stable_slot(state, marker, summary, units)


def _gui_status(root, **changes):
    sample = {"daemon": True, "updated": 995, "state": "HEALTHY", "pending_restart": False,
              "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"}}
    _write(root, "run/xgw/status.json", json.dumps({**sample, **changes}).encode())


def test_gui_snapshot_reports_partial_gateway_failure_without_server_identity(
        tmp_path, monkeypatch, capsys):
    _gui_status(tmp_path, state="DEGRADED", action="private runtime details", members=[
        {"alive": True, "name": "private server"}, {"alive": False}, {"alive": None},
    ], spares=[{"verdict": "SLOW"}, {"verdict": "TIMEOUT"}])
    monkeypatch.setattr(sys, "argv", ["check", "gui-snapshot", "--root", str(tmp_path)])
    monkeypatch.setattr(check, "time", SimpleNamespace(time=lambda: 1000))
    assert check.main() == 1
    output = capsys.readouterr().out
    assert "private" not in output
    assert json.loads(output) == {
        "ready": False, "state": "DEGRADED", "snapshot_age_s": 5,
        "snapshot_time_state": "fresh",
        "reasons": ["XGW_GATEWAY_NOT_HEALTHY"],
        "members": {"alive": 1, "dead": 1, "unmeasured": 1},
        "spares": {"total": 2, "last_scan_ok_or_slow": 1},
        "replacement_unavailable_reported": False,
    }

    _gui_status(tmp_path, updated=1000)
    assert check.main() == 0
    assert json.loads(capsys.readouterr().out)["ready"] is True


@pytest.mark.parametrize("mode", ["gui-snapshot", "rotation-snapshot"])
def test_snapshot_cli_reads_clock_after_loading_status(tmp_path, monkeypatch, capsys, mode):
    from xgw.watch import status_snapshot

    _gui_status(tmp_path)
    clock = 1000
    load = status_snapshot.load_json_object

    def read_new_snapshot(path):
        nonlocal clock
        _gui_status(tmp_path, updated=1001)
        clock = 1002
        return load(path)

    monkeypatch.setattr(status_snapshot, "load_json_object", read_new_snapshot)
    monkeypatch.setattr(check, "time", SimpleNamespace(time=lambda: clock))
    monkeypatch.setattr(sys, "argv", ["check", mode, "--root", str(tmp_path)])
    result = check.main()
    snapshot = json.loads(capsys.readouterr().out)
    assert result == 0, snapshot
    assert snapshot["snapshot_time_state"] == "fresh"
    assert snapshot["snapshot_age_s"] == 1


@pytest.mark.parametrize(("updated", "time_state"), [
    (819, "expired"), (1001, "future"), (True, "invalid"), (None, "missing"),
    (float("nan"), "invalid"), (float("inf"), "invalid"),
])
def test_gui_snapshot_rejects_stale_future_or_unknown_age(tmp_path, updated, time_state):
    _gui_status(tmp_path, updated=updated)
    result = check.gui_snapshot(tmp_path, 1000)
    assert result["reasons"] == ["XGW_SNAPSHOT_NOT_FRESH"]
    assert not result["ready"] and result["snapshot_age_s"] is None
    assert result["snapshot_time_state"] == time_state


def test_gui_snapshot_reports_missing_prerequisites(tmp_path):
    _gui_status(tmp_path, daemon=False, xray=[], capture={}, pending_restart=True, state="private")
    result = check.gui_snapshot(tmp_path, 1000)
    assert result["state"] == "UNKNOWN"
    assert result["reasons"] == [
        "XGW_DAEMON_NOT_CONFIRMED", "XGW_GATEWAY_NOT_HEALTHY", "XGW_XRAY_NOT_CONFIRMED",
        "XGW_CAPTURE_NOT_ON", "XGW_RESTART_PENDING",
    ]


@pytest.mark.parametrize("mode", ["gui-snapshot", "rotation-snapshot"])
@pytest.mark.parametrize(("changes", "reason"), [
    pytest.param({"capture": {"mode": "on", "lifecycle": "blocked"}, "pending_restart": False},
                 "XGW_CAPTURE_NOT_CONNECTED", id="blocked"),
    pytest.param({"capture": {"mode": "on", "lifecycle": "connecting"}, "pending_restart": False},
                 "XGW_CAPTURE_NOT_CONNECTED", id="connecting"),
    pytest.param({"capture": {"mode": "on"}, "pending_restart": False},
                 "XGW_CAPTURE_NOT_CONNECTED", id="missing-lifecycle"),
    pytest.param({}, "XGW_RESTART_STATE_UNKNOWN", id="missing-restart"),
    pytest.param({"pending_restart": None}, "XGW_RESTART_STATE_UNKNOWN", id="null-restart"),
    pytest.param({"pending_restart": 0}, "XGW_RESTART_STATE_UNKNOWN", id="numeric-restart"),
    pytest.param({"pending_restart": "false"}, "XGW_RESTART_STATE_UNKNOWN", id="text-restart"),
])
def test_snapshot_cli_requires_connected_capture_and_known_restart_state(
        tmp_path, monkeypatch, capsys, mode, changes, reason):
    sample = {"daemon": True, "updated": 995, "state": "HEALTHY", "xray": {"ok": True},
              "capture": {"mode": "on", "lifecycle": "connected"}}
    _write(tmp_path, "run/xgw/status.json", json.dumps(sample | changes).encode())
    monkeypatch.setattr(sys, "argv", ["check", mode, "--root", str(tmp_path)])
    monkeypatch.setattr(check, "time", SimpleNamespace(time=lambda: 1000))

    assert check.main() == 1
    result = json.loads(capsys.readouterr().out)
    assert result["ready"] is False
    assert result["state"] == "HEALTHY"
    assert result["reasons"] == [reason]


def test_gui_snapshot_reports_an_unreadable_snapshot(tmp_path):
    _write(tmp_path, "run/xgw/status.json", b"[")
    with pytest.raises(check.StateError, match="XGW_SNAPSHOT_UNREADABLE"):
        check.gui_snapshot(tmp_path, 1000)


def test_rotation_snapshot_reports_daemon_eligibility_without_server_data(
        tmp_path, monkeypatch, capsys):
    _gui_status(tmp_path, state="DEGRADED", members=[
        {"alive": False, "dead_since": 95, "name": "private server"},
        {"alive": False, "dead_since": 985},
        {"alive": True, "dead_since": 1},
    ], spares=[{"verdict": "OK"}, {"verdict": "SLOW"}, {"verdict": "TIMEOUT"}],
        selection={"spares_ok": 1, "paths": 1, "other_paths": 0, "note": "private note",
                   "last": {"ts": 895, "reasons": ["private reason"]}},
        assembly={"state": "ready", "outcome": "rejected", "detail": "private reason"},
        watchdog={"phase": "complete"})
    monkeypatch.setattr(sys, "argv", ["check", "rotation-snapshot", "--root", str(tmp_path)])
    monkeypatch.setattr(check, "time", SimpleNamespace(time=lambda: 1000))
    assert check.main() == 1
    raw = capsys.readouterr().out
    assert "private" not in raw
    result = json.loads(raw)
    assert result["spares"]["last_scan_ok_or_slow"] == 2
    assert result["rotation"] == {
        "dead_member_ages_known": 2, "oldest_dead_s": 900, "newest_dead_s": 10,
        "eligible_spares": 1, "eligible_paths": 1, "other_eligible_paths": 0,
        "last_rotation_age_s": 100, "assembly_state": "ready", "assembly_outcome": "rejected",
        "watchdog_phase": "complete", "decision": None,
    }


@pytest.mark.parametrize(("updated", "dead_since"), [(819, 300), (995, 996), (995, True)])
def test_rotation_snapshot_omits_unknown_ages_and_arbitrary_labels(tmp_path, updated, dead_since):
    _gui_status(tmp_path, updated=updated, members=[{"alive": False, "dead_since": dead_since}],
                spares=[{"verdict": "OK"}],
                selection={"spares_ok": True, "paths": 3, "other_paths": -1},
                assembly={"state": "private state", "outcome": ["private outcome"]},
                watchdog={"phase": {}})
    result = check.gui_snapshot(tmp_path, 1000, include_rotation=True)
    assert result["rotation"] == dict.fromkeys((
        "oldest_dead_s", "newest_dead_s", "eligible_spares", "eligible_paths",
        "other_eligible_paths", "last_rotation_age_s", "assembly_state", "assembly_outcome",
        "watchdog_phase", "decision",
    )) | {"dead_member_ages_known": 0}
    assert "rotation" not in check.gui_snapshot(tmp_path, 1000)


@pytest.mark.parametrize(("updated", "phase", "value", "expected"), [
    (999, "complete", "prepare_retry_wait", "prepare_retry_wait"),
    (999, "complete", "request_submitted", "request_submitted"),
    (999, "checks", "request_submitted", None),
    (819, "complete", "prepare_retry_wait", None),
    (999, "complete", "private reason", None),
    (999, "complete", ["private reason"], None),
])
def test_rotation_decision_uses_only_fresh_completed_watchdog_status(
        tmp_path, updated, phase, value, expected):
    _gui_status(tmp_path, updated=updated, watchdog={"phase": phase},
                selection={"rotation_decision": value})
    result = check.gui_snapshot(tmp_path, 1000, include_rotation=True)
    assert result["rotation"]["decision"] == expected
    assert "private" not in json.dumps(result)
    assert "rotation" not in check.gui_snapshot(tmp_path, 1000)


@pytest.mark.parametrize(("updated", "phase", "selection", "status", "decision"), [
    (2000, "complete", {}, "not_reported", None),
    (2000, "complete", {"rotation_decision": "private reason"}, "unrecognized", None),
    (2000, "complete", {"rotation_decision": "no_plan"}, "reported", "no_plan"),
    (2000, "checks", {"rotation_decision": "no_plan"}, "watchdog_incomplete", None),
    (1800, "complete", {}, "snapshot_not_fresh", None),
])
def test_rotation_evidence_separates_decision_and_preceding_journal(
        tmp_path, monkeypatch, capsys, updated, phase, selection, status, decision):
    _gui_status(tmp_path, updated=updated, state="DEGRADED", selection=selection,
                watchdog={"phase": phase})
    invocation, other = "a" * 32, "b" * 32

    def row(timestamp, source=invocation):
        return json.dumps({
            "_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": source,
            "__REALTIME_TIMESTAMP": str(timestamp),
            "MESSAGE": "подготовка поколения sing-box не выполнена: "
                       "смена поколения потребовала бы перезапуска Xray: private",
        })

    monkeypatch.setattr(sys, "argv", ["check", "rotation-evidence", "--root", str(tmp_path),
                                     "--invocation", invocation])
    monkeypatch.setattr(sys, "stdin", [row(199_999_999), row(200_000_000), row(1_999_999_999),
                                      row(2_000_000_000), row(1_999_999_998, other)])
    monkeypatch.setattr(check, "time", SimpleNamespace(time=lambda: 2001))
    assert check.main() == 1
    raw = capsys.readouterr().out
    assert "private" not in raw and invocation not in raw and other not in raw
    result = json.loads(raw)
    assert result["rotation"]["decision_status"] == status
    assert result["rotation"]["decision"] == decision
    if status == "snapshot_not_fresh":
        assert result["journal"] is None
    else:
        journal = result["journal"]
        assert journal["records"] == 2 and journal["window"]["outside_records"] == 2
        assert journal["generation_prepare_failures"]["xray_restart_required"] == 2
        assert journal["last_event_age_us"]["xray_restart_required"] == 1


@pytest.mark.parametrize("updated", [2_000, 1_800])
def test_rotation_evidence_cli_related_changes_follow_snapshot_gate(
        tmp_path, monkeypatch, capsys, updated):
    _gui_status(tmp_path, updated=updated, state="DEGRADED")
    invocation = "a" * 32
    monkeypatch.setattr(sys, "argv", ["check", "rotation-evidence", "--root", str(tmp_path),
                                     "--invocation", invocation, "--include-related-changes"])
    monkeypatch.setattr(sys, "stdin", [json.dumps({
        "_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": invocation,
        "__REALTIME_TIMESTAMP": "1999999999",
        "MESSAGE": "apply: перестановка по рейтингу: применено через API без перезапуска",
    })])
    monkeypatch.setattr(check, "time", SimpleNamespace(time=lambda: 2_001))
    assert check.main() == 1
    result = json.loads(capsys.readouterr().out)
    if updated == 2_000:
        journal = result["journal"]
        assert journal["related_changes"]["rating_rebalance_apply"]["api"] == 1
        assert journal["rotation_apply"]["api"] == journal["events"]["rotation_committed"] == 0
    else:
        assert result["journal"] is None


def test_rotation_related_changes_flag_requires_evidence_mode(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["check", "gui-snapshot", "--include-related-changes"])
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2
    assert "apply only to rotation-evidence" in capsys.readouterr().err


@pytest.mark.parametrize(("started", "start", "clipped"), [
    (1000, 3600, False),
    (8000, 8000, True),
])
def test_rotation_evidence_uses_a_bounded_journal_window(tmp_path, started, start, clipped):
    end = 90_000
    _gui_status(tmp_path, updated=end, state="DEGRADED", watchdog={"phase": "complete"})
    invocation, other = "a" * 32, "b" * 32

    def row(at, source=invocation):
        return json.dumps({
            "_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": source,
            "__REALTIME_TIMESTAMP": str(at),
            "MESSAGE": "rotation: замена участников: private",
        })

    lines = [row(start * 1_000_000 - 1), row(start * 1_000_000),
             row(end * 1_000_000 - 1), row(end * 1_000_000), row(end * 1_000_000 - 1, other)]
    result = check.rotation_evidence(
        tmp_path, lines, invocation, end + 1, window_seconds=86_400, invocation_start_unix=started,
    )
    journal = result["journal"]
    assert journal["records"] == journal["events"]["rotation_committed"] == 2
    assert journal["window"] == {
        "duration_s": end - start, "outside_records": 2, "records_without_timestamp": 0,
        "oldest_record_age_us": (end - start) * 1_000_000, "newest_record_age_us": 1,
        "requested_duration_s": 86_400, "clipped_to_invocation": clipped,
    }
    assert journal["last_event_age_us"]["rotation_committed"] == 1
    assert "private" not in json.dumps(result)


def test_rotation_evidence_rejects_snapshot_older_than_invocation(tmp_path):
    _gui_status(tmp_path, updated=1000)
    with pytest.raises(check.StateError, match="XGW_SNAPSHOT_PREDATES_INVOCATION"):
        check.rotation_evidence(tmp_path, (), "a" * 32, 1002, invocation_start_unix=1001)


@pytest.mark.parametrize("seconds", (0, 86_401))
def test_rotation_evidence_rejects_unbounded_journal_request(tmp_path, seconds):
    with pytest.raises(ValueError, match="journal window"):
        check.rotation_evidence(tmp_path, (), "a" * 32, window_seconds=seconds)


@pytest.mark.parametrize(("updated", "failure", "expected"), [
    (2000, None, "projected"),
    (2000, "inputs", "unavailable"),
    (2000, "private", "unavailable"),
    (1800, None, "skipped"),
])
def test_rotation_evidence_keeps_current_plan_and_observed_events_distinct(
    tmp_path, monkeypatch, updated, failure, expected,
):
    from docs.helpers import xray_restart_sections as projector

    _gui_status(tmp_path, updated=updated, state="DEGRADED", watchdog={"phase": "complete"})
    projected_root = tmp_path / "live"
    invocation = "a" * 32
    inputs = [json.dumps({
        "_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": invocation,
        "__REALTIME_TIMESTAMP": str((updated - 1) * 1_000_000),
        "MESSAGE": "подготовка поколения sing-box не выполнена: "
                   "смена поколения потребовала бы перезапуска Xray",
    })]
    plan = {"automatic_rotation": {"baseline_restart_reasons": ["секция metrics"],
                                   "reconciled_restart_reasons": []}}
    calls = []

    def preflight(paths, *, include_automatic):
        calls.append((paths.root, include_automatic))
        if failure == "inputs":
            raise projector.ProjectionError("INPUTS_CHANGED")
        if failure == "private":
            raise projector.config.ConfigError("private path")
        return plan

    monkeypatch.setattr(projector, "rotation_preflight", preflight)
    evidence = check.rotation_evidence(tmp_path, inputs, invocation, 2001,
                                       projection_root=projected_root)
    projection = evidence["current_projection"]
    assert projection["state"] == expected

    if expected == "skipped":
        assert calls == [] and evidence["journal"] is None
        assert projection["reason"] == "SNAPSHOT_NOT_FRESH"
        return
    assert calls == [(projected_root, True)]
    assert evidence["rotation"]["decision_status"] == "not_reported"
    assert evidence["journal"]["xray_restart_required_sections"]["unclassified_records"] == 1
    assert evidence["journal"]["xray_restart_required_sections"]["counts"]["metrics"] == 0
    if expected == "projected":
        assert projection["plan"] == plan
    else:
        assert projection["reason"] == (
            "INPUTS_CHANGED" if failure == "inputs" else "XRAY_PROJECTION_UNAVAILABLE"
        )
        assert "private" not in json.dumps(evidence)
