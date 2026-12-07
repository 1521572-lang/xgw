"""Verify NFQUEUE depth and drop counters in an isolated network namespace."""

from __future__ import annotations

import argparse
import ctypes
import errno
import json
import multiprocessing
import os
import re
import signal
import socket
import stat
import subprocess
import sys
import threading
import time
from contextlib import contextmanager, nullcontext
from dataclasses import asdict
from pathlib import Path
from statistics import median

QUEUE = 201
PORT = 31085
OVERFLOW_PACKETS = 8
NETLINK_PACKETS = 32
NETLINK_RCVBUF = 2048
BINARY = Path("/opt/xgw/zapret2/1.0.7/nfqws2")
VERSION = re.compile(rb"^github version v?1\.0\.7 \(038c97e[0-9a-f]*\) lua_compat_ver \d+$",
                     re.MULTILINE)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def stop(proc):
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=2)


@contextmanager
def queue_listener(maxlen):
    try:
        library = ctypes.CDLL("libnetfilter_queue.so.1")
    except OSError as exc:
        raise ValueError("libnetfilter_queue_unavailable") from exc
    ptr = ctypes.c_void_p
    callback_type = ctypes.CFUNCTYPE(ctypes.c_int, ptr, ptr, ptr, ptr)
    for name, result, args in (
        ("nfq_open", ptr, []), ("nfq_close", ctypes.c_int, [ptr]),
        ("nfq_create_queue", ptr, [ptr, ctypes.c_uint16, callback_type, ptr]),
        ("nfq_set_mode", ctypes.c_int, [ptr, ctypes.c_uint8, ctypes.c_uint32]),
        ("nfq_set_queue_maxlen", ctypes.c_int, [ptr, ctypes.c_uint32]),
        ("nfq_destroy_queue", ctypes.c_int, [ptr]),
        ("nfq_fd", ctypes.c_int, [ptr]),
        # packet_id is the first 32-bit field in nfqnl_msg_packet_hdr.
        ("nfq_get_msg_packet_hdr", ctypes.POINTER(ctypes.c_uint32), [ptr]),
        ("nfq_set_verdict", ctypes.c_int, [ptr, ctypes.c_uint32, ctypes.c_uint32,
                                          ctypes.c_uint32, ptr]),
        ("nfq_handle_packet", ctypes.c_int, [ptr, ctypes.c_char_p, ctypes.c_int]),
    ):
        function = getattr(library, name)
        function.restype, function.argtypes = result, args

    def accept(queue, _message, data, _context):
        header = library.nfq_get_msg_packet_hdr(data)
        if not header:
            return -1
        return library.nfq_set_verdict(queue, socket.ntohl(header[0]), 1, 0, None)

    callback = callback_type(accept)
    handle = library.nfq_open()
    require(bool(handle), "test_nfq_open")
    queue = None
    try:
        queue = library.nfq_create_queue(handle, QUEUE, callback, None)
        require(bool(queue), "test_queue_create")
        require(library.nfq_set_mode(queue, 1, 0) >= 0, "test_copy_meta")
        require(library.nfq_set_queue_maxlen(queue, maxlen) >= 0, "test_queue_length")
        with socket.fromfd(library.nfq_fd(handle), socket.AF_NETLINK, socket.SOCK_RAW) as receiver:
            receiver.settimeout(1)
            yield library, handle, receiver
    finally:
        if queue:
            library.nfq_destroy_queue(queue)
        library.nfq_close(handle)


@contextmanager
def loopback_rule(*, bypass=False):
    subprocess.run(["/usr/sbin/ip", "link", "set", "lo", "up"], check=True, timeout=3)
    nft = "/usr/sbin/nft"
    queue_action = f"queue num {QUEUE}" + (" bypass" if bypass else "")
    rule = (
        "table inet xgw_queue_trial {\n"
        "  chain trial {\n"
        "    type filter hook output priority filter; policy accept;\n"
        f"    ip daddr 127.0.0.1 udp dport {PORT} {queue_action}\n"
        "  }\n"
        "}\n"
    )
    subprocess.run([nft, "-f", "-"], input=rule, text=True, check=True, timeout=3)
    try:
        yield
    finally:
        subprocess.run([nft, "delete", "table", "inet", "xgw_queue_trial"],
                       check=True, timeout=3)


