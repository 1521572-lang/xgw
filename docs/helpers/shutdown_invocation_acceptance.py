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
import time
import uuid
from unittest.mock import patch

from xgw import cli, logs


EMIT = """
import json
import sys
import time

total = float(sys.argv[1])
record = {"result": "complete", "total_s": total, "phases_s": {"store": 0.001},
          "failed_phases": [], "private": "internal-fixture-marker"}
print("shutdown=" + json.dumps(record), flush=True)
time.sleep(30)
"""


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          timeout=10, check=False)


def _fixture_args(unit: str, args: list[str]) -> list[str]:
    assert args[-1] == "_SYSTEMD_UNIT=xgw.service"
    return [*args[:-1], f"_SYSTEMD_USER_UNIT={unit}"]


class FixtureFailure(RuntimeError):
    def __init__(self, code: int, reason: str) -> None:
        super().__init__(reason)
        self.code = code


def _journal_probe(unit: str, total: float, invocation: str | None = None) -> bool:
    probe = _run(*_fixture_args(unit, logs.shutdown_journal_args(2, invocation_id=invocation)))
    if probe.returncode not in (0, 1):
        raise FixtureFailure(23, f"journal_query_failed exit={probe.returncode}")
    if probe.returncode == 0:
        for line in probe.stdout.splitlines():
            with contextlib.suppress(ValueError, OSError, OverflowError, RecursionError):
                if logs._shutdown_record(line)["total_s"] == total:
                    return True
    return False


def _run_fixture(unit: str, total: float) -> str:
    started = _run(
        "systemd-run", "--user", "--quiet", "--collect", f"--unit={unit}",
        "--property=Type=exec", "--property=StandardOutput=journal", "--property=StandardError=journal",
        "--property=RuntimeMaxSec=35s",
        sys.executable, "-I", "-B", "-c", EMIT, str(total),
    )
    if started.returncode:
        raise FixtureFailure(21, f"temporary_unit_start_failed exit={started.returncode}")

    # Query the user manager directly. A queue service and its transient unit
    # need not share the same temporary directory or mount namespace.
    began = time.monotonic()
    deadline = began + 12
    invocation = ""
    attempts = 0
    while time.monotonic() < deadline:
        if not invocation:
            state = _run("systemctl", "--user", "show", "--property=InvocationID", "--value", unit)
            value = state.stdout.strip()
            if state.returncode == 0 and re.fullmatch("[0-9a-f]{32}", value) and value != "0" * 32:
                invocation = value
        if invocation:
            attempts += 1
            if _journal_probe(unit, total, invocation):
                break
        time.sleep(0.15)
    else:
        if not invocation:
            raise FixtureFailure(22, "invocation_id_unavailable")
        if _journal_probe(unit, total):
            raise FixtureFailure(25, f"unit_record_present_without_invocation_match attempts={attempts}")
        raise FixtureFailure(24, f"unit_record_missing attempts={attempts}")

    elapsed = time.monotonic() - began
    stopped = _run("systemctl", "--user", "stop", unit)
    if stopped.returncode:
        raise FixtureFailure(26, f"temporary_unit_stop_failed exit={stopped.returncode}")
    print(f"INVOCATION_READY attempts={attempts} seconds={elapsed:.3f}")
    for _ in range(30):
        state = _run("systemctl", "--user", "show", "--property=LoadState", "--value", unit)
        if state.stdout.strip() == "not-found":
            return invocation
        time.sleep(0.1)
    raise FixtureFailure(26, "temporary_unit_not_unloaded")


def _check(unit: str) -> None:
    first = _run_fixture(unit, 0.21)
    second = _run_fixture(unit, 0.42)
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
        _check(unit)
    except FixtureFailure as exc:
        print(f"INVOCATION_FIXTURE=FAIL reason={exc}", file=sys.stderr)
        return exc.code
    except subprocess.TimeoutExpired:
        print("INVOCATION_FIXTURE=FAIL reason=systemd_command_timeout", file=sys.stderr)
        return 27
    finally:
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            _run("systemctl", "--user", "stop", unit)
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            _run("systemctl", "--user", "reset-failed", unit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
