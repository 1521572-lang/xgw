"""Verify the JUnit and coverage files produced by tests/run_unit_ci.sh."""

from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from .acceptance_test_gate import MAX_BYTES, compare, coverage_shortfalls, read, read_coverage

POOL_QT_SUITE = "test_gui_pool_replies"
QT_SUITES = (
    "test_gui_poll",
    "test_gui_qt",
    POOL_QT_SUITE,
    "test_vpn_ui_map_visibility",
    "test_vpn_ui_sidebar",
    "test_vpn_ui_window",
    "test_vpn_ui_dashboard",
)
SUITES = ("unit", *QT_SUITES)
REQUIRED = (
    ("test_usage", "test_meter_keeps_nft_baseline_after_an_unavailable_listing"),
    ("test_usage", "test_meter_records_final_nft_sample_before_replacing_table"),
    ("test_usage", "test_meter_keeps_the_sample_day_when_nft_replacement_crosses_midnight"),
    ("test_usage", "test_meter_retry_preserves_days_without_duplicate_traffic"),
    ("test_usage", "test_meter_resumes_writing_after_the_wall_clock_moves_back"),
    ("test_daemon", "test_daemon_preserves_pending_traffic_at_exit"),
    ("test_freepool_diary_window", "test_cli_sums_large_traffic_integers_across_midnight"),
    ("test_freepool_diary_window", "test_window_keeps_traffic_and_time_when_speed_is_incomplete"),
    ("test_freepool_diary_collect", "test_collector_schedules_after_slow_read"),
)


def outcome_counts(cases: dict) -> dict[str, int]:
    counts = Counter(case["outcome"] for case in cases.values())
    return {outcome: counts[outcome] for outcome in ("passed", "failure", "error", "skipped")}


def read_added_list(path: Path) -> set[str]:
    """Read the case identities pinned before collection, preserving parameter strings."""
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("invalid_added_list_size")
    names = set()
    for line in raw.decode("utf-8").splitlines():
        module, _, name = line.partition("::")
        if not module.strip() or not name.strip() or line != line.strip() or line in names:
            raise ValueError("invalid_added_identity")
        names.add(line)
    return names


def check_focus(
    combined: dict, checkout: Path, reports: list[Path], *,
    added_tests: list[str] | None = None, expected_added: int | None = None,
) -> dict:
    """Require each focused case, including its parameters, to pass in both runs."""
    focus = {}
    for path in reports:
        cases = read(path, checkout)
        if focus.keys() & cases.keys():
            raise ValueError("junit_cases_in_multiple_focus_reports")
        focus.update(cases)

    missing = sorted(focus.keys() - combined.keys())
    focus_failed = sorted(key for key, case in focus.items() if case["outcome"] != "passed")
    combined_failed = sorted(
        key for key in focus.keys() & combined.keys() if combined[key]["outcome"] != "passed"
    )
    result = {
        "ok": not (missing or focus_failed or combined_failed),
        "reports": len(reports),
        "cases": len(focus),
        "missing_tests": missing,
        "focus_not_passed": focus_failed,
        "combined_not_passed": combined_failed,
    }
    if expected_added is not None:
        if added_tests is None or expected_added < 0:
            raise ValueError("invalid_added_test_baseline")
        # A newly collected skip is not a transition from a previous pass.
        # Require the reverse inclusion too, using full parameterized identities.
        uncovered = sorted(set(added_tests) - focus.keys())
        result["added"] = {
            "expected": expected_added,
            "actual": len(added_tests),
            "not_in_focus": uncovered,
        }
        result["ok"] = result["ok"] and not uncovered and len(added_tests) == expected_added
    return result


