"""Разбор /debug/vars: observatory alive/delay по outbound-тегам.

Формат сверен с живым Xray 26.3.27 (см. docstring модуля metrics).
"""

import json
import socketserver
import threading
from http.server import BaseHTTPRequestHandler

import pytest

from xgw.paths import Paths
from xgw.xraycore import metrics as xray_metrics
from xgw.xraycore.metrics import parse_duration, parse_observatory

REAL_SHAPE = {
    "observatory": {
        "proxy-a": {
            "alive": True,
            "delay": 4,
            "outbound_tag": "proxy-a",
            "health_ping": {"all": 2, "deviation": 209000, "average": 4809600,
                            "max": 5018600, "min": 4600600},
        },
        "proxy-b": {
            "outbound_tag": "proxy-b",
            "health_ping": {"all": 2, "fail": 2},
        },
    }
}


def test_real_shape_alive_and_delay():
    parsed = parse_observatory(REAL_SHAPE)
    assert parsed["proxy-a"] == {"alive": True, "delay": 0.004}
    assert parsed["proxy-b"] == {"alive": False, "delay": None}


def test_delay_from_average_when_missing():
    metrics = {"observatory": {"x": {"health_ping": {"all": 1, "average": 5_000_000}}}}
    parsed = parse_observatory(metrics)
    assert parsed["x"] == {"alive": False, "delay": 0.005}


def test_string_encoded_section_tolerated():
    import json

    metrics = {"observatory": json.dumps({"p": {"alive": True, "delay": "300ms"}})}
    parsed = parse_observatory(metrics)
    assert parsed["p"] == {"alive": True, "delay": 0.3}


def test_missing_section():
    assert parse_observatory({"stats": {}}) == {}


def test_parse_duration_units():
    assert parse_duration("500ms") == 0.5
    assert parse_duration(250) == 0.25  # delay в миллисекундах
    assert parse_duration(4_809_600, unit_ms=False) == 0.0048096  # average в наносекундах
    assert parse_duration("2s") == 2.0
    assert parse_duration("мусор") is None


@pytest.mark.parametrize(
    "value", [True, "...", "1.2.3ms", -1, float("nan"), float("inf"), 10 ** 400, "9" * 400]
)
def test_duration_ignores_invalid_samples(value):
    assert parse_duration(value) is None


def test_observatory_contains_invalid_entries():
    metrics = {"observatory": {
        "proxy-a": {"alive": True, "delay": "..."},
        "proxy-b": {"alive": "false", "delay": ".5ms"},
        "proxy-c": {"alive": 1},
        "proxy-d": {"health_ping": {"average": 5_000_000}},
        "proxy-e": [],
    }}
    assert parse_observatory(metrics) == {
        "proxy-a": {"alive": True, "delay": None},
        "proxy-b": {"alive": False, "delay": 0.0005},
        "proxy-c": {"alive": False, "delay": None},
        "proxy-d": {"alive": False, "delay": 0.005},
    }


@pytest.mark.parametrize("body", [b"null", b"[]", b"42"])
def test_fetch_rejects_non_object_response(monkeypatch, body):
    def fake_fetch(url, **kwargs):
        assert url == "http://127.0.0.1:11111/debug/vars"
        assert kwargs == {"timeout": 1.0, "retries": 0, "follow_redirects": False}
        return xray_metrics.fetch.FetchResult(200, {}, body, url)

    monkeypatch.setattr(xray_metrics.fetch, "fetch_url", fake_fetch)
    with pytest.raises(ValueError, match="expected a JSON object"):
        xray_metrics.fetch_metrics(11111, timeout=1.0)


