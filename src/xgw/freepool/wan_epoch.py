"""Идентичность WAN и сохранённое поколение контекста замеров FreePool."""

from __future__ import annotations

import hashlib
import ipaddress
import json
import threading
from urllib.parse import urlsplit
from uuid import uuid4

from .. import fetch
from ..config import Config
from ..net import cmd, lan
from ..store import Store

META_KEY = "freepool_speed_wan"
POLICY_META_KEY = "freepool_speed_policy"
# route get только читает таблицы маршрутизации ядра.
ROUTE_TARGET = "1.1.1.1"
PUBLIC_INTERVAL = 15 * 60.0
TRACE_LIMIT = 4096


def public_identity(cfg: Config, mark: int | None, route: str,
                    cancel: threading.Event | None = None) -> str | None:
    """Отпечаток публичного IPv4 из маркированной HTTPS-пробы провайдера."""
    url = cfg.probe.trace_url.strip()
    if not mark or not url.startswith("https://"):
        return None
    try:
        parts = urlsplit(url)
        resolvers = cfg.dns.resolvers
        if not parts.hostname or parts.username is not None or not fetch.encrypted(resolvers):
            return None
        reply = fetch.fetch_url(
            url, mark=mark, timeout=4.0, retries=0, bootstrap=resolvers, strict_dns=True,
            headers={"User-Agent": cfg.probe.user_agent}, cancel=cancel, max_body=TRACE_LIMIT,
        )
        if reply.status != 200 or reply.url != url:
            return None
        found = [line[3:].strip() for line in reply.body.splitlines() if line.startswith(b"ip=")]
        if len(found) != 1:
            return None
        ip = ipaddress.IPv4Address(found[0].decode("ascii"))
        if not ip.is_global or fetch.is_bogon(str(ip)):
            return None
        peer = str(ipaddress.IPv4Address(reply.address))
        if route_identity(cfg, mark, destination=peer) != route:
            return None
    except (ValueError, fetch.FetchError, fetch.Cancelled):
        return None
    return hashlib.sha256(b"xgw-wan-v4:" + ip.packed).hexdigest()


def route_identity(
    cfg: Config, mark: int | None, runner: cmd.Runner = cmd.run, *, destination: str = ROUTE_TARGET,
) -> str | None:
    argv = ["ip", "-j", "-4", "route", "get", destination]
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
    """Сохраняет поколение контекста. Возврат к прежнему значению создаёт новое поколение."""

    def __init__(self, store: Store, *, key: str = META_KEY) -> None:
        self.store = store
        self.key = key
        self.current: str | None = None
        self._saved: dict | None = None

    def observe(self, identity: str | None) -> None:
        if identity is None:
            self.current = None
            return
        if self._saved is None:
            try:
                saved = json.loads(self.store.get_meta(self.key) or "{}")
            except ValueError:
                saved = {}
            self._saved = saved if isinstance(saved, dict) else {}
        epoch = self._saved.get("epoch")
        if self._saved.get("identity") != identity or not isinstance(epoch, str) or not epoch:
            epoch = uuid4().hex
            saved = {"identity": identity, "epoch": epoch}
            self.store.set_meta(self.key, json.dumps(saved))
            self._saved = saved
        self.current = epoch

    def confirm_public(self, expected: str, route: str, identity: str) -> None:
        """Учитывать адрес только для того поколения и маршрута, где был запрос."""
        if self.current != expected or self._saved is None or self._saved["identity"] != route:
            return
        if self._saved.get("public") == identity:
            return
        # Первая подтверждённая проба тоже начинает поколение: старые замеры без
        # подтверждения адреса остаются в истории.
        epoch = uuid4().hex
        saved = {**self._saved, "epoch": epoch, "public": identity}
        self.store.set_meta(self.key, json.dumps(saved))
        self._saved, self.current = saved, epoch
