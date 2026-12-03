"""Run the agreed XGW file upgrade, with verification and rollback."""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from collections.abc import Callable
from functools import partial
from pathlib import Path

from . import install_code_readiness as attestation
from . import install_code_runtime as health

DiskCheck = Callable[[Path, Path, str], None]

ROOT = Path("/")
BACKUPS = Path("/var/backups")
LAUNCHER = Path("/usr/local/bin/xgw")
DAEMON = "xgw.service"
CORES = ("xgw-xray.service", *health.SERVICE.values())
SELECTIVE_TLS_FILES = frozenset(attestation.PACKAGE / name for name in (
    "desync/client.py", "watch/zapret2_control.py", "zapret2.py",
))
ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "C.UTF-8"}
URL = "https://cdn.jsdelivr.net/npm/material-design-icons@3.0.1/iconfont/MaterialIcons-Regular.woff"
CODE_STEP = """
import sys
from pathlib import Path
from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths

installer = Installer(Config(), Paths(Path("/")), source_root=Path(sys.argv[1]))
if sys.argv[2] == "pause":
    installer._code(before_switch=installer._pause_daemon)
else:
    installer._code()
"""


class WindowError(Exception):
    """An operational gate did not pass."""


def run(argv: list[str], *, timeout: float) -> str:
    return subprocess.check_output(argv, env=ENV, text=True, timeout=timeout).strip()


def units() -> dict[str, str]:
    rows = {}
    for name in (DAEMON, *CORES):
        result = subprocess.run(
            ["/usr/bin/systemctl", "show", name, "-p", "LoadState", "-p", "ActiveState",
             "-p", "MainPID", "-p", "ExecMainStartTimestampMonotonic"],
            env=ENV, capture_output=True, text=True, timeout=5, check=False,
        )
        fields = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
        keys = {"LoadState", "ActiveState", "MainPID", "ExecMainStartTimestampMonotonic"}
        if not keys <= fields.keys() or (result.returncode and fields["LoadState"] != "not-found"):
            raise WindowError("SYSTEMD_STATE_UNAVAILABLE")
        rows[name] = result.stdout
    return rows


def https(port: int) -> None:
    response = run(
        ["/usr/bin/curl", "-q", "-fsS", "--noproxy", "", "--proxy", f"http://127.0.0.1:{port}",
         "--proto", "=https", "--max-time", "12", "--max-filesize", "131072", "--output",
         "/dev/null", "--write-out", "%{http_code} %{size_download}", URL],
        timeout=16,
    )
    code, size = response.split()
    if code != "200" or not 0 < int(size) <= 131072:
        raise WindowError("HTTPS_CONTROL_FAILED")
    print(f"HTTPS {code} BYTES {size}", flush=True)


def install(source: Path, *, pause: bool = True) -> None:
    env = {**ENV, "PYTHONPATH": str(source / "src")}
    subprocess.run(
        ["/usr/bin/python3", "-B", "-P", "-c", CODE_STEP, str(source),
         "pause" if pause else "stopped"],
        env=env, stdout=subprocess.DEVNULL, timeout=300, check=True,
    )


def backup(baseline: Path, candidate: Path) -> Path:
    dst = Path(tempfile.mkdtemp(prefix="xgw-live-code-", dir=BACKUPS))
    print(f"PRIVATE_BACKUP={dst}", flush=True)
    with tarfile.open(dst / "installed.tar", "x") as archive:
        for path in (attestation.PACKAGE, Path("opt/xgw/packaging"), attestation.EXAMPLE,
                     LAUNCHER.relative_to(ROOT)):
            archive.add(ROOT / path, arcname=path.as_posix())
    shutil.copytree(baseline, dst / "baseline")
    shutil.copytree(candidate, dst / "candidate")
    return dst


def disk(baseline: Path, candidate: Path, expected: str, *, nfqueue_layout: bool = False,
         selective_tls_layout: bool = False) -> None:
    view = attestation.readiness(baseline, candidate, ROOT)
    if selective_tls_layout:
        paths, changed, code_only = 628, len(SELECTIVE_TLS_FILES), True
        old, new = attestation.manifest(baseline), attestation.manifest(candidate)
        changed_paths = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
        if old.keys() != new.keys() or changed_paths != SELECTIVE_TLS_FILES:
            raise WindowError("INSTALLED_PAYLOAD_MISMATCH")
    elif nfqueue_layout:
        paths, changed, code_only = {"BASELINE": 627, "CANDIDATE": 628}[expected], 36, False
    else:
        paths, changed, code_only = 624, 9, True
    if (view["state"] != expected or view["code_only"] != code_only
            or view["changed"] != changed or view["expected"] != paths
            or any(view[key] for key in ("missing", "extra", "drift"))):
        raise WindowError("INSTALLED_PAYLOAD_MISMATCH")


def entrypoint() -> bytes:
    command = run(["/usr/bin/systemctl", "show", DAEMON, "-p", "ExecStart", "--value"], timeout=5)
    if ("path=/usr/local/bin/xgw ; argv[]=/usr/local/bin/xgw run ;" not in command
            or LAUNCHER.is_symlink() or not os.access(LAUNCHER, os.X_OK)):
        raise WindowError("ENTRYPOINT_CHANGED")
    data = LAUNCHER.read_bytes()
    if b'sys.path.insert(0, "/opt/xgw/lib")' not in data:
        raise WindowError("ENTRYPOINT_CHANGED")
    return data


