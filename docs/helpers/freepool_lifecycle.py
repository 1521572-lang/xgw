"""Изолированная приёмка FreePool на установленном Xray. Все соединения на loopback."""

from __future__ import annotations

import argparse
import contextlib
import http.server
import json
import socket
import socketserver
import subprocess
import threading
import time
from pathlib import Path

from xgw.config import Config
from xgw.freepool import pool, probe, traffic
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.generator import builder, diff
from xgw.paths import Paths
from xgw.watch import shadow
from xgw.xraycore.api import ApiClient

LOOPBACK = "127.0.0.1"
FIRST_KEY = "0d5fcb45-5af3-4f69-823e-bd6d8e6dc843"
SECOND_KEY = "59bc255a-8329-437d-8176-1cf4853d2215"


@contextlib.contextmanager
def serving(server):
    with server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server.server_address[1]
        finally:
            server.shutdown()
            thread.join(timeout=3)


class ProbeOrigin(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        body = b"loc=DE\n" if self.path == "/trace" else b"probe\n" * 8192
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()


@contextlib.contextmanager
def xray_running(binary: Path, root: Path, name: str, config: dict, port: int):
    config_path = root / f"{name}.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    with (root / f"{name}.log").open("wb") as log:
        proc = subprocess.Popen([str(binary), "run", "-c", str(config_path)],
                                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        try:
            shadow._wait_port(port, time.monotonic() + 6, proc)
            yield proc
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=4)


def remote_config(port, key, origin, tls=None):
    inbound = {
        "tag": "server", "listen": LOOPBACK, "port": port, "protocol": "vless",
        "settings": {"clients": [{"id": key}], "decryption": "none"},
    }
    if tls:
        inbound["streamSettings"] = {"network": "raw", "security": "tls", "tlsSettings": tls}
    return {
        "log": {"loglevel": "warning"},
        "inbounds": [inbound],
        "outbounds": [{"protocol": "freedom", "tag": "local",
                       "settings": {"finalRules": [
                           {"action": "allow", "network": "tcp",
                            "ip": [LOOPBACK], "port": str(origin)},
                       ]}},
                      {"protocol": "blackhole", "tag": "block"}],
        "routing": {"rules": [{"type": "field", "ip": [LOOPBACK], "port": str(origin),
                               "outboundTag": "local"},
                              {"type": "field", "network": "tcp,udp", "outboundTag": "block"}]},
    }


def candidate(port, key, tls=None):
    outbound = {
        "protocol": "vless",
        "settings": {"vnext": [{"address": LOOPBACK, "port": port,
                                "users": [{"id": key, "encryption": "none"}]}]},
    }
    if tls:
        outbound["streamSettings"] = {"network": "raw", "security": "tls", "tlsSettings": tls}
    # Публичный адрес фикстуры нужен только для проверки допуска. Проба идёт по outbound.
    return Variant("mahdibland", Backend.XRAY, "vless", "", "198.51.100.10", port, "tcp",
                   "fixture", "DE", outbound=outbound)


def worker_for(root, origin, clock):
    cfg = Config()
    cfg.capture.mark_bypass = 0
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["mahdibland"]
    cfg.probe.url = f"http://{LOOPBACK}:{origin}/probe"
    cfg.probe.trace_url = f"http://{LOOPBACK}:{origin}/trace"
    return pool.FreePool(cfg, Paths(root / "fixture"), clock=lambda: clock[0])


def publish(worker, variants):
    assert worker.store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants,
                                              worker.clock(), True, True))


def measure(worker, binary, variant):
    result = probe.check_xray(variant, worker.cfg, binary, worker.paths.run / "probes")
    worker._record(variant, result)
    print(f"OBSERVED verdict={result.verdict} stage={result.stage} kind={result.probe_kind}",
          flush=True)
    return result


def admitted(worker, *, members=()):
    return {item.variant.variant_id for item in traffic.admitted(
        worker.cfg, worker.paths, worker.clock(), members=members,
    )}


