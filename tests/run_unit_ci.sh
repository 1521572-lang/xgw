#!/usr/bin/env bash
# Same unprivileged suite for GitHub Actions and the ThinkCentre acceptance sandbox.
set -euo pipefail
umask 077

if (( $# != 2 || EUID == 0 )); then
    echo 'Usage (unprivileged): bash tests/run_unit_ci.sh PYTHON NEW_REPORT_DIR' >&2
    exit 2
fi
qt_timeout=${XGW_CI_QT_TIMEOUT:-8m}
if [[ ! $qt_timeout =~ ^[1-9][0-9]*[smh]$ ]]; then
    echo 'XGW_CI_QT_TIMEOUT must be a positive duration such as 8m' >&2
    exit 2
fi
# Keep the venv launcher symlink so Python can find its pyvenv.cfg.
python=$(cd -- "$(dirname -- "$1")" && pwd -P)/$(basename -- "$1")
[[ -x "$python" ]]
reports=$(realpath -m -- "$2")
mkdir -- "$reports"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

# systemd may set a long TMPDIR. Linux pathname Unix sockets have a 107-byte limit.
state=$(mktemp -d /tmp/xgw.XXXXXXXX)
trap 'rm -rf -- "$state"' EXIT
mkdir -- "$state/home" "$state/tmp" "$state/runtime"

ci_python() {
    local sandbox=$1 coverage_file=$2 limit=$3
    shift 3
    local -a command=("$python" -B -P -u)
    if [[ -n $limit ]]; then
        command=(timeout --kill-after=10s "$limit" "${command[@]}")
    fi
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" TMPDIR="$sandbox/tmp" \
        XDG_RUNTIME_DIR="$sandbox/runtime" XGW_ROOT="$sandbox/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen COVERAGE_FILE="$coverage_file" \
        "${command[@]}" "$@"
}

ci_python "$state" "$state/coverage" '' - <<'PY'
import sqlite3
import sys

import coverage
import pytest
from PyQt6 import QtCore, QtSvg, QtTest, QtWidgets

if sys.version_info[:2] != (3, 12):
    raise SystemExit("Python 3.12 is required for the Ubuntu 24.04 baseline")
print(f"Python {sys.version.split()[0]}, SQLite {sqlite3.sqlite_version}, pytest {pytest.__version__}")
print(f"coverage.py {coverage.__version__}, PyQt {QtCore.PYQT_VERSION_STR}, Qt {QtCore.qVersion()}")
PY

pytest_rc=0
complete=1
junit_inputs=()
coverage_inputs=()

run_suite() {
    local name=$1 limit=$2 rc=0 sandbox="$state/${#junit_inputs[@]}"
    local junit="$reports/junit-$name.xml" data="$state/coverage.$name"
    shift 2
    mkdir -p -- "$sandbox/home" "$sandbox/tmp" "$sandbox/runtime"
    local -a diagnostics=()
    if [[ -n $limit ]]; then
        diagnostics=(-o faulthandler_timeout=90)
    fi
    ci_python "$sandbox" "$data" "$limit" -m coverage run --branch --source=src/xgw,vpn_ui -m pytest \
        -o addopts= -o "junit_suite_name=$name" -p no:cacheprovider -v -rfEs --tb=short --durations=10 \
        "${diagnostics[@]}" --basetemp="$sandbox/pytest" --junitxml="$junit" "$@" || rc=$?
    printf 'CI_SUITE=%s RC=%s\n' "$name" "$rc"
    if (( pytest_rc == 0 || (pytest_rc == 1 && rc > 1) )); then
        pytest_rc=$rc
    fi
    if (( rc > 1 )) || [[ ! -s "$junit" || ! -s "$data" ]]; then
        complete=0
    fi
    junit_inputs+=("$junit")
    coverage_inputs+=("$data")
}

# Each Qt module owns its application lifetime in a clean interpreter.
qt_suite_names=$(ci_python "$state" "$state/coverage" '' -c \
    'from docs.helpers.release_ci_summary import QT_SUITES; print(*QT_SUITES, sep="\n")')
mapfile -t qt_suites <<< "$qt_suite_names"
unit_excludes=(--ignore=tests/stand)
for suite in "${qt_suites[@]}"; do
    unit_excludes+=("--ignore=tests/$suite.py")
done
ulimit -c 0
# Collect the small GUI reports before the longer unit group uses the job's remaining time.
for suite in "${qt_suites[@]}"; do
    run_suite "$suite" "$qt_timeout" "tests/$suite.py"
done
run_suite unit '' "${unit_excludes[@]}" tests

if (( ! complete )); then
    echo 'CI suite incomplete; retaining individual JUnit reports' >&2
    exit "$((pytest_rc == 0 ? 1 : pytest_rc))"
fi

coverage_rc=0
ci_python "$state" "$state/coverage" '' -m coverage combine "${coverage_inputs[@]}" &&
    ci_python "$state" "$state/coverage" '' -m coverage xml -o "$reports/coverage.xml" || coverage_rc=$?
report_rc=0
ci_python "$state" "$state/coverage" '' - "$reports" "${junit_inputs[@]}" <<'PY' || report_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import (
    check_coverage_thresholds, read, read_coverage, read_junit_document,
)
from docs.helpers.release_ci_summary import QT_SUITES, SUITES

reports = Path(sys.argv[1])
checkout = Path.cwd()
combined = ET.Element("testsuites")
# Qt runs first, but the published report uses the same order as the release inventory.
inputs = {reports / f"junit-{name}.xml": name for name in SUITES}
if len(sys.argv[2:]) != len(inputs) or set(map(Path, sys.argv[2:])) != inputs.keys():
    raise SystemExit("Unexpected JUnit input groups")
for path, name in inputs.items():
    # Validate all declared totals before changing any wrapper.
    root, _ = read_junit_document(path, checkout)
    if root.tag == "testsuites" and len(root) == 1 and root[0].tag == "testsuite":
        root = root[0]
    # One top-level suite per input, even for nested or split pytest reports.
    # Preserve child suites, their metadata and any direct cases.
    root.tag = "testsuite"
    root.set("name", name)
    combined.append(root)
junit = reports / "junit.xml"
staged = reports / ".junit.xml.tmp"
try:
    ET.ElementTree(combined).write(staged, encoding="utf-8", xml_declaration=True)
    # The combined file also has a size limit and a single namespace of case IDs.
    cases = read(staged, checkout)
    staged.replace(junit)
finally:
    staged.unlink(missing_ok=True)
executed_gui = Counter()
for node, case in cases.items():
    module = node.partition("::")[0].rsplit(".", 1)[-1]
    if module in QT_SUITES and case["outcome"] == "passed":
        executed_gui[module] += 1
print("GUI_PASS", dict(sorted(executed_gui.items())))
coverage = read_coverage(reports / "coverage.xml")
for label, metric in (("LINE", "lines"), ("BRANCH", "branches")):
    covered, total = coverage[metric]
    print(f"{label}_COVERAGE={100 * covered / total:.2f}%")
    print(f"{label}_COVERAGE_COUNTS={covered}/{total}")
if missing := set(QT_SUITES) - executed_gui.keys():
    raise SystemExit("GUI suites without passing tests: " + ", ".join(sorted(missing)))
try:
    check_coverage_thresholds(coverage)
except ValueError as exc:
    raise SystemExit(str(exc)) from exc
PY
if (( pytest_rc != 0 )); then
    exit "$pytest_rc"
fi
if (( coverage_rc != 0 )); then
    exit "$coverage_rc"
fi
exit "$report_rc"