def send_packets(count, *, payload=b"xgw-test"):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        sender.settimeout(0.5)
        for _ in range(count):
            try:
                sender.sendto(payload, ("127.0.0.1", PORT))
            except OSError as exc:
                if exc.errno not in (errno.EPERM, errno.ENOBUFS):
                    raise


@contextmanager
def queue_samples(sample, *, limit_netlink):
    """Fill either a one-slot queue or a small, undrained netlink receive buffer."""
    packets = NETLINK_PACKETS if limit_netlink else OVERFLOW_PACKETS
    maxlen = NETLINK_PACKETS * 2 if limit_netlink else 1
    with loopback_rule(), queue_listener(maxlen) as (_, _, receiver):
        receive_buffer = None
        if limit_netlink:
            receiver.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, NETLINK_RCVBUF)
            receive_buffer = receiver.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
        before = sample()
        require(before is not None and before.counters == (0, 0, 0), "test_queue_baseline")
        send_packets(packets)
        after = sample()
        require(after is not None and after.counters is not None
                and after.socket == before.socket, "test_queue_same_owner")
        overflow, netlink, sequence = after.counters
        if limit_netlink:
            print(json.dumps({
                "case": "netlink", "sent_attempts": packets, "receive_buffer": receive_buffer,
                "observed_overflow": overflow, "observed_netlink": netlink,
                "observed_sequence": sequence,
            }), flush=True)
            require(overflow == 0 and 0 < netlink < packets and sequence == packets,
                    "netlink_expected_counters")
        else:
            require((overflow, netlink) == (packets - 1, 0), "overflow_expected_counters")
        yield before, after, packets, receive_buffer


def accept_next(listener):
    library, handle, netlink = listener
    packet = netlink.recv(65536)
    require(library.nfq_handle_packet(handle, packet, len(packet)) >= 0, "test_verdict")


def serve_verdicts(ready):
    with queue_listener(64) as listener:
        ready.set()
        while True:
            try:
                accept_next(listener)
            except TimeoutError:
                continue


@contextmanager
def listener_process():
    context = multiprocessing.get_context("fork")
    ready = context.Event()
    process = context.Process(target=serve_verdicts, args=(ready,))
    process.start()
    try:
        require(ready.wait(3) and process.is_alive(), "stall_listener_not_ready")
        yield process.pid
    finally:
        if process.is_alive():
            process.kill()  # A stopped child cannot handle SIGTERM.
        process.join(3)
        require(not process.is_alive(), "stall_listener_not_reaped")
        process.close()


