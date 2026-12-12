"""Передача демону заявок на обновление подписок, проверку запасных и замер скорости."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Literal, NamedTuple, Protocol

from .. import actions, config, engine, zapret2
from ..paths import Paths

ServerRequest = Literal["refresh", "scan", "speed", "speed/one"]


class ServerRequestTarget(Protocol):
    def request_refresh(self) -> None: ...
    def request_scan(self) -> None: ...
    def request_speed(self) -> None: ...
    def request_speed_one(self, key: str) -> None: ...


class SpeedTarget(NamedTuple):
    key: str
    name: str


def request(
    action: ServerRequest, paths: Paths, config_path: Path,
    current: Callable[[], tuple[config.Config, ServerRequestTarget | None]],
    *, tag: object, lookup_target: Callable[[str], SpeedTarget | actions.Outcome],
) -> actions.Outcome:
    """current проверяет доступ и возвращает актуальные настройки панели и получателя."""
    unavailable = actions.Outcome(1, "демон XGW ещё не готов — повторите через минуту")
    bulk_speed = action == "speed"
    single_speed = action == "speed/one"
    if bulk_speed:
        vpn_message = "замер скорости всех серверов доступен после возврата VPN"
    elif single_speed:
        vpn_message = "замер скорости сервера доступен после возврата VPN"
    else:
        vpn_message = "обновление и проверка серверов доступны после возврата VPN"
    vpn_wait = actions.Outcome(2, vpn_message)
    active, daemon = current()
    requested_tag = tag if isinstance(tag, str) else ""
    if single_speed and not requested_tag:
        return actions.Outcome(2, "ожидается тег сервера")
    if daemon is None:
        return unavailable
    if bulk_speed or single_speed:
        active = getattr(daemon, "cfg", active)
    if active.zapret2.mode == "standalone":
        return vpn_wait
    try:
        saved, _warnings = config.load(config_path)
    except config.ConfigError as exc:
        # Для ручных проверок режим применённого конфига имеет приоритет.
        if action != "refresh" and zapret2.standalone(engine.read_json(paths.xray_config_file)):
            return vpn_wait
        return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
    if saved.zapret2.mode == "standalone":
        return vpn_wait
    if action == "refresh" and not engine.has_sources(saved):
        return actions.Outcome(2, "обновлять нечего: подписок нет")
    if zapret2.standalone(engine.read_json(paths.xray_config_file)):
        return vpn_wait

    target = None
    if single_speed:
        found = lookup_target(requested_tag)
        if isinstance(found, actions.Outcome):
            return found
        target = found
        # Пока читается снимок, Xray может перейти на прямой конфиг.
        if zapret2.standalone(engine.read_json(paths.xray_config_file)):
            return vpn_wait

    # Во время чтения файлов панель могла получить новый экземпляр демона.
    active, daemon = current()
    if daemon is None:
        return unavailable
    if bulk_speed or single_speed:
        active = getattr(daemon, "cfg", active)
    if active.zapret2.mode == "standalone":
        return vpn_wait
    if bulk_speed:
        if not (saved.speed.unlimited_hours or saved.speed.limited_hours):
            return actions.Outcome(
                2, "замер скорости выключен: speed.unlimited_hours и limited_hours = 0"
            )
        # Пока демон использует прежние настройки, он может снять заявку без замера.
        if not (active.speed.unlimited_hours or active.speed.limited_hours):
            return actions.Outcome(1, "повторите замер после применения настроек")
        submit = daemon.request_speed
        operation = "замер скорости"
        message = "Замеряю скорость всех живых серверов — в работе и запасных…"
    elif target is not None:
        submit = partial(daemon.request_speed_one, target.key)
        operation = "замер скорости сервера"
        message = f"Замеряю скорость «{target.name}»…"
    elif action == "scan":
        submit = daemon.request_scan
        operation = "проверку запасных серверов"
        message = "Проверяю запасные серверы…"
    else:
        submit = daemon.request_refresh
        operation = "обновление подписок"
        message = "Обновляю подписки…"
    try:
        submit()
    except OSError:
        return actions.Outcome(1, f"не удалось подтвердить заявку на {operation}")
    return actions.Outcome(0, message)
