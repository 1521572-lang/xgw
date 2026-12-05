#!/usr/bin/env bash
# Preserve both daemon contract attempts for diagnosis on ThinkCentre.
set -euo pipefail
umask 077

if (( $# != 2 || EUID == 0 )); then
    echo 'Usage (unprivileged): bash tests/run_daemon_contracts.sh PYTHON NEW_REPORT_DIR' >&2
    exit 2
fi

# Preserve the venv launcher symlink to retain its pyvenv.cfg.
python=$(cd -- "$(dirname -- "$1")" && pwd -P)/$(basename -- "$1")
[[ -x "$python" ]]
reports=$(realpath -m -- "$2")
mkdir -- "$reports"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

state=$(mktemp -d /tmp/xgwdaemon.XXXXXXXX)
trap 'rm -rf -- "$state"' EXIT
overall=0
for round in 1 2; do
    out="$reports/round-$round"
    run="$state/round-$round"
    mkdir -p -- "$out" "$run/home" "$run/tmp" "$run/runtime"
    pytest_rc=0
    (
        ulimit -f 8192
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$run/home" TMPDIR="$run/tmp" \
            XDG_RUNTIME_DIR="$run/runtime" XGW_ROOT="$run/xgw" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 5s 12m "$python" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q -rfEs --tb=short --basetemp="$run/pytest" --junitxml="$out/junit.xml" \
            tests/test_daemon.py tests/test_daemon_main.py tests/test_ops.py \
            tests/test_cli_commands.py tests/test_watchdog_progress_gate.py tests/test_freepool_stats.py \
            tests/test_desync_jobs.py
    ) >"$out/pytest.log" 2>&1 || pytest_rc=$?
    printf '%s\n' "$pytest_rc" >"$out/exit-code"
    printf 'ROUND=%s PYTEST_RC=%s\n' "$round" "$pytest_rc"

    evidence_rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. "$python" -B -P - \
        "$out/junit.xml" "$pytest_rc" <<'PY' >"$out/summary.json" || evidence_rc=$?
import json
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from docs.helpers.acceptance_test_gate import read

rc = int(sys.argv[2])
try:
    cases = read(Path(sys.argv[1]), Path.cwd())
except (OSError, ValueError, ET.ParseError):
    print(json.dumps({"pytest_rc": rc, "evidence": "missing_or_invalid_junit"}))
    raise SystemExit(2)

counts = Counter(case["outcome"] for case in cases.values())
summary = {"pytest_rc": rc, "counts": dict(counts), "evidence": "junit"}
for identity, case in cases.items():
    if case["outcome"] in ("failure", "error"):
        summary["first_failure"] = {"test": identity.partition("[")[0], **case}
        break
print(json.dumps(summary, sort_keys=True))
if rc == 0 and (counts["failure"] or counts["error"] or not counts["passed"]):
    raise SystemExit(2)
PY
    cat -- "$out/summary.json"
    if (( overall == 0 )); then
        if (( pytest_rc != 0 )); then
            overall=$pytest_rc
        else
            overall=$evidence_rc
        fi
    fi
done
exit "$overall"
