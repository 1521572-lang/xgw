"""Summarize paired fq_codel and CAKE measurements from a saved JSON file."""

from __future__ import annotations

import argparse
import json
import math
import statistics
from dataclasses import dataclass
from pathlib import Path

from docs.helpers.m4a_cake_bench import BASELINE_TOLERANCE

DISCIPLINES = {"fq_codel", "cake"}
MIN_PAIRS = 3
MAX_INPUT_BYTES = 512 * 1024


class EvidenceError(ValueError):
    """Comparison failed a fixed input contract."""


@dataclass(frozen=True)
class Trial:
    discipline: str
    mbps: float
    sent: int
    received: int
    p95_ms: float | None

    @property
    def loss_percent(self) -> float:
        return (self.sent - self.received) / self.sent * 100


def number(value: object, *, allow_zero: bool = False) -> float:
    if type(value) not in (int, float) or not math.isfinite(value):
        raise EvidenceError("invalid_number")
    if value < 0 or (value == 0 and not allow_zero):
        raise EvidenceError("invalid_number")
    return float(value)


def parse_trial(row: object, pair: int) -> Trial:
    if not isinstance(row, dict) or type(row.get("pair")) is not int or row["pair"] != pair:
        raise EvidenceError("invalid_pair_order")
    discipline = row.get("discipline")
    if not isinstance(discipline, str) or discipline not in DISCIPLINES:
        raise EvidenceError("invalid_discipline")
    qdisc = row.get("qdisc")
    if not isinstance(qdisc, list) or not all(isinstance(item, dict) for item in qdisc):
        raise EvidenceError("invalid_qdisc")
    if [item.get("kind") for item in qdisc if item.get("root") is True] != [discipline]:
        raise EvidenceError("unexpected_root_qdisc")
    rtt = row.get("loaded_rtt")
    if not isinstance(rtt, dict):
        raise EvidenceError("invalid_loaded_rtt")
    sent = rtt.get("sent")
    received = rtt.get("received")
    if type(sent) is not int or type(received) is not int or not 0 <= received <= sent or not sent:
        raise EvidenceError("invalid_ping_counts")
    p95 = rtt.get("p95_ms")
    if not received and p95 is not None:
        raise EvidenceError("rtt_reported_without_replies")
    return Trial(
        discipline, number(row.get("receive_mbps")), sent, received,
        number(p95, allow_zero=True) if received else None,
    )


def compare(payload: object, scope: str) -> dict:
    if not isinstance(payload, dict):
        raise EvidenceError("expected_object")
    calibration = number(payload.get("calibration_mbps"))
    runs = payload.get("runs")
    if not isinstance(runs, list) or len(runs) % 2 or len(runs) < MIN_PAIRS * 2:
        raise EvidenceError("expected_complete_pairs")

    pairs = []
    previous_first = None
    for index in range(0, len(runs), 2):
        pair = index // 2 + 1
        first = parse_trial(runs[index], pair)
        second = parse_trial(runs[index + 1], pair)
        if first.discipline == second.discipline or first.discipline == previous_first:
            raise EvidenceError("expected_alternating_disciplines")
        if first.sent != second.sent:
            raise EvidenceError("unequal_ping_budgets")
        previous_first = first.discipline
        pairs.append((first, second) if first.discipline == "fq_codel" else (second, first))

    max_drift = max(abs(control.mbps - calibration) / calibration for control, _ in pairs)
    result = {
        "scope": scope,
        "pair_count": len(pairs),
        "status": "compared",
        "max_fq_codel_drift_percent": max_drift * 100,
    }
    if max_drift > BASELINE_TOLERANCE and not math.isclose(max_drift, BASELINE_TOLERANCE):
        return {**result, "status": "baseline_drift"}
    all_lost = sum(not trial.received for pair in pairs for trial in pair)
    if all_lost:
        return {**result, "status": "missing_loaded_rtt", "runs_without_replies": all_lost}

    deltas = []
    for control, cake in pairs:
        assert control.p95_ms is not None and cake.p95_ms is not None
        deltas.append({
            "throughput_percent": (cake.mbps - control.mbps) / control.mbps * 100,
            "loaded_p95_ms": cake.p95_ms - control.p95_ms,
            "loss_percentage_points": cake.loss_percent - control.loss_percent,
        })
    return {
        **result,
        "cake_minus_fq_codel": {
            metric: statistics.median(delta[metric] for delta in deltas)
            for metric in deltas[0]
        },
        "paired_deltas": deltas,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", required=True, choices=("synthetic", "wan"))
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        with args.input.open("rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise EvidenceError("input_too_large")
        result = compare(json.loads(raw), args.scope)
        output = json.dumps(result, allow_nan=False, sort_keys=True)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError, OverflowError):
        print(json.dumps({"scope": args.scope, "status": "unreadable_input"}))
        return 1
    except EvidenceError as exc:
        print(json.dumps({"scope": args.scope, "status": "invalid_input", "reason": str(exc)}))
        return 1
    except ValueError:
        failure = {"scope": args.scope, "status": "invalid_input", "reason": "invalid_number"}
        print(json.dumps(failure))
        return 1
    print(output)
    return int(result["status"] != "compared")


if __name__ == "__main__":
    raise SystemExit(main())
