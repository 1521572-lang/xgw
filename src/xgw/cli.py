"""CLI xgw.

Этап 1: generate — подписки/ссылки → конфиг Xray + xray run -test.
Этап 2: apply, status, servers, probe, pin/unpin и run (демон xgw.service).
Этап 3: enable, disable и net — перехват трафика (nftables, ip rule).
Этап 4: install, uninstall, diag, update-xray и logs — установка на машину.
Сверх ТЗ: panel — ссылка на панель управления (графический интерфейс в браузере).
"""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import ipaddress
import json
import os
import re
import shutil
import signal
import sqlite3
import sys
import threading
import time
import webbrowser
from pathlib import Path

from . import __version__, actions, config, desktop, engine, log, managed, priority, tray
from . import pin as pinning
from .generator import builder, validate
from .generator.builder import BALANCER_TAG
from .net import cmd, dnsmasq, lan, nft, tun
from .net.capture import Capture, CaptureError, capture_for
from .paths import LockTimeout, Paths, atomic_write_json
from .store import Store
from .watch import scan, status, target
from .xraycore import binary, metrics
from .xraycore.api import ApiError

MAX_PIN_SECONDS = actions.MAX_PIN_SECONDS
# Команды, которые работают и без читаемого config.toml.
NO_CONFIG = frozenset({"install", "uninstall", "diag", "logs"})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="xgw", description="XGW — шлюз на Xray-core для Ubuntu 24.04 LTS"
    )
    parser.add_argument("--version", action="version", version=f"xgw {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--config", default=None, help="путь к config.toml")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser(
        "generate", parents=[common], help="собрать конфиг Xray из подписок и ссылок"
    )
    generate.add_argument(
        "--out",
        default=None,
        help="куда записать конфиг Xray (по умолчанию — config.generated.json рядом с рабочим)",
    )
    generate.add_argument("--no-validate", action="store_true", help="без xray run -test")
    generate.add_argument("--print", action="store_true", help="напечатать конфиг в stdout")

    apply = subparsers.add_parser(
        "apply", parents=[common], help="обновить подписки и применить изменения"
    )
    apply.add_argument(
        "--now", action="store_true",
        help="если нужен перезапуск Xray — выполнить сразу, не дожидаясь restart_window",
    )

    for name, text in (("status", "состояние шлюза"), ("servers", "участники и запасные")):
        sub = subparsers.add_parser(name, parents=[common], help=text)
        sub.add_argument("--json", action="store_true", help="вывести JSON")

    probe = subparsers.add_parser(
        "probe", parents=[common], help="проверить серверы загрузкой через probe-inbounds"
    )
    probe.add_argument("tag", nargs="?", help="тег узла (proxy-…, spare-…); без тега — все")
    probe.add_argument("--all", action="store_true", help="все участники и запасные")

    pin = subparsers.add_parser(
        "pin", parents=[common],
        help="выбрать сервер вручную: весь трафик через него (как в клиентах VPN)",
    )
    pin.add_argument("tag", help="тег сервера в работе (proxy-…) или запасного (spare-…)")
    pin.add_argument(
        "--ttl", default="10m",
        help=f"срок: 30s, 10m, 2h, не больше 24h, или {pinning.FOREVER} — бессрочно "
        "(по умолчанию 10m)",
    )
    subparsers.add_parser("unpin", parents=[common], help="автовыбор: снять ручной выбор сервера")
    generations = subparsers.add_parser("singbox", parents=[common], help="поколения sing-box")
    generations.add_argument("operation", choices=("status", "preview", "probe-bridge",
                                                   "rotate", "legacy"))
    generations.add_argument(
        "--yes", action="store_true", help="согласиться на возврат обычной службы")
    generations.add_argument("--via-xray", action="store_true",
                             help="в probe-bridge проверить путь через настроенный мост Xray")
    prio = subparsers.add_parser(
        "priority", parents=[common],
        help="приоритет сервера: high, medium (по умолчанию) или low; в работе — серверы "
        "самого высокого уровня, на котором есть живые",
    )
    prio.add_argument("server", help="тег (proxy-…, spare-…), отпечаток или имя сервера")
    prio.add_argument("level", choices=priority.LEVELS)

    subparsers.add_parser(
        "enable", parents=[common], help="включить перехват: трафик идёт через Xray"
    )
    subparsers.add_parser(
        "disable", parents=[common], help="снять перехват: сеть работает напрямую"
    )
    net = subparsers.add_parser(
        "net", parents=[common],
        help="правила сети: загрузить (up, служба xgw-net), убрать (down), показать (show); "
        "tun — вернуть интерфейс TUN и маршруты в него после запуска Xray (xgw-xray.service)",
    )
    net.add_argument("action", choices=("up", "down", "show", "tun"))
    net.add_argument(
        "what", nargs="?", choices=("nft", "dnsmasq"), default="nft",
        help="что показать: правила nftables (по умолчанию) или конфиг dnsmasq",
    )

    run = subparsers.add_parser("run", parents=[common], help="демон XGW (служба xgw.service)")
    run.add_argument("--once", action="store_true", help="выполнить один шаг watchdog и выйти")

    install = subparsers.add_parser(
        "install", parents=[common],
        help="установить XGW на эту машину: службы, сеть, Xray (покажет план и спросит)",
    )
    install.add_argument("-y", "--yes", action="store_true", help="не спрашивать подтверждения")
    install.add_argument(
        "--force", action="store_true", help="продолжить, даже если проверки дали FAIL"
    )
    uninstall = subparsers.add_parser(
        "uninstall", parents=[common], help="удалить XGW и вернуть сеть в исходное состояние"
    )
    uninstall.add_argument("-y", "--yes", action="store_true", help="не спрашивать подтверждения")
    uninstall.add_argument(
        "--purge", action="store_true", help="удалить и /etc/xgw вместе с config.toml"
    )
    diag = subparsers.add_parser(
        "diag", parents=[common], help="проверить машину: OK, WARN или FAIL с советом"
    )
    diag.add_argument("--json", action="store_true", help="вывести JSON")
    diag.add_argument(
        "--no-net", action="store_true", help="без запросов наружу (probe.url, bootstrap DNS)"
    )
    netcheck_mode = diag.add_mutually_exclusive_group()
    netcheck_mode.add_argument(
        "--netcheck", action="store_true",
        help="и проверка сети: размер пакетов до сервера, UDP, утечки DNS и IPv6",
    )
    netcheck_mode.add_argument(
        "--saved-netcheck", action="store_true",
        help="показать сохранённую панелью проверку без новых сетевых запросов",
    )
    subparsers.add_parser(
        "update-xray", parents=[common],
        help="обновить Xray с проверкой SHA-256 и xray run -test",
    )
    subparsers.add_parser(
        "update-singbox", parents=[common],
        help="установить или обновить sing-box (проверенная версия, SHA-256, sing-box check)",
    )
    cores_parser = subparsers.add_parser(
        "cores", parents=[common],
        help="ядра Xray и sing-box: выпуски на GitHub, обновление с проверкой, возврат прежней",
    )
    cores_sub = cores_parser.add_subparsers(dest="cores_action")
    cores_sub.add_parser("status", help="что стоит, что есть на GitHub, к чему можно вернуться")
    cores_sub.add_parser("check", help="проверить выпуски на GitHub сейчас")
    cores_update = cores_sub.add_parser(
        "update", help="обновить ядро: проверка на рабочем конфиге, при сбое — возврат прежнего",
    )
    cores_update.add_argument("core", choices=("xray", "sing-box"))
    cores_update.add_argument(
        "--version", default="", help="какую версию (по умолчанию — новейшую с GitHub)",
    )
    cores_back = cores_sub.add_parser("rollback", help="вернуть прежнюю рабочую версию ядра")
    cores_back.add_argument("core", choices=("xray", "sing-box"))
    xray_preflight = cores_sub.add_parser(
        "preflight-xray", help="проверить совместимость конфигов с обоими бинарниками Xray",
    )
    xray_preflight.add_argument("candidate", type=Path, help="путь к проверяемому бинарнику Xray")
    # Задание от панели — его выполняет служба xgw-core.service.
    cores_sub.add_parser("run-job", help=argparse.SUPPRESS)
    recover = cores_sub.add_parser("recover", help="восстановить прерванное обновление ядра")
    recover.add_argument("core", nargs="?", choices=("xray", "sing-box"))
    recover.add_argument("--before-start", action="store_true",
                         help="проверить и восстановить файлы перед запуском службы")
    pool_parser = subparsers.add_parser(
        "pool", parents=[common],
        help="бесплатный пул (VPN Gate, VPNBook): сводка наблюдения и режим",
    )
    pool_sub = pool_parser.add_subparsers(dest="pool_action")
    pool_status = pool_sub.add_parser(
        "status", help="найдено, проверено, пригодно; как ответили источники",
    )
    pool_status.add_argument("--json", action="store_true", help="вывести JSON")
    pool_sub.add_parser("pause-background", help="приостановить поиск и фоновые замеры")
    pool_sub.add_parser("resume-background", help="возобновить поиск и фоновые замеры")
    pool_sources = pool_sub.add_parser("sources", help="каталоги пула и результат их загрузки")
    pool_sources.add_argument("--json", action="store_true", help="вывести JSON")
    pool_sources.add_argument("--leases", action="store_true",
                              help="посчитать свежие и просроченные записи по источникам")
    pool_refresh = pool_sub.add_parser("refresh", help="запросить опрос одного источника")
    pool_refresh.add_argument("--source", choices=config.FREE_POOL_PROVIDERS, required=True)
    pool_test = pool_sub.add_parser("test", help="поставить одну проверку кандидата в очередь")
    pool_test.add_argument("variant_id", help="полный id варианта из каталога пула")
    pool_test.add_argument("--bounded", action="store_true", required=True,
                           help="использовать штатные сроки, слоты и бюджет проверок")
    pool_select = pool_sub.add_parser("select", help="выбрать регион бесплатного пула")
    pool_selection = pool_select.add_mutually_exclusive_group(required=True)
    pool_selection.add_argument("--region", choices=config.FREE_POOL_REGIONS)
    pool_selection.add_argument("--reset", action="store_true",
                                help="вернуть регион и политику из config.toml")
    pool_select.add_argument("--policy", choices=config.FREE_POOL_POLICIES,
                             help="политика региона, по умолчанию strict")
    pool_rollback = pool_sub.add_parser(
        "rollback-check", help="проверить настройки перед откатом на версию без pool select",
    )
    pool_rollback.add_argument("--json", action="store_true", help="вывести JSON")
    pool_candidates = pool_sub.add_parser(
        "candidates", help="допуск новых участников по сохранённым проверкам",
    )
    pool_candidates.add_argument(
        "--region", choices=config.FREE_POOL_REGIONS,
        help="оценить только этот регион без изменения настроек",
    )
    pool_candidates.add_argument("--explain", action="store_true",
                                 help="разбить причины по источникам и странам выхода")
    pool_candidates.add_argument(
        "--checked-since", type=int, metavar="UNIX",
        help="отдельно показать сохранённые проверки и фазы таймаутов с этого времени UTC",
    )
    pool_candidates.add_argument("--tls-timing", action="store_true",
                                 help="свести ожидание TLS и байты TCP за окно --checked-since")
    pool_candidates.add_argument("--pilot", action="store_true",
                                 help="добавить преддопуск одного устройства по рабочим данным")
    pool_candidates.add_argument("--horizon-minutes", type=int, action="append", default=[],
                                 help="оценить сохранение допуска через заданное число минут")
    pool_candidates.add_argument("--json", action="store_true", help="вывести JSON")
    pool_mode = pool_sub.add_parser(
        "mode", help="off — выключен, observe — наблюдение (трафик идёт через подписку), "
                     "on — весь дом через бесплатные серверы",
    )
    pool_mode.add_argument("mode", choices=("off", "observe", "on"))
    pool_pin = pool_sub.add_parser(
        "pin", help="выбрать сервер пула вручную (id или его начало, как на вкладке "
                    "«Бесплатные серверы»); auto — выбирает шлюз",
    )
    pool_pin.add_argument("server", help="id сервера пула (не короче 6 знаков) или auto")
    pool_stats = pool_sub.add_parser(
        "stats", help="дневник пула по дням: сколько трафик шёл через пул и было закрыто, смены "
                      "сервера и почему, скорость, замеры, трафик",
    )
    pool_stats.add_argument("--days", type=int, default=2,
                            help="за сколько дней, включая сегодня (по умолчанию 2)")
    pool_stats.add_argument("--json", action="store_true",
                            help="снимок числовых данных, до 30 дней, только чтение базы")
    pool_stats.add_argument("--readiness", action="store_true",
                            help="добавить в JSON готовность штатного маршрута к наблюдению М3")
    # Агент поколения туннеля SSTP — его запускает служба xgw-fp@<gen> (freepool/agent.py).
    pool_agent = pool_sub.add_parser("agent", help=argparse.SUPPRESS)
    pool_agent.add_argument("gen")
    core = subparsers.add_parser(
        "core", parents=[common],
        help="закрепить за сервером ядро: xray, sing-box или auto (выбирает шлюз)",
    )
    core.add_argument("server", help="тег (proxy-…, spare-…), отпечаток или имя сервера")
    core.add_argument("core", choices=("auto", "xray", "sing-box"))
    logs = subparsers.add_parser("logs", parents=[common], help="журнал служб XGW")
    logs.add_argument("-n", "--lines", type=int, default=200, help="сколько строк показать")
    logs.add_argument("-f", "--follow", action="store_true", help="следить за журналом")
    logs_mode = logs.add_mutually_exclusive_group()
    logs_mode.add_argument("--export", action="store_true", help="собрать архив без секретов")
    logs_mode.add_argument(
        "--shutdown", action="store_true", help="показать замеры остановки демона",
    )
    logs.add_argument("--json", action="store_true", help="вывести замеры в JSON (с --shutdown)")
    logs.add_argument("--since", help="начало периода в формате journalctl (с --shutdown)")
    logs.add_argument("--invocation-id", metavar="ID",
                      help="искать в конкретном запуске xgw.service (с --shutdown)")
    logs.add_argument("--out", default=None, help="куда записать архив (с --export)")
    panel = subparsers.add_parser(
        "panel", parents=[common], help="одноразовая ссылка входа в панель управления"
    )
    panel.add_argument("--open", action="store_true", help="сразу открыть панель в браузере")
    panel.add_argument(
        "--login", action="store_true",
        help="войти заново: спросить пароль администратора и открыть панель (Ubuntu)",
    )
    panel.add_argument(
        "--gui-login", action="store_true",
        help="для окна XGW (xgw gui): одноразовый код входа — его запускает окно через pkexec",
    )
    traffic_parser = subparsers.add_parser(
        "traffic", parents=[common], help="расход трафика по устройствам и подпискам",
    )
    traffic_parser.add_argument(
        "--days", type=int, default=1, help="за сколько дней, включая сегодня (1 — сегодня)",
    )
    traffic_parser.add_argument("--json", action="store_true", help="вывести сводку трафика в JSON")
    tray_parser = subparsers.add_parser(
        "tray", help="значок XGW в трее рабочего стола (запускается при входе в сеанс)",
    )
    tray_parser.add_argument("--run", action="store_true", help=argparse.SUPPRESS)
    tray_parser.add_argument(
        "--replace", action="store_true",
        help="закрыть уже запущенный значок и встать на его место (так запускает установка)",
    )
    tray_parser.add_argument(
        "--open", metavar="АДРЕС", default=None,
        help="открыть панель: вкладку на экране — вывести вперёд, иначе новой (ярлык «XGW»)",
    )
    tray_parser.add_argument(
        "--window", metavar="АДРЕС", default=None,
        help="открыть окно XGW, а если оно не запустится — панель по адресу (ярлык «XGW»)",
    )
    gui_parser = subparsers.add_parser(
        "gui", help="окно XGW на рабочем столе (Ubuntu 24.04, PyQt6) — от имени пользователя",
    )
    gui_choice = gui_parser.add_mutually_exclusive_group()
    gui_choice.add_argument("--builtin", action="store_true", help="открыть встроенное окно")
    gui_choice.add_argument("--set-default", choices=("builtin", "proton", "proton-native"),
                            help="сохранить окно для следующих запусков из CLI и трея")

    args = parser.parse_args(argv)
    if args.command == "tray":
        # От имени человека, в его графическом сеансе: ни config.toml (0600 root), ни журнал
        # XGW значку не нужны — порт панели и токен трея лежат в его ~/.config/xgw.
        if args.window:
            return tray.open_main(args.window, window=True)
        if args.open:
            return tray.open_main(args.open)
        return tray.main(["--run"] if args.run else ["--replace"] if args.replace else [])
    if args.command == "gui":
        # Как значок: от имени человека, без config.toml (0600 root) — окно ходит в панель
        # демона на 127.0.0.1, вход — через pkexec (xgw panel --gui-login).
        from .gui import app as gui_app

        return gui_app.main(builtin=args.builtin, set_default=args.set_default)
    if args.command == "logs":
        if args.shutdown:
            from . import logs

            if args.follow or args.out is not None:
                return _fail("--shutdown используется без --follow и --out", 2)
            if args.since is not None and not args.since.strip():
                return _fail("--since требует непустое начало периода", 2)
            invocation_id = args.invocation_id
            if invocation_id is not None:
                if not re.fullmatch("[0-9a-fA-F]{32}", invocation_id) or invocation_id == "0" * 32:
                    return _fail(
                        "--invocation-id требует ненулевой InvocationID из 32 "
                        "шестнадцатеричных цифр", 2,
                    )
                invocation_id = invocation_id.lower()
            return logs.show_shutdown(args.lines, as_json=args.json, since=args.since,
                                      invocation_id=invocation_id)
        if args.json or args.since is not None or args.invocation_id is not None:
            return _fail("--json, --since и --invocation-id используются с --shutdown", 2)
    paths = Paths.from_env()
    if args.command == "cores" and args.cores_action == "preflight-xray":
        from .xraycore.update import preflight_transition

        report = preflight_transition(paths, args.candidate)
        print(json.dumps(report, ensure_ascii=False))
        return int(not report["ready"])
    if args.command == "diag" and args.saved_netcheck:
        return _cmd_saved_netcheck(paths, args.json)
    if args.command == "pool" and args.pool_action == "rollback-check":
        return _cmd_pool_rollback_check(Path(args.config or paths.config_file), args.json)
    if args.command == "pool" and args.pool_action == "stats":
        if args.readiness and not args.json:
            return _fail("--readiness требует --json", 2)
        if args.json:
            return _cmd_pool_stats_json(paths, args.days, readiness=args.readiness)
    if args.command == "pool" and args.pool_action == "agent":
        # Служба xgw-fp@<gen>: config.toml агенту не нужен — только задание демона.
        from .freepool import agent as agenting

        return agenting.main(args.gen, paths)
    if args.command == "panel" and args.gui_login and not desktop.is_root():
        return _fail("xgw panel --gui-login запускает окно XGW через pkexec; войдите кнопкой "
                     "«Войти» в окне (xgw gui)")
    if args.command == "panel" and args.login and not desktop.is_root():
        # Пункт «Войти заново» у ярлыка: от человека, которому config.toml (0600) не
        # прочитать, — та же команда от root через pkexec.
        return _panel_login_hop(paths)
    log.setup()
    config_path = Path(args.config) if args.config else paths.config_file
    args.config_path, args.config_error = config_path, ""
    try:
        cfg, warnings = config.load(config_path)
    except config.ConfigError as exc:
        if args.command not in NO_CONFIG:
            return _fail(str(exc), 2)
        cfg, warnings, args.config_error = config.Config(), [], str(exc)
    args.config_warnings = warnings
    logger = log.get_logger(args.command)
    log.add_secrets(engine.config_secrets(cfg))
    if args.command != "diag":  # diag показывает их сам, среди проверок
        for warning in warnings:
            logger.warning("%s", warning)

    handler = {
        "generate": _cmd_generate,
        "apply": _cmd_apply,
        "singbox": _cmd_singbox,
        "status": _cmd_status,
        "servers": _cmd_status,
        "probe": _cmd_probe,
        "pin": _cmd_pin,
        "unpin": _cmd_unpin,
        "priority": _cmd_priority,
        "enable": _cmd_enable,
        "disable": _cmd_disable,
        "net": _cmd_net,
        "run": _cmd_run,
        "install": _cmd_install,
        "uninstall": _cmd_uninstall,
        "diag": _cmd_diag,
        "update-xray": _cmd_update_xray,
        "update-singbox": _cmd_update_singbox,
        "cores": _cmd_cores,
        "core": _cmd_core,
        "pool": _cmd_pool,
        "logs": _cmd_logs,
        "panel": _cmd_panel,
        "traffic": _cmd_traffic,
    }[args.command]
    try:
        return handler(args, cfg, paths, logger)
    except LockTimeout as exc:
        print(f"ошибка: {exc} — идёт другое применение конфига", file=sys.stderr)
        return 1


