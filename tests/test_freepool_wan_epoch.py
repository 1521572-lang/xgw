import json
import threading
from contextlib import closing

import pytest

from xgw.config import Config
from xgw.freepool import wan_epoch
from xgw.net import cmd
from xgw.store import Store

ROUTE = {"dev": "wan0", "gateway": "192.0.2.1", "prefsrc": "192.0.2.2"}


def test_route_identity_follows_ipv4_uplink_and_ignores_route_metadata():
    cfg = Config()
    cfg.network.wan_if, cfg.network.lan_if = "wan0", "lan0"
    route = dict(ROUTE)

    def runner(argv, *, timeout):
        assert argv == ["ip", "-j", "-4", "route", "get", "1.1.1.1", "mark", "0x2"]
        assert timeout <= 1
        return json.dumps([route])

    original = wan_epoch.route_identity(cfg, 2, runner)
    assert original is not None and len(original) == 64
    route.update(metric=10, uid=300, flags=[])
    assert wan_epoch.route_identity(cfg, 2, runner) == original
    route["prefsrc"] = "192.0.2.3"
    assert wan_epoch.route_identity(cfg, 2, runner) != original
    route["prefsrc"], route["gateway"] = ROUTE["prefsrc"], "192.0.2.254"
    assert wan_epoch.route_identity(cfg, 2, runner) != original
    cfg.network.wan_if = ""
    route.update(ROUTE)
    route["dev"] = "wan1"
    assert wan_epoch.route_identity(cfg, 2, runner) not in (None, original)


@pytest.mark.parametrize("rows", [
    [], [ROUTE, ROUTE], [{"dev": "wan0"}], [{**ROUTE, "dev": "lo"}],
    [{**ROUTE, "dev": "lan0"}], [{**ROUTE, "dev": "wan1"}],
    [{**ROUTE, "type": "blackhole"}], [{**ROUTE, "gateway": "not-an-ip"}],
])
def test_route_identity_rejects_uncertain_or_non_wan_routes(rows):
    cfg = Config()
    cfg.network.wan_if, cfg.network.lan_if = "wan0", "lan0"
    assert wan_epoch.route_identity(cfg, None, lambda *_a, **_k: json.dumps(rows)) is None


def test_failed_route_lookup_reports_unknown():
    def runner(*_args, **_kwargs):
        raise cmd.CommandError("route lookup failed")

    assert wan_epoch.route_identity(Config(), None, runner) is None


def test_public_identity_uses_marked_bounded_https(monkeypatch):
    cfg = Config()
    cfg.dns.bootstrap, cfg.dns.bootstrap_extra = ["tls://1.1.1.1"], []
    cfg.probe.trace_url = "https://trace.example.test/trace"
    cancel = threading.Event()
    calls = []

    def request(url, **kwargs):
        calls.append(url)
        assert kwargs["mark"] == 2 and kwargs["strict_dns"]
        assert kwargs["bootstrap"] == cfg.dns.resolvers and kwargs["retries"] == 0
        assert kwargs["max_body"] == 4096 and kwargs["timeout"] == 4.0
        assert kwargs["cancel"] is cancel and "proxy" not in kwargs
        return wan_epoch.fetch.FetchResult(200, {}, b"ip=8.8.8.8\nloc=US\n", url,
                                          address="1.1.1.1")

    def route(_cfg, mark, *, destination):
        assert mark == 2 and destination == "1.1.1.1"
        return "wan"

    monkeypatch.setattr(wan_epoch.fetch, "fetch_url", request)
    monkeypatch.setattr(wan_epoch, "route_identity", route)
    assert wan_epoch.public_identity(cfg, None, "wan", cancel) is None and not calls
    key = wan_epoch.public_identity(cfg, 2, "wan", cancel)
    assert calls == [cfg.probe.trace_url] and key is not None and len(key) == 64
    assert wan_epoch.public_identity(cfg, 2, "another-wan", cancel) is None
    cfg.probe.trace_url = "https://user@trace.example.test/trace"
    assert wan_epoch.public_identity(cfg, 2, "wan", cancel) is None and len(calls) == 2
    cfg.probe.trace_url = "http://trace.example.test/trace"
    assert wan_epoch.public_identity(cfg, 2, "wan", cancel) is None and len(calls) == 2


