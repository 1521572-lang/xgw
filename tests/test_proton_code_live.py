import hashlib
import json
import os
import sqlite3
import subprocess
import tarfile
import time
from contextlib import closing

import pytest

from docs.helpers import proton_code_live as window
from docs.helpers.proton_code_rehearsal import BACKUP_PATHS, CODE_PATHS, fingerprint
from xgw.store import SCHEMA_VERSION

PREVIOUS_CANDIDATE = "d5026fb925b52c9f11c6c9590cfd45a9f559ad9e"
CURRENT_CANDIDATE = "06fbbf65bd517adbe1fdcd47b5690b60ae564a6b"
HANDOVER_CANDIDATE = "77877ecde63c46392c739c0f8c4e80df4706f88a"
KEYBOARD_CANDIDATE = "362c25dd76f297508ca88ec6c2e9bb2c58a7c609"
F1_WAN_CANDIDATE = "19211a6708d009d82f5e04c1e9a07440332f0c7a"
TRAFFIC_AUTH_CANDIDATE = "f75e21a0cd8167e9fdd45537c4d70a2297877bef"
ROTATION_BUDGET_CANDIDATE = "a051a30db9d737076a52cca0b051bd348daa97c9"
SESSION_EXPIRY_CANDIDATE = "af5c1409cb5a9af8fbdf0ab3f9bbb64db8d44938"
FREEPOOL_WARNING_CANDIDATE = "2e8e7e6e60bbdc8f9939b1835cfbfaab2970c907"
METRIC_KEYBOARD_CANDIDATE = "b66c9e45b91d83d9fef7f67a8f7b3ac91715b1b3"
ROTATION_DECISION_CANDIDATE = "0389d54fdca732c3f5643252837d2f19637c04bf"
XRAY_RESTART_SECTIONS_CANDIDATE = "fdc9174d2483a80666155da627ce7e69f665f896"
XRAY_MEMBER_MATCH_CANDIDATE = "08330aecd80fcb8dd329af51f1bc7eceef9adcd3"
F1_TOOLTIP_CONTEXT_CANDIDATE = "0545dfb10bebaa55252e958868f0169d676a4798"
F1_TOOLTIP_SCROLL_CANDIDATE = "9ed45471681bd0eb588ace7a864bfe6101a74be1"
NAVIGATION_ENTER_CANDIDATE = "7b6d8ca5ab09bceaed6fae47fbf0666431772f13"
NAVIGATION_HOME_END_CANDIDATE = "8b231684724531d10be054bee231b6e574147a8b"
NAVIGATION_ARROWS_CANDIDATE = "722fa3f7cc7d1fde95d3c6525157e86e0b495dcb"
TOOLTIP_MOUSE_HANDOFF_CANDIDATE = "2a1c0f0d03d1d7c3959cc193214c6089155a9e7c"


def test_handover_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[HANDOVER_CANDIDATE] == (
        "02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f"
    )


def test_keyboard_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[KEYBOARD_CANDIDATE] == (
        "018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6"
    )


def test_f1_wan_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[F1_WAN_CANDIDATE] == (
        "d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc"
    )


def test_traffic_auth_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[TRAFFIC_AUTH_CANDIDATE] == (
        "979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f"
    )


def test_rotation_budget_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[ROTATION_BUDGET_CANDIDATE] == (
        "0d0238d11d7c3576254a99205eeda4f3b6369c2c94ff82218c97dd32b77f9465"
    )


def test_session_expiry_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[SESSION_EXPIRY_CANDIDATE] == (
        "ce1fe3c58a83d7c05adbe8f53b4f3c28398293136c68b438b06ac593b9c16d77"
    )


def test_freepool_warning_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[FREEPOOL_WARNING_CANDIDATE] == (
        "84736424d414509debdee6485fa79a405ae5bad873f5435b9f251b9608ff5dc6"
    )


def test_metric_keyboard_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[METRIC_KEYBOARD_CANDIDATE] == (
        "a213d861ba410809688aa0c6297c138e10da2cd52482c80a6405bc51b41ff622"
    )


def test_rotation_decision_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[ROTATION_DECISION_CANDIDATE] == (
        "35470528badea2a4a3309ac469acdfee5bd9001d35b6e2daae268c0e70a6c5fe"
    )


