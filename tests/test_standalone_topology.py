import json
import sys
from types import SimpleNamespace

import pytest

from docs.helpers import standalone_topology
from xgw.apply import singbox_process as processes
from xgw.paths import Paths


@pytest.mark.parametrize("slot", processes.SLOTS)
def test_managed_topology_accepts_an_obsolete_resume_flag(slot):
    state = {"active": slot, "pending": None, "draining": None, "resume_managed": True}
    sample = standalone_topology.project(state, True, {processes.unit(slot): "active"})
    assert sample["stale_resume_managed"] is True and sample["resume_managed"] is False
    assert standalone_topology.ready("stable", sample)
    assert standalone_topology.ready("managed", sample)
    assert not standalone_topology.ready("legacy_resume", sample)
    for changes in ({"marker": False}, {"pending": True}, {"standalone_stopping": True},
                    {"units": {processes.unit(slot): "inactive"}}):
        assert not standalone_topology.ready("managed", sample | changes)
        assert not standalone_topology.ready("stable", sample | changes)
    assert not standalone_topology.ready("stable", sample | {"draining": True})


def test_legacy_return_and_pause_require_a_resume_request():
    state = {"active": "legacy", "pending": None, "draining": None, "resume_managed": True}
    sample = standalone_topology.project(state, False, {processes.LEGACY: "active"})
    assert sample["resume_managed"] is True and sample["stale_resume_managed"] is False
    assert standalone_topology.ready("legacy_resume", sample)
    assert not standalone_topology.ready("paused", sample)
    paused = sample | {"units": {processes.LEGACY: "inactive"}}
    assert standalone_topology.ready("paused", paused)
    assert not standalone_topology.ready("paused", paused | {"resume_managed": False})


def test_managed_observation_reports_the_previous_slot_and_drain_phase(
    tmp_path, monkeypatch, capsys,
):
    paths = Paths(tmp_path)
    paths.run.mkdir(parents=True)
    state = {"active": "blue", "pending": None, "draining": {
        "slot": "legacy", "ports": [22001], "until": 0,
    }}
    processes.write(paths, state)
    processes.marker_path(paths).touch()
    paths.api_dirty_file.touch()
    monkeypatch.setattr(standalone_topology, "Paths", lambda root: paths)
    monkeypatch.setattr(standalone_topology.subprocess, "check_output", lambda *a, **kw:
                        "xgw-singbox-blue.service loaded active running\n"
                        "xgw-singbox.service loaded active running\n")
    monkeypatch.setattr(sys, "argv", ["standalone_topology", "managed", "1"])
    assert standalone_topology.main() == 0
    row = json.loads(capsys.readouterr().out)
    assert row["draining"] and row["drain_slot"] == "legacy" and row["drain_phase"] == "api_dirty"
    assert not standalone_topology.ready("stable", row)
    assert processes.read(paths) == state


@pytest.mark.parametrize("clears_at_deadline", [True, False])
def test_stable_takes_final_sample_at_the_deadline(
    tmp_path, monkeypatch, capsys, clears_at_deadline,
):
    paths = Paths(tmp_path)
    paths.run.mkdir(parents=True)
    processes.marker_path(paths).touch()
    state = {"active": "blue", "pending": None, "draining": {
        "slot": "legacy", "ports": [22001], "until": 4,
    }}
    processes.write(paths, state)
    clock = 0
    samples = []

    def sleep(seconds):
        nonlocal clock
        clock += seconds
        if clears_at_deadline and clock >= 5:
            processes.write(paths, state | {"draining": None})

    def list_units(*args, **kwargs):
        samples.append(clock)
        blue = "xgw-singbox-blue.service loaded active running\n"
        if clears_at_deadline and clock >= 5:
            return blue
        return blue + "xgw-singbox.service loaded active running\n"

    monkeypatch.setattr(standalone_topology, "Paths", lambda root: paths)
    monkeypatch.setattr(standalone_topology, "time",
                        SimpleNamespace(monotonic=lambda: clock, sleep=sleep))
    monkeypatch.setattr(standalone_topology.subprocess, "check_output", list_units)
    monkeypatch.setattr(sys, "argv", ["standalone_topology", "stable", "5"])
    if clears_at_deadline:
        assert standalone_topology.main() == 0
    else:
        with pytest.raises(SystemExit, match="topology_not_confirmed"):
            standalone_topology.main()
    assert samples == [0, 2, 4, 5]
    row = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert row["draining"] is not clears_at_deadline
