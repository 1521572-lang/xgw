"""Bound the temporary installation and validate the WAN acceptance checks."""

import subprocess

import pytest

from docs.helpers import gui_dashboard_prefix as runner
from docs.helpers import gui_dashboard_session as session


def test_reading_bounds_and_direction():
    sample = {"device": "eth0", "ifindex": 7, "rx": 13, "tx": 21}
    session.check_sample(sample, "eth0", 7, (11, 21), (13, 30))
    for bad in (None, {**sample, "ifindex": 8}, {**sample, "device": "eth1"},
                {**sample, "rx": 10}, {**sample, "tx": 31}):
        with pytest.raises(ValueError):
            session.check_sample(bad, "eth0", 7, (11, 21), (13, 30))

    before = {"time_ns": 10**9, "rx": 10, "tx": 20}
    after = {**sample, "time_ns": 3 * 10**9}
    session.check_rates(before, after, 12, 4)
    session.check_rates(before, {**before, "time_ns": 2 * 10**9}, 0, 0)
    with pytest.raises(ValueError):
        session.check_rates(before, after, 4, 12)
    with pytest.raises(ValueError):
        session.check_rates(before, before, 0, 0)


@pytest.mark.parametrize(("wan", "tray", "expected"), [
    (0, 0, 0), (77, 0, 77), (0, 77, 77), (1, 0, 1), (77, 1, 1),
])
def test_both_probes_run_before_restoring(monkeypatch, tmp_path, wan, tray, expected):
    calls = []
    baseline = tmp_path / "baseline"
    monkeypatch.setenv("DISPLAY", ":123")
    monkeypatch.setenv("XGW_GUI_SESSION", "not-for-probes")
    monkeypatch.setattr(runner, "stage", lambda source, *_: calls.append(source))
    monkeypatch.setattr(runner, "fingerprint", lambda *_: {})

    def launch(args, *, env, cwd, timeout):
        phase = args[-2]
        calls.append(phase)
        assert args[-1] == env["XGW_ROOT"] == str(tmp_path / "prefix")
        assert "XGW_GUI_SESSION" not in env and env["HOME"] == str(tmp_path / "HOME")
        assert cwd == tmp_path and timeout > 0
        if phase == "wan":
            assert env["QT_QPA_PLATFORM"] == "offscreen"
        return subprocess.CompletedProcess(args, wan if phase == "wan" else tray)

    monkeypatch.setattr(runner.subprocess, "run", launch)
    assert runner.rehearse(baseline, tmp_path, True) == expected
    assert calls == [baseline, runner.ROOT, "wan", "tray", baseline]


def test_interrupted_upgrade_restores_prefix(monkeypatch, tmp_path):
    calls = []
    baseline = tmp_path / "baseline"

    def stage(source, prefix, _env):
        assert prefix == tmp_path / "prefix"
        calls.append(source)
        if source == runner.ROOT:
            raise OSError("interrupted")

    monkeypatch.setattr(runner, "stage", stage)
    monkeypatch.setattr(runner, "fingerprint", lambda *_: {})
    with pytest.raises(OSError, match="interrupted"):
        runner.rehearse(baseline, tmp_path, False)
    assert calls == [baseline, runner.ROOT, baseline]


def test_status_fixture_failure_still_restores_prefix(monkeypatch, tmp_path):
    calls = []
    baseline = tmp_path / "baseline"
    monkeypatch.setattr(runner, "stage", lambda source, *_: calls.append(source))
    monkeypatch.setattr(runner, "fingerprint", lambda *_: {})

    def probe(phase, prefix, env):
        assert prefix == tmp_path / "prefix"
        assert env["QT_QPA_PLATFORM"] == "offscreen"
        calls.append(phase)
        return "FAIL" if phase == "status-fixture" else "PASS"

    monkeypatch.setattr(runner, "probe", probe)
    assert runner.rehearse(baseline, tmp_path, False, fixture_wan=True, fixture_status=True) == 1
    assert calls == [baseline, runner.ROOT, "wan-fixture", "status-fixture", baseline]


def test_drift_after_restore_fails_even_without_tray(monkeypatch, tmp_path):
    snapshots = iter(({"mode": 0o755}, {"mode": 0o700}))
    monkeypatch.setattr(runner, "stage", lambda *_: None)
    monkeypatch.setattr(runner, "probe", lambda *_: "PASS")
    monkeypatch.setattr(runner, "fingerprint", lambda *_: next(snapshots))
    with pytest.raises(ValueError, match="restored payload"):
        runner.rehearse(tmp_path / "baseline", tmp_path, False)