def _fail(message: str, code: int = 1) -> int:
    print(f"ошибка: {message}", file=sys.stderr)
    return code


def _require_xray(paths: Paths) -> Path | None:
    xray_bin = validate.find_xray(None, paths)
    if xray_bin is None:
        _fail(f"xray не найден (ожидается {paths.xray_bin} либо XGW_XRAY_BIN)")
    return xray_bin


# --- generate / apply ----------------------------------------------------------


def _cmd_singbox(args, cfg, paths, logger):
    from .apply import singbox_generation as generations
    from .apply import singbox_process as processes
    from .xraycore.service import XrayServiceError

    if not desktop.is_root():
        return _fail("нужен sudo xgw singbox " + args.operation)
    via_xray = getattr(args, "via_xray", False)
    if via_xray and args.operation != "probe-bridge":
        return _fail("--via-xray применяется только с probe-bridge", 2)
    if args.operation == "status":
        print(json.dumps(processes.summary(paths), ensure_ascii=False))
        return 0
    if args.operation == "probe-bridge":
        from .apply import singbox_probe

        try:
            result = singbox_probe.probe(cfg, paths, via_xray=via_xray)
        except (ValueError, OSError, LookupError, TypeError, AttributeError, cmd.CommandError):
            return _fail("не удалось прочитать состояние моста sing-box")
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result["ok"] else 1
    if args.operation == "preview":
        try:
            result = generations.preview(
                engine.make_singbox(cfg, paths),
                admission=lambda xray, singbox: engine.singbox_admission(cfg, paths, xray, singbox),
            )
        except (ValueError, OSError, LookupError, TypeError, AttributeError, cmd.CommandError):
            result = {"active": None, "candidate": None, "ready": False,
                      "reason": "state_unavailable", "bridge_ports": 0,
                      "configured_bridge_ports": None, "runtime_checked": False}
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result["ready"] else 1
    core = engine.make_singbox(cfg, paths)
    binary_path = _require_xray(paths)
    if binary_path is None:
        return 1
    applier = engine.make_applier(cfg, paths, binary_path)
    try:
        if args.operation == "legacy":
            from .install import default_ask

            if not args.yes and not default_ask(
                "Возврат обычной службы оборвёт соединения sing-box; при повреждённом API "
                "также перезапустит Xray. Продолжить?",
            ):
                return 1
            generations.legacy(core, applier)
            print("Обычная служба sing-box восстановлена")
            return 0
        current = core.read()
        routed = engine.read_json(paths.xray_config_file)
        if current is None or routed is None:
            return _fail("нет рабочего конфига для смены поколения")
        prepared = generations.prepare(core, current, routed, require_active_bridge=True)
        outcome = generations.finish(core, applier, prepared)
        if outcome.mode == "api":
            _restore_pin(paths, applier.api, logger)
            print("Поколение sing-box переключено через API; старое завершает соединения")
            return 0
        return _fail(outcome.detail)
    except (ValueError, OSError, cmd.CommandError, XrayServiceError) as exc:
        logger.warning("смена поколения sing-box не выполнена: %s", exc)
        return _fail("поколение не переключено; прочитайте xgw singbox preview и приватный журнал")