def test_xray_restart_sections_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[XRAY_RESTART_SECTIONS_CANDIDATE] == (
        "b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045"
    )


def test_xray_member_match_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[XRAY_MEMBER_MATCH_CANDIDATE] == (
        "25ae1350b9b46410f2b74f5c8be45b072a54cbc64d5d39295fec9f24850d17c2"
    )


def test_f1_tooltip_context_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[F1_TOOLTIP_CONTEXT_CANDIDATE] == (
        "b9115e57770d5830e47e2693fa2296cabe51060ddda2c104f9d3fc17f34635c7"
    )


def test_f1_tooltip_scroll_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[F1_TOOLTIP_SCROLL_CANDIDATE] == (
        "d494d1fbe98357addcc9c166247078cab255f8e5eb2901257924db6b2a9698ce"
    )


def test_navigation_enter_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[NAVIGATION_ENTER_CANDIDATE] == (
        "d70583072a151d76680d45015a4d4859339dbba99775b478c5a42e9c9ed37cef"
    )


def test_navigation_home_end_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[NAVIGATION_HOME_END_CANDIDATE] == (
        "6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a"
    )


def test_navigation_arrows_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[NAVIGATION_ARROWS_CANDIDATE] == (
        "d7579e73f08d088ad26fbb2aeb7f992e4c6108707ccd2c2bf15db7fad3af92a5"
    )


def test_tooltip_mouse_handoff_candidate_pins_the_accepted_archive():
    assert window.ACCEPTED_RELEASES[TOOLTIP_MOUSE_HANDOFF_CANDIDATE] == (
        "d07884d4fa78696cc5e8c4504bd0de05c04cd49ef13b1fd27b1a3c45c7292f19"
    )


@pytest.mark.parametrize("changed", [False, True])
@pytest.mark.parametrize(
    "candidate", [None, PREVIOUS_CANDIDATE, CURRENT_CANDIDATE, HANDOVER_CANDIDATE,
                  KEYBOARD_CANDIDATE, F1_WAN_CANDIDATE, TRAFFIC_AUTH_CANDIDATE,
                  ROTATION_BUDGET_CANDIDATE, SESSION_EXPIRY_CANDIDATE, FREEPOOL_WARNING_CANDIDATE,
                  METRIC_KEYBOARD_CANDIDATE, ROTATION_DECISION_CANDIDATE,
                  XRAY_RESTART_SECTIONS_CANDIDATE, XRAY_MEMBER_MATCH_CANDIDATE,
                  F1_TOOLTIP_CONTEXT_CANDIDATE, F1_TOOLTIP_SCROLL_CANDIDATE,
                  NAVIGATION_ENTER_CANDIDATE, NAVIGATION_HOME_END_CANDIDATE,
                  NAVIGATION_ARROWS_CANDIDATE, TOOLTIP_MOUSE_HANDOFF_CANDIDATE],
    ids=["legacy", "previous", "current", "handover", "keyboard", "f1-wan", "traffic-auth",
         "rotation-budget", "session-expiry", "freepool-warning", "metric-keyboard",
         "rotation-decision",
         "xray-restart-sections", "xray-member-match", "f1-tooltip-context",
         "f1-tooltip-scroll", "navigation-enter", "navigation-home-end", "navigation-arrows",
         "tooltip-mouse-handoff"],
)
def test_unpack_release_checks_digest_before_extraction(tmp_path, monkeypatch, changed, candidate):
    archive = tmp_path / "release.tar.gz"
    marker = tmp_path / "marker"
    marker.write_bytes(b"accepted")
    with tarfile.open(archive, "w:gz") as bundle:
        bundle.add(marker, arcname="xgw/marker")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if candidate is None:
        monkeypatch.setattr(window, "RELEASE_SHA256", digest)
    else:
        monkeypatch.setitem(window.ACCEPTED_RELEASES, candidate, digest)
        with pytest.raises(window.live.WindowError, match="SHA-256 mismatch"):
            window.unpack_release(tmp_path)
        assert not (tmp_path / "xgw").exists()
    if changed:
        with archive.open("ab") as stream:
            stream.write(b"changed")
        with pytest.raises(window.live.WindowError, match="SHA-256 mismatch"):
            window.unpack_release(tmp_path, candidate=candidate)
        assert not (tmp_path / "xgw").exists()
    else:
        source = window.unpack_release(tmp_path, candidate=candidate)
        assert (source / "marker").read_bytes() == b"accepted"