def test_fetch_reads_metrics_from_the_configured_endpoint(monkeypatch):
    def request(url, *_args):
        assert url == "http://127.0.0.1:11111/debug/vars"
        return xray_metrics.fetch.FetchResult(200, {}, b'{"stats": {}}', url)

    monkeypatch.setattr(xray_metrics.fetch, "_request_once", request)
    assert xray_metrics.fetch_metrics(11111) == {"stats": {}}


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_fetch_returns_http_error_without_following_redirects(monkeypatch, status):
    requests = []

    def request(url, *_args):
        requests.append(url)
        return xray_metrics.fetch.FetchResult(status, {"location": "/other"}, b"", url)

    monkeypatch.setattr(xray_metrics.fetch, "_request_once", request)
    with pytest.raises(RuntimeError, match=f"/debug/vars: HTTP {status}"):
        xray_metrics.fetch_metrics(11111)
    assert requests == ["http://127.0.0.1:11111/debug/vars"]


@pytest.mark.parametrize("status", [200, 302])
def test_fetch_metrics_over_unix_socket(tmp_path, status):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            body = b'{"stats":{},"observatory":{}}'
            self.send_response(status)
            self.send_header("Location", "http://127.0.0.1:9/unused")
            self.send_header("Content-Length", str(len(body) if status == 200 else 0))
            self.end_headers()
            if status == 200:
                self.wfile.write(body)

        def log_message(self, *_args):
            pass

    path = tmp_path / "m.sock"
    with socketserver.UnixStreamServer(str(path), Handler) as server:
        server.timeout = 3
        thread = threading.Thread(target=server.handle_request, daemon=True)
        thread.start()
        try:
            if status == 200:
                assert xray_metrics.fetch_metrics(path) == {"stats": {}, "observatory": {}}
            else:
                with pytest.raises(RuntimeError, match="HTTP 302"):
                    xray_metrics.fetch_metrics(path)
        finally:
            thread.join(timeout=4)
    assert requests == ["/debug/vars"]


def test_applied_metrics_uses_legacy_port_only_when_declared(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    paths.ensure()
    calls = []

    def fetch_metrics(endpoint, *, timeout):
        calls.append(endpoint)
        return {"stats": {}}

    monkeypatch.setattr(xray_metrics, "fetch_metrics", fetch_metrics)
    config = {"metrics": {"listen": "127.0.0.1:10086"}}
    paths.xray_config_file.write_text(json.dumps(config), encoding="utf-8")
    assert xray_metrics.fetch_applied(paths) == {"stats": {}}
    config["metrics"] = {"tag": xray_metrics.TAG}
    config["inbounds"] = [{"tag": xray_metrics.INBOUND_TAG,
                           "listen": f"{paths.xray_metrics_socket},0660"}]
    paths.xray_config_file.write_text(json.dumps(config), encoding="utf-8")
    assert xray_metrics.fetch_applied(paths) == {"stats": {}}
    config["metrics"]["listen"] = "127.0.0.1:10086"
    paths.xray_config_file.write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(ValueError, match="сокета метрик"):
        xray_metrics.fetch_applied(paths)
    assert calls == [10086, paths.xray_metrics_socket]


def test_counters_only_use_uplink_and_downlink():
    metrics = {"stats": {"outbound": {
        "proxy-a": {"uplink": 2, "downlink": 10, "future": 1000},
        "proxy-b": {"uplink": -3, "downlink": 0},
        "proxy-c": {"uplink": 4, "downlink": True},
        "proxy-d": {"uplink": True, "downlink": -10},
        "proxy-e": {"future": 1000},
        "direct": {"uplink": 100, "downlink": 200},
    }}}
    assert xray_metrics.outbound_totals(metrics) == {"proxy-a": 12, "proxy-b": 0, "proxy-c": 4}
    assert xray_metrics.outbound_downlinks(metrics) == {"proxy-a": 10, "proxy-b": 0}
    assert xray_metrics.proxy_traffic(metrics) == 16


def test_count_members_separates_unknown_from_dead():
    from xgw.xraycore.metrics import count_members

    observatory = parse_observatory(REAL_SHAPE)
    # proxy-a жив, proxy-b мёртв, proxy-c ядро ещё не проверяло; spare-* не считаются
    assert count_members(observatory, ["proxy-a", "proxy-b", "proxy-c"]) == (1, 1, 1)
    assert count_members({}, ["proxy-a", "proxy-b"]) == (0, 0, 2)