def _cmd_generate(args, cfg: config.Config, paths: Paths, logger) -> int:
    mark = engine.bypass_mark(cfg, logger)
    inventory = engine.collect(cfg, paths, mark=mark, logger=logger)
    xray_bin = validate.find_xray(None, paths)
    try:
        assembly = engine.assemble(
            cfg, paths, inventory, mark=mark, logger=logger,
            xray_bin=xray_bin, check=not args.no_validate,
        )
    except engine.EngineError as exc:
        return _fail(str(exc))
    result = assembly.result

    out_path = Path(args.out) if args.out else paths.generated_config_file
    atomic_write_json(out_path, result.config)
    if cfg.zapret2.mode != "standalone":
        engine.persist(paths, assembly, inventory.quotas, applied=False)

    if args.print:
        print(json.dumps(result.config, ensure_ascii=False, indent=2))
    members = ", ".join(info.tag for info in result.nodes if info.role == "proxy")
    spares = sum(1 for info in result.nodes if info.role == "spare")
    if args.no_validate:
        verdict_text = "не запускалась (--no-validate)"
    else:
        verdict_text = "пройдена" if assembly.verdict else "пропущена (xray не найден)"
    print(
        f"участники: {members}; запасные: {spares}; цепочки: {len(result.chain_tags)}; "
        f"конфиг: {out_path}; проверка xray run -test: {verdict_text}"
    )
    change = assembly.singbox
    if change is not None and change.config is not None:
        sb_path = out_path.with_name(out_path.stem + ".singbox.json")
        atomic_write_json(sb_path, change.config)
        sb_verdict = {True: "пройдена", False: "не пройдена", None: "пропущена"}[change.verdict]
        print(
            f"sing-box: серверов с мостами {change.bridged} в работе Xray; конфиг: {sb_path}; "
            f"проверка sing-box check: {sb_verdict}"
        )
    return 0


def _cmd_apply(args, cfg: config.Config, paths: Paths, logger) -> int:
    xray_bin = _require_xray(paths)
    if xray_bin is None:
        return 1
    mark = engine.bypass_mark(cfg, logger)
    inventory = engine.collect(cfg, paths, mark=mark, logger=logger)
    if not inventory.complete and paths.xray_config_file.exists():
        # Иначе из работающего ядра пропали бы серверы подписки, которую сейчас
        # не удалось получить.
        return _fail("не все подписки получены — рабочий конфиг не меняется")
    try:
        assembly = engine.assemble(
            cfg, paths, inventory, mark=mark, logger=logger, xray_bin=xray_bin,
            reload_singbox=True if args.now else None,
        )
    except engine.EngineError as exc:
        return _fail(str(exc))
    applier = engine.make_applier(cfg, paths, xray_bin)
    outcome, singbox_outcome = engine.apply_all(
        cfg, paths, assembly, applier, force_now=args.now,
    )
    if singbox_outcome is not None and singbox_outcome.mode != "unchanged":
        with _store(paths) as store:
            store.add_event("singbox", engine.describe_singbox(singbox_outcome))
        print(engine.describe_singbox(singbox_outcome))
    if outcome is None:
        return 1  # sing-box конфиг не принял — Xray не менялся
    if outcome.mode in ("api", "restart", "unchanged") and cfg.zapret2.mode != "standalone":
        engine.persist(paths, assembly, inventory.quotas, record_event=False)
    if outcome.mode in ("api", "restart") and cfg.zapret2.mode != "standalone":
        _restore_pin(paths, applier.api, logger)
    if outcome.mode != "unchanged":
        with _store(paths) as store:
            store.add_event("apply", engine.describe(outcome))
    print(engine.describe(outcome))
    if outcome.mode == "restart_deferred":
        print("чтобы применить сейчас (соединения оборвутся): xgw apply --now")
    _sync_network(cfg, paths, logger)
    return 0 if outcome.mode in ("api", "restart", "unchanged", "restart_deferred") else 1


