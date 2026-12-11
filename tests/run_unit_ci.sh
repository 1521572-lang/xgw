#!/usr/bin/env bash
# Same unprivileged suite for GitHub Actions and the ThinkCentre acceptance sandbox.
set -euo pipefail
umask 077

if (( $# != 2 || EUID == 0 )); then
    echo 'Usage (unprivileged): bash tests/run_unit_ci.sh PYTHON NEW_REPORT_DIR' >&2
    exit 2
fi
# Keep the venv launcher symlink so Python can find its pyvenv.cfg.
python=$(cd -- "$(dirname -- "$1")" && pwd -P)/$(basename -- "$1")
[[ -x "$python" ]]
reports=$(realpath -m -- "$2")
mkdir -- "$reports"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

# systemd may set a long TMPDIR. Linux pathname Unix sockets have a 107-byte limit.
state=$(mktemp -d /tmp/xgwci.XXXXXXXX)
trap 'rm -rf -- "$state"' EXIT
mkdir -- "$state/home" "$state/tmp" "$state/runtime"

ci_python() {
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$state/home" TMPDIR="$state/tmp" \
        XDG_RUNTIME_DIR="$state/runtime" XGW_ROOT="$state/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen COVERAGE_FILE="$state/coverage" \
        "$python" -B -P -u "$@"
}

ci_python - <<'PY'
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
ci_python -m coverage run --branch --source=src/xgw,vpn_ui -m pytest \
    -o addopts= -p no:cacheprovider -v -rfEs --tb=short --durations=10 \
    --basetemp="$state/pytest" --junitxml="$reports/junit.xml" --ignore=tests/stand tests || pytest_rc=$?
coverage_rc=0
ci_python -m coverage xml -o "$reports/coverage.xml" || coverage_rc=$?
report_rc=0
if [[ -s "$reports/junit.xml" && -s "$reports/coverage.xml" ]]; then
    ci_python - "$reports" <<'PY' || report_rc=$?
import sys
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read, read_coverage

reports = Path(sys.argv[1])
cases = read(reports / "junit.xml", Path.cwd())
required_gui = {"test_gui_qt", "test_vpn_ui_map_visibility", "test_vpn_ui_sidebar",
                "test_vpn_ui_window"}
executed_gui = Counter()
for node, case in cases.items():
    module = node.partition("::")[0].rsplit(".", 1)[-1]
    if module in required_gui and case["outcome"] == "passed":
        executed_gui[module] += 1
print("GUI_PASS", dict(sorted(executed_gui.items())))
coverage = read_coverage(reports / "coverage.xml")
for label, metric in (("LINE", "lines"), ("BRANCH", "branches")):
    covered, total = coverage[metric]
    print(f"{label}_COVERAGE={100 * covered / total:.2f}%")
    print(f"{label}_COVERAGE_COUNTS={covered}/{total}")
if missing := required_gui - executed_gui.keys():
    raise SystemExit("GUI suites without passing tests: " + ", ".join(sorted(missing)))
PY
else
    echo 'JUnit or coverage XML is missing' >&2
    report_rc=1
fi
if (( pytest_rc != 0 )); then
    exit "$pytest_rc"
fi
if (( coverage_rc != 0 )); then
    exit "$coverage_rc"
fi
exit "$report_rc"
