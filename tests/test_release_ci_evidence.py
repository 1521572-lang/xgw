"""Check retained CI evidence without repeating the original suites."""

import hashlib
import json

import pytest

from docs.helpers import release_ci_evidence as evidence

JUNIT = (
    b'<testsuite tests="2" skipped="1"><testcase classname="a" name="one"/>'
    b'<testcase classname="b" name="two"><skipped/></testcase></testsuite>'
)
COVERAGE = (
    b'<coverage lines-covered="44787" lines-valid="50455" branches-covered="14373"'
    b' branches-valid="17278" line-rate="0.8876" branch-rate="0.8317"/>'
)
START = "2024-12-22T00:02:00Z"
EXIT = "2024-12-22T01:18:19Z"
COMMIT = "2024-12-22T01:21:14Z"
LATE = "2024-12-22T01:23:00Z"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _run(tmp_path, capsys, *args, rc=0):
    assert evidence.main([str(tmp_path), *args]) == rc
    output = capsys.readouterr().out
    assert str(tmp_path) not in output and "private" not in output
    result = json.loads(output)
    assert result["ok"] is (rc == 0)
    return result


@pytest.fixture
def xml_pair(tmp_path):
    (tmp_path / "junit.xml").write_bytes(JUNIT)
    (tmp_path / "coverage.xml").write_bytes(COVERAGE)
    return tmp_path


def test_retained_counters_and_hashes(xml_pair, capsys):
    assert _run(xml_pair, capsys) == {
        "ok": True, "issues": [],
        "junit_sha256": _sha(JUNIT), "coverage_sha256": _sha(COVERAGE),
        "total": {"passed": 1, "skipped": 1, "error": 0, "failure": 0},
        "coverage": {"lines": [44787, 50455], "branches": [14373, 17278]},
    }


@pytest.mark.parametrize(("scenario", "issues"), [
    ("valid", []),
    ("wrong-pin", ["manifest_sha256"]),
    ("no-pin", ["invalid_ci_evidence"]),
    ("no-list", ["invalid_ci_evidence"]),
    ("wrong-directory", ["manifest_coverage"]),
    ("duplicate", ["invalid_ci_evidence"]),
    ("short", ["invalid_ci_evidence"]),
    ("changed-xml", ["manifest_junit"]),
])
def test_manifest_binding(xml_pair, capsys, scenario, issues):
    path = xml_pair / "JUNIT.sha256"
    coverage = f"{_sha(COVERAGE)}  unit-qt/coverage.xml\n"
    text = f"{_sha(JUNIT)} *./unit-qt/junit.xml\n{coverage}{'0' * 64}  private.xml\n"
    if scenario == "wrong-directory":
        text = text.replace("unit-qt/coverage", "other/coverage")
    elif scenario == "duplicate":
        text += coverage.replace("unit-qt", "./unit-qt")
    elif scenario == "short":
        text = text[1:]
    elif scenario == "changed-xml":
        (xml_pair / "junit.xml").write_bytes(JUNIT + b"\n")
    path.write_bytes(text.encode())
    pin = "f" * 64 if scenario == "wrong-pin" else _sha(path.read_bytes())
    args = [] if scenario == "no-list" else ["--manifest", str(path)]
    if scenario != "no-pin":
        args.extend(["--manifest-sha256", pin])
    result = _run(xml_pair, capsys, *args, rc=2 if issues else 0)
    assert result["issues"] == issues
    if not issues:
        assert result["manifest_entries"] == 3


@pytest.mark.parametrize(("scenario", "missing", "extra", "changed"), [
    ("valid", 0, 0, 0),
    ("missing-unit", 1, 0, 0),
    ("extra", 0, 1, 0),
    ("replaced-qt", 1, 1, 0),
    ("missing-focus", 1, 0, 0),
    ("swapped", 0, 0, 2),
    ("different-hash", 0, 0, 1),
])
def test_exact_xml_inventory(xml_pair, capsys, scenario, missing, extra, changed):
    entries = {
        "unit-qt/junit.xml": _sha(JUNIT),
        "unit-qt/coverage.xml": _sha(COVERAGE),
        "ALPHA.xml": "a" * 64,
        "BETA.xml": "b" * 64,
    }
    for group in evidence.SUITES:
        entries[f"unit-qt/junit-{group}.xml"] = _sha(group.encode())
    if scenario == "missing-unit":
        del entries["unit-qt/junit-unit.xml"]
    elif scenario == "extra":
        entries["private.xml"] = "0" * 64
    elif scenario == "replaced-qt":
        entries["private.xml"] = entries.pop("unit-qt/junit-test_gui_qt.xml")
    elif scenario == "missing-focus":
        del entries["BETA.xml"]
    elif scenario == "swapped":
        entries["ALPHA.xml"], entries["BETA.xml"] = entries["BETA.xml"], entries["ALPHA.xml"]
    elif scenario == "different-hash":
        entries["ALPHA.xml"] = "c" * 64

    path = xml_pair / "JUNIT.sha256"
    path.write_bytes("".join(f"{sha}  ./{name}\n" for name, sha in entries.items()).encode())
    args = [
        "--manifest", str(path), "--manifest-sha256", _sha(path.read_bytes()),
        "--focus-sha256", "BETA=" + "b" * 64, "--focus-sha256", "ALPHA=" + "a" * 64,
    ]
    valid = scenario == "valid"
    result = _run(xml_pair, capsys, *args, rc=0 if valid else 2)
    assert result["issues"] == ([] if valid else ["manifest_inventory"])
    assert result["manifest_entries"] == len(entries)
    assert result["inventory"] == {
        "groups": len(evidence.SUITES), "focus": 2, "expected": len(evidence.SUITES) + 4,
        "missing": missing, "unexpected": extra, "changed": changed,
    }