def rotation(binary, root):
    """Старый ключ перестаёт работать на сервере, новый получает отдельную оценку."""
    clock = [time.time()]
    port = probe._free_port()
    old, new = candidate(port, FIRST_KEY), candidate(port, SECOND_KEY)
    assert old.variant_id != new.variant_id
    with serving(http.server.ThreadingHTTPServer((LOOPBACK, 0), ProbeOrigin)) as origin:
        worker = worker_for(root, origin, clock)
        publish(worker, [old])
        with xray_running(binary, root, "before-rotation",
                          remote_config(port, FIRST_KEY, origin), port):
            assert measure(worker, binary, old).egress_country == "DE"
            assert admitted(worker) == {old.variant_id}

        clock[0] += 1
        publish(worker, [old, new])
        assert admitted(worker) == {old.variant_id}
        with xray_running(binary, root, "after-rotation",
                          remote_config(port, SECOND_KEY, origin), port):
            failed = measure(worker, binary, old)
            assert failed.verdict not in ("OK", "SLOW", "AUTH_FAILED", "CERT_TIME_INVALID")
            assert not admitted(worker, members={old.variant_id[:8]})
            assert measure(worker, binary, new).egress_country == "DE"
            assert admitted(worker) == {new.variant_id}
        restarted = worker_for(root, origin, clock)
        assert admitted(restarted) == {new.variant_id}
    print("F13_ROTATION=PASS")


def generate_chain(root):
    def run(*args):
        subprocess.run(["openssl", *args], cwd=root, stdin=subprocess.DEVNULL,
                       check=True, timeout=15, stdout=subprocess.DEVNULL)

    run("req", "-new", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
        "-subj", "/CN=XGW Test CA", "-addext", "basicConstraints=critical,CA:TRUE",
        "-addext", "keyUsage=critical,keyCertSign,cRLSign", "-keyout", "ca.key", "-out", "ca.pem")
    run("req", "-new", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=freepool.test",
        "-keyout", "leaf.key", "-out", "leaf.csr")
    (root / "serial").write_text("1000\n", encoding="ascii")
    (root / "index").touch()
    (root / "issued").mkdir()
    config = root / "openssl.cnf"
    config.write_text(
        """[ca]
default_ca = local
[local]
database = index
serial = serial
new_certs_dir = issued
certificate = ca.pem
private_key = ca.key
default_md = sha256
policy = subject
x509_extensions = leaf
unique_subject = no
[subject]
commonName = supplied
[leaf]
basicConstraints = critical, CA:FALSE
keyUsage = critical, digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = DNS:freepool.test
""", encoding="ascii",
    )
    args = ("ca", "-batch", "-notext", "-config", config.name, "-in", "leaf.csr")
    run(*args, "-days", "1", "-out", "valid.pem")
    run(*args, "-startdate", "20000101000000Z", "-enddate", "20010101000000Z",
        "-out", "expired.pem")
    run("verify", "-CAfile", "ca.pem", "-verify_hostname", "freepool.test", "valid.pem")
    expired = subprocess.run(
        ["openssl", "verify", "-CAfile", "ca.pem", "-verify_hostname",
         "freepool.test", "expired.pem"],
        cwd=root, capture_output=True, check=False, timeout=8,
        env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
    )
    assert expired.returncode and b"certificate has expired" in expired.stderr


def certificate(binary, root):
    generate_chain(root)
    clock = [time.time()]
    port = probe._free_port()
    client_tls = {
        "serverName": "freepool.test", "disableSystemRoot": True,
        "certificates": [{"usage": "verify", "certificateFile": str(root / "ca.pem")}],
    }
    item = candidate(port, FIRST_KEY, client_tls)
    with serving(http.server.ThreadingHTTPServer((LOOPBACK, 0), ProbeOrigin)) as origin:
        worker = worker_for(root, origin, clock)
        publish(worker, [item])
        for n, certificate_name in enumerate(("valid", "expired", "valid")):
            server_tls = {"certificates": [{
                "certificateFile": str(root / f"{certificate_name}.pem"),
                "keyFile": str(root / "leaf.key"),
            }]}
            server = remote_config(port, FIRST_KEY, origin, server_tls)
            with xray_running(binary, root, f"tls-{n}", server, port):
                clock[0] += 1
                result = measure(worker, binary, item)
                if certificate_name == "valid":
                    assert result.egress_country == "DE" and admitted(worker) == {item.variant_id}
                else:
                    assert result.verdict == "CERT_TIME_INVALID"
                    assert not admitted(worker, members={item.variant_id[:8]})
                    report = traffic.candidate_report(worker.cfg, worker.paths, worker.clock(),
                                                      explain=True)
                    assert report["by_reason"] == {"certificate_time_invalid": 1}
                    assert report["failed_checks"][0]["stage"] == "outbound_tls"
                    assert "freepool.test" not in json.dumps(report)
    print("F13_CERTIFICATE=PASS")


