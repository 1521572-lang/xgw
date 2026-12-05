"""Sample Selective state, its outgoing nft counter and NFQUEUE without packet capture."""

import argparse
import ipaddress
import json
import re
import time

from xgw import zapret2
from xgw.desync import route_evidence, worker
from xgw.net import cmd
from xgw.paths import LockTimeout, Paths
from xgw.watch import status
from xgw.watch.zapret2_control import transport_probes

TCP_FIELDS = ("bytes_sent", "bytes_acked", "bytes_received", "bytes_retrans", "data_segs_in")
TCP_INFO_OPTIONS = re.compile(
    r"(?:^|\s)(?:(?:mss|advmss|cwnd|pmtu|segs_in|segs_out):[0-9]+"
    r"|rto:[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)(?=\s|$)"
)
MAX_SOCKETS = 32
MEDIA_INTERVAL = 3
MAX_PAIR_SECONDS = 10
SOCKET_INTERVAL = 0.4
QUEUE_INTERVAL = 0.05
MAX_QUEUE_SECONDS = 120
MAX_SLOW_QUEUE_SECONDS = 330


def nft_rows(kind, name):
    try:
        return json.loads(cmd.run(
            ["nft", "-j", "list", kind, "inet", "xgw_guard", name], timeout=1
        ))["nftables"]
    except (cmd.CommandError, ValueError, KeyError):
        return []


def mark_value(item):
    if isinstance(item, dict):
        item = item.get("elem", {}).get("val")
    if type(item) is int:
        return item
    if isinstance(item, str):
        try:
            return int(item, 0)
        except ValueError:
            pass
    return None


def gate():
    for row in nft_rows("set", zapret2.LIVE):
        if (entry := row.get("set")) and entry.get("name") == zapret2.LIVE:
            values = [mark_value(item) for item in entry.get("elem", [])]
            if None in values:
                return None
            return {"marked": zapret2.MARK in values, "fake": zapret2.FAKE_MARK in values}
    return None


def outgoing_counter(queue):
    counters = []
    for row in nft_rows("chain", "zapret2_queue"):
        rule = row.get("rule", {})
        exprs = rule.get("expr", [])
        if not any(expr.get("queue", {}).get("num") == queue for expr in exprs):
            continue
        counters.extend({"handle": rule.get("handle"), **expr["counter"]}
                        for expr in exprs if "counter" in expr)
    if len(counters) == 1:
        counter = counters[0]
        return {key: counter.get(key) for key in ("handle", "packets", "bytes")}
    return None


def queue_reading(queue):
    try:
        rows = worker.QUEUE_STATE.read_text().splitlines()
    except PermissionError:
        return "denied", None
    except FileNotFoundError:
        return "missing_file", None
    except OSError:
        return "unavailable", None
    matches = [
        fields for fields in map(str.split, rows) if fields and fields[0] == str(queue)
    ]
    if not matches:
        return "no_listener", None
    if len(matches) != 1 or len(matches[0]) < 8:
        return "invalid_row", None
    fields = matches[0]
    try:
        values = tuple(int(fields[index]) for index in (1, 2, 5, 6, 7))
    except ValueError:
        return "invalid_row", None
    if values[0] <= 0 or any(not 0 <= value <= worker.COUNTER_MAX for value in values[1:]):
        return "invalid_row", None
    keys = ("peer", "backlog", "kernel_drops", "socket_drops", "sequence")
    return "listener", dict(zip(keys, values, strict=True))


def queue_state(queue):
    return queue_reading(queue)[1]


def worker_invocation():
    try:
        value = cmd.run(
            ["systemctl", "show", worker.SELECTED_UNIT, "-p", "InvocationID", "--value"],
            timeout=1,
        ).strip()
    except cmd.CommandError:
        return None
    return value if re.fullmatch(r"[0-9a-f]{32}", value) and int(value, 16) else None


