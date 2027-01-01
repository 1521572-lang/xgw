import json
import subprocess
import time
from pathlib import Path

import pytest
from test_zapret2_bundle import make_bundle

from docs.helpers import install_code_readiness as files
from docs.helpers import release_archive_window_readiness as check
from xgw import zapret2_bundle
from xgw.install import DESKTOP_ENTRY, LAUNCHER, UNIT_FILES
from xgw.paths import Paths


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
    identity = check.DaemonIdentity(
        invocation, 123, updated + (0.25 if daemon_case == "previous" else -1)
    )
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
    assert "desktop_entrypoints" not in result
    assert result.get("systemd") == (registration if inspect_systemd else None)
    expected = "current" if daemon_case == "overrides" else daemon_case
    assert result.get("daemon_snapshot") == expected
    assert result["release_bundle"]["target"] == ("BLOCKED" if changes else "ABSENT")
    output = json.dumps(result)
    assert "private-server" not in output and invocation not in output
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == before
    if state == "HEALTHY" and daemon_case is None:
        result = check.assess(baseline, candidate, root, inspect_desktop_entrypoints=True)
        assert result["installed"]["state"] == "BASELINE"
        assert result["desktop_entrypoints"] == {"launcher": "MISSING", "desktop_file": "MISSING"}
        assert result["blocked_by"] == list(check.ENTRYPOINT_BLOCKERS.values())