def _sync_network(cfg: config.Config, paths: Paths, logger) -> None:
    """На установленном шлюзе `xgw apply` доводит до конфига и сеть: правила
    nftables (bypass_hosts, exclude_cidrs) и DHCP (dhcp_range, static_leases)."""
    if _root_problem(cfg) or not paths.journal_file.exists():
        return
    done, problems = actions.apply_network(
        cfg, paths, capture_for(cfg, paths, logger=logger), logger=logger, runner=cmd.run
    )
    for line in done:
        print(line)
    for problem in problems:
        print(f"внимание: {problem}", file=sys.stderr)


@contextlib.contextmanager
def _store(paths: Paths):
    store = Store(paths.db_file)
    try:
        yield store
    finally:
        store.close()


def _active_pin(paths: Paths) -> dict | None:
    try:
        with contextlib.closing(Store(paths.db_file, read_only=True)) as store:
            raw = store.get_meta(pinning.META)
    except (OSError, sqlite3.Error):
        return None  # нет доступа к состоянию (запуск без root) — статус покажем и так
    return pinning.read(raw, time.time())


def _restore_pin(paths: Paths, api, logger) -> None:
    """adrules и перезапуск сбрасывают закрепление в ядре — возвращаем ручной выбор, пока
    он действует и выбранный отвечает. Тег — по новому конфигу (pin.resolve): запасной мог
    стать участником, а закрепление на тег, которого нет, остановило бы весь трафик."""
    pin = _active_pin(paths)
    if pin is None or pin.get("down"):
        return
    info = pinning.resolve(pin, builder.applied_nodes(engine.read_json(paths.xray_config_file)))
    if info is None:
        return  # сервера больше нет — выбор снимет демон, с уведомлением
    try:
        api.pin(BALANCER_TAG, info.tag)
    except ApiError as exc:
        logger.error("выбранный вручную сервер %s не закреплён: %s", info.tag, exc)


# --- status / servers ----------------------------------------------------------


DAEMON_DOWN_EXIT = 3  # как у `systemctl is-active` и LSB status: служба не работает


def _daemon_down(paths: Paths, runner: cmd.Runner | None = None) -> bool:
    """Демон установлен службой systemd, но она не работает: watchdog, замена серверов,
    события и уведомления стоят. Без установки спрашивать некого — False."""
    if not (paths.systemd_dir / "xgw.service").exists():
        return False
    try:
        state = (runner or cmd.run)(
            ["systemctl", "is-active", "xgw.service"], check=False, timeout=10.0
        )
    except cmd.CommandError as exc:
        log.get_logger("cli").debug("состояние службы xgw не узнать: %s", exc)
        return False
    return state.strip() not in ("active", "activating", "reloading")


def _snapshot(cfg: config.Config, paths: Paths) -> dict | None:
    """Статус демона, если он свежий; иначе разовый снимок без машины состояний.

    Служба демона остановлена — файл статуса не в счёт, даже свежий: он описывает
    наблюдение, которого больше нет."""
    max_age = max(3.0 * cfg.watchdog.interval_s, 180.0)
    down = _daemon_down(paths)
    snapshot = None if down else status.read_status(paths, max_age)
    applied = engine.read_json(paths.xray_config_file)
    if snapshot is None:
        if applied is None:
            return None
        observatory: dict | None = None
        with contextlib.suppress(Exception):
            endpoint = metrics.applied_endpoint(applied, paths.xray_metrics_socket)
            observatory = metrics.parse_observatory(metrics.fetch_metrics(endpoint))
        xray_bin = validate.find_xray(None, paths)
        version = binary.installed_version(xray_bin) if xray_bin else None
        snapshot = status.collect_status(
            cfg, paths, builder.applied_nodes(applied),
            observatory=observatory, xray_ok=observatory is not None,
            xray_version=".".join(map(str, version or ())),
        )
    else:
        # У готового снимка демона обновить ручной выбор на момент вывода.
        snapshot["pin"] = _active_pin(paths)
    snapshot["daemon_down"] = down
    # Перехват и текущий выбор балансировщика — на момент вывода.
    from .apply import singbox_process as processes

    with contextlib.suppress(PermissionError):
        snapshot["singbox"] = {
            **(snapshot.get("singbox") or {}), "generations": processes.summary(paths),
        }
    capture = capture_for(cfg, paths)
    if capture.configured:
        written = snapshot.get("capture") or {}
        snapshot["capture"] = capture.describe()
        snapshot["capture"]["lan_problem"] = capture.lan_path()
        if not down:
            # Жизненный цикл перехвата знает только демон (по итогам своего шага).
            for key in ("lifecycle", "lifecycle_reason"):
                if written.get(key):
                    snapshot["capture"][key] = written[key]
    xray_bin = validate.find_xray(None, paths)
    if xray_bin is not None and (snapshot.get("xray") or {}).get("ok"):
        with contextlib.suppress(ApiError):
            info = engine.make_api(paths, xray_bin).balancer_state(BALANCER_TAG)
            snapshot["selecting"] = [info.override] if info.override else list(info.selects)
    return snapshot


def _cmd_status(args, cfg: config.Config, paths: Paths, logger) -> int:
    snapshot = _snapshot(cfg, paths)
    if snapshot is None:
        return _fail(f"рабочего конфига нет ({paths.xray_config_file}) — выполните xgw apply")
    if args.json:
        print(json.dumps(snapshot, ensure_ascii=False, indent=2))
    elif args.command == "servers":
        print(status.render_servers(snapshot))
        return 0
    else:
        print(status.render_status(snapshot))
    return DAEMON_DOWN_EXIT if snapshot.get("daemon_down") else 0


# --- probe ---------------------------------------------------------------------


def _cmd_probe(args, cfg: config.Config, paths: Paths, logger) -> int:
    applied = engine.read_json(paths.xray_config_file)
    if applied is None:
        return _fail(f"рабочего конфига нет ({paths.xray_config_file}) — выполните xgw apply")
    password, _ports = builder.probe_state(applied)
    view = builder.applied_nodes(applied)
    if args.tag and not args.all:
        # Тег сервера, тег его probe-inbound или их общая часть «nl-1a2b». Раньше общая часть
        # бралась из самого аргумента, и слово без дефиса совпадало с любым узлом — `xgw probe нет`
        # проверял все серверы подряд (отчёт audit6, шаг 3.1).
        view = [info for info in view
                if args.tag in (info.tag, info.probe_tag, info.tag.split("-", 1)[-1])]
        if not view:
            return _fail(f"узла {args.tag} нет в рабочем конфиге (см. xgw servers)", 2)
    if not password or not view:
        return _fail("в рабочем конфиге нет probe-inbounds")

    results: list[scan.ScanResult] = []
    with _store(paths) as store:
        for info in view:
            result = scan.scan_node(info, cfg, probe_pass=password)
            store.record_scan_body(info.tag, result.bytes_read, "cli",
                                   cfg.filters.multiplier_regex, time.time())
            store.save_scan(
                info.probe_tag, result.verdict, result.bytes_read, result.seconds, result.error
            )
            results.append(result)
            detail = f"  {result.error}" if result.error else ""
            print(
                f"{info.tag:<20} {result.verdict:<18} "
                f"{result.bytes_read:>7} Б за {result.seconds:>5.1f} с{detail}"
            )
    if len(view) == 1:
        return 0 if results[0].verdict in ("OK", "SLOW") else 1
    common = target.dominant(results)
    if common:
        # Ни один сервер не получил probe.url, и почти у всех одна ошибка — чаще это адрес
        # пробы, чем все серверы разом.
        print(
            f"Внимание: {target.WARNING} ({common}). "
            "Что именно не отвечает, покажет sudo xgw diag",
            file=sys.stderr,
        )
    return 0


# --- pin / unpin ---------------------------------------------------------------


def _emit(outcome: actions.Outcome) -> int:
    """Итог действия — в терминал: текст и примечания либо ошибка с кодом возврата."""
    if not outcome.ok:
        code = _fail(outcome.text, outcome.code)
        for line in outcome.hints:  # что делать дальше — и при отказе тоже
            print(line, file=sys.stderr)
        return code
    print(outcome.text)
    for line in (*outcome.notes, *outcome.hints):
        print(line)
    return 0


def _cmd_pin(args, cfg: config.Config, paths: Paths, logger) -> int:
    return _emit(actions.pin(cfg, paths, args.tag, args.ttl, source="cli"))


