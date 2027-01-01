import json
import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, call

import pytest

from xgw import nfqws2, zapret2
from xgw.config import Config
from xgw.desync import preflight as worker_preflight
from xgw.desync import schema, worker
from xgw.net.cmd import CommandError


def test_systemd_main_pid_and_netlink_port_id_are_distinct(tmp_path, monkeypatch):
    queue = tmp_path / "queues"
    netlink = tmp_path / "netlink"
    queue.write_text(" 200 45123 7 2 65535 3 6 42 1\n")
    netlink.write_text(
        "sk Eth Pid Groups Rmem Wmem Dump Locks Drops Inode\n"
        "0 12 45123 00000000 0 0 0 2 0 901\n"
        "0  0 45123 00000000 0 0 0 2 0 902\n"
    )
    monkeypatch.setattr(worker, "QUEUE_STATE", queue)
    monkeypatch.setattr(worker, "NETLINK_STATE", netlink)
    fd = Mock()
    # Avoid relying on Windows' permissions for creating symbolic links.
    class ProcessTree:
        def __init__(self, parts=()):
            self.parts = parts

        def __truediv__(self, part):
            return ProcessTree((*self.parts, part))

        def iterdir(self):
            assert self.parts == ("842", "fd")
            return iter([fd])

    monkeypatch.setattr(worker, "PROC", ProcessTree())
    run = Mock(return_value="842\n")
    fd.readlink.return_value = Path("socket:[902]")
    assert not worker.verify_owner(run, nfqws2.UNIT, 200)
    fd.readlink.return_value = Path("socket:[901]")
    assert worker.verify_owner(run, nfqws2.UNIT, 200)
    owner = worker.owner_sample(run, nfqws2.UNIT, 200)
    assert owner == worker.QueueOwner("socket:[901]", (3, 6, 42), 7)
    queue.write_text("200 45123 4294967296 2 65535 3 6 42 1\n")
    assert worker.owner_sample(run, nfqws2.UNIT, 200) == worker.QueueOwner(
        "socket:[901]", (3, 6, 42)
    )
    queue.write_text("200 45123 0 2 65535 4294967296 6 42 1\n")
    assert worker.owner_sample(run, nfqws2.UNIT, 200) == worker.QueueOwner("socket:[901]", None)
    queue.write_text("200 45123\n")
    assert worker.owner_sample(run, nfqws2.UNIT, 200) == worker.QueueOwner("socket:[901]", None)
    assert not worker.verify_owner(run, nfqws2.UNIT, 201)
    fd.readlink.side_effect = PermissionError
    assert not worker.verify_owner(run, nfqws2.UNIT, 200)


def test_failed_selected_start_retains_slot_until_its_stop_is_confirmed(monkeypatch):
    slot = worker.WorkerSlot()
    runner = Mock(return_value="inactive")
    selected = zapret2.Runtime(runner, slot=slot)
    engine = nfqws2.Runtime(runner, slot=slot)
    cfg = Config()
    installation = nfqws2.Installation(Path("nfqws2"), Path("lua"),
                                      dict.fromkeys(nfqws2.BLOBS))
    monkeypatch.setattr(selected, "occupied", lambda queue: False)
    monkeypatch.setattr(engine, "occupied", lambda queue: False)
    monkeypatch.setattr(worker_preflight, "check", lambda args, runner: args)

    def uncertain_start(argv, **kwargs):
        if argv[0] == "systemd-run":
            raise CommandError("timed out after creating the transient unit")
        return "inactive"

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(runner, "side_effect", uncertain_start)
        with pytest.raises(CommandError):
            selected.start(cfg)
    old = slot.lease
    assert old is not None and old.unit == zapret2.UNIT

    runner.side_effect = CommandError("stop timed out")
    with pytest.raises(CommandError):
        selected.stop()
    runner.side_effect = None
    cfg.zapret2.engine_queue += 1
    with pytest.raises(ValueError, match="worker_handoff_pending"):
        engine.start(cfg, installation, "seqovl")
    assert slot.lease is old
    assert engine.lease is None

    selected.stop()
    engine.start(cfg, installation, "seqovl")
    assert slot.lease is not None and slot.lease.generation == old.generation + 1
    runner.reset_mock()
    slot.release(old)
    selected.stop()
    assert slot.lease is engine.lease
    runner.assert_not_called()


