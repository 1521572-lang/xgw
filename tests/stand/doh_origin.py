"""HTTPS-резолвер изолированного стенда с ответом только для VPN-выхода."""

from __future__ import annotations

import argparse
import base64
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from origin import dns_answer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--answer", required=True)
    parser.add_argument("--vpn-peer", required=True)
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    args = parser.parse_args()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parts = urlsplit(self.path)
            if parts.path != "/dns-query":
                self.send_error(404)
                return
            if self.client_address[0] != args.vpn_peer:
                self.send_error(403)
                return
            try:
                encoded, = parse_qs(parts.query)["dns"]
                payload = base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4))
            except (KeyError, ValueError):
                self.send_error(400)
                return
            response = dns_answer(payload, args.answer)
            if response is None:
                self.send_error(400)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/dns-message")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(args.cert, args.key)
    with ThreadingHTTPServer((args.host, args.port), Handler) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        print("READY", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