def run_stall(folder):
    sys.path.insert(0, str(folder / "src"))
    from xgw.desync import worker

    slot = worker.WorkerSlot()

    def observe(lease, pid):
        owner = worker.owner_sample(lambda *_a, **_kw: str(pid), lease.unit, QUEUE)
        require(owner is not None and owner.pending_packets is not None, "stall_owner_missing")
        return slot.observe_owner(lease, True, owner), owner

    with loopback_rule(), socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", PORT))
        receiver.settimeout(1)
        with listener_process() as pid:
            lease = slot.reserve(worker.ENGINE_UNIT, QUEUE)
            verified, empty = observe(lease, pid)
            require(verified and empty.pending_packets == 0, "stall_queue_not_empty")
            send_packets(1)
            require(receiver.recv(64) == b"xgw-test", "stall_healthy_delivery")

            os.kill(pid, signal.SIGSTOP)
            stop_until = time.monotonic() + 2
            while os.waitid(os.P_PID, pid, os.WSTOPPED | os.WNOHANG | os.WNOWAIT) is None:
                require(time.monotonic() < stop_until, "stall_listener_not_suspended")
                time.sleep(0.01)

            send_packets(3)
            started = time.monotonic()
            verified, backlog = observe(lease, pid)
            require(verified and backlog.pending_packets == 3, "stall_initial_backlog")
            added = False
            while verified:
                elapsed = time.monotonic() - started
                require(elapsed < 27, "stall_not_detected")
                if elapsed >= 5 and not added:
                    send_packets(2)
                    added = True
                time.sleep(1)
                verified, backlog = observe(lease, pid)
            _, journal = slot.snapshot()
            events = [event for event in journal["events"] if event["phase"] == "queue_stalled"]
            require(slot.stalled(lease) and journal["queue_counters"] is None
                    and len(events) == 1 and events[0]["stalled_ms"] >= 20_000
                    and backlog.pending_packets == 5 and backlog.counters[:2] == (0, 0),
                    "stall_detection_evidence")
            require(not observe(lease, pid)[0]
                    and slot.snapshot()[1]["last_seq"] == journal["last_seq"], "stall_duplicate_event")
            print(json.dumps({"case": "stalled", "generation": lease.generation,
                              "pending": backlog.pending_packets, "stalled_ms": events[0]["stalled_ms"]}),
                  flush=True)

        require(not worker.occupied(QUEUE), "stall_queue_still_bound")
        slot.release(lease)
        with listener_process() as pid:
            replacement = slot.reserve(worker.ENGINE_UNIT, QUEUE)
            verified, empty = observe(replacement, pid)
            require(verified and empty.pending_packets == 0
                    and replacement.generation == lease.generation + 1, "stall_replacement_owner")
            send_packets(1, payload=b"xgw-recovered")
            require(receiver.recv(64) == b"xgw-recovered", "stall_replacement_delivery")
            print(json.dumps({"case": "recovered", "generation": replacement.generation,
                              "pending": empty.pending_packets, "delivered": 1}), flush=True)
        slot.release(replacement)
    require(not worker.occupied(QUEUE), "stall_queue_left_bound")


