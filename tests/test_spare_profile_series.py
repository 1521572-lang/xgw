"""Replay overlapping spare scans against two fake cores on an isolated clock."""

import json
import os
from pathlib import Path
from threading import Thread
from types import SimpleNamespace

import links
import pytest
from test_daemon import _blocked_build
from test_dualcore import _inventory, _saved, _start, dual

from xgw import daemon, engine, nfqws2
from xgw.generator import profiles, validate
from xgw.watch.states import State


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


def _prepare_profile_series(dual, monkeypatch, size):
    """One third succeeds on the first step, one third on the third, the rest return to base."""
    monkeypatch.setattr(nfqws2, "enabled", lambda cfg: False)
    monkeypatch.setattr(dual, "_cores_step", lambda: None)
    monkeypatch.setattr(dual, "_netmon_step", lambda *args, **kwargs: None)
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
    groups = [spares[index::3] for index in range(3)]
    ladder = [profiles.XRAY_DEFAULT, profiles.XRAY_FRAGMENT, profiles.SB_DEFAULT,
              profiles.SB_FRAGMENT, profiles.SB_MUX]
    paths = (ladder[:2], ladder[:4], ladder)
    successful = (True, True, False)
    for group, path, success in zip(groups, paths, successful, strict=True):
        for spare in group:
            dual.table[spare.probe_tag] = {"*": "FROZEN"}
            if success:
                dual.table[spare.probe_tag][path[-1]] = "OK"
    return members, groups, paths, successful


def _run_profile_series(dual, monkeypatch, size):
    members, groups, paths, successful = _prepare_profile_series(dual, monkeypatch, size)
    initial_builds = dual._build_count
    initial_discards = dual._build_discarded
    rounds = []
    for step in range(max(map(len, paths))):
        tags = [[info.probe_tag for info in group] if step < len(path) else []
                for group, path in zip(groups, paths, strict=True)]
        if step:
            expected = {tag for group in tags for tag in group}
            assert set(dual.scan_queue) == expected and len(dual.scan_queue) == len(expected)
            assert {trial.probe_tag for trial in dual._profile_trial.values()} == expected
            assert set(_saved(dual)["trials"]) == set(dual._profile_trial)
            dual.scan_queue.clear()
        rounds.append(_scan_round(dual, tags))
        assert members == {i.fingerprint: i.profile for i in dual.view() if i.role == "proxy"}

    assert not dual.scan_queue and not dual._profile_trial and not _saved(dual)["trials"]
    for group, path, success in zip(groups, paths, successful, strict=True):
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


@pytest.mark.parametrize("priority", ["planned", "urgent", "member"])
def test_spare_profiles_across_scan_steps(dual, monkeypatch, priority):
    """A full scan budget can defer a fresh spare batch once, never a member request."""
    _, groups, _, _ = _prepare_profile_series(dual, monkeypatch, 3)
    first, second, third = (group[0] for group in groups)
    dual.scan_queue.extend(info.probe_tag for info in (first, second, third))
    scan = dual._scan

    def slow_probe(*args, **kwargs):
        dual.t += 3.0
        return scan(*args, **kwargs)

    monkeypatch.setattr(dual, "_scan", slow_probe)
    if priority == "urgent":
        dual._queue_first(first.probe_tag, urgent=True)
    if priority == "member":
        member = next(info for info in dual.view() if info.role == "proxy")

        def request_member(view, observatory):
            dual._profile_wanted[member.fingerprint] = daemon.ProfileWish(
                profiles.XRAY_FRAGMENT, True, [], member.profile, escalate=True,
            )

        monkeypatch.setattr(dual, "_member_profiles", request_member)

    assert dual.tick() is State.HEALTHY and dual._planned_scan_deferred
    assert dual.seen == [(first.probe_tag, profiles.XRAY_DEFAULT)]
    if priority == "urgent":
        assert len(dual.applied) == 1 and not dual._profile_wanted
        assert set(dual._profile_trial) == {first.fingerprint}
        return
    assert set(dual._profile_wanted) == {first.fingerprint}
    assert first.probe_tag not in dual._fresh_scans()
    if priority == "member":
        assert len(dual.applied) == 1 and dual.applied[0][1]
        assert set(dual._profile_trial) == {member.fingerprint}
        return

    assert not dual.applied and dual._build is None and not dual._profile_trial
    assert dual.status()["assembly"]["state"] == "queued"
    assert dual.tick() is State.HEALTHY and dual._planned_scan_deferred
    assert len(dual.applied) == 1 and not dual._profile_wanted
    assert set(dual._profile_trial) == {first.fingerprint, second.fingerprint}
    assert set(_saved(dual)["trials"]) == set(dual._profile_trial)
    assert len(dual.scan_queue) == 3
    assert set(dual.scan_queue) == {first.probe_tag, second.probe_tag, third.probe_tag}


