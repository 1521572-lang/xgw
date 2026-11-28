"""Exercise the production sing-box handoff via temporary systemd units on loopback."""

from __future__ import annotations

import argparse
import copy
import grp
import http.server
import json
import os
import secrets
import shutil
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from docs.helpers.freepool_lifecycle import (
    EchoServer,
    ProbeOrigin,
    assert_closed,
    connect_proxy,
    exchange,
    ports,
    routing_config,
    serving,
)
from docs.helpers.singbox_handover_observe import image
from xgw.apply import singbox_generation as generations
from xgw.apply import singbox_process as processes
from xgw.apply.applier import Applier
from xgw.apply.singbox import SingboxCore, SystemdSingboxService
from xgw.config import Config
from xgw.generator.singbox import bridge_outbound
from xgw.net import cmd
from xgw.paths import Paths, atomic_write_json
from xgw.xraycore.api import ApiClient
from xgw.xraycore.service import ProcessXrayService

LOOPBACK = "127.0.0.1"
LAB_PARENT = Path("/opt")
LAB_PREFIX = "xgw-systemd-"
HOST_NETNS = "XGW_SYSTEMD_LAB_HOST_NETNS"


def lab_root(value: str) -> Path:
    root = Path(value)
    if root.parent != LAB_PARENT or not root.name.startswith(LAB_PREFIX):
        raise argparse.ArgumentTypeError("use a new /opt/xgw-systemd-* directory")
    try:
        if LAB_PARENT.resolve(strict=True) != LAB_PARENT:
            raise argparse.ArgumentTypeError("/opt must be outside hidden sandbox paths")
        if os.statvfs(LAB_PARENT).f_flag & os.ST_NOEXEC:
            raise argparse.ArgumentTypeError("/opt is mounted noexec")
    except OSError as exc:
        raise argparse.ArgumentTypeError(f"cannot check /opt: {exc}") from exc
    return root


def lab_network() -> Path:
    namespace = Path(f"/proc/{os.getpid()}/ns/net")
    current = str(namespace.readlink())
    host = os.environ.get(HOST_NETNS)
    if host is None:
        os.execve("/usr/bin/unshare", [
            "/usr/bin/unshare", "--net", "--", sys.executable, "-B", "-P",
            "-m", "docs.helpers.singbox_systemd_handoff", *sys.argv[1:],
        ], {**os.environ, HOST_NETNS: current})
    if not host or host == current:
        raise RuntimeError("the systemd lab requires a distinct network namespace")
    links = json.loads(cmd.run(["ip", "-j", "link", "show"], timeout=5))
    if {link["ifname"] for link in links} != {"lo"}:
        raise RuntimeError("the systemd lab requires a loopback-only network namespace")
    cmd.run(["ip", "link", "set", "dev", "lo", "up"], timeout=5)
    print("SYSTEMD_NETNS=PASS", flush=True)
    return namespace


def prepare_tree(root: Path, binary: Path, unit_template: Path) -> Paths:
    paths = Paths(root)
    root.chmod(0o711)
    paths.singbox_config_dir.mkdir(parents=True)
    paths.singbox_bin.parent.mkdir(parents=True)
    for parent in (root / "etc", paths.etc, root / "opt", paths.opt, paths.singbox_bin.parent):
        parent.chmod(0o711)
    paths.singbox_config_dir.chmod(0o750)
    os.chown(paths.singbox_config_dir, 0, grp.getgrnam(processes.CORE_USER).gr_gid)
    shutil.copyfile(binary, paths.singbox_bin)
    paths.singbox_bin.chmod(0o755)
    paths.systemd_dir.mkdir(parents=True)
    shutil.copyfile(unit_template, paths.systemd_dir / processes.LEGACY)
    paths.run.mkdir(parents=True)
    return paths


def route_to(port: int, probe: int) -> dict:
    return {"rules": [
        {"ip_cidr": [LOOPBACK + "/32"], "port": [port, probe],
         "action": "route", "outbound": "fixture"},
        {"action": "reject"},
    ]}


