"""Compute or check public CI report fields from the two retained Unit and Qt XMLs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

from .acceptance_test_gate import MAX_BYTES, coverage_counts, coverage_shortfalls, parse_junit
from .release_ci_summary import POOL_QT_SUITE, SUITES, outcome_counts


def _read(path: Path) -> bytes:
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("invalid_size")
    return raw


def _manifest(raw: bytes) -> dict[str, str]:
    # Treat filenames as labels only. Never open a path taken from a checksum list.
    entries = {}
    for line in raw.decode("utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        if not match:
            raise ValueError("invalid_manifest")
        digest, name = match.groups()
        name = name.removeprefix("./")
        if not name or name in entries:
            raise ValueError("ambiguous_manifest")
        entries[name] = digest
    return entries


def _inventory(entries: dict[str, str], focus_pins: list[str], *,
               legacy_qt_groups: bool = False) -> dict[str, int]:
    """Compare labels and published focus hashes without disclosing other filenames."""
    focus = {}
    for pin in focus_pins:
        match = re.fullmatch(r"([A-Za-z0-9_-]+)=([0-9a-f]{64})", pin)
        if not match:
            raise ValueError("invalid_focus_pin")
        label, digest = match.groups()
        name = f"{label}.xml"
        if name in focus:
            raise ValueError("duplicate_focus_pin")
        focus[name] = digest

    # run_unit_ci.sh emits one JUnit per suite (including unit), then the two totals.
    groups = {f"unit-qt/junit-{suite}.xml" for suite in SUITES
              if not (legacy_qt_groups and suite == POOL_QT_SUITE)}
    expected = groups | {"unit-qt/junit.xml", "unit-qt/coverage.xml"} | focus.keys()
    return {
        "groups": len(groups),
        "focus": len(focus),
        "expected": len(expected),
        "missing": len(expected - entries.keys()),
        "unexpected": len(entries.keys() - expected),
        "changed": sum(entries[name] != focus[name] for name in focus.keys() & entries.keys()),
    }


def _unique_fields(pairs: list[tuple[str, object]]) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("ambiguous_report")
    return fields


def _utc(value: str) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", value
    ):
        raise ValueError("invalid_utc")
    return datetime.fromisoformat(value)


def check_report(fields: dict, report: dict, qemu_exit: str, cutoff: str | None) -> list[str]:
    """Check the CI run's own interval, even when reviewing a later correction."""
    if not isinstance(report, dict):
        raise ValueError("invalid_report")
    issues = [
        key for key in ("junit_sha256", "coverage_sha256") if report.get(key) != fields[key]
    ]
    start = _utc(report.get("started_at_utc"))
    end = _utc(report.get("finished_at_utc"))
    exit_time = _utc(qemu_exit)
    latest = datetime.now(UTC)
    if cutoff is not None:
        latest = min(latest, _utc(cutoff))
    if not start <= exit_time <= end:
        issues.append("qemu_outside_run")
    if end > latest:
        issues.append("finish_after_cutoff")
    return issues


def evidence(args: argparse.Namespace) -> dict:
    if (args.manifest is None) != (args.manifest_sha256 is None):
        raise ValueError("incomplete_manifest_pin")
    check_inventory = bool(args.focus_sha256) or args.legacy_qt_groups
    if check_inventory and args.manifest is None:
        raise ValueError("missing_manifest")
    if (args.check_report is None) != (args.qemu_exit_utc is None):
        raise ValueError("incomplete_run_interval")
    if args.cutoff_utc is not None and args.check_report is None:
        raise ValueError("missing_report")

    junit = _read(args.reports / "junit.xml")
    coverage_xml = _read(args.reports / "coverage.xml")
    fields: dict = {
        "junit_sha256": hashlib.sha256(junit).hexdigest(),
        "coverage_sha256": hashlib.sha256(coverage_xml).hexdigest(),
    }
    if args.manifest is not None:
        raw = _read(args.manifest)
        if hashlib.sha256(raw).hexdigest() != args.manifest_sha256:
            return {"ok": False, "issues": ["manifest_sha256"]}
        entries = _manifest(raw)
        mismatches = [
            f"manifest_{key}" for key in ("junit", "coverage")
            if entries.get(f"unit-qt/{key}.xml") != fields[f"{key}_sha256"]
        ]
        if mismatches:
            return {"ok": False, "issues": mismatches}
        fields["manifest_entries"] = len(entries)
        if check_inventory:
            inventory = _inventory(
                entries, args.focus_sha256 or [], legacy_qt_groups=args.legacy_qt_groups,
            )
            fields["inventory"] = inventory
            if any(inventory[key] for key in ("missing", "unexpected", "changed")):
                return {**fields, "ok": False, "issues": ["manifest_inventory"]}

    total = outcome_counts(parse_junit(junit, Path.cwd()))
    issues = ["junit_failures"] if total["failure"] or total["error"] else []
    coverage = coverage_counts(ET.fromstring(coverage_xml))
    issues.extend(f"coverage_{metric}" for metric in coverage_shortfalls(coverage))
    if args.check_report is not None:
        report = json.loads(_read(args.check_report), object_pairs_hook=_unique_fields)
        issues.extend(check_report(fields, report, args.qemu_exit_utc, args.cutoff_utc))
    return {
        **fields,
        "total": total,
        "coverage": coverage,
        "ok": not issues,
        "issues": issues,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, help="directory with junit.xml and coverage.xml")
    parser.add_argument("--manifest", type=Path, help="checksum list with unit-qt/ paths")
    parser.add_argument("--manifest-sha256", help="previously published checksum of that list")
    parser.add_argument(
        "--legacy-qt-groups", action="store_true",
        help="check the pinned pre-FreePool inventory even without focus pins",
    )
    parser.add_argument(
        "--focus-sha256", action="append", metavar="LABEL=SHA256",
        help="require exactly the Unit and Qt files plus these focus XML pins (repeatable)",
    )
    parser.add_argument("--check-report", type=Path, help="JSON with both hashes and run times")
    parser.add_argument("--qemu-exit-utc", help="observed QEMU exit, e.g. 2026-12-22T01:18:19Z")
    parser.add_argument("--cutoff-utc", help="optional earlier limit, e.g. report commit time")
    try:
        result = evidence(parser.parse_args(argv))
    except (OSError, ValueError, ET.ParseError, LookupError, RecursionError):
        result = {"ok": False, "issues": ["invalid_ci_evidence"]}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
