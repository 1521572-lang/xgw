"""Один ApiClient: аутентификация, свежесть и намерения, подтверждаемые демоном."""
from __future__ import annotations

import time

from xgw.gui import client as api
from xgw.gui import listing, model

from ..core.bridge import VpnUiBridge
from ..core.state import ConnectionState, ServerNode
from ..qt import QtCore, Signal
from .catalog import POOL, catalog
from .overview import WanSample


class GuardedApiClient(api.ApiClient):
    """Проверять свежесть и перед POST из вложенного диалога старой страницы."""

    bridge = None

    def act(self, name, body=None, key=None):
        if self.bridge is not None:
            if self.bridge.stale or (
                self.bridge.vpn_paused and not self._can_restore(name, body or {})
            ):
                self.bridge.show_message("Действие недоступно: проверьте связь и текущий режим.")
                self.bridge.gateway_changed.emit()
                return False
        return super().act(name, body, key)

    def _can_restore(self, name, body):
        view = self.bridge.state["zapret2"]
        job = view.get("job") or {}
        running = job.get("state") in ("queued", "running", "restoring")
        if name == "zapret2/job/cancel":
            return running and bool(job.get("id")) and body.get("id") == job["id"]
        return (
            name == "zapret2/mode"
            and body.get("mode") == "off"
            and view.get("can_off") is True
            and view.get("gateway_route") != "vpn_restoring"
            and not running
            and body.get("expected") == view.get("config_key")
        )