def start_and_verify(
    before: dict[str, str], settings: dict[str, str], slot: str,
) -> None:
    since = time.time()
    run(["/usr/bin/systemctl", "start", DAEMON], timeout=120)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        try:
            status = json.loads((ROOT / "run/xgw/status.json").read_bytes())
        except FileNotFoundError:
            status = {"updated": 0}
        if status["updated"] >= since:
            try:
                live_slot, port = health.runtime(ROOT, time.time())
            except health.StateError:
                pass
            else:
                break
        time.sleep(2)
    else:
        raise WindowError("NO_FRESH_DAEMON_STATUS")
    after = units()
    if before[DAEMON] == after[DAEMON] or any(before[name] != after[name] for name in CORES):
        raise WindowError("PROCESS_IDENTITY_MISMATCH")
    if live_slot != slot or health.settings(ROOT) != settings:
        raise WindowError("RUNTIME_STATE_DRIFT")
    https(port)
    if units() != after or health.settings(ROOT) != settings:
        raise WindowError("POST_CONTROL_DRIFT")
    print(f"DAEMON_RESTART=PASS CORES=MATCH SETTINGS=MATCH SLOT={live_slot}", flush=True)


def rollback(dst: Path, before: dict[str, str], settings: dict[str, str], slot: str, *,
             verify_disk: DiskCheck | None = None) -> None:
    verify_disk = disk if verify_disk is None else verify_disk
    baseline, candidate = dst / "baseline", dst / "candidate"
    if (ROOT / attestation.PENDING[0]).exists():
        # The current installer can complete recovery of its transaction.
        env = {**ENV, "PYTHONPATH": str(candidate / "src")}
        script = """
from pathlib import Path
from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths, file_lock
paths = Paths(Path("/"))
with file_lock(paths.opt / ".install-code.lock", mode=0o600):
    Installer(Config(), paths)._recover_code_files()
"""
        subprocess.run(["/usr/bin/python3", "-B", "-P", "-c", script], env=env,
                       timeout=100, check=True)
    state = attestation.readiness(baseline, candidate, ROOT)["state"]
    if units() == before and state == "BASELINE":
        verify_disk(baseline, candidate, "BASELINE")
        live_slot, port = health.runtime(ROOT, time.time())
        if live_slot != slot or health.settings(ROOT) != settings:
            raise WindowError("ROLLBACK_RUNTIME_MISMATCH")
        https(port)
        return
    run(["/usr/bin/systemctl", "stop", DAEMON], timeout=120)
    # The archived baseline predates the installer callback.
    install(baseline, pause=False)
    verify_disk(baseline, candidate, "BASELINE")
    start_and_verify(before, settings, slot)


def apply(baseline: Path, candidate: Path, *, verify_disk: DiskCheck | None = None) -> None:
    verify_disk = disk if verify_disk is None else verify_disk
    verify_disk(baseline, candidate, "BASELINE")
    launcher = entrypoint()
    before = units()
    settings = health.settings(ROOT)
    slot, port = health.runtime(ROOT, time.time())
    print(f"BEFORE_SLOT={slot}", flush=True)
    https(port)
    dst = backup(baseline, candidate)
    baseline, candidate = dst / "baseline", dst / "candidate"
    verify_disk(baseline, candidate, "BASELINE")
    if units() != before or health.settings(ROOT) != settings:
        raise WindowError("PRE_UPDATE_DRIFT")
    try:
        install(candidate)
        verify_disk(baseline, candidate, "CANDIDATE")
        start_and_verify(before, settings, slot)
        leases = json.loads(run(
            [str(LAUNCHER), "pool", "sources", "--leases", "--json"], timeout=15,
        ))["sources"]
        if not isinstance(leases, list) or any(
            not isinstance(row, dict) or "leases" not in row for row in leases
        ):
            raise WindowError("INSTALLED_LEASES_UNAVAILABLE")
        print("INSTALLED_LEASES=PASS", flush=True)
    except (OSError, KeyError, ValueError, subprocess.SubprocessError, WindowError) as exc:
        reason = type(exc).__name__
        if isinstance(exc, (WindowError, health.StateError)):
            reason = str(exc)
        print(f"APPLY=FAILED REASON={reason}", flush=True)
        try:
            rollback(dst, before, settings, slot, verify_disk=verify_disk)
            if entrypoint() != launcher:
                raise WindowError("ROLLBACK_LAUNCHER_MISMATCH") from exc
        except (OSError, KeyError, ValueError, subprocess.SubprocessError, WindowError):
            print("ROLLBACK=FAILED", flush=True)
            raise
        print("ROLLBACK=PASS", flush=True)
        raise WindowError("CANDIDATE_REJECTED") from exc
    print("APPLY=PASS", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    layouts = parser.add_mutually_exclusive_group()
    layouts.add_argument("--nfqueue-layout", action="store_true",
                         help="use the accepted NFQUEUE window layout (627 → 628 paths)")
    layouts.add_argument("--selective-tls-layout", action="store_true",
                         help="validate the three-file Selective TLS update (628 paths)")
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("local maintenance window requires root")
    try:
        with Path("/run/xgw-live-code.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            verify_disk = disk
            if args.nfqueue_layout:
                verify_disk = partial(disk, nfqueue_layout=True)
            elif args.selective_tls_layout:
                verify_disk = partial(disk, selective_tls_layout=True)
            apply(args.baseline.resolve(strict=True), args.candidate.resolve(strict=True),
                  verify_disk=verify_disk)
    except WindowError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, KeyError, ValueError, subprocess.SubprocessError):
        print("UPDATE_OR_ROLLBACK_CHECK_FAILED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