def run_latency(folder):
    sys.path.insert(0, str(folder / "src"))
    from xgw.desync import worker

    def sample():
        return worker.owner_sample(lambda *_a, **_kw: str(os.getpid()), worker.ENGINE_UNIT, QUEUE)

    def send_batch(sender, start, size):
        sent = []
        for sequence in range(start, start + size):
            payload = sequence.to_bytes(4, "big")
            started = time.monotonic_ns()
            sender.sendall(payload)
            sent.append((payload, started))
        return sent

    def receive_batch(receiver, listener, sent):
        times = []
        for payload, started in sent:
            if listener is not None:
                accept_next(listener)
            require(receiver.recv(64) == payload, "latency_delivery")
            times.append((time.monotonic_ns() - started) / 1_000_000)
        return times

    subprocess.run(["/usr/sbin/ip", "link", "set", "lo", "up"], check=True, timeout=3)
    require(not worker.occupied(QUEUE), "queue_already_present")
    for mode in ("direct", "queue"):
        with (loopback_rule() if mode == "queue" else nullcontext(),
              queue_listener(16) if mode == "queue" else nullcontext() as listener,
              socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender,
              socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver):
            receiver.bind(("127.0.0.1", PORT))
            receiver.settimeout(1)
            sender.connect(("127.0.0.1", PORT))
            sequence = 0

            for batch_size in (1, 8):
                before = sample()
                if listener is not None:
                    require(before is not None and before.pending_packets == 0
                            and before.counters is not None, "latency_queue_baseline")
                else:
                    require(before is None, "latency_direct_queue")
                timings = []
                for _ in range(64 // batch_size):
                    sent = send_batch(sender, sequence, batch_size)
                    sequence += batch_size
                    timings.extend(receive_batch(receiver, listener, sent))
                after = sample()
                overflow = netlink = None
                if before is not None:
                    require(after is not None and after.socket == before.socket
                            and after.pending_packets == 0 and after.counters is not None,
                            "latency_queue_sample")
                    overflow = after.counters[0] - before.counters[0]
                    netlink = after.counters[1] - before.counters[1]
                    assigned = after.counters[2] - before.counters[2]
                    require(overflow == netlink == 0 and assigned == 64,
                            "latency_queue_losses")
                timings.sort()
                rank_95 = (95 * len(timings) + 99) // 100
                print(json.dumps({"case": "latency", "mode": mode, "batch": batch_size,
                                  "delivered": len(timings), "p50_ms": round(median(timings), 3),
                                  "p95_ms": round(timings[rank_95 - 1], 3),
                                  "overflow": overflow, "netlink": netlink}), flush=True)

            if listener is not None:
                held = send_batch(sender, sequence, 8)
                time.sleep(0.05)
                delayed = sample()
                require(delayed is not None and delayed.pending_packets == len(held)
                        and delayed.counters is not None, "latency_held_batch")
                resumed = time.monotonic_ns()
                delivered = len(receive_batch(receiver, listener, held))
                recovery_ms = (time.monotonic_ns() - resumed) / 1_000_000
                recovered = sample()
                require(recovered is not None and recovered.socket == delayed.socket
                        and recovered.pending_packets == 0
                        and recovered.counters == delayed.counters,
                        "latency_recovery")
                print(json.dumps({"case": "recovery", "held": len(held), "delivered": delivered,
                                  "recovery_ms": round(recovery_ms, 3)}), flush=True)
    require(not worker.occupied(QUEUE), "queue_left_bound")


def run_pending(folder, *, bypass=False):
    sys.path.insert(0, str(folder / "src"))
    from xgw.config import Config
    from xgw.desync import client, monitor_queue, worker
    from xgw.watch.zapret2_control import card

    cfg = Config()
    cfg.zapret2.engine = "auto"
    key = worker.policy_revision(cfg.zapret2)
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, QUEUE, policy_key=key)
    rows = []

    def observe(case, expected_depth, expected_loss, *, delivered=None):
        owner = worker.owner_sample(lambda *_a, **_kw: str(os.getpid()), lease.unit, QUEUE)
        if expected_depth is None:
            require(owner is None and not worker.occupied(QUEUE), case + "_owner")
        else:
            require(owner is not None and owner.pending_packets == expected_depth, case + "_owner")
        slot.observe_owner(lease, owner is not None, owner)
        now = time.time()
        snapshot = {
            "daemon": True, "updated": now, "zapret2_policy_key": key,
            "zapret2_reservation": asdict(lease), "zapret2_worker_events": slot.snapshot()[1],
            "capture": {"loaded": True, "nfqws2": {
                "state": "active", "queue": QUEUE, "profile": cfg.zapret2.engine_profile,
            }},
        }
        panel = card(cfg, snapshot, {"mode": "on"}, True, now=now)
        counters = panel["counters"]
        require(counters["queue_pending_packets"] == expected_depth
                and counters["queue_overflow"] == expected_loss
                and counters["queue_netlink_dropped"] == (None if owner is None else 0),
                case + "_projection")
        row = client.observation({"zapret2": panel})
        sample = row.get("queue_loss_sample")
        if expected_depth is None:
            require(sample is None, case + "_monitor")
        else:
            require(sample is not None and sample.get("pending_packets") == expected_depth,
                    case + "_monitor")
        rows.append(row)
        record = {"case": case, "pending": expected_depth, "overflow": expected_loss}
        if delivered is not None:
            record["delivered"] = delivered
        print(json.dumps(record), flush=True)

    def require_no_delivery(receiver, case):
        receiver.settimeout(0.15)
        try:
            receiver.recv(64)
        except TimeoutError:
            return
        raise ValueError(case)

    def probe_without_owner(receiver, case):
        payload = f"xgw-queue-{case}".encode("ascii")
        send_packets(1, payload=payload)
        if bypass:
            receiver.settimeout(1)
            require(receiver.recv(64) == payload, case + "_bypass_delivery")
        require_no_delivery(receiver, case + "_unexpected_delivery")
        observe(case, None, None, delivered=int(bypass))

    with loopback_rule(bypass=bypass), socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", PORT))
        probe_without_owner(receiver, "absent")
        with queue_listener(2) as listener:
            observe("empty", 0, 0)
            send_packets(1, payload=b"xgw-held")
            require_no_delivery(receiver, "unexpected_delivery_before_verdict")
            observe("held", 1, 0)
            send_packets(1, payload=b"xgw-queued")
            send_packets(1, payload=b"xgw-overflow")
            require_no_delivery(receiver, "unexpected_delivery_at_overflow")
            observe("overflow", 2, 1)
            resumed = time.monotonic()
            receiver.settimeout(1)
            for payload in (b"xgw-held", b"xgw-queued"):
                accept_next(listener)
                require(receiver.recv(64) == payload, "test_verdict_delivery")
            print(json.dumps({"case": "resumed", "delivered": 2,
                              "recovery_ms": round((time.monotonic() - resumed) * 1000, 3)}),
                  flush=True)
            observe("drained", 0, 1)
            require_no_delivery(receiver, "unexpected_delivery_after_overflow")
        probe_without_owner(receiver, "closed")

    stats = monitor_queue.queue_losses(rows)
    require(stats.get("peak_pending_packets_by_policy") == {"off/auto": 2},
            "test_monitor_queue_peak")
    losses = stats["by_policy"].get("off/auto", {})
    require(losses.get("intervals") == 3 and losses.get("overflow_delta") == 1
            and losses.get("netlink_delta") == 0, "test_monitor_continuous_loss_series")
    strategies = stats.get("by_strategy", {}).get("off/auto", {})
    profile = strategies.get(cfg.zapret2.engine_profile, {})
    delivery_by_mode = stats.get("netlink_delivery_by_strategy", {}).get("off/auto", {})
    delivery = delivery_by_mode.get(cfg.zapret2.engine_profile, {})
    require(delivery.get("assigned_ids") == 2 and delivery.get("failed_delivery") == 0
            and delivery.get("loss_fraction") == 0, "test_monitor_profile_delivery")
    drain_gap = profile.get("max_drain_sample_gap_s", 0)
    require(profile.get("observed_drains") == 1 and 0 < drain_gap <= profile["seconds"],
            "test_monitor_drain_observed")
    print(json.dumps({"case": "monitor", "peak": 2, "intervals": 3,
                      "overflow_delta": 1, "netlink_delta": 0, "observed_drains": 1,
                      "max_drain_sample_gap_s": drain_gap,
                      "assigned_ids": delivery["assigned_ids"],
                      "failed_delivery": delivery["failed_delivery"]}), flush=True)