@pytest.mark.parametrize(("body", "status", "redirected"), [
    (b"loc=US\n", 200, False),
    (b"ip=192.168.0.5\n", 200, False),
    (b"ip=192.0.2.1\n", 200, False),
    (b"ip=2001:4860::8888\n", 200, False),
    (b"ip=224.0.0.1\n", 200, False),
    (b"ip=8.8.8.8\nip=1.1.1.1\n", 200, False),
    (b"ip=8.8.8.8\n", 503, False),
    (b"ip=8.8.8.8\n", 200, True),
])
def test_public_identity_rejects_unusable_responses(monkeypatch, body, status, redirected):
    url = "https://other.example.test/" if redirected else Config().probe.trace_url
    monkeypatch.setattr(wan_epoch.fetch, "fetch_url", lambda *a, **k: (
        wan_epoch.fetch.FetchResult(status, {}, body, url)
    ))
    assert wan_epoch.public_identity(Config(), 2, "wan") is None


def test_public_address_change_starts_a_new_epoch_on_the_same_route(tmp_path):
    db = tmp_path / "epochs.sqlite"
    with closing(Store(db)) as store:
        epoch = wan_epoch.Epoch(store)
        epoch.observe("wan-1")
        local = epoch.current
        epoch.confirm_public(local, "wan-2", "public-1")
        assert epoch.current == local
        epoch.confirm_public(local, "wan-1", "public-1")
        first = epoch.current
        assert first != local
        epoch.confirm_public(first, "wan-1", "public-1")
        assert epoch.current == first
        epoch.confirm_public(local, "wan-1", "delayed")
        assert epoch.current == first
        epoch.confirm_public(first, "wan-1", "public-2")
        second = epoch.current
        assert second not in (first, local)
        epoch.observe("wan-1")
        assert epoch.current == second
    with closing(Store(db)) as store:
        epoch = wan_epoch.Epoch(store)
        epoch.observe("wan-1")
        assert epoch.current == second
        epoch.confirm_public(second, "wan-1", "public-1")
        assert epoch.current not in (first, second, local)


def test_daemon_samples_opted_in_pool_then_rejects_a_changed_route(tmp_path, monkeypatch):
    from xgw.daemon import Daemon

    daemon = Daemon.__new__(Daemon)
    daemon.cfg, daemon.mark = Config(), 2
    daemon.cfg.free_pool.mode = "observe"
    daemon._stop = threading.Event()
    daemon._netmon_thread, daemon._netmon_result = None, {}
    daemon._pool_public_next = 0
    daemon._resolvers_next = daemon._derp_next = float("inf")
    now = [10.0]
    daemon.clock = lambda: now[0]
    queries = []
    monkeypatch.setattr(wan_epoch, "route_identity", lambda *_args: "wan-1")

    def sample(_cfg, _mark, _route, _cancel):
        queries.append(True)
        return "public-1" if len(queries) == 1 else "public-2"

    monkeypatch.setattr(wan_epoch, "public_identity", sample)
    with closing(Store(tmp_path / "epochs.sqlite")) as store:
        daemon._pool_wan = wan_epoch.Epoch(store)
        daemon._pool_wan.observe("wan-1")
        local = daemon._pool_wan.current
        daemon._netmon_step(True)
        assert daemon._netmon_thread is None
        daemon.cfg.free_pool.wan_public_identity = True
        daemon._netmon_step(True)  # пул только наблюдает
        assert daemon._netmon_thread is None
        daemon.cfg.managed.routes = {"192.0.2.10": "pool"}
        daemon._netmon_step(True)
        daemon._netmon_thread.join(timeout=2)
        assert not daemon._netmon_thread.is_alive()
        assert daemon._pool_wan.current == local
        daemon._netmon_step(True)  # только основной поток пишет эпоху
        first = daemon._pool_wan.current
        assert first != local and len(queries) == 1
        now[0] += wan_epoch.PUBLIC_INTERVAL
        routes = iter(("wan-1", "wan-2"))
        monkeypatch.setattr(wan_epoch, "route_identity", lambda *_args: next(routes))
        daemon._netmon_step(True)
        daemon._netmon_thread.join(timeout=2)
        assert not daemon._netmon_thread.is_alive()
        daemon._netmon_step(True)
        assert daemon._pool_wan.current == first and len(queries) == 2
