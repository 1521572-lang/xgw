import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from docs.helpers import noble_xray_inventory as inventory
from docs.helpers.noble_platform_inventory import GROUPS as PLATFORM_GROUPS


def _cases(selectors_by_group):
    groups = {}
    for group, selectors in selectors_by_group.items():
        cases = []
        for selector, count in selectors:
            path, _, name = selector.partition("::")
            module = f"tests.{Path(path).stem}"
            if not name:
                cases.extend((module, f"test_case_{index}") for index in range(count))
            elif count == 1:
                cases.append((module, name))
            else:
                cases.extend((module, f"{name}[{index}]") for index in range(count))
        groups[group] = cases
    return groups


def _junit(path, cases):
    root = ET.Element("testsuite", tests=str(len(cases)),
                      skipped=str(sum(outcome == "skipped" for _, _, outcome in cases)),
                      errors="0", failures=str(sum(outcome == "failure" for _, _, outcome in cases)))
    for module, name, outcome in cases:
        case = ET.SubElement(root, "testcase", classname=module, name=name)
        if outcome != "passed":
            ET.SubElement(case, outcome, message="test outcome")
    ET.ElementTree(root).write(path, encoding="utf-8")


@pytest.mark.parametrize("problem", (
    "none", "baseline-missing", "baseline-passed", "current-missing",
    "current-skipped", "current-failed", "unexpected",
))
@pytest.mark.parametrize(("selectors_by_group", "expected_count", "first_group"), (
    (inventory.GROUPS, 43, "API"),
    (PLATFORM_GROUPS, 24, "NFT_WORKER"),
), ids=("xray", "platform"))
def test_native_inventory_requires_each_previous_skip_to_pass(
    tmp_path, problem, selectors_by_group, expected_count, first_group,
):
    groups = _cases(selectors_by_group)
    prior = [(module, name, "skipped") for cases in groups.values() for module, name in cases]
    assert len(prior) == expected_count
    other_groups = PLATFORM_GROUPS if first_group == "API" else inventory.GROUPS
    prior.extend((module, name, "skipped")
                 for cases in _cases(other_groups).values() for module, name in cases)
    prior.append(("tests.test_freepool_cancel",
                  "test_cancelled_download_stops_real_loopback_socket[http-proxy]", "passed"))
    if problem == "baseline-missing":
        prior.pop(0)
    elif problem == "baseline-passed":
        prior[0] = (*prior[0][:2], "passed")
    baseline = tmp_path / "baseline.xml"
    _junit(baseline, prior)

    for group, cases in groups.items():
        current = [(module, name, "passed") for module, name in cases]
        if group == first_group:
            if problem == "current-missing":
                current.pop()
            elif problem in ("current-skipped", "current-failed"):
                current[-1] = (*current[-1][:2], "skipped" if problem == "current-skipped" else "failure")
            elif problem == "unexpected":
                current.append(("tests.test_api_integration", "test_extra", "passed"))
        _junit(tmp_path / f"{group}.xml", current)

    result = inventory.verify_inventory(
        baseline, tmp_path, tmp_path, expected_groups=selectors_by_group,
    )
    assert result["expected"] == expected_count
    assert result["ok"] == (problem == "none")
    assert all(result["groups"][name]["ok"] for name in groups if name != first_group)
    if first_group == "API":
        assert result["groups"]["FREEPOOL"]["expected"] == 1
    else:
        assert result["groups"]["QCOW"]["expected"] == 5
    observed = result["groups"][first_group]
    if problem == "baseline-passed":
        assert len(observed["not_previously_skipped"]) == 1
    elif problem == "current-missing":
        assert len(observed["missing"]) == 1
    elif problem in ("current-skipped", "current-failed"):
        assert len(observed["not_passed"]) == 1
    elif problem in ("baseline-missing", "unexpected"):
        assert len(observed["unexpected"]) == 1
