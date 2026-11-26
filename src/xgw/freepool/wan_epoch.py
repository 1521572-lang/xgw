"""Локальный IPv4-маршрут, в контексте которого измерена скорость FreePool."""

from __future__ import annotations

import hashlib
import ipaddress
import json
from uuid import uuid4

from ..config import Config
from ..net import cmd, lan
from ..store import Store

META_KEY = "freepool_speed_wan"
# route get только читает таблицы маршрутизации ядра.
ROUTE_TARGET = "1.1.1.1"


def route_identity(cfg: Config, mark: int | None, runner: cmd.Runner = cmd.run) -> str | None:
    argv = ["ip", "-j", "-4", "route", "get", ROUTE_TARGET]
    if mark is not None:
        argv.extend(("mark", hex(mark)))
    try:
        rows = json.loads(runner(argv, timeout=1.0))
    except (cmd.CommandError, ValueError):
        return None
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        return None
    route = rows[0]
    dev = route.get("dev")
    wan = lan.wan_interface(cfg)
    if (not isinstance(dev, str) or not lan.valid_interface(dev)
            or dev in ("lo", lan.lan_interface(cfg)) or (wan and dev != wan)
            or route.get("type") not in (None, "unicast")):
        return None
    source = route.get("prefsrc", route.get("src"))
    gateway = route.get("gateway")
    if not isinstance(source, str) or (gateway is not None and not isinstance(gateway, str)):
        return None
    try:
        source_ip = str(ipaddress.IPv4Address(source))
        gateway_ip = str(ipaddress.IPv4Address(gateway)) if gateway is not None else ""
    except ipaddress.AddressValueError:
        return None
    data = json.dumps([dev, source_ip, gateway_ip]).encode()
    return hashlib.sha256(data).hexdigest()


class Epoch:
    """Сохраняет поколение маршрута. Возврат на прежний WAN создаёт новое поколение."""

    def __init__(self, store: Store) -> None:
        self.store = store
        self.current: str | None = None
        self._saved: dict | None = None

    def observe(self, identity: str | None) -> None:
        if identity is None:
            self.current = None
            return
        if self._saved is None:
            try:
                saved = json.loads(self.store.get_meta(META_KEY) or "{}")
            except ValueError:
                saved = {}
            self._saved = saved if isinstance(saved, dict) else {}
        epoch = self._saved.get("epoch")
        if self._saved.get("identity") != identity or not isinstance(epoch, str) or not epoch:
            epoch = uuid4().hex
            saved = {"identity": identity, "epoch": epoch}
            self.store.set_meta(META_KEY, json.dumps(saved))
            self._saved = saved
        self.current = epoch
