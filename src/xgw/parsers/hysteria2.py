"""hysteria2:// и hy2:// — сервер, который ведёт sing-box.

В Xray 26.10.10 hysteria2-outbound'а нет (проверено: «unknown config id: hysteria2»), поэтому узел
описывается только для sing-box (generator/singbox.py). Поддержаны obfs salamander и gecko,
смена портов, интервал смены портов и ограничения скорости upmbps/downmbps.
"""

from __future__ import annotations

import re

from .common import ParseError, RawServer
from .sblink import duration_ns, host_ports, mbps, port_ranges, single, spec, split_link, tls_block

_HOP_INTERVAL = ("10s", 10_000_000_000)
_HOP_INTERVAL_MAX = "30s"
_HOP_MIN_NS = 5_000_000_000  # The minimum enforced by sing-quic when opening a hopping connection.
_SECONDS = re.compile(r"[0-9]+(?:\.[0-9]+)?")


def _hop_duration(query: dict[str, list[str]], parameter: str) -> tuple[str, int] | None:
    values = (*query.get(parameter, ()), *query.get(parameter.replace("-", "_"), ()))
    result = None
    for value in values:
        text = value.strip()
        if _SECONDS.fullmatch(text):
            text += "s"
        ns = duration_ns(text)
        if ns is None or ns < _HOP_MIN_NS:
            raise ParseError(f"hysteria2: {parameter} должен быть интервалом от 5 с")
        if result is not None and result[1] != ns:
            raise ParseError(f"hysteria2: заданы разные значения {parameter}")
        result = result or (text, ns)
    return result


def parse(link: str) -> RawServer:
    userinfo, hostport, _path, query, name = split_link(link, "hysteria2")
    host, port, ranges = host_ports(hostport, "hysteria2", default_port=443)
    password = userinfo
    if not password:
        raise ParseError("hysteria2: нет пароля")
    warnings: list[str] = []
    if single(query, "mport"):
        ranges = [*ranges, *port_ranges(single(query, "mport"), "hysteria2")]
    body: dict = {
        "type": "hysteria2", "server": host, "server_port": port, "password": password,
        "tls": tls_block(host, query, warnings, "hysteria2", alpn=("h3",)),
    }
    if ranges:
        body["server_ports"] = list(dict.fromkeys(ranges))
        interval = _hop_duration(query, "hop-interval")
        maximum = _hop_duration(query, "hop-interval-max")
        minimum = interval or min(_HOP_INTERVAL, maximum or _HOP_INTERVAL, key=lambda span: span[1])
        body["hop_interval"] = minimum[0]
        if maximum is not None:
            if maximum[1] < minimum[1]:
                raise ParseError("hysteria2: hop-interval-max меньше hop-interval")
            body["hop_interval_max"] = maximum[0]
        elif interval is None:
            body["hop_interval_max"] = _HOP_INTERVAL_MAX
    elif any(key.replace("_", "-") in ("hop-interval", "hop-interval-max") for key in query):
        warnings.append("hysteria2: интервалы смены порта пропущены, список портов пуст")
    obfs = single(query, "obfs").lower()
    if obfs:
        if obfs not in ("salamander", "gecko"):
            raise ParseError("hysteria2: поддержаны obfs salamander и gecko")
        obfs_password = single(query, "obfs-password")
        if not obfs_password:
            raise ParseError(f"hysteria2: obfs={obfs} без obfs-password")
        body["obfs"] = {"type": obfs, "password": obfs_password}
    up = mbps(single(query, "upmbps") or single(query, "up"))
    down = mbps(single(query, "downmbps") or single(query, "down"))
    if up:
        body["up_mbps"] = up
    if down:
        body["down_mbps"] = down
    return RawServer(
        name=name or f"{host}:{port}",
        protocol="hysteria2",
        address=host,
        port=port,
        credential=password,
        transport="udp/none",
        outbound={},
        warnings=warnings,
        singbox=spec(body),
    )
