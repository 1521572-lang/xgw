"""Check a generation handoff with real local Xray and sing-box processes."""

import argparse
import copy
import http.server
import json
import ssl
import subprocess
import time
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path

import pytest
from test_singbox_generations import gateway

from docs.helpers.freepool_lifecycle import (
    EchoServer,
    ProbeOrigin,
    assert_closed,
    connect_proxy,
    exchange,
    ports,
    serving,
    xray_running,
)
from docs.helpers.singbox_handover_observe import bridge_sockets, image
from docs.helpers.xray_restart_sections import staged_config
from xgw import engine
from xgw.apply import singbox_generation as generations
from xgw.apply import singbox_probe
from xgw.apply import singbox_process as processes
from xgw.apply.applier import Applier
from xgw.config import Config
from xgw.generator import builder
from xgw.generator import singbox as sb
from xgw.paths import atomic_write_json, file_lock
from xgw.xraycore import metrics
from xgw.xraycore.api import ApiClient, ApiError
from xgw.xraycore.service import ProcessXrayService

LOOPBACK = "127.0.0.1"


def sockets(service, port):
    pid = service._proc.pid
    return bridge_sockets((pid, image(pid)), port)


def process_resources(process):
    pid, ident = process
    proc = Path("/proc") / str(pid)
    assert image(pid) == ident, "process changed before resource sample"
    fd_count = sum(1 for _ in (proc / "fd").iterdir())
    fields = dict(line.split(":", 1) for line in (proc / "status").read_text().splitlines()
                  if ":" in line)
    rss, unit = fields["VmRSS"].split()
    assert unit == "kB" and image(pid) == ident, "invalid resource sample"
    return {"fd": fd_count, "rss_kib": int(rss)}


def report_resources(label, deadline, active, *, draining=None):
    elapsed = time.monotonic() - (deadline - processes.DRAIN_SECONDS)
    observed = {"phase": label, "elapsed_s": round(elapsed, 3),
                "active": process_resources(active)}
    if draining is not None:
        observed["draining"] = process_resources(draining)
    print("DRAIN_RESOURCES " + json.dumps(observed), flush=True)


def wait_for_drain(w, held, fresh, switch_window, label, *, measure_resources=False):
    """Wait for the original monotonic deadline and use the watchdog's recovery path."""
    state = processes.read(w.paths)
    old = state["draining"]
    slot, active = old["slot"], state["active"]
    port, = old["ports"]
    previous_run = processes.generation_run(slot)
    active_run = processes.generation_run(active)
    assert previous_run is not None and active_run is not None
    pid = previous_run[0]
    proc = (pid, image(pid))
    original_sockets = bridge_sockets(proc, port)
    assert original_sockets
    assert processes.DRAIN_SECONDS == 300
    active_process = (active_run[0], image(active_run[0])) if measure_resources else None
    deadline = old["until"]
    started, finished = switch_window
    assert started + 300 <= deadline <= finished + 300
    assert not generations.available(w.core)

    checks = 0
    while time.monotonic() < deadline - 0.5:
        generations.recover(w.core)
        assert processes.read(w.paths)["draining"] == old
        assert processes.generation_run(slot) == previous_run
        assert exchange(held) == exchange(fresh) == b"Tx"
        assert original_sockets <= bridge_sockets(proc, port)
        if active_process is not None:
            report_resources(label, deadline, active_process, draining=proc)
        checks += 1
        time.sleep(min(15, max(0, deadline - 0.4 - time.monotonic())))

    final = processes.summary(w.paths)
    assert final["drain_phase"] == "grace_period" and final["drain_left_s"] == 1
    assert processes.generation_run(slot) == previous_run
    print(f"{label}_GRACE=PASS samples={checks} last_second=1", flush=True)

    time.sleep(max(0, deadline - time.monotonic()))
    # A sleep can return exactly at the boundary. Keep recovery bounded if cleanup is delayed.
    cleanup_limit = deadline + 10
    while True:
        generations.recover(w.core)
        if processes.read(w.paths)["draining"] is None:
            break
        assert time.monotonic() < cleanup_limit, "cleanup did not complete by the limit"
        time.sleep(0.1)
    assert processes.generation_run(slot) is None
    assert processes.generation_run(active) == active_run and exchange(fresh) == b"Tx"
    assert_closed(held)
    if active_process is not None:
        report_resources(label + "_CLEANUP", deadline, active_process)
    print(f"{label}_CLEANUP=PASS deadline_s=300 old_flow=CLOSED", flush=True)


