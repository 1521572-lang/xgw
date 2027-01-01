import subprocess

import pytest

from docs.helpers import release_archive_web as release


@pytest.fixture
def noble_guest(tmp_path, monkeypatch):
    root = tmp_path / "prepared"
    (root / "venv").mkdir(parents=True)
    (root / "browsers").mkdir()
    monkeypatch.setattr(release.platform, "freedesktop_os_release",
                        lambda: {"ID": "ubuntu", "VERSION_ID": "24.04"})
    monkeypatch.setattr(release.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(release.subprocess, "run", lambda *args, **kwargs: None)
    monkeypatch.setattr(release.socket, "if_nameindex", lambda: [(1, "lo")])
    monkeypatch.setattr(release.sys, "prefix", str(root / "venv"))
    monkeypatch.setattr(release, "version", lambda name: release.PLAYWRIGHT)
    return root


def test_uses_cached_browser_path_and_reports_boot_id(noble_guest, capsys):
    assert release.noble_browser_env(noble_guest) == {
        "PLAYWRIGHT_BROWSERS_PATH": str(noble_guest / "browsers"),
    }
    assert f"BROWSER_CACHE=PASS PLAYWRIGHT={release.PLAYWRIGHT} BOOT_ID=" in capsys.readouterr().out


def test_rejects_host_without_vm(noble_guest, monkeypatch):
    def bare_metal(command, **kwargs):
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(release.subprocess, "run", bare_metal)
    with pytest.raises(subprocess.CalledProcessError):
        release.noble_browser_env(noble_guest)


def test_rejects_attached_network(noble_guest, monkeypatch):
    monkeypatch.setattr(release.socket, "if_nameindex", lambda: [(1, "lo"), (2, "enp1s0")])
    with pytest.raises(ValueError, match="only the loopback interface"):
        release.noble_browser_env(noble_guest)


def test_rejects_python_outside_cache(noble_guest, monkeypatch):
    monkeypatch.setattr(release.sys, "prefix", "/usr")
    with pytest.raises(ValueError, match="cached browser environment"):
        release.noble_browser_env(noble_guest)


def test_rejects_wrong_playwright_version(noble_guest, monkeypatch):
    monkeypatch.setattr(release, "version", lambda name: "0.0")
    with pytest.raises(ValueError, match="requires Playwright"):
        release.noble_browser_env(noble_guest)


@pytest.mark.parametrize(("check_dialogs", "check_devices", "timeout"), (
    (False, False, 180),
    (True, False, 240),
    (False, True, 360),
    (True, True, 360),
))
def test_archive_driver_uses_installed_prefix_and_baselines(
        tmp_path, monkeypatch, check_dialogs, check_devices, timeout):
    dialogs = tmp_path / "dialogs" if check_dialogs else None
    devices = tmp_path / "devices" if check_devices else None
    keyboard = tmp_path / "keyboard"
    focus = tmp_path / "focus"
    monkeypatch.setattr(release, "prepare_archive", lambda *args: None)
    monkeypatch.setattr(release, "stage", lambda *args: None)
    monkeypatch.setattr(release, "require_ui_files", lambda path: None)
    calls = []

    def run(command, **options):
        calls.append((command, options))

    monkeypatch.setattr(release.subprocess, "run", run)
    release.rehearse(tmp_path / "archive.tar.gz", "sum", keyboard, "firefox", tmp_path,
                    focus_baseline=focus, source_focus_baseline=dialogs,
                    device_focus_baseline=devices)
    assert len(calls) == 1
    command, options = calls[0]
    assert command[command.index("--baseline") + 1] == str(keyboard)
    assert command[command.index("--pool-focus-baseline") + 1] == str(focus)
    assert command[command.index("--subscription-focus-baseline") + 1] == str(focus)
    assert command[command.index("--reference-ui") + 1] == str(tmp_path / "unpacked/xgw/src/xgw/ui")
    assert command[command.index("--browser") - 1] == str(tmp_path / "prefix/opt/xgw/lib")
    if check_dialogs:
        assert command[command.index("--source-focus-baseline") + 1] == str(dialogs)
    else:
        assert "--source-focus-baseline" not in command
    if check_devices:
        assert command[command.index("--device-focus-baseline") + 1] == str(devices)
    else:
        assert "--device-focus-baseline" not in command
    assert options["timeout"] == timeout
