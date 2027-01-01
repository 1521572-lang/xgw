"""Fresh Xray traffic reads with an optional Unix gRPC channel."""

import os
import socket
import tempfile
import time
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock

import pytest

from xgw.config import load
from xgw.paths import Paths, atomic_write_json
from xgw.xraycore import metrics, traffic_rpc

TAG = "proxy-001"
GRPC = {"stats": {"outbound": {TAG: {"uplink": 0, "downlink": 80}}}}
HTTP = {"stats": {"outbound": {TAG: {"uplink": 20, "downlink": 50}}}}


@pytest.fixture
def paths():
    with tempfile.TemporaryDirectory(prefix="xgw-stats-", dir="/tmp") as work:
        paths = Paths(Path(work))
        paths.ensure()
        paths.xray_api_socket.parent.mkdir()
        atomic_write_json(paths.xray_config_file, {"api": {"listen": str(paths.xray_api_socket)}})
        yield paths


@pytest.fixture
def endpoint(paths):
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(paths.xray_api_socket))
        yield listener


def test_grpc_requires_an_explicit_toml_setting(paths):
    paths.config_file.write_text("[watchdog]\n", encoding="utf-8")
    assert load(paths.config_file)[0].watchdog.traffic_metrics_grpc is False
    paths.config_file.write_text("[watchdog]\ntraffic_metrics_grpc = true\n", encoding="utf-8")
    assert load(paths.config_file)[0].watchdog.traffic_metrics_grpc is True


def test_reuses_channel_but_not_across_socket_replacement(paths, endpoint, monkeypatch):
    first = Mock()
    first.read.return_value = {"uplink": 0, "downlink": 80}
    second = Mock()
    second.read.return_value = {"downlink": 90}
    factory = Mock(side_effect=[first, second])
    monkeypatch.setattr(traffic_rpc, "_StatsClient", factory)
    http = Mock(return_value=HTTP)
    monkeypatch.setattr(metrics, "fetch_applied", http)

    reader = traffic_rpc.FreshTraffic(paths)
    assert reader.read(TAG) == reader.read(TAG) == GRPC
    factory.assert_called_once_with(paths.xray_api_socket)
    assert first.read.call_count == 2

    with socket.socket(socket.AF_UNIX) as replacement:
        temp = paths.xray_api_socket.with_name("replacement.sock")
        replacement.bind(str(temp))
        os.replace(temp, paths.xray_api_socket)
        assert metrics.outbound_totals(reader.read(TAG)) == {TAG: 90}
    first.close.assert_called_once_with()
    http.assert_not_called()
    reader.close()
    second.close.assert_called_once_with()


@pytest.mark.parametrize("error", [OSError, ImportError, ValueError])
def test_failure_falls_back_and_recovers_after_cooldown(paths, endpoint, monkeypatch, error):
    broken = Mock()
    broken.read.side_effect = error("fixture")
    healthy = Mock()
    healthy.read.return_value = {"uplink": 0, "downlink": 80}
    calls = [broken, healthy]
    factory = Mock(
        side_effect=calls if error is not ImportError else [ImportError("fixture"), healthy]
    )
    monkeypatch.setattr(traffic_rpc, "_StatsClient", factory)
    http = Mock(return_value=HTTP)
    monkeypatch.setattr(metrics, "fetch_applied", http)
    now = 15.0
    reader = traffic_rpc.FreshTraffic(paths, clock=lambda: now)
    assert reader.read(TAG) == reader.read(TAG) == HTTP
    factory.assert_called_once_with(paths.xray_api_socket)
    if error is not ImportError:
        broken.close.assert_called_once_with()
    assert http.call_count == 2

    now += 5.0
    assert reader.read(TAG) == GRPC
    assert factory.call_count == 2
    reader.close()


def test_never_connects_to_legacy_or_unconfirmed_api(paths, endpoint, monkeypatch):
    atomic_write_json(paths.xray_config_file, {
        "api": {"listen": "127.0.0.1:10085"}, "metrics": {"listen": "127.0.0.1:10086"},
    })
    factory = Mock()
    transport = Mock(return_value=HTTP)
    monkeypatch.setattr(traffic_rpc, "_StatsClient", factory)
    monkeypatch.setattr(metrics, "fetch_metrics", transport)
    reader = traffic_rpc.FreshTraffic(paths)
    assert reader.read(TAG) == HTTP
    transport.assert_called_once_with(10086, timeout=5.0)

    paths.api_dirty_file.touch()
    with pytest.raises(RuntimeError, match="не подтверждено"):
        reader.read(TAG)
    factory.assert_not_called()
    transport.assert_called_once()


def test_discards_counter_sample_during_apply(paths, endpoint, monkeypatch):
    client = Mock()

    def mark_dirty(_tag):
        paths.api_dirty_file.touch()
        return {"uplink": 0, "downlink": 80}

    client.read.side_effect = mark_dirty
    monkeypatch.setattr(traffic_rpc, "_StatsClient", lambda _path: client)
    reader = traffic_rpc.FreshTraffic(paths)
    with pytest.raises(RuntimeError, match="не подтверждено"):
        reader.read(TAG)
    client.close.assert_called_once()


@pytest.mark.skipif(not os.environ.get("XGW_TRAFFIC_RPC_XRAY"),
                    reason="requires the pinned Xray in the isolated gRPC acceptance")
def test_real_grpc_preserves_counters_and_reopens_after_restart(paths):
    from docs.helpers.freepool_lifecycle import LOOPBACK, ProbeOrigin, ports, serving, xray_running
    from docs.helpers.xray_metrics_profile import fixture, http_counters, seed_traffic

    assert {path.name for path in Path("/sys/class/net").iterdir()} == {"lo"}
    binary = Path(os.environ["XGW_TRAFFIC_RPC_XRAY"])
    reader = traffic_rpc.FreshTraffic(paths)
    old = None
    tags = (TAG,)
    try:
        with serving(ThreadingHTTPServer((LOOPBACK, 0), ProbeOrigin)) as origin:
            for _ in range(2):
                proxy, = ports(1)
                conf = fixture(paths, tags, proxy, origin)
                with xray_running(binary, paths.xray_config_dir, "config", conf, proxy):
                    seed_traffic(proxy, tags)
                    deadline = time.monotonic() + 4
                    while True:
                        expected = http_counters(paths, tags)
                        if all(expected[TAG].values()):
                            break
                        assert time.monotonic() < deadline
                        time.sleep(0.05)
                    assert metrics.outbound_stats(reader.read(TAG)) == expected
                    assert reader._client is not None and reader._client is not old
                    assert metrics.outbound_stats(reader.read(TAG)) == expected
                    assert metrics.outbound_stats(reader.read("proxy-missing")) == {
                        "proxy-missing": {}
                    }
                    old = reader._client
    finally:
        reader.close()
