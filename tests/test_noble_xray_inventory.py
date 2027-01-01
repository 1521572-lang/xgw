import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from docs.helpers import noble_xray_inventory as inventory
from docs.helpers.noble_final_native_inventory import ALL_GROUPS
from docs.helpers.noble_final_native_inventory import GROUPS as FINAL_GROUPS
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
                      errors="0",
                      failures=str(sum(outcome == "failure" for _, _, outcome in cases)))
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
    (FINAL_GROUPS, 21, "BOOT"),
), ids=("xray", "platform", "final"))
def test_native_inventory_requires_each_previous_skip_to_pass(
    tmp_path, problem, selectors_by_group, expected_count, first_group,
):
    groups = _cases(selectors_by_group)
    prior = [(module, name, "skipped") for cases in groups.values() for module, name in cases]
    assert len(prior) == expected_count
    other_groups = {name: selectors for name, selectors in ALL_GROUPS.items()
                    if name not in selectors_by_group}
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
                outcome = "skipped" if problem == "current-skipped" else "failure"
                current[-1] = (*current[-1][:2], outcome)
            elif problem == "unexpected":
                current.append(("tests.test_api_integration", "test_extra", "passed"))
        _junit(tmp_path / f"{group}.xml", current)

    result = inventory.verify_inventory(
        baseline, tmp_path, tmp_path, expected_groups=selectors_by_group,
        all_groups=ALL_GROUPS if first_group == "BOOT" else None,
    )
    assert result["expected"] == expected_count
    assert result["ok"] == (problem == "none")
    assert all(result["groups"][name]["ok"] for name in groups if name != first_group)
    if first_group == "API":
        assert result["groups"]["FREEPOOL"]["expected"] == 1
    elif first_group == "NFT_WORKER":
        assert result["groups"]["QCOW"]["expected"] == 5
    else:
        assert result["groups"]["SINGBOX"]["expected"] == 9
        assert result["partition"]["ok"] == (problem not in ("baseline-missing", "baseline-passed"))
    observed = result["groups"][first_group]
    if problem == "baseline-passed":
        assert len(observed["not_previously_skipped"]) == 1
    elif problem == "current-missing":
        assert len(observed["missing"]) == 1
    elif problem in ("current-skipped", "current-failed"):
        assert len(observed["not_passed"]) == 1
    elif problem in ("baseline-missing", "unexpected"):
        assert len(observed["unexpected"]) == 1


@pytest.mark.parametrize("problem", ("none", "missing-skip", "passed", "duplicate", "wrong-count"))
def test_native_profiles_partition_all_original_skips(problem):
    previous = {
        f"{module}::{name}": {"outcome": "skipped"}
        for cases in _cases(ALL_GROUPS).values()
        for module, name in cases
    }
    assert len(previous) == 88
    groups = dict(ALL_GROUPS)
    if problem == "missing-skip":
        previous["tests.test_other::test_unclassified"] = {"outcome": "skipped"}
    elif problem == "passed":
        previous[next(iter(previous))]["outcome"] = "passed"
    elif problem == "duplicate":
        groups["DUPLICATE"] = groups["BOOT"]
    elif problem == "wrong-count":
        selector, count = groups["BOOT"][0]
        groups["BOOT"] = ((selector, count + 1),)
    partition = inventory.verify_skip_partition(previous, groups)
    assert partition["ok"] == (problem == "none")
    assert partition["selected"] == 88
    assert bool(partition["missing"]) == (problem == "missing-skip")
    assert bool(partition["not_previously_skipped"]) == (problem == "passed")
    assert bool(partition["duplicates"]) == (problem == "duplicate")
    assert bool(partition["wrong_counts"]) == (problem == "wrong-count")
