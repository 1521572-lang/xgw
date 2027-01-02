"""Verify that the full release comparison enforces the previous test inventory."""

import json
import sys
import xml.etree.ElementTree as ET

import pytest

from docs.helpers import release_ci_evidence as evidence
from docs.helpers import release_ci_summary as summary


def _suite(name, cases):
    root = ET.Element("testsuite", name=name, tests=str(len(cases)), errors="0", failures="0",
                      skipped=str(sum(skipped for _, _, skipped in cases)))
    for module, test, skipped in cases:
        case = ET.SubElement(root, "testcase", classname=f"tests.{module}", name=test)
        if skipped:
            ET.SubElement(case, "skipped")
    return root


def _write_reports(reports, suites):
    reports.mkdir()
    combined = ET.Element("testsuites")
    for name in summary.SUITES:
        suite = _suite(name, suites[name])
        ET.ElementTree(suite).write(reports / f"junit-{name}.xml", encoding="utf-8")
        combined.append(suite)
    ET.ElementTree(combined).write(reports / "junit.xml", encoding="utf-8")
    (reports / "coverage.xml").write_text(
        '<coverage lines-covered="85" lines-valid="100" branches-covered="80" branches-valid="100"/>',
        encoding="utf-8",
    )


@pytest.mark.parametrize(("lines", "branches", "shortfalls"), [
    (85000, 80000, []),
    (84999, 100000, ["lines"]),
    (100000, 79999, ["branches"]),
    (84999, 79999, ["lines", "branches"]),
])
def test_release_reports_share_ci_thresholds(
    tmp_path, monkeypatch, capsys, lines, branches, shortfalls,
):
    suites = {name: [(name, "test_retained", False)] for name in summary.QT_SUITES}
    suites["unit"] = [(module, test, False) for module, test in summary.REQUIRED]
    reports = tmp_path / "current"
    _write_reports(reports, suites)
    # Misleading rates must not mask a one-count shortfall.
    (reports / "coverage.xml").write_text(
        f'<coverage lines-covered="{lines}" lines-valid="100000" line-rate="1" '
        f'branches-covered="{branches}" branches-valid="100000" branch-rate="1"/>',
        encoding="utf-8",
    )
    expected_rc = 2 if shortfalls else 0
    monkeypatch.setattr(sys, "argv", ["release_ci_summary", str(reports)])
    assert summary.main() == expected_rc
    result = json.loads(capsys.readouterr().out)
    assert result["ok"] is (not shortfalls)
    assert result.get("coverage_shortfalls", []) == shortfalls

    assert evidence.main([str(reports)]) == expected_rc
    retained = json.loads(capsys.readouterr().out)
    assert retained["ok"] == result["ok"]
    assert retained["issues"] == [f"coverage_{metric}" for metric in shortfalls]
    assert retained["coverage"] == result["coverage"] == {
        "lines": [lines, 100000], "branches": [branches, 100000],
    }


@pytest.mark.parametrize(("scenario", "expected_rc"), [
    ("unchanged", 0), ("added", 0), ("missing", 2), ("new-skip", 2),
    ("recovered-skip", 0), ("without-baseline", 0),
])
def test_release_summary_enforces_previous_cases(
    tmp_path, monkeypatch, capsys, scenario, expected_rc,
):
    suites = {name: [(name, "test_retained", False)] for name in summary.QT_SUITES}
    old_case = ("test_example", "test_previous", False)
    skipped_case = ("test_example", "test_optional", True)
    new_case = ("test_example", "test_added", False)
    suites["unit"] = [(module, test, False) for module, test in summary.REQUIRED]
    suites["unit"].extend((old_case, skipped_case))
    baseline = tmp_path / "baseline"
    _write_reports(baseline, suites)

    cases = suites["unit"]
    if scenario == "added":
        cases.append(new_case)
    elif scenario in ("missing", "without-baseline"):
        cases.remove(old_case)
    elif scenario == "new-skip":
        cases[cases.index(old_case)] = (*old_case[:2], True)
    elif scenario == "recovered-skip":
        cases[cases.index(skipped_case)] = (*skipped_case[:2], False)
    current = tmp_path / "current"
    _write_reports(current, suites)

    args = ["release_ci_summary", str(current)]
    if scenario != "without-baseline":
        args.extend(("--baseline", str(baseline / "junit.xml")))
    monkeypatch.setattr(sys, "argv", args)
    monkeypatch.chdir(tmp_path)
    rc = summary.main()
    result = json.loads(capsys.readouterr().out)
    assert rc == expected_rc and result["ok"] == (expected_rc == 0)
    assert "focus" not in result
    if scenario == "without-baseline":
        assert "baseline" not in result
    else:
        assert result["baseline"] == {
            "baseline_cases": len(summary.REQUIRED) + len(summary.QT_SUITES) + 2,
            "missing_tests": ["tests.test_example::test_previous"] if scenario == "missing" else [],
            "new_skips": ["tests.test_example::test_previous"] if scenario == "new-skip" else [],
            "added_tests": ["tests.test_example::test_added"] if scenario == "added" else [],
        }