class Echo(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(60)
        with contextlib.suppress(OSError):
            while data := self.request.recv(64):
                self.request.sendall(self.server.marker + data)


class EchoServer(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def __init__(self, marker):
        self.marker = marker
        super().__init__((LOOPBACK, 0), Echo)


@contextlib.contextmanager
def connect_proxy(proxy_port, origin_port):
    with socket.create_connection((LOOPBACK, proxy_port), timeout=4) as client:
        target = f"{LOOPBACK}:{origin_port}"
        client.sendall(f"CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n\r\n".encode("ascii"))
        with client.makefile("rb", buffering=0) as response:
            assert b" 200 " in response.readline(200)
            while line := response.readline(1000):
                if line == b"\r\n":
                    break
            assert line == b"\r\n"
        yield client


def exchange(client):
    client.sendall(b"x")
    return client.recv(2, socket.MSG_WAITALL)


def assert_closed(client):
    try:
        assert exchange(client) == b""
    except (BrokenPipeError, ConnectionResetError):
        pass


def ports(count):
    with contextlib.ExitStack() as stack:
        sockets = [stack.enter_context(socket.socket()) for _ in range(count)]
        for listener in sockets:
            listener.bind((LOOPBACK, 0))
        return [listener.getsockname()[1] for listener in sockets]


def routing_config(port, api_port, tag, origin_port):
    return {
        "log": {"loglevel": "warning"},
        "api": {"tag": "api", "listen": f"{LOOPBACK}:{api_port}",
                "services": ["RoutingService", "HandlerService"]},
        "inbounds": [{"tag": "fixture-in", "protocol": "http", "listen": LOOPBACK, "port": port}],
        "outbounds": [{"tag": "block", "protocol": "blackhole"},
                      {"tag": tag, "protocol": "freedom",
                       "settings": {"redirect": f"{LOOPBACK}:{origin_port}"}}],
        "routing": {"rules": [{"type": "field", "inboundTag": ["fixture-in"], "outboundTag": tag}]},
    }


def change(api, old, new):
    plan = diff.diff_configs(old, new).plan
    assert plan is not None and plan.routing and plan.remove_outbound_tags and plan.add_outbounds
    steps = diff.apply_plan(api, plan)
    assert [step.split(":", 1)[0] for step in steps] == ["ado", "adrules", "rmo"]
    assert new["outbounds"][-1]["tag"] in api.list_outbounds()
    assert old["outbounds"][-1]["tag"] not in api.list_outbounds()


def api_switch(binary, root):
    proxy_port, api_port = probe._free_port(), probe._free_port()
    with (serving(EchoServer(b"A")) as old_origin, serving(EchoServer(b"B")) as new_origin):
        old = routing_config(proxy_port, api_port, "pool-de-aaaa", old_origin)
        new = routing_config(proxy_port, api_port, "pool-de-bbbb", new_origin)
        with xray_running(binary, root, "api-switch", old, api_port):
            api = ApiClient(binary, server=f"{LOOPBACK}:{api_port}", timeout=5)
            with connect_proxy(proxy_port, old_origin) as held:
                assert exchange(held) == b"Ax"
                change(api, old, new)
                with connect_proxy(proxy_port, old_origin) as fresh:
                    assert exchange(fresh) == b"Bx"
                try:
                    observation = exchange(held)
                except TimeoutError:
                    print("F13_HELD_STREAM=TIMEOUT")
                except (BrokenPipeError, ConnectionResetError):
                    print("F13_HELD_STREAM=CLOSED")
                else:
                    assert observation in (b"", b"Ax")
                    print("F13_HELD_STREAM=" + ("RETAINED" if observation else "CLOSED"))
            change(api, new, old)
            with connect_proxy(proxy_port, new_origin) as restored:
                assert exchange(restored) == b"Ax"
    print("F13_API_SWITCH_ROLLBACK=PASS")


def region_route(binary, root):
    """Применить решение сборщика для новых соединений в отдельном Xray."""
    proxy_port, api_port = probe._free_port(), probe._free_port()
    clock = [time.time()]
    worker = worker_for(root, 0, clock)
    cfg = worker.cfg
    cfg.free_pool.mode = "on"
    cfg.free_pool.geo_ttl_seconds = 10
    good = probe.Outcome("OK", egress_country="DE")

    def local_outbound(port):
        return Variant("mahdibland", Backend.XRAY, "fixture", "", "198.51.100.10", port, "tcp",
                       "fixture", "DE", outbound={
                           "protocol": "freedom", "settings": {"redirect": f"{LOOPBACK}:{port}"},
                       })

    def config(current=None):
        members = {info.fingerprint for info in builder.applied_pool(current)}
        servers = traffic.admitted(cfg, worker.paths, clock[0], members=members)
        built = builder.build(cfg, builder.Selection(members=[carrier]), hosts={},
                              pool=[item.node for item in servers], pool_all=True).config
        # Сохраняем правила проб пула, чтобы смена состава заменила routing и его override.
        routes = built["routing"]["rules"]
        pool_rules = [rule for rule in routes if rule.get("outboundTag", "").startswith("pool-")]
        return {
            "log": {"loglevel": "warning"},
            "api": {"tag": "api", "listen": f"{LOOPBACK}:{api_port}",
                    "services": ["RoutingService", "HandlerService"]},
            "inbounds": [{"tag": "fixture-in", "protocol": "http", "listen": LOOPBACK,
                          "port": proxy_port}],
            "outbounds": [{"tag": "block", "protocol": "blackhole"}, *(
                {key: outbound[key] for key in ("tag", "protocol", "settings")}
                for outbound in built["outbounds"] if outbound["tag"].startswith("pool-")
            )],
            "routing": {
                "rules": pool_rules + routes[-1:],
                "balancers": [{"tag": item["tag"], "selector": item["selector"]}
                              for item in built["routing"].get("balancers", [])
                              if item["tag"] == "pool"],
            },
        }

    def apply(api, old, new):
        plan = diff.diff_configs(old, new).plan
        assert plan is not None and plan.routing
        diff.apply_plan(api, plan)

    with (serving(EchoServer(b"A")) as origin_a, serving(EchoServer(b"B")) as origin_b):
        first, second = local_outbound(origin_a), local_outbound(origin_b)
        carrier = traffic._node(candidate(origin_a, FIRST_KEY), "DE")
        publish(worker, [first, second])
        worker._record(first, good)
        old = config()
        with xray_running(binary, root, "region-route", old, api_port) as proc:
            api = ApiClient(binary, server=f"{LOOPBACK}:{api_port}", timeout=5)
            api.pin("pool", old["outbounds"][-1]["tag"])
            with connect_proxy(proxy_port, origin_a) as held:
                assert exchange(held) == b"Ax"
                clock[0] += 9
                worker._record(second, good)
                clock[0] += 1
                new = config(old)
                apply(api, old, new)
                assert old["outbounds"][-1]["tag"] not in api.list_outbounds()
                with connect_proxy(proxy_port, origin_a) as fresh:
                    assert exchange(fresh) == b"Bx"
                print("R16_ROUTE_ALTERNATIVE=PASS")
                try:
                    payload = exchange(held)
                except TimeoutError:
                    print("R16_ROUTE_HELD_STREAM=TIMEOUT")
                except (BrokenPipeError, ConnectionResetError):
                    print("R16_ROUTE_HELD_STREAM=CLOSED")
                else:
                    assert payload in (b"", b"Ax")
                    print("R16_ROUTE_HELD_STREAM=" + ("RETAINED" if payload else "CLOSED"))
            clock[0] += 10
            blocked = config(new)
            assert blocked["routing"]["rules"][-1]["outboundTag"] == "block"
            apply(api, new, blocked)
            assert new["outbounds"][-1]["tag"] not in api.list_outbounds()
            with connect_proxy(proxy_port, origin_b) as fresh:
                try:
                    assert exchange(fresh) == b""
                except ConnectionResetError:
                    observed_close = "RESET"
                except BrokenPipeError:
                    observed_close = "BROKEN_PIPE"
                else:
                    observed_close = "EOF"
            print(f"OBSERVED R16_ROUTE_CLOSE_TRANSPORT={observed_close}")
            print("R16_ROUTE_CLOSED=PASS")

            worker._record(second, good)
            restored = config(blocked)
            apply(api, blocked, restored)
            with connect_proxy(proxy_port, origin_a) as fresh:
                assert exchange(fresh) == b"Bx"
            assert proc.poll() is None
            print("R16_ROUTE_RECOVERY=PASS")


def main():
    cases = {"rotation": rotation, "certificate": certificate, "api-switch": api_switch,
             "region-route": region_route}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=cases)
    parser.add_argument("--xray", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    root.mkdir(mode=0o700)
    cases[args.scenario](args.xray.resolve(strict=True), root)


if __name__ == "__main__":
    main()
