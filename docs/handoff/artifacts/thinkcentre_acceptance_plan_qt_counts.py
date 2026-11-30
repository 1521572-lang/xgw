"""Execute a signed ThinkCentre plan after the queue verifies and extracts it."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

RECIPE = "xgw-acceptance-v1"
PYTEST_GROUPS = {
    "journal": ("tests/test_ops.py", "-k", "logs or journal"),
    "watchdog": ("tests/test_watchdog_progress_gate.py",),
}
ARCHIVE_GUI_GROUPS = {b"test_gui_qt", b"test_vpn_ui_sidebar", b"test_vpn_ui_window",
                      b"test_vpn_ui_map_visibility"}
ARCHIVE_GUI_COUNT = re.compile(rb"ARCHIVE_GUI_GROUP=(test_[a-z_]+) PASSED=([1-9][0-9]{0,3})")


def archive_gui_counts(log: Path) -> dict[str, int]:
    # The runner emits these four lines after validating its private JUnit report.
    # Read a bounded tail and leave arbitrary log text and test identities private.
    try:
        with log.open("rb") as stream:
            end = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, end - 4096))
            lines = stream.read(4096).splitlines()
    except OSError:
        return {}
    counts = [match.groups() for line in lines if (match := ARCHIVE_GUI_COUNT.fullmatch(line))]
    if len(counts) != len(ARCHIVE_GUI_GROUPS) or {name for name, _ in counts} != ARCHIVE_GUI_GROUPS:
        return {}
    return {name.decode("ascii"): int(count) for name, count in counts}


def commands(job: dict, python: str) -> list[tuple[str, int, list[str]]]:
    if (type(job.get("schema")) is not int or job["schema"] != 1 or job.get("recipe") != RECIPE
            or job.get("target") != "thinkcentre" or job.get("mode") != "isolated"):
        raise ValueError("unsupported_job")
    plan = job.get("plan")
    if not isinstance(plan, list) or not 1 <= len(plan) <= 8:
        raise ValueError("invalid_plan")
    result = []
    for step in plan:
        if not isinstance(step, dict):
            raise ValueError("invalid_step")
        kind = step.get("type")
        if kind == "pytest" and set(step) == {"type", "group"}:
            group = step["group"]
            if not isinstance(group, str) or group not in PYTEST_GROUPS:
                raise ValueError("unknown_pytest_group")
            argv = [python, "-B", "-P", "-m", "pytest", "-o", "addopts=",
                    "-p", "no:cacheprovider", "-q", "-rfEs", "--tb=short", *PYTEST_GROUPS[group]]
            result.append((f"pytest-{group}", 120, argv))
        elif kind == "journal-invocation" and set(step) == {"type"}:
            argv = [python, "-B", "-P", "docs/helpers/shutdown_invocation_acceptance.py"]
            result.append((kind, 90, argv))
        elif kind == "daemon-contracts" and set(step) == {"type"}:
            result.append((kind, 1565, ["/bin/bash", "tests/run_daemon_contracts.sh", python]))
        elif kind == "archive-gui" and set(step) == {"type"}:
            result.append((kind, 360, ["/bin/bash", "tests/run_archive_gui.sh", python]))
        else:
            raise ValueError("unknown_or_invalid_step")
    budget = job.get("timeout_s")
    if type(budget) is not int or not sum(limit + 5 for _, limit, _ in result) <= budget <= 2100:
        raise ValueError("invalid_timeout_budget")
    return result


def run_plan(steps: list, source: Path, output: Path) -> dict:
    output.mkdir(mode=0o700)
    phases = {}
    with tempfile.TemporaryDirectory(prefix="xgwplan-") as tmp:
        for index, (kind, limit, argv) in enumerate(steps, 1):
            phase = f"{index:02d}-{kind}"
            evidence = output / phase
            evidence.mkdir(mode=0o700)
            state = Path(tmp) / str(index)
            state.mkdir(mode=0o700)
            home, work_tmp, runtime = (state / item for item in ("home", "tmp", "runtime"))
            for directory in (home, work_tmp, runtime):
                directory.mkdir(mode=0o700)
            env = {
                "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "HOME": str(home),
                "TMPDIR": str(work_tmp), "XDG_RUNTIME_DIR": str(runtime),
                "XGW_ROOT": str(state / "xgw"), "PYTHONPATH": ".:src:tests",
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            }
            if kind == "journal-invocation":
                # The runner needs its own user manager for the synthetic unit.
                for key in ("XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS"):
                    if key in os.environ:
                        env[key] = os.environ[key]
            elif kind == "daemon-contracts":
                argv = [*argv, str(evidence / "rounds")]
            elif kind == "archive-gui":
                argv = [*argv, str(evidence)]
            else:
                argv = [
                    *argv, f"--basetemp={state / 'pytest'}", f"--junitxml={evidence / 'junit.xml'}",
                ]
            started = time.monotonic()
            log_path = evidence / "output.log"
            with log_path.open("xb") as log:
                try:
                    proc = subprocess.run(
                        ["/usr/bin/timeout", "--kill-after=5s", f"{limit}s", *argv],
                        cwd=source, env=env, stdin=subprocess.DEVNULL, stdout=log,
                        stderr=subprocess.STDOUT, check=False,
                    )
                    rc = proc.returncode
                except OSError as exc:
                    rc = 126
                    log.write(f"launch error (errno={exc.errno})\n".encode("ascii"))
            phases[phase] = {"rc": rc, "seconds": round(time.monotonic() - started, 3)}
            if kind == "archive-gui" and rc == 0:
                counts = archive_gui_counts(log_path)
                if counts:
                    phases[phase]["passed_by_group"] = counts
    result = {"status": "PASS" if all(row["rc"] == 0 for row in phases.values()) else "FAIL",
              "phases": phases}
    with (output / "summary.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, sort_keys=True)
        stream.write("\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--test-python", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    if os.geteuid() == 0:
        parser.error("run under the unprivileged queue account")
    try:
        with args.job.open("rb") as stream:
            data = stream.read(16385)
        if len(data) > 16384:
            raise ValueError("job_size")
        job = json.loads(data)
        if not isinstance(job, dict):
            raise ValueError("invalid_job")
        steps = commands(job, str(args.test_python.absolute()))
    except (OSError, ValueError) as exc:
        # Do not expose raw paths, argument values or private job contents.
        print(json.dumps({"status": "BLOCKED", "phases": {"PLAN": {"rc": 2}},
                          "reason": str(exc) if type(exc) is ValueError else "unreadable_job"}))
        return 2
    source = args.source.resolve()
    output = args.output.resolve()
    if output.is_relative_to(source):
        parser.error("put the private output outside the extracted source")
    result = run_plan(steps, source, output)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
