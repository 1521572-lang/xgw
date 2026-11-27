"""Check a generation handoff with real local Xray and sing-box processes."""

import argparse
import http.server
import json
import socket
from contextlib import ExitStack
from pathlib import Path

import pytest

from docs.helpers.freepool_lifecycle import (
    EchoServer,
    ProbeOrigin,
    connect_proxy,
    exchange,
    serving,
    xray_running,
)
from docs.helpers.singbox_handover_observe import bridge_sockets, image
from test_singbox_generations import gateway
from xgw.apply import singbox_generation as generations
from xgw.apply import singbox_process as processes
from xgw.paths import atomic_write_json, file_lock
from xgw.xraycore.api import ApiClient
from xgw.xraycore.service import ProcessXrayService

LOOPBACK = "127.0.0.1"


def ports(count):
    with ExitStack() as stack:
        sockets = [stack.enter_context(socket.socket()) for _ in range(count)]
        for listener in sockets:
            listener.bind((LOOPBACK, 0))
        return [listener.getsockname()[1] for listener in sockets]


def sockets(service, port):
    pid = service._proc.pid
    return bridge_sockets((pid, image(pid)), port)


def handoff(root, xray_binary, singbox_binary):
    real_run = processes.generation_run
    real_bridge_check = generations.bridge_check
    old_port, next_port, proxy_port, api_port = ports(4)
    with ExitStack() as stack:
        patch = stack.enter_context(pytest.MonkeyPatch.context())
        w = gateway.__wrapped__(root, patch)
        echo_port = stack.enter_context(serving(EchoServer(b"T")))
        http_port = stack.enter_context(serving(http.server.ThreadingHTTPServer(
            (LOOPBACK, 0), ProbeOrigin)))
        w.core.cfg.probe.url = f"http://{LOOPBACK}:{http_port}/trace"
        w.core.cfg.core.port_base = next_port
        w.old["inbounds"][0]["listen_port"] = old_port
        old_bridge = w.xray["outbounds"][0]
        old_bridge["settings"]["servers"][0]["port"] = old_port
        xray_config = {
            "log": {"loglevel": "warning"},
            "api": {"tag": "api", "listen": f"{LOOPBACK}:{api_port}",
                    "services": ["HandlerService", "RoutingService"]},
            "inbounds": [{"tag": "fixture-in", "protocol": "http", "listen": LOOPBACK,
                          "port": proxy_port}],
            "outbounds": [{"protocol": "blackhole", "tag": "blocked"}, old_bridge],
            "routing": {"rules": [{"type": "field", "inboundTag": ["fixture-in"],
                                   "outboundTag": old_bridge["tag"]}]},
        }
        atomic_write_json(w.paths.singbox_config_file, w.old)
        atomic_write_json(processes.config_path(w.paths, "blue"), w.old)
        atomic_write_json(w.paths.xray_config_file, xray_config)
        processes.write(w.paths, {"active": "blue", "pending": None, "draining": None})
        w.alive.clear()
        services = {}

        def start(core, slot, config):
            path = root / f"{slot}.json"
            atomic_write_json(path, {
                "log": {"level": "error"},
                "inbounds": config["inbounds"],
                "outbounds": [{"type": "direct", "tag": "fixture"}],
                "route": {"rules": [
                    {"ip_cidr": [LOOPBACK + "/32"], "port": [echo_port, http_port],
                     "action": "route", "outbound": "fixture"},
                    {"action": "reject"},
                ]},
            })
            service = ProcessXrayService(singbox_binary, path)
            stack.callback(service.stop)
            service.start()
            services[slot] = service
            w.alive.add(processes.unit(slot))

        def stop(slot):
            services[slot].stop()
            w.alive.discard(processes.unit(slot))

        def main_pid(slot):
            service = services.get(slot)
            return service._proc.pid if service is not None and service.is_active() else 0

        patch.setattr(processes, "start", start)
        patch.setattr(processes, "stop", stop)
        patch.setattr(processes, "main_pid", main_pid)
        patch.setattr(processes, "generation_run", real_run)
        patch.setattr(generations, "bridge_check", real_bridge_check)
        patch.setattr(w.core, "sync_generation", lambda: setattr(
            w.core, "service", services[processes.read(w.paths)["active"]]))
        start(w.core, "blue", w.old)
        w.core.sync_generation()
        xray = stack.enter_context(xray_running(xray_binary, root, "xray", xray_config, api_port))
        w.applier.api = ApiClient(xray_binary, server=f"{LOOPBACK}:{api_port}", timeout=5)
        xray_run = image(xray.pid)
        old_run = real_run("blue")
        assert old_run is not None
        old_contexts = w.core.bridge_measurement_contexts()
        assert set(old_contexts) == {(old_port, "d")}
        with connect_proxy(proxy_port, echo_port) as held:
            assert exchange(held) == b"Tx"
            old_sockets = sockets(services["blue"], old_port)
            assert len(old_sockets) == 1
            print("HANDOFF_BLUE_PATH=PASS", flush=True)
            prepared = generations.prepare(w.core, w.old, xray_config)
            assert prepared.slot == "green" and real_run("green") == prepared.run
            assert processes.xray_ports(json.loads(w.paths.xray_config_file.read_bytes())) == {old_port}
            assert exchange(held) == b"Tx"
            outcome = generations.finish(w.core, w.applier, prepared)
            assert outcome.mode == "api", outcome.detail
            assert image(xray.pid) == xray_run and real_run("blue") == old_run
            assert real_run("green") == prepared.run
            state = processes.read(w.paths)
            assert state["active"] == "green" and state["draining"]["slot"] == "blue"
            green_port, = processes.xray_ports(prepared.xray)
            assert green_port != old_port
            green_contexts = w.core.bridge_measurement_contexts()
            assert set(green_contexts) == {(green_port, "d")}
            blue_context = old_contexts[old_port, "d"]
            green_context = green_contexts[green_port, "d"]
            assert blue_context[0] == green_context[0] and blue_context[1] != green_context[1]
            print("HANDOFF_MEASUREMENT_CONTEXT=PASS", flush=True)

            with connect_proxy(proxy_port, echo_port) as fresh:
                assert exchange(fresh) == b"Tx" and sockets(services["green"], green_port)
                print("HANDOFF_GREEN_PATH=PASS", flush=True)
                try:
                    kept = exchange(held)
                except TimeoutError:
                    print("HANDOFF_HELD=TIMEOUT", flush=True)
                except (BrokenPipeError, ConnectionResetError):
                    print("HANDOFF_HELD=CLOSED", flush=True)
                else:
                    assert kept in (b"", b"Tx")
                    if kept:
                        assert old_sockets <= sockets(services["blue"], old_port)
                    print("HANDOFF_HELD=" + ("RETAINED" if kept else "CLOSED"), flush=True)

                # Advance the stored deadline to exercise the actual cleanup without a five-minute wait.
                with file_lock(w.paths.lock_file):
                    assert processes.reap(w.core)["draining"] == state["draining"]
                    state["draining"]["until"] = 0
                    processes.write(w.paths, state)
                    assert processes.reap(w.core)["draining"] is None
                assert real_run("blue") is None and real_run("green") == prepared.run
                assert exchange(fresh) == b"Tx" and image(xray.pid) == xray_run
                print("HANDOFF_CLEANUP=PASS", flush=True)
                try:
                    closed = exchange(held)
                except TimeoutError:
                    print("HANDOFF_OLD_AFTER_CLEANUP=TIMEOUT", flush=True)
                except (BrokenPipeError, ConnectionResetError):
                    print("HANDOFF_OLD_AFTER_CLEANUP=CLOSED", flush=True)
                else:
                    assert closed == b""
                    print("HANDOFF_OLD_AFTER_CLEANUP=CLOSED", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("xray", type=Path)
    parser.add_argument("singbox", type=Path)
    args = parser.parse_args()
    args.root.mkdir(mode=0o700)
    handoff(args.root, args.xray, args.singbox)


if __name__ == "__main__":
    main()