def test_active_peer_unit_is_not_taken_over_after_daemon_restart(monkeypatch):
    calls = []

    def run(argv, **kwargs):
        calls.append(argv)
        return "active" if argv == ["systemctl", "is-active", zapret2.UNIT] else "inactive"

    runtime = nfqws2.Runtime(run)
    monkeypatch.setattr(runtime, "occupied", lambda queue: False)
    monkeypatch.setattr(worker_preflight, "check", lambda args, runner: args)
    installation = nfqws2.Installation(Path("nfqws2"), Path("lua"),
                                       dict.fromkeys(nfqws2.BLOBS))
    with pytest.raises(ValueError, match="worker_unit_busy"):
        runtime.start(Config(), installation, "seqovl")
    runtime.stop()
    assert all(argv[0] != "systemd-run" and "stop" not in argv for argv in calls)
    assert runtime.slot.lease is None


@pytest.mark.parametrize("module", [zapret2, nfqws2])
def test_clients_record_only_owner_transitions_for_their_lease(monkeypatch, module):
    clock = Mock(side_effect=[1_000_000_000, 1_275_000_000, 4_000_000_000])
    monkeypatch.setattr(worker.time, "monotonic_ns", clock)
    slot = worker.WorkerSlot()
    runner = Mock(return_value="active")
    runtime = module.Runtime(runner, slot=slot)
    cfg = Config()
    key = schema.fingerprint(schema.migrate(vars(cfg.zapret2)))
    assert worker.policy_revision(cfg.zapret2) == key
    lease = slot.reserve(module.UNIT, 201, policy_key=key)
    runtime.lease = lease
    monkeypatch.setattr(runtime, "occupied", lambda queue: True)
    owner = worker.QueueOwner("socket:[901]", None)
    verify = Mock(side_effect=[None, owner, owner, None])
    monkeypatch.setattr(worker, "owner_sample", verify)

    assert not runtime.alive(201)
    assert slot.snapshot()[1]["startup"] is None
    assert runtime.alive(201)
    startup = slot.snapshot()[1]["startup"]
    assert startup == {"unit": module.UNIT, "queue": 201, "generation": lease.generation,
                       "policy_key": key, "elapsed_ms": 275}
    assert runtime.alive(201) and slot.snapshot()[1]["startup"] == startup
    assert not runtime.alive(201) and slot.snapshot()[1]["startup"] is None
    slot.release(lease)
    newer = slot.reserve(module.UNIT, 201)
    assert not slot.observe_owner(lease, True)
    assert not runtime.alive(201)
    assert slot.snapshot()[0] is newer
    _, history = slot.snapshot()
    assert history["startup"] is None
    assert [event["phase"] for event in history["events"]] == [
        "reserved", "owner_verified", "owner_unverified", "released", "reserved"]
    assert {event["policy_key"] for event in history["events"][:-1]} == {key}
    assert [event["generation"] for event in history["events"]] == [1, 1, 1, 1, 2]


def test_worker_start_is_first_verification_within_each_reservation(monkeypatch):
    clock = Mock(side_effect=[0, 14_000_000, 60_000_000, 137_000_000])
    monkeypatch.setattr(worker.time, "monotonic_ns", clock)
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.SELECTED_UNIT, 201)
    assert slot.observe_owner(lease, True)
    assert slot.snapshot()[1]["startup"]["elapsed_ms"] == 14
    slot.observe_owner(lease, False)
    assert slot.snapshot()[1]["startup"] is None
    assert slot.observe_owner(lease, True)
    assert slot.snapshot()[1]["startup"]["elapsed_ms"] == 14
    slot.release(lease)
    assert slot.snapshot()[1]["startup"] is None
    next_lease = slot.reserve(worker.SELECTED_UNIT, 201)
    assert not slot.observe_owner(lease, True)
    assert slot.observe_owner(next_lease, True)
    assert slot.snapshot()[1]["startup"]["elapsed_ms"] == 77