def _cmd_unpin(args, cfg: config.Config, paths: Paths, logger) -> int:
    return _emit(actions.unpin(cfg, paths, source="cli"))


def _cmd_priority(args, cfg: config.Config, paths: Paths, logger) -> int:
    """Приоритет сервера — то же, что выбор в панели (panel.json); демон перечитает
    настройки и применит их на ближайшем шаге."""
    listing = engine.load_inventory(paths)
    wanted = args.server.strip()
    match = builder.TAG_RE.match(wanted)
    if match:
        found = [item for item in listing if str(item.get("fingerprint", "")).startswith(
            match.group(3))]
    else:
        found = [item for item in listing if wanted in (item.get("fingerprint"), item.get("name"))]
    fingerprints = {str(item.get("fingerprint")) for item in found}
    if not fingerprints:
        return _fail(f"сервер «{wanted}» не найден: его нет в списке серверов подписок "
                     "(xgw servers — теги, панель — имена)", 2)
    if len(fingerprints) > 1:
        return _fail(f"«{wanted}» подходит нескольким серверам — укажите тег или отпечаток", 2)
    (fingerprint,) = fingerprints
    try:
        changed = managed.set_priority(
            managed.path_for(args.config_path), [fingerprint], args.level
        )
    except managed.ManagedError as exc:
        return _fail(str(exc))
    except OSError as exc:
        return _fail(f"приоритет не записан: {exc} — запустите команду через sudo")
    name = found[0].get("name") or fingerprint
    word = priority.NAMES[args.level]
    if not changed:
        print(f"приоритет сервера «{name}» уже {word}")
        return 0
    logger.info("приоритет сервера «%s»: %s", name, word)
    print(f"приоритет сервера «{name}»: {word}. Демон применит его на ближайшем шаге; в "
          "работе — серверы самого высокого уровня, на котором есть живые")
    return 0


# --- enable / disable / net ----------------------------------------------------


def _root_problem(cfg: config.Config | None = None) -> str | None:
    """Почему сетью управлять нельзя; None — можно."""
    return actions.root_problem(cfg)


def _cmd_enable(args, cfg: config.Config, paths: Paths, logger) -> int:
    problem = _root_problem(cfg)
    if problem:
        return _fail(problem)
    return _emit(actions.enable(cfg, paths, capture_for(cfg, paths, logger=logger)))


def _cmd_disable(args, cfg: config.Config, paths: Paths, logger) -> int:
    problem = _root_problem(cfg)
    if problem:
        return _fail(problem)
    return _emit(actions.disable(cfg, paths, capture_for(cfg, paths, logger=logger)))


def _cmd_net(args, cfg: config.Config, paths: Paths, logger) -> int:
    capture = capture_for(cfg, paths, logger=logger)
    if args.action == "show":
        if args.what == "dnsmasq":
            text, warnings = dnsmasq.render(cfg)
            for warning in warnings:
                logger.warning("%s", warning)
            print(text.rstrip("\n") or "# LAN не настроен (network.lan_if пуст): dnsmasq не нужен")
            return 0
        rules = capture.rules()
        text = nft.render(rules) + nft.render6(rules) + nft.render_guard(rules)
        print(text.rstrip("\n") or "# правил нет: перехват выключен и network.lan_if не задан")
        return 0

    problem = _root_problem()
    if problem:
        return _fail(problem)
    # Правилам нужны только /var/lib/xgw (capture.json) и /run/xgw (блокировка). Больше
    # xgw-net.service писать и не может (ProtectSystem=strict): каталог в /etc, которого
    # ещё нет, paths.ensure не создал бы, и правила не загрузились бы.
    for directory in (paths.var, paths.run):
        directory.mkdir(parents=True, exist_ok=True)
    try:
        if args.action == "tun":
            done = capture.restore_tun()
            if done:
                print(done)
                logger.info("%s", done)
            return 0
        if args.action == "down":
            capture.down()
            print("правила XGW убраны: таблицы nftables, ip rule и маршрут")
            if tun.present(cfg.capture.tun_name, capture.runner):
                print(
                    f"интерфейс TUN {cfg.capture.tun_name} оставлен: его держит открытым Xray; "
                    "убирает его `xgw uninstall` (после перезагрузки его нет)"
                )
            return 0
        mode = capture.up()
    except CaptureError as exc:
        return _fail(f"правила сети не загружены: {exc}")
    print(status.render_capture(capture.describe(check=False)) if capture.configured else
          "правил нет: перехват выключен и network.lan_if не задан")
    logger.info("правила сети загружены, режим %s", mode)
    return 0


# --- run -----------------------------------------------------------------------


def _file_stamp(path: Path) -> tuple[int, int, int, int, int] | None:
    try:
        info = path.stat()
    except OSError:
        return None
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _stamp(config_path: Path) -> tuple[tuple[int, ...] | None, tuple[int, ...] | None]:
    """Отметка настроек: config.toml и то, что добавлено из панели (panel.json)."""
    return _file_stamp(config_path), _file_stamp(managed.path_for(config_path))


def _lan_devices(cfg: config.Config, paths: Paths) -> list[dict]:
    """Устройства, что сейчас в сети шлюза (аренды dnsmasq): {mac, ip, name}."""
    gateway = lan.gateway(cfg)
    if gateway is None:
        return []
    found = []
    for device in dnsmasq.read_leases(paths):
        with contextlib.suppress(ValueError):
            address = ipaddress.IPv4Address(device["ip"])
            if address in gateway.network and address != gateway.ip:
                name = device["name"] if lan.valid_hostname(device["name"]) else ""
                found.append({"mac": device["mac"], "ip": device["ip"], "name": name})
    return found


def _sync_panel(panel, cfg: config.Config, paths: Paths, config_path: Path, daemon, logger, jobs):
    """Панель живёт дольше одного демона: перечитывание настроек её не перезапускает."""
    from .watch.panel import Panel

    if panel is not None and (not cfg.panel.enabled or panel.port != cfg.panel.port):
        panel.stop()
        panel = None
    if panel is None and cfg.panel.enabled:
        try:
            panel = Panel.from_config(
                cfg, paths, config_path,
                capture_factory=lambda *args, **kwargs: capture_for(*args, **kwargs),
                desync_jobs=jobs,
            )
            panel.root_problem = lambda panel=panel: _root_problem(panel.cfg)
            panel.start()
        except OSError as exc:
            logger.error("панель управления не запущена (порт %d): %s", cfg.panel.port, exc)
            return None
    if panel is not None:
        panel.configure(cfg, daemon)
    return panel


