"""Сводка главного экрана из подтверждённого API; без сетевых действий и Qt."""
from dataclasses import dataclass

from xgw.gui import listing, model

# The drawer, shortcut bar and embedded navigation describe the same destinations.
SECTION_INFO = {
    "subscriptions": ("Подписки", "Earth", "Добавить, обновить или удалить подписки и ссылки."),
    "servers": ("Серверы", "Servers", "Выбрать сервер, настроить ядра и приоритеты."),
    "devices": ("Устройства", "Globe", "Настроить правила подключения для каждого устройства."),
    "zapret2": ("zapret2", "Bolt", "Выбрать режим и стратегию zapret2."),
    "traffic": ("Трафик", "ArrowsSwitch", "Посмотреть расход трафика по устройствам и выходам."),
    "diagnostics": ("Диагностика", "Sliders", "Проверить сеть и открыть журнал событий."),
    "extra": ("Ещё", "ThreeDotsVertical", "Управлять Tailscale, телефонами и обновлениями ядер."),
}


@dataclass(frozen=True)
class Status:
    text: str
    detail: str
    tone: str = "off"


def zapret_status(state: dict, stale: bool) -> Status:
    if stale:
        return Status("Нет связи", "Состояние zapret2 не подтверждено свежими данными.", "warn")
    view = state.get("zapret2") or {}
    if not view:
        return Status("Нет данных", "Панель не передаёт состояние zapret2.")
    if view.get("fresh") is False:
        return Status("Не подтверждён", "Демон не передал свежие данные zapret2.", "warn")
    phase = view.get("state")
    detail = str(view.get("detail") or view.get("title") or "Состояние ещё не подтверждено.")
    if phase == "active":
        text = "Без VPN" if view.get("without_vpn") else "Обработчик готов"
        # Готовность процесса/маршрута не подтверждает просмотр конкретного видео.
        return Status(text, detail + " Готовность обработчика не подтверждает "
                      "воспроизведение YouTube.", "ok")
    text, tone = {
        "off": ("Выключен", "off"), "fallback": ("Прямой путь отключён", "warn"),
        "error": ("Ошибка обработчика", "bad"), "absent": ("Не установлен", "warn"),
        "blocked": ("Ошибка", "bad"), "pending": ("Применяется", "busy"),
        "preparing": ("Запускается", "busy"), "unknown": ("Не подтверждён", "warn"),
        "compared": ("Сравнение завершено", "off"),
    }.get(phase, ("Не подтверждён", "warn"))
    if phase == "off" and (view.get("mode", "off") != "off"
                           or view.get("engine_mode", "off") != "off"):
        text, tone = "Не используется", "warn"
    return Status(text, detail, tone)


def guard_status(state: dict, stale: bool) -> Status:
    if stale:
        return Status("Нет данных", "Ожидается свежее состояние шлюза.", "warn")
    capture = state.get("capture") or {}
    if capture.get("blocked"):
        return Status("Трафик закрыт", "Шлюз сообщает об активной блокировке трафика.", "bad")
    if capture.get("mode") in ("off", "open"):
        return Status("Прямой доступ", "Перехват выключен или временно снят.", "warn")
    if capture.get("mode") != "on":
        return Status("Не настроена", "Перехват трафика не настроен.")
    if capture.get("fail_mode") == "closed":
        return Status("Закрывать доступ", "При отказе шлюз закрывает доступ в интернет.")
    if capture.get("fail_mode") == "open":
        return Status("Напрямую", "При отказе допускается прямой интернет.", "warn")
    return Status("Нет данных", "Панель не передаёт политику при отказе.")


@dataclass(frozen=True)
class WanSample:
    device: str
    index: int
    timestamp: int
    rx: int
    tx: int

    @classmethod
    def read(cls, state: dict):
        sample = state.get("wan_sample")
        if not isinstance(sample, dict):
            return None
        device = sample.get("device")
        if not isinstance(device, str) or not device:
            return None
        values = [sample.get(key) for key in ("ifindex", "time_ns", "rx", "tx")]
        if not all(type(value) is int and 0 <= value < 2**64 for value in values):
            return None
        if not values[0] or not values[1]:
            return None
        return cls(device, *values)

    def rates(self, previous):
        if previous is None or (self.device, self.index) != (previous.device, previous.index):
            return None
        seconds = (self.timestamp - previous.timestamp) / 1e9
        if not 0 < seconds <= 3 * model.POLL_VISIBLE:
            return None
        if self.rx < previous.rx or self.tx < previous.tx:
            return None
        return (self.rx - previous.rx) * 8 / seconds, (self.tx - previous.tx) * 8 / seconds