def test_queue_counters_record_only_deltas_with_continuous_owner():
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, 201)

    def sample(inode, overflow, netlink, sequence, pending=None):
        owner = worker.QueueOwner(inode, (overflow, netlink, sequence), pending)
        return slot.observe_owner(lease, True, owner)

    assert sample("first", 8, 12, 50, 5)  # first observation is a baseline
    assert slot.snapshot()[1]["queue_counters"]["pending_packets"] == 5
    assert sample("first", 8, 12, 54, 0)  # queue drained without a counter reset
    assert slot.snapshot()[1]["queue_counters"]["pending_packets"] == 0
    assert sample("first", 10, 15, 60)
    assert slot.snapshot()[1]["queue_series"] == 1
    assert sample("next", 35, 45, 100)  # socket changed
    assert slot.snapshot()[1]["queue_series"] == 2
    assert sample("next", 36, 45, 3)  # sequence reset at the same socket
    assert slot.snapshot()[1]["queue_series"] == 3
    assert sample("next", 36, 49, 6)
    assert sample("next", 0, 0, 8)  # overflow or reset; no fabricated counter wrap
    assert not slot.observe_owner(lease, False)
    assert slot.snapshot()[1]["queue_counters"] is None
    assert sample("next", 10, 10, 1000)  # fresh baseline after loss
    view = slot.snapshot()[1]
    assert view["queue_series"] == 5
    assert view["queue_counters"]["generation"] == lease.generation
    assert view["queue_counters"]["overflow"] == view["queue_counters"]["netlink"] == 10
    events = view["events"]
    assert [event["phase"] for event in events] == [
        "reserved", "owner_verified", "queue_drops", "queue_drops",
        "owner_unverified", "owner_verified",
    ]
    assert [(e["overflow_delta"], e["netlink_delta"]) for e in events if e["phase"] == "queue_drops"
            ] == [(2, 3), (0, 4)]
    slot.release(lease)
    newer = slot.reserve(worker.SELECTED_UNIT, 201)
    assert not sample("next", 20, 20, 2000)
    assert slot.snapshot()[1]["queue_counters"] is None and slot.lease is newer


@pytest.mark.parametrize(("pending", "sequence"), [
    ((3, 3, 3), (10, 10, 10)),
    ((3, 8, 14), (10, 15, 21)),
])
def test_stall_requires_two_full_intervals_with_still_pending_packets(
    monkeypatch, pending, sequence,
):
    now = 0.0
    monkeypatch.setattr(worker.time, "monotonic", lambda: now)
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, 201)
    for now in range(20):
        index = 0 if now < 4 else 1 if now < 15 else 2
        owner = worker.QueueOwner("first", (0, 0, sequence[index]), pending[index])
        assert slot.observe_owner(lease, True, owner)
    now = 20.0
    assert not slot.observe_owner(lease, True, owner)
    assert not slot.observe_owner(lease, True, owner)
    assert not slot.observe_owner(lease, False)
    assert slot.stalled(lease)
    history = slot.snapshot()[1]
    assert [event["phase"] for event in history["events"]] == [
        "reserved", "owner_verified", "queue_stalled",
    ]
    assert history["events"][-1]["pending_packets"] == pending[-1]
    assert history["events"][-1]["stalled_ms"] == 20_000
    assert history["queue_counters"] is history["startup"] is None

    assert slot.observe_owner(lease, True, worker.QueueOwner("replacement", (0, 0, 0), 0))
    assert not slot.stalled(lease)
    slot.release(lease)
    other = slot.reserve(worker.SELECTED_UNIT, 201)
    assert not slot.stalled(lease) and not slot.stalled(other)
    assert slot.observe_owner(other, True, owner)


