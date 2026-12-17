"""Plan and verify restoration of a single fq_codel root from tc JSON."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path

from xgw.net.lan import valid_interface

UINT32 = 2**32 - 1
CODEL_TICK_NS = 1 << 10
NANOSECONDS_PER_MICROSECOND = 1000
HANDLE = re.compile(r"[0-9a-f]{1,4}:")
REQUIRED = ("limit", "flows", "quantum", "target", "interval", "memory_limit", "drop_batch")
OPTIONAL = {"ecn", "ce_threshold", "ce_threshold_selector", "ce_threshold_mask"}
MAX_JSON_BYTES = 256 * 1024


class SnapshotError(ValueError):
    """The snapshot does not describe a supported queue configuration."""


@dataclass(frozen=True)
class Queue:
    handle: str
    options: dict[str, int | bool]


def _integer(value: object, lower: int, upper: int = UINT32) -> int:
    if type(value) is not int or not lower <= value <= upper:
        raise SnapshotError("invalid_option")
    return value


def parse_queue(data: object, interface: str) -> Queue:
    if not valid_interface(interface) or interface == "lo":
        raise SnapshotError("invalid_interface")
    if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
        raise SnapshotError("expected_single_root")
    root = data[0]
    if (root.get("kind") != "fq_codel" or root.get("root") is not True
            or root.get("dev", interface) != interface):
        raise SnapshotError("expected_fq_codel_root")
    if any(root.get(name) for name in ("ingress_block", "egress_block", "offloaded", "hw_offload")):
        raise SnapshotError("unsupported_queue_attachment")
    handle = root.get("handle")
    if not isinstance(handle, str) or not HANDLE.fullmatch(handle):
        raise SnapshotError("invalid_handle")
    handle = f"{int(handle[:-1], 16):x}:"
    options = root.get("options")
    if not isinstance(options, dict) or set(options).difference(REQUIRED, OPTIONAL):
        raise SnapshotError("unsupported_options")
    parsed: dict[str, int | bool] = {
        key: _integer(options.get(key), 1, UINT32 - (key == "memory_limit"))
        for key in REQUIRED
    }
    ecn = options.get("ecn", False)
    if type(ecn) is not bool:
        raise SnapshotError("invalid_option")
    parsed["ecn"] = ecn
    if "ce_threshold" in options:
        parsed["ce_threshold"] = _integer(options["ce_threshold"], 0, UINT32 - 1)
    selector, mask = "ce_threshold_selector", "ce_threshold_mask"
    if selector in options or mask in options:
        if "ce_threshold" not in parsed:
            raise SnapshotError("missing_ce_threshold")
        parsed[selector] = _integer(options.get(selector), 0, 254)
        parsed[mask] = _integer(options.get(mask), 0, 255)
    return Queue(handle, parsed)


def _restore_time(dumped_us: int, maximum_us: int = UINT32) -> str:
    """Return a tc time setting that encodes the exact dumped CoDel tick."""
    # sch_fq_codel rounds down in both directions. Recover the tick first,
    # then find the smallest whole-microsecond tc argument that encodes it.
    dumped_ns = dumped_us * NANOSECONDS_PER_MICROSECOND
    ticks = (dumped_ns + CODEL_TICK_NS - 1) // CODEL_TICK_NS
    tick_ns = ticks * CODEL_TICK_NS
    requested_us = (tick_ns + NANOSECONDS_PER_MICROSECOND - 1) // NANOSECONDS_PER_MICROSECOND
    if tick_ns // NANOSECONDS_PER_MICROSECOND != dumped_us or requested_us > maximum_us:
        raise SnapshotError("unrepresentable_time")
    return f"{requested_us}us"


def restore_plan(queue: Queue, filters: object, interface: str, default_qdisc: str) -> dict:
    if filters != []:
        raise SnapshotError("expected_empty_root_filters")
    command = ["tc", "qdisc"]
    device = ["dev", interface, "root"]
    if queue.handle == "0:":
        if default_qdisc != "fq_codel":
            raise SnapshotError("kernel_default_is_not_fq_codel")
        return {"mode": "kernel_default", "restore_argv": [*command, "del", *device]}

    options = queue.options
    argv = [*command, "replace", *device, "handle", queue.handle, "fq_codel"]
    for key in REQUIRED:
        value = _restore_time(options[key]) if key in {"target", "interval"} else str(options[key])
        argv.extend((key, value))
    argv.append("ecn" if options["ecn"] else "noecn")
    if "ce_threshold" in options:
        # iproute2 reserves UINT32_MAX as its absent ce_threshold sentinel.
        argv.extend(("ce_threshold", _restore_time(options["ce_threshold"], UINT32 - 1)))
    if "ce_threshold_selector" in options:
        selector = options["ce_threshold_selector"]
        mask = options["ce_threshold_mask"]
        argv.extend(("ce_threshold_selector", f"{selector:#x}/{mask:#x}"))
    return {"mode": "explicit", "restore_argv": argv}


def read_json(path: Path) -> object:
    with path.open("rb") as stream:
        raw = stream.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise SnapshotError("input_too_large")
    return json.loads(raw)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interface", required=True)
    parser.add_argument("--default-qdisc", default="")
    parser.add_argument("--filters", required=True, type=Path)
    parser.add_argument("--restored", type=Path)
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    try:
        baseline = parse_queue(read_json(args.baseline), args.interface)
        if args.restored is None:
            result = restore_plan(
                baseline, read_json(args.filters), args.interface, args.default_qdisc,
            )
            result["status"] = "planned"
        else:
            if read_json(args.filters) != []:
                raise SnapshotError("expected_empty_root_filters")
            restored = parse_queue(read_json(args.restored), args.interface)
            if baseline != restored:
                raise SnapshotError("queue_changed")
            result = {"status": "restored"}
    except SnapshotError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        return 1
    except (OSError, ValueError, RecursionError):
        print(json.dumps({"status": "blocked", "reason": "unreadable_snapshot"}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
