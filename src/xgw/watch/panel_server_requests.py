"""Передача ручных заявок на обновление подписок и проверку запасных демону."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Literal, Protocol

from .. import actions, config, engine, zapret2
from ..paths import Paths


ServerRequest = Literal["refresh", "scan"]


class ServerRequestTarget(Protocol):
    def request_refresh(self) -> None: ...
    def request_scan(self) -> None: ...


def request(
    action: ServerRequest, paths: Paths, config_path: Path,
    current: Callable[[], tuple[config.Config, ServerRequestTarget | None]],
) -> actions.Outcome:
    """current проверяет доступ и возвращает актуальные настройки панели и получателя."""
    unavailable = actions.Outcome(1, "демон XGW ещё не готов — повторите через минуту")
    vpn_wait = actions.Outcome(2, "обновление и проверка серверов доступны после возврата VPN")
    active, daemon = current()
    if daemon is None:
        return unavailable
    if active.zapret2.mode == "standalone":
        return vpn_wait
    try:
        saved, _warnings = config.load(config_path)
    except config.ConfigError as exc:
        # Для проверки запасных режим применённого конфига имеет приоритет.
        if action == "scan" and zapret2.standalone(engine.read_json(paths.xray_config_file)):
            return vpn_wait
        return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
    if saved.zapret2.mode == "standalone":
        return vpn_wait
    if action == "refresh" and not engine.has_sources(saved):
        return actions.Outcome(2, "обновлять нечего: подписок нет")
    if zapret2.standalone(engine.read_json(paths.xray_config_file)):
        return vpn_wait

    # Во время чтения файлов панель могла получить новый экземпляр демона.
    active, daemon = current()
    if daemon is None:
        return unavailable
    if active.zapret2.mode == "standalone":
        return vpn_wait
    try:
        if action == "scan":
            daemon.request_scan()
        else:
            daemon.request_refresh()
    except OSError:
        operation = "проверку запасных серверов" if action == "scan" else "обновление подписок"
        return actions.Outcome(1, f"не удалось подтвердить заявку на {operation}")
    message = "Проверяю запасные серверы…" if action == "scan" else "Обновляю подписки…"
    return actions.Outcome(0, message)
