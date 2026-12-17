"""Verify interrupted code recovery against a temporary service in an offline VM."""

import argparse
import os
import re
import stat
import subprocess
from pathlib import Path
from unittest.mock import patch

from xgw.config import Config
from xgw.install import Installer
from xgw.net import cmd
from xgw.paths import Paths

from .install_code_reset_vm import snapshot

SYSTEMCTL = "/usr/bin/systemctl"
EXPECTED_UNIT = re.compile(r"xgw-code-recovery-[A-Za-z0-9]{8}\.service")


def systemctl(unit: str, verb: str, *options: str, **kwargs) -> str:
    command = [SYSTEMCTL, "--system", verb, *options, unit]
    if verb in ("start", "stop"):
        command = ["/usr/bin/sudo", "-n", *command]
    return cmd.run(command, **kwargs).strip()


def service_state(unit: str) -> tuple[str, int]:
    output = systemctl(unit, "show", "-p", "ActiveState", "-p", "MainPID")
    values = dict(line.split("=", 1) for line in output.splitlines())
    return values["ActiveState"], int(values["MainPID"])


def rehearse(work: Path, unit: str, *, refuse_rename: bool) -> None:
    work.mkdir(mode=0o700)
    paths = Paths(root=work)
    target = paths.lib_dir / "xgw"
    old = target.with_name("xgw.old")
    daemon = target / "daemon.py"
    previous_code = b"# previous generation\n"
    for path, data in (
        (daemon, previous_code),
        (paths.config_file, b"# fixture settings\n"),
        (paths.launcher, b"#!/usr/bin/false\n"),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    before_files = snapshot(paths)
    target.rename(old)
    target.mkdir()
    daemon.write_bytes(b"# interrupted generation\n")

    operations: list[str] = []
    states_at_restore: list[tuple[str, int]] = []

    def runner(argv, **kwargs):
        if (len(argv) != 3 or argv[0] != "systemctl" or argv[2] != "xgw.service"
                or argv[1] not in ("is-active", "start", "stop")):
            raise RuntimeError(f"Unexpected installer command: {argv}")
        if argv[1] != "is-active":
            operations.append(argv[1])
        return systemctl(unit, argv[1], **kwargs)

    installer = Installer(Config(), paths, runner=runner)
    pending = installer._code_pending()
    record = b'{"package": true, "launcher": true}\n'
    pending.write_bytes(record)
    systemctl(unit, "start")
    initial_state, initial_pid = service_state(unit)
    if initial_state != "active" or initial_pid <= 0:
        raise RuntimeError("The temporary service did not start")

    replace = os.replace
    failed_restore = OSError("fixture: restoration failed before renaming the backup")
    failed_preparation = OSError("fixture: preparation failed after successful restoration")

    def observe_replace(source, destination, *args, **kwargs):
        if source == old and destination == target:
            states_at_restore.append(service_state(unit))
            if refuse_rename:
                raise failed_restore
        return replace(source, destination, *args, **kwargs)

    expected_error = failed_restore if refuse_rename else failed_preparation
    with patch("os.replace", side_effect=observe_replace), patch.object(
        installer, "_install_code", side_effect=failed_preparation,
    ):
        try:
            installer._code(before_switch=installer._pause_daemon)
        except OSError as error:
            if error is not expected_error:
                raise
            installer._resume_paused_daemon()
        else:
            raise RuntimeError("The fixture did not reach the expected error")

    if states_at_restore != [("inactive", 0)]:
        raise RuntimeError(f"Unexpected service state at restore: {states_at_restore}")
    expected_operations = ["stop"] if refuse_rename else ["stop", "start"]
    if operations != expected_operations:
        raise RuntimeError(f"Unexpected service operations: {operations}")
    if refuse_rename:
        if (service_state(unit) != ("inactive", 0) or pending.read_bytes() != record
                or (old / "daemon.py").read_bytes() != previous_code
                or paths.config_file.read_bytes() != b"# fixture settings\n"
                or paths.launcher.read_bytes() != b"#!/usr/bin/false\n"):
            raise RuntimeError("Failed restore did not retain the stopped service and backup")
        print("DEFER=PASS state_at_rename=inactive journal=MATCH backup=MATCH", flush=True)
    else:
        state, pid = service_state(unit)
        if (state != "active" or pid <= 0 or pid == initial_pid or pending.exists()
                or old.exists() or snapshot(paths) != before_files):
            raise RuntimeError("The service did not resume with the exact previous files")
        print("RESUME=PASS state_at_rename=inactive new_pid=yes files=MATCH", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--unit", required=True)
    args = parser.parse_args()
    if (os.geteuid() == 0 or not EXPECTED_UNIT.fullmatch(args.unit)
            or not args.work.is_absolute() or args.work != args.work.resolve()
            or not args.work.is_dir() or stat.S_IMODE(args.work.stat().st_mode) != 0o700
            or args.work.stat().st_uid != os.geteuid()
            or {path.name for path in Path("/sys/class/net").iterdir()} != {"lo"}):
        parser.error("Use an ordinary user in an offline VM with a private work directory")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True)
    unit_file = Path("/run/systemd/system") / args.unit
    if systemctl(args.unit, "show", "-p", "FragmentPath", "--value") != str(unit_file):
        parser.error("The unit must be loaded from the expected runtime path")
    rehearse(args.work / "resume", args.unit, refuse_rename=False)
    rehearse(args.work / "defer", args.unit, refuse_rename=True)


if __name__ == "__main__":
    main()
