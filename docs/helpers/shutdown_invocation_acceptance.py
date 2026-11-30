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
marker = Path(sys.argv[1])
pending = marker.with_name(marker.name + ".pending")
pending.write_text(os.environ["INVOCATION_ID"], encoding="ascii")
pending.replace(marker)
time.sleep(30)
"""


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          timeout=10, check=False)


def _fixture_args(unit: str, args: list[str]) -> list[str]:
    assert args[-1] == "_SYSTEMD_UNIT=xgw.service"
    return [*args[:-1], f"_SYSTEMD_USER_UNIT={unit}"]


def _run_fixture(unit: str, work: Path, total: float) -> str:
    marker = work / f"run-{total}"
    started = _run(
        "systemd-run", "--user", "--quiet", "--collect", f"--unit={unit}",
        "--property=StandardOutput=journal", "--property=StandardError=journal",
        "--property=RuntimeMaxSec=35s",
        sys.executable, "-I", "-B", "-c", EMIT, str(marker), str(total),
    )
    if started.returncode:
        raise RuntimeError(f"systemd-run --user exit {started.returncode}")

    # Let journald attach the unit's live invocation metadata before stopping it.
    began = time.monotonic()
    deadline = began + 12
    invocation = None
    attempts = 0
    saw_diagnostic = False
    while time.monotonic() < deadline:
        if invocation is None and marker.exists():
            invocation = marker.read_text(encoding="ascii")
            if not re.fullmatch("[0-9a-f]{32}", invocation) or invocation == "0" * 32:
                raise RuntimeError("invalid invocation identity")
        if invocation is not None:
            probe = _run(*_fixture_args(unit, logs.shutdown_journal_args(1, invocation_id=invocation)))
            attempts += 1
            if probe.returncode == 0 and len(probe.stdout.splitlines()) == 1:
                break
            if probe.returncode not in (0, 1):
                raise RuntimeError(f"journal query failed before unit stop (exit {probe.returncode})")
            saw_diagnostic |= bool(probe.stderr.strip())
        time.sleep(0.15)
    else:
        if invocation is None:
            raise RuntimeError("temporary unit did not publish its invocation identity")
        detail = " (journal diagnostic present)" if saw_diagnostic else ""
        raise RuntimeError(f"journal record missing for live activation after {attempts} queries{detail}")

    elapsed = time.monotonic() - began
    stopped = _run("systemctl", "--user", "stop", unit)
    if stopped.returncode:
        raise RuntimeError(f"temporary unit stop failed (exit {stopped.returncode})")
    print(f"INVOCATION_READY attempts={attempts} seconds={elapsed:.3f}")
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

    def scoped_args(lines, **kwargs):
        return _fixture_args(unit, journal_args(lines, **kwargs))

    def collect(*flags: str) -> list[float]:
        stdout, stderr = io.StringIO(), io.StringIO()
        # Keep the real argument builder while redirecting its unit match.
        with (patch.object(logs, "shutdown_journal_args", scoped_args),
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
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            _run("systemctl", "--user", "stop", unit)
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            _run("systemctl", "--user", "reset-failed", unit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