@pytest.mark.parametrize("interrupt", [
    worker.QueueOwner("first", (0, 1, 21), 0),
    worker.QueueOwner("first", (0, 1, 121), 8),
    worker.QueueOwner("first", (0, 1, 1), 3),
    worker.QueueOwner("first", (0, 0, 20), 3),
    worker.QueueOwner("first", (0, 1, 20)),
    worker.QueueOwner("other", (0, 1, 20), 3),
    None,
])
def test_stall_is_reset_by_drain_progress_counter_wrap_or_uncertain_owner(monkeypatch, interrupt):
    now = 0.0
    monkeypatch.setattr(worker.time, "monotonic", lambda: now)
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, 201)
    idle = worker.QueueOwner("first", (0, 1, 20), 0)
    assert slot.observe_owner(lease, True, idle)
    now = 3600.0
    assert slot.observe_owner(lease, True, idle)
    baseline = worker.QueueOwner("first", idle.counters, 3)
    assert slot.observe_owner(lease, True, baseline)
    now += 10.0
    assert slot.observe_owner(lease, True, baseline)
    now += 1.0
    assert slot.observe_owner(lease, interrupt is not None, interrupt) == (interrupt is not None)
    now += 10.0
    if interrupt is not None:
        baseline = worker.QueueOwner(interrupt.socket, interrupt.counters,
                                     interrupt.pending_packets or 3)
    assert slot.observe_owner(lease, True, baseline)
    assert not slot.stalled(lease)


def test_netlink_drops_do_not_count_as_queue_progress(monkeypatch):
    now = 0.0
    monkeypatch.setattr(worker.time, "monotonic", lambda: now)
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, 201)
    for now in (0.0, 10.0, 20.0):
        drops = round(now)
        owner = worker.QueueOwner("first", (0, drops, 3 + drops), 3)
        assert slot.observe_owner(lease, True, owner) == (now < 20.0)
    assert slot.stalled(lease)


@pytest.fixture()
def stall_runtime(monkeypatch, tmp_path):
    def create(module):
        state = {"now": 0.0, "running": False, "stop_allowed": True, "pending": 0}
        calls = []

        def runner(argv, **kwargs):
            if argv[:2] == ["systemctl", "is-active"]:
                return "active" if argv[2] == module.UNIT and state["running"] else "inactive"
            if argv[0] == "systemd-run":
                assert not state["running"]
                calls.append("start")
                state["running"] = True
            elif argv == ["systemctl", "stop", module.UNIT]:
                assert state["running"]
                calls.append("stop")
                if state["stop_allowed"]:
                    state["running"] = False
            elif argv[:2] == ["nft", "-f"]:
                calls.append("gate")
            else:
                pytest.fail(f"unexpected command: {argv[:2]}")
            return ""

        runtime = (nfqws2.Runtime(runner, offload_journal=tmp_path / "offload.json")
                   if module is nfqws2 else zapret2.Runtime(runner))
        monkeypatch.setattr(runtime, "occupied", lambda queue: state["running"])
        monkeypatch.setattr(worker.time, "monotonic", lambda: state["now"])
        monkeypatch.setattr(worker_preflight, "check", lambda args, runner: args)
        monkeypatch.setattr(worker, "owner_sample", lambda *_: worker.QueueOwner(
            "fixture", (0, 0, state["pending"]), state["pending"],
        ))
        return runtime, state, calls

    return create


