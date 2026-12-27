"""Reconcile the pinned Unit and Qt reports with the one required qemu-img retry."""

import argparse
import json
from pathlib import Path
from xml.etree.ElementTree import ParseError

from .acceptance_test_gate import compare, read
from .install_code_readiness import digest

BASELINE = "b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448"
FULL = "3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791"
RETRY = "tests.test_subscription_browser_recovery::test_rebuild_uses_accepted_base_in_new_directory"


def reconcile(baseline: Path, full: Path, retry: Path) -> dict:
    if digest(baseline) != BASELINE or digest(full) != FULL:
        raise ValueError("unexpected_regression_input")
    before = read(baseline, Path.cwd())
    current = read(full, Path.cwd())
    delta = compare(current, before)
    if delta["missing_tests"] or delta["new_skips"]:
        raise ValueError("changed_baseline_cases")
    added = delta["added_tests"]
    if len(added) != 180 or RETRY not in added or current[RETRY]["outcome"] != "skipped":
        raise ValueError("unexpected_added_cases")
    if any(current[key]["outcome"] != "passed" for key in added if key != RETRY):
        raise ValueError("other_added_case_not_passed")
    if any(case["outcome"] in ("failure", "error") for case in current.values()):
        raise ValueError("failed_full_run")
    repeated = read(retry, Path.cwd())
    if repeated.keys() != {RETRY} or repeated[RETRY]["outcome"] != "passed":
        raise ValueError("retry_not_passed")
    return {
        "ok": True, "baseline_cases": len(before), "full_cases": len(current),
        "full_skips": sum(case["outcome"] == "skipped" for case in current.values()),
        "added_passed": len(added) - 1, "added_skipped": [RETRY],
        "retry_passed": [RETRY], "retry_sha256": digest(retry),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "full", "retry"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        result = reconcile(args.baseline, args.full, args.retry)
    except (OSError, ValueError, ParseError) as error:
        reason = str(error) if isinstance(error, ValueError) and str(error).isidentifier() else (
            type(error).__name__
        )
        print(json.dumps({"ok": False, "reason": reason}))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