def verify_policy(core, slot, namespace):
    error = processes.identity(core, slot)
    assert not error, error
    output = cmd.run(["systemctl", "show", processes.unit(slot), "-p", "ProtectSystem",
                      "-p", "ReadOnlyPaths", "-p", "RestrictAddressFamilies",
                      "-p", "PrivateTmp", "-p", "NetworkNamespacePath"], timeout=5)
    properties = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    assert properties.get("PrivateTmp") in {"yes", "true"}, "PrivateTmp is not enabled"
    assert properties.get("NetworkNamespacePath") == str(namespace)
    assert properties.get("ProtectSystem") == "strict"
    assert "/run" in properties.get("ReadOnlyPaths", "").split()
    assert set(properties.get("RestrictAddressFamilies", "").split()) == {
        "AF_UNIX", "AF_NETLINK", "AF_INET", "AF_INET6",
    }


def exercise_drain(core, held, fresh, blue_run, green_run, started, finished):
    paths = core.paths
    old = processes.read(paths)["draining"]
    deadline = old["until"]
    assert old["slot"] == "blue" and processes.DRAIN_SECONDS == 300
    assert started + 300 <= deadline <= finished + 300
    count = 0
    while time.monotonic() < deadline:
        assert processes.generation_run("blue") == blue_run
        assert processes.generation_run("green") == green_run
        assert exchange(held) == b"Ax" and exchange(fresh) == b"Bx"
        count += 1
        time.sleep(max(0, min(12, deadline - time.monotonic())))
    print(f"SYSTEMD_GRACE=PASS samples={count} deadline_s=300", flush=True)

    while True:
        generations.recover(core)
        if processes.read(paths)["draining"] is None:
            break
        assert time.monotonic() < deadline + 12, "systemd did not confirm previous slot stopped"
        time.sleep(0.2)
    assert processes.stopped("blue")
    assert processes.generation_run("green") == green_run
    assert_closed(held)
    assert exchange(fresh) == b"Bx"
    print("SYSTEMD_REAP=PASS old_flow=CLOSED", flush=True)


def restart_status(unit):
    output = cmd.run(["systemctl", "show", unit, "-p", "Restart", "-p", "NRestarts"], timeout=5)
    return dict(line.split("=", 1) for line in output.splitlines() if "=" in line)


def restart_candidate(core, prepared, namespace, *, automatic):
    service = SystemdSingboxService(processes.unit(prepared.slot))
    if automatic:
        # The temporary fixture has a short runtime limit. Only the manager restarts it.
        assert restart_status(service.unit) == {"Restart": "always", "NRestarts": "0"}
        deadline = time.monotonic() + 30
        while True:
            current = processes.generation_run(prepared.slot)
            if current is not None and current != prepared.run:
                break
            assert time.monotonic() < deadline, "systemd did not restart the candidate"
            time.sleep(0.2)
        assert restart_status(service.unit) == {"Restart": "always", "NRestarts": "1"}
        print("SYSTEMD_AUTO_RESTART=PASS", flush=True)
    else:
        service.restart()
    assert core._wait_ready(prepared.config) is None
    current = processes.generation_run(prepared.slot)
    assert current is not None and current != prepared.run
    verify_policy(core, prepared.slot, namespace)


def check_rejected_restart(core, applier, prepared, held, proxy_port, echo_a):
    outcome = generations.finish(core, applier, prepared)
    assert outcome.mode == "rejected" and "сменился после проверки моста" in outcome.detail
    assert json.loads(core.paths.xray_config_file.read_bytes()) == prepared.previous_xray
    deadline = time.monotonic() + 10
    while not generations.available(core):
        generations.recover(core)
        assert time.monotonic() < deadline, "rejected candidate was not cleared"
        time.sleep(0.2)
    assert processes.read(core.paths)["active"] == "blue"
    assert processes.stopped("green") and exchange(held) == b"Ax"
    with connect_proxy(proxy_port, echo_a) as fresh:
        assert exchange(fresh) == b"Ax"
    print("SYSTEMD_RESTART_BEFORE=PASS", flush=True)