def check_rollback(w, prepared, extra_tag, failure):
    # Inject lost acknowledgements around calls to the private, real Xray instance.
    replace = ApiClient.replace_routing
    remove = ApiClient.remove_outbound
    query = ApiClient.handler_tags

    def replace_routing(api, routing):
        result = replace(api, routing)
        if routing == prepared.xray["routing"]:
            assert extra_tag in query(api, "outbound")
            raise ApiError("injected loss of routing acknowledgement")
        return result

    def remove_outbound(api, tag):
        if tag != extra_tag:
            return remove(api, tag)
        if failure == "removed":
            remove(api, tag)
        raise ApiError("injected loss of removal acknowledgement")

    def handler_tags(api, kind):
        if failure == "unreadable":
            raise ApiError("injected failure reading handler list")
        return query(api, kind)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ApiClient, "replace_routing", replace_routing)
        patch.setattr(ApiClient, "remove_outbound", remove_outbound)
        patch.setattr(ApiClient, "handler_tags", handler_tags)
        outcome = generations.finish(w.core, w.applier, prepared)

    state = processes.read(w.paths)
    assert state["active"] == "blue" and state["draining"] is None
    assert w.core.read() == prepared.old
    assert json.loads(w.paths.xray_config_file.read_bytes()) == prepared.previous_xray
    tags = w.applier.api.handler_tags("outbound")
    if failure == "removed":
        assert outcome.mode == "rejected" and not w.paths.api_dirty_file.exists()
        assert state["pending"] is None and processes.generation_run("green") is None
        assert extra_tag not in tags
    else:
        assert outcome.mode == "failed" and w.paths.api_dirty_file.exists()
        assert state["pending"]["phase"] == "uncertain"
        generations.recover(w.core)
        assert processes.generation_run("green") == prepared.run and extra_tag in tags


def https_origin(root, stack, patch):
    cert, key = root / "https.pem", root / "https.key"
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
         "-subj", "/CN=localhost", "-addext", "subjectAltName=IP:127.0.0.1",
         "-out", str(cert), "-keyout", str(key)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15,
    )
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    server = http.server.ThreadingHTTPServer((LOOPBACK, 0), ProbeOrigin)
    tls_socket = tls.wrap_socket(server.socket, server_side=True)
    server.socket = tls_socket
    patch.setenv("SSL_CERT_FILE", str(cert))
    return stack.enter_context(serving(server))


def configure_https_proof(w, xray_config, https_port, probe_port, metrics_port):
    fingerprint = "aabb1122"
    probe_tag = "probe-nl-aabb1122"
    tag = "proxy-nl-aabb1122"
    old_bridge = xray_config["outbounds"][1]
    old_bridge["tag"] = tag
    xray_config["inbounds"].append({
        "tag": probe_tag, "protocol": "http", "listen": LOOPBACK, "port": probe_port,
        "settings": {"accounts": [{"user": builder.PROBE_USER, "pass": "fixture-auth"}]},
    })
    route, probe_rule = xray_config["routing"], {
        "type": "field", "inboundTag": [probe_tag], "outboundTag": tag,
    }
    route["rules"][0]["outboundTag"] = tag
    route["rules"].insert(0, probe_rule)
    xray_config["outbounds"].append({
        "tag": "fixture-direct", "protocol": "freedom",
        "settings": {"finalRules": [
            {"action": "allow", "network": "tcp", "ip": [LOOPBACK], "port": str(https_port)},
        ]},
    })
    xray_config["metrics"] = {"tag": "metrics", "listen": f"{LOOPBACK}:{metrics_port}"}
    xray_config["stats"] = {}
    xray_config["policy"] = {"system": {"statsOutboundDownlink": True}}
    w.core.cfg.xray.metrics_port = metrics_port
    singbox_out = sb.tag_out(fingerprint, "d")
    w.old["outbounds"] = [{"tag": singbox_out, "type": "direct"}]
    w.old["route"] = {"rules": [
        {"inbound": [sb.tag_in(fingerprint, "d")], "action": "route", "outbound": singbox_out},
        {"action": "reject"},
    ]}
    atomic_write_json(engine.inventory_file(w.paths), {
        "servers": [{"fingerprint": fingerprint, "core": "dual"}],
    })
    return route, probe_rule


