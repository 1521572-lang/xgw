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