def parse_socket_stats(text, *, include_local_endpoint=False, include_inode=False, peer_port=443):
    sockets = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if len(sockets) == MAX_SOCKETS:
            return {"state": "too_many_sockets", "sockets": []}
        fields = line.split(maxsplit=5)
        if len(fields) != 6:
            raise ValueError("invalid socket row")
        state, _, _, local, remote, details = fields
        address, sep, port = remote.rpartition(":")
        if not sep or port != str(peer_port):
            raise ValueError("invalid socket destination")
        peer = ipaddress.ip_address(address.removeprefix("[").removesuffix("]"))
        if isinstance(peer, ipaddress.IPv6Address) and peer.ipv4_mapped:
            peer = peer.ipv4_mapped
        match = re.search(r"(?:^|\s)sk:([a-f0-9]+)(?=\s|$)", details)
        if match is None:
            raise ValueError("missing socket cookie")
        metrics = _tcp_metrics(details)
        row = {"socket": match[1], "peer_ip": str(peer), "state": state, **metrics}
        if include_local_endpoint:
            row["local_endpoint"] = local
        if include_inode and (inode := re.search(r"(?:^|\s)ino:([1-9][0-9]*)(?=\s|$)", details)):
            row["inode"] = inode[1]
        owners = re.findall(r"\bpid=([1-9][0-9]*),", details)
        if owners:
            row["owner_pids"] = sorted({int(pid) for pid in owners})
        sockets.append(row)
    return {"state": "read", "sockets": sockets}


def _tcp_metrics(details):
    present = {}
    for name in TCP_FIELDS:
        if field := re.search(rf"(?:^|\s){name}:(\S*)", details):
            present[name] = int(field[1]) if re.fullmatch(r"[0-9]+", field[1]) else None
    if field := re.search(r"(?:^|\s)retrans:(\S*)", details):
        retrans = re.fullmatch(r"[0-9]+/([0-9]+)", field[1])
        present["retrans_total"] = int(retrans[1]) if retrans else None
    # ss can suppress rto, and it prints many TCP counters only when they are nonzero.
    tcp_info = TCP_INFO_OPTIONS.search(details) or any(
        value is not None for value in present.values()
    )
    absent = 0 if tcp_info else None
    return {name: present.get(name, absent) for name in (*TCP_FIELDS, "retrans_total")}


def _process_socket_inodes(pid):
    sockets = set()
    for fd in (worker.PROC / str(pid) / "fd").iterdir():
        try:
            target = str(fd.readlink())
        except FileNotFoundError:
            continue
        if match := re.fullmatch(r"socket:\[([1-9][0-9]*)\]", target):
            sockets.add(match[1])
    return sockets


def socket_stats(*, owners=False, owner_pid=None):
    try:
        flags = "-HtaOeinp" if owners and owner_pid is None else "-HtaOein"
        before = _process_socket_inodes(owner_pid) if owner_pid is not None else set()
        text = cmd.run(["ss", flags, "state", "big", "fwmark", "=", hex(zapret2.MARK),
                        "and", "dport", "=", ":443"], timeout=1)
        result = parse_socket_stats(text, include_inode=owner_pid is not None)
        if owner_pid is not None and result["state"] == "read":
            bound = before & _process_socket_inodes(owner_pid)
            for row in result["sockets"]:
                if row.pop("inode", None) in bound:
                    row["owner_pids"] = [owner_pid]
        return result
    except (OSError, cmd.CommandError):
        return {"state": "unavailable", "sockets": []}
    except ValueError:
        return {"state": "unexpected_format", "sockets": []}


def sample(paths, queue, *, sockets=False):
    started = time.time()
    try:
        view = status.read_status(paths, max_age=60) or {}
    except (ValueError, TypeError):
        view = {}
    selected = view.get("zapret2", {})
    if not isinstance(selected, dict):
        selected = {}
    lease = view.get("zapret2_reservation")
    generation = lease.get("generation") if isinstance(lease, dict) else None
    revision = view.get("zapret2_policy_key")
    invocation = worker_invocation()
    queue_start = time.time()
    live, outgoing = gate(), outgoing_counter(queue)
    queue_read_state, queued = queue_reading(queue)
    result = {
        "sample_at": started,
        "status_at": view.get("updated"),
        "revision": revision[:8] if isinstance(revision, str) else None,
        "state": selected.get("state"),
        "reason": selected.get("reason"),
        "generation": generation,
        "worker_invocation": invocation,
        "probes": transport_probes(selected.get("transport_probes"), now=started),
        "gate": live,
        "outgoing": outgoing,
        "queue": queued,
        "queue_read_state": queue_read_state,
        "queue_start_unix": queue_start,
        "queue_end_unix": time.time(),
    }
    if sockets:
        result["tcp_at"] = time.time()
        result["tcp"] = socket_stats()
    result["sample_end_at"] = time.time()
    return result