def check_https(w, https_port, label, *, reason=None):
    cfg = replace(w.core.cfg, probe=replace(w.core.cfg.probe,
                                           url=f"https://{LOOPBACK}:{https_port}/probe"))
    proof = singbox_probe.probe(cfg, w.paths, via_xray=True)
    assert proof["attempted"] and proof["http_status"] == 200 and proof["bytes"] == 6 * 8192, proof
    assert proof["ok"] == (reason is None) and proof["reason"] == reason, proof
    if reason == "xray_traffic_unconfirmed":
        assert proof["xray_downlink_delta"] == 0, proof
    else:
        assert proof["xray_downlink_delta"] >= proof["bytes"], proof
    print(f"{label}=PASS http=200 bytes={proof['bytes']} "
          f"downlink_delta={proof['xray_downlink_delta']}", flush=True)


def check_handler_change(w, https_port, bridge):
    api = w.applier.api
    tag = bridge["tag"]
    downlink = singbox_probe._downlink
    readings = []

    def collect(cfg, outbound):
        value = downlink(cfg, outbound)
        assert outbound == tag and value is not None
        readings.append(value)
        if len(readings) == 2:
            api.remove_outbound(tag)
        return value

    try:
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(singbox_probe, "_downlink", collect)
            check_https(
                w, https_port, "HTTPS_HANDLER_CHANGE_REJECTED", reason="xray_bridge_changed",
            )
    finally:
        if tag not in api.handler_tags("outbound"):
            api.add_outbounds([bridge])
    assert len(readings) == 2
    check_https(w, https_port, "HTTPS_HANDLER_RESTORED")


def reconcile_before_spare_handoff(w, stack, binary, api, baseline):
    """Run the static Xray migration before the real automatic sing-box handoff."""
    paths = w.paths
    paths.xray_metrics_socket.parent.mkdir(parents=True)
    cfg = Config()
    cfg.zapret2.mode = "standalone"
    projected = builder.build(
        cfg, builder.Selection(), hosts={}, ipv6=False, metrics_socket=paths.xray_metrics_socket,
    ).config
    target = staged_config(baseline, projected, paths.xray_metrics_socket)
    service = ProcessXrayService(binary, paths.xray_config_file)
    stack.callback(service.stop)
    w.applier = Applier(w.core.cfg, paths, api, service, xray_bin=binary, wait_seconds=15)
    service.start()
    previous = service._proc
    original = paths.xray_config_file.read_bytes()
    assert isinstance(metrics.fetch_applied(paths).get("stats"), dict)
    with pytest.raises(ValueError, match="перезапуска Xray"):
        generations.prepare(w.core, w.old, target)
    assert processes.generation_run("green") is None
    assert paths.xray_config_file.read_bytes() == original
    print("SPARE_BASELINE_RESTART_REQUIRED=PASS", flush=True)

    outcome = w.applier.apply(target, force_now=True)
    assert outcome.mode == "restart", outcome.detail
    assert service.is_active() and service._proc is not previous
    assert paths.last_good_file.read_bytes() == original
    assert metrics.applied_endpoint(target, paths.xray_metrics_socket) == paths.xray_metrics_socket
    assert isinstance(metrics.fetch_applied(paths).get("stats"), dict)
    assert not paths.api_dirty_file.exists()
    with pytest.raises(ValueError, match="нет активного моста"):
        generations.prepare(w.core, w.old, target, require_active_bridge=True)
    assert processes.generation_run("green") is None
    print("SPARE_XRAY_RECONCILED=PASS metrics=unix manual=no_active_bridge", flush=True)
    return service._proc, target