def _cmd_run(args, cfg: config.Config, paths: Paths, logger) -> int:
    from .daemon import Daemon, ShutdownTiming
    from .desync.jobs import Jobs
    from .watch import notify, zapret2_control
    from .watch.events import NetEvents
    from .watch.status_page import StatusPage

    xray_bin = _require_xray(paths)
    if xray_bin is None:
        return 1
    paths.ensure()
    stop = threading.Event()
    shutdown = ShutdownTiming(stop)
    for name in ("SIGTERM", "SIGINT"):
        with contextlib.suppress(ValueError, AttributeError):  # не главный поток / нет сигнала
            signal.signal(getattr(signal, name), shutdown.request)

    with contextlib.suppress(managed.ManagedError, OSError):
        if managed.drop_telegram(managed.path_for(args.config_path)):
            logger.info("бот Telegram убран из panel.json: Telegram в XGW больше нет")
    with contextlib.suppress(managed.ManagedError, OSError, config.ConfigError):
        panel_file = managed.path_for(args.config_path)
        if managed.split_kernel_direct(panel_file, _lan_devices(cfg, paths)):
            logger.info("российские адреса мимо Xray: общий переключатель разделён — включён у "
                        "этого компьютера и у устройств, что сейчас в сети")
            cfg, _warnings = config.load(args.config_path)
    # Весь дом через пул после перезагрузки — снова режим подписок (actions.house_after_boot).
    with contextlib.suppress(config.ConfigError):
        if cfg.free_pool.mode == "on" and actions.house_after_boot(
                paths, managed.path_for(args.config_path)):
            logger.warning(actions.HOUSE_BOOT_EVENT)
            cfg, _warnings = config.load(args.config_path)
    reloaded = False
    previous = None
    panel = None
    events = None
    current: list = [None]  # демон, которого будят события (после перечитывания — новый)

    def observe_job():
        daemon_cfg = current[0].cfg
        snapshot = status.read_status(paths, max_age=float("inf")) or {}
        capture_mode = capture_for(daemon_cfg, paths).mode()
        budget = zapret2_control.read_probe_budget(paths, daemon_cfg)
        return zapret2_control.card(
            daemon_cfg, snapshot, {"mode": capture_mode}, True,
            probe_budget=budget.status() if budget is not None else None,
        )

    def wake_for_job():
        if panel is not None:
            panel._wake()
        current[0].poke.set()

    jobs = Jobs(
        paths.var / "desync-jobs", args.config_path, observe_job, wake_for_job,
        budget_reader=lambda settings: zapret2_control.read_probe_budget(paths, settings),
    )
    stamp = _stamp(args.config_path)
    normal_stop = False
    try:
        while True:
            capture = capture_for(cfg, paths)
            desync_ready = previous is None or previous.prepare_desync_reload(cfg)
            if not capture.configured or _root_problem(cfg):
                capture = None  # следить не за чем либо нечем: правила меняет только root
            elif reloaded and not desync_ready:
                logger.info("правила перехвата ждут освобождения очереди zapret2")
            elif reloaded and capture.mode() == "on" and getattr(
                capture, "inbound_problem", lambda: ""
            )():
                # Новым правилам нужен inbound, которого у работающего Xray ещё нет
                # (сменили способ перехвата, порт, имя TUN). Прежние правила и прежний
                # Xray согласованы — их и оставляем: демон первым шагом перезапустит
                # Xray с новым конфигом и сразу после этого загрузит новые правила.
                logger.info("правила перехвата обновятся после перезапуска Xray")
            elif reloaded:
                # Настройки изменились — правила (обход, исключения) загружаются заново.
                try:
                    capture.up()
                except CaptureError as exc:
                    logger.error("правила сети не обновлены: %s", exc)
            sinks = notify.build_sinks(cfg, mark=engine.bypass_mark(cfg, logger))
            daemon = Daemon(cfg, paths, xray_bin=xray_bin, capture=capture, sinks=sinks)
            if args.once:
                daemon.refresh_wait = None  # опрос подписок — до конца: шаг один
                try:
                    print(daemon.tick())
                finally:
                    if cfg.watchdog.traffic_metrics_grpc:
                        daemon.close_traffic_metrics()
                    daemon.store.close()
                return 0
            if previous is not None:
                daemon.adopt(previous)
            first_daemon = previous is None
            previous = daemon
            current[0] = daemon
            if first_daemon:
                jobs.recover()
            if events is None and capture is not None:
                # События сети, сна и правил будят демон раньше очередного шага
                # (watch/events.py). Только от root: nft monitor без прав не работает, а
                # без перехвата следить не за чем.
                events = NetEvents(
                    lambda reason: current[0].wake(reason), quiet_rules=Capture.rules_quiet,
                    tun_name=cfg.capture.tun_name, logger=log.get_logger("events"),
                )
                events.start()
            panel = _sync_panel(panel, cfg, paths, args.config_path, daemon, logger, jobs)
            page = None
            try:
                page = StatusPage.from_config(cfg, paths)
                if page is not None:
                    page.start()
            except OSError as exc:
                logger.error("страница статуса не запущена: %s", exc)
                page = None
            try:
                daemon.run(stop, changed=lambda stamp=stamp: _stamp(args.config_path) != stamp,
                           shutdown=shutdown)
            finally:
                if page is not None:
                    with shutdown.cleanup("status_page"):
                        page.stop()
            if stop.is_set():
                normal_stop = True
                break
            # Настройки изменены (config.toml либо панель): перечитываем, не перезапуская
            # процесс. Иначе демон при следующем обновлении подписки вернул бы ядро к прежним.
            # Замена во время чтения должна остаться заметной для следующего цикла.
            stamp = _stamp(args.config_path)
            try:
                cfg, warnings = config.load(args.config_path)
            except config.ConfigError as exc:
                logger.error("%s — работаю с прежними настройками", exc)
                continue
            log.add_secrets(engine.config_secrets(cfg))
            for warning in warnings:
                logger.warning("%s", warning)
            logger.info("настройки перечитаны из %s", args.config_path)
            reloaded = True
    finally:
        cleanup_complete = False
        try:
            # В том числе исключение между выходом run по reload и запуском нового цикла.
            if previous is not None:
                with shutdown.cleanup("final_desync"):
                    try:
                        jobs.stop()
                    finally:
                        previous.close_desync()
            if events is not None:
                with shutdown.cleanup("net_events"):
                    events.stop()
            if panel is not None:
                with shutdown.cleanup("panel"):
                    panel.stop()
            cleanup_complete = True
        finally:
            shutdown.report(logger, complete=normal_stop and cleanup_complete)
    return int(bool(shutdown.failed_phases))


# --- install / uninstall / diag / update-xray / logs ----------------------------


def _system_root_problem(paths: Paths) -> str | None:
    """Для команд, меняющих систему. С XGW_ROOT (тесты) root не нужен."""
    return _root_problem() if paths.root == Path("/") else None


def _run_diag(
    args, cfg: config.Config, paths: Paths, logger, *, net: bool = True, preinstall: bool = False
) -> list:
    from .diag import Diag

    return Diag(
        cfg, paths, logger=logger, net=net,
        config_error=args.config_error, config_warnings=args.config_warnings,
        preinstall=preinstall,
    ).run()


def _cmd_saved_netcheck(paths: Paths, json_output: bool) -> int:
    from . import diag, masking, netcheck

    try:
        saved = masking.mask_obj(netcheck.read_saved(paths))
    except (OSError, sqlite3.Error):
        return _fail("не удалось прочитать сохранённую проверку сети")
    assert isinstance(saved, dict)
    if json_output:
        print(json.dumps(saved, ensure_ascii=False, indent=2))
    elif not saved:
        print("Сохранённой проверки сети нет.")
    else:
        print("Сохранённая проверка сети")
        if at := saved.get("at"):
            print("Проверено " + time.strftime("%d.%m.%Y %H:%M", time.localtime(at)))
        if "took" in saved:
            print(f"Длительность {saved['took']:g} с")
        if checks := saved.get("checks"):
            print(diag.render([diag.Check(**check) for check in checks]))
    return 0


def _cmd_diag(args, cfg: config.Config, paths: Paths, logger) -> int:
    from . import diag

    checks = _run_diag(args, cfg, paths, logger, net=not args.no_net)
    if args.netcheck:
        from . import netcheck

        # Чужие правила фаервола diag уже проверил — второй раз их не показываем.
        checks += netcheck.Netcheck(cfg, paths, logger=logger, firewall=False).run()
    if args.json:
        print(json.dumps([dataclasses.asdict(check) for check in checks],
                         ensure_ascii=False, indent=2))
    else:
        print(diag.render(checks))
    return 1 if any(check.level == diag.FAIL for check in checks) else 0


def _cmd_install(args, cfg: config.Config, paths: Paths, logger) -> int:
    from . import diag
    from .install import SOURCE_ROOT, Installer, choose_lan, set_lan_if

    problem = _root_problem()
    if problem:
        return _fail(problem)
    if args.config:
        return _fail(f"установка читает только {paths.config_file} — положите конфиг туда", 2)
    if args.config_error:
        if paths.config_file.exists():
            return _fail(args.config_error, 2)
        example = SOURCE_ROOT / "config.example.toml"
        try:
            paths.etc.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(example, paths.config_file)
            os.chmod(paths.config_file, 0o600)
        except OSError as exc:
            return _fail(f"не удалось создать {paths.config_file} из {example}: {exc}")
        print(f"Создан {paths.config_file} (права 0600) из примера.")
        if args.yes or not sys.stdin.isatty():
            print(
                "Если Wi-Fi-роутер подключён ко второй сетевой карте, впишите её имя в "
                "network.lan_if; без этого XGW защищает только эту машину.\n"
                "Подписку можно вписать туда же ([[subscriptions]], поле url) или добавить "
                "после установки в панели.\n"
                # До первой установки команды xgw в системе ещё нет.
                "Затем запустите установку ещё раз той же командой "
                "(из каталога проекта — sudo sh packaging/install.sh)"
            )
            return 1
        # Запуск человеком в терминале: спросить про роутер и продолжить без правки файла.
        lan_if = choose_lan()
        if lan_if and not set_lan_if(paths.config_file, lan_if):
            print(f"Не удалось вписать network.lan_if — впишите {lan_if} сами и повторите.")
            return 1
        try:
            cfg, args.config_warnings = config.load(paths.config_file)
        except config.ConfigError as exc:
            return _fail(str(exc), 2)
        args.config_error = ""
        print()
    # Службы и правила прежней установки установка исправит сама — они не повод для --force.
    checks = _run_diag(args, cfg, paths, logger, preinstall=True)
    print(diag.render(checks))
    print()
    return Installer(cfg, paths, logger=logger, checks=lambda: checks).run(
        assume_yes=args.yes, force=args.force
    )


def _cmd_uninstall(args, cfg: config.Config, paths: Paths, logger) -> int:
    from .install import default_ask
    from .uninstall import Uninstaller

    problem = _root_problem()
    if problem:
        return _fail(problem)
    if not args.yes and not default_ask(
        "Удалить XGW и вернуть сеть в состояние до установки?"
    ):
        print("Отменено.")
        return 1
    return Uninstaller(None if args.config_error else cfg, paths, logger=logger).run(
        purge=args.purge
    )


def _cmd_update_xray(args, cfg: config.Config, paths: Paths, logger) -> int:
    from .xraycore.update import update_xray

    problem = _system_root_problem(paths)
    if problem:
        return _fail(problem)
    return update_xray(cfg, paths, logger=logger)


def _cmd_update_singbox(args, cfg: config.Config, paths: Paths, logger) -> int:
    from .sbcore.update import update_singbox

    problem = _system_root_problem(paths)
    if problem:
        return _fail(problem)
    return update_singbox(cfg, paths, logger=logger)