def test_unpack_release_rejects_an_unaccepted_candidate_before_opening_archive(tmp_path):
    with pytest.raises(window.live.WindowError, match="no accepted archive"):
        window.unpack_release(tmp_path, candidate="0" * 40)
    assert not (tmp_path / "xgw").exists()


@pytest.mark.parametrize("outcome", ["https_failure", "malformed_status"])
def test_failed_control_restores_exact_installed_code(tmp_path, monkeypatch, capsys, outcome):
    _exercise_install(tmp_path, monkeypatch, capsys, outcome)


@pytest.mark.parametrize("section", ["root", "xray", "capture"])
def test_healthy_status_rejects_non_object_sections(tmp_path, section):
    status = tmp_path / "run/xgw/status.json"
    status.parent.mkdir(parents=True)
    snapshot = {
        "daemon": True, "state": "HEALTHY", "updated": time.time(),
        "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
        "pending_restart": False,
    }
    if section == "root":
        snapshot = ["unexpected"]
    else:
        snapshot[section] = ["unexpected"]
    status.write_text(json.dumps(snapshot))
    with pytest.raises(window.live.WindowError, match="XGW_STATUS_UNREADY"):
        window.healthy_status(tmp_path, not_before=0)


@pytest.mark.parametrize(("updated", "accepted"), [(998, False), (999, True), (1001, False)])
def test_healthy_status_respects_freshness_since_start(tmp_path, monkeypatch, updated, accepted):
    status = tmp_path / "run/xgw/status.json"
    status.parent.mkdir(parents=True)
    status.write_text(json.dumps({
        "daemon": True, "state": "HEALTHY", "updated": updated, "pending_restart": False,
        "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
    }))
    monkeypatch.setattr(window.time, "time", lambda: 1000)
    if accepted:
        window.healthy_status(tmp_path, not_before=999)
    else:
        with pytest.raises(window.live.WindowError, match="XGW_STATUS_UNREADY"):
            window.healthy_status(tmp_path, not_before=999)


@pytest.mark.parametrize("outcome", ["blocked_capture_before_apply", "unknown_restart_after_start"])
def test_install_requires_the_same_health_as_preflight(tmp_path, monkeypatch, capsys, outcome):
    _exercise_install(tmp_path, monkeypatch, capsys, outcome)


@pytest.mark.parametrize("outcome", [
    "degraded_during_precheck_https", "degraded_during_postcheck_https",
])
def test_install_rechecks_health_after_https(tmp_path, monkeypatch, capsys, outcome):
    _exercise_install(tmp_path, monkeypatch, capsys, outcome)


@pytest.mark.parametrize("outcome", ["changed_digest", "success"])
def test_install_checks_frozen_manifest(tmp_path, monkeypatch, capsys, outcome):
    _exercise_install(tmp_path, monkeypatch, capsys, outcome)


