import json
from copy import deepcopy

import pytest

from docs.helpers import fq_codel_default_capture as probe
from docs.helpers.fq_codel_restore import SnapshotError


@pytest.fixture
def machine(tmp_path):
    sys_net = tmp_path / "links"
    proc = tmp_path / "proc"
    files = {
        sys_net / "wan0/ifindex": "3",
        sys_net / "wan0/iflink": "3",
        sys_net / "wan0/operstate": "up",
        proc / "sys/net/core/default_qdisc": "fq_codel",
        proc / "sys/kernel/random/boot_id": "boot-id",
        proc / "self/ns/net": "",
    }
    for path, value in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="ascii")
    (sys_net / "wan0/device").mkdir()
    return sys_net, proc


@pytest.fixture
def queue():
    return {
        "kind": "fq_codel",
        "root": True,
        "handle": "0:",
        "options": {
            "limit": 10240, "flows": 1024, "quantum": 1514, "target": 4999,
            "interval": 99999, "memory_limit": 33554432, "drop_batch": 64, "ecn": True,
        },
    }


def test_capture_queries_only_root_and_filters_and_ignores_counters(machine, queue):
    calls = []

    def runner(argv, *, timeout):
        assert timeout == 3
        calls.append(argv)
        if argv[2] == "filter":
            return "[]"
        return json.dumps([{**queue, "packets": len(calls)}])

    sys_net, proc = machine
    snapshot = probe.capture("wan0", runner=runner, sys_net=sys_net, proc=proc)
    assert snapshot["status"] == "captured"
    assert snapshot["queue"] == {"handle": "0:", "options": queue["options"]}
    assert calls == [
        ["tc", "-j", "-d", "qdisc", "show", "dev", "wan0"],
        ["tc", "-j", "filter", "show", "dev", "wan0", "root"],
        ["tc", "-j", "-d", "qdisc", "show", "dev", "wan0"],
    ]
    probe.verify(snapshot, probe.capture("wan0", runner=runner, sys_net=sys_net, proc=proc))


@pytest.mark.parametrize(("change", "code"), [
    ("link", "device_changed"),
    ("root", "expected_implicit_root"),
    ("options", "queue_changed_during_capture"),
    ("default", "queue_changed_during_capture"),
    ("filters", "expected_empty_root_filters"),
])
def test_capture_rejects_changes_and_unsupported_config(machine, queue, change, code):
    sys_net, proc = machine
    phase = iter(("before", "filters", "after"))

    def runner(_argv, *, timeout):
        current = next(phase)
        if current == "filters":
            if change == "link":
                (sys_net / "wan0/ifindex").write_text("4", encoding="ascii")
                (sys_net / "wan0/iflink").write_text("4", encoding="ascii")
            if change == "default":
                (proc / "sys/net/core/default_qdisc").write_text("cake", encoding="ascii")
            return '[{"kind":"flower"}]' if change == "filters" else "[]"
        if current == "after" and change == "root":
            queue["handle"] = "1a:"
        if current == "after" and change == "options":
            queue["options"]["ecn"] = False
        return json.dumps([queue])

    with pytest.raises(SnapshotError, match=code):
        probe.capture("wan0", runner=runner, sys_net=sys_net, proc=proc)


@pytest.mark.parametrize(("component", "code"), [
    ("schema", "invalid_baseline"),
    ("identity", "device_changed"),
    ("queue", "queue_changed"),
])
def test_restore_verification_reports_mismatched_evidence(component, code):
    baseline = {"status": "captured", "schema": 1, "identity": {}, "queue": {}}
    reading = deepcopy(baseline)
    reading[component] = None
    with pytest.raises(SnapshotError, match=code):
        probe.verify(baseline, reading)


@pytest.mark.parametrize(("change", "code"), [
    ("default", "kernel_default_is_not_fq_codel"),
    ("device", "expected_direct_device"),
])
def test_bad_initial_state_is_rejected_before_running_tc(machine, change, code):
    sys_net, proc = machine
    if change == "default":
        (proc / "sys/net/core/default_qdisc").write_text("cake", encoding="ascii")
    else:
        (sys_net / "wan0/device").rmdir()

    with pytest.raises(SnapshotError, match=code):
        probe.capture(
            "wan0", runner=lambda *_, **__: pytest.fail("tc started unexpectedly"),
            sys_net=sys_net, proc=proc,
        )