@pytest.mark.parametrize("legacy", [False, True])
def test_pre_freepool_manifest_requires_explicit_legacy_layout(xml_pair, capsys, legacy):
    entries = {
        "unit-qt/junit.xml": _sha(JUNIT),
        "unit-qt/coverage.xml": _sha(COVERAGE),
        "ALPHA.xml": "a" * 64,
    }
    for group in evidence.SUITES:
        if group != "test_gui_pool_replies":
            entries[f"unit-qt/junit-{group}.xml"] = _sha(group.encode())
    path = xml_pair / "JUNIT.sha256"
    path.write_text("".join(f"{sha}  {name}\n" for name, sha in entries.items()))
    mode = ["--legacy-qt-groups"] if legacy else []
    result = _run(xml_pair, capsys, "--manifest", str(path),
                  "--manifest-sha256", _sha(path.read_bytes()),
                  "--focus-sha256", "ALPHA=" + "a" * 64, *mode, rc=0 if legacy else 2)
    assert result["inventory"]["missing"] == int(not legacy)
    assert result["inventory"]["groups"] == len(evidence.SUITES) - int(legacy)


def test_legacy_inventory_requires_manifest(xml_pair, capsys):
    result = _run(xml_pair, capsys, "--legacy-qt-groups", rc=2)
    assert result == {"ok": False, "issues": ["invalid_ci_evidence"]}


@pytest.mark.parametrize(("scenario", "missing", "extra"), [
    ("complete", 0, 0),
    ("missing-unit", 1, 0),
    ("modern", 0, 1),
    ("unpinned-focus", 0, 1),
])
def test_legacy_inventory_without_focus(xml_pair, capsys, scenario, missing, extra):
    entries = {"unit-qt/junit.xml": _sha(JUNIT), "unit-qt/coverage.xml": _sha(COVERAGE)}
    for suite in evidence.SUITES:
        if suite != evidence.POOL_QT_SUITE or scenario == "modern":
            entries[f"unit-qt/junit-{suite}.xml"] = _sha(suite.encode())
    if scenario == "missing-unit":
        del entries["unit-qt/junit-unit.xml"]
    elif scenario == "unpinned-focus":
        entries["private.xml"] = "0" * 64

    path = xml_pair / "JUNIT.sha256"
    path.write_bytes("".join(f"{sha}  {name}\n" for name, sha in entries.items()).encode())
    pin = ["--manifest", str(path), "--manifest-sha256", _sha(path.read_bytes())]
    # A manifest pin alone still binds just the retained pair.
    assert "inventory" not in _run(xml_pair, capsys, *pin)
    valid = scenario == "complete"
    result = _run(xml_pair, capsys, *pin, "--legacy-qt-groups", rc=0 if valid else 2)
    assert result["issues"] == ([] if valid else ["manifest_inventory"])
    assert result["inventory"] == {
        "groups": len(evidence.SUITES) - 1, "focus": 0, "expected": len(evidence.SUITES) + 1,
        "missing": missing, "unexpected": extra, "changed": 0,
    }


@pytest.mark.parametrize("wrong_pin", [False, True])
def test_legacy_inventory_checks_pins_before_group_names(xml_pair, capsys, wrong_pin):
    path = xml_pair / "JUNIT.sha256"
    path.write_bytes((
        f"{'0' * 64}  unit-qt/junit.xml\n{_sha(COVERAGE)}  unit-qt/coverage.xml\n"
    ).encode())
    pin = "f" * 64 if wrong_pin else _sha(path.read_bytes())
    result = _run(xml_pair, capsys, "--manifest", str(path), "--manifest-sha256", pin,
                  "--legacy-qt-groups", rc=2)
    assert result["issues"] == ["manifest_sha256" if wrong_pin else "manifest_junit"]
    assert "inventory" not in result