def _timed_ticks(dual, monkeypatch, build_s, gap_s, record_property):
    """Run watchdog steps and the assembly callback on the same simulated clock."""
    origin = dual.t
    starts, ends, applies, probes = [], [], [], []
    initial_builds, initial_discards = dual._build_count, dual._build_discarded
    start_build, scan = dual._start_build, dual._scan
    resume_trials = dual._resume_trials
    resumed_pending = 0
    pending = None

    class DeferredWorker(Thread):
        def start(self):
            nonlocal pending
            assert self.name == "xgw-config-build" and pending is None
            pending = self.run

    def begin(request):
        assert request.profiles and not request.urgent
        # Only this worker is deferred. The real _start_build captures its inputs now,
        # and the real callback publishes the result when the simulated deadline arrives.
        with monkeypatch.context() as patch:
            patch.setattr(daemon, "threading", SimpleNamespace(Thread=DeferredWorker))
            job = start_build(request)
        assert pending is not None and not job.done.is_set()
        starts.append(dual.t - origin)
        return job

    def probe(*args, **kwargs):
        result = scan(*args, **kwargs)
        dual.t += result.seconds
        return result

    def wait(seconds):
        assert seconds == gap_s
        dual.t += seconds
        return False

    def observe_resume():
        nonlocal resumed_pending
        before = set(dual._profile_trial)
        resume_trials()
        resumed = set(dual._profile_trial) - before
        outstanding = set()
        if dual._build is not None:
            outstanding.update(dual._build.request.profiles)
        if dual._build_next is not None:
            outstanding.update(dual._build_next.profiles)
        resumed_pending += len(resumed & outstanding)

    monkeypatch.setattr(dual, "_resume_trials", observe_resume)
    monkeypatch.setattr(dual, "_start_build", begin)
    monkeypatch.setattr(dual, "_scan", probe)
    monkeypatch.setattr(dual, "_scan_gap", wait)
    monkeypatch.setattr(daemon.random, "uniform", lambda low, high: (
        gap_s if (low, high) == daemon.SCAN_GAP else (low + high) / 2
    ))
    dual.refresh_wait = 0
    dual.next_refresh = dual.next_scan = origin + 3600
    while dual.t < origin + 3600:
        tick_start = dual.t
        if pending is not None and tick_start - origin >= starts[-1] + build_s:
            pending()
            pending = None
            assert dual._build.done.is_set()
            ends.append(tick_start - origin)
        assert dual.tick() is State.HEALTHY
        assert len(dual.scan_queue) == len(set(dual.scan_queue))
        probes.append(dual._queue_probe_count)
        if len(dual.applied) > len(applies):
            assert len(dual.applied) == len(applies) + 1
            applies.append(tick_start - origin)
        tick_end = dual.t
        work_remains = bool(dual._build or dual._build_next or dual._profile_wanted
                            or dual._profile_trial or dual.scan_queue)
        if not work_remains:
            break
        # Use the normal watchdog period, shortened during a build. A completed
        # worker wakes the watchdog early, but never interrupts an active scan.
        period = dual.cfg.watchdog.interval_s
        if pending is not None:
            period = min(5, period, origin + starts[-1] + build_s - tick_start)
        dual.t = max(dual.t, tick_start + period)
    assert len(starts) == dual._build_count - initial_builds
    assert len(starts) == len(ends) + int(pending is not None)
    assert sum(probes) == len(dual.seen)
    assert len(applies) == len(dual.applied)
    metrics = {
        "build_s": build_s, "gap_s": gap_s, "elapsed_s": tick_end - origin,
        "builds": len(starts), "discards": dual._build_discarded - initial_discards,
        "applies": len(applies), "probes": sum(probes), "probes_per_tick": probes,
        "starts_s": starts, "ends_s": ends, "applies_s": applies,
        "resumed_pending": resumed_pending,
    }
    assert len(ends) == metrics["applies"] + metrics["discards"]
    if work_remains:
        # Record the last completed step, without counting the wait for the next tick.
        # Preserve the partial observation before failing the one-hour check.
        assert dual.t >= origin + 3600
        active = dual._build
        following = dual._build_next
        unique = len(set(dual.seen))
        metrics.update(
            limit_s=3600, last_tick_start_s=tick_start - origin, next_tick_s=dual.t - origin,
            unique_probes=unique, repeated=len(dual.seen) - unique, learned=len(dual._worked),
            queued=len(dual.scan_queue), trials=len(dual._profile_trial),
            saved_trials=len(_saved(dual)["trials"]), wanted=len(dual._profile_wanted),
            active_profiles=len(active.request.profiles) if active else 0,
            next_profiles=len(following.profiles) if following else 0,
            active_discard=bool(active and active.discard),
        )
        record_property("profile_limit", json.dumps(metrics, sort_keys=True))
        pytest.fail("profile queue did not drain within one simulated hour")
    assert pending is None and applies
    return metrics


