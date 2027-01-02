"""Exercise the rollback copy boundaries without a running gateway or real files."""

import pytest
from test_release_stable_health import DAEMON, snapshot

from docs.helpers import release_backup_window as backup
from docs.helpers.release_native_audit import MOBILE_REHEARSAL


@pytest.fixture
def boundary(monkeypatch, tmp_path, request):
    row = snapshot(0)
    row["assembly"]["builds"] = 10
    count = getattr(request, "param", 5)
    row["members"].extend({"fingerprint": f"private-{n}", "alive": True} for n in range(count - 2))
    settings = {"etc/xgw/config.toml": "config", "etc/xgw/panel.json": "panel",
                "etc/xgw/sing-box/config.json": "opening"}
    opening = {"invocation": DAEMON.invocation, "since": row["since"], "slot": "blue",
               "port": 10809,
               "members": sorted(map(list, backup.window._member_keys(row["members"]))),
               "settings": settings.copy()}
    monkeypatch.setattr(backup.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(backup.runtime, "read_snapshot", lambda root: row)
    monkeypatch.setattr(backup.runtime, "runtime", lambda root, now: ("blue", 10809))
    monkeypatch.setattr(backup.runtime, "settings", lambda root: settings.copy())
    monkeypatch.setattr(backup.time, "time", lambda: 2010)
    monkeypatch.setattr(backup.time, "monotonic", lambda: 510)

    def read(previous=None, *, readiness=None, sampler=backup.sample_after_r5_window, **options):
        if readiness is not None:
            return sampler(tmp_path, opening, readiness, previous=previous)
        return backup.sample(tmp_path, opening, previous=previous, **options)

    return read, row, settings


def test_backup_window_pins_current_generation_after_strict_readiness(boundary):
    read, row, settings = boundary
    settings["etc/xgw/sing-box/config.json"] = "new-generation"
    anchor = read()
    row["members"].reverse()
    row["updated"] += 10
    row["watchdog"]["health_observed"] += 10
    assert read(anchor)["settings"] == anchor["settings"] == settings
    assert anchor["builds"] == 10


def test_backup_window_refuses_generation_change_during_copy(boundary):
    read, _, settings = boundary
    anchor = read()
    settings["etc/xgw/sing-box/config.json"] = "changed"
    with pytest.raises(backup.runtime.StateError, match="XGW_RUNTIME_CHANGED_DURING_BACKUP"):
        read(anchor)


@pytest.mark.parametrize("key", ["etc/xgw/config.toml", "etc/xgw/panel.json"])
def test_backup_window_keeps_original_user_settings(boundary, key):
    read, _, settings = boundary
    settings[key] = "changed"
    with pytest.raises(backup.runtime.StateError, match="XGW_SETTINGS_CHANGED"):
        read()


@pytest.mark.parametrize("change, reason", [
    ("busy", "XGW_ASSEMBLY_IDLE_UNCONFIRMED"),
    ("hidden_build", "XGW_ASSEMBLY_CHANGED_DURING_BACKUP"),
    ("missing_count", "XGW_ASSEMBLY_COUNT_UNCONFIRMED"),
    ("unmeasured", "XGW_MEMBERS_UNMEASURED"),
    ("dead", "XGW_MEMBERS_UNAVAILABLE"),
    ("replacement", "XGW_MEMBERS_CHANGED"),
    ("regression", "XGW_BACKUP_OBSERVATION_GAP"),
    ("stale", "XGW_SNAPSHOT_NOT_FRESH"),
])
def test_backup_window_blocks_changed_or_unconfirmed_state(boundary, change, reason):
    read, row, _ = boundary
    anchor = read()
    if change == "busy":
        row["assembly"]["state"] = "building"
    elif change == "hidden_build":
        row["assembly"]["builds"] += 1
    elif change == "missing_count":
        del row["assembly"]["builds"]
    elif change == "unmeasured":
        row["members"][0]["alive"] = None
    elif change == "dead":
        row["members"][0]["alive"] = False
    elif change == "replacement":
        row["members"][0]["fingerprint"] = "private-new"
    elif change == "regression":
        row["watchdog"]["health_observed"] -= 1
    elif change == "stale":
        row["updated"] -= 200
    with pytest.raises(backup.runtime.StateError, match=reason):
        read(anchor)


def test_backup_window_blocks_daemon_restart_during_read(boundary, monkeypatch):
    read, _, _ = boundary
    identities = iter([DAEMON, DAEMON._replace(pid=1234)])
    monkeypatch.setattr(backup.window, "daemon_identity", identities.__next__)
    with pytest.raises(backup.runtime.StateError, match="SYSTEMD_DAEMON_CHANGED_DURING_BACKUP"):
        read()


def test_backup_window_blocks_slot_change(boundary, monkeypatch):
    read, _, _ = boundary
    anchor = read()
    monkeypatch.setattr(backup.runtime, "runtime", lambda root, now: ("green", 10809))
    with pytest.raises(backup.runtime.StateError, match="XGW_ROUTE_CHANGED_DURING_BACKUP"):
        read(anchor)


@pytest.mark.parametrize("boundary", [3], indirect=True)
def test_backup_window_binds_three_measured_members_to_the_opening(boundary):
    read, row, _ = boundary
    with pytest.raises(backup.runtime.StateError, match="XGW_MEMBERS_CHANGED"):
        read()
    anchor = read(expected_members=3)
    row["members"].reverse()
    read(anchor, expected_members=3)
    row["members"][0]["fingerprint"] = "private-replacement"
    with pytest.raises(backup.runtime.StateError, match="XGW_MEMBERS_CHANGED"):
        read(anchor, expected_members=3)


@pytest.mark.parametrize("count", [0, True, 3])
def test_backup_window_rejects_wrong_member_count(boundary, count):
    read, _, _ = boundary
    with pytest.raises(backup.runtime.StateError, match="XGW_MEMBERS_CHANGED"):
        read(expected_members=count)


@pytest.fixture
def r5_readiness():
    return {
        "archives": {"baseline_sha256": MOBILE_REHEARSAL,
                     "upgrade_sha256": backup.window.SUBSCRIPTION_PICKER_R5_SHA256},
        "window_check": {"state": "CHECKS_PASSED", "missing_checks": []},
        "blocked_by": [], "daemon_snapshot": "current",
        "health_window": {"stable": True, "reason": None, "required_s": 300,
                          "observed_s": 300, "measurement_span_s": 300},
        "snapshot": {"ready": True, "snapshot_time_state": "fresh",
                     "measured_health_required": True,
                     "members": {"alive": 3, "dead": 0, "unmeasured": 0}, "spares": {"total": 58}},
    }


@pytest.fixture
def r6_readiness(r5_readiness):
    r5_readiness["archives"]["upgrade_sha256"] = backup.window.SUBSCRIPTION_PICKER_R6_SHA256
    r5_readiness["installed"] = {
        "state": "BASELINE", "code_only": False, "expected": 636, "changed": 8,
        "matched_baseline": 636, "matched_candidate": 628, "missing": 0, "extra": 0, "drift": 0,
    }
    r5_readiness["registered_units"] = {"expected": 10, "matched": 10}
    r5_readiness["release_bundle"] = {"source": "VALID", "target": "MATCH"}
    return r5_readiness


@pytest.mark.parametrize("boundary", [3], indirect=True)
def test_r5_backup_handoff_reordered(boundary, r5_readiness):
    _check_reordered(boundary, r5_readiness, backup.sample_after_r5_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
def test_r6_backup_handoff_reordered(boundary, r6_readiness):
    _check_reordered(boundary, r6_readiness, backup.sample_after_r6_window)


@pytest.fixture
def a31_readiness(r6_readiness):
    r6_readiness["archives"].update(
        upgrade_sha256=backup.window.A31_ARCHIVE_SHA256,
        sidecar_sha256=backup.window.A31_SIDECAR_SHA256,
    )
    r6_readiness["installed"].update(changed=71, matched_candidate=565)
    return r6_readiness


@pytest.mark.parametrize("boundary", [3], indirect=True)
def test_a31_backup_handoff_reordered(boundary, a31_readiness):
    _check_reordered(boundary, a31_readiness, backup.sample_after_a31_window)


@pytest.fixture
def deferred_hosts_readiness(a31_readiness):
    a31_readiness["archives"].update(
        upgrade_sha256=backup.window.A31_DEFERRED_HOSTS_SHA256,
        sidecar_sha256=backup.window.A31_DEFERRED_HOSTS_SIDECAR_SHA256,
    )
    return a31_readiness


@pytest.mark.parametrize("boundary", [3], indirect=True)
def test_a31_deferred_hosts_backup_reordered(boundary, deferred_hosts_readiness):
    _check_reordered(boundary, deferred_hosts_readiness, backup.sample_after_a31_deferred_hosts_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault", ["old_pair", "new_pair_as_old", "old_sidecar", "old_archive", "missing_sidecar"])
def test_a31_deferred_hosts_rejects_mixed_backup(boundary, deferred_hosts_readiness, monkeypatch, fault):
    read, _, _ = boundary
    gate = deferred_hosts_readiness
    sampler = backup.sample_after_a31_deferred_hosts_window
    anchor = read(readiness=gate, sampler=sampler)
    reason = "A31_DEFERRED_HOSTS_BACKUP_ARCHIVE_MISMATCH"
    if fault == "new_pair_as_old":
        sampler = backup.sample_after_a31_window
        reason = "A31_BACKUP_ARCHIVE_MISMATCH"
    if fault in ("old_pair", "old_sidecar"):
        gate["archives"]["sidecar_sha256"] = backup.window.A31_SIDECAR_SHA256
    if fault in ("old_pair", "old_archive"):
        gate["archives"]["upgrade_sha256"] = backup.window.A31_ARCHIVE_SHA256
    if fault == "missing_sidecar":
        del gate["archives"]["sidecar_sha256"]
    monkeypatch.setattr(backup.window, "daemon_identity", lambda: pytest.fail("unexpected read"))
    with pytest.raises(backup.runtime.StateError, match=reason):
        read(anchor, readiness=gate, sampler=sampler)


def _check_reordered(boundary, readiness, sampler):
    read, row, settings = boundary
    with pytest.raises(backup.runtime.StateError, match="XGW_MEMBERS_CHANGED"):
        read()  # The R2 call without a strict result still requires five members.
    anchor = read(readiness=readiness, sampler=sampler)
    row["members"].reverse()
    row["updated"] += 10
    row["watchdog"]["health_observed"] += 10
    end = read(anchor, readiness=readiness, sampler=sampler)
    assert end["settings"] == anchor["settings"] == settings
    assert end["builds"] == anchor["builds"] == 10


GATE_FAULTS = [
    ("wrong_pair", "R5_BACKUP_ARCHIVE_MISMATCH"),
    ("blocked", "R5_BACKUP_WINDOW_UNCONFIRMED"),
    ("unstable", "R5_BACKUP_WINDOW_UNCONFIRMED"),
    ("short", "R5_BACKUP_WINDOW_UNCONFIRMED"),
    ("stale", "R5_BACKUP_WINDOW_UNCONFIRMED"),
    ("unmeasured", "R5_BACKUP_MEMBERS_UNCONFIRMED"),
    ("empty", "R5_BACKUP_MEMBERS_UNCONFIRMED"),
    ("missing", "R5_BACKUP_WINDOW_UNCONFIRMED"),
    ("incomplete", "R5_BACKUP_WINDOW_UNCONFIRMED"),
]


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", GATE_FAULTS)
def test_r5_backup_handoff_rejects_gate(boundary, r5_readiness, monkeypatch, fault, reason):
    _check_gate(boundary, r5_readiness, monkeypatch, fault, reason, backup.sample_after_r5_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", [
    (fault, reason.replace("R5_", "R6_")) for fault, reason in GATE_FAULTS
])
def test_r6_backup_handoff_rejects_gate(boundary, r6_readiness, monkeypatch, fault, reason):
    _check_gate(boundary, r6_readiness, monkeypatch, fault, reason, backup.sample_after_r6_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", [
    (fault, reason.replace("R5_", "A31_")) for fault, reason in GATE_FAULTS
])
def test_a31_backup_handoff_rejects_gate(boundary, a31_readiness, monkeypatch, fault, reason):
    _check_gate(boundary, a31_readiness, monkeypatch, fault, reason, backup.sample_after_a31_window)


def _check_gate(boundary, gate, monkeypatch, fault, reason, sampler):
    read, _, _ = boundary
    if fault == "wrong_pair":
        gate["archives"]["upgrade_sha256"] = (
            backup.window.SUBSCRIPTION_PICKER_R5_SHA256 if sampler is backup.sample_after_r6_window
            else backup.window.SUBSCRIPTION_PICKER_SHA256
        )
    elif fault == "blocked":
        gate["blocked_by"].append("MOBILE_REGISTERED_UNITS_MISMATCH")
    elif fault == "unstable":
        gate["health_window"]["stable"] = False
    elif fault == "short":
        gate["health_window"]["measurement_span_s"] = 299
    elif fault == "stale":
        gate["snapshot"]["snapshot_time_state"] = "expired"
    elif fault == "unmeasured":
        gate["snapshot"]["members"].update(alive=2, unmeasured=1)
    elif fault == "empty":
        gate["snapshot"]["members"]["alive"] = 0
    elif fault == "missing":
        del gate["window_check"]
    elif fault == "incomplete":
        gate["window_check"]["missing_checks"].append("desktop_entrypoints")
    monkeypatch.setattr(backup.window, "daemon_identity", lambda: pytest.fail("unexpected read"))
    with pytest.raises(backup.runtime.StateError, match=reason):
        read(readiness=gate, sampler=sampler)


@pytest.mark.parametrize(
    "fault", ["wrong_base", "r6_for_r5", "missing_layout", "overlap", "units", "bundle"]
)
def test_r6_backup_handoff_rejects_layout(boundary, r6_readiness, monkeypatch, fault):
    read, _, _ = boundary
    sampler = backup.sample_after_r6_window
    reason = "R6_BACKUP_LAYOUT_MISMATCH"
    if fault == "wrong_base":
        r6_readiness["archives"]["baseline_sha256"] = backup.window.SUBSCRIPTION_PICKER_R5_SHA256
        reason = "R6_BACKUP_ARCHIVE_MISMATCH"
    elif fault == "r6_for_r5":
        sampler = backup.sample_after_r5_window
        reason = "R5_BACKUP_ARCHIVE_MISMATCH"
    elif fault == "missing_layout":
        del r6_readiness["installed"]
    elif fault == "overlap":
        r6_readiness["installed"]["matched_candidate"] = 629
    elif fault == "units":
        r6_readiness["registered_units"]["matched"] = 9
    elif fault == "bundle":
        r6_readiness["release_bundle"]["target"] = "ABSENT"
    monkeypatch.setattr(backup.window, "daemon_identity", lambda: pytest.fail("unexpected read"))
    with pytest.raises(backup.runtime.StateError, match=reason):
        read(readiness=r6_readiness, sampler=sampler)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault", [
    "missing_sidecar", "wrong_sidecar", "r6_for_a31", "missing_layout", "overlap", "units", "bundle",
])
def test_a31_backup_handoff_rejects_layout(boundary, a31_readiness, monkeypatch, fault):
    read, _, _ = boundary
    reason = "A31_BACKUP_LAYOUT_MISMATCH"
    if fault in ("missing_sidecar", "wrong_sidecar", "r6_for_a31"):
        reason = "A31_BACKUP_ARCHIVE_MISMATCH"
    if fault == "missing_sidecar":
        del a31_readiness["archives"]["sidecar_sha256"]
    elif fault == "wrong_sidecar":
        a31_readiness["archives"]["sidecar_sha256"] = "0" * 64
    elif fault == "r6_for_a31":
        a31_readiness["archives"]["upgrade_sha256"] = backup.window.SUBSCRIPTION_PICKER_R6_SHA256
    elif fault == "missing_layout":
        del a31_readiness["installed"]
    elif fault == "overlap":
        a31_readiness["installed"]["matched_candidate"] = 566
    elif fault == "units":
        a31_readiness["registered_units"]["matched"] = 9
    elif fault == "bundle":
        a31_readiness["release_bundle"]["source"] = "INVALID"
    monkeypatch.setattr(backup.window, "daemon_identity", lambda: pytest.fail("unexpected read"))
    with pytest.raises(backup.runtime.StateError, match=reason):
        read(readiness=a31_readiness, sampler=backup.sample_after_a31_window)