@pytest.mark.parametrize("scenario", [
    "pass", "missing", "other-parameter", "other-module", "skipped-full", "skipped-focus",
    "failed-focus", "duplicate", "empty", "malformed", "missing-baseline-case",
])
def test_focused_cases_must_pass_in_both_runs(tmp_path, monkeypatch, capsys, scenario):
    suites = {name: [(name, "test_retained", False)] for name in summary.QT_SUITES}
    suites["unit"] = [(module, test, False) for module, test in summary.REQUIRED]
    previous = ("test_example", "test_previous", False)
    suites["unit"].append(previous)
    baseline = tmp_path / "baseline"
    _write_reports(baseline, suites)

    unit = ("test_example", "test_check[one]", False)
    gui = ("test_gui_qt", "test_dialog[light]", False)
    suites["unit"].append(unit)
    if scenario == "missing-baseline-case":
        suites["unit"].remove(previous)
    if scenario == "other-parameter":
        suites["test_gui_qt"].append(("test_gui_qt", "test_dialog[dark]", False))
    elif scenario == "other-module":
        suites["test_vpn_ui_window"].append(("test_vpn_ui_window", gui[1], False))
    elif scenario != "missing":
        suites["test_gui_qt"].append((*gui[:2], scenario == "skipped-full"))
    current = tmp_path / "current"
    _write_reports(current, suites)

    first, second = tmp_path / "unit.xml", tmp_path / "qt.xml"
    ET.ElementTree(_suite("unit", [unit])).write(first)
    focused = _suite("gui", [(*gui[:2], scenario == "skipped-focus")])
    if scenario == "failed-focus":
        focused.set("failures", "1")
        ET.SubElement(focused[0], "failure", message="private details")
    elif scenario == "duplicate":
        focused = _suite("unit", [unit])
    elif scenario == "empty":
        focused = _suite("gui", [])
    ET.ElementTree(focused).write(second)
    if scenario == "malformed":
        second.write_text("<testsuite>")

    monkeypatch.setattr(sys, "argv", [
        "release_ci_summary", str(current), "--baseline", str(baseline / "junit.xml"),
        "--require-passed", str(first), "--require-passed", str(second),
    ])
    monkeypatch.chdir(tmp_path)
    assert summary.main() == (0 if scenario == "pass" else 2)
    output = capsys.readouterr().out
    assert "private details" not in output and str(tmp_path) not in output
    result = json.loads(output)
    assert result["ok"] is (scenario == "pass")
    if scenario in ("duplicate", "empty", "malformed"):
        assert result["error"] == "invalid_or_inconsistent_release_reports"
        return
    identity = "tests.test_gui_qt::test_dialog[light]"
    missing = scenario in ("missing", "other-parameter", "other-module")
    assert result["focus"] == {
        "ok": scenario in ("pass", "missing-baseline-case"),
        "reports": 2,
        "cases": 2,
        "missing_tests": [identity] if missing else [],
        "focus_not_passed": [identity] if scenario in ("skipped-focus", "failed-focus") else [],
        "combined_not_passed": [identity] if scenario == "skipped-full" else [],
    }
    assert bool(result["baseline"]["missing_tests"]) is (scenario == "missing-baseline-case")


@pytest.mark.parametrize(("scenario", "expected"), [
    ("complete", 2), ("zero", 0), ("count-low", 1), ("count-high", 3),
    ("omitted", 2), ("new-skip", 2), ("skip-focus", 2), ("skip-full", 2),
    ("missing-both", 2), ("no-baseline", 2), ("no-focus", 2), ("negative", -1),
    ("legacy", None), ("recovered-skip", 2),
])
def test_added_cases_require_focus(tmp_path, monkeypatch, capsys, scenario, expected):
    suites = {name: [(name, "test_retained", False)] for name in summary.QT_SUITES}
    prior = ("test_panel", "test_snapshot[previous]", False)
    first = ("test_panel", "test_snapshot[delete]", False)
    second = ("test_panel", "test_snapshot[wal]", False)
    suites["unit"] = [(module, test, False) for module, test in summary.REQUIRED]
    suites["unit"].append((*prior[:2], scenario == "recovered-skip"))
    baseline, current = tmp_path / "baseline", tmp_path / "current"
    _write_reports(baseline, suites)

    suites["unit"][-1] = prior
    focus = [prior]
    if scenario != "zero":
        suites["unit"].append(first)
        focus.append(first)
    if scenario not in ("zero", "missing-both"):
        skipped = scenario in ("new-skip", "skip-full", "legacy")
        suites["unit"].append((*second[:2], skipped))
    _write_reports(current, suites)

    args = ["release_ci_summary", str(current)]
    if scenario != "no-baseline":
        args.extend(("--baseline", str(baseline / "junit.xml")))
    if scenario != "no-focus":
        path = tmp_path / "focus.xml"
        ET.ElementTree(_suite("first", focus)).write(path)
        args.extend(("--require-passed", str(path)))
        if scenario not in ("zero", "omitted", "new-skip", "legacy", "missing-both"):
            path = tmp_path / "other.xml"
            other = _suite("other", [(*second[:2], scenario == "skip-focus")])
            ET.ElementTree(other).write(path)
            args.extend(("--require-passed", str(path)))
    if expected is not None:
        args.extend(("--require-added-in-focus", str(expected)))
    monkeypatch.setattr(sys, "argv", args)
    monkeypatch.chdir(tmp_path)
    ok = scenario in ("complete", "zero", "legacy", "recovered-skip")
    assert summary.main() == (0 if ok else 2)
    result = json.loads(capsys.readouterr().out)
    assert result["ok"] is ok
    if scenario in ("no-baseline", "no-focus", "negative"):
        assert result["error"] == "invalid_or_inconsistent_release_reports"
        return
    assert result["baseline"]["new_skips"] == []
    details = result["focus"]
    if scenario == "legacy":
        assert "added" not in details
        return
    identity = "tests.test_panel::test_snapshot[wal]"
    assert details["ok"] is ok
    assert details["added"] == {
        "expected": expected,
        "actual": {"zero": 0, "missing-both": 1}.get(scenario, 2),
        "not_in_focus": [identity] if scenario in ("omitted", "new-skip") else [],
    }
    assert details["focus_not_passed"] == ([identity] if scenario == "skip-focus" else [])
    assert details["combined_not_passed"] == ([identity] if scenario == "skip-full" else [])