@pytest.mark.parametrize("size", [3, 12, 36])
@pytest.mark.parametrize("build_s", [6, 68])
@pytest.mark.parametrize("gap_s", [0.25, 1.25])
def test_spare_profile_cadence(dual, monkeypatch, record_property, size, build_s, gap_s):
    members, groups, paths, successful = _prepare_profile_series(dual, monkeypatch, size)
    # Interleave the three outcomes in the initial queue. Subsequent probes are
    # scheduled by the daemon, including the rechecks queued by each apply.
    dual.scan_queue.extend(info.probe_tag for row in zip(*groups, strict=True) for info in row)
    metrics = _timed_ticks(dual, monkeypatch, build_s, gap_s, record_property)
    repeated = wrong_paths = out_of_order = learned = restored = 0
    for group, path, success in zip(groups, paths, successful, strict=True):
        for spare in group:
            seen = [profile for tag, profile in dual.seen if tag == spare.probe_tag]
            distinct = list(dict.fromkeys(seen))
            repeated += len(seen) - len(distinct)
            wrong_paths += seen != path
            out_of_order += distinct != path
            final = dual.profile(spare)
            saved = dual._worked.get(spare.fingerprint)
            if success:
                learned += final == path[-1] and (saved or {}).get("profile") == final
            else:
                restored += final == profiles.XRAY_DEFAULT and saved is None
    metrics.update(spares=size, learned=learned, restored=restored, repeated=repeated,
                   wrong_paths=wrong_paths, out_of_order=out_of_order)
    record_property("profile_cadence", json.dumps(metrics, sort_keys=True))
    assert members == {i.fingerprint: i.profile for i in dual.view() if i.role == "proxy"}
    assert not _saved(dual)["trials"]
    assert metrics["builds"] == metrics["applies"] + metrics["discards"]
    assert out_of_order == 0 and metrics["probes"] == 11 * size // 3 + repeated
    assert learned == 2 * size // 3 and restored == size // 3
    assert metrics["discards"] == 0
    assert wrong_paths == repeated == 0
    assert metrics["resumed_pending"] == 0
