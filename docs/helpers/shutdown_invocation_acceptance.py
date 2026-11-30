"""Acceptance for shutdown entries from two activations of the same user unit.

Run with the source tree on PYTHONPATH on Ubuntu 24.04 and access to the
test account's systemd user manager and journal. Uses no production units.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from unittest.mock import patch

from xgw import cli, logs


EMIT = """
import json
import os
import sys
import time
from pathlib import Path

total = float(sys.argv[2])
record = {"result": "complete", "total_s": total, "phases_s": {"store": 0.001},
          "failed_phases": [], "private": "internal-fixture-marker"}
print("shutdown=" + json.dumps(record), flush=True)
Path(sys.argv[1]).write_text(os.environ["INVOCATION_ID"], encoding="ascii")
time.sleep(0.2)
"""


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          timeout=10, check=False)


def _run_fixture(unit: str, work: Path, total: float) -> str:
    marker = work / f"run-{total}"
    started = _run(
        "systemd-run", "--user", "--quiet", "--wait", "--collect", f"--unit={unit}",
        "--property=StandardOutput=journal", "--property=StandardError=journal",
        sys.executable, "-I", "-B", "-c", EMIT, str(marker), str(total),
    )
    if started.returncode:
        raise RuntimeError(f"systemd-run --user exit {started.returncode}")
    invocation = marker.read_text(encoding="ascii")
    if (not re.fullmatch("[0-9a-f]{32}", invocation) or invocation == "0" * 32):
        raise RuntimeError("missing invocation identity")
    for _ in range(30):
        state = _run("systemctl", "--user", "show", "--property=LoadState", "--value", unit)
        if state.stdout.strip() == "not-found":
            return invocation
        time.sleep(0.1)
    raise RuntimeError("temporary unit was not unloaded")


def _check(unit: str, work: Path) -> None:
    first = _run_fixture(unit, work, 0.21)
    second = _run_fixture(unit, work, 0.42)
    if first == second:
        raise RuntimeError("two activations reused one identity")
    journal_args = logs.shutdown_journal_args

    def fixture_args(lines, **kwargs):
        args = journal_args(lines, **kwargs)
        assert args[-1] == "_SYSTEMD_UNIT=xgw.service"
        return [*args[:-1], f"_SYSTEMD_USER_UNIT={unit}"]

    for _ in range(20):
        probe = _run(*fixture_args(2))
        if probe.returncode == 0 and len(probe.stdout.splitlines()) == 2:
            break
        time.sleep(0.15)
    else:
        raise RuntimeError("expected two journal records from the temporary unit")

    def collect(*flags: str) -> list[float]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with (patch.object(logs, "shutdown_journal_args", fixture_args),
              contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr)):
            rc = cli.main(["logs", "--shutdown", "--json", "-n", "2", *flags])
        if rc:
            raise RuntimeError(f"fixture CLI exit {rc}")
        assert "internal-fixture-marker" not in stdout.getvalue() + stderr.getvalue()
        payload = json.loads(stdout.getvalue())
        assert payload["skipped"] == 0
        return [row["total_s"] for row in payload["records"]]

    assert collect() == [0.42, 0.21]
    assert collect("--invocation-id", first) == [0.21]
    assert collect("--invocation-id", second.upper()) == [0.42]
    assert collect("--invocation-id", second, "--since", "24 hours ago") == [0.42]
    assert collect("--invocation-id", second, "--since", "tomorrow") == []
    assert collect("--invocation-id", uuid.uuid4().hex) == []
    print("INVOCATION_FIXTURE=PASS TWO_ACTIVATIONS=PASS INTERSECTION=PASS UNKNOWN_ID=PASS")


def main() -> int:
    unit = "xgw-journal-invocation-" + uuid.uuid4().hex + ".service"
    try:
        with tempfile.TemporaryDirectory(prefix="xgw-journal-invocation-") as name:
            _check(unit, Path(name))
    finally:
        _run("systemctl", "--user", "stop", unit)
        _run("systemctl", "--user", "reset-failed", unit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