@pytest.mark.parametrize("stop_allowed", [True, False])
def test_engine_waits_for_confirmed_stop_and_cooldown(stall_runtime, monkeypatch, stop_allowed):
    runtime, state, calls = stall_runtime(nfqws2)
    controller = nfqws2.Controller(runtime)
    cfg = Config()
    cfg.zapret2.engine = "auto"
    installation = nfqws2.Installation(Path("nfqws2"), Path("lua"), dict.fromkeys(nfqws2.BLOBS))
    monkeypatch.setattr(nfqws2, "find_installation", lambda cfg: installation)
    monkeypatch.setattr(nfqws2, "xray_user_uid", lambda: 200)
    monkeypatch.setattr(nfqws2.sysctl, "conntrack_accounting", lambda: True)

    def step(now):
        state["now"] = now
        controller.step(cfg, ["nfqws2:seqovl"], active=True)

    step(0)
    previous = runtime.lease
    assert previous is not None and controller.view["state"] == "active"
    state.update(pending=3, stop_allowed=stop_allowed)
    for now in (1, 11, 21):
        step(now)
    assert calls == ["start", "stop"]
    assert controller.view["reason"] == ("queue_stalled" if stop_allowed else "worker_stop_failed")
    assert runtime.lease is (None if stop_allowed else previous)
    state.update(pending=0, stop_allowed=True)
    due = 21 + cfg.zapret2.retry_seconds
    step(due - 1)
    assert calls == ["start", "stop"]
    step(due)
    if not stop_allowed:
        assert calls == ["start", "stop", "stop"] and runtime.lease is None
        step(due + cfg.zapret2.retry_seconds)
    assert calls[-1] == "start" and calls.count("start") == 2
    assert runtime.lease.generation == previous.generation + 1
    assert controller.view["state"] == "active"


@pytest.mark.parametrize("mode", ["selective", "standalone"])
def test_selected_controller_closes_route_and_recovers_stalled_worker(stall_runtime, mode):
    from test_zapret2 import Harness

    from xgw.generator import builder

    runtime, state, calls = stall_runtime(zapret2)
    harness = Harness()
    harness.cfg.zapret2.mode = mode
    harness.controller.runtime = runtime
    if mode == "standalone":
        harness.current = builder.build(harness.cfg, builder.Selection(), hosts={}).config

    def step(now):
        state["now"] = now
        if mode == "standalone":
            harness.controller.step_standalone(
                harness.cfg, harness.current, now, harness.apply, allowed=True,
            )
        else:
            harness.step(now)

    for now in (0, 1, 2):
        step(now)
    previous = runtime.lease
    assert previous is not None and zapret2.active(harness.current)
    state["pending"] = 3
    for now in (3, 13, 23):
        step(now)
    assert harness.controller.view["reason"] == "queue_stalled"
    assert harness.controller.view["gate_closed"] and not zapret2.active(harness.current)
    assert runtime.lease is None and calls[-2:] == ["gate", "stop"]
    state["pending"] = 0
    due = 23 + harness.cfg.zapret2.retry_seconds
    step(due - 1)
    assert calls.count("start") == 1
    step(due)
    step(due + 1)
    assert calls.count("start") == 2
    assert runtime.lease.generation == previous.generation + 1
    assert zapret2.active(harness.current)


@pytest.mark.parametrize(("messages", "reason"), [
    (["hostlists load failed. this is fatal.", "LUA ERROR: private path"],
         "hostlist_reload_failed"),
    (["ipset load failed. this is fatal."], "ipset_reload_failed"),
    (["LUA PANIC: THIS IS FATAL. DYING."], "lua_panic"),
    (["LUA ERROR: private path"], "lua_error_observed"),
    (["worker stopped", "an error mentions hostlists load failed. this is fatal."], None),
])
def test_fault_observation_is_bound_to_one_worker_launch(messages, reason):
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, 201, policy_key="a" * 64)
    run_field = slot.log_property(lease).removeprefix("LogExtraFields=")
    runner = Mock(return_value="\n".join(json.dumps({"MESSAGE": item}) for item in messages))
    slot.observe_stopped(lease, runner)
    slot.observe_stopped(lease, runner)
    runner.assert_called_once()
    command, = runner.call_args.args
    assert command[-2:] == [f"_SYSTEMD_UNIT={lease.unit}", run_field]
    assert runner.call_args.kwargs == {"check": False, "timeout": 1}
    report = slot.snapshot()[1]
    assert "private path" not in json.dumps(report) and run_field not in json.dumps(report)
    if reason is None:
        assert [e["phase"] for e in report["events"]] == ["reserved"]
    else:
        assert report["events"][-1]["phase"] == "worker_fault"
        assert report["events"][-1]["reason"] == reason
        assert report["events"][-1]["generation"] == lease.generation
    slot.release(lease)
    new = slot.reserve(worker.ENGINE_UNIT, 201)
    assert slot.log_property(new) != slot.log_property(lease)
    slot.observe_stopped(lease, runner)
    runner.assert_called_once()