DRIFT_FAULTS = [
    ("count", "XGW_MEMBERS_CHANGED"),
    ("replacement", "XGW_MEMBERS_CHANGED"),
    ("build", "XGW_ASSEMBLY_CHANGED_DURING_BACKUP"),
    ("settings", "XGW_SETTINGS_CHANGED"),
    ("daemon", "SYSTEMD_DAEMON_CHANGED_DURING_BACKUP"),
    ("gap", "XGW_BACKUP_OBSERVATION_GAP"),
]


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", DRIFT_FAULTS)
def test_r5_backup_handoff_rejects_drift(boundary, r5_readiness, monkeypatch, fault, reason):
    _check_drift(boundary, r5_readiness, monkeypatch, fault, reason, backup.sample_after_r5_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", DRIFT_FAULTS)
def test_r6_backup_handoff_rejects_drift(boundary, r6_readiness, monkeypatch, fault, reason):
    _check_drift(boundary, r6_readiness, monkeypatch, fault, reason, backup.sample_after_r6_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", DRIFT_FAULTS)
def test_a31_backup_handoff_rejects_drift(boundary, a31_readiness, monkeypatch, fault, reason):
    _check_drift(boundary, a31_readiness, monkeypatch, fault, reason, backup.sample_after_a31_window)


@pytest.mark.parametrize("boundary", [3], indirect=True)
@pytest.mark.parametrize("fault,reason", DRIFT_FAULTS)
def test_a31_deferred_hosts_rejects_drift(boundary, deferred_hosts_readiness, monkeypatch, fault, reason):
    _check_drift(boundary, deferred_hosts_readiness, monkeypatch, fault, reason,
                 backup.sample_after_a31_deferred_hosts_window)


def _check_drift(boundary, readiness, monkeypatch, fault, reason, sampler):
    read, row, settings = boundary
    anchor = read(readiness=readiness, sampler=sampler)
    if fault == "count":
        readiness["snapshot"]["members"]["alive"] = 2
    elif fault == "replacement":
        row["members"][-1]["fingerprint"] = "private-replacement"
    elif fault == "build":
        row["assembly"]["builds"] += 1
    elif fault == "settings":
        settings["etc/xgw/panel.json"] = "new-panel"
    elif fault == "daemon":
        monkeypatch.setattr(backup.window, "daemon_identity",
                            lambda: DAEMON._replace(invocation="private-new-invocation"))
    elif fault == "gap":
        row["watchdog"]["health_observed"] -= 1
    with pytest.raises(backup.runtime.StateError, match=reason):
        read(anchor, readiness=readiness, sampler=sampler)