def _cmd_cores(args, cfg: config.Config, paths: Paths, logger) -> int:
    """`xgw cores` — то же, что карточка «Ядра» в панели (cores.py)."""
    from . import cores

    action = args.cores_action or "status"
    if action == "status":
        print(_cores_text(paths))
        return 0
    problem = _system_root_problem(paths)
    if problem:
        return _fail(problem)
    if action == "run-job":
        return cores.run_request(cfg, paths, logger=logger)
    if action == "recover":
        return cores.Job(cfg, paths, logger=logger).recover(
            args.core, before_start=args.before_start)
    installed = {
        core: cores.read_version(core, cores.core_bin(paths, core)) for core in cores.CORES
    }
    if action == "check" or (action == "update" and not args.version):
        try:
            record, events = cores.check(
                cfg, paths, installed, mark=engine.bypass_mark(cfg, logger),
            )
        except cores.ReleaseCheckBusy as exc:
            return _fail(str(exc))
        from .watch.notify import Notifier

        notifier = Notifier(paths.db_file, cfg.notify.min_interval_min, logger=logger)
        for text, notify in events:
            notifier.event("cores", text, notify=notify)
        if action == "check":
            print(_cores_text(paths))
            return 1 if record.get("error") else 0
        latest = (record.get(args.core) or {}).get("latest") or {}
        if not latest.get("version"):
            error = (record.get(args.core) or {}).get("error")
            return _fail(f"не удалось узнать выпуски на GitHub: {error}" if error
                         else f"на GitHub нет {cores.TITLES[args.core]} новее установленного")
        args.version = latest["version"]
    if cores.job_active(paths, time.time()):
        return _fail("уже идёт обновление или возврат ядра — дождитесь итога (xgw cores)")
    job = cores.Job(cfg, paths, logger=logger)
    if action == "update":
        return job.run(args.core, "update", args.version, reason="cli")
    return job.run(args.core, "rollback", reason="cli")


def _cores_text(paths: Paths) -> str:
    from . import cores

    installed = {
        core: cores.version_text(cores.read_version(core, cores.core_bin(paths, core)))
        for core in cores.CORES
    }
    card = cores.panel_state(paths, installed, singbox_shown=True, now=time.time())
    lines = []
    for row in card["rows"]:
        title, core = row["title"], row["core"]
        if not row["installed"]:
            lines.append(f"{title}: не установлен")
            continue
        origin = ("принята шлюзом после обновления из панели" if row["accepted"]
                  else "проверена XGW" if row["installed"] == row["baseline"]
                  else f"не та версия: XGW проверен на {row['baseline']}")
        lines.append(f"{title} {row['installed']} — {origin}")
        if row["withdrawn"]:
            lines.append("  убрана с GitHub разработчиками — обновите ядро")
        latest = row["latest"]
        if latest:
            kind = ", предварительный выпуск" if latest.get("prerelease") else ""
            lines.append(f"  на GitHub: {latest['version']}{kind} — sudo xgw cores update {core}")
        if row["previous"]:
            lines.append(f"  прежняя версия {row['previous']} — sudo xgw cores rollback {core}")
        if row["watch_until"]:
            lines.append("  наблюдение до " + time.strftime(
                "%d.%m %H:%M", time.localtime(float(row["watch_until"]))))
        rejected = row["rejected"]
        if rejected:
            lines.append(
                f"  не прошла проверку: {rejected.get('version')} — {rejected.get('reason')}"
            )
    if card["checked"]:
        when = time.strftime("%d.%m.%Y %H:%M", time.localtime(float(card["checked"])))
        lines.append(f"Выпуски на GitHub проверены {when}"
                     + (f", ошибка: {card['error']}" if card["error"] else ""))
    else:
        lines.append("Выпуски на GitHub ещё не проверялись: sudo xgw cores check")
    job = card["job"]
    if card["queued"]:
        lines.append("Задание ждёт запуска службы")
    elif job:
        words = {"running": "идёт", "ok": "готово", "failed": "не удалось"}
        state = words.get(job.get("state"), "")
        lines.append(f"Последнее задание ({state}): {job.get('text') or job.get('stage') or ''}")
    return "\n".join(lines)


def _cmd_core(args, cfg: config.Config, paths: Paths, logger) -> int:
    """Ядро сервера — то же, что переключатель в панели (panel.json)."""
    outcome = actions.set_core(paths, managed.path_for(args.config_path), args.server, args.core)
    if not outcome.ok:
        return _fail(outcome.text, outcome.code)
    logger.info("%s", outcome.text)
    print(outcome.text)
    return 0


def _cmd_pool(args, cfg: config.Config, paths: Paths, logger) -> int:
    """`xgw pool` — то же, что карточка «Бесплатные серверы» в панели (freepool/)."""
    if args.pool_action == "mode":
        from .freepool import traffic as fptraffic

        ready = len(fptraffic.admitted(cfg, paths, time.time())) if args.mode == "on" else None
        outcome = actions.set_pool_mode(paths, managed.path_for(args.config_path), args.mode,
                                        ready=ready)
        if not outcome.ok:
            return _fail(outcome.text, outcome.code)
        logger.info("%s", outcome.text)
        print(outcome.text + ". Демон применит режим на ближайшем шаге")
        return 0
    if args.pool_action in ("pause-background", "resume-background"):
        problem = _system_root_problem(paths)
        if problem:
            return _fail(problem)
        outcome = actions.set_pool_background(paths, args.pool_action == "pause-background")
        if not outcome.ok:
            return _fail(outcome.text, outcome.code)
        print(outcome.text)
        return 0
    if args.pool_action in ("refresh", "test"):
        problem = _system_root_problem(paths)
        if problem:
            return _fail(problem)
        outcome = (actions.request_pool_refresh(paths, cfg, args.source)
                   if args.pool_action == "refresh"
                   else actions.request_pool_test(paths, cfg, args.variant_id))
        if not outcome.ok:
            return _fail(outcome.text, outcome.code)
        print(outcome.text)
        return 0
    if args.pool_action == "select":
        problem = _system_root_problem(paths)
        if problem:
            return _fail(problem)
        if args.reset and args.policy:
            return _fail("--reset применяется без --policy", 2)
        outcome = actions.set_pool_selection(
            paths, args.config_path, args.region, None if args.reset else args.policy or "strict",
        )
        if not outcome.ok:
            return _fail(outcome.text, outcome.code)
        print(outcome.text)
        return 0
    if args.pool_action == "pin":
        outcome = actions.set_pool_pin(
            paths, managed.path_for(args.config_path), cfg, args.server,
            config_path=args.config_path,
        )
        if not outcome.ok:
            return _fail(outcome.text, outcome.code)
        logger.info("%s", outcome.text)
        print(outcome.text + ". Демон применит выбор на ближайшем шаге")
        return 0
    if args.pool_action == "stats":
        from .freepool import stats as poolstats

        try:
            rows = poolstats.read_report(paths, args.days)
        except (OSError, sqlite3.Error) as exc:
            return _fail(f"дневник пула не прочитан: {exc} — нужен sudo")
        print(poolstats.text(rows))
        return 0
    if args.pool_action == "candidates":
        from .freepool import traffic as fptraffic

        now = time.time()
        if args.pilot and (not args.json or args.region is not None):
            return _fail("--pilot требует --json и текущий регион пула без --region", 2)
        if args.tls_timing and args.checked_since is None:
            return _fail("--tls-timing требует --checked-since", 2)
        if args.checked_since is not None and not 1 <= args.checked_since <= now:
            return _fail("--checked-since ожидает прошедшее время в секундах Unix", 2)
        horizons = tuple(sorted(set(args.horizon_minutes)))
        if len(horizons) > 6 or any(not 1 <= minute <= 1440 for minute in horizons):
            return _fail("--horizon-minutes: до 6 разных значений от 1 до 1440", 2)
        try:
            report = fptraffic.candidate_report(
                cfg, paths, now, region=args.region, explain=args.explain,
                checked_since=args.checked_since, tls_timing=args.tls_timing,
                horizon_minutes=horizons,
            )
        except (OSError, ValueError, RecursionError):
            return _fail("не удалось прочитать кеш кандидатов бесплатного пула")
        if args.pilot:
            from .freepool import stats as poolstats

            live = poolstats.read_status(paths)
            report["pilot"] = poolstats.pilot_readiness(cfg, live, time.time(), report["eligible"])
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(fptraffic.render_candidate_report(report))
        return 0
    from .freepool import pool as pooling

    if args.pool_action == "sources":
        now = time.time()
        summary = pooling.sources(cfg, paths, now, leases=args.leases)
        if args.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            print(pooling.render_sources(summary, now) or "Источники бесплатного пула не заданы")
        return 0

    from .freepool import backend as backending

    # Сводка демона (её же показывает панель): только он знает, годится ли бэкенд туннелей.
    # Отчёт М2а: своя сводка CLI писала «проверка туннелем недоступна: ещё не проверялся» при
    # четырёх поднятых туннелях. Демона нет — своя, бэкенд проверяется здесь же (без уборки
    # поколений: ими ведает демон).
    max_age = max(3.0 * cfg.watchdog.interval_s, 180.0)
    snapshot = None if _daemon_down(paths) else status.read_status(paths, max_age)
    summary = (snapshot or {}).get("free_pool")
    if not isinstance(summary, dict):
        pool = pooling.FreePool(cfg, paths, logger=logger)
        pool.backend_problem = (backending.unavailable(paths, cmd.run) if os.geteuid() == 0
                                else "проверяет демон — запустите через sudo")
        summary = pool.summary()
    else:
        from .freepool.store import PoolStore

        store = PoolStore(paths)
        try:
            pending = [name for name in store.refresh_requests() if name in cfg.free_pool.providers]
        except (OSError, ValueError):
            pending = []
            logger.warning("очередь опроса бесплатного пула не читается")
        try:
            test_pending = store.test_request() is not None
        except (OSError, ValueError):
            test_pending = False
            logger.warning("очередь проверки кандидата бесплатного пула не читается")
        summary = {**summary, "background_paused": store.background_paused(),
                   "refresh_pending": pending, "test_pending": test_pending}
    summary["selection"] = {"region": cfg.free_pool.region, "policy": cfg.free_pool.region_policy}
    if getattr(args, "json", False):
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(pooling.render(summary, time.time()))
    return 0