def check_active_restart(core, held, proxy_port, echo_b):
    status = processes.summary(core.paths)
    assert status["active"] == "green" and status["identity_ok"] is None
    assert exchange(held) == b"Ax"
    with connect_proxy(proxy_port, echo_b) as replacement:
        assert exchange(replacement) == b"Bx"
    print("SYSTEMD_RESTART_AFTER=PASS", flush=True)


def handoff(paths: Paths, xray_bin: Path, namespace: Path, restart_check: str | None = None):
    names = {slot: f"xgw-lab-{secrets.token_hex(8)}-{slot}.service" for slot in ("blue", "green")}
    print("PRIVATE_UNITS", *names.values(), flush=True)
    run = cmd.run
    automatic = restart_check in {"auto-before", "auto-after"}

    def bounded_run(argv, **kwargs):
        if argv[0] == "systemd-run":
            unit = argv[argv.index("--unit") + 1]
            assert unit in names.values()
            # Bound test services even if the harness is interrupted.
            argv = list(argv)
            restart = next(i for i, value in enumerate(argv) if value.startswith("Restart="))
            if automatic and unit == names["green"]:
                assert argv[restart] == "Restart=always"
                runtime = ["--property=RuntimeMaxSec=18s", "--property=StartLimitIntervalSec=10min",
                           "--property=StartLimitBurst=2"]
            else:
                argv[restart] = "Restart=no"
                runtime = ["--property=RuntimeMaxSec=420s"]
            argv = [*argv[:-5], *runtime, "--property=TimeoutStopSec=6s",
                    "--property=IPAddressDeny=any", "--property=IPAddressAllow=localhost",
                    f"--property=NetworkNamespacePath={namespace}",
                    *argv[-5:]]
        elif argv[0] == "systemctl":
            unit = argv[3] if argv[2] == "--no-block" else argv[2]
            assert argv[1] in {"show", "stop"} and unit in names.values()
        else:
            raise AssertionError("unexpected system command")
        return run(argv, **kwargs)

    with ExitStack() as stack:
        stack.enter_context(patch.object(processes, "unit", names.__getitem__))
        stack.enter_context(patch.object(cmd, "run", bounded_run))
        stack.enter_context(patch.dict(os.environ, {
            "XGW_ROOT": str(paths.root), "XGW_SINGBOX_BIN": str(paths.singbox_bin),
        }))
        # Register cleanup before starting units. systemctl waits for each exact name.
        for name in names.values():
            stack.callback(run, ["systemctl", "stop", name], timeout=20, check=False)
        blue_port, green_port, blue_clash, green_clash, api_port, proxy_port = ports(6)
        echo_a = stack.enter_context(serving(EchoServer(b"A")))
        echo_b = stack.enter_context(serving(EchoServer(b"B")))
        probe = stack.enter_context(serving(http.server.ThreadingHTTPServer(
            (LOOPBACK, 0), ProbeOrigin)))
        cfg = Config()
        cfg.core.port_base = green_port
        cfg.core.api_port = green_clash - 1  # remap reserves the base API port
        cfg.probe.url = f"http://{LOOPBACK}:{probe}/trace"
        password = secrets.token_urlsafe(24)
        old = {
            "log": {"level": "error"},
            "inbounds": [{"tag": "sb-in-aabb1122-d", "type": "mixed", "listen": LOOPBACK,
                          "listen_port": blue_port,
                          "users": [{"username": "xgw-d", "password": password}]}],
            "outbounds": [{"type": "direct", "tag": "fixture"}],
            "route": route_to(echo_a, probe),
            "experimental": {"clash_api": {
                "external_controller": f"{LOOPBACK}:{blue_clash}",
                "secret": secrets.token_urlsafe(24),
            }},
        }
        bridge = bridge_outbound(blue_port, "d", password)
        bridge["tag"] = "proxy-test-aabb1122"
        xray_cfg = routing_config(proxy_port, api_port, bridge["tag"], echo_a)
        xray_cfg["outbounds"][1] = bridge
        atomic_write_json(paths.singbox_config_file, old)
        atomic_write_json(paths.xray_config_file, xray_cfg)
        processes.config_write(paths, "blue", old)
        processes.write(paths, {"active": "blue", "pending": None, "draining": None})
        core = SingboxCore(cfg, paths, SystemdSingboxService(names["blue"]),
                           bin_path=paths.singbox_bin, wait_seconds=8)
        ok, detail = core.validator(old)
        assert ok is True, detail
        processes.start(core, "blue", old)
        assert core._wait_ready(old) is None and core.alive()
        verify_policy(core, "blue", namespace)
        blue_run = processes.generation_run("blue")
        assert blue_run is not None
        print("SYSTEMD_BLUE_POLICY=PASS", flush=True)

        api = ApiClient(xray_bin, server=f"{LOOPBACK}:{api_port}", timeout=4)
        service = ProcessXrayService(xray_bin, paths.xray_config_file)
        stack.callback(service.stop)
        service.start()
        xray = service._proc
        xray_run = image(xray.pid)
        applier = Applier(cfg, paths, api, service, xray_bin=xray_bin)
        with connect_proxy(proxy_port, echo_a) as held:
            assert exchange(held) == b"Ax"
            print("SYSTEMD_BLUE_DATA=PASS", flush=True)
            target = copy.deepcopy(old)
            target["route"] = route_to(echo_b, probe)
            prepared = generations.prepare(core, target, xray_cfg)
            assert prepared.slot == "green" and prepared.run == processes.generation_run("green")
            verify_policy(core, "green", namespace)
            persisted = json.loads(paths.xray_config_file.read_bytes())
            assert processes.xray_ports(persisted) == {blue_port}
            assert exchange(held) == b"Ax"
            print("SYSTEMD_GREEN_POLICY=PASS", flush=True)
            if restart_check in {"before", "auto-before"}:
                restart_candidate(core, prepared, namespace, automatic=automatic)
                check_rejected_restart(core, applier, prepared, held, proxy_port, echo_a)
            else:
                started = time.monotonic()
                outcome = generations.finish(core, applier, prepared)
                finished = time.monotonic()
                assert outcome.mode == "api", outcome.detail
                assert image(xray.pid) == xray_run and core.alive()
                assert processes.read(paths)["active"] == "green"
                persisted = json.loads(paths.xray_config_file.read_bytes())
                assert processes.xray_ports(persisted) == {green_port}
                with connect_proxy(proxy_port, echo_b) as fresh:
                    assert exchange(fresh) == b"Bx" and exchange(held) == b"Ax"
                    print("SYSTEMD_HANDOFF=PASS", flush=True)
                    if restart_check in {"after", "auto-after"}:
                        assert processes.summary(core.paths)["identity_ok"] is True
                        restart_candidate(core, prepared, namespace, automatic=automatic)
                        check_active_restart(core, held, proxy_port, echo_b)
                    else:
                        exercise_drain(core, held, fresh, blue_run, prepared.run, started, finished)
                        assert generations.available(core)
            assert image(xray.pid) == xray_run

    deadline = time.monotonic() + 8
    for name in names.values():
        while True:
            fields = run(["systemctl", "show", name, "-p", "LoadState", "-p", "MainPID"],
                         timeout=5, check=False).splitlines()
            if "LoadState=not-found" in fields and "MainPID=0" in fields:
                break
            assert time.monotonic() < deadline, "temporary unit was not collected"
            time.sleep(0.2)
    print("SYSTEMD_CLEAN=PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=lab_root)
    parser.add_argument("xray", type=Path)
    parser.add_argument("singbox", type=Path)
    parser.add_argument("--restart-check", choices=("before", "after", "auto-before", "auto-after"))
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("systemd lab requires delegated root access")
    namespace = lab_network()
    template = Path(__file__).resolve().parents[2] / "packaging/xgw-singbox.service"
    # mkdir refuses existing paths. Only this invocation's private tree is removed below.
    args.root.mkdir(mode=0o700)
    try:
        paths = prepare_tree(args.root, args.singbox, template)
        print("SYSTEMD_LAYOUT=PASS", flush=True)
        handoff(paths, args.xray.resolve(), namespace, args.restart_check)
    finally:
        shutil.rmtree(args.root)
        print("SYSTEMD_ROOT_CLEAN=PASS", flush=True)


if __name__ == "__main__":
    main()
