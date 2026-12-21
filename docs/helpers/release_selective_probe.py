"""Identify the installed routing policy using only in-memory inputs in the test guest."""

import sys
from pathlib import Path


def observe(package: Path) -> str:
    from xgw import zapret2
    from xgw.config import Config
    from xgw.generator import builder

    assert Path(zapret2.__file__).resolve() == package / "zapret2.py"
    assert Path(builder.__file__).resolve() == package / "generator/builder.py"
    cfg = Config()
    cfg.zapret2.mode = "selective"
    assert {"domain:youtube.com", "domain:googlevideo.com"} <= set(cfg.zapret2.domains)
    cfg.routing.cloudflare_tcp_ports = ["440-445"]
    ports = {"type": "field", "network": "tcp", "port": "440-445", "balancerTag": "auto"}
    scoped = {**ports, "port": "443", "inboundTag": ["http-in"]}
    vpn = {"type": "field", "network": "tcp,udp", "balancerTag": "auto"}
    client = {
        "type": "field", "network": "tcp", "port": "443", "outboundTag": zapret2.OUT,
        "domain": cfg.zapret2.domains, "inboundTag": ["tproxy-in", "tproxy-in6", "tun-in"],
    }

    def routed(rules):
        source = {
            "inbounds": [{"tag": "probe-fixture", "port": 19001,
                          "settings": {"accounts": [{"pass": "fixture"}]}}],
            "outbounds": [], "routing": {"rules": rules},
        }
        selected = zapret2.patch(source, cfg, enabled=True)
        assert zapret2.patch(selected, cfg) == zapret2.patch(source, cfg)
        assert zapret2.patch(selected, cfg, probe=False) == source
        return [r for r in selected["routing"]["rules"] if r.get("inboundTag") != [zapret2.PROBE]]

    carrier = {"type": "field", "inboundTag": ["http-in", "socks-in"], "balancerTag": "auto"}
    for fallback in ({"balancerTag": "pool"}, {"outboundTag": "block"}):
        whole = [carrier, {"type": "field", "network": "tcp,udp", **fallback}]
        assert routed(whole) == whole

    plain = routed([ports, vpn])
    limited = routed([scoped, ports, vpn])
    if plain == [client, ports, vpn] and limited == [scoped, client, ports, vpn]:
        return "R2"
    if plain == [ports, client, vpn] and limited == [scoped, ports, vpn]:
        return "V020"
    raise ValueError("unexpected selective routing policy")


if __name__ == "__main__":
    root = Path("/opt/xgw/lib")
    sys.path.insert(0, str(root))
    print(observe(root / "xgw"))