def _cmd_pool_rollback_check(config_path: Path, as_json: bool) -> int:
    """Проверить сохранённые назначения и регион в одной загрузке настроек."""
    from .freepool import traffic as fptraffic

    try:
        cfg, _warnings = config.load(config_path, ignore_pool_selection=True)
    except config.ConfigError as exc:
        return _fail(str(exc), 1)
    toml = {"region": cfg.free_pool.region, "policy": cfg.free_pool.region_policy}
    selection = cfg.managed.free_pool_selection
    assigned = len(fptraffic.pool_devices(cfg))
    blockers = {}
    if fptraffic.whole_house(cfg):
        blockers["whole_house"] = "Верните весь дом с бесплатного пула на подписку."
    if assigned:
        blockers["assigned_devices"] = f"Верните на подписку устройства пула ({assigned})."
    if selection is not None:
        blockers["saved_selection"] = "Снимите ручной выбор региона через xgw pool select --reset."
    if as_json:
        print(json.dumps({
            "mode": cfg.free_pool.mode,
            "assigned_devices": assigned,
            "saved_selection": selection,
            "rollback_selection": toml,
            "blockers": list(blockers),
        }))
    else:
        current = selection or toml
        print(f"Сохранённый регион {current['region']} ({current['policy']}). "
              f"После отката {toml['region']} ({toml['policy']}).")
        for message in blockers.values():
            print(message)
        if not blockers:
            print("По сохранённым настройкам FreePool препятствий к откату нет.")
    return 2 if blockers else 0


def _cmd_pool_stats_json(paths: Paths, days: int, *, readiness: bool = False) -> int:
    from .freepool import stats as poolstats

    try:
        snapshot = poolstats.read_snapshot(paths, days)
    except (OSError, sqlite3.Error) as exc:
        return _fail(f"дневник пула не прочитан: {exc}")
    if readiness:
        snapshot_status = poolstats.read_status(paths)
        snapshot["readiness"] = poolstats.readiness(snapshot_status, time.time())
    print(json.dumps(snapshot, allow_nan=False))
    return 0


PANEL_WAIT = 15.0  # сколько ждать, пока только что запущенный демон откроет панель


def _panel_answers(port: int) -> bool:
    from .watch import panel

    return panel.wait_ready(port, PANEL_WAIT)


def _panel_silent(port: int) -> str:
    return (
        f"панель не отвечает (127.0.0.1:{port}): демон XGW не запущен или порт занят другой "
        "программой — см. xgw diag"
    )


def _panel_login_hop(paths: Paths) -> int:
    """`xgw panel --login` от имени человека (пункт «Войти заново» у ярлыка «XGW»):
    pkexec спрашивает пароль администратора окном Ubuntu и запускает эту же команду от
    root — она и откроет панель."""
    try:
        code = desktop.as_admin([str(paths.launcher), "panel", "--login"])
    except desktop.DesktopError as exc:
        desktop.notify(None, str(exc))
        return _fail(str(exc))
    if code == desktop.PKEXEC_DISMISSED:
        return 1  # окно пароля закрыли — человек передумал, сообщать не о чем
    if code == desktop.PKEXEC_REFUSED:
        text = "вход в панель не выполнен: пароль администратора не принят"
        desktop.notify(None, text)
        return _fail(text)
    return code  # о прочих сбоях команда от root сообщила сама


def _panel_login(cfg: config.Config, paths: Paths) -> int:
    """`xgw panel --login` от root (через pkexec или sudo): одноразовая ссылка входа
    открывается в браузере того, кто запустил команду, в его сеансе."""
    from .watch import panel

    user = desktop.invoking_user()

    def fail(text: str) -> int:
        desktop.notify(user, text)
        return _fail(text)

    if user is None:
        return fail(
            "не видно, кто запустил команду: войдите пунктом «Войти заново» у ярлыка «XGW» "
            "или откройте ссылку, которую печатает sudo xgw panel"
        )
    if not _panel_answers(cfg.panel.port):
        return fail(_panel_silent(cfg.panel.port))
    if not desktop.graphical(user):
        return fail(
            f"у пользователя {user.name} нет графического сеанса — откройте ссылку, которую "
            "печатает sudo xgw panel"
        )
    try:
        desktop.open_url(user, panel.login_address(cfg, panel.new_login(paths)))
    except (desktop.DesktopError, OSError) as exc:
        return fail(str(exc))
    print(f"Панель открыта в браузере пользователя {user.name}, вход выполнен.")
    return 0


def _panel_gui_login(cfg: config.Config, paths: Paths) -> int:
    """`xgw panel --gui-login` от root через pkexec (кнопка «Войти» окна XGW): одноразовый код
    входа и порт панели — одной строкой JSON в вывод, который читает окно. Код годится один
    раз и LOGIN_TTL секунд; постоянный токен панели наружу не выходит. Только для того, кто
    запустил pkexec или sudo: от самого root вход окну не нужен."""
    from .watch import panel

    if desktop.invoking_user() is None:
        return _fail("код входа выдаётся только окну XGW (через pkexec): запустите xgw gui")
    if not _panel_answers(cfg.panel.port):
        return _fail(_panel_silent(cfg.panel.port))
    if not panel.read_token(paths):
        problem = _system_root_problem(paths)
        if problem:
            return _fail(problem)
        panel.ensure_token(paths)
    print(json.dumps({"port": cfg.panel.port, "code": panel.new_login(paths)}), flush=True)
    return 0


def _cmd_panel(args, cfg: config.Config, paths: Paths, logger) -> int:
    from .watch import panel

    if not cfg.panel.enabled:
        return _fail("панель выключена: [panel] enabled = false в config.toml", 2)
    if args.gui_login:
        return _panel_gui_login(cfg, paths)
    if args.login:
        return _panel_login(cfg, paths)
    problem = _system_root_problem(paths)
    if problem:
        return _fail(problem)
    if args.open and not _panel_answers(cfg.panel.port):
        return _fail(_panel_silent(cfg.panel.port))
    try:
        url = panel.login_address(cfg, panel.new_login(paths))
    except OSError:
        return _fail("не удалось создать одноразовую ссылку входа в панель")
    if args.open:
        if not webbrowser.open(url):
            return _fail(f"браузер не открылся — откройте ссылку вручную: {url}")
        return 0
    print(f"Панель XGW: {url}")
    print(
        f"Откройте ссылку в браузере на этой машине в течение {panel.LOGIN_TTL} с. "
        "Для закладки используйте адрес панели после входа."
    )
    return 0


def _cmd_traffic(args, cfg: config.Config, paths: Paths, logger) -> int:
    """Расход трафика по устройствам, подпискам и выходам (usage.py) за --days дней."""
    from . import usage

    try:
        found = usage.report(cfg, paths, max(1, args.days))
    except (OSError, sqlite3.Error) as exc:
        return _fail(f"учёт трафика не прочитан: {exc} — нужен sudo")
    except ValueError as exc:
        return _fail(str(exc), 2)
    if args.json:
        print(json.dumps(found, ensure_ascii=False, indent=2))
    else:
        print(usage.text(found))
    return 0


def _cmd_logs(args, cfg: config.Config, paths: Paths, logger) -> int:
    from . import diag, logs

    if not args.export:
        return logs.show(max(1, args.lines), args.follow, paths)
    out_path = Path(args.out) if args.out else (
        Path.cwd() / time.strftime("xgw-logs-%Y%m%d-%H%M%S.tar.gz")
    )
    try:
        names = logs.export(
            None if args.config_error else cfg, paths, out_path, config_path=args.config_path,
            diag_text=lambda: diag.render(_run_diag(args, cfg, paths, logger, net=False)),
            owner=logs.sudo_owner(),  # под sudo архив — тому, кто вызвал, а не root
        )
    except FileExistsError:
        return _fail(f"архив не записан: файл {out_path} уже существует — укажите другое имя")
    except OSError as exc:
        return _fail(f"архив не записан: {exc}")
    print(f"архив без секретов: {out_path}")
    print("в нём: " + ", ".join(names))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