@pytest.mark.parametrize(("problem", "launcher", "shortcut"), [
    ("none", "MATCH", "MATCH"),
    ("launcher-missing", "MISSING", "MATCH"),
    ("launcher-mode", "NOT_EXECUTABLE", "MATCH"),
    ("launcher-other-root", "DIFFERENT", "MATCH"),
    ("launcher-symlink", "UNCONFIRMED", "MATCH"),
    ("shortcut-missing", "MATCH", "MISSING"),
    ("shortcut-symlink", "MATCH", "UNCONFIRMED"),
    ("shortcut-malformed", "MATCH", "UNCONFIRMED"),
    ("shortcut-other-command", "MATCH", "DIFFERENT"),
    ("shortcut-other-browser", "MATCH", "DIFFERENT"),
    ("shortcut-external-url", "MATCH", "DIFFERENT"),
    ("shortcut-hidden", "MATCH", "DIFFERENT"),
    ("shortcut-actions", "MATCH", "DIFFERENT"),
    ("shortcut-dbus", "MATCH", "DIFFERENT"),
])
def test_desktop_entrypoints_check_system_files_without_using_them(
    tmp_path, problem, launcher, shortcut,
):
    paths = Paths(tmp_path)
    paths.launcher.parent.mkdir(parents=True)
    paths.desktop_file.parent.mkdir(parents=True)
    entry = DESKTOP_ENTRY.format(launcher=paths.launcher.as_posix(), icon="xgw",
                                 url="http://127.0.0.1:48921/")
    target_lib = ("/other/install/lib" if problem == "launcher-other-root"
                  else paths.lib_dir.as_posix())
    paths.launcher.write_text(LAUNCHER.format(lib=target_lib), encoding="utf-8")
    paths.launcher.chmod(0o644 if problem == "launcher-mode" else 0o755)
    alterations = {
        "shortcut-malformed": ("[Desktop Entry]", "[Desktop Entry"),
        "shortcut-other-command": (" tray --window", " tray --open"),
        "shortcut-other-browser": (
            "tray --open http://127.0.0.1:48921/", "tray --open http://127.0.0.1:8/",
        ),
        "shortcut-external-url": ("http://127.0.0.1:48921/", "https://private.example/"),
        "shortcut-hidden": ("Type=Application", "Type=Application\nHidden=true"),
        "shortcut-actions": ("Actions=browser;login;", "Actions=login;"),
        "shortcut-dbus": ("Type=Application", "Type=Application\nDBusActivatable=true"),
    }
    if problem in alterations:
        entry = entry.replace(*alterations[problem])
    paths.desktop_file.write_text(entry, encoding="utf-8")
    for label, path in (("launcher", paths.launcher), ("shortcut", paths.desktop_file)):
        if problem == f"{label}-missing":
            path.unlink()
        if problem == f"{label}-symlink":
            copy = path.with_suffix(".source")
            path.rename(copy)
            path.symlink_to(copy)

    before = {path: (path.lstat().st_mode, path.read_bytes())
              for path in tmp_path.rglob("*") if path.is_file()}
    result = check.desktop_entrypoints(tmp_path)
    assert result == {"launcher": launcher, "desktop_file": shortcut}
    assert "private.example" not in json.dumps(result) and "48921" not in json.dumps(result)
    assert {path: (path.lstat().st_mode, path.read_bytes())
            for path in tmp_path.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize(("problem", "state", "source"), [
    ("system", "MATCH", "system"),
    ("identical-override", "MATCH", "override"),
    ("hidden", "DIFFERENT", "override"),
    ("different-url", "DIFFERENT", "override"),
    ("different-command", "DIFFERENT", "override"),
    ("malformed", "UNCONFIRMED", "override"),
    ("symlink", "UNCONFIRMED", "override"),
    ("nested", "MATCH", "override"),
    ("ambiguous", "AMBIGUOUS", "unresolved"),
    ("system-first", "MATCH", "system"),
    ("missing", "MISSING", "unresolved"),
])
def test_session_desktop_entrypoint_resolves_id_in_precedence_order(
    tmp_path, monkeypatch, problem, state, source,
):
    root = tmp_path / "root"
    paths = Paths(root)
    paths.launcher.parent.mkdir(parents=True)
    paths.launcher.write_text(LAUNCHER.format(lib=paths.lib_dir.as_posix()), encoding="utf-8")
    paths.launcher.chmod(0o755)
    entry = DESKTOP_ENTRY.format(launcher=paths.launcher.as_posix(), icon="xgw",
                                 url="http://127.0.0.1:48921/")
    paths.desktop_file.parent.mkdir(parents=True)
    paths.desktop_file.write_text(entry, encoding="utf-8")
    user_dir = Path("/home/private-user/.local/share")
    system_dir = Path("/usr/local/share")
    user_file = root / user_dir.relative_to("/") / "applications/xgw-panel.desktop"
    nested = user_file.parent / "xgw/panel.desktop"
    dirs = (user_dir, system_dir)
    if problem not in ("system", "missing"):
        user_file.parent.mkdir(parents=True)
        alterations = {
            "hidden": ("Type=Application", "Type=Application\nHidden=true"),
            "different-url": (":48921/", ":48922/"),
            "different-command": (" tray --window", " tray --open"),
            "malformed": ("[Desktop Entry]", "[Desktop Entry"),
            "system-first": ("Type=Application", "Type=Application\nHidden=true"),
        }
        content = entry.replace(*alterations[problem]) if problem in alterations else entry
        if problem == "symlink":
            user_file.symlink_to(paths.desktop_file)
        else:
            user_file.write_text(content, encoding="utf-8")
        if problem in ("nested", "ambiguous"):
            nested.parent.mkdir()
            nested.write_text(entry, encoding="utf-8")
            if problem == "nested":
                user_file.unlink()
    if problem == "system-first":
        dirs = (system_dir, user_dir)
    elif problem == "missing":
        dirs = (user_dir, Path("/usr/share"))
    assert check.desktop_entrypoints(root) == {"launcher": "MATCH", "desktop_file": "MATCH"}
    before = {path: (path.lstat().st_mode, path.read_bytes())
              for path in root.rglob("*") if path.is_file()}

    monkeypatch.setattr(files, "readiness", lambda *_args: {"state": "BASELINE"})
    monkeypatch.setattr(files, "registered_units", lambda *_args, **_kwargs: {
        "modified": [], "missing": [], "differences": {"installed_unreadable": []},
    })
    monkeypatch.setattr(files, "release_bundle_status", lambda *_args: {
        "source": "VALID", "target": "ABSENT",
    })
    monkeypatch.setattr(check.runtime, "read_snapshot", lambda _root: {})
    monkeypatch.setattr(
        check.runtime, "snapshot_summary", lambda *_args, **_kwargs: {"reasons": []},
    )
    observation = check.assess(tmp_path, tmp_path, root, inspect_desktop_entrypoints=True,
                               desktop_data_dirs=dirs)
    assert observation["session_desktop_entrypoint"] == {"state": state, "source": source}
    expected = [] if state == "MATCH" else ["XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED"]
    assert observation["blocked_by"] == expected
    assert "private-user" not in json.dumps(observation) and "48921" not in json.dumps(observation)
    assert {path: (path.lstat().st_mode, path.read_bytes())
            for path in root.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize(("data_home", "data_dirs", "expected"), [
    ("", "", ("/home/test/.local/share", "/usr/local/share", "/usr/share")),
    ("/custom/user", "/custom/first:/custom/second",
     ("/custom/user", "/custom/first", "/custom/second")),
    ("relative", "relative:/usr/share::/usr/local/share",
     ("/home/test/.local/share", "/usr/share", "/usr/local/share")),
])
def test_session_data_dirs_uses_xdg_precedence(monkeypatch, data_home, data_dirs, expected):
    monkeypatch.setenv("HOME", "/home/test")
    monkeypatch.setenv("XDG_DATA_HOME", data_home)
    monkeypatch.setenv("XDG_DATA_DIRS", data_dirs)
    assert check.session_data_dirs() == tuple(map(Path, expected))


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


def _unit_paths(tmp_path):
    baseline, release, root = (tmp_path / name for name in ("baseline", "release", "root"))
    name = "xgw.service"
    paths = (
        root / files.SYSTEMD / name, baseline / "packaging" / name, release / "packaging" / name,
    )
    for path in paths:
        path.parent.mkdir(parents=True)
    return baseline, release, root, name, paths


def test_unit_directive_changes_compares_both_revisions_without_values(tmp_path):
    baseline, release, root, name, (installed, old, updated) = _unit_paths(tmp_path)
    installed.write_text(
        "[Service]\nEnvironment=SECRET=local-value\nEnvironment=\nReadWritePaths=/private/local\n",
    )
    old.write_text("[Service]\nEnvironment=SECRET=old-value\nRestart=always\n")
    updated.write_text(
        "[Service]\nEnvironment=\nEnvironment=SECRET=local-value\nReadWritePaths=/private/release\n",
    )
    result = check.unit_directive_changes(baseline, release, root, [name])
    assert result[name] == {
        "state": "observed",
        "baseline": {
            "added_locally": ["Service.ReadWritePaths"],
            "missing_locally": ["Service.Restart"],
            "changed_values": ["Service.Environment"],
            "reordered_only": False,
        },
        "release": {
            "added_locally": [],
            "missing_locally": [],
            "changed_values": ["Service.Environment", "Service.ReadWritePaths"],
            "reordered_only": False,
        },
    }
    assert "SECRET" not in json.dumps(result) and "/private/" not in json.dumps(result)


def test_unit_directive_changes_ignores_comments_and_reports_pure_reordering(tmp_path):
    baseline, release, root, name, (installed, old, updated) = _unit_paths(tmp_path)
    installed.write_text("[Unit]\nDescription = XGW\nWants=one\\\n# private comment\n  two\n")
    old.write_text("[Unit]\nDescription=XGW\nWants=one two\n")
    updated.write_text("[Unit]\nWants=one two\nDescription=XGW\n")
    result = check.unit_directive_changes(baseline, release, root, [name])
    expected = {
        "added_locally": [], "missing_locally": [], "changed_values": [], "reordered_only": False,
    }
    assert result[name]["baseline"] == expected
    assert result[name]["release"] == {**expected, "reordered_only": True}


@pytest.mark.parametrize("problem", ("symlink", "incomplete", "missing_baseline"))
def test_unit_directive_changes_reports_unclassified_inputs(tmp_path, problem):
    baseline, release, root, name, (installed, _old, updated) = _unit_paths(tmp_path)
    content = "[Unit]\nDescription=XGW\n"
    updated.write_text(content)
    if problem == "missing_baseline":
        installed.write_text(content)
    elif problem == "symlink":
        installed.symlink_to(updated)
    else:
        installed.write_text(content + "Wants=one\\")
    result = check.unit_directive_changes(baseline, release, root, [name])
    if problem == "missing_baseline":
        assert result[name]["state"] == "observed"
        assert result[name]["baseline"] is None
        assert result[name]["release"]["changed_values"] == []
    else:
        assert result == {name: {"state": "unclassified"}}


@pytest.mark.parametrize("problem", ["none", "installed", "baseline", "release"])
def test_readiness_blocks_incomplete_unit_directive_comparison(tmp_path, monkeypatch, problem):
    baseline, release, root, name, (installed, old, updated) = _unit_paths(tmp_path)
    for path in (installed, old, updated):
        path.write_text("[Service]\nRestart=always\n", encoding="utf-8")
    if problem != "none":
        paths = {"installed": installed, "baseline": old, "release": updated}
        paths[problem].unlink()
    monkeypatch.setattr(files, "readiness", lambda *_args: {"state": "BASELINE"})
    monkeypatch.setattr(files, "registered_units", lambda *_args, **_kwargs: {
        "modified": [name], "missing": [], "differences": {"installed_unreadable": []},
    })
    monkeypatch.setattr(files, "release_bundle_status", lambda *_args: {
        "source": "VALID", "target": "ABSENT",
    })
    monkeypatch.setattr(check.runtime, "read_snapshot", lambda _root: {})
    monkeypatch.setattr(
        check.runtime, "snapshot_summary", lambda *_args, **_kwargs: {"reasons": []},
    )

    observation = check.assess(baseline, release, root, inspect_unit_directives=True)

    expected = [] if problem == "none" else ["SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED"]
    assert observation["blocked_by"] == expected
    assert observation["unit_directives"][name]["state"] == (
        "unclassified" if problem == "installed" else "observed"
    )
    assert check.assess(baseline, release, root)["blocked_by"] == []
