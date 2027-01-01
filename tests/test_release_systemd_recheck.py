"""Reproduce the two readiness observations without touching the host manager."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from docs.helpers import release_archive_window_readiness as check

UNITS = tuple(check.SYSTEMD_FRAGMENTS)
PENDING = "SYSTEMD_RELOAD_PENDING"
CHANGED = "SYSTEMD_REGISTRATION_CHANGED_DURING_READ"
UNKNOWN = "SYSTEMD_UNIT_STATE_UNCONFIRMED"


@pytest.mark.parametrize(("case", "before", "after", "issues", "state"), [
    ("clear", (), (), [], "CHECKS_PASSED"),
    ("all", UNITS, UNITS, [PENDING], "BLOCKED"),
    ("one", UNITS[:1], UNITS[:1], [PENDING], "BLOCKED"),
    ("appeared", (), UNITS, [PENDING, CHANGED], "BLOCKED"),
    ("disappeared", UNITS, (), [PENDING, CHANGED], "BLOCKED"),
    ("same-count", UNITS[:1], UNITS[1:2], [PENDING, CHANGED], "BLOCKED"),
    ("override", UNITS, UNITS, ["SYSTEMD_UNIT_OVERRIDES_PRESENT", PENDING, CHANGED], "BLOCKED"),
    ("timeout", (), (), [UNKNOWN, CHANGED], "BLOCKED"),
    ("unknown", (), (), [UNKNOWN], "BLOCKED"),
    ("restarted", (), (), ["SYSTEMD_DAEMON_CHANGED_DURING_READ"], "BLOCKED"),
    ("degraded", UNITS, UNITS, ["XGW_GATEWAY_NOT_HEALTHY", PENDING], "BLOCKED"),
    ("partial", (), (), [], "INCOMPLETE"),
    ("partial-pending", UNITS, UNITS, [PENDING], "BLOCKED"),
    ("legacy", UNITS, (), [PENDING], None),
])
def test_window_check_separates_healthy_snapshot_from_systemd(
    monkeypatch, tmp_path, case, before, after, issues, state,
):
    calls = []
    now = 1234.0
    identity = check.DaemonIdentity("private-invocation", 321, now - 60)
    partial = case.startswith("partial")

    def daemon():
        calls.append("daemon")
        if case == "restarted" and calls.count("daemon") == 2:
            return identity._replace(invocation="new-invocation")
        return identity

    def properties(unit, keys):
        assert keys == check.SYSTEMD_PROPERTIES
        calls.append(unit)
        second = "snapshot" in calls
        if unit == UNITS[0] and (case == "unknown" or (case == "timeout" and second)):
            raise subprocess.TimeoutExpired("private-command", 5)
        fragment = Path("/") / check.files.SYSTEMD / check.SYSTEMD_FRAGMENTS[unit]
        return {
            "LoadState": "loaded",
            "FragmentPath": str(fragment),
            "DropInPaths": "/private/override" if case == "override" and second else "",
            "NeedDaemonReload": "yes" if unit in (after if second else before) else "no",
        }

    def snapshot(root):
        calls.append("snapshot")
        return {
            "updated": now - 1, "state": "DEGRADED" if case == "degraded" else "HEALTHY",
            "daemon": True, "pending_restart": False, "xray": {"ok": True},
            "capture": {"mode": "on", "lifecycle": "connected"},
            "members": [{"alive": True, "name": "private-member"}] * 5,
        }

    monkeypatch.setattr(check.time, "time", lambda: now)
    monkeypatch.setattr(check, "daemon_identity", daemon)
    monkeypatch.setattr(check, "_unit_properties", properties)
    monkeypatch.setattr(check.runtime, "read_snapshot", snapshot)
    monkeypatch.setattr(check.files, "readiness", lambda *_: {"state": "BASELINE"})
    monkeypatch.setattr(check.files, "registered_units", lambda *_, **kw: {
        "missing": [], "modified": [], "differences": {"installed_unreadable": []},
    })
    monkeypatch.setattr(check.files, "release_bundle_status",
                        lambda *_: {"source": "VALID", "target": "MATCH"})
    monkeypatch.setattr(check, "desktop_entrypoints",
                        lambda *_: {"launcher": "MATCH", "desktop_file": "MATCH"})
    monkeypatch.setattr(check, "session_desktop_entrypoint", lambda *_: {"state": "MATCH"})
    result = check.assess(
        tmp_path, tmp_path, tmp_path, inspect_systemd=True, recheck_systemd=case != "legacy",
        inspect_unit_directives=True, inspect_desktop_entrypoints=True,
        desktop_data_dirs=None if partial else (tmp_path,),
    )
    assert result["blocked_by"] == issues
    assert result["snapshot"]["ready"] is (case != "degraded")
    assert "private" not in json.dumps(result) and "invocation" not in json.dumps(result)
    assert not list(tmp_path.iterdir())
    if case == "legacy":
        assert "window_check" not in result and "systemd_recheck" not in result
        assert calls == [*UNITS, "daemon", "snapshot", "daemon"]
        return
    assert calls == ["daemon", *UNITS, "snapshot", *UNITS, "daemon"]
    delta = result["systemd_recheck"]
    assert delta["pending_before"] == len(before) and delta["pending_after"] == len(after)
    assert result["systemd"]["reload_pending"] == list(before)
    assert delta["second"]["reload_pending"] == list(after)
    if UNKNOWN in issues:
        assert delta["state"] == "UNCONFIRMED"
    else:
        assert delta["state"] == ("CHANGED" if CHANGED in issues else "STABLE")
    if case == "same-count":
        assert delta["changed_units"] == sorted(UNITS[:2])
    assert result["window_check"] == {
        "state": state,
        "missing_checks": ["session_desktop_entrypoint"] if partial else [],
        "reload_pending_only": case in ("all", "one"),
    }


def test_recheck_requires_explicit_systemd_inspection(tmp_path):
    with pytest.raises(ValueError, match="requires systemd"):
        check.assess(tmp_path, tmp_path, tmp_path, recheck_systemd=True)


@pytest.mark.parametrize(("uid", "flags", "message"), [
    (1000, [], "--systemd-recheck requires --systemd"),
    (1000, ["--systemd"], "--systemd requires the current system root"),
    (0, ["--systemd"], "Use an ordinary user"),
])
def test_recheck_cli_guards(monkeypatch, capsys, tmp_path, uid, flags, message):
    monkeypatch.setattr(check.os, "geteuid", lambda: uid)
    monkeypatch.setattr(sys, "argv", [
        "readiness", "--archive", "missing.tar.gz", "--sha256", "0" * 64,
        "--baseline", str(tmp_path), "--root", str(tmp_path), "--systemd-recheck", *flags,
    ])
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2
    assert message in capsys.readouterr().err
