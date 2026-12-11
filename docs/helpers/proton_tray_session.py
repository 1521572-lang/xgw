"""Run the installed XGW tray and GUI inside a private X11 acceptance session."""

import argparse
import os
import re
import shlex
import signal
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path


LAUNCHER = "/usr/local/bin/xgw"


def stop(process):
    process.terminate()
    try:
        process.wait(timeout=4)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=4)


def start(stack, work, name, args, env):
    with (work / f"{name}.log").open("xb") as log:
        process = subprocess.Popen(
            args, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    stack.callback(stop, process)
    return process


def check_session(work, host_display, host_bus):
    display = os.environ.get("DISPLAY", "")
    bus = os.environ.get("DBUS_SESSION_BUS_ADDRESS", "")
    if (os.geteuid() == 0 or not re.fullmatch(r":[0-9]+(?:\.[0-9]+)?", display)
            or display.partition(".")[0] == host_display.partition(".")[0]
            or not bus or bus == host_bus or not os.environ.get("XAUTHORITY")):
        raise ValueError("requires a separate Xvfb display and D-Bus session")
    if work.is_symlink() or work.stat().st_uid != os.getuid() or work.stat().st_mode & 0o077:
        raise ValueError("requires a private work directory")


def environment(work):
    env = os.environ.copy()
    env.pop("WAYLAND_DISPLAY", None)
    env.pop("SESSION_MANAGER", None)
    env.update(QT_QPA_PLATFORM="xcb", XDG_SESSION_TYPE="x11", XDG_CURRENT_DESKTOP="KDE")
    for name in ("config", "cache", "data", "state", "runtime", "home"):
        (work / name).mkdir(mode=0o700)
        if name != "home":
            suffix = "DIR" if name == "runtime" else "HOME"
            env[f"XDG_{name.upper()}_{suffix}"] = str(work / name)
    env["XGW_GUI_INSTANCE"] = f"xgw-proton-tray-{work.name}"
    env["XGW_GUI_SESSION"] = str(work / "config" / "qt-session.json")
    return env


def interrupt(_signum, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--host-display", required=True)
    parser.add_argument("--host-bus", required=True)
    args = parser.parse_args()
    work = args.work.absolute()
    os.umask(0o077)
    try:
        check_session(work, args.host_display, args.host_bus)
        env = environment(work)
        # KWin and Plasma use a test home. XGW reads the existing user's tray settings.
        desktop_env = {**env, "HOME": str(work / "home")}
        signal.signal(signal.SIGTERM, interrupt)
        with ExitStack() as stack:
            processes = {
                "wm": start(stack, work, "wm", ["kwin_x11"], desktop_env),
                "panel": start(stack, work, "panel", ["plasmashell"], desktop_env),
                "gui": start(stack, work, "gui", [LAUNCHER, "gui"], env),
                "tray": start(stack, work, "tray", [LAUNCHER, "tray", "--run"], env),
            }
            with (work / "x11.env").open("x", encoding="utf-8") as handle:
                for key in ("DISPLAY", "XAUTHORITY"):
                    handle.write(f"export {key}={shlex.quote(env[key])}\n")
            print(f"SESSION_STARTED GUI_PID={processes['gui'].pid}", flush=True)
            while True:
                for name, process in processes.items():
                    if process.poll() is not None:
                        print(f"SESSION_ENDED PROCESS={name} STATUS={process.returncode}", flush=True)
                        return 1
                time.sleep(0.5)
    except KeyboardInterrupt:
        print("SESSION_STOPPED", flush=True)
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"SESSION_ERROR {exc}", flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
