#!/usr/bin/env bash
# Deterministic package and Python inventory for a Noble Qt preparation.
set -euo pipefail
export LC_ALL=C
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
[[ "$EUID" != 0 && "$#" -eq 1 && "$1" = /* && -x "$1" ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 && "$(dpkg --print-architecture)" = amd64 ]]

printf 'NOBLE_QT_ENVIRONMENT=1\n'
printf 'KERNEL=%s\n' "$(uname -r)"
dpkg-query -W -f='${db:Status-Status}\t${binary:Package}\t${Version}\n' |
    awk -F '\t' '$1 == "installed" { print "DEB\t" $2 "\t" $3 }' | sort
"$1" -I -B - <<'PY'
import importlib.metadata
import sqlite3
import sys

import coverage
import pytest
from PyQt6 import QtCore, QtSvg, QtTest, QtWidgets

assert sys.version_info[:2] == (3, 12)
print(f"PYTHON={sys.version.split()[0]}")
print(f"SQLITE={sqlite3.sqlite_version}")
print(f"PYTEST={pytest.__version__}")
print(f"COVERAGE={coverage.__version__}")
print(f"PYQT={QtCore.PYQT_VERSION_STR}")
print(f"QT={QtCore.qVersion()}")
packages = sorted((dist.metadata["Name"], dist.version) for dist in importlib.metadata.distributions())
for name, version in packages:
    print(f"PYTHON_PACKAGE\t{name}\t{version}")
PY