@pytest.mark.parametrize("scenario", ["no-list", "duplicate", "path", "short", "empty"])
def test_invalid_focus_pin(xml_pair, capsys, scenario):
    args = []
    if scenario != "no-list":
        path = xml_pair / "JUNIT.sha256"
        path.write_bytes((
            f"{_sha(JUNIT)}  unit-qt/junit.xml\n{_sha(COVERAGE)}  unit-qt/coverage.xml\n"
        ).encode())
        args.extend(["--manifest", str(path), "--manifest-sha256", _sha(path.read_bytes())])
    pin = "ALPHA=" + "a" * 64
    if scenario == "duplicate":
        args.extend(["--focus-sha256", pin])
    elif scenario == "path":
        pin = "../private/" + pin
    elif scenario == "short":
        pin = pin[:-1]
    elif scenario == "empty":
        pin = ""
    result = _run(xml_pair, capsys, *args, "--focus-sha256", pin, rc=2)
    assert result["issues"] == ["invalid_ci_evidence"]


@pytest.mark.parametrize(("scenario", "issues"), [
    ("boundary", []),
    ("original", ["coverage_sha256", "finish_after_cutoff"]),
    ("late", ["finish_after_cutoff"]),
    ("future", ["finish_after_cutoff"]),
    ("early", ["qemu_outside_run"]),
    ("reversed", ["qemu_outside_run"]),
    ("no-zone", ["invalid_ci_evidence"]),
    ("no-exit", ["invalid_ci_evidence"]),
    ("stale", ["junit_sha256"]),
    ("duplicate", ["invalid_ci_evidence"]),
])
def test_report_binding(xml_pair, capsys, scenario, issues):
    report = {
        "junit_sha256": _sha(JUNIT), "coverage_sha256": _sha(COVERAGE),
        "started_at_utc": START, "finished_at_utc": COMMIT,
    }
    if scenario == "original":
        report["coverage_sha256"] = _sha(COVERAGE)[:-1]
    if scenario in ("original", "late"):
        report["finished_at_utc"] = LATE
    elif scenario == "future":
        report["finished_at_utc"] = "9999-01-01T00:00:00Z"
    elif scenario == "early":
        report["finished_at_utc"] = START
    elif scenario == "reversed":
        report["started_at_utc"] = LATE
    elif scenario == "no-zone":
        report["started_at_utc"] = START[:-1]
    elif scenario == "stale":
        report["junit_sha256"] = "0" * 64
    path = xml_pair / "report.json"
    raw = json.dumps(report)
    if scenario == "duplicate":
        raw = '{"finished_at_utc":"private",' + raw[1:]
    path.write_text(raw, encoding="utf-8")
    args = ["--check-report", str(path)]
    if scenario != "no-exit":
        args.extend(["--qemu-exit-utc", EXIT])
    if scenario != "future":
        args.extend(["--cutoff-utc", COMMIT])
    assert _run(xml_pair, capsys, *args, rc=2 if issues else 0)["issues"] == issues


def test_low_coverage_keeps_junit_failure_and_hashes(xml_pair, capsys):
    junit = (
        b'<testsuite failures="1"><testcase classname="a" name="one">'
        b'<failure message="x"/></testcase></testsuite>'
    )
    coverage = COVERAGE.replace(b"44787", b"1")
    (xml_pair / "junit.xml").write_bytes(junit)
    (xml_pair / "coverage.xml").write_bytes(coverage)

    result = _run(xml_pair, capsys, rc=2)
    assert result["issues"] == ["junit_failures", "coverage_lines"]
    assert result["junit_sha256"] == _sha(junit)
    assert result["coverage_sha256"] == _sha(coverage)


@pytest.mark.parametrize("scenario", ["missing", "malformed", "bad-count", "failure"])
def test_invalid_or_failed_run_is_not_accepted(xml_pair, capsys, scenario):
    if scenario == "missing":
        (xml_pair / "coverage.xml").unlink()
    elif scenario == "malformed":
        (xml_pair / "junit.xml").write_bytes(b"<private>")
    elif scenario == "bad-count":
        (xml_pair / "coverage.xml").write_bytes(COVERAGE.replace(b"50455", b"0"))
    else:
        (xml_pair / "junit.xml").write_bytes(
            b'<testsuite failures="1"><testcase classname="a" name="private">'
            b'<failure message="private"/></testcase></testsuite>'
        )
    result = _run(xml_pair, capsys, rc=2)
    assert result["issues"] == [
        "junit_failures" if scenario == "failure" else "invalid_ci_evidence"
    ]


def test_junit_totals_reject_hidden_collection_error(xml_pair, capsys):
    junit = b'<testsuites errors="1">' + JUNIT + b'</testsuites>'
    (xml_pair / "junit.xml").write_bytes(junit)
    result = _run(xml_pair, capsys, rc=2)
    assert result == {"ok": False, "issues": ["invalid_ci_evidence"]}
