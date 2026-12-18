import json
import subprocess
import time
from pathlib import Path

import pytest
from test_zapret2_bundle import make_bundle

from docs.helpers import install_code_readiness as files
from docs.helpers import release_archive_window_readiness as check
from xgw import zapret2_bundle
from xgw.install import UNIT_FILES


@pytest.mark.parametrize(("state", "changes", "daemon_case", "blocked_by"), [
    ("HEALTHY", False, None, []),
    ("DEGRADED", False, None, ["XGW_GATEWAY_NOT_HEALTHY"]),
    ("MISSING", True, None, ["BASELINE_FILES_NOT_MATCHED", "RELEASE_BUNDLE_BLOCKED",
                             "REGISTERED_UNITS_INCOMPLETE", "XGW_SNAPSHOT_UNREADABLE"]),
    ("HEALTHY", False, "overrides", ["SYSTEMD_UNIT_OVERRIDES_PRESENT", "SYSTEMD_RELOAD_PENDING"]),
    ("HEALTHY", False, "current", []),
    ("HEALTHY", False, "previous", ["XGW_SNAPSHOT_PREDATES_DAEMON"]),
    ("HEALTHY", False, "changed", ["SYSTEMD_DAEMON_CHANGED_DURING_READ"]),
    ("HEALTHY", False, "unconfirmed", ["SYSTEMD_DAEMON_STATE_UNCONFIRMED"]),
    ("HEALTHY", False, "not_fresh", ["XGW_SNAPSHOT_NOT_FRESH"]),
])
def test_release_window_observations_are_read_only(
    tmp_path, monkeypatch, state, changes, daemon_case, blocked_by,
):
    baseline, candidate, root = (tmp_path / name for name in ("baseline", "candidate", "root"))
    example = "config.example.toml"
    payload = {"src/xgw/daemon.py": "old code", "vpn_ui/qt.py": "old GUI", example: "example"}
    payload.update({f"packaging/{name}": name for name in UNIT_FILES})

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    for name, content in payload.items():
        write(baseline / name, content)
        replacement = "new code" if name == "src/xgw/daemon.py" else content
        write(candidate / name, replacement)
        path = Path(name)
        if name == example:
            write(root / files.EXAMPLE, content)
        else:
            for source, dest in files.LAYOUT:
                if path.is_relative_to(source):
                    write(root / dest / path.relative_to(source), content)
                    break
    for name in UNIT_FILES:
        write(root / files.SYSTEMD / name, name)
    make_bundle(candidate / zapret2_bundle.RELATIVE)
    now = 1010.5
    monkeypatch.setattr(time, "time", lambda: now)
    updated = now - (200 if daemon_case == "not_fresh" else 0.45)
    if state != "MISSING":
        write(root / "run/xgw/status.json", json.dumps({
            "updated": updated, "state": state, "daemon": True, "pending_restart": False,
            "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
            "members": [{"alive": True, "name": "private-server"}],
        }))
    if changes:
        write(root / files.PACKAGE / "daemon.py", "local drift")
        (root / files.SYSTEMD / UNIT_FILES[0]).unlink()
        write(root / "opt/xgw" / zapret2_bundle.RELATIVE / "unexpected", "conflict")
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    registration = {key: [] for key in check.SYSTEMD_BLOCKERS}
    if daemon_case == "overrides":
        registration.update(drop_ins=["xgw.service"], reload_pending=["xgw.service"])
    monkeypatch.setattr(check, "systemd_registration", lambda: registration)
    invocation = "a" * 32
    identity = check.DaemonIdentity(invocation, 123, updated + (0.25 if daemon_case == "previous" else -1))
    after = identity
    if daemon_case == "changed":
        after = identity._replace(invocation="b" * 32)
    elif daemon_case == "unconfirmed":
        after = None
    reads = iter((identity, after))
    monkeypatch.setattr(check, "daemon_identity", lambda: next(reads))
    inspect_systemd = daemon_case is not None
    result = check.assess(baseline, candidate, root, inspect_systemd=inspect_systemd)

    assert result["blocked_by"] == blocked_by
    assert result.get("systemd") == (registration if inspect_systemd else None)
    assert result.get("daemon_snapshot") == ("current" if daemon_case == "overrides" else daemon_case)
    assert result["release_bundle"]["target"] == ("BLOCKED" if changes else "ABSENT")
    output = json.dumps(result)
    assert "private-server" not in output and invocation not in output
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize("drift", (False, True))
def test_systemd_registration_checks_fragments_and_effective_overrides(monkeypatch, drift):
    seen = []

    def show(command, **kwargs):
        assert command[:5] == ["systemctl", "--system", "--no-pager", "show", "--all"]
        unit = command[-1]
        seen.append(unit)
        values = {
            "LoadState": "loaded",
            "FragmentPath": str(Path("/") / files.SYSTEMD / check.SYSTEMD_FRAGMENTS[unit]),
            "DropInPaths": "",
            "NeedDaemonReload": "no",
        }
        if drift:
            if unit == "xgw.service":
                values["DropInPaths"] = "/private/override.conf"
                values["NeedDaemonReload"] = "yes"
            if unit == "xgw-net.service":
                values["FragmentPath"] = "/private/alternate.service"
            if unit == "xgw-core.service":
                raise subprocess.TimeoutExpired(command, kwargs["timeout"])
            if unit == "xgw-core-recover@xray.service":
                del values["DropInPaths"]
        return "".join(f"{key}={value}\n" for key, value in values.items())

    monkeypatch.setattr(check.subprocess, "check_output", show)
    registration = check.systemd_registration()

    assert seen == list(check.SYSTEMD_FRAGMENTS)
    assert registration["checked"] == 5
    assert registration["confirmed"] == (1 if drift else 5)
    assert registration["drop_ins"] == (["xgw.service"] if drift else [])
    assert registration["reload_pending"] == (["xgw.service"] if drift else [])
    assert registration["fragment_mismatch"] == (["xgw-net.service"] if drift else [])
    assert registration["unconfirmed"] == (
        ["xgw-core.service", "xgw-core-recover@xray.service"] if drift else []
    )
    assert "/private/" not in json.dumps(registration)


@pytest.mark.parametrize("problem", (None, "inactive", "malformed_time", "missing_pid", "timeout"))
def test_daemon_identity_requires_a_live_invocation_and_start_time(monkeypatch, problem):
    def show(command, **kwargs):
        if command[0] == "busctl":
            assert command[-2:] == ["org.freedesktop.systemd1.Service", "ExecMainStartTimestamp"]
            if problem == "timeout":
                raise subprocess.TimeoutExpired(command, kwargs["timeout"])
            return "s n/a\n" if problem == "malformed_time" else "t 1234125000\n"
        assert command[-1] == "xgw.service"
        fields = {
            "LoadState": "loaded", "ActiveState": "active", "InvocationID": "a" * 32,
            "MainPID": "123",
        }
        if problem == "inactive":
            fields["ActiveState"] = "inactive"
        elif problem == "missing_pid":
            del fields["MainPID"]
        return "".join(f"{key}={value}\n" for key, value in fields.items())

    monkeypatch.setattr(check.subprocess, "check_output", show)
    expected = check.DaemonIdentity("a" * 32, 123, 1234.125) if problem is None else None
    assert check.daemon_identity() == expected