@dataclass(frozen=True)
class Overview:
    status: str
    tone: str
    server: str
    source: str
    speed: str = "—"
    rtt: str = "—"
    core: str = "—"
    protocol: str = ""
    subscription: str = ""
    warning: str = ""
    warning_detail: str = ""


def _member_probe_summary(state: dict) -> str:
    members = state.get("members")
    if not isinstance(members, list) or not all(isinstance(row, dict) for row in members):
        return ""
    alive = sum(row.get("alive") is True for row in members)
    dead = sum(row.get("alive") is False for row in members)
    if not (alive or dead):
        return ""
    pending = len(members) - alive - dead
    parts = [f"Отвечают {alive} из {len(members)}."]
    if dead:
        parts.append(f"Не отвечают {dead}.")
    if pending:
        parts.append(f"Без результата {pending}.")
    return " ".join(parts)


def current_server(state: dict) -> tuple[model.MainServer | None, dict]:
    """Resolve the current server against the same exclusions as the catalog."""
    main = model.main_server(state)
    rows = listing.subscription_rows(state)
    if state.get("mobile_lists") is True:
        rows.extend(listing.mobile_rows(state))
    if main is not None:
        row = next((row for row in rows if row.get("tag") == main.tag), None)
        return (main, row) if row is not None else (None, {})
    # A balancer may have several selected members. Only a single eligible
    # row supplies a country when the panel has no explicit main server.
    selected = [row for row in rows if row.get("selected")]
    return None, selected[0] if len(selected) == 1 else {}


def overview(state: dict, stale: bool, busy: bool = False) -> Overview:
    tone, status = model.shield(state or None, stale, acting=busy)
    if stale or not state:
        return Overview(status, tone, "Соединение не подтверждено",
                        "Ждём свежие данные от шлюза")
    capture = state.get("capture") or {}
    zapret = state.get("zapret2") or {}
    if model.standalone_route(state, stale) == "vpn_restoring":
        return Overview(status, tone, "Маршрут не подтверждён",
                        "Ожидается подтверждение маршрута через VPN")
    if capture.get("mode") in ("off", "open"):
        return Overview(status, tone, "Прямое подключение", "VPN-сервер не используется")
    if zapret.get("without_vpn"):
        ready = zapret_status(state, False)
        if busy:
            ready = Status("Ожидается подтверждение режима", "", "busy")
        elif capture.get("blocked") or zapret.get("state") == "blocked":
            ready = Status("Выбранные домены заблокированы", "", "bad")
        elif capture.get("loaded") is False or capture.get("inbound_missing"):
            ready = Status("Обработчик не подтверждён", "", "warn")
        elif zapret.get("state") == "active":
            ready = Status("Обработчик готов · доступность сайтов проверяется отдельно", "", "ok")
        return Overview("zapret2 без VPN", ready.tone, "Домашний адрес · без VPN", ready.text)
    if zapret.get("mode") == "standalone":
        return Overview("Маршрут Standalone не подтверждён", "warn",
                        "Маршрут не подтверждён", zapret_status(state, False).detail)
    if (busy or capture.get("mode") != "on"
            or capture.get("blocked") or capture.get("loaded") is False
            or capture.get("inbound_missing") or tone != "ok"):
        return Overview(status, tone, "Маршрут не подтверждён",
                        "Сведения появятся после подтверждения шлюзом")
    if model.pool_house(state):
        flow = model.pool_flow(state) or {}
        return Overview(status, tone, str(flow.get("server") or "Бесплатный пул"),
                        "Бесплатный пул · автовыбор XGW")
    warning = model.STATES["DEGRADED"][1] if state.get("state") == "DEGRADED" else ""
    warning_detail = _member_probe_summary(state) if warning else ""
    main, row = current_server(state)
    if main is None:
        return Overview(status, tone, "Автовыбор XGW", "Единый активный сервер не указан",
                        warning=warning, warning_detail=warning_detail)
    source = str(row.get("source") or "")
    source = "Отдельная ссылка" if source == "manual" else source
    selection = "Выбран вручную" if main.pinned else "Автовыбор XGW"
    return Overview(status, tone, model.split_flag(main.name)[1],
                    " · ".join(filter(None, (source, selection))),
                    model.mbps_text(main.speed_mbps), model.ms_text(main.rtt_ms),
                    main.core or "—", str(row.get("protocol") or ""),
                    str(row.get("source") or ""), warning=warning, warning_detail=warning_detail)
