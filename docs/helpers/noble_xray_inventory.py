"""Verify that the isolated native Xray groups cover previously skipped JUnit cases."""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from .acceptance_test_gate import read

GROUPS = {
    "API": (("tests/test_api_integration.py", 24),),
    "APPLY": (("tests/test_apply_live.py", 7),),
    "SYNTAX": (
        ("tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting", 1),
        ("tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux", 1),
        ("tests/test_appapi.py::test_phone_config_passes_live_xray_test", 1),
        ("tests/test_cores.py::test_xray_precheck_with_the_real_binary", 1),
        ("tests/test_xray_restart_sections.py::test_xray_check_accepts_staged_capture_sniffing", 1),
    ),
    "LAYOUT": (
        ("tests/test_xray_outbound_layout.py::test_real_xray_outbound_layout", 2),
        ("tests/test_xray_transition.py::test_real_xray_preflight_in_both_directions", 2),
    ),
    "SHADOW": (("tests/test_shadow.py::test_shadow_xray_answers_a_scan_and_stops", 1),),
    "GRPC": (("tests/test_xray_traffic_rpc.py::test_real_grpc_preserves_counters_and_reopens_after_restart", 1),),
    "FREEPOOL": (("tests/test_freepool_cancel.py::test_cancelled_download_stops_real_loopback_socket[xray]", 1),),
}


def selected_cases(baseline: dict, selector: str) -> set[str]:
    path, _, name = selector.partition("::")
    module = Path(path).stem
    selected = set()
    for identity in baseline:
        classname, _, case = identity.partition("::")
        if classname.rsplit(".", 1)[-1] != module:
            continue
        if not name or case == name or case.startswith(name + "["):
            selected.add(identity)
    return selected


def verify_skip_partition(previous: dict, all_groups: dict) -> dict:
    """Require the combined acceptance groups to cover every original skip once."""
    skipped = {case for case, row in previous.items() if row["outcome"] == "skipped"}
    selected = set()
    duplicates = set()
    wrong_counts = {}
    for selectors in all_groups.values():
        for selector, count in selectors:
            cases = selected_cases(previous, selector)
            if len(cases) != count:
                wrong_counts[selector] = {"expected": count, "found": len(cases)}
            duplicates.update(selected & cases)
            selected.update(cases)
    missing = skipped - selected
    unexpected = selected - skipped
    return {
        "ok": not (missing or unexpected or duplicates or wrong_counts),
        "previously_skipped": len(skipped),
        "selected": len(selected),
        "missing": sorted(missing),
        "not_previously_skipped": sorted(unexpected),
        "duplicates": sorted(duplicates),
        "wrong_counts": wrong_counts,
    }


def verify_inventory(baseline: Path, reports: Path, checkout: Path, *,
                     expected_groups: dict = GROUPS, all_groups: dict | None = None) -> dict:
    previous = read(baseline, checkout)
    groups = {}
    seen = set()
    for group, selectors in expected_groups.items():
        expected = set()
        selection_counts_match = True
        for selector, count in selectors:
            cases = selected_cases(previous, selector)
            selection_counts_match &= len(cases) == count
            expected.update(cases)
        expected_count = sum(count for _, count in selectors)
        observed = read(reports / f"{group}.xml", checkout)
        missing = expected - observed.keys()
        unexpected = observed.keys() - expected
        not_skipped = {case for case in expected if previous[case]["outcome"] != "skipped"}
        not_passed = {case for case, row in observed.items() if row["outcome"] != "passed"}
        duplicates = seen & expected
        seen.update(expected)
        groups[group] = {
            "ok": (selection_counts_match and len(expected) == expected_count
                   and not (missing or unexpected or not_skipped or not_passed or duplicates)),
            "expected": expected_count,
            "previously_skipped": len(expected - not_skipped),
            "passed": len(observed.keys() - not_passed),
            "missing": sorted(missing),
            "unexpected": sorted(unexpected),
            "not_previously_skipped": sorted(not_skipped),
            "not_passed": sorted(not_passed),
            "duplicates": sorted(duplicates),
        }
    result = {"ok": all(row["ok"] for row in groups.values()), "groups": groups,
              "expected": sum(row["expected"] for row in groups.values()),
              "passed": sum(row["passed"] for row in groups.values())}
    if all_groups is not None:
        partition = verify_skip_partition(previous, all_groups)
        result["partition"] = partition
        result["ok"] = result["ok"] and partition["ok"]
    return result


def main(groups: dict = GROUPS, description: str = __doc__, *,
         all_groups: dict | None = None) -> int:
    parser = argparse.ArgumentParser(description=description)
    commands = parser.add_subparsers(dest="action", required=True)
    selectors = commands.add_parser("selectors")
    selectors.add_argument("group", choices=groups)
    verify = commands.add_parser("verify")
    verify.add_argument("--baseline", type=Path, required=True)
    verify.add_argument("--reports", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "selectors":
        print(*(selector for selector, _ in groups[args.group]), sep="\n")
        return 0
    try:
        result = verify_inventory(args.baseline, args.reports, Path.cwd(),
                                  expected_groups=groups, all_groups=all_groups)
    except (OSError, ValueError, ET.ParseError):
        result = {"ok": False, "error": "invalid_or_incomplete_native_reports"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
