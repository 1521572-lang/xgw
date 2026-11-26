import json

import pytest

from xgw.config import Config
from xgw.freepool import wan_epoch
from xgw.net import cmd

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