@pytest.mark.parametrize("module", [zapret2, nfqws2])
def test_lost_runtime_collects_fault_only_when_the_service_stops(module, monkeypatch):
    slot = worker.WorkerSlot()
    lease = slot.reserve(module.UNIT, 201)
    runner = Mock(side_effect=["active", "failed", '{"MESSAGE":"LUA ERROR: example"}'])
    runtime = module.Runtime(runner, slot=slot)
    runtime.lease = lease
    monkeypatch.setattr(runtime, "occupied", lambda _queue: True)
    monkeypatch.setattr(worker, "owner_sample", lambda *_a: None)
    assert not runtime.alive(201)
    runner.assert_called_once()
    assert not runtime.alive(201)
    assert [e["phase"] for e in slot.snapshot()[1]["events"]] == ["reserved", "worker_fault"]


def test_worker_history_is_capped_and_restart_gets_a_new_epoch():
    slot = worker.WorkerSlot()
    for _ in range(worker.EVENT_LIMIT):
        lease = slot.reserve(zapret2.UNIT, 201)
        slot.release(lease)
    lease, history = slot.snapshot()
    assert lease is None
    assert len(history["events"]) == history["discarded"] == worker.EVENT_LIMIT
    assert history["events"][0]["seq"] == history["discarded"] + 1
    assert history["events"][-1]["seq"] == history["last_seq"]
    history["events"][-1]["phase"] = "modified"
    assert slot.snapshot()[1]["events"][-1]["phase"] == "released"
    _, restarted = worker.WorkerSlot().snapshot()
    assert restarted["epoch"] != history["epoch"] and restarted["events"] == []


@pytest.mark.parametrize(("failing_flag", "expected"), [
    ("--dry-run", "bad_worker_options"), ("--intercept=0", "lua_init_failed"),
])
def test_preflight_uses_resolved_paths_and_distinguishes_parse_from_lua(
    monkeypatch, tmp_path, failing_flag, expected,
):
    binary = tmp_path / "real-nfqws2"
    lua = tmp_path / "real.lua"
    paths = {Path("alias"): binary, Path("lua-alias"): lua}
    monkeypatch.setattr(worker_preflight, "trusted_file", paths.__getitem__)
    calls = []

    def run(argv, **_kwargs):
        calls.append(argv)
        if argv[-1] == failing_flag:
            raise CommandError("private file detail")

    with pytest.raises(ValueError, match=f"^{expected}$"):
        worker_preflight.check(["alias", "--lua-init=@lua-alias"], run)
    assert all(argv[:2] == [str(binary), f"--lua-init=@{lua}"] for argv in calls)
    assert [argv[-1] for argv in calls] == (
        ["--dry-run"] if failing_flag == "--dry-run" else ["--dry-run", "--intercept=0"])


@pytest.mark.skipif(not os.environ.get("XGW_R33_TRUST_DIR"),
                    reason="requires an isolated root-owned preflight fixture")
