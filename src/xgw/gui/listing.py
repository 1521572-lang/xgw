"""Модели нативного окна без Qt. Отображают состояние и отчёты локальной панели XGW."""

from __future__ import annotations

import datetime
import math
import time
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from ..freepool.traffic import FRESH
from ..model import blocked_server_name, subscription_responding
from ..usage import size
from . import model

MANUAL = "manual"  # ui/app.js MANUAL: отдельные ссылки серверов
MOBILE_TITLE = "Мобильный интернет"
MOBILE_CONFIRM = (
    "Разрешить шлюзу автоматически выбирать серверы мобильных списков из всех подписок? "
    "Они могут быстрее расходовать квоту. Отключённые и убранные серверы останутся исключены."
)
POOL_READ_FAILED = "Список серверов не получен"
POOL_RESPONSE_MISMATCH = "Список серверов не соответствует текущей сводке."
POOL_LAST_RECEIVED = "Показан последний полученный список."
VERDICTS = {
    "OK": ("ok", "в порядке"), "SLOW": ("warn", "медленный"),
    "FROZEN": ("bad", "замораживается"), "BODY_RESET": ("bad", "обрывается"),
    "STALL_BEFORE_BODY": ("bad", "не отвечает"), "CONNECT_FAIL": ("bad", "недоступен"),
    "TIMEOUT": ("bad", "тайм-аут"),
}
POOL_VERDICTS = {
    **VERDICTS, "REACHABLE": ("warn", "адрес открыт"), "CLOSED": ("bad", "адрес закрыт"),
    "UNTESTED": ("off", "не проверить"),
}
SKIPS = {
    "label": "группа «Мобильный интернет» отключена для VPN",
    "filter": "не используется: отсеян фильтром имён из config.toml",
    "junk": "не используется: служебная запись подписки",
    "ipv6": "не используется: адрес IPv6",
    "dns": "не используется: имя сервера не находится в DNS — шлюз проверит его снова через "
           "несколько часов или по кнопке «Обновить»",
    "core": "не используется: сервер умеет только sing-box, а он выключен или не установлен",
}
PROFILES = {
    "xray:fragment": "Xray · дробление", "xray:split": "Xray · нарезка",
    "xray:finalmask": "Xray · FinalMask",
    "singbox:default": "sing-box", "singbox:tls_fragment": "sing-box · дробление",
    "singbox:mux_padded": "sing-box · mux",
}
LEVELS = (("high", "Высокий"), ("medium", "Средний"), ("low", "Низкий"))
CORES = (("auto", "Авто"), ("xray", "Xray"), ("sing-box", "sing-box"))
POOL_SOURCES = {
    "vpngate": "VPN Gate", "vpnbook": "VPNBook",
    "igareck": "GitHub igareck (проверены в России)", "mahdibland": "GitHub mahdibland",
}
POOL_STATUS = {
    "SUCCESS": ("ok", "ок"), "PARTIAL": ("warn", "частично"),
    "UNAVAILABLE": ("bad", "недоступен"), "RATE_LIMITED": ("warn", "просит реже"),
    "SCHEMA_CHANGED": ("bad", "формат изменился"), "DISABLED": ("off", "выключен"),
    "RESOURCE_LIMIT": ("bad", "слишком большой ответ"),
}
POOL_PROTOCOLS = {
    "vless": "VLESS", "vmess": "VMess", "trojan": "Trojan", "shadowsocks": "Shadowsocks",
    "hysteria2": "Hysteria2", "tuic": "TUIC", "anytls": "AnyTLS", "sstp": "SSTP",
}
ACTIVE = ("member", "spare", "waiting")