@pytest.mark.parametrize("scenario", [
    "match", "different-param", "different-module", "duplicate", "empty", "malformed",
    "no-baseline", "no-focus", "skip", "omitted", "wrong-count", "extra",
])
def test_pinned_additions(tmp_path, monkeypatch, capsys, scenario):
    suites = {name: [(name, "test_retained", False)] for name in summary.QT_SUITES}
    suites["unit"] = [(module, test, False) for module, test in summary.REQUIRED]
    baseline, current = tmp_path / "baseline", tmp_path / "current"
    _write_reports(baseline, suites)
    first = ("test_routes", "test_rule[http-in]", False)
    second = ("test_routes", "test_rule[both]", False)
    suites["unit"].extend([first, (*second[:2], scenario == "skip")])
    _write_reports(current, suites)
    focus = [first] if scenario == "omitted" else [first, second]
    report = tmp_path / "focus.xml"
    ET.ElementTree(_suite("focus", focus)).write(report)

    one = "tests.test_routes::test_rule[http-in]"
    two = "tests.test_routes::test_rule[both]"
    expected = {
        "different-param": "tests.test_routes::test_rule[socks-in]",
        "different-module": "tests.test_other::test_rule[both]",
        "duplicate": one,
        "malformed": "test_rule[both]",
    }.get(scenario, two)
    names = [expected, one]
    if scenario == "extra":
        names = [one]
    path = tmp_path / "added.txt"
    path.write_text("" if scenario == "empty" else "\n".join(names) + "\n", encoding="utf-8")
    args = ["release_ci_summary", str(current), "--require-added-list", str(path)]
    if scenario != "no-baseline":
        args.extend(("--baseline", str(baseline / "junit.xml")))
    if scenario != "no-focus":
        args.extend(("--require-passed", str(report)))
    if scenario == "wrong-count":
        args.extend(("--require-added-in-focus", "1"))
    monkeypatch.setattr(sys, "argv", args)
    assert summary.main() == (0 if scenario == "match" else 2)
    result = json.loads(capsys.readouterr().out)
    assert result["ok"] is (scenario == "match")
    if scenario in ("no-baseline", "no-focus", "empty", "malformed", "duplicate"):
        assert result["error"] == "invalid_or_inconsistent_release_reports"
        return
    details = result["focus"]
    replaced = scenario in ("different-param", "different-module")
    assert details["added"] == {
        "actual": 2, "expected": 1 if scenario in ("extra", "wrong-count") else 2,
        "missing": [expected] if replaced else [],
        "unexpected": [two] if replaced or scenario == "extra" else [],
        "not_in_focus": [two] if scenario == "omitted" else [],
    }
    assert details["combined_not_passed"] == ([two] if scenario == "skip" else [])


def test_junit_totals_reject_inconsistent_combined_report(tmp_path, monkeypatch, capsys):
    suites = {name: [(name, "test_retained", False)] for name in summary.QT_SUITES}
    suites["unit"] = [(module, test, False) for module, test in summary.REQUIRED]
    reports = tmp_path / "current"
    _write_reports(reports, suites)
    combined = reports / "junit.xml"
    tree = ET.parse(combined)
    tree.getroot().set("failures", "1")
    tree.write(combined, encoding="utf-8")

    monkeypatch.setattr(sys, "argv", ["release_ci_summary", str(reports)])
    assert summary.main() == 2
    assert json.loads(capsys.readouterr().out) == {
        "ok": False, "error": "invalid_or_inconsistent_release_reports",
    }
