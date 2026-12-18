from pathlib import Path

import pytest

from docs.helpers import release_archive_gui as release


@pytest.mark.parametrize(("enabled", "focus_rc", "expected"), [
    (False, 0, 0), (True, 0, 0), (True, 77, 77), (True, 1, 1),
])
def test_server_focus_rehearsal_runs_from_installed_prefix(monkeypatch, tmp_path, enabled, focus_rc, expected):
    sidebar = Path("vpn_ui/xgw/sidebar.py")
    body = b"# exact release sidebar\n"
    phases = []

    def prepare(_archive, _checksum, unpacked):
        source = unpacked / "xgw" / sidebar
        source.parent.mkdir(parents=True)
        source.write_bytes(body)

    def stage(source, prefix, _env):
        installed = prefix / "opt/xgw/lib/xgw/_desktop" / sidebar
        installed.parent.mkdir(parents=True)
        installed.write_bytes((source / sidebar).read_bytes())

    def check(phase, platform, test, cases, prefix, checks, output, env, *, test_file=release.TEST_FILE):
        phases.append((phase, platform))
        assert (prefix / "opt/xgw/lib/xgw/_desktop" / sidebar).read_bytes() == body
        if phase.startswith("PACKED_SERVER_FOCUS"):
            assert test_file == release.SIDEBAR_TEST_FILE and (checks / test_file).is_file()
            assert test == "test_server_action_focus_after_refresh"
            assert cases == ("removed-tree", "empty-search", "session_unavailable-tree",
                             "updated-choose", "outside-outside")
            return focus_rc if platform == "xcb" else 0
        assert test_file == release.TEST_FILE
        assert (checks / release.SIDEBAR_TEST_FILE).is_file() == enabled
        return 0

    monkeypatch.setattr(release, "prepare_archive", prepare)
    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release, "check_gui", check)
    assert release.rehearse(tmp_path / "archive.tar.gz", "sum", tmp_path / "logs",
                            server_action_focus=enabled) == expected
    expected_phases = [("PACKED_DEGRADED", "offscreen"), ("PACKED_MOUSE_HANDOFF", "xcb")]
    if enabled:
        expected_phases.extend([("PACKED_SERVER_FOCUS", "offscreen"), ("PACKED_SERVER_FOCUS_X11", "xcb")])
    assert phases == expected_phases


@pytest.mark.parametrize(("enabled", "xcb_rc", "expected"), [
    (False, 0, 0), (True, 0, 0), (True, 77, 77), (True, 1, 1),
])
def test_asset_handover_rehearsal_runs_from_installed_prefix(
    monkeypatch, tmp_path, enabled, xcb_rc, expected,
):
    phases = []
    files = {
        "vpn_ui/main_xgw.py": "_desktop/vpn_ui/main_xgw.py",
        "src/xgw/gui/proton-files.txt": "gui/proton-files.txt",
    }

    def prepare(_archive, _checksum, unpacked):
        for name in files:
            path = unpacked / "xgw" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")

    def stage(source, prefix, _env):
        for name, installed in files.items():
            path = prefix / "opt/xgw/lib/xgw" / installed
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((source / name).read_bytes())

    def check(phase, platform, test, cases, prefix, checks, output, env, *, test_file=release.TEST_FILE):
        phases.append((phase, platform))
        assert (checks / release.ASSET_TEST_FILE).is_file() == enabled
        if phase.startswith("PACKED_ASSET_HANDOVER"):
            assert test_file == release.ASSET_TEST_FILE
            assert test == "test_installed_asset_handover"
            assert cases == ("map", "icon", "illustration", "missing-icon")
            return xcb_rc if platform == "xcb" else 0
        assert test_file == release.TEST_FILE
        return 0

    monkeypatch.setattr(release, "prepare_archive", prepare)
    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release, "check_gui", check)
    assert release.rehearse(tmp_path / "archive.tar.gz", "sum", tmp_path / "logs",
                            asset_handover=enabled) == expected
    expected_phases = [("PACKED_DEGRADED", "offscreen"), ("PACKED_MOUSE_HANDOFF", "xcb")]
    if enabled:
        expected_phases.extend([("PACKED_ASSET_HANDOVER", "offscreen"),
                                ("PACKED_ASSET_HANDOVER_X11", "xcb")])
    assert phases == expected_phases


@pytest.mark.parametrize(("enabled", "xcb_rc", "expected"), [
    (False, 0, 0), (True, 0, 0), (True, 77, 77), (True, 1, 1), (True, 0, None),
])
def test_compact_focus_rehearsal_checks_installed_window(
    monkeypatch, tmp_path, enabled, xcb_rc, expected,
):
    window = Path("vpn_ui/xgw/window.py")
    body = b"# exact release window\n"
    phases = []

    def prepare(_archive, _checksum, unpacked):
        source = unpacked / "xgw" / window
        source.parent.mkdir(parents=True)
        source.write_bytes(body)

    def stage(source, prefix, _env):
        installed = prefix / "opt/xgw/lib/xgw/_desktop" / window
        installed.parent.mkdir(parents=True)
        installed.write_bytes(b"# drift\n" if expected is None else (source / window).read_bytes())

    def check(phase, platform, test, cases, prefix, checks, output, env, *, test_file=release.TEST_FILE):
        phases.append((phase, platform))
        assert test_file == release.TEST_FILE and (checks / test_file).is_file()
        if phase.startswith("PACKED_COMPACT_FOCUS"):
            assert (prefix / "opt/xgw/lib/xgw/_desktop" / window).read_bytes() == body
            assert test == "test_compact_server_pane_restores_focus"
            assert cases == ("expand", "search", "countries", "shortcut", "disabled-opener", "outside")
            return xcb_rc if platform == "xcb" else 0
        return 0

    monkeypatch.setattr(release, "prepare_archive", prepare)
    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release, "check_gui", check)
    args = (tmp_path / "archive.tar.gz", "sum", tmp_path / "logs")
    if expected is None:
        with pytest.raises(ValueError, match=r"installed vpn_ui/xgw/window\.py differs"):
            release.rehearse(*args, compact_server_focus=enabled)
        assert not phases
        return
    assert release.rehearse(*args, compact_server_focus=enabled) == expected
    expected_phases = [("PACKED_DEGRADED", "offscreen"), ("PACKED_MOUSE_HANDOFF", "xcb")]
    if enabled:
        expected_phases.extend([("PACKED_COMPACT_FOCUS", "offscreen"),
                                ("PACKED_COMPACT_FOCUS_X11", "xcb")])
    assert phases == expected_phases
