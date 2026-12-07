"""Reproduce the Xray calls and the watchdog verdict for one signal poll."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace

import pytest

from xgw.config import Config
from xgw.daemon import Daemon
from xgw.paths import Paths
from xgw.xraycore import api

MEMBERS = ("proxy-a", "proxy-b")

XRAY_FIXTURE = """#!/bin/sh
[ "$1" = api ] && [ "$2" = bi ] || exit 64
[ "$XGW_POLL_API" != down ] || exit 1
if [ "$3" = "-json" ]; then
    if [ "$XGW_POLL_API" = legacy ]; then
        printf '%s\\n' 'flag provided but not defined: -json' >&2
        exit 2
    fi
    printf '{"balancer":{"principleTarget":{"tag":["%s"]}}}\\n' "$XGW_POLL_SELECTED"
else
    printf 'Selects:\\n  1  %s\\n' "$XGW_POLL_SELECTED"
fi
"""


@pytest.mark.parametrize(
    ("case", "metrics_down", "api_style", "late_probe", "switch", "expected"),
    [
        ("healthy", False, "json", False, False, (True, 2, 0, True, 0)),
        ("metrics_down", True, "json", False, False, (True, 0, 2, True, 0)),
        ("core_down", True, "down", False, False, (False, 0, 2, True, 2)),
        ("late_json", False, "json", True, False, (True, 2, 0, True, 2)),
        ("late_legacy", False, "legacy", True, False, (True, 2, 0, True, 2)),
        ("rerouted", False, "json", True, True, (True, 2, 0, False, 3)),
    ],
    ids=["healthy", "metrics-down", "core-down", "late-json", "late-legacy", "rerouted"],
)
def test_xray_signal_poll(
    case, metrics_down, api_style, late_probe, switch, expected, tmp_path, monkeypatch,
):
    events = []
    now = 20.0
    downlinks = dict(zip(MEMBERS, (8000, 0), strict=True))
    observatory = {tag: {"alive": not late_probe or tag == MEMBERS[1]} for tag in MEMBERS}

    class MetricsHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            events.append("metrics" if self.path == "/debug/vars" else "unexpected_http")
            snapshot = {
                "observatory": observatory,
                "stats": {"outbound": {tag: {"downlink": n} for tag, n in downlinks.items()}},
            }
            body = json.dumps(snapshot).encode()
            self.send_response(503 if metrics_down else 200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass

    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    monkeypatch.setenv("XGW_POLL_API", api_style)
    monkeypatch.setenv("XGW_POLL_SELECTED", MEMBERS[0])
    paths = Paths.from_env()
    paths.ensure()
    xray = tmp_path / "xray-fixture"
    cfg = Config()
    cfg.watchdog.busy_window_s = 2
    cfg.watchdog.busy_bytes = 1000

    # Use the real ApiClient and bounded subprocess runner with a local executable.
    bounded_run = api.bounded_run

    def record_api(argv, timeout):
        assert argv[0] == str(xray) and argv[1:3] == ["api", "bi"]
        events.append("bi_json" if "-json" in argv else "bi_text")
        return bounded_run(argv, timeout)

    def check_e2e():
        nonlocal now
        events.append("e2e")
        if late_probe:
            now += 2
            downlinks[MEMBERS[0]] += 2000
            daemon._e2e_bytes = 300
            if switch:
                monkeypatch.setenv("XGW_POLL_SELECTED", MEMBERS[1])
        return not late_probe

    monkeypatch.setattr(api, "bounded_run", record_api)
    with HTTPServer(("127.0.0.1", 0), MetricsHandler) as server:
        paths.xray_config_file.write_text(
            json.dumps({"metrics": {"listen": f"127.0.0.1:{server.server_port}"}}),
            encoding="utf-8",
        )
        daemon = Daemon(cfg, paths, xray_bin=xray, clock=lambda: now)
        try:
            # Create the executable after construction to keep version probes outside the sample.
            xray.write_text(XRAY_FIXTURE, encoding="utf-8")
            xray.chmod(0o700)
            monkeypatch.setattr(daemon, "_check_provider", lambda: True)
            monkeypatch.setattr(daemon, "_check_e2e", check_e2e)
            daemon.e2e_streak = 2
            daemon._downlinks = {tag: (10.0, 0) for tag in MEMBERS}
            members = [SimpleNamespace(tag=tag) for tag in MEMBERS]
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                signals, _ = daemon._signals(members, now)
            finally:
                server.shutdown()
                thread.join()
        finally:
            daemon.store.close()

    verdict = (signals.xray_ok, signals.alive_members, signals.unknown_members,
               signals.e2e_ok, signals.e2e_fail_streak)
    assert verdict == expected
    assert "unexpected_http" not in events
    api_calls = events.count("bi_json") + events.count("bi_text")
    if late_probe:
        # A counter read after E2E must see traffic that arrived while the probe ran.
        e2e_index = events.index("e2e")
        assert "metrics" in events[:e2e_index]
        assert "metrics" in events[e2e_index + 1:]
    else:
        assert events.count("metrics") == 1
    if case == "healthy":
        assert api_calls == 0
    print(json.dumps({
        "case": case,
        "requests": events.count("metrics"),
        "api_processes": api_calls,
        "sequence": events,
        "verdict": verdict,
    }, sort_keys=True))
