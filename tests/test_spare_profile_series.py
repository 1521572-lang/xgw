"""Replay overlapping spare scans against the two fake cores, with no network or wall-clock sleeps."""

import json
import os
from pathlib import Path

import links
import pytest
from test_daemon import _blocked_build
from test_dualcore import _inventory, _saved, _start, dual

from xgw import engine, nfqws2
from xgw.generator import profiles, validate


def _scan_round(daemon, groups):
    """Keep the first assembly open until all groups have submitted their scan results."""
    original = daemon._assemble
    gate, entered, calls = _blocked_build(daemon)
    daemon.refresh_wait = 0
    try:
        for group in groups:
            if not group:
                continue
            daemon.scan_queue.extend(group)
            daemon._scan_step(daemon.view(), engine.read_json(daemon.paths.xray_config_file))
            assert not daemon.scan_queue
            daemon._profile_step(daemon.view())
            if daemon._build is not None:
                assert entered.wait(1)
        gate.set()
        # A discarded job can start its successor in _finish_build. A deferred
        # batch instead starts at the next profile step after the first apply.
        for _ in range(3):
            daemon._build_applied = False
            if daemon._build is not None:
                assert daemon._build.done.wait(5)
                daemon._finish_build()
            elif daemon._profile_wanted:
                daemon._profile_step(daemon.view())
            else:
                break
        assert daemon._build is None and daemon._build_next is None
        assert not daemon._profile_wanted
        return len(calls)
    finally:
        gate.set()
        if daemon._build is not None:
            assert daemon._build.done.wait(5)
        daemon._assemble = original


def _run_profile_series(dual, monkeypatch, size):
    """One third succeeds on the first step, one third on the third, the rest return to base."""
    monkeypatch.setattr(nfqws2, "enabled", lambda cfg: False)
    dual.source = _inventory([
        links.VLESS_WS.replace("de.example.com", f"node-{index}.example.com")
        for index in range(size + 2)
    ])
    _start(dual)
    members = {info.fingerprint: info.profile for info in dual.view() if info.role == "proxy"}
    spares = dual.spares(capability="dual", tls=True)
    assert len(members) == 2 and len(spares) == size
    assert all(info.profile == profiles.XRAY_DEFAULT for info in spares)
    dual.scan_queue.clear()
    initial_builds = dual._build_count
    initial_discards = dual._build_discarded
    groups = [spares[index::3] for index in range(3)]
    ladder = [profiles.XRAY_DEFAULT, profiles.XRAY_FRAGMENT, profiles.SB_DEFAULT,
              profiles.SB_FRAGMENT, profiles.SB_MUX]
    paths = (ladder[:2], ladder[:4], ladder)
    successful = (True, True, False)
    for group, path, success in zip(groups, paths, successful):
        for spare in group:
            dual.table[spare.probe_tag] = {"*": "FROZEN"}
            if success:
                dual.table[spare.probe_tag][path[-1]] = "OK"

    rounds = []
    for step in range(len(ladder)):
        tags = [[info.probe_tag for info in group] if step < len(path) else []
                for group, path in zip(groups, paths)]
        if step:
            expected = {tag for group in tags for tag in group}
            assert set(dual.scan_queue) == expected and len(dual.scan_queue) == len(expected)
            assert {trial.probe_tag for trial in dual._profile_trial.values()} == expected
            assert set(_saved(dual)["trials"]) == set(dual._profile_trial)
            dual.scan_queue.clear()
        rounds.append(_scan_round(dual, tags))
        assert {info.fingerprint: info.profile for info in dual.view() if info.role == "proxy"} == members

    assert not dual.scan_queue and not dual._profile_trial and not _saved(dual)["trials"]
    for group, path, success in zip(groups, paths, successful):
        for spare in group:
            assert [profile for tag, profile in dual.seen if tag == spare.probe_tag] == path
            final = path[-1] if success else profiles.XRAY_DEFAULT
            assert dual.profile(spare) == final
            if success:
                assert dual._worked[spare.fingerprint]["profile"] == final
            else:
                assert spare.fingerprint not in dual._worked
                assert spare.fingerprint in dual._profile_switched
    assert len(dual.seen) == 11 * size // 3
    assert all(not urgent for _, urgent in dual.applied)
    metrics = {
        "spares": size, "rounds": rounds, "probes": len(dual.seen),
        "builds": dual._build_count - initial_builds, "applies": len(dual.applied),
        "discards": dual._build_discarded - initial_discards,
        "learned": len(dual._worked), "restored": size // 3,
    }
    assert metrics["builds"] == sum(rounds) == metrics["applies"] + metrics["discards"]
    assert metrics["learned"] == 2 * size // 3
    return metrics


@pytest.mark.parametrize("size", [3, 12, 36])
def test_spare_profile_series(dual, monkeypatch, record_property, size):
    metrics = _run_profile_series(dual, monkeypatch, size)
    record_property("profile_series", json.dumps(metrics, sort_keys=True))
    assert metrics["discards"] == 0
    assert metrics["rounds"] == [2, 2, 2, 1, 1]
    assert metrics["applies"] == 8


@pytest.mark.skipif(not os.environ.get("XGW_XRAY_BIN"), reason="нужен Xray (XGW_XRAY_BIN)")
@pytest.mark.parametrize("size", [3, 12, 36])
def test_xray_accepts_spare_profile_batches(dual, monkeypatch, record_property, size):
    """Check all intermediate configurations, including the final return to base."""
    binary = Path(os.environ["XGW_XRAY_BIN"])
    metrics = _run_profile_series(dual, monkeypatch, size)
    assert metrics["discards"] == 0 and metrics["applies"] == 8
    checked = 0
    for index, (config, _) in enumerate(dual.applied, start=1):
        ok, output = validate.validate_config(config, binary)
        assert ok is True, f"batch {index}: {output}"
        checked += 1
    record_property("xray_checks", str(checked))
    assert checked == 8
