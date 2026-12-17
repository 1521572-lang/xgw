import json

import pytest

from xgw.net.cmd import CommandError

from docs.helpers import fq_codel_guarded_rollback as guard
from docs.helpers.fq_codel_restore import SnapshotError

DELETE = ["tc", "qdisc", "del", "dev", "wan0", "root", "handle", "2a:", "cake"]


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    proc = tmp_path / "proc"
    setting = proc / "sys/net/core/default_qdisc"
    setting.parent.mkdir(parents=True)
    setting.write_text("fq_codel", encoding="ascii")
    identity = {"interface": "wan0", "boot_id": "original"}

    def link(_iface, _sysnet, _proc):
        return dict(identity)

    monkeypatch.setattr(guard.default, "read_identity", link)
    baseline = {
        "status": "captured",
        "schema": 1,
        "identity": dict(identity),
        "queue": {
            "handle": "0:",
            "options": {
                "limit": 10240, "flows": 1024, "quantum": 1514, "target": 4999,
                "interval": 99999, "memory_limit": 33554432, "drop_batch": 64, "ecn": True,
            },
        },
    }
    return proc, setting, identity, baseline


@pytest.mark.parametrize("concurrent", [False, True])
def test_restores_only_reserved_cake_then_checks_default(scenario, concurrent):
    proc, _, _, baseline = scenario
    root = {"kind": "cake", "root": True, "handle": "2a:"}
    mutations = []

    def runner(argv, *, timeout):
        if argv == DELETE:
            assert timeout == 5
            mutations.append(argv)
            root.update(kind="fq_codel", **baseline["queue"])
            if concurrent:
                raise CommandError("the scheduled queue already disappeared")
            return ""
        if argv[2] == "filter":
            return "[]"
        assert argv[:3] == ["tc", "-j", "-d"]
        return json.dumps([root])

    first_result = "already_restored" if concurrent else "restored"
    assert guard.rollback("wan0", baseline, runner=runner, proc=proc) == first_result
    assert guard.rollback("wan0", baseline, runner=runner, proc=proc) == "already_restored"
    assert mutations == [DELETE]


@pytest.mark.parametrize(("problem", "failure"), [
    ("boot", "device_changed"),
    ("foreign_handle", "unexpected_root"),
    ("foreign_kind", "unexpected_root"),
    ("filters", "expected_empty_root_filters"),
    ("changed_default", "kernel_default_is_not_fq_codel"),
    ("changed_device", "device_changed"),
    ("attached_block", "unsupported_queue_attachment"),
])
def test_refuses_to_delete_when_guard_conditions_are_stale(scenario, problem, failure):
    proc, setting, identity, baseline = scenario
    root = {"kind": "cake", "root": True, "handle": "2a:"}
    if problem == "boot":
        identity["boot_id"] = "changed"
    if problem == "foreign_handle":
        root["handle"] = "3a:"
    if problem == "foreign_kind":
        root["kind"] = "pfifo"
    if problem == "attached_block":
        root["ingress_block"] = 2

    def runner(argv, *, timeout):
        assert argv != DELETE, "unexpected queue deletion"
        if argv[2] == "filter":
            if problem == "changed_default":
                setting.write_text("cake", encoding="ascii")
            if problem == "changed_device":
                identity["boot_id"] = "changed"
            return '[{"kind":"flower"}]' if problem == "filters" else "[]"
        return json.dumps([root])

    with pytest.raises(SnapshotError, match=failure):
        guard.rollback("wan0", baseline, runner=runner, proc=proc)


def test_saved_snapshot_refuses_public_files_and_symlinks(tmp_path):
    path = tmp_path / "snapshot.json"
    path.write_text("{}")
    path.chmod(0o644)
    with pytest.raises(SnapshotError, match="expected_private_root_snapshot"):
        guard.read_saved(path)

    symlink = tmp_path / "link.json"
    symlink.symlink_to(path)
    with pytest.raises(OSError):
        guard.read_saved(symlink)