class XgwBridge(VpnUiBridge):
    gateway_changed = Signal()
    wan_changed = Signal(object)
    section_requested = Signal(str)

    def __init__(self, client, parent=None):
        super().__init__(parent)
        self.client = client
        if isinstance(client, GuardedApiClient):
            client.bridge = self
        self.state: dict = {}
        self.received = 0.0
        self.link = api.LINK_OFFLINE
        self.sources, self.entries = [], []
        self.recent: list[tuple[str, str]] = []
        self.active_id = ""
        self._wan = None
        self.pool = None
        self.pool_error = ""
        self.pool_at = 0.0
        self.pool_visible = False
        self.pool_loading = False
        self.pool_generation = 0
        self.pool_session = client.session
        self.pool_selection = None
        self.message = ""
        self.message_until = 0.0
        self.waiting: dict[str, float] = {}
        self.targets: dict[str, dict] = {}
        self.connect_requested.connect(lambda _target: self.power())
        self.disconnect_requested.connect(self.power)
        client.stateReceived.connect(self.on_state)
        client.linkChanged.connect(self.on_link)
        client.busyChanged.connect(lambda _key, _busy: self.render())
        client.actionFinished.connect(self.on_action)
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    @property
    def stale(self):
        return (self.link != api.LINK_OK or not self.received or
                time.monotonic() - self.received > model.STALE_S or model.is_stale(self.state))

    @property
    def busy(self):
        return bool(self.waiting) or any(self.client.actions.busy(key) for key in
                                       ("power", "pin", "unpin", "freepool/pin"))

    @property
    def vpn_paused(self):
        return model.standalone_route(self.state, self.stale) is not None

    @property
    def can_select(self):
        return not self.stale and not self.busy and not self.vpn_paused

    def on_state(self, state):
        self.state, self.received = state, time.monotonic()
        self._sync_pool_selection()
        sample = WanSample.read(state) if not self.stale and self.client.visible else None
        rates = sample.rates(self._wan) if sample else None
        self._wan = sample
        self.wan_changed.emit((sample, rates) if rates else None)
        # POST-ответ не подтверждает режим. Ожидаем следующий снимок демона.
        if not self.stale:
            self._confirm_actions(state)
        self.render(remember=True)

    def _confirm_actions(self, state):
        pin = state.get("pin")
        pool = state.get("free_pool") or {}
        for key in list(self.waiting):
            target = self.targets.get(key, {})
            matched = (
                (key == "power" and (state.get("capture") or {}).get("mode") ==
                ("on" if target.get("on") else "off")) or
                (key == "pin" and (pin or {}).get("tag") == target.get("tag")) or
                (key == "unpin" and "pin" in state and pin is None) or
                (key == "freepool/pin" and "pin" in pool and pool["pin"] == target.get("id")))
            if not self.client.actions.busy(key) and matched:
                self.waiting.pop(key)
                self.targets.pop(key, None)
                self.show_message("Изменение подтверждено состоянием шлюза.")

    def on_link(self, link, text):
        if link == api.LINK_OK and self.link != api.LINK_OK:
            self.message, self.message_until = "", 0
        self.link = link
        if text:
            self.message = text
            self.message_until = 0
        if link != api.LINK_OK:
            self.clear_wan()
        if link == api.LINK_AUTH:
            self.state, self.received = {}, 0
            self.waiting.clear()
            self.targets.clear()
            self.recent.clear()
            self.pool_error = ""
            self.pool_generation += 1
            self.pool = None
            self.pool_at = 0
            self.pool_loading = False
            self.pool_selection = None
        self.render()

    def clear_wan(self):
        self._wan = None
        self.wan_changed.emit(None)

    def on_action(self, key, ok, text):
        if key not in ("power", "pin", "unpin", "freepool/pin"):
            return  # Ответы страниц выводятся в их собственном окне.
        self.show_message("Команда принята; ожидаю состояние шлюза." if ok and key in self.waiting
                          else text)
        if not ok:
            self.waiting.pop(key, None)
            self.targets.pop(key, None)
        self.render()

    def show_message(self, text):
        self.message = text
        self.message_until = time.monotonic() + 8

    def tick(self):
        now = time.monotonic()
        expired = [key for key, deadline in self.waiting.items() if now > deadline]
        for key in expired:
            self.waiting.pop(key)
            self.targets.pop(key, None)
        if expired:
            self.show_message("Нет подтверждения действия от демона. Проверьте состояние шлюза.")
        clear_message = bool(self.message_until and now >= self.message_until)
        if clear_message:
            self.message, self.message_until = "", 0
        if self._wan and (self.stale or now - self.received > 3 * model.POLL_VISIBLE):
            self.clear_wan()
        if self.stale or expired or clear_message:
            self.render()
        if self.pool_visible and self.client.visible:
            self.fetch_pool()

    def send(self, name, body=None):
        if self.stale or self.busy:
            return
        self.waiting[name] = time.monotonic() + 30
        self.targets[name] = body or {}
        if not self.client.act(name, body or {}, key=name):
            self.waiting.pop(name, None)
            self.targets.pop(name, None)
        self.render()

    def power(self):
        power = model.power(self.state, self.stale, acting=self.busy)
        if power.enabled:
            self.send("power", {"on": not power.pressed})

    def select(self, identifier):
        item = next((entry for entry in self.entries if entry.id == identifier), None)
        if self.can_select and item is not None and item.choosable:
            if item.pool:
                self.send("freepool/pin", {"id": identifier.removeprefix("pool:")})
            else:
                self.send("pin", {"tag": identifier, "ttl": "forever"})

    def automatic(self, source):
        if self.can_select:
            self.send("freepool/pin", {"id": ""}) if source == POOL else self.send("unpin")

    def _sync_pool_selection(self):
        selection = listing.pool_selection(self.state)
        session_changed = self.pool_session != self.client.session
        if selection == self.pool_selection and not session_changed:
            return
        self.pool_generation += 1
        self.pool_selection = selection
        self.pool_session = self.client.session
        self.pool_at, self.pool_loading, self.pool_error = 0, False, ""
        if (session_changed or selection is None or
                (self.pool is not None and not listing.pool_matches(self.pool, selection))):
            self.pool = None

    def fetch_pool(self):
        self._sync_pool_selection()
        selection = self.pool_selection
        if (selection is None or self.stale or self.pool_loading or
                (self.pool_at and time.monotonic() - self.pool_at < 30)):
            return
        self.pool_loading = True
        self.pool_at = time.monotonic()
        generation = self.pool_generation

        def done(data, error):
            if generation != self.pool_generation:
                return
            self.pool_loading = False
            if data is None:
                self.pool_error = error or listing.POOL_READ_FAILED
            elif listing.pool_matches(data, selection):
                self.pool, self.pool_error = data, ""
            else:
                self.pool_error = listing.POOL_RESPONSE_MISMATCH
            self.render()

        if not self.client.fetch("pool", "/api/pool", done):
            self.pool_loading = False
            self.pool_at = 0

    def render(self, *, remember=False):
        self.sources, self.entries = catalog(self.state, self.pool)
        nodes = [ServerNode(item.id, item.name, country_code=item.country, protocol="",
                            available=item.choosable or item.chosen) for item in self.entries]
        if nodes != self.servers:
            self.set_server_list(nodes)
        power = model.power(self.state or None, self.stale, acting=self.busy)
        direct = (self.state.get("zapret2") or {}).get("without_vpn")
        tone, _text = model.shield(self.state or None, self.stale)
        if self.stale:
            state = ConnectionState.ERROR
        elif self.busy or "включается" in power.title.lower():
            state = ConnectionState.CONNECTING
        elif power.tone == "bad":
            state = ConnectionState.ERROR
        elif power.pressed and tone == "ok" and not direct:
            state = ConnectionState.CONNECTED
        else:
            state = ConnectionState.DISCONNECTED
        main = model.main_server(self.state) if self.state else None
        self.active_id = ""
        if (state is ConnectionState.CONNECTED and self._confirmed_vpn()
                and not model.pool_house(self.state) and main):
            self.active_id = main.tag
        if remember and self.active_id:
            # Resolve shortcuts against the current catalog. Never store names or credentials.
            current = next((e for e in self.entries if e.id == self.active_id), None)
            if current:
                key = (current.source, current.id)
                self.recent = [key, *(item for item in self.recent if item != key)][:12]
        self.update_connection_state(state, self.active_id or "auto", power.sub)
        self.gateway_changed.emit()

    def _confirmed_vpn(self):
        capture = self.state.get("capture") or {}
        zapret = self.state.get("zapret2") or {}
        return (not self.stale and not self.busy and capture.get("mode") == "on"
                and not capture.get("blocked") and not capture.get("inbound_missing")
                and capture.get("loaded") is not False and not zapret.get("without_vpn")
                and not model.standalone_route(self.state, False)
                and model.shield(self.state, False)[0] == "ok")

    def map_country(self):
        """Страна IP текущего VPN-сервера из подтверждённого состояния."""
        if not self._confirmed_vpn():
            return ""
        state = self.state
        if model.pool_house(state):
            flow = model.pool_flow(state) or {}
            return str(flow.get("endpoint_country") or "").upper()
        main = model.main_server(state)
        servers = state.get("servers") or []
        if main is not None:
            row = next((row for row in servers if row.get("tag") == main.tag), {})
        else:
            selected = [row for row in servers if row.get("selected")]
            # Балансировщик может использовать несколько серверов одновременно.
            row = selected[0] if len(selected) == 1 else {}
        return str(row.get("endpoint_country") or "").upper()

    def close(self):
        self.timer.stop()
        self.client.close()
