#!/usr/bin/env python3
"""Verify a group-restricted Unix socket for a fixture Xray metrics endpoint."""

from __future__ import annotations

import argparse
import json
import os
import pwd
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROBE = r"""
import http.client
import json
import socket
import sys

with socket.socket(socket.AF_UNIX) as sock:
    sock.settimeout(4)
    try:
        sock.connect(sys.argv[1])
    except PermissionError:
        sys.exit(77)
    sock.sendall(b"GET /debug/vars HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
    response = http.client.HTTPResponse(sock)
    response.begin()
    if response.status != 200:
        raise RuntimeError(f"Unexpected metrics HTTP status: {response.status}")
    payload = json.loads(response.read(65536))
    if (
        not isinstance(payload, dict)
        or not isinstance(payload.get("stats"), dict)
        or "observatory" not in payload
    ):
        raise RuntimeError("The response did not contain Xray metrics")
"""


def fixture_config(endpoint: Path) -> dict:
    return {
        "log": {"loglevel": "warning"},
        "stats": {},
        "metrics": {"tag": "metrics"},
        "inbounds": [{
            "tag": "metrics-socket",
            "listen": f"{endpoint},0660",
            "protocol": "tunnel",
            "settings": {
                "allowedNetwork": "tcp", "rewriteAddress": "127.0.0.1", "rewritePort": 1,
            },
        }],
        "outbounds": [{"tag": "blocked", "protocol": "blackhole"}],
        "routing": {"rules": [{
            "type": "field", "inboundTag": ["metrics-socket"], "outboundTag": "metrics",
        }]},
    }


def wait_for_socket(endpoint: Path, process: subprocess.Popen) -> None:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and process.poll() is None:
        if endpoint.is_socket() and stat.S_IMODE(endpoint.stat().st_mode) == 0o660:
            return
        time.sleep(0.1)
    raise RuntimeError(f"Xray did not create its group socket (exit={process.poll()})")


def check_access(endpoint: Path, service_user: pwd.struct_passwd) -> None:
    account = pwd.getpwnam("nobody")
    if account.pw_uid == service_user.pw_uid or account.pw_gid == service_user.pw_gid:
        raise RuntimeError("The client fixture must use a separate user and group")
    for label, groups, expected in (
        ("ALLOWED_GROUP", [service_user.pw_gid], 0),
        ("OTHER_UID", [], 77),
    ):
        result = subprocess.run(
            [sys.executable, "-I", "-c", PROBE, str(endpoint)], timeout=8, text=True,
            user=account.pw_uid, group=account.pw_gid, extra_groups=groups, capture_output=True,
        )
        if result.returncode != expected:
            raise RuntimeError(f"{label}: exit={result.returncode} {result.stderr.strip()}")
        print(f"{label}=PASS", flush=True)


def check_fixture(xray: Path) -> None:
    account = pwd.getpwnam("daemon")
    service = {"user": account.pw_uid, "group": account.pw_gid, "extra_groups": []}
    with tempfile.TemporaryDirectory(prefix="xgw-met.", dir="/var/tmp") as tmp:
        work = Path(tmp)
        work.chmod(0o755)
        sockets = work / "socket"
        sockets.mkdir()
        sockets.chmod(0o755)
        os.chown(sockets, account.pw_uid, account.pw_gid)
        binary = work / "xray"
        shutil.copyfile(xray, binary)
        binary.chmod(0o755)
        endpoint = sockets / "metrics.sock"
        config = work / "fixture.json"
        config.write_text(json.dumps(fixture_config(endpoint)), encoding="utf-8")
        os.chown(config, -1, account.pw_gid)
        config.chmod(0o640)
        subprocess.run([str(binary), "run", "-test", "-c", str(config)],
                       check=True, timeout=15, **service)
        for phase in ("START", "RESTART"):
            print(f"{phase}=BEGIN", flush=True)
            with tempfile.TemporaryFile() as log, subprocess.Popen(
                [str(binary), "run", "-c", str(config)], stdout=log, stderr=log, **service,
            ) as process:
                try:
                    wait_for_socket(endpoint, process)
                    owner = endpoint.stat()
                    if (owner.st_uid, owner.st_gid) != (account.pw_uid, account.pw_gid):
                        raise RuntimeError("The metrics socket has an unexpected owner or group")
                    tcp = subprocess.check_output(["ss", "-H", "-ltn"], text=True, timeout=5)
                    if tcp.strip():
                        raise RuntimeError("A TCP listener appeared in the fixture network")
                    check_access(endpoint, account)
                except (RuntimeError, subprocess.SubprocessError):
                    log.seek(0)
                    for line in log.read(8192).decode(errors="replace").splitlines()[-12:]:
                        print(f"{phase} Xray: {line}", file=sys.stderr)
                    raise
                finally:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=5)
            if os.path.lexists(endpoint):
                raise RuntimeError("The metrics socket was not removed at shutdown")
            print(f"{phase}=PASS MODE=0660 TCP_LISTENERS=0", flush=True)
    print("CLEANUP=PASS", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xray", type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("run as root inside a dedicated disposable VM")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=8)
    if os.readlink("/proc/self/ns/net") == os.readlink("/proc/1/ns/net"):
        parser.error("start the fixture in a separate network namespace")
    if not args.xray.is_file() or not os.access(args.xray, os.X_OK):
        parser.error("supply the checked Xray binary")
    check_fixture(args.xray)


if __name__ == "__main__":
    main()
