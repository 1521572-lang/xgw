"""Проверка ручной заявки на обновление подписок. Очередью и опросом владеет демон."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from .. import actions, config, engine, zapret2
from ..paths import Paths


class RefreshTarget(Protocol):
    def request_refresh(self) -> None: ...


def request(
    paths: Paths, config_path: Path,
    current: Callable[[], tuple[config.Config, RefreshTarget | None]],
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
        return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
    if saved.zapret2.mode == "standalone":
        return vpn_wait
    if not engine.has_sources(saved):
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
        daemon.request_refresh()
    except OSError:
        return actions.Outcome(1, "не удалось подтвердить заявку на обновление подписок")
    return actions.Outcome(0, "Обновляю подписки…")
