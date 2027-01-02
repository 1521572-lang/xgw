"""Compare private pytest JUnit reports without waiving new or changed failures."""

from __future__ import annotations

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

MAX_BYTES = 16 * 1024 * 1024
COVERAGE_MINIMUMS = {"lines": 85, "branches": 80}
JUNIT_COUNTER_ERRORS = {
    "tests": "junit_unrepresented_case",
    "skipped": "junit_unrepresented_skip",
    "errors": "junit_unrepresented_error",
    "failures": "junit_unrepresented_error",
}


def read(path: Path, checkout: Path) -> dict:
    return read_junit_document(path, checkout)[1]


def read_junit_document(path: Path, checkout: Path) -> tuple[ET.Element, dict]:
    """Return the validated tree and cases from a single bounded read."""
    with path.open("rb") as stream:
        return _parse_junit_document(stream.read(MAX_BYTES + 1), checkout)


def parse_junit(raw: bytes, checkout: Path) -> dict:
    """Validate the same bytes a caller has hashed for a retained report."""
    return _parse_junit_document(raw, checkout)[1]


def _parse_junit_document(raw: bytes, checkout: Path) -> tuple[ET.Element, dict]:
    if len(raw) > MAX_BYTES:
        raise ValueError("junit_size")
    root = ET.fromstring(raw)
    if root.tag not in ("testsuite", "testsuites"):
        raise ValueError("junit_root")
    result = {}
    for case in root.iter("testcase"):
        name, group = case.get("name"), case.get("classname")
        if not name or not group:
            raise ValueError("junit_identity")
        identity = group + "::" + name
        if identity in result:
            raise ValueError("junit_duplicate")
        outcomes = [child for child in case if child.tag in ("failure", "error", "skipped")]
        if len(outcomes) > 1:
            raise ValueError("junit_outcome")
        outcome = outcomes[0].tag if outcomes else "passed"
        signature = None
        if outcome in ("failure", "error"):
            failure = outcomes[0]
            # Only the caller-supplied checkout prefix is normalized. Assertion
            # values, IPs, error codes and other differences remain significant.
            message = failure.get("message")
            if not message:
                raise ValueError("junit_failure_message")
            for prefix in (str(checkout.resolve()), checkout.resolve().as_posix()):
                message = message.replace(prefix, "<CHECKOUT>")
            signature = hashlib.sha256(message.encode()).hexdigest()
        result[identity] = {"outcome": outcome, "signature": signature}
    if not result:
        raise ValueError("junit_empty")
    _check_junit_totals(root, len(result))
    return root, result


def _check_junit_totals(root: ET.Element, case_count: int) -> None:
    """Compare each group's declarations with its own cases, including descendants."""
    suites = [node for node in root.iter() if node.tag in ("testsuite", "testsuites")]
    totals = {}
    # Children precede their parents. Merge actual cases, never the declared subtotals.
    for suite in reversed(suites):
        counts = Counter()
        for case in suite.findall("testcase"):
            counts["tests"] += 1
            if case.find("skipped") is not None:
                counts["skipped"] += 1
            elif case.find("error") is not None:
                counts["errors"] += 1
            elif case.find("failure") is not None:
                counts["failures"] += 1
        # A direct failure still needs its own suite counter, even if a parent has one.
        for metric in ("errors", "failures"):
            if counts[metric] and metric not in suite.attrib:
                raise ValueError("junit_unrepresented_error")
        for child in suite:
            if child in totals:
                counts.update(totals.pop(child))
        for metric, reason in JUNIT_COUNTER_ERRORS.items():
            value = suite.get(metric)
            if value is None:
                continue
            if not (value.isascii() and value.isdecimal()) or int(value) != counts[metric]:
                raise ValueError(reason)
        totals[suite] = counts
    if totals[root]["tests"] != case_count:
        raise ValueError("junit_unrepresented_case")


def read_coverage(path: Path) -> dict[str, tuple[int, int]]:
    # Apply the same raw input limit as the retained CI evidence reader.
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("coverage_size")
    try:
        root = ET.fromstring(raw)
    except LookupError as exc:
        raise ValueError("coverage_encoding") from exc
    return coverage_counts(root)


def coverage_counts(root: ET.Element) -> dict[str, tuple[int, int]]:
    if root.tag != "coverage":
        raise ValueError("coverage_root")
    counts = {}
    for metric in ("lines", "branches"):
        try:
            values = (root.attrib[f"{metric}-covered"], root.attrib[f"{metric}-valid"])
            if not all(value.isascii() and value.isdecimal() for value in values):
                raise ValueError("invalid_decimal_counter")
            covered, total = map(int, values)
        except (KeyError, ValueError) as exc:
            raise ValueError(f"coverage_{metric}_counters") from exc
        if not 0 <= covered <= total or total == 0:
            raise ValueError(f"coverage_{metric}_counters")
        counts[metric] = covered, total
    return counts


def coverage_shortfalls(coverage: dict[str, tuple[int, int]]) -> list[str]:
    """Compare absolute counts from the combined report before rounding for display."""
    return [
        metric for metric, minimum in COVERAGE_MINIMUMS.items()
        if coverage[metric][0] * 100 < coverage[metric][1] * minimum
    ]


def check_coverage_thresholds(coverage: dict[str, tuple[int, int]]) -> None:
    failures = []
    for metric in coverage_shortfalls(coverage):
        covered, total = coverage[metric]
        failures.append(f"{metric} {covered}/{total} below {COVERAGE_MINIMUMS[metric]}%")
    if failures:
        raise ValueError("Coverage threshold failed: " + ", ".join(failures))


def compare(current: dict, baseline: dict) -> dict:
    known, changed, fresh = [], [], []
    for identity, row in current.items():
        if row["outcome"] not in ("failure", "error"):
            continue
        previous = baseline.get(identity)
        if previous is None or previous["outcome"] not in ("failure", "error"):
            fresh.append(identity)
        elif previous != row:
            changed.append(identity)
        else:
            known.append(identity)
    missing = sorted(set(baseline) - set(current))
    added = sorted(set(current) - set(baseline))
    skipped = sorted(k for k in set(current) & set(baseline)
                     if current[k]["outcome"] == "skipped"
                     and baseline[k]["outcome"] != "skipped")
    return {"ok": not (fresh or changed or missing or added or skipped),
            "matching_baseline_failures": sorted(known), "new_failures": sorted(fresh),
            "changed_failures": sorted(changed), "missing_tests": missing,
            "added_tests": added, "new_skips": skipped,
            "current_cases": len(current), "baseline_cases": len(baseline)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--current-source", type=Path, required=True)
    parser.add_argument("--baseline-source", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = compare(read(args.current, args.current_source),
                         read(args.baseline, args.baseline_source))
    except (OSError, ValueError, ET.ParseError):
        result = {"ok": False, "error": "invalid_or_incomplete_junit"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
