"""Монитор bootstrap-DNS (0.1.18, ТЗ R4a).

Bootstrap-DNS разрешает имена мимо VPN: адреса подписок, доменов серверов, GitHub для
обновления ядер, проверку провайдера. До 0.1.18 резолверов было три, и об их отказе шлюз
молчал, пока не переставали обновляться подписки. Теперь к dns.bootstrap добавлены
dns.bootstrap_extra — шифрованные DoH у других операторов и на нестандартном порту, — а
демон раз в dns.bootstrap_check_minutes проверяет каждый резолвер отдельно. Не отвечает
часть — событие-предупреждение; не отвечает ни один — событие с уведомлением; итог
последней проверки видят `xgw diag` и `xgw status`.

Сам резолвер (fetch.resolve_domain) недавно не ответивший адрес пробует последним — монитор
лишь говорит об этом человеку. Путь и формат запроса DoH лежат внутри TLS: DPI видит только
адрес и порт (имени сайта у DoH по IP нет вовсе), поэтому разнообразие даёт именно другой
оператор, другой адрес и другой порт (ASSUMPTIONS, п. о 0.1.18).
"""

from __future__ import annotations

import json
import threading
import time
from urllib.parse import urlsplit

from .. import fetch
from ..config import Config

META = "bootstrap_health"  # ключ в базе состояния: итог последней проверки


def name_to_check(cfg: Config) -> str:
    """Имя для проверки резолверов — из адресов конфигурации (probe.url, подписки): лишних
    запросов к чужим именам XGW не делает."""
    candidates = [cfg.probe.url, *(sub.url for sub in cfg.subscriptions)]
    for url in candidates:
        host = urlsplit(url).hostname or ""
        if host and not host.replace(".", "").isdigit() and ":" not in host:
            return host
    return ""


def label(entry: str) -> str:
    """Резолвер для журнала и diag: схема, адрес и порт, без пути (в пути DoH у некоторых
    служб — личный идентификатор)."""
    try:
        parts = urlsplit(entry)
        if parts.scheme in ("https", "udp", "tls") and parts.hostname:
            host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname
            port = f":{parts.port}" if parts.port is not None else ""
            return f"{parts.scheme}://{host}{port}"
    except ValueError:
        pass
    return "DNS"


def check_all(
    cfg: Config, *, mark: int | None, cancel: threading.Event | None = None,
    clock=time.monotonic,
) -> list[dict]:
    """Каждый резолвер по отдельности: {"entry", "ok", "ms", "error"}. Остановка демона
    (cancel) прерывает проверку — непроверенные резолверы в итог не попадают."""
    name = name_to_check(cfg)
    if not name:
        return []
    results: list[dict] = []
    entries = cfg.dns.resolvers
    if name != urlsplit(cfg.probe.url).hostname:
        # Имя подписки нельзя передавать через открытый DNS даже для мониторинга.
        entries = fetch.encrypted(entries)
    for entry in entries:
        if cancel is not None and cancel.is_set():
            break
        started = clock()
        try:
            kwargs = {"cancel": cancel} if cancel is not None else {}
            fetch.resolve_domain(name, [entry], mark=mark, **kwargs)
            ok, error, answer = True, "", "address"
        except fetch.Cancelled:
            break
        except fetch.NoSuchDomain:
            ok, error, answer = True, "", "negative"
        except fetch.ResolveError:
            # Исключение может содержать URL с личным идентификатором или имя подписки.
            ok, error, answer = False, "нет пригодного ответа", "error"
        results.append({
            "entry": label(entry), "ok": ok,
            "ms": round((clock() - started) * 1000), "error": error, "answer": answer,
        })
    return results


def conflict(results: list[dict]) -> bool:
    """Сравниваем только наличие ответа для одного имени. У CDN разные IP нормальны."""
    return any(item.get("ok") and item.get("answer") == "negative" for item in results) and any(
        item.get("ok") and item.get("answer") == "address"
        and str(item.get("entry")).startswith(fetch.ENCRYPTED_SCHEMES) for item in results
    )


def verdict(results: list[dict]) -> str:
    """Доступность и противоречия ответов одного цикла проверки."""
    if not results:
        return ""
    if conflict(results):
        return "conflict"
    good = sum(1 for item in results if item["ok"])
    if good == len(results):
        return "ok"
    return "partial" if good else "down"


def event_text(results: list[dict]) -> str:
    """Текст события о смене итога проверки."""
    state = verdict(results)
    bad = [f"{item['entry']} ({item['error']})" for item in results if not item["ok"]]
    if state == "conflict":
        negative = [item["entry"] for item in results if item.get("answer") == "negative"]
        return ("bootstrap-DNS: ответы расходятся. DoH/DoT вернул адрес, "
                "NXDOMAIN или пустой ответ от " + ", ".join(negative)
                + (". Не отвечают " + ", ".join(bad) if bad else ""))
    if state == "ok":
        return f"bootstrap-DNS: снова отвечают все резолверы ({len(results)})"
    if state == "down":
        return (
            "bootstrap-DNS: не отвечает ни один резолвер — адреса подписок и серверов мимо VPN "
            "не разрешаются; проверьте dns.bootstrap: " + "; ".join(bad)
        )
    good = len(results) - len(bad)
    return (
        f"bootstrap-DNS: отвечают {good} из {len(results)}; не отвечают: " + "; ".join(bad)
        + " — резолвер пробует их последними"
    )


def dumps(results: list[dict], when: float) -> str:
    return json.dumps({"ts": when, "results": results}, ensure_ascii=False)


def loads(text: str | None) -> dict:
    try:
        saved = json.loads(text) if text else {}
    except ValueError:
        return {}
    if not isinstance(saved, dict) or not isinstance(saved.get("results"), list):
        return {}
    return saved
