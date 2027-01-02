
"""Acceptance must not classify a different assertion as an old failure."""
import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "acceptance_test_gate", Path(__file__).resolve().parents[1] /
    "docs/helpers/acceptance_test_gate.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


def junit(tmp_path, name, message="", *, skipped=False):
    from xml.etree.ElementTree import Element, SubElement, tostring

    root = Element("testsuite", errors="0", failures="1" if message else "0")
    case = SubElement(root, "testcase", classname="tests.test_example", name="case")
    if message:
        SubElement(case, "failure", message=message)
    if skipped:
        SubElement(case, "skipped")
    path = tmp_path / name
    path.write_bytes(tostring(root))
    return path


def test_identical_failure_accepts_only_checkout_prefix_difference(tmp_path):
    a, b = tmp_path / "new", tmp_path / "old"
    new = gate.read(junit(tmp_path, "new.xml", f"assert {a}/config == expected"), a)
    old = gate.read(junit(tmp_path, "old.xml", f"assert {b}/config == expected"), b)
    result = gate.compare(new, old)
    assert result["ok"] and len(result["matching_baseline_failures"]) == 1


@pytest.mark.parametrize("old_message", ["", "assert 1 == 2"])
def test_new_or_changed_failure_blocks(tmp_path, old_message):
    new = gate.read(junit(tmp_path, "new.xml", "assert 3 == 4"), tmp_path)
    old = gate.read(junit(tmp_path, "old.xml", old_message), tmp_path)
    assert not gate.compare(new, old)["ok"]


def test_missing_case_or_new_skip_cannot_waive_a_test(tmp_path):
    old = gate.read(junit(tmp_path, "old.xml"), tmp_path)
    new = gate.read(junit(tmp_path, "new.xml", skipped=True), tmp_path)
    assert not gate.compare(new, old)["ok"]
    assert not gate.compare({}, old)["ok"]


def test_empty_or_ambiguous_junit_is_rejected(tmp_path):
    path = tmp_path / "empty.xml"
    path.write_text("<testsuite/>")
    with pytest.raises(ValueError, match="junit_empty"):
        gate.read(path, tmp_path)
    path.write_text('<testsuite><testcase classname="a" name="b"/>'
                    '<testcase classname="a" name="b"/></testsuite>')
    with pytest.raises(ValueError, match="junit_duplicate"):
        gate.read(path, tmp_path)