def _dict(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def _list(value: object) -> list:
    return value if isinstance(value, list) else []


def _num(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def stamp(ts: object, now: float) -> str:
    """Время события: сегодня — «14:05», иначе «06.11 14:05» (stamp в ui/app.js)."""
    value = _num(ts)
    if not value:
        return "—"
    try:
        when, today = time.localtime(value), time.localtime(now)
    except (ValueError, OverflowError, OSError):
        return "—"
    clock = time.strftime("%H:%M", when)
    return clock if when[:3] == today[:3] else f"{time.strftime('%d.%m', when)} {clock}"


def ago(ts: object, now: float) -> str:
    """«5 мин назад» (ago в ui/app.js)."""
    value = _num(ts)
    if not value:
        return "—"
    minutes = max(0, int((now - value) // 60))
    if minutes < 1:
        return "только что"
    if minutes < 60:
        return f"{minutes} мин назад"
    if minutes < 48 * 60:
        return f"{minutes // 60} ч назад"
    return f"{minutes // 1440} дн назад"


def gigabytes(value: float) -> str:
    amount = value / 1e9
    return f"{amount:.0f}" if amount >= 100 else f"{amount:.1f}".replace(".", ",")


def source_name(source: str) -> str:
    return "Отдельные ссылки" if source == MANUAL else source or "Без подписки"


def multiplier_text(value: float) -> str:
    return "x" + f"{round(value * 100) / 100:g}".replace(".", ",")


# --- серверы подписок -------------------------------------------------------------------------


@dataclass(frozen=True)
class ServerItem:
    fingerprint: str
    tag: str
    name: str
    flag: str
    code: str
    source: str
    status: str
    tone: str  # точка: ok, warn, bad, off
    tags: tuple[tuple[str, str], ...]  # (тон, текст) меток у имени
    sub: str
    speed: str
    delay: str
    editable: bool  # полный отпечаток есть — отключить, убрать, приоритет можно
    choosable: bool  # «Выбрать» — весь трафик через него
    pinned: bool
    dual: bool  # умеет оба ядра — ядро можно выбрать
    core_pin: str
    priority: str
    measurable: bool  # кнопка замера скорости этого сервера
    measuring: bool


@dataclass(frozen=True)
class Group:
    source: str
    title: str
    count: str
    items: tuple[ServerItem, ...]
    can_enable_all: bool
    can_disable_all: bool


def _same(tag: str, other: object) -> bool:
    """sameServer в ui/app.js: probe-тег и тег сервера — один сервер."""
    if not tag or not isinstance(other, str) or not other:
        return False
    tail = lambda value: value.split("-", 1)[1] if "-" in value else value  # noqa: E731
    return tag == other or tail(tag) == tail(other)


def _tone(row: dict) -> str:
    if row.get("status") == "member":
        alive = row.get("alive")
        return "ok" if alive is True else "bad" if alive is False else "off"
    if row.get("status") == "spare":
        return VERDICTS.get(str(row.get("verdict") or ""), ("off", ""))[0]
    return "off"


def _delay(row: dict) -> str:
    rtt, delay = _num(row.get("rtt_ms")), _num(row.get("delay_ms"))
    status = row.get("status")
    if status == "member" and row.get("alive") is False:
        return "нет ответа"
    parts = [f"RTT {model.ms_text(rtt)}" if rtt is not None else "",
             f"проба {model.ms_text(delay)}" if delay is not None else ""]
    text = " · ".join(part for part in parts if part)
    if text:
        return text
    if status == "member":
        return "жив" if row.get("alive") else "проверяется"
    if status == "spare":
        return VERDICTS.get(str(row.get("verdict") or ""), ("off", "не проверялся"))[1]
    return ""


def _speed_note(row: dict, now: float) -> str:
    if _num(row.get("speed_mbps")) is not None:
        return f" · замер скорости {stamp(row.get('speed_ts'), now)}"
    if row.get("status") == "member" and row.get("alive") is False and not row.get("speed_error"):
        return ""
    return f" · {row['speed_note']}" if row.get("speed_note") else ""


def _extra(row: dict, now: float) -> str:
    text = ""
    if _num(row.get("score")) is not None:
        text += f" · рейтинг {row['score']:.2f}".replace(".", ",")
    esc = _dict(row.get("escalation"))
    if esc:
        since = f" с {stamp(esc.get('ts'), now)}" if esc.get("ts") else ""
        after = f" (после {esc['verdict']})" if esc.get("verdict") else ""
        text += f" · обход{since}: {esc.get('label') or ''}{after}"
    unstable = _num(row.get("unstable_until"))
    if unstable and unstable > now:
        text += f" · нестабилен по ТСПУ: шлюз сам его в работу не ставит до {stamp(unstable, now)}"
    if row.get("closed_ts"):
        text += (f" · адрес закрыт: напрямую не открывается (проверено "
                 f"{stamp(row['closed_ts'], now)}), обход не поможет")
    passive = _num(row.get("speed_passive_mbps"))
    if passive is not None and passive >= 1:
        text += f" · из трафика {model.mbps_text(passive)}"
    return text


def _note(row: dict, main: bool, now: float) -> str:
    status = row.get("status")
    if status == "member":
        dead = ""
        if row.get("alive") is False and row.get("dead_since"):
            dead = f" · не отвечает {ago(row['dead_since'], now).replace(' назад', '')}"
        role = "основной" if main else "в работе"
        return role + _speed_note(row, now) + dead + _extra(row, now)
    if status == "spare":
        role = ("резервный: через него пойдёт трафик, если серверы в работе перестанут отвечать"
                if row.get("reserve") else "запасной")
        checked = f" · проверен {stamp(row['scanned'], now)}" if row.get("scanned") else ""
        return role + checked + _speed_note(row, now) + _extra(row, now)
    if status == "disabled":
        return ("отключён — шлюз сейчас уберёт его из работы" if row.get("pending")
                else "отключён: шлюз к нему не обращается")
    if status == "skipped":
        return SKIPS.get(str(row.get("skip") or ""), "не используется")
    return "включён — шлюз сейчас возьмёт его в работу"


def server_item(row: dict, state: dict) -> ServerItem:
    now = _num(state.get("now")) or time.time()
    pin = _dict(state.get("pin"))
    tag = str(row.get("tag") or "")
    fingerprint = str(row.get("fingerprint") or "")
    status = str(row.get("status") or "")
    pinned = bool(pin) and _same(tag, pin.get("tag"))
    main = bool(row.get("main")) and not (pin and not pin.get("down"))
    tags: list[tuple[str, str]] = []
    if pinned:
        tags.append(("warn", "выбран · не отвечает") if pin.get("down") else
                    ("busy", "выбран вручную"))
    elif main:
        tags.append(("busy", "основной"))
    elif row.get("selected"):
        tags.append(("busy", "выбран"))
    if row.get("reserve"):
        tags.append(("warn" if state.get("state") == "RESERVE" else "off", "резервный"))
    profile = str(row.get("profile") or ("xray:fragment" if row.get("fragment") else ""))
    if profile in PROFILES:
        tags.append(("off", PROFILES[profile]))
    multiplier = _num(row.get("multiplier"))
    if multiplier is not None and multiplier != 1:  # x1 у каждого сервера — шум, не сведения
        tags.append(("off", multiplier_text(multiplier)))
    flag, name = model.split_flag(str(row.get("name") or tag or fingerprint))
    speed = _num(row.get("speed_mbps"))
    live = status in ("member", "spare")
    asked = [str(item) for item in _list(_dict(state.get("busy")).get("speed_one"))]
    probe = "probe-" + tag.split("-", 1)[1] if "-" in tag else ""
    editable = len(fingerprint) == 8 and status != "skipped" and not row.get("mobile_locked")
    return ServerItem(
        fingerprint=fingerprint, tag=tag, name=name, flag=flag, code=model.country_of(tag),
        source=str(row.get("source") or ""), status=status, tone=_tone(row), tags=tuple(tags),
        sub=_note(row, main, now),
        speed=model.mbps_text(speed) if speed is not None and live else "",
        delay=_delay(row), editable=editable,
        choosable=not pinned and bool(tag) and subscription_reply(row, state), pinned=pinned,
        dual=editable and str(row.get("capability") or "dual") == "dual",
        core_pin=str(row.get("core_pin") or "auto"),
        priority=str(row.get("priority") or "medium"),
        measurable=live and bool(tag) and (multiplier or 0) < 100,
        measuring=bool(row.get("speed_queued")) or any(
            key in asked for key in (tag, fingerprint, probe) if key),
    )


def subscription_reply(row: dict, state: dict) -> bool:
    """Recheck legacy panel data locally, including already expired positive results."""
    return (_dict(state.get("xray")).get("ok", True) is True
            and subscription_responding(row, state.get("now"), state.get("updated")))


def subscription_rows(state: dict, key: str = "servers") -> list[dict]:
    """Apply the same exclusions to aliases, device choices and older panel snapshots."""
    banned_ids, banned_tags = set(), set()
    for section in ("servers", "removed", "members", "spares", "mobile_servers"):
        for row in _list(state.get(section)):
            if not isinstance(row, dict):
                continue
            if (section == "mobile_servers" or row.get("mobile") is True
                    or row.get("skip") in ("label", "retained")
                    or blocked_server_name(row.get("name"))
                    or blocked_server_name(row.get("tag"))):
                if row.get("fingerprint"):
                    banned_ids.add(str(row["fingerprint"]))
                if row.get("tag"):
                    banned_tags.add(str(row["tag"]))
    rows = []
    seen = set()
    for row in _list(state.get(key)):
        if not isinstance(row, dict):
            continue
        fp, tag = str(row.get("fingerprint") or ""), str(row.get("tag") or "")
        if (fp in banned_ids or tag in banned_tags or row.get("skip") in ("label", "retained")
                or blocked_server_name(row.get("name"))):
            continue
        source = str(row.get("source") or "")
        if fp and (source, fp) in seen:
            continue
        seen.add((source, fp))
        rows.append(row)
    return rows


def _mobile_sources(state: dict) -> Iterator[tuple[dict, tuple[str, ...]]]:
    for row in _list(state.get("mobile_servers")):
        if not isinstance(row, dict) or row.get("skip") == "retained":
            continue
        sources = _list(row.get("sources")) or [row.get("source")]
        yield row, tuple(dict.fromkeys(src for src in sources if isinstance(src, str) and src))


def _mobile_counts(state: dict) -> Counter[str]:
    # Общий сервер учитывается один раз у каждой подписки, которая его выдала.
    return Counter(name for _, names in _mobile_sources(state) for name in names)


def mobile_rows(state: dict | None, query: str = "") -> list[dict]:
    """Keep the group separate even when its endpoints are allowed for VPN."""
    state = state or {}
    allowed = state.get("mobile_lists") is True
    result = []
    for row, sources in _mobile_sources(state):
        origin = ", ".join(source_name(src) for src in sources)
        name = " · ".join(filter(None, (origin, str(row.get("name") or "Сервер"))))
        if query.strip().casefold() not in name.casefold():
            continue
        if not allowed:
            disabled = row.get("status") == "disabled"
            row = dict(source=row.get("source"),
                       status="disabled" if disabled else "skipped", skip="label",
                       responding=False, fingerprint=row.get("fingerprint"), mobile_locked=True)
        result.append(dict(row, name=name))
    return result


def groups(state: dict | None, query: str = "", *, responding_only: bool = False) -> list[Group]:
    """Фильтр отклика ограничивает серверы внутри каждой настроенной подписки."""
    if not state:
        return []
    rows = subscription_rows(state)
    configured = [sub["name"] for sub in _list(state.get("subscriptions"))
                  if isinstance(sub, dict) and isinstance(sub.get("name"), str) and sub["name"]]
    mobile = _mobile_counts(state)
    sources = dict.fromkeys(configured)
    for item in _list(state.get("sources")):
        sources.setdefault(str(item))
    for row in rows:
        sources.setdefault(str(row.get("source") or ""))
    needle = query.strip().casefold()
    result = []
    for source in sources:
        mine = [row for row in rows if str(row.get("source") or "") == source]
        on = sum(1 for row in mine if row.get("status") in ACTIVE)
        off = sum(1 for row in mine if row.get("status") == "disabled")
        replies = [row for row in mine if subscription_reply(row, state)]
        items = [server_item(row, state) for row in (replies if responding_only else mine)]
        if responding_only and not items and source not in configured:
            continue
        if needle:
            items = [item for item in items if needle in item.name.casefold()
                     or needle in item.code.casefold()]
            if not items:
                continue
        count = f"отвечают {len(replies)} · в каталоге {len(mine)}" if mine else "Серверов нет"
        if mobile[source]:
            if not mine:
                count = "обычных серверов нет"
            count += f" · {MOBILE_TITLE}: {mobile[source]}"
        result.append(Group(
            source=source, title=source_name(source),
            count=count,
            items=tuple(items), can_enable_all=not responding_only and off > 0,
            can_disable_all=not responding_only and on >= 2,
        ))
    return result


def removed(state: dict | None) -> list[tuple[str, str, str]]:
    """Убранные из списка: (отпечаток, имя, подписка)."""
    return [(str(row.get("fingerprint") or ""), str(row.get("name") or ""),
             source_name(str(row.get("source") or "")))
            for row in subscription_rows(state or {}, "removed")]


def selection(state: dict | None) -> tuple[bool, bool, str, str]:
    """(основной сервер включён, замеры идут, пояснение, строка ручного выбора) — renderMain."""
    if not state:
        return False, False, "", ""
    sticky = _dict(state.get("sticky"))
    on = bool(sticky.get("on"))
    unlimited, limited = sticky.get("unlimited_hours") or 0, sticky.get("limited_hours") or 0
    measuring = bool(unlimited or limited)
    pin = _dict(state.get("pin"))
    pinned = bool(pin) and not pin.get("down")
    main = _dict(state.get("main"))
    if not on:
        text = ("Основной сервер выключен: шлюз сам выбирает сервер с наименьшей задержкой и "
                "может менять его каждые полминуты.")
    elif pinned:
        text = ("Пока сервер выбран вручную, основной сервер не выбирается — шлюз выберет его, "
                "когда выбор снимут.")
    elif main:
        speed = _num(main.get("mbps"))
        rate = f" — {model.mbps_text(speed)}" if speed is not None else ""
        basis = "" if main.get("basis") == "speed" else " (скорость ещё не замерена — по задержке)"
        name = model.split_flag(str(main.get("name") or main.get("tag") or ""))[1]
        text = (f"Весь трафик идёт через «{name}»{rate}{basis}. "
                "Шлюз меняет его, если он перестанет отвечать (на сервер той же страны, если "
                "такой есть) или если другой сервер окажется заметно быстрее.")
    else:
        text = ("Весь трафик пойдёт через самый быстрый сервер в работе — шлюз выберет его, как "
                "только серверы ответят.")
    if measuring:
        every = lambda hours: f"раз в {hours} ч" if hours else "не замеряются"  # noqa: E731
        text += (f" Скорость замеряется фоном: серверы в работе — {every(unlimited)}, "
                 f"лимитированные — {every(limited)}, x100 — не замеряются.")
    note = ""
    if pin:
        rows = {str(row.get("tag")): row for row in _list(state.get("servers"))
                if isinstance(row, dict)}
        found = next((row for tag, row in rows.items() if _same(tag, pin.get("tag"))), {})
        name = model.split_flag(str(found.get("name") or pin.get("name") or pin.get("tag")))[1]
        now = _num(state.get("now")) or time.time()
        until = f" до {stamp(pin['until'], now)}" if pin.get("until") else ""
        note = (f"Выбранный вручную «{name}» не отвечает — трафик идёт через серверы, выбранные "
                "автоматически. Когда он снова ответит, шлюз вернётся к нему." if pin.get("down")
                else f"Выбран вручную «{name}»{until}: весь трафик идёт через него. "
                     "«Автовыбор» вернёт выбор шлюзу.")
    return on, measuring, text, note


def notes(state: dict | None) -> list[str]:
    """Ожидание проверки и предупреждения над списком серверов."""
    if not state:
        return []
    found = [model.capital(str(state.get(key) or "")) for key in ("stranded", "class_warning")]
    scan_wait = state.get("scan_wait")
    if (state.get("busy") or {}).get("scan") and isinstance(scan_wait, str):
        found.append(scan_wait)
    if any((row.get("priority") or "medium") != "medium"
           for row in _list(state.get("servers")) if isinstance(row, dict)):
        found.append("Приоритет — вес в рейтинге сервера: «высокий» ×1,45, «низкий» ×0,65.")
    return [text for text in found if text]


# --- бесплатный пул -------------------------------------------------------------------------


@dataclass(frozen=True)
class PoolItem:
    id: str
    source: str
    name: str
    tags: tuple[tuple[str, str], ...]
    tone: str
    value: str
    speed: str
    sub: str
    rank: int  # 0 сейчас через, 1 в работе, 2 допущен, 3 рабочий, 4 не прошёл, 5 не проверен
    choosable: bool
    pinned: bool
    country: str = ""
    reply_ms: float | None = None
    speed_mbps: float | None = None


@dataclass(frozen=True)
class PoolGroup:
    source: str
    title: str
    status: tuple[str, str]
    count: str
    note: str
    items: tuple[PoolItem, ...] = field(default_factory=tuple)
    replies: int = 0
    total: int = 0


def pool_selection(state: dict | None) -> tuple[str, str, float] | None:
    pool = _dict((state or {}).get("free_pool"))
    mode = str(pool.get("mode") or "off")
    summary = _dict(pool.get("summary"))
    if mode == "off" or not summary:
        return None
    return mode, str(summary.get("region") or ""), _num(summary.get("computed_at")) or 0


def pool_matches(data: dict, selection: tuple[str, str, float]) -> bool:
    mode, region, _ = selection
    return (data.get("mode") == mode and (not region or data.get("region") == region)
            and isinstance(data.get("servers"), list))


def pool_summary(state: dict | None) -> tuple[str, str, str]:
    """(режим off/observe/on, текст сводки, строка трафика устройств)."""
    pool = _dict((state or {}).get("free_pool"))
    mode = str(pool.get("mode") or "off")
    summary = _dict(pool.get("summary")) if mode != "off" else {}
    if not summary:
        text = ("Наблюдение включено: первый опрос источников — в ближайшую минуту." if
                mode != "off" else
                "Альтернативный режим: бесплатные серверы (списки GitHub, VPN Gate, VPNBook) "
                "вместо подписки. Наблюдение собирает их списки через подписку и проверяет "
                "серверы, а трафик идёт как прежде — через подписку.")
        return mode, text, ""
    regions = ", ".join(f"{name} {count}" for name, count in
                        _dict(summary.get("by_region")).items())
    head = "Весь дом через бесплатные серверы" if mode == "on" else "Наблюдение"
    text = (f"{head} (регион {summary.get('region') or '—'}): найдено {summary.get('found') or 0}, "
            f"проверено {summary.get('checked') or 0}, пригодно {summary.get('ready') or 0}"
            + (f" ({regions})" if regions else "")
            + f". Трафик проверок за сутки — {summary.get('spent_mb') or 0} из "
              f"{summary.get('budget_mb') or 0} МБ.")
    return mode, text, _flow_text(_dict(summary.get("traffic")))


def _flow_text(flow: dict) -> str:
    if not flow:
        return ""
    names = "весь дом" if flow.get("all") else f"устройств: {len(_list(flow.get('devices')))}"
    if flow.get("closed"):
        why = "все серверы пула молчат" if flow.get("members") else "допущенных серверов нет"
        return f"Через бесплатные серверы: {names} — закрыто: {why}."
    speed = _num(flow.get("mbps"))
    rate = f", {model.mbps_text(speed)}" if speed is not None else ""
    country = f" ({flow['country']})" if flow.get("country") else ""
    return (f"Через бесплатные серверы: {names} — сервер «{flow.get('server') or '?'}»{country}"
            f"{rate}, задержка {flow.get('delay_ms') or 0} мс; живых {flow.get('alive') or 0} из "
            f"{flow.get('members') or 0}.")


def _works(row: dict) -> bool:
    return row.get("verdict") in ("OK", "SLOW")


def _pool_verdict(row: dict) -> tuple[str, str]:
    if not row.get("verdict"):
        return "off", "не проверялся"
    return POOL_VERDICTS.get(str(row["verdict"]),
                             ("bad", "отказ туннеля" if row.get("backend") == "sstp" else "отказ"))


def _positive(value: object) -> float | None:
    number = _num(value)
    return number if number and number > 0 and math.isfinite(number) else None


def _recent(at: object, now: float | None, limit: float) -> bool:
    stamp_s = _positive(at)
    return now is not None and stamp_s is not None and 0 <= now - stamp_s <= limit


def _pool_reply(row: dict, live: dict | None, fresh: bool, now: float | None) -> float | None:
    """Общее правило Qt и poolReplies веб-панели. Ответ не даёт допуска к трафику."""
    if live is not None:
        if live.get("alive") is not True:
            return None
        if fresh and (delay := _positive(live.get("delay_ms"))) is not None:
            return delay
    if _works(row) and _recent(row.get("checked_at"), now, FRESH):
        return _positive(row.get("delay_ms"))
    return None


def _pool_item(row: dict, live: dict | None, current: bool, state: dict,
               reply: float | None) -> PoolItem:
    now = _num(state.get("now")) or time.time()
    pool = _dict(state.get("free_pool"))
    flow = model.pool_flow(state) or {}
    pinned = bool(row.get("id")) and row.get("id") == (pool.get("pin") or "")
    tags: list[tuple[str, str]] = []
    if pinned:
        tags.append(("warn", "выбран · не отвечает") if flow.get("manual") == "down" else
                    ("busy", "выбран вручную"))
    if current:
        tags.append(("busy", "сейчас через"))
    elif live:
        tags.append(("busy", "в работе"))
    elif not row.get("why"):
        tags.append(("ok", "допущен"))
    protocol = POOL_PROTOCOLS.get(str(row.get("protocol") or ""), str(row.get("protocol") or ""))
    tags.append(("off", f"{protocol} · sing-box" if row.get("backend") == "sing-box" else protocol))
    if row.get("country"):
        tags.append(("off", row["country"] if row.get("egress") else
                     f"{row['country']} по каталогу"))
    verdict_tone, verdict = _pool_verdict(row)
    if reply is not None:
        tone = "ok" if live and _positive(live.get("delay_ms")) else verdict_tone
        value = model.ms_text(reply)
    elif live:
        alive = live.get("alive") is True
        tone, value = ("ok", "жив") if alive else ("bad", "нет ответа")
    else:
        tone, value = ("off", "нет свежего замера") if _works(row) else (verdict_tone, verdict)
    speed = _positive((live or {}).get("mbps"))
    failed = bool(row.get("checked_at")) and not _works(row)
    parts = []
    if current:
        parts.append("через него сейчас идут устройства")
    elif live:
        parts.append("в работе у устройств: подхватит трафик, если текущий перестанет отвечать")
    elif not row.get("why"):
        parts.append("допущен к трафику устройств")
    elif not failed:
        parts.append(str(row["why"]))
    if row.get("checked_at"):
        checked = f"проверен {stamp(row['checked_at'], now)}"
        if failed:
            code = "" if row.get("verdict") in POOL_VERDICTS else f" ({row.get('verdict')})"
            error = f": {row['error']}" if row.get("error") else ""
            checked += f" — {verdict}{code}{error}"
        parts.append(checked)
        nxt = _num(row.get("next_at"))
        parts.append(f"перепроверка не раньше {stamp(nxt, now)}" if nxt and nxt > now
                     else "ждёт перепроверки")
    rank = (0 if current else 1 if live else 2 if not row.get("why") else
            3 if _works(row) else 4 if row.get("checked_at") else 5)
    return PoolItem(
        id=str(row.get("id") or ""), source=str(row.get("source") or ""),
        name=str(row.get("name") or ""), tags=tuple(tags), tone=tone, value=value,
        speed=model.mbps_text(speed) if speed is not None else "", sub=" · ".join(parts),
        rank=rank, choosable=not row.get("why") and bool(flow) and not pinned, pinned=pinned,
        country=str(row.get("country") or "").upper()[:2],
        reply_ms=reply, speed_mbps=speed,
    )


def pool_groups(state: dict | None, pool: dict | None, query: str = "", *,
                responding_only: bool = False) -> list[PoolGroup]:
    """Счётчики относятся ко всему каталогу. Поиск и фильтр работают до создания карточек."""
    summary = _dict(_dict((state or {}).get("free_pool")).get("summary"))
    flow = _dict(summary.get("traffic"))
    live = [item for item in _list(flow.get("servers")) if isinstance(item, dict)]
    known = {str(item.get("id") or ""): item for item in _list(summary.get("sources"))
             if isinstance(item, dict)}
    sources: dict[str, list[dict]] = {key: [] for key in known}
    for row in _list((pool or {}).get("servers")):
        if isinstance(row, dict) and not blocked_server_name(row.get("name")):
            sources.setdefault(str(row.get("source") or ""), []).append(row)
    needle = query.strip().casefold()
    now = _positive((state or {}).get("now"))
    fresh = _recent((state or {}).get("updated"), now, model.STALE_S)
    result = []
    for source, rows in sources.items():
        src = known.get(source, {})
        items = []
        replies = 0
        for row in rows:
            hit = next((item for item in live if item.get("id")
                        and str(row.get("id") or "").startswith(str(item["id"]))), None)
            reply = _pool_reply(row, hit, fresh, now)
            replies += int(reply is not None)
            if responding_only and reply is None:
                continue
            if (needle and needle not in str(row.get("name") or "").casefold()
                    and needle not in str(row.get("country") or "").casefold()):
                continue
            if not fresh:
                hit = None
            current = bool(hit and hit.get("tag") and not flow.get("closed")
                           and hit.get("tag") == flow.get("tag"))
            item = _pool_item(row, hit, current, state or {}, reply)
            rank = 0 if responding_only else item.rank
            delay = reply if responding_only else _positive(row.get("delay_ms"))
            key = rank, delay or math.inf, -(_positive(row.get("checked_at")) or 0)
            items.append((key, item))
        items.sort(key=lambda pair: pair[0])
        checked = sum(1 for row in rows if row.get("checked_at"))
        admitted = sum(1 for row in rows if not row.get("why"))
        status = str(src.get("status") or "")
        note = (f"Список от {stamp(src['retrieved_at'], now or time.time())}"
                if src.get("retrieved_at")
                else "Списка ещё нет")
        note += (" · список устарел" if src.get("stale") else "") + (
            f" · {src['detail']}" if src.get("detail") else "")
        result.append(PoolGroup(
            source=source, title=POOL_SOURCES.get(source, source),
            status=POOL_STATUS.get(status, ("off", status if status != "—" else "")),
            count=(f"допущено {admitted} · проверено {checked} из {len(rows)}" if rows
                   else "серверов нет"),
            note=note, items=tuple(item for _, item in items), replies=replies, total=len(rows),
        ))
    return result


# --- подписки ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class SubItem:
    name: str
    managed: bool
    tags: tuple[tuple[str, str], ...]
    sub: str
    error: str
    quota: str
    share: float | None  # доля израсходованной квоты 0…1; None — без лимита
    expired: bool
    user_agent: str
    headers: dict
    http: bool = False
    allow_http: bool = False


def subscriptions(state: dict | None) -> list[SubItem]:
    now = _num((state or {}).get("now")) or time.time()
    mobile = _mobile_counts(state or {})
    result = []
    for sub in _list((state or {}).get("subscriptions")):
        if not isinstance(sub, dict):
            continue
        tags = []
        if not sub.get("secure"):
            tags.append(("warn", "http, без шифрования"))
        if not sub.get("managed"):
            tags.append(("off", "из config.toml"))
        fetched = f"обновлена {ago(sub['fetched'], now)}" if sub.get("fetched") else \
            "ещё не получена"
        quota = _dict(sub.get("quota"))
        share, text, expired = None, "", False
        if quota:
            used = (_num(quota.get("upload")) or 0) + (_num(quota.get("download")) or 0)
            total = _num(quota.get("total")) or 0
            text = (f"Израсходовано {gigabytes(used)} ГБ из {gigabytes(total)} ГБ, осталось "
                    f"{gigabytes(max(0, total - used))} ГБ" if total else
                    f"Безлимитная · израсходовано {gigabytes(used)} ГБ")
            expire = _num(quota.get("expire"))
            if expire:
                text += f" · до {time.strftime('%d.%m.%Y', time.localtime(expire))}"
                expired = expire < now
            share = min(1.0, used / total) if total else None
        elif sub.get("fetched"):
            text = "Безлимитная: лимит трафика подписка не сообщает"
        name = str(sub.get("name") or "")
        count = f"серверов: {sub.get('servers') or 0}"
        if mobile[name]:
            count = f"обычных серверов: {sub.get('servers') or 0} · {MOBILE_TITLE}: {mobile[name]}"
        result.append(SubItem(
            name=name, managed=bool(sub.get("managed")), tags=tuple(tags),
            sub=f"{sub.get('host') or '—'} · {count} · {fetched}",
            error=f"Не обновилась: {sub['error']}" if sub.get("error") else "",
            quota=text, share=share, expired=expired,
            user_agent=str(sub.get("user_agent") or ""), headers=_dict(sub.get("headers")),
            http=sub.get("http") is True, allow_http=sub.get("allow_http") is True,
        ))
    return result


def hidden(state: dict | None) -> list[tuple[str, str]]:
    """Подписки config.toml, убранные в окне или панели (п. 337): (имя, адрес под маской)."""
    return [(str(item.get("name") or ""), str(item.get("host") or "—"))
            for item in _list((state or {}).get("hidden_subscriptions"))
            if isinstance(item, dict) and item.get("name")]


def links(state: dict | None) -> list[tuple[str, str, bool]]:
    """Отдельные ссылки серверов: (id, подпись, можно ли убрать из панели)."""
    return [(str(link.get("id") or ""), str(link.get("label") or ""), bool(link.get("managed")))
            for link in _list((state or {}).get("links")) if isinstance(link, dict)]


def parse_headers(text: str) -> dict[str, str]:
    """Заголовки подписки из поля «Name: Value» по строке (editSubscription в ui/app.js)."""
    found: dict[str, str] = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip():
            found[key.strip()] = value.strip()
    return found


@dataclass(frozen=True)
class DeviceItem:
    mac: str
    ip: str
    name: str
    status: str
    bypass: bool
    locked: bool
    offline: bool
    kernel: bool
    route: str
    choices: tuple[tuple[str, str], ...]


def devices(state: dict | None) -> list[DeviceItem]:
    """Устройства и допустимые серверы из того же снимка, что у браузерной панели."""
    state = state or {}
    if not _dict(state.get("lan")).get("interface"):
        return []
    pool = _dict(state.get("free_pool"))
    mode = pool.get("mode", "off")
    flow = _dict(_dict(pool.get("summary")).get("traffic"))
    closed = mode == "off" or bool(flow.get("closed"))
    choices = {"": "Сервер: авто"}
    if mode != "off":
        choices["pool"] = "Бесплатные серверы"
    for row in subscription_rows(state) + mobile_rows(state):
        fingerprint = row.get("fingerprint")
        if (not isinstance(fingerprint, str) or not fingerprint
                or not subscription_reply(row, state)):
            continue
        name = str(row.get("name") or "Сервер без имени")
        price = _num(row.get("multiplier"))
        choices[fingerprint] = f"{name} · лимит ×{price:g}" if price else name
    result: list[DeviceItem] = []
    for row in _list(state.get("devices")):
        row = _dict(row)
        mac = row.get("mac")
        if not isinstance(mac, str) or not mac:
            continue
        bypass, offline = bool(row.get("bypass")), bool(row.get("offline"))
        locked = bypass and not row.get("managed")
        route = str(row.get("route") or "")
        options = dict(choices)
        if route == "pool" and route not in options:
            options[route] = "Бесплатные серверы (пул выключен)"
        elif route not in options:
            options[route] = "Выбранный сервер недоступен"
        if bypass:
            status = "Мимо VPN · задано в config.toml" if locked else "Мимо VPN"
        elif mode == "on" or route == "pool":
            status = "Бесплатные серверы"
            if closed:
                status += " · зарубежные сайты закрыты"
        elif route and row.get("route_down"):
            status = "Свой сервер недоступен · через основной"
        else:
            status = "Свой сервер" if route else "Через VPN · автовыбор"
        if offline:
            status += " · не в сети"
        result.append(DeviceItem(
            mac, str(row.get("ip") or ""), str(row.get("name") or "Без имени"), status,
            bypass, locked, offline, bool(row.get("kernel")), route, tuple(options.items()),
        ))
    return result


@dataclass(frozen=True)
class TrafficRow:
    name: str
    down: str
    up: str
    detail: str = ""


@dataclass(frozen=True)
class TrafficReport:
    period: str
    total: TrafficRow
    devices: tuple[TrafficRow, ...]
    exits: tuple[TrafficRow, ...]


def traffic_report(data: dict, days: int) -> TrafficReport:
    """Данные /api/traffic, в единицах браузерной панели и команды xgw traffic."""
    if data.get("days") != days:
        raise ValueError("другой период")
    if not isinstance(data.get("devices"), list) or not isinstance(data.get("subscriptions"), list):
        raise ValueError("неполный список трафика")
    since = datetime.date.fromisoformat(data["since"]).strftime("%d.%m.%Y")
    period = f"Сегодня, {since}" if days == 1 else f"За {days} дней, с {since}"

    def format_bytes(value: object) -> str:
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("недопустимый счётчик трафика")
        return size(value)

    def row(name: str, item: dict, detail: str = "") -> TrafficRow:
        return TrafficRow(
            str(name), format_bytes(item["down"]), format_bytes(item["up"]), str(detail),
        )

    devices = tuple(row(item.get("name") or "Без имени", item, item.get("ip") or "")
                    for item in data["devices"])
    exits = []
    for item in data["subscriptions"]:
        quota = item.get("quota")
        detail = ""
        if quota is not None:
            detail = (f"Учтено ≈ {format_bytes(item['billed'])} · по данным подписки "
                      f"{format_bytes(quota['used'])} из {format_bytes(quota['total'])}")
            if quota.get("expire"):
                detail += " · до " + time.strftime("%d.%m.%Y", time.localtime(quota["expire"]))
        exits.append(row(source_name(item["name"]), item, detail))
    pool = data["pool"]
    if pool["up"] or pool["down"]:
        exits.append(row("Бесплатные серверы", pool))
    exits.append(row("Напрямую (мимо VPN)", data["direct"]))
    if data.get("wan") is not None:
        exits.append(row("Всего через провайдера (WAN)", data["wan"],
                         "Включая служебный трафик VPN"))
        exits.append(row("Шлюз и служебное", data["gateway"], "WAN за вычетом устройств"))
    return TrafficReport(period, row("Устройства · всего", data["devices_total"]),
                         devices, tuple(exits))


CHECK_LEVELS = {"OK": "В порядке", "WARN": "Внимание", "FAIL": "Ошибка"}
EVENT_KINDS = {
    "capture": "Перехват", "apply": "Конфиг", "config": "Конфиг",
    "rotation": "Замена", "rollback": "Откат", "pin": "Выбор сервера", "panel": "Панель",
    "subscription": "Подписка", "cores": "Обновление ядер", "netcheck": "Проверка сети",
    "tailscale": "Tailscale", "freepool": "Бесплатные серверы", "youtube": "YouTube",
}


def network_checks(state: dict) -> list[tuple[str, str]]:
    rows = []
    for check in _list(_dict(state.get("netcheck")).get("checks")):
        check = _dict(check)
        if not check.get("name"):
            continue
        level = CHECK_LEVELS.get(str(check.get("level")), "Неизвестно")
        detail = "\n".join(str(check[key]) for key in ("text", "advice") if check.get(key))
        rows.append((f"{check['name']} · {level}", detail))
    return rows


def recent_events(state: dict, now: float) -> list[tuple[str, str]]:
    rows = []
    for event in _list(state.get("events")):
        event = _dict(event)
        if not event.get("detail"):
            continue
        kind = str(event.get("kind") or "Событие")
        rows.append((f"{stamp(event.get('ts'), now)} · {EVENT_KINDS.get(kind, kind)}",
                     str(event["detail"])))
    return rows


def https_link(value: object) -> str:
    """Кнопка внешнего входа принимает только HTTPS без учётных данных в URL."""
    if not isinstance(value, str) or not value or any(
        not char.isprintable() or char.isspace() or char == "\\" for char in value
    ):
        return ""
    try:
        url = urlsplit(value)
        port = url.port
        if url.scheme == "https" and url.hostname and url.username is None and port != 0:
            return value
    except ValueError:
        pass
    return ""


def qr_rows(value: object) -> tuple[str, ...]:
    rows = _list(value)
    count = len(rows)
    if 21 <= count <= 177 and (count - 21) % 4 == 0 and all(
        isinstance(row, str) and len(row) == count and set(row) <= {"0", "1"} for row in rows
    ):
        return tuple(rows)
    return ()