def _exercise_install(tmp_path, monkeypatch, capsys, outcome):
    root = tmp_path / "root"
    candidate = tmp_path / "release"
    work = tmp_path / "window"
    backup = work / "current-payload.tar"
    work.mkdir()
    for path in CODE_PATHS[:2]:
        directory = root / path
        directory.mkdir(parents=True)
        (directory / "old").write_bytes(b"old")
    for path in (*BACKUP_PATHS[2:], *window.SHARED_PATHS):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"{}\n" if path.name == "panel.json" else b"\n")
    database = root / window.DB
    database.parent.mkdir(parents=True)
    with closing(sqlite3.connect(database)) as db:
        db.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
    original_file = root / CODE_PATHS[0] / "old"
    timestamp = 1_767_016_800_123_456_789
    os.utime(original_file, ns=(timestamp, timestamp))
    subprocess.run(
        ["/usr/bin/tar", "--create", "--format=pax", "--numeric-owner", "--directory", str(root),
         "--file", str(backup), "--", *(path.as_posix() for path in BACKUP_PATHS)],
        check=True, timeout=30,
    )
    original = fingerprint(root, BACKUP_PATHS)
    status = root / "run/xgw/status.json"
    status.parent.mkdir(parents=True)

    def healthy():
        status.write_text(json.dumps({
            "daemon": True, "state": "HEALTHY", "updated": time.time(),
            "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
            "pending_restart": False,
        }))

    healthy()
    units = {name: "ActiveState=active\nMainPID=20\n" for name in window.live.CORES}
    units[window.live.DAEMON] = "ActiveState=active\nMainPID=30\n"
    monkeypatch.setattr(window.live, "units", lambda: units.copy())
    monkeypatch.setattr(window.live, "entrypoint", lambda: (root / CODE_PATHS[-1]).read_bytes())
    for name, body in (("src/xgw/new", b"new"), ("vpn_ui/xgw/locations.py", b"gui"),
                       ("packaging/old", b"old"), ("config.example.toml", b"\n")):
        path = candidate / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)

    def install(source):
        directory = root / CODE_PATHS[0]
        (directory / "old").unlink()
        (directory / "new").write_bytes(b"new")
        gui = directory / "_desktop/vpn_ui/xgw/locations.py"
        gui.parent.mkdir(parents=True)
        if outcome == "changed_digest":
            # Changing both copies must not change the pre-install reference.
            (source / "vpn_ui/xgw/locations.py").write_bytes(b"changed")
        gui.write_bytes((source / "vpn_ui/xgw/locations.py").read_bytes())

    monkeypatch.setattr(window.live, "install", install)
    starts = iter((31, 32))
    calls = []
    command = window.live.run

    def run(argv, *, timeout):
        if argv[0] != "/usr/bin/systemctl":
            return command(argv, timeout=timeout)
        assert argv[2] == window.live.DAEMON
        calls.append(argv[1])
        if argv[1] == "start":
            units[window.live.DAEMON] = f"ActiveState=active\nMainPID={next(starts)}\n"
            healthy()
        return ""

    monkeypatch.setattr(window.live, "run", run)
    if outcome in ("malformed_status", "unknown_restart_after_start"):
        start = window.start

        def start_then_replace_snapshot(root):
            since = start(root)
            if calls == ["start"]:
                if outcome == "malformed_status":
                    status.write_text('["unexpected"]')
                else:
                    snapshot = json.loads(status.read_text())
                    snapshot["pending_restart"] = None
                    status.write_text(json.dumps(snapshot))
            return since

        monkeypatch.setattr(window, "start", start_then_replace_snapshot)

    responses = iter((True, outcome != "https_failure", True))
    calls_at_degradation = {
        "degraded_during_precheck_https": [],
        "degraded_during_postcheck_https": ["start"],
    }

    def https(port):
        assert port == 10809
        if not next(responses):
            raise window.live.WindowError("HTTPS_CONTROL_FAILED")
        if calls == calls_at_degradation.get(outcome):
            snapshot = json.loads(status.read_text())
            snapshot.update(state="DEGRADED", updated=time.time())
            status.write_text(json.dumps(snapshot))

    monkeypatch.setattr(window.live, "https", https)
    if outcome == "blocked_capture_before_apply":
        snapshot = json.loads(status.read_text())
        snapshot["capture"]["lifecycle"] = "blocked"
        status.write_text(json.dumps(snapshot))
    if outcome in ("blocked_capture_before_apply", "degraded_during_precheck_https"):
        with pytest.raises(window.live.WindowError, match="XGW_STATUS_UNREADY"):
            window.run_window(root, candidate, backup, work)
        assert not calls
        assert fingerprint(root, BACKUP_PATHS) == original
        return
    if outcome == "success":
        window.run_window(root, candidate, backup, work)
        assert calls == ["start"]
        assert "APPLY=PASS FILES=4 " in capsys.readouterr().out
        return

    with pytest.raises(window.live.WindowError, match="CANDIDATE_REJECTED"):
        window.run_window(root, candidate, backup, work)

    output = capsys.readouterr().out
    assert "ROLLBACK=PASS" in output
    if outcome == "changed_digest":
        assert "INSTALLED_PAYLOAD_MISMATCH" in output
        assert calls == ["stop", "start"]
    else:
        reason = "HTTPS_CONTROL_FAILED" if outcome == "https_failure" else "XGW_STATUS_UNREADY"
        assert reason in output
        assert calls == ["start", "stop", "start"]
    assert fingerprint(root, BACKUP_PATHS) == original
    assert original_file.stat().st_mtime_ns == timestamp
    assert (work / "rejected" / CODE_PATHS[0] / "new").read_bytes() == b"new"
