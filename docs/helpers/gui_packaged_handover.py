"""Rehearse GUI replacement in both directions using installed Linux archives."""

from __future__ import annotations

import argparse
import os
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

from .gui_dashboard_prefix import stage
from .proton_code_rehearsal import CODE_PATHS, LAUNCHER, fingerprint


def windows(process: subprocess.Popen, env: dict[str, str]) -> list[str]:
    result = subprocess.run(
        ["xdotool", "search", "--onlyvisible", "--pid", str(process.pid)],
        env=env, capture_output=True, text=True, timeout=3,
    )
    if result.returncode not in (0, 1) or result.stderr:
        raise ValueError(f"cannot inspect X11 windows: {result.stderr.strip()}")
    return result.stdout.split()


def wait_window(process: subprocess.Popen, env: dict[str, str]) -> str:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise ValueError(f"GUI {process.pid} exited with {process.returncode} before showing")
        visible = windows(process, env)
        if visible:
            if len(visible) != 1:
                raise ValueError(f"expected one window for GUI {process.pid}, got {visible}")
            return visible[0]
        time.sleep(0.1)
    raise TimeoutError(f"no visible window for GUI {process.pid}")


def stop(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)


def rehearse(previous: Path, candidate: Path, work: Path, builtin: bool) -> None:
    profile = "BUILTIN" if builtin else "PROTON"
    env = {key: os.environ[key] for key in ("PATH", "LANG", "DISPLAY", "XAUTHORITY",
                                           "DBUS_SESSION_BUS_ADDRESS") if key in os.environ}
    for key in ("HOME", "XDG_CONFIG_HOME", "XDG_RUNTIME_DIR", "TMPDIR", "XGW_ROOT"):
        folder = work / key
        folder.mkdir(mode=0o700)
        env[key] = str(folder)
    env.update(XGW_GUI_INSTANCE="xgw-packaged-gui", QT_QPA_PLATFORM="xcb")
    prefix = Path(env["XGW_ROOT"])
    command = [str(prefix / LAUNCHER), "gui"]
    if builtin:
        command.append("--builtin")

    stage(previous, prefix, env)
    original = fingerprint(prefix, CODE_PATHS)
    with (work / "gui.log").open("wb") as log, ExitStack() as children:
        owner = subprocess.Popen(command, cwd=work, env=env, stdout=log, stderr=log)
        children.callback(stop, owner)
        window = wait_window(owner, env)
        for label, source in (("UPGRADE", candidate), ("ROLLBACK", previous)):
            stage(source, prefix, env)
            if owner.poll() is not None or windows(owner, env) != [window]:
                raise ValueError(f"{label}: installing files disturbed the open window")
            incoming = subprocess.Popen(command, cwd=work, env=env, stdout=log, stderr=log)
            children.callback(stop, incoming)
            if owner.wait(timeout=15) != 0:
                raise ValueError(f"{label}: old GUI exited with {owner.returncode}")
            window = wait_window(incoming, env)
            subprocess.run(command, cwd=work, env=env, stdout=log, stderr=log,
                           timeout=10, check=True)
            if incoming.poll() is not None or windows(incoming, env) != [window]:
                raise ValueError(f"{label}: another launch failed to preserve the same window")
            print(f"{profile}_{label}=PASS OLD_PID={owner.pid} "
                  f"NEW_PID={incoming.pid} WINDOW={window}", flush=True)
            owner = incoming
    if fingerprint(prefix, CODE_PATHS) != original:
        raise ValueError("the restored prefix differs from the original installed payload")
    print(f"{profile}_RESTORE=PASS", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="Unpacked, previously accepted release")
    parser.add_argument("candidate", type=Path, help="Unpacked candidate release")
    parser.add_argument("output", type=Path, help="New directory for private prefixes and logs")
    args = parser.parse_args()
    if os.geteuid() == 0 or os.environ.get("XGW_TEST_TRAY_XVFB") != "1":
        parser.error("run as an ordinary user in the disposable Xvfb session")
    previous = args.previous.resolve(strict=True)
    candidate = args.candidate.resolve(strict=True)
    output = args.output.resolve()
    os.umask(0o077)
    output.mkdir()
    for builtin, name in ((True, "builtin"), (False, "proton")):
        work = output / name
        work.mkdir()
        rehearse(previous, candidate, work, builtin)


if __name__ == "__main__":
    main()
