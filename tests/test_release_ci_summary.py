"""Verify that the full release comparison enforces the previous test inventory."""

import json
import sys
import xml.etree.ElementTree as ET

import pytest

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
        '<coverage lines-covered="2" lines-valid="3" branches-covered="1" branches-valid="2"/>',
        encoding="utf-8",
    )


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
    if scenario == "without-baseline":
        assert "baseline" not in result
    else:
        assert result["baseline"] == {
            "baseline_cases": len(summary.REQUIRED) + len(summary.QT_SUITES) + 2,
            "missing_tests": ["tests.test_example::test_previous"] if scenario == "missing" else [],
            "new_skips": ["tests.test_example::test_previous"] if scenario == "new-skip" else [],
            "added_tests": ["tests.test_example::test_added"] if scenario == "added" else [],
        }
