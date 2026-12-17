"""Summarize an SQM session after each CAKE trial has a verified rollback."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from docs.helpers import fq_codel_restore as restore
from docs.helpers import m4a_cake_compare as comparison


def summarize(directory: Path, scope: str) -> dict:
    calibration = comparison.parse_trial(restore.read_json(directory / "CALIBRATION.json"), 1)
    if calibration.discipline != "fq_codel" or calibration.received == 0:
        raise comparison.EvidenceError("invalid_calibration")

    runs = []
    for pair in range(1, comparison.MIN_PAIRS + 1):
        for offset in range(2):
            data = restore.read_json(directory / f"RUN-{pair}-{offset}.json")
            trial = comparison.parse_trial(data, pair)
            if trial.discipline == "cake":
                receipt = directory / f"RESTORED-{pair}-{offset}.json"
                try:
                    rollback = restore.read_json(receipt)
                except FileNotFoundError as exc:
                    raise comparison.EvidenceError("rollback_unverified") from exc
                if rollback != {"status": "restored"}:
                    raise comparison.EvidenceError("rollback_unverified")
            runs.append(data)

    result = comparison.compare({"calibration_mbps": calibration.mbps, "runs": runs}, scope)
    result["verified_rollbacks"] = comparison.MIN_PAIRS
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", required=True, choices=("synthetic", "wan"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = summarize(args.directory, args.scope)
        output = json.dumps(result, allow_nan=False, sort_keys=True)
    except comparison.EvidenceError as exc:
        output = json.dumps({"scope": args.scope, "status": "blocked", "reason": str(exc)})
        print(output)
        return 1
    except (OSError, ValueError, RecursionError, OverflowError):
        result = {"scope": args.scope, "status": "blocked", "reason": "unreadable_input"}
        output = json.dumps(result)
        print(output)
        return 1
    print(output)
    return int(result["status"] != "compared")


if __name__ == "__main__":
    raise SystemExit(main())
