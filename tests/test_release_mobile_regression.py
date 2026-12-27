"""Verify that only a passed retry of the recorded skip can close the comparison."""

import xml.etree.ElementTree as ET

import pytest

from docs.helpers import release_mobile_regression as regression


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("new_skip", "changed_baseline_cases"),
    ("missing", "changed_baseline_cases"),
    ("other_skip", "other_added_case_not_passed"),
    ("retry_skip", "retry_not_passed"),
    ("wrong_retry", "retry_not_passed"),
    ("extra_retry", "retry_not_passed"),
    ("tampered", "unexpected_regression_input"),
])
def test_reconcile(tmp_path, monkeypatch, fault, reason):
    baseline, full, retry = (tmp_path / f"{name}.xml" for name in ("before", "full", "retry"))
    suite = ET.Element("testsuite")
    previous = ET.SubElement(suite, "testcase", classname="tests.test_old", name="test_one")
    ET.ElementTree(suite).write(baseline)
    if fault == "new_skip":
        ET.SubElement(previous, "skipped")
    elif fault == "missing":
        suite.remove(previous)
    module, name = regression.RETRY.split("::")
    skipped = ET.SubElement(suite, "testcase", classname=module, name=name)
    ET.SubElement(skipped, "skipped")
    for i in range(179):
        case = ET.SubElement(suite, "testcase", classname="tests.test_added", name=f"test_{i}")
    if fault == "other_skip":
        ET.SubElement(case, "skipped")
    ET.ElementTree(suite).write(full)
    monkeypatch.setattr(regression, "BASELINE", regression.digest(baseline))
    monkeypatch.setattr(regression, "FULL", regression.digest(full))
    if fault == "tampered":
        full.write_bytes(full.read_bytes() + b"\n")

    suite = ET.Element("testsuite")
    repeated = ET.SubElement(suite, "testcase", classname=module, name=name)
    if fault == "retry_skip":
        ET.SubElement(repeated, "skipped")
    elif fault == "wrong_retry":
        repeated.set("name", "test_other")
    elif fault == "extra_retry":
        ET.SubElement(suite, "testcase", classname=module, name="test_other")
    ET.ElementTree(suite).write(retry)
    if reason:
        with pytest.raises(ValueError, match=reason):
            regression.reconcile(baseline, full, retry)
        return
    result = regression.reconcile(baseline, full, retry)
    assert result["ok"] and result["added_passed"] == 179
    assert result["added_skipped"] == result["retry_passed"] == [regression.RETRY]
    assert result["full_skips"] == 1 and result["retry_sha256"] == regression.digest(retry)
