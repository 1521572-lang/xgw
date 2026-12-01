"""Штатные sstpc и pppd Ubuntu: путь учётных данных до парсера PPP на loopback."""

import os
import secrets
import socket
import ssl
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from xgw.freepool.agent import Manifest, ppp_options, sstpc_argv


def run_isolated() -> None:
    # Mounts are private before creating the plugin socket, test CA or PPP configuration.
    subprocess.run([
        "unshare", "--user", "--map-root-user", "--net", "--mount", "--pid", "--fork",
        "--kill-child", "--mount-proc", "sh", "-ec", """
            mount --make-rprivate /
            mount -t tmpfs tmpfs /run
            mkdir /run/sstpc
            mount -t tmpfs tmpfs /etc/ppp
            mount -t tmpfs tmpfs /etc/ssl/certs
            ip link set lo up
            exec "$@"
        """, "sh", sys.executable, "-B", __file__, "--inside",
    ], timeout=30, check=True)


def check_packages(directory: Path) -> None:
    host = "peer.example.test"
    cert = directory / "cert.pem"
    key = directory / "key.pem"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                    "-subj", f"/CN={host}", "-addext", f"subjectAltName=DNS:{host}",
                    "-keyout", str(key), "-out", str(cert)], check=True, capture_output=True)
    Path("/etc/ssl/certs/test.pem").symlink_to(cert)
    subprocess.run(["openssl", "rehash", "/etc/ssl/certs"], check=True)
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(cert, key)

    with socket.create_server(("127.0.0.1", 0)) as listener:
        listener.settimeout(8)
        manifest = Manifest(gen="0123456789", index=1, peer="127.0.0.1",
                            port=listener.getsockname()[1], host=host, user="fixture-user",
                            password=secrets.token_hex(16), socks_pass="", lan=(),
                            xray_bin="", sstpc_bin="/usr/sbin/sstpc")
        # Opening the trailing file proves that pppd parsed every preceding option.
        # --version stops it before any PPP device or authentication is needed.
        marker = directory / "parsed.options"
        marker.write_text("--version\n")
        options = directory / "ppp.options"
        options.write_text(ppp_options(manifest) + f'file "{marker}"\n')
        trace = directory / "trace"
        command = ["strace", "-ff", "-s", "1024", "-e", "trace=execve,openat", "-o", str(trace),
                   *sstpc_argv(manifest, options)]
        with subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) as client:
            conn, _ = listener.accept()
            with conn, server.wrap_socket(conn, server_side=True) as tls:
                tls.settimeout(5)
                with tls.makefile("rb") as stream:
                    assert stream.readline(2048).startswith(b"SSTP_DUPLEX_POST ")
                    while header := stream.readline(2048):
                        if header == b"\r\n":
                            break
                    tls.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 18446744073709551615\r\n\r\n")
                    request = stream.read(4)
                    assert request[:2] == b"\x10\x01"
                    body = stream.read(int.from_bytes(request[2:], "big") - 4)
                    assert body[:2] == b"\x00\x01"  # Call Connect Request
                    # Call Connect Ack with a SHA-256 Crypto Binding Request and nonce (MS-SSTP).
                    tls.sendall(bytes.fromhex("10010030000200010004002800000002") + os.urandom(32))
                    # Let pppd finish parsing before closing its parent’s TLS connection.
                    deadline = time.monotonic() + 6
                    while True:
                        traces = (p.read_text() for p in directory.glob("trace.*"))
                        if any(f'"{marker}", O_RDONLY' in text and "+++ exited with 0 +++" in text
                               for text in traces):
                            break
                        if time.monotonic() >= deadline:
                            raise RuntimeError("pppd did not parse the options file")
                        time.sleep(0.05)
            _, log = client.communicate(timeout=5)

    traces = [p.read_text() for p in directory.glob("trace.*")]
    for binary in (manifest.sstpc_bin, "/usr/sbin/pppd"):
        invocations = [line for text in traces for line in text.splitlines()
                       if line.startswith(f'execve("{binary}",') and line.endswith("= 0")]
        assert len(invocations) == 1
        assert manifest.password not in invocations[0] and manifest.user not in invocations[0]
    ppp_trace, = (text for text in traces if 'execve("/usr/sbin/pppd",' in text)
    assert '"plugin", "sstp-pppd-plugin.so", "sstp-sock"' in ppp_trace
    assert any('sstp-pppd-plugin.so", O_RDONLY' in line and " = -1" not in line
               for line in ppp_trace.splitlines())
    assert f'"{options}", O_RDONLY' in ppp_trace and f'"{marker}", O_RDONLY' in ppp_trace
    assert "+++ exited with 0 +++" in ppp_trace
    assert manifest.password.encode() not in log


if __name__ == "__main__":
    if not sys.argv[1:]:
        run_isolated()
    elif sys.argv[1:] == ["--inside"]:
        # All three mount points and the loopback-only network belong to the child.
        mounts = Path("/proc/self/mountinfo").read_text().splitlines()
        private_mounts = {row.split()[4] for row in mounts if " - tmpfs " in row}
        if (os.getpid() != 1 or os.getuid() != 0
                or not {"/etc/ssl/certs", "/etc/ppp", "/run"} <= private_mounts
                or socket.if_nameindex() != [(1, "lo")]):
            raise SystemExit("Required private namespaces are missing")
        os.umask(0o077)
        with tempfile.TemporaryDirectory() as tmp:
            check_packages(Path(tmp))
        print("SSTPC_EXEC=PASS PPPD_EXEC=PASS OPTIONS_PARSE=PASS PLUGIN_LOAD=PASS")
    else:
        raise SystemExit("Usage: python freepool_sstp.py")
