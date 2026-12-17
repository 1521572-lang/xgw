"""Summarize WAN queuing and UDP GRO using read-only Linux queries."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from xgw import config, nfqws2
from xgw.net import cmd, lan

SYS_NET = Path("/sys/class/net")
GRO_FEATURES = (nfqws2.GENERIC_GRO, nfqws2.UDP_GRO_FORWARDING, nfqws2.GRO_LIST)
STATE_VALUES = {"up", "down", "unknown", "lowerlayerdown", "notpresent", "testing", "dormant"}
QDISC_KIND = re.compile(r"[a-z0-9_]{1,32}")
READ_COMMAND = partial(cmd.run, timeout=3)


@dataclass(frozen=True)
class Link:
    index: int
    lower_index: int
    state: str
    has_device: bool


def read_link(sys_net: Path, interface: str) -> Link:
    link = sys_net / interface
    index = int((link / "ifindex").read_text())
    lower_index = int((link / "iflink").read_text())
    state = (link / "operstate").read_text().strip()
    if index <= 0 or lower_index <= 0 or state not in STATE_VALUES:
        raise ValueError("invalid_link_state")
    return Link(index, lower_index, state, (link / "device").exists())


def read_qdiscs(runner: cmd.Runner, wan: str) -> dict[str, list[str]]:
    entries = json.loads(runner(["tc", "-j", "qdisc", "show", "dev", wan], timeout=3))
    if not isinstance(entries, list) or not entries:
        raise ValueError("invalid_qdisc")
    groups: dict[str, set[str]] = {"root": set(), "children": set(), "hooks": set()}
    for entry in entries:
        kind = entry.get("kind") if isinstance(entry, dict) else None
        if not isinstance(kind, str) or not QDISC_KIND.fullmatch(kind):
            raise ValueError("invalid_qdisc")
        if kind in {"clsact", "ingress"}:
            groups["hooks"].add(kind)
        elif entry.get("root") is True:
            groups["root"].add(kind)
        elif isinstance(entry.get("parent"), str) and entry["parent"]:
            groups["children"].add(kind)
        else:
            raise ValueError("invalid_qdisc")
    return {group: sorted(kinds) for group, kinds in groups.items()}


def snapshot(
    cfg: config.Config, *, runner: cmd.Runner = READ_COMMAND, sys_net: Path = SYS_NET,
) -> dict:
    configured = lan.wan_interface(cfg)
    source = "configured" if configured else "ipv4_default"

    def current_wan() -> str:
        return configured or lan.default_route_interface(runner)

    wan = current_wan()
    if not wan or wan == "lo" or wan == lan.lan_interface(cfg):
        return {"status": "wan_unavailable", "source": source}
    try:
        initial = read_link(sys_net, wan)
    except (OSError, ValueError):
        return {"status": "link_unavailable", "source": source}

    qdiscs = None
    try:
        qdiscs = read_qdiscs(runner, wan)
    except (cmd.CommandError, OSError, ValueError, RecursionError):
        pass
    flags = {}
    try:
        flags = nfqws2.Offload(runner).read_udp_gro(wan)
    except nfqws2.OffloadError:
        pass

    try:
        stable_link = current_wan() == wan and read_link(sys_net, wan) == initial
    except (OSError, ValueError):
        stable_link = False
    if not stable_link:
        return {"status": "wan_changed", "source": source}

    return {
        "status": "observed" if qdiscs is not None else "qdisc_unavailable",
        "source": source,
        "operstate": initial.state,
        "has_device": initial.has_device,
        "lower_link": initial.index != initial.lower_index,
        "qdiscs": qdiscs,
        "gro": {
            name: {"enabled": flags[name].enabled, "fixed": flags[name].fixed}
            if name in flags else None
            for name in GRO_FEATURES
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--config", type=Path)
    source.add_argument("--interface", type=str)
    args = parser.parse_args()
    cfg = config.Config()
    if args.config is not None:
        try:
            cfg, _warnings = config.load(args.config)
        except (config.ConfigError, ValueError, RecursionError):
            print(json.dumps({"status": "config_unavailable"}))
            return 1
    if args.interface is not None:
        if not lan.valid_interface(args.interface):
            parser.error("укажите корректное имя интерфейса")
        cfg.network.wan_if = args.interface
    reading = snapshot(cfg)
    print(json.dumps(reading, sort_keys=True))
    return int(reading["status"] != "observed")


if __name__ == "__main__":
    raise SystemExit(main())
