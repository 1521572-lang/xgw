#!/usr/bin/env bash
# Run the packaged Qt suites in the acceptance adapter's private phase environment.
set -euo pipefail
umask 077
if (( $# != 2 || EUID == 0 )); then
    echo 'Usage (unprivileged): run_archive_gui.sh PYTHON PRIVATE_EVIDENCE' >&2
    exit 2
fi
python=$1
evidence=$2
[[ $python == /* && -x $python && $evidence == /* && -d $evidence ]]
[[ ${TMPDIR:?} == /* && -d $TMPDIR && ${XGW_ROOT:?} == "$(dirname -- "$TMPDIR")/xgw" ]]

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source_tree=$PWD
"$python" -I -B -c 'import pytest; from PyQt6 import QtWidgets, QtTest, QtSvg' || {
    echo 'ARCHIVE_GUI_DEPS=BLOCKED_QT' >&2
    exit 2
}
if ! command -v cc >/dev/null || ! command -v make >/dev/null ||
   ! pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    echo 'ARCHIVE_GUI_DEPS=BLOCKED_TOOLCHAIN' >&2
    exit 2
fi

mkdir "$TMPDIR/unpacked"
/usr/bin/python3 -I -B packaging/build_release.py --output "$TMPDIR/dist"
archives=("$TMPDIR/dist/"*.tar.gz)
if (( ${#archives[@]} != 1 )) || [[ ! -f ${archives[0]} ]]; then
    echo 'ARCHIVE_GUI_ARTIFACT=EXPECTED_ONE_ARCHIVE' >&2
    exit 2
fi
archive=${archives[0]}
(
    cd "$TMPDIR/dist"
    digest_file=$(basename -- "$archive").sha256
    sha256sum -c -- "$digest_file"
)
tar -xzf "$archive" -C "$TMPDIR/unpacked"
cd "$TMPDIR/unpacked/xgw"
[[ ! -e tests ]]
cp -a "$source_tree/tests" tests

ulimit -c 0
# Qt puts relative QLocalServer names under TMPDIR. Keep its socket path short
# even when the queue stages the archive in a deeply nested directory.
qt_tmp=$(mktemp -d -- /tmp/xgw-archive-qt.XXXXXXXX)
trap 'rm -rf -- "$qt_tmp"' EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
TMPDIR="$qt_tmp" QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 "$python" -B -P -X faulthandler -m pytest \
    -o addopts= -p no:cacheprovider -q --tb=short --basetemp="$TMPDIR/pytest" \
    --junitxml="$evidence/junit.xml" tests/test_gui_qt.py tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py

PYTHONPATH="$source_tree" "$python" -B -P - "$evidence/junit.xml" <<'PY'
from collections import Counter
from pathlib import Path
import sys

from docs.helpers.acceptance_test_gate import read

expected = {"test_gui_qt", "test_vpn_ui_sidebar", "test_vpn_ui_window", "test_vpn_ui_map_visibility"}
counts = Counter()
for identity, case in read(Path(sys.argv[1]), Path.cwd()).items():
    name = identity.partition("::")[0].rsplit(".", 1)[-1]
    if case["outcome"] != "passed":
        raise SystemExit(f"ARCHIVE_GUI_INCOMPLETE {name} {case['outcome']}")
    counts[name] += 1
if not expected <= counts.keys():
    raise SystemExit("ARCHIVE_GUI_MISSING_GROUP")
for group, count in sorted(counts.items()):
    print(f"ARCHIVE_GUI_GROUP={group} PASSED={count}")
PY