def media_sample(paths, queue, *, sockets=False):
    row = sample(paths, queue, sockets=sockets)
    row["route"] = None
    if row["state"] != "active":
        row["route_error"] = "selective_not_active"
        return row
    try:
        snapshot = route_evidence.snapshot(paths.xray_config_file, paths=paths)
    except route_evidence.EvidenceError as exc:
        row["route_error"] = str(exc)
    except LockTimeout:
        row["route_error"] = "apply_in_progress"
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, IndexError, AttributeError,
            cmd.CommandError):
        row["route_error"] = "read_failed"
    else:
        invocation = row["worker_invocation"]
        if invocation and invocation == worker_invocation():
            row["route"] = snapshot
            row["queue_owner_confirmed"] = worker.verify_owner(cmd.run, worker.SELECTED_UNIT, queue)
        else:
            row["route_error"] = "worker_changed"
    return row


def media_pair(before, after):
    previous, current = before["route"], after["route"]
    if not (previous and current):
        return {"state": "rejected", "reason": "route_sample_missing"}
    if (not before["revision"] or not before["worker_invocation"]
            or before["revision"] != after["revision"]
            or before["worker_invocation"] != after["worker_invocation"]):
        return {"state": "rejected", "reason": "policy_or_worker_changed"}
    if not (previous["client_zapret2_rule"] and current["client_zapret2_rule"]):
        return {"state": "rejected", "reason": "client_rule_inactive"}
    try:
        change = route_evidence.deltas(previous, current)
    except route_evidence.EvidenceError as exc:
        return {"state": "rejected", "reason": str(exc), **exc.details()}
    if current["monotonic_ns"] - previous["monotonic_ns"] > MAX_PAIR_SECONDS * 10**9:
        return {"state": "rejected", "reason": "sample_gap"}
    if not all((row["gate"] or {}).get("marked") is True for row in (before, after)):
        return {"state": "rejected", "reason": "gate_unconfirmed"}
    start = max(previous["unix"], before["queue_end_unix"])
    end = min(current["unix"], after["queue_start_unix"])
    if not 0 < end - start <= MAX_PAIR_SECONDS:
        return {"state": "rejected", "reason": "no_shared_window"}

    first_rule, last_rule = before["outgoing"], after["outgoing"]
    first_queue, last_queue = before["queue"], after["queue"]
    if not all((first_rule, last_rule, first_queue, last_queue)):
        return {"state": "rejected", "reason": "queue_sample_missing"}
    handle, peer = first_rule["handle"], first_queue["peer"]
    first_packets, last_packets = first_rule["packets"], last_rule["packets"]
    if (type(handle) is not int or handle != last_rule["handle"] or peer != last_queue["peer"]
            or type(first_packets) is not int or type(last_packets) is not int
            or not 0 <= first_packets <= last_packets
            or first_queue["sequence"] > last_queue["sequence"]):
        return {"state": "rejected", "reason": "queue_changed"}

    return {"state": "accepted", "start_unix": start, "end_unix": end,
            "queue_seconds": after["queue_end_unix"] - before["queue_end_unix"],
            "nft_packets": last_packets - first_packets,
            "queue_sequence_delta": last_queue["sequence"] - first_queue["sequence"],
            "probe_after": after["probes"].get("page", {}).get("started_at"),
            "probe_before": before["probes"].get("page", {}).get("started_at"), **change}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=int)
    parser.add_argument("--seconds", type=int, default=75)
    parser.add_argument("--socket-stats", action="store_true",
                        help="include TCP counters and private peer IPs in the local file")
    parser.add_argument("--media-pairs", action="store_true",
                        help="sample Xray counters with the queue and compare adjacent readings")
    parser.add_argument("--marked-sockets", action="store_true",
                        help="sample marked sockets and owner PIDs independently of counters")
    parser.add_argument("--owner-pid", type=int,
                        help="verify socket ownership against only this process")
    parser.add_argument("--socket-interval-ms", type=int,
                        help="minimum period between marked socket reads, 50–400 ms")
    parser.add_argument("--queue-only", action="store_true",
                        help="read the kernel queue table at 50 ms intervals for up to 120 seconds")
    parser.add_argument("--once", action="store_true",
                        help="read one status, outgoing rule and queue snapshot")
    parser.add_argument("--queue-interval-ms", type=int, choices=(50, 1000),
                        help=f"1 s interval supports up to {MAX_SLOW_QUEUE_SECONDS} seconds")
    args = parser.parse_args()
    duration_limit = MAX_SLOW_QUEUE_SECONDS if args.queue_only else 180
    if not 1 <= args.seconds <= duration_limit:
        parser.error(f"seconds must be 1–{duration_limit}")
    if not args.marked_sockets and (args.owner_pid is not None
                                    or args.socket_interval_ms is not None):
        parser.error("--owner-pid and --socket-interval-ms require --marked-sockets")
    if args.queue_interval_ms is not None and not args.queue_only:
        parser.error("--queue-interval-ms requires --queue-only")
    if args.once and (args.queue_only or args.marked_sockets or args.media_pairs):
        parser.error("--once requires the combined snapshot mode")
    if args.marked_sockets:
        if args.queue is not None or args.socket_stats or args.media_pairs or args.queue_only:
            parser.error("--marked-sockets is a standalone collection mode")
        if args.owner_pid is not None and args.owner_pid <= 0:
            parser.error("--owner-pid must be positive")
        interval = SOCKET_INTERVAL
        if args.socket_interval_ms is not None:
            if not 50 <= args.socket_interval_ms <= 400:
                parser.error("--socket-interval-ms must be 50–400")
            interval = args.socket_interval_ms / 1000
        deadline = time.monotonic() + args.seconds
        while time.monotonic() < deadline:
            tick = time.monotonic()
            start = time.time()
            details = socket_stats(owners=True, owner_pid=args.owner_pid)
            print(json.dumps({"socket_start_unix": start, "socket_unix": time.time(),
                              "sockets": details["sockets"], "state": details["state"]}),
                  flush=True)
            time.sleep(max(0, min(deadline, tick + interval) - time.monotonic()))
        return
    if args.queue is None or not 1 <= args.queue <= 65535:
        parser.error("queue must be 1–65535")
    if args.queue_only:
        interval = (args.queue_interval_ms or round(QUEUE_INTERVAL * 1000)) / 1000
        limit = MAX_SLOW_QUEUE_SECONDS if args.queue_interval_ms == 1000 else MAX_QUEUE_SECONDS
        if args.socket_stats or args.media_pairs or args.seconds > limit:
            parser.error(f"--queue-only requires 1–{limit} seconds and runs independently")
        deadline = time.monotonic() + args.seconds
        while time.monotonic() < deadline:
            tick = time.monotonic()
            started = time.time()
            state, queue = queue_reading(args.queue)
            print(json.dumps({"queue_start_unix": started, "queue_end_unix": time.time(),
                              "queue_read_state": state, "queue": queue}), flush=True)
            time.sleep(max(0, min(deadline, tick + interval) - time.monotonic()))
        return
    paths = Paths.from_env()
    if args.once:
        print(json.dumps(sample(paths, args.queue, sockets=args.socket_stats), allow_nan=False))
        return
    deadline = time.monotonic() + args.seconds
    previous = None
    while time.monotonic() < deadline:
        interval = MEDIA_INTERVAL if args.media_pairs else 1
        next_sample = time.monotonic() + interval
        if args.media_pairs:
            row = media_sample(paths, args.queue, sockets=args.socket_stats)
            if previous is not None:
                row["media_pair"] = media_pair(previous, row)
            previous = row
        else:
            row = sample(paths, args.queue, sockets=args.socket_stats)
        print(json.dumps(row, allow_nan=False), flush=True)
        time.sleep(max(0, min(next_sample, deadline) - time.monotonic()))


if __name__ == "__main__":
    main()
