import json

import pytest

from docs.helpers import wan_sqm_snapshot
from xgw.config import Config
from xgw.net.cmd import CommandError


@pytest.fixture
def link(tmp_path):
    interface = tmp_path / "wan0"
    interface.mkdir()
    for name, value in {"ifindex": 2, "iflink": 3, "operstate": "up"}.items():
        (interface / name).write_text(f"{value}\n", encoding="ascii")
    (interface / "device").mkdir()
    return interface


def test_reads_qdisc_layers_and_supported_gro_without_leaking_identity(link):
    cfg = Config()
    cfg.network.wan_if = link.name
    calls = []

    def runner(argv, *, timeout):
        calls.append(tuple(argv))
        if argv[0] == "tc":
            return json.dumps([
                {"kind": "mq", "root": True, "dev": link.name, "options": {"opaque": "private"}},
                {"kind": "fq_codel", "parent": ":1"},
                {"kind": "fq_codel", "parent": ":2"},
                {"kind": "clsact", "parent": "ffff:fff1"},
            ])
        return f"Features for {link.name}:\ngeneric-receive-offload: on\nrx-gro-list: off [fixed]\n"

    assert wan_sqm_snapshot.snapshot(cfg, runner=runner, sys_net=link.parent) == {
        "status": "observed",
        "source": "configured",
        "operstate": "up",
        "has_device": True,
        "lower_link": True,
        "qdiscs": {"root": ["mq"], "children": ["fq_codel"], "hooks": ["clsact"]},
        "gro": {
            "generic-receive-offload": {"enabled": True, "fixed": False},
            "rx-udp-gro-forwarding": None,
            "rx-gro-list": {"enabled": False, "fixed": True},
        },
    }
    assert calls == [
        ("tc", "-j", "qdisc", "show", "dev", "wan0"),
        ("ethtool", "-k", "wan0"),
    ]


@pytest.mark.parametrize("change", ["route", "link"])
def test_discards_reading_when_wan_changes(link, change):
    routes = iter([link.name, "wan1" if change == "route" else link.name])

    def runner(argv, *, timeout=3):
        if argv[0] == "ip":
            assert argv == ["ip", "-j", "route", "show", "default"]
            return json.dumps([{"dev": next(routes)}])
        if argv[0] == "tc":
            return json.dumps([{"kind": "fq_codel", "root": True}])
        if change == "link":
            (link / "ifindex").write_text("4\n", encoding="ascii")
        return "rx-udp-gro-forwarding: on\n"

    assert wan_sqm_snapshot.snapshot(Config(), runner=runner, sys_net=link.parent) == {
        "status": "wan_changed", "source": "ipv4_default",
    }


@pytest.mark.parametrize("data", ["[]", '{"kind":"cake"}', '[{"kind":"private/path","root":true}]'])
def test_unreadable_qdisc_does_not_invent_baseline(link, data):
    cfg = Config()
    cfg.network.wan_if = link.name

    def runner(argv, *, timeout):
        if argv[0] == "tc":
            return data
        raise CommandError("private diagnostic")

    reading = wan_sqm_snapshot.snapshot(cfg, runner=runner, sys_net=link.parent)
    assert reading["status"] == "qdisc_unavailable"
    assert reading["qdiscs"] is None
    assert all(value is None for value in reading["gro"].values())


def test_refuses_to_measure_configured_lan(link):
    cfg = Config()
    cfg.network.wan_if = cfg.network.lan_if = link.name
    assert wan_sqm_snapshot.snapshot(cfg, sys_net=link.parent) == {
        "status": "wan_unavailable", "source": "configured",
    }


def test_samples_default_wan_when_gro_is_unavailable(link):
    (link / "iflink").write_text("2\n", encoding="ascii")
    (link / "device").rmdir()

    def runner(argv, *, timeout=3):
        if argv[0] == "ip":
            return json.dumps([{"dev": link.name, "gateway": "192.0.2.1"}])
        if argv[0] == "tc":
            return json.dumps([{"kind": "noqueue", "root": True}])
        raise CommandError("private diagnostic")

    reading = wan_sqm_snapshot.snapshot(Config(), runner=runner, sys_net=link.parent)
    assert reading["status"] == "observed"
    assert reading["source"] == "ipv4_default"
    assert reading["qdiscs"] == {"root": ["noqueue"], "children": [], "hooks": []}
    assert reading["has_device"] is False
    assert reading["lower_link"] is False
    assert all(value is None for value in reading["gro"].values())
    assert "192.0.2.1" not in json.dumps(reading)