def release_summary(
    reports: Path, checkout: Path, baseline: Path | None = None,
    *, focus_reports: list[Path] | None = None, expected_added: int | None = None,
    added_list: Path | None = None,
) -> dict:
    expected_names = read_added_list(added_list) if added_list is not None else None
    if expected_names is not None and expected_added is None:
        expected_added = len(expected_names)
    if expected_added is not None and (baseline is None or not focus_reports):
        raise ValueError("added_tests_require_baseline_and_focus")
    suites = {}
    individual = {}
    for suite in SUITES:
        cases = read(reports / f"junit-{suite}.xml", checkout)
        if individual.keys() & cases.keys():
            raise ValueError("junit_cases_in_multiple_groups")
        modules = {node.partition("::")[0].rsplit(".", 1)[-1] for node in cases}
        expected = modules.difference(QT_SUITES) if suite == "unit" else {suite}
        if modules != expected:
            raise ValueError("junit_qt_group_mismatch")
        individual.update(cases)
        suites[suite] = outcome_counts(cases)
    combined = read(reports / "junit.xml", checkout)
    if individual != combined:
        raise ValueError("junit_group_and_combined_mismatch")
    total = outcome_counts(combined)
    coverage = read_coverage(reports / "coverage.xml")

    required = {test: Counter() for test in REQUIRED}
    for identity, case in combined.items():
        classname, _, name = identity.partition("::")
        test = (classname.rsplit(".", 1)[-1], name.split("[", 1)[0])
        if test in required:
            required[test][case["outcome"]] += 1
    regressions = {}
    for (module, test), outcomes in required.items():
        regressions[f"{module}::{test}"] = {
            "cases": outcomes.total(),
            "passed": outcomes["passed"],
        }

    result = {
        "ok": not (total["failure"] or total["error"]) and all(
            row["cases"] > 0 and row["passed"] == row["cases"] for row in regressions.values()
        ) and all(suites[suite]["passed"] > 0 for suite in SUITES),
        "suites": suites,
        "total": total,
        "coverage": coverage,
        "required": regressions,
    }
    shortfalls = coverage_shortfalls(coverage)
    if shortfalls:
        result["ok"] = False
        result["coverage_shortfalls"] = shortfalls

    added_tests = None
    if baseline is not None:
        delta = compare(combined, read(baseline, checkout))
        added_tests = delta["added_tests"]
        result["baseline"] = {
            key: delta[key]
            for key in ("baseline_cases", "missing_tests", "added_tests", "new_skips")
        }
        # A growing suite may add cases. Previously accepted cases must still
        # be present and must not become newly skipped.
        result["ok"] = result["ok"] and not (delta["missing_tests"] or delta["new_skips"])
    if focus_reports:
        focus = check_focus(combined, checkout, focus_reports, added_tests=added_tests,
                            expected_added=expected_added)
        if expected_names is not None:
            # Equal counts can conceal a renamed or replaced parameter in both runs.
            actual = set(added_tests)
            focus["added"]["missing"] = sorted(expected_names - actual)
            focus["added"]["unexpected"] = sorted(actual - expected_names)
            focus["ok"] = focus["ok"] and actual == expected_names
        result["focus"] = focus
        result["ok"] = result["ok"] and focus["ok"]
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path)
    parser.add_argument("--baseline", type=Path, help="retained JUnit from the previous run")
    parser.add_argument(
        "--require-passed", type=Path, action="append", metavar="JUNIT",
        help="require each case to pass in this JUnit and the full run (repeatable)",
    )
    parser.add_argument(
        "--require-added-in-focus", type=int, metavar="COUNT",
        help="expect exactly COUNT additions to --baseline, all covered by --require-passed",
    )
    parser.add_argument(
        "--require-added-list", type=Path, metavar="FILE",
        help="require exactly these new cases in both runs, one JUnit classname::name per line",
    )
    args = parser.parse_args()
    try:
        result = release_summary(
            args.reports, Path.cwd(), args.baseline, focus_reports=args.require_passed,
            expected_added=args.require_added_in_focus, added_list=args.require_added_list,
        )
    except (OSError, ValueError, ET.ParseError):
        result = {"ok": False, "error": "invalid_or_inconsistent_release_reports"}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
