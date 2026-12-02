"""Observe protected and explicitly direct DNS at the peer of an isolated gateway."""

import json
import os
import shutil
from contextlib import ExitStack
from pathlib import Path

import netns
import pytest
from stand import Stand, wait_for

XRAY_BIN = os.environ.get("XGW_XRAY_BIN", "")
SECOND_PEER = "5.5.6.1"
SECOND_WAN = "5.5.6.2"
COUNTERS = ("proxy_dns", "direct_dns", "unexpected_dns", "second_wan", "second_direct_dns")


@pytest.mark.skipif(
    not netns.available() or shutil.which("nft") is None or not Path(XRAY_BIN).is_file(),
    reason="isolated DNS routing requires Linux, root, iproute2, nftables and XGW_XRAY_BIN",
)
@pytest.mark.parametrize("dual_stack", [False, True], ids=["ipv4-only", "dual-stack"])
def test_dns_route_survives_wan_change_and_is_fail_closed(tmp_path, dual_stack):
    topology = netns.Topology(ipv6=dual_stack)
    with ExitStack() as cleanup:
        topology.create()
        cleanup.callback(topology.destroy)
        gateway = Stand(tmp_path, Path(XRAY_BIN), mode="netns", names=("nl",),
                        _topology=topology, ipv6=dual_stack)
        cleanup.callback(gateway.stop)
        gateway.start()
        gateway.up(capture=True, ipv6="proxy" if dual_stack else "off")
        enabled = gateway.xgw("enable")
        assert enabled.returncode == 0, enabled.stderr
        relay = gateway.servers["nl"].relay_port

        observer = tmp_path / "observe-dns.nft"
        declarations = "\n    ".join(f"counter {name} {{ }}" for name in COUNTERS)
        observer.write_text(f"""table inet xgw_test_dns {{
    {declarations}
    chain input {{
        type filter hook input priority 0; policy accept;
        iifname "lo" ip daddr {netns.INET_IP} udp dport 53 counter name proxy_dns
        iifname != "lo" ip daddr {netns.INET_DNS_IP} udp dport 53 counter name direct_dns
        iifname != "lo" ip daddr {netns.INET_IP} udp dport 53 counter name unexpected_dns
        iifname "eth1" ip daddr {netns.INET_DNS_IP} udp dport 53 counter name second_direct_dns
        iifname "eth1" ip daddr {netns.INET_IP} tcp dport {relay} counter name second_wan
    }}
}}
""", encoding="ascii")
        install = gateway.run_in("inet", "nft", "-f", str(observer))
        assert install.returncode == 0, install.stderr

        def counters():
            reply = gateway.run_in(
                "inet", "nft", "-j", "list", "counters", "table", "inet", "xgw_test_dns",
            )
            assert reply.returncode == 0, reply.stderr
            found = {row["counter"]["name"]: row["counter"]["packets"]
                     for row in json.loads(reply.stdout)["nftables"] if "counter" in row}
            assert found.keys() == set(COUNTERS)
            return found

        def query(label, *args):
            return gateway.lan("dns", netns.INET_IP, f"{label}.stand.test", "--timeout", "2", *args)

        def protected(label, *, shifted=False):
            before = counters()
            assert query(f"{label}-a").get("answers") == [netns.INET_IP]
            after_a = counters()
            assert after_a["proxy_dns"] > before["proxy_dns"]
            answer = query(f"{label}-aaaa", "--type", "AAAA")
            assert answer.get("answers") == ([netns.INET_IP6] if dual_stack else [])
            after = counters()
            assert (after["proxy_dns"] > after_a["proxy_dns"]) == dual_stack
            assert after["direct_dns"] == before["direct_dns"]
            assert after["unexpected_dns"] == before["unexpected_dns"] == 0
            if shifted:
                assert after["second_wan"] > before["second_wan"]

        protected("initial")
        topology._link(topology.gw, "wan1", f"{SECOND_WAN}/24",
                       topology.inet, "eth1", f"{SECOND_PEER}/24")
        for destination in (netns.INET_IP, netns.INET_DNS_IP):
            gateway.gw_run("ip", "-4", "route", "replace", f"{destination}/32",
                           "via", SECOND_PEER, "dev", "wan1", "src", SECOND_WAN)
        gateway.gw_run("ip", "-4", "route", "replace", "default", "via", SECOND_PEER, "dev", "wan1")
        route, = json.loads(gateway.gw_run("ip", "-j", "route", "get", netns.INET_IP))
        assert route["dev"] == "wan1" and route["prefsrc"] == SECOND_WAN
        protected("wan2", shifted=True)

        gateway.xray_service().stop()
        assert not gateway.xray_service().is_active()
        before = counters()
        for kind in ("A", "AAAA"):
            assert "error" in query(f"stopped-{kind.lower()}", "--type", kind)
        blocked = counters()
        assert blocked == before
        control = gateway.lan("dns", netns.GW_LAN_IP, "control.stand.test",
                              "--bind", netns.LAN_BYPASS_IP, "--timeout", "2")
        assert control.get("answers") == [netns.INET_IP], control
        after_control = counters()
        assert after_control["direct_dns"] > blocked["direct_dns"]
        assert after_control["second_direct_dns"] > blocked["second_direct_dns"]
        assert after_control["proxy_dns"] == blocked["proxy_dns"]
        assert after_control["unexpected_dns"] == 0

        config = gateway.root / "etc/xgw/xray/config.json"
        gateway.gw_popen("xray-dns-restore", [str(gateway.xray_bin), "run", "-c", str(config)])
        assert wait_for(lambda: gateway.exit_ip("lan") == netns.INET_IP, 20)
        protected("restored", shifted=True)
        print(f"DNS_ROUTE={'dual-stack' if dual_stack else 'ipv4-only'} PASS")