def handoff(root, xray_binary, singbox_binary, *, full_drain=False, rollback=None,
            https_proof=False, next_singbox_binary=None, spare_reconcile=False,
            measure_resources=False):
    real_run = processes.generation_run
    real_bridge_check = generations.bridge_check
    old_port, next_port, return_port, proxy_port, api_port = ports(5)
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
        if spare_reconcile:
            old_bridge["tag"] = "spare-nl-aabb1122"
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
        if https_proof:
            https_port = https_origin(root, stack, patch)
            probe_port, metrics_port = ports(2)
            route, probe_rule = configure_https_proof(w, xray_config, https_port,
                                                       probe_port, metrics_port)
        if spare_reconcile:
            metrics_port, = ports(1)
            xray_config["metrics"] = {"tag": metrics.TAG, "listen": f"{LOOPBACK}:{metrics_port}"}
            xray_config["stats"] = {}
        atomic_write_json(w.paths.singbox_config_file, w.old)
        atomic_write_json(processes.config_path(w.paths, "blue"), w.old)
        atomic_write_json(w.paths.xray_config_file, xray_config)
        processes.write(w.paths, {"active": "blue", "pending": None, "draining": None})
        w.alive.clear()
        services = {}
        binaries = {"blue": singbox_binary, "green": next_singbox_binary or singbox_binary}

        def start(core, slot, config):
            path = root / f"{slot}.json"
            outbound = config["outbounds"][0]["tag"] if https_proof else "fixture"
            allowed = [echo_port, http_port, https_port] if https_proof else [echo_port, http_port]
            atomic_write_json(path, {
                "log": {"level": "error"},
                "inbounds": config["inbounds"],
                "outbounds": [{"type": "direct", "tag": outbound}],
                "route": {"rules": [
                    {"ip_cidr": [LOOPBACK + "/32"], "port": allowed,
                     "action": "route", "outbound": outbound},
                    {"action": "reject"},
                ]},
            })
            binary = binaries[slot]
            service = ProcessXrayService(binary, path)
            stack.callback(service.stop)
            service.start()
            if next_singbox_binary is not None:
                running_image = Path(f"/proc/{service._proc.pid}/exe")
                assert running_image.samefile(binary), f"{slot}: unexpected sing-box executable"
                print(f"HANDOFF_{slot.upper()}_IMAGE=PASS", flush=True)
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
        api = ApiClient(xray_binary, server=f"{LOOPBACK}:{api_port}", timeout=5)
        if spare_reconcile:
            xray, xray_config = reconcile_before_spare_handoff(
                w, stack, xray_binary, api, xray_config,
            )
        else:
            xray = stack.enter_context(
                xray_running(xray_binary, root, "xray", xray_config, api_port),
            )
            w.applier.api = api
        xray_run = image(xray.pid)
        old_run = real_run("blue")
        assert old_run is not None
        if https_proof:
            patch.setenv("XGW_XRAY_SERVICE", "process")
            patch.setenv("XGW_XRAY_BIN", str(xray_binary))
            (w.paths.run / "xray.pid").write_text(str(xray.pid), encoding="ascii")
            check_https(w, https_port, "HTTPS_BLUE")
            bypassed_rule = probe_rule | {"outboundTag": "fixture-direct"}
            w.applier.api.replace_routing(route | {"rules": [bypassed_rule, *route["rules"][1:]]})
            try:
                check_https(
                    w, https_port, "HTTPS_BYPASS_REJECTED", reason="xray_traffic_unconfirmed",
                )
            finally:
                w.applier.api.replace_routing(route)
            check_handler_change(w, https_port, old_bridge)
        old_contexts = w.core.bridge_measurement_contexts()
        assert set(old_contexts) == {(old_port, "d")}
        with connect_proxy(proxy_port, echo_port) as held:
            assert exchange(held) == b"Tx"
            old_sockets = sockets(services["blue"], old_port)
            assert len(old_sockets) == 1
            print("HANDOFF_BLUE_PATH=PASS", flush=True)
            target = xray_config
            extra_tag = "proxy-extra"
            if rollback:
                extra = copy.deepcopy(old_bridge)
                extra["tag"] = extra_tag
                target = dict(
                    xray_config, outbounds=[*xray_config["outbounds"], extra],
                    routing={"rules": [{"type": "field", "inboundTag": ["fixture-in"],
                                        "outboundTag": extra_tag}]},
                )
            prepared = generations.prepare(w.core, w.old, target)
            assert prepared.slot == "green" and real_run("green") == prepared.run
            assert processes.xray_ports(json.loads(w.paths.xray_config_file.read_bytes())) == {old_port}
            assert exchange(held) == b"Tx"
            if rollback:
                check_rollback(w, prepared, extra_tag, rollback)
                assert image(xray.pid) == xray_run and real_run("blue") == old_run
                with connect_proxy(proxy_port, echo_port) as restored:
                    assert exchange(restored) == b"Tx"
                    assert sockets(services["blue"], old_port) - old_sockets
                print(f"ROLLBACK_{rollback.upper()}=PASS", flush=True)
                return

            started = time.monotonic()
            outcome = generations.finish(w.core, w.applier, prepared)
            finished = time.monotonic()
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
            if https_proof:
                check_https(w, https_port, "HTTPS_GREEN")
            if spare_reconcile:
                assert isinstance(metrics.fetch_applied(w.paths).get("stats"), dict)
                assert not w.paths.api_dirty_file.exists()
                print("SPARE_GENERATION_API=PASS xray_same_process=true metrics=unix", flush=True)

            with connect_proxy(proxy_port, echo_port) as fresh:
                assert exchange(fresh) == b"Tx" and sockets(services["green"], green_port)
                print("HANDOFF_GREEN_PATH=PASS", flush=True)
                if full_drain:
                    wait_for_drain(w, held, fresh, (started, finished), "BLUE_DRAIN",
                                   measure_resources=measure_resources)
                    assert image(xray.pid) == xray_run and generations.available(w.core)

                    green_sockets = sockets(services["green"], green_port)
                    w.core.cfg.core.port_base = return_port
                    returned = generations.prepare(w.core, prepared.config, prepared.xray)
                    assert returned.slot == "blue" and real_run("blue") != old_run
                    started = time.monotonic()
                    outcome = generations.finish(w.core, w.applier, returned)
                    finished = time.monotonic()
                    assert outcome.mode == "api", outcome.detail
                    assert image(xray.pid) == xray_run and real_run("blue") == returned.run
                    assert processes.xray_ports(returned.xray) == {return_port}
                    reverse = w.core.bridge_measurement_contexts()
                    assert set(reverse) == {(return_port, "d")}
                    fingerprint, key = reverse[return_port, "d"]
                    assert fingerprint == blue_context[0] == green_context[0]
                    assert key not in {blue_context[1], green_context[1]}

                    with connect_proxy(proxy_port, echo_port) as new_blue:
                        assert exchange(new_blue) == b"Tx" and sockets(services["blue"], return_port)
                        assert exchange(fresh) == b"Tx"
                        assert green_sockets and green_sockets <= sockets(services["green"], green_port)
                        print("RETURN_BLUE_PATH=PASS", flush=True)
                        wait_for_drain(w, fresh, new_blue, (started, finished), "GREEN_DRAIN",
                                       measure_resources=measure_resources)
                    assert image(xray.pid) == xray_run and generations.available(w.core)
                    print("FULL_DRAIN=PASS", flush=True)
                    return

                held_retained = False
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
                        held_retained = True
                    print("HANDOFF_HELD=" + ("RETAINED" if kept else "CLOSED"), flush=True)
                if spare_reconcile:
                    assert held_retained, "the previous flow closed before cleanup"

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
    parser.add_argument("--next-singbox", type=Path, help="verified executable for the green slot")
    case = parser.add_mutually_exclusive_group()
    case.add_argument("--full-drain", action="store_true")
    case.add_argument("--rollback", choices=("removed", "present", "unreadable"))
    case.add_argument("--https-proof", action="store_true")
    case.add_argument("--spare-reconcile", action="store_true",
                      help="Reconcile Xray, then hand off an automatic spare-only generation")
    parser.add_argument("--measure-resources", action="store_true",
                        help="report FD count and RSS during a full drain")
    args = parser.parse_args()
    if args.measure_resources and not args.full_drain:
        parser.error("--measure-resources requires --full-drain")
    if args.next_singbox is not None:
        if not args.singbox.is_file() or not args.next_singbox.is_file():
            parser.error("--next-singbox requires two existing executables")
        if args.next_singbox.samefile(args.singbox):
            parser.error("--next-singbox requires a separate executable")
    args.root.mkdir(mode=0o700)
    handoff(args.root, args.xray, args.singbox, full_drain=args.full_drain, rollback=args.rollback,
            https_proof=args.https_proof, next_singbox_binary=args.next_singbox,
            spare_reconcile=args.spare_reconcile, measure_resources=args.measure_resources)


if __name__ == "__main__":
    main()