@pytest.mark.parametrize(("report", "error"), [
    pytest.param(
        '<testsuite tests="2"><testcase classname="a" name="one"/></testsuite>',
        "junit_unrepresented_case", id="missing-case",
    ),
    pytest.param(
        '<testsuite tests="1" skipped="1"><testcase classname="a" name="one"/></testsuite>',
        "junit_unrepresented_skip", id="missing-skip",
    ),
    pytest.param(
        '<testsuites tests="2"><testsuite tests="2"><testcase classname="a" name="one"/>'
        '</testsuite><testsuite tests="0"><testcase classname="b" name="two"/>'
        '</testsuite></testsuites>',
        "junit_unrepresented_case", id="inconsistent-groups",
    ),
    pytest.param(
        '<testsuites tests="3"><testsuite tests="2" skipped="1"><testcase classname="a" name="one">'
        '<skipped/></testcase><testcase classname="a" name="two"/></testsuite></testsuites>',
        "junit_unrepresented_case", id="inconsistent-total",
    ),
])
def test_incomplete_junit_counters_are_rejected(tmp_path, report, error):
    path = tmp_path / "report.xml"
    path.write_text(report, encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        gate.read(path, tmp_path)


def test_junit_accepts_matching_totals_and_suite_counters(tmp_path):
    path = tmp_path / "report.xml"
    path.write_text(
        '<testsuites tests="2" skipped="1">'
        '<testsuite tests="1" skipped="0"><testcase classname="a" name="one"/></testsuite>'
        '<testsuite tests="1" skipped="1"><testcase classname="b" name="two"><skipped/>'
        '</testcase></testsuite></testsuites>',
        encoding="utf-8",
    )
    assert {node: row["outcome"] for node, row in gate.read(path, tmp_path).items()} == {
        "a::one": "passed",
        "b::two": "skipped",
    }


@pytest.mark.parametrize("xml, error", [
    ("<testsuite/>", "coverage_root"),
    ('<coverage lines-covered="1" lines-valid="2"/>', "coverage_branches_counters"),
    ('<coverage lines-covered="1" lines-valid="2" branches-covered="0" branches-valid="0"/>',
     "coverage_branches_counters"),
    ('<coverage lines-covered="3" lines-valid="2"/>', "coverage_lines_counters"),
])
def test_incomplete_coverage_counters_are_rejected(tmp_path, xml, error):
    path = tmp_path / "coverage.xml"
    path.write_text(xml, encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        gate.read_coverage(path)


def test_coverage_uses_absolute_counts(tmp_path):
    path = tmp_path / "coverage.xml"
    path.write_text(
        '<coverage lines-covered="2" lines-valid="3" branches-covered="0" branches-valid="2"'
        ' line-rate="0.6667" branch-rate="0"/>',
        encoding="utf-8",
    )
    assert gate.read_coverage(path) == {"lines": (2, 3), "branches": (0, 2)}


@pytest.mark.parametrize(("lines", "branches"), [(85, 80), (86, 81)])
def test_coverage_thresholds_accept_both_minima(lines, branches):
    gate.check_coverage_thresholds({"lines": (lines, 100), "branches": (branches, 100)})


@pytest.mark.parametrize(("lines", "branches", "metric"), [
    (84999, 100000, "lines"),
    (100000, 79999, "branches"),
    (84999, 79999, "lines.*branches"),
])
def test_coverage_thresholds_reject_each_shortfall_before_rounding(lines, branches, metric):
    coverage = {"lines": (lines, 100000), "branches": (branches, 100000)}
    with pytest.raises(ValueError, match=metric):
        gate.check_coverage_thresholds(coverage)


@pytest.mark.parametrize("counter", ["errors", "failures"])
def test_junit_totals_reject_unrecorded_root_outcome(tmp_path, counter):
    report = (
        f'<testsuites {counter}="1"><testsuite errors="0" failures="0">'
        '<testcase classname="mod" name="pass"/></testsuite></testsuites>'
    )
    with pytest.raises(ValueError, match="junit_unrepresented_error"):
        gate.parse_junit(report.encode(), tmp_path)


@pytest.mark.parametrize(("counter", "tag"), [("errors", "error"), ("failures", "failure")])
def test_junit_totals_reject_shift_between_siblings(tmp_path, counter, tag):
    report = (
        f'<testsuites {counter}="1"><testsuite {counter}="1">'
        '<testcase classname="mod" name="pass"/></testsuite>'
        f'<testsuite {counter}="0"><testcase classname="mod" name="broken">'
        f'<{tag} message="bad"/></testcase></testsuite></testsuites>'
    )
    with pytest.raises(ValueError, match="junit_unrepresented_error"):
        gate.parse_junit(report.encode(), tmp_path)


def test_junit_totals_accept_nested_faults_once(tmp_path):
    report = (
        b'<testsuites tests="3" errors="1" failures="1" skipped="1">'
        b'<testsuite tests="3" errors="1" failures="1"><testsuite tests="2" errors="1">'
        b'<testcase classname="a" name="one"><error message="setup"/></testcase>'
        b'<testcase classname="a" name="two"><skipped/></testcase></testsuite>'
        b'<testsuite failures="1"><testcase classname="b" name="three">'
        b'<failure message="assert"/></testcase></testsuite></testsuite></testsuites>'
    )
    cases = gate.parse_junit(report, tmp_path)
    assert {node: row["outcome"] for node, row in cases.items()} == {
        "a::one": "error", "a::two": "skipped", "b::three": "failure",
    }


@pytest.mark.parametrize(("attribute", "reason"), [
    ('tests="2"', "junit_unrepresented_case"),
    ('skipped="1"', "junit_unrepresented_skip"),
])
def test_junit_totals_check_nested_containers(tmp_path, attribute, reason):
    report = (
        f'<testsuites tests="1"><testsuites {attribute}><testsuite tests="1">'
        '<testcase classname="mod" name="pass"/></testsuite></testsuites></testsuites>'
    )
    with pytest.raises(ValueError, match=reason):
        gate.parse_junit(report.encode(), tmp_path)


def test_junit_totals_reject_duplicate_skip(tmp_path):
    report = (
        b'<testsuite skipped="1"><testcase classname="mod" name="ambiguous">'
        b'<skipped/><skipped/></testcase></testsuite>'
    )
    with pytest.raises(ValueError, match="junit_outcome"):
        gate.parse_junit(report, tmp_path)


@pytest.mark.parametrize(("counter", "tag"), [("errors", "error"), ("failures", "failure")])
def test_junit_leaf_requires_its_own_fault_counter(tmp_path, counter, tag):
    report = (
        f'<testsuites {counter}="1"><testsuite><testcase classname="a" name="one">'
        f'<{tag} message="failed"/></testcase></testsuite></testsuites>'
    )
    with pytest.raises(ValueError, match="junit_unrepresented_error"):
        gate.parse_junit(report.encode(), tmp_path)


@pytest.mark.parametrize("value", ["-1", "0_0"])
def test_junit_declared_counts_are_unsigned_decimal(tmp_path, value):
    report = f'<testsuite errors="{value}"><testcase classname="a" name="one"/></testsuite>'
    with pytest.raises(ValueError, match="junit_unrepresented_error"):
        gate.parse_junit(report.encode(), tmp_path)
