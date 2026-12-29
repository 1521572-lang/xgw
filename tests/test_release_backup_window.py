"""Exercise the rollback copy boundaries without a running gateway or real files."""

import pytest

from docs.helpers import release_backup_window as backup
from test_release_stable_health import DAEMON, snapshot


@pytest.fixture
def boundary(monkeypatch, tmp_path, request):
    row = snapshot(0)
    row["assembly"]["builds"] = 10
    count = getattr(request, "param", 5)
    row["members"].extend({"fingerprint": f"private-{n}", "alive": True} for n in range(count - 2))
    settings = {"etc/xgw/config.toml": "config", "etc/xgw/panel.json": "panel",
                "etc/xgw/sing-box/config.json": "opening"}
    opening = {"invocation": DAEMON.invocation, "since": row["since"], "slot": "blue", "port": 10809,
               "members": sorted(map(list, backup.window._member_keys(row["members"]))),
               "settings": settings.copy()}
    monkeypatch.setattr(backup.window, "daemon_identity", lambda: DAEMON)
    monkeypatch.setattr(backup.runtime, "read_snapshot", lambda root: row)
    monkeypatch.setattr(backup.runtime, "runtime", lambda root, now: ("blue", 10809))
    monkeypatch.setattr(backup.runtime, "settings", lambda root: settings.copy())
    monkeypatch.setattr(backup.time, "time", lambda: 2010)
    monkeypatch.setattr(backup.time, "monotonic", lambda: 510)

    def read(previous=None, **options):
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