def run(folder):
    sys.path.insert(0, str(folder / "src"))
    from xgw.config import Config
    from xgw.desync import client, event_socket, worker
    from xgw.watch.zapret2_control import card

    status = folder / "status.json"
    endpoint = folder / "events.sock"
    ending = threading.Event()
    service = threading.Thread(target=event_socket.serve, args=(endpoint, status, ending),
                               daemon=True)
    service.start()
    frame = b'{"version":1,"epoch":null,"after":0}\n'
    slot = worker.WorkerSlot()
    selected = Config()
    selected.zapret2.mode = "selective"
    selected.zapret2.queue_num = QUEUE
    selected_key = worker.policy_revision(selected.zapret2)

    def start_ms(lease):
        now = time.time()
        snapshot = {
            "daemon": True, "updated": now, "zapret2_policy_key": selected_key,
            "zapret2_reservation": asdict(lease), "zapret2_worker_events": slot.snapshot()[1],
            "capture": {"loaded": True},
            "zapret2": {"state": "active", "valid_until": now + 10},
        }
        return card(selected, snapshot, {"mode": "on"}, True, now=now)["evidence"][
            "worker_start_ms"
        ]

    def read():
        snapshot = {"daemon": True, "updated": time.time(),
                    "zapret2_worker_events": slot.snapshot()[1]}
        status.write_text(json.dumps(snapshot), encoding="utf-8")
        deadline = time.monotonic() + 3
        while True:
            try:
                return event_socket.request(endpoint, frame)
            except (FileNotFoundError, ConnectionRefusedError):
                require(time.monotonic() < deadline, "socket_unavailable")
                time.sleep(0.025)

    try:
        for count in (1, 2):
            lease = slot.reserve(worker.SELECTED_UNIT, QUEUE, policy_key=selected_key)
            require(start_ms(lease) is None, "startup_before_listener")
            with (folder / f"worker-{count}.log").open("xb") as log:
                proc = subprocess.Popen(
                    [str(BINARY), "--intercept=1", f"--qnum={QUEUE}", "--uid=65534:65534",
                     "--filter-tcp=443"],
                    stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                )
            try:
                deadline = time.monotonic() + 5
                while True:
                    sample = worker.owner_sample(lambda *_a, **_kw: str(proc.pid),
                                                 lease.unit, QUEUE)
                    if sample is not None:
                        break
                    require(proc.poll() is None and time.monotonic() < deadline, "listener_start")
                    time.sleep(0.05)
                require(sample.counters == (0, 0, 0), "kernel_counter_layout")
                slot.observe_owner(lease, True, sample)
                elapsed = start_ms(lease)
                require(type(elapsed) is int and 0 <= elapsed <= 6_000, "startup_proof")
                slot.observe_owner(lease, True, sample)
                require(start_ms(lease) == elapsed, "startup_moved_after_repeat")
                initial = read()
                counters = initial.get("queue_counters")
                require(initial["state"] == "snapshot" and isinstance(counters, dict)
                        and counters["generation"] == count and counters["overflow"] == 0
                        and counters["netlink"] == 0 and counters["source"] == worker.QUEUE_SOURCE,
                        "socket_counters")
            finally:
                stop(proc)
            absent = worker.owner_sample(lambda *_a, **_kw: str(proc.pid), lease.unit, QUEUE)
            require(absent is None and not worker.occupied(QUEUE), "listener_still_present")
            slot.observe_owner(lease, False)
            require(start_ms(lease) is None, "startup_after_listener_loss")
            lost = read()
            require(lost["state"] == "snapshot" and lost["queue_counters"] is None
                    and lost["events"][-1]["phase"] == "owner_unverified"
                    and all(e["phase"] != "queue_drops" for e in lost["events"]),
                    "socket_listener_loss")
            slot.release(lease)
            print(json.dumps({"generation": count, "kernel_counters": [0, 0],
                              "event_socket": "ok", "worker_start_ms": elapsed,
                              "after_listener_loss": None}), flush=True)
        cfg = Config()
        cfg.zapret2.engine = "auto"
        key = worker.policy_revision(cfg.zapret2)

        def engine_card(snapshot):
            snapshot["updated"] = time.time()
            snapshot["zapret2_worker_events"] = slot.snapshot()[1]
            return card(cfg, snapshot, {"mode": "on"}, True)

        def sample_engine():
            return worker.owner_sample(lambda *_a, **_kw: str(os.getpid()), worker.ENGINE_UNIT, QUEUE)

        for case in ("overflow", "netlink"):
            lease = slot.reserve(worker.ENGINE_UNIT, QUEUE, policy_key=key)
            snapshot = {
                "daemon": True, "zapret2_policy_key": key, "zapret2_reservation": asdict(lease),
                "capture": {"loaded": True, "nfqws2": {
                    "state": "active", "profile": "seqovl", "queue": QUEUE,
                }},
            }

            with queue_samples(sample_engine, limit_netlink=case == "netlink") as (
                before, after, packets, receive_buffer,
            ):
                slot.observe_owner(lease, True, before)
                first = client.observation({"zapret2": engine_card(snapshot)})
                slot.observe_owner(lease, True, after)
                overflow, netlink, assigned = after.counters
                event = read()["events"][-1]
                require(event["phase"] == "queue_drops" and event["generation"] == lease.generation
                        and event["overflow_delta"] == overflow and event["netlink_delta"] == netlink,
                        "drop_event")
                current = engine_card(snapshot)
                losses = current["counters"]
                require(losses["queue_overflow"] == overflow
                        and losses["queue_netlink_dropped"] == netlink
                        and losses["queue_dropped"] == overflow + netlink, "drop_panel_projection")
                last = client.observation({"zapret2": current})
            require(not worker.occupied(QUEUE), "test_listener_still_present")
            slot.observe_owner(lease, False)
            current = engine_card(snapshot)
            require(read()["queue_counters"] is None and current["counters"]["queue_dropped"] is None,
                    "test_cleared_after_close")
            missing = client.observation({"zapret2": current})
            require("queue_loss_sample" not in missing, "monitor_listener_loss")
            journal = folder / f"queue-monitor-{case}.jsonl"
            with journal.open("x", encoding="utf-8") as stream:
                for row in (first, last, missing):
                    stream.write(json.dumps(row) + "\n")
            observed = client.analyze(journal)["queue_losses"]
            summary = observed["by_policy"].get("off/auto", {})
            delivery = observed["netlink_delivery_by_policy"]["off/auto"]
            require(observed["samples_with_counters"] == 2 and summary.get("intervals") == 1
                    and summary.get("overflow_delta") == overflow
                    and summary.get("netlink_delta") == netlink, "monitor_drop_delta")
            require(assigned == (packets if case == "netlink" else 1)
                    and delivery["intervals"] == 1 and delivery["seconds"] == summary["seconds"]
                    and delivery["assigned_ids"] == assigned and delivery["failed_delivery"] == netlink
                    and delivery["loss_fraction"] == netlink / assigned, "monitor_delivery_fraction")
            slot.release(lease)
            print(json.dumps({"case": case, "generation": lease.generation, "sent_attempts": packets,
                              "receive_buffer": receive_buffer, "overflow_delta": overflow,
                              "netlink_delta": netlink, "panel_projection": "ok",
                              "after_listener_loss": None, "monitor_losses": observed}), flush=True)
    finally:
        ending.set()
        service.join(timeout=3)
    require(not service.is_alive(), "socket_shutdown")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--host-netns", type=int, required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--pending-only", action="store_true")
    modes.add_argument("--pending-bypass-only", action="store_true")
    modes.add_argument("--latency-only", action="store_true")
    modes.add_argument("--stall-only", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        folder = args.out
        info = folder.lstat()
        require(os.geteuid() == 0 and folder.parent == Path("/run")
                and folder.name.startswith("xgw-worker-diag.")
                and stat.S_ISDIR(info.st_mode) and info.st_uid == 0
                and stat.S_IMODE(info.st_mode) == 0o700, "private_root_dir_required")
        devices = {line.partition(":")[0].strip() for line in
                   Path("/proc/net/dev").read_text().splitlines()[2:]}
        require(Path("/proc/self/ns/net").stat().st_ino != args.host_netns
                and devices == {"lo"}, "isolation_required")
        if args.latency_only:
            run_latency(folder)
        elif args.pending_only or args.pending_bypass_only:
            run_pending(folder, bypass=args.pending_bypass_only)
        elif args.stall_only:
            run_stall(folder)
        else:
            require(VERSION.search(subprocess.check_output([str(BINARY), "--version"],
                                                           stderr=subprocess.STDOUT, timeout=5))
                    is not None, "engine_mismatch")
            run(folder)
    except (ImportError, OSError, ValueError, subprocess.SubprocessError) as exc:
        reason = str(exc) if isinstance(exc, ValueError) and re.fullmatch(
            r"[a-z0-9_]+", str(exc)
        ) else type(exc).__name__
        print("WORKER_QUEUE_LAB_FAILED", reason)
        return 2
    if args.latency_only:
        print("NFQUEUE_LATENCY_LAB_OK")
    elif args.stall_only:
        print("NFQUEUE_STALL_LAB_OK")
    elif args.pending_bypass_only:
        print("NFQUEUE_PENDING_BYPASS_LAB_OK")
    else:
        print("NFQUEUE_PENDING_LAB_OK" if args.pending_only else "WORKER_QUEUE_LAB_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