@pytest.mark.parametrize(("fixture", "error"), [
    ("trusted", None),
    ("writable_file", "unsafe_files"),
    ("writable_directory", "unsafe_directory"),
    ("foreign_owner", "unsafe_files"),
])
def test_preflight_validates_real_file_ownership_and_mode(fixture, error):
    assert os.geteuid() == 0
    with tempfile.TemporaryDirectory(prefix="trust-", dir=os.environ["XGW_R33_TRUST_DIR"]) as work:
        root = Path(work)
        assets = root / "assets"
        assets.mkdir(mode=0o700)
        binary = assets / "nfqws2"
        binary.write_bytes(b"fixture")
        binary.chmod(0o755)
        lua = assets / "init.lua"
        lua.write_text("-- fixture\n", encoding="utf-8")
        lua.chmod(0o644)
        alias = root / "init-alias.lua"
        alias.symlink_to(lua)
        if fixture == "writable_file":
            lua.chmod(0o664)
        elif fixture == "writable_directory":
            assets.chmod(0o775)
        elif fixture == "foreign_owner":
            os.chown(lua, 65534, -1)

        args = [str(binary), f"--lua-init=@{alias}"]
        runner = Mock()
        if error is not None:
            with pytest.raises(ValueError, match=f"^{error}$"):
                worker_preflight.check(args, runner)
            runner.assert_not_called()
        else:
            verified = [str(binary), f"--lua-init=@{lua}"]
            assert worker_preflight.check(args, runner) == verified
            assert runner.call_args_list == [
                call([*verified, "--dry-run"], timeout=10),
                call([*verified, "--intercept=0"], timeout=10),
            ]


def test_managed_lua_mismatch_stops_before_executing_binary(monkeypatch, tmp_path):
    monkeypatch.setattr(worker_preflight, "MANAGED_ROOT", tmp_path)
    monkeypatch.setattr(worker_preflight, "trusted_file", lambda path: path)
    binary = tmp_path / worker_preflight.VERSION / "nfqws2"
    lua = binary.parent / "lua" / "zapret-lib.lua"
    lua.parent.mkdir(parents=True)
    lua.write_bytes(b"tampered library")
    runner = Mock()
    with pytest.raises(ValueError, match=r"^bundle_mismatch$"):
        worker_preflight.check([str(binary), f"--lua-init=@{lua}"], runner)
    runner.assert_not_called()


@pytest.mark.parametrize("legacy_version", ["1.0.7", "1.0.8"])
@pytest.mark.parametrize("same_version", [True, False])
def test_managed_legacy_binary_requires_its_own_lua(
        monkeypatch, tmp_path, legacy_version, same_version):
    monkeypatch.setattr(worker_preflight, "MANAGED_ROOT", tmp_path)
    monkeypatch.setattr(worker_preflight, "trusted_file", lambda path: path)
    lua_version = legacy_version if same_version else worker_preflight.VERSION
    binary = tmp_path / legacy_version / "nfqws2"
    lua = tmp_path / lua_version / "lua" / "zapret-lib.lua"
    commit, lua_hashes = worker_preflight.MANAGED_RELEASES[lua_version]
    monkeypatch.setattr(worker_preflight, "_digest", lambda _path: lua_hashes[lua.name])
    runner = Mock(return_value=f"github version v{legacy_version} ({commit[:8]}) lua_compat_ver 4")
    args = [str(binary), f"--lua-init=@{lua}"]
    if lua_version == legacy_version:
        assert worker_preflight.prepare(args, runner) == args
        runner.assert_called_once_with([str(binary), "--version"], timeout=5)
    else:
        with pytest.raises(ValueError, match=r"^bundle_mismatch$"):
            worker_preflight.prepare(args, runner)
        runner.assert_not_called()


def test_packaged_binary_mismatch_aborts_before_preflight(monkeypatch, tmp_path):
    monkeypatch.setattr(worker_preflight, "MANAGED_ROOT", tmp_path)
    monkeypatch.setattr(worker_preflight, "trusted_file", lambda path: path)
    binary = tmp_path / worker_preflight.VERSION / "nfqws2"
    binary.parent.mkdir()
    binary.write_bytes(b"unexpected program")
    (binary.parent / "bundle.json").write_text(json.dumps({
        "version": worker_preflight.VERSION, "commit": worker_preflight.COMMIT,
        "machine": worker_preflight.platform.machine(), "system": "Linux",
        "files": {"nfqws2": "0" * 64},
    }), encoding="utf-8")
    runner = Mock()
    with pytest.raises(ValueError, match=r"^bundle_mismatch$"):
        worker_preflight.check([str(binary)], runner)
    runner.assert_not_called()
