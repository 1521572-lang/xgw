"""Compare XGW rule diagnostics with FIB lookups in a fresh network namespace."""

from __future__ import annotations

import argparse
import json
import os
import subprocess

from xgw.net.iprule import PREF, early

OWN = 424201
FOREIGN = 424202
MARK = "0x123"
MATCH = "203.0.113.50"
CONTROL = "203.0.113.51"


def ip(args: list[str]) -> str:
    return subprocess.check_output(
        ["/usr/sbin/ip", *args], encoding="utf-8", timeout=5,
        env={**os.environ, "LC_ALL": "C"},
    )


def setup(parent_netns: str) -> None:
    if not parent_netns.startswith("net:[") or os.readlink("/proc/self/ns/net") == parent_netns:
        raise SystemExit("BLOCKED_NOT_ISOLATED")
    names = [row["ifname"] for row in json.loads(ip(["-j", "link", "show"]))]
    if names != ["lo"] or json.loads(ip(["-j", "route", "show", "table", "all"])):
        raise SystemExit("BLOCKED_NAMESPACE_NOT_EMPTY")
    ip(["link", "set", "lo", "up"])
    ip(["route", "add", "local", "0.0.0.0/0", "dev", "lo", "table", str(OWN)])
    ip(["route", "add", f"{MATCH}/32", "dev", "lo", "table", str(FOREIGN)])


def check(case: str, expected: list[int], match_table: int) -> None:
    findings = early(lambda argv: ip(argv[1:]), 4, (OWN,))

    def table(destination: str) -> int:
        (route,) = json.loads(ip(["-j", "route", "get", "fibmatch", destination, "mark", MARK]))
        return int(route["table"])

    matched, control = table(MATCH), table(CONTROL)
    if (findings, matched, control) != (expected, match_table, OWN):
        raise SystemExit(f"{case}=FAIL diagnostics={findings} target={matched} control={control}")
    owner = "OWN" if matched == OWN else "FOREIGN"
    print(f"{case}=PASS candidates={len(findings)} target={owner} control=OWN", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-netns", required=True)
    setup(parser.parse_args().parent_netns)

    own = ["pref", str(PREF), "fwmark", MARK, "lookup", str(OWN)]
    selector = ["fwmark", MARK, "to", f"{MATCH}/32"]
    foreign = ["pref", str(PREF), *selector, "lookup", str(FOREIGN)]
    ip(["rule", "add", *own])
    check("BASELINE", [], OWN)

    ip(["rule", "add", *foreign])
    check("EQUAL_OWN_FIRST", [PREF], OWN)
    ip(["rule", "del", *own])
    ip(["rule", "add", *own])
    check("EQUAL_FOREIGN_FIRST", [PREF], FOREIGN)

    ip(["rule", "del", *foreign])
    target = PREF + 50
    priority = PREF - 30
    ip(["rule", "add", "pref", str(target), "fwmark", MARK, "lookup", str(FOREIGN)])
    ip(["rule", "add", "pref", str(priority), *selector, "goto", str(target)])
    check("RESOLVED_GOTO", [priority], FOREIGN)

    ip(["rule", "del", "pref", str(target), "fwmark", MARK, "lookup", str(FOREIGN)])
    check("UNRESOLVED_GOTO", [], OWN)


if __name__ == "__main__":
    main()
