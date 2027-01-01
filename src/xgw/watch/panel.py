"""Панель управления: http://127.0.0.1:8781/ — графический интерфейс XGW в браузере.

Что умеет: включить и выключить VPN (то же, что `xgw enable` и `xgw disable`),
показать серверы каждой подписки с задержками, закрепить один из них, отключить
сервер или убрать его из списка, добавить и убрать подписку или ссылку сервера,
обновить подписки и проверить запасные серверы, пустить устройство из Wi-Fi-сети
мимо VPN и вернуть его обратно. Карточка «Tailscale» (Т2): вход в tailnet, Tailscale SSH,
панель по tailnet (Serve) и маршрут самого Tailscale. Карточка «Телефоны» (А1
`ANDROID_APP_PLAN.md`): привязка приложения XGW для Android по QR-коду, список телефонов;
рядом с панелью работает API приложения (appapi.py), наружу — через Tailscale Funnel.
Карточка «Проверка сети» (Ф3 `VPN_IMPROVEMENT_PLAN.md`): разовые проверки netcheck.py.

Безопасность:
  * слушает только 127.0.0.1 — из сети панель не открыть; по tailnet её открывает
    Tailscale Serve (https://<шлюз>.<tailnet>.ts.net:8443/, только устройства tailnet), и
    этот адрес принимается, только пока Serve включён из панели;
  * без токена не отдаёт ничего, кроме страницы входа; токен из ссылки сразу
    переезжает в cookie (HttpOnly, SameSite=Strict);
  * запрос с чужим заголовком Host отклоняется — это защита от подмены DNS
    (rebinding), когда сторонний сайт выдаёт себя за 127.0.0.1;
  * менять что-либо можно только запросом POST с заголовком X-XGW-Panel: чужая
    страница в том же браузере такой запрос отправить не может;
  * адреса подписок и ссылки серверов наружу не отдаются — только домен и имя;
  * всё, что приходит из подписок и от устройств, страница вставляет как текст.
"""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import shutil
import socket
import sqlite3
import threading
import time
from collections import Counter
from collections.abc import Callable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .. import (
    __version__,
    actions,
    config,
    cores,
    cost,
    engine,
    log,
    managed,
    masking,
    priority,
    qr,
    tray,
    zapret2,
)
from .. import pin as pinning
from .. import tailscale as ts
from ..config import Config
from ..freepool.store import PoolStore
from ..generator import validate
from ..generator.builder import BALANCER_TAG
from ..model import blocked_server_name, subscription_responding
from ..net import cmd, dnsmasq, lan, nft
from ..net.capture import Capture
from ..parsers.common import parse_links_text
from ..paths import Paths, atomic_write_text
from ..phones import Phones
from ..store import SubscriptionCache
from . import httpbound, panel_server_requests, server_geo, status
from . import record as recording
from .appapi import AppApi
from .panel_netcheck import PanelNetcheck
from .panel_pool import PanelPool
from .panel_traffic import PanelTraffic
from .record import MAX_SECONDS, Recorder, RecordError
from .speed import SKIP_PRICE

COOKIE = "xgw_panel"
HEADER = "X-XGW-Panel"
MAX_BODY = 65536
MAX_DRAIN = 1 << 20  # сколько лишнего дочитать, прежде чем отказать
SELECT_TTL = 3.0  # как долго помнить ответ ядра о выбранном сервере
EVENTS = 30
LOGIN_TTL = 60.0  # сколько живёт одноразовый код входа, секунд
# Как долго помнить, что ответил CLI tailscale (страница опрашивает каждые 3 с): минуту, пока
# Tailscale работает и ничего не идёт; 10 с — пока идут вход, Serve или Funnel или Tailscale
# не в работе (ждём входа). Отчёт 0.2.0: открытая вкладка стоила ~4 % ядра, из них ~2,5 % —
# запущенные программы, в основном эти (раньше — раз в 10 с всегда).
TS_TTL = 60.0
TS_TTL_BUSY = 10.0
TS_JOBS = ("login", "serve", "funnel")  # фоновые команды карточки (_ts_jobs)
TS_WAIT = 10.0  # сколько действие карточки ждёт ссылку входа или итог Serve
PIN_TTLS = ("10m", "1h", "6h", "24h")
MANUAL = "manual"  # источник серверов, заданных отдельными ссылками
# Свой сервер устройства демон применяет сразу, не дожидаясь окна перезапуска (отчёт Ф4).
ROUTE_RESTART = ("Применяется сразу; если для этого нужен перезапуск Xray, соединения всех "
                 "устройств прервутся на пару секунд")
# Устройство через бесплатный пул (М2б.1): что владельцы серверов видят и что будет без них.
POOL_ROUTE_NOTE = ("Владельцы бесплатных серверов неизвестны и видят, к каким сайтам идёт "
                   "устройство: содержимое сайтов с https защищено, без https — нет. Российские "
                   "домены (.ru, .su, .рф) — напрямую, как у всех")
POOL_ROUTE_CLOSED = ("Пока бесплатных серверов нет, зарубежные сайты у устройства закрыты: "
                     "через подписку оно не пойдёт")
# Как часто сервер проверяет, не пора ли остановиться: столько самое большее ждёт
# остановка демона (по умолчанию в http.server — 0,5 с).
# Панель — по 127.0.0.1 и по tailnet (Tailscale Serve): соединений сразу не больше, чем нужно
# нескольким вкладкам, и срок на чтение запроса (пятый аудит, A2; httpbound.py).
PANEL_CONNECTIONS = 32
PANEL_READ_DEADLINE = 20.0
STATE_SLOW_SECONDS = 1.0
STATE_TIMING_INTERVAL = 60.0
SHUTDOWN_POLL = 0.1
_STATE_META_READ = (
    "SELECT (SELECT value FROM meta WHERE key = ?) AS pin, "
    "(SELECT value FROM meta WHERE key = ?) AS probe_budget",
    (pinning.META, zapret2.BUDGET),
)
_ORDER = {"member": 0, "spare": 1, "waiting": 2, "disabled": 3, "skipped": 4}
_VERDICTS = {"OK": 0, "SLOW": 1, None: 2}  # запасные: сначала пригодные к замене
_SERVER_WORDS = {
    "enabled": ("включён", "включено"),
    "disabled": ("отключён", "отключено"),
    "removed": ("убран из списка", "убрано из списка"),
}
UI_DIR = Path(__file__).resolve().parent.parent / "ui"
_STATIC = {
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/icon.svg": ("icon.svg", "image/svg+xml"),
    "/zapret2.css": ("zapret2.css", "text/css; charset=utf-8"),
    "/zapret2.js": ("zapret2.js", "text/javascript; charset=utf-8"),
}
PANEL_UI_FILES = (
    "index.html", "login.html", "zapret2.html",
    *(name for name, _content_type in _STATIC.values()),
    "zapret2.LICENSE.txt", "zapret2.NOTICE.txt",
)
_CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
)
_LINK_SCHEMES = (
    "vless://", "vmess://", "trojan://", "ss://", "hysteria2://", "hy2://",
    "tuic://", "anytls://", "wireguard://", "wg://", "socks://",
)
PAGE_SIGNALS = ("seen", "focused", "hidden", "closed")  # вкладка панели — для tray.open_panel


def require_ui_files(directory: Path) -> None:
    """Validate the files served by the packaged panel."""
    directory = directory.absolute()
    if not directory.is_dir() or directory.resolve() != directory:
        raise OSError(f"Отсутствует обычный каталог веб-панели: {directory}")
    for name in PANEL_UI_FILES:
        asset = directory / name
        if asset.is_symlink() or not asset.is_file() or not asset.stat().st_size:
            raise OSError(f"Отсутствует обычный непустой файл веб-панели: {asset}")


def token_file(paths: Paths) -> Path:
    return paths.panel_token_file


def read_token(paths: Paths) -> str:
    with contextlib.suppress(OSError, UnicodeError):
        return token_file(paths).read_text(encoding="ascii").strip()
    return ""


def ensure_token(paths: Paths) -> str:
    """Токен панели; создаётся при первой надобности, лежит в /var/lib/xgw (0600)."""
    token = read_token(paths)
    if not token:
        token = secrets.token_urlsafe(24)
        atomic_write_text(token_file(paths), token + "\n", mode=0o600)
    return token


def address(cfg: Config) -> str:
    return f"http://127.0.0.1:{cfg.panel.port}/"


def login_dir(paths: Paths) -> Path:
    return paths.run / "panel-login"


def _login_digest(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def new_login(paths: Paths, now: Callable[[], float] | None = None) -> str:
    """Одноразовый код для CLI, установки и ярлыка «Войти заново».
    Код годится один раз и только LOGIN_TTL секунд. На диске —
    не код, а его SHA-256, в каталоге, который читает только root."""
    now = now or time.time
    directory = login_dir(paths)
    directory.mkdir(parents=True, exist_ok=True)
    os.chmod(directory, 0o700)
    for stale in directory.iterdir():
        with contextlib.suppress(OSError):  # другой процесс мог убрать его сам
            if now() - stale.stat().st_mtime > LOGIN_TTL:
                stale.unlink()
    code = secrets.token_urlsafe(24)
    fd = os.open(directory / _login_digest(code), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(fd)
    return code


def use_login(paths: Paths, code: str, now: Callable[[], float] | None = None) -> bool:
    """Код входа годен: есть, не старше LOGIN_TTL. Проверенный код гасится сразу."""
    if not code or len(code) > 64:
        return False
    now = now or time.time
    path = login_dir(paths) / _login_digest(code)
    try:
        age = now() - path.stat().st_mtime
        path.unlink()
    except OSError:  # кода нет: уже использован, устарел и убран либо выдуман
        return False
    # Часы файловой системы грубее, чем time.time(): только что выданный код не должен
    # оказаться «из будущего».
    return -1.0 <= age <= LOGIN_TTL


def login_address(cfg: Config, code: str) -> str:
    return f"{address(cfg)}?login={code}"


def tailnet_address(name: str) -> str:
    """Панель по tailnet (Tailscale Serve): имя шлюза в tailnet и порт SERVE_PORT."""
    return f"https://{name}:{ts.SERVE_PORT}/"


def wait_ready(port: int, wait: float = 15.0) -> bool:
    """Панель принимает соединения; только что запущенному демону даётся wait секунд."""
    deadline = time.monotonic() + wait
    while True:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.0):
                return True
        except OSError:
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.3)


def _shared(entry: dict) -> dict:
    """Поля строки сервера, общие для участника и запасного: последний замер скорости
    (watch/speed.py), ждёт ли сервер замера, профиль обхода и ядро."""
    return {
        "speed_mbps": entry.get("speed_mbps"), "speed_ts": entry.get("speed_ts"),
        "speed_error": entry.get("speed_error") or "",
        "speed_busy": bool(entry.get("speed_busy")),
        "speed_note": entry.get("speed_note") or "",
        "speed_queued": bool(entry.get("speed_queued")),
        # 0.1.18: скорость «из трафика» (ТЗ R5), части суммарного замера, выученный обход и
        # «нестабилен по ТСПУ» (ТЗ R1).
        "speed_passive_mbps": entry.get("speed_passive_mbps"),
        "speed_passive_ts": entry.get("speed_passive_ts"),
        "speed_test_mbps": entry.get("speed_test_mbps"),
        "speed_bg_mbps": entry.get("speed_bg_mbps"),
        "escalation": entry.get("escalation"),
        "unstable_until": entry.get("unstable_until"),
        "closed_ts": entry.get("closed_ts"),
        "fragment": bool(entry.get("fragment")),
        "profile": entry.get("profile") or "", "core": entry.get("core") or "",
        # Сетевая задержка (RTT, 0.2.0) — отдельно от времени пробы целиком (delay_ms) — и
        # рейтинг сервера (rating.py).
        "rtt_ms": entry.get("rtt_ms"), "rtt_ts": entry.get("rtt_ts"),
        "score": entry.get("score"),
    }


class Refused(Exception):
    """Запрос отклонён; code — статус HTTP, текст — для человека."""

    def __init__(self, code: HTTPStatus, text: str) -> None:
        super().__init__(text)
        self.code = code


class Panel:
    def __init__(
        self,
        paths: Paths,
        config_path: Path,
        token: str | None,
        *,
        port: int,
        logger=None,
        root_problem: Callable[[], str | None] = actions.root_problem,
        capture_factory: Callable[..., Capture] = Capture,
        runner: Callable[..., str] = cmd.run,
        which: Callable[[str], str | None] = shutil.which,
        spawn: ts.Spawn = ts.spawn,
        sys_net: Path | None = None,
        app_port: int | None = None,
        status_reader: Callable[[], dict] | None = None,
        desync_jobs=None,
    ) -> None:
        self.paths = paths
        self.config_path = Path(config_path)
        self._token = token
        self.port = port
        self.log = logger or log.get_logger("panel")
        self.root_problem = root_problem
        self.capture_factory = capture_factory
        self.runner = runner
        self.which = which
        self.spawn = spawn
        self.sys_net = sys_net
        self.ts_wait = TS_WAIT
        self.cfg = Config()
        self.daemon = None
        self._lock = threading.Lock()  # одно действие за раз
        self._state_timing_lock = threading.Lock()
        self._last_state_timing = float("-inf")
        # Кто действует в этом потоке, если не панель (act(origin=…)), и события действия.
        self._acting = threading.local()
        self._selecting: tuple[float, list[str]] = (0.0, [])
        self._labels: dict[str, str] = {}
        self._server: httpbound.BoundedServer | None = None
        self._thread: threading.Thread | None = None
        self._ts_card: tuple[float, dict | None] = (0.0, None)
        self._ts_sync_stop = threading.Event()
        self._ts_sync_thread: threading.Thread | None = None
        self._ts_jobs: dict[str, ts.Job] = {}  # «login», «serve», «funnel» — фоновые команды
        self._ts_running: frozenset[str] = frozenset()  # какие из них шли при прошлом опросе
        self.phones = Phones(paths)
        self.app_port = app_port  # None — API приложения не запускается (тесты панели)
        self.status_reader = status_reader
        self._status_runtime = None
        self.app_api: AppApi | None = None
        # Запись трафика устройства: кнопка в строке устройства (record.py).
        self.recorder = Recorder(paths.records_dir, on_done=self._event)
        self._netcheck = PanelNetcheck(paths, runner, self.log)
        self._pool = PanelPool(paths, self.log, lambda: self.cfg)
        self._traffic = PanelTraffic(paths, self.log)
        # Вкладка панели на этой машине (time.monotonic, 0 — не было): seen — опрашивала шлюз
        # (она на экране), focused — опрашивала, будучи в фокусе, hidden — скрылась (окно
        # свёрнуто или открыта другая вкладка), closed — закрылась. Ярлык и значок по ним
        # выводят её окно вперёд вместо новой вкладки (tray.open_panel).
        self._page = dict.fromkeys(PAGE_SIGNALS, 0.0)
        from ..desync.jobs import Jobs

        self._owns_desync_jobs = desync_jobs is None
        self.desync_jobs = desync_jobs if desync_jobs is not None else Jobs(
            paths.var / "desync-jobs", self.config_path,
            lambda: self.zapret2_overview()["zapret2"], self._wake,
            budget_reader=self._probe_budget,
        )

    @classmethod
    def from_config(cls, cfg: Config, paths: Paths, config_path: Path, **kwargs) -> Panel | None:
        """Панель по config.toml; None — она выключена ([panel] enabled = false)."""
        if not cfg.panel.enabled:
            return None
        kwargs.setdefault("app_port", cfg.panel.app_port)
        ensure_token(paths)
        panel = cls(paths, config_path, None, port=cfg.panel.port, **kwargs)
        panel.configure(cfg)
        return panel

    def configure(self, cfg: Config, daemon=None) -> None:
        """Новые настройки и новый демон после перечитывания конфига."""
        self.cfg = cfg
        self.daemon = daemon

    # --- запуск ------------------------------------------------------------------

    def start(self) -> None:
        if self._netcheck.closed:
            self._netcheck = PanelNetcheck(self.paths, self.runner, self.log)
        if self._owns_desync_jobs:
            self.desync_jobs.recover()
        panel = self

        class Handler(httpbound.DeadlineHandler):
            timeout = 15
            # Срок на чтение запроса (пятый аудит, A2): у GET и HEAD его снимает handle(), у POST —
            # _read_body, когда тело прочитано; ответ им не ограничен.
            read_deadline = PANEL_READ_DEADLINE
            server_version = "xgw"
            sys_version = ""

            def log_message(self, *_args) -> None:
                """Запросы не журналируются: в адресе может быть токен."""

            def do_GET(self) -> None:
                panel.handle(self, "GET")

            def do_HEAD(self) -> None:
                panel.handle(self, "HEAD")

            def do_POST(self) -> None:
                panel.handle(self, "POST")

        self._server = httpbound.BoundedServer(
            ("127.0.0.1", self.port), Handler, slots=PANEL_CONNECTIONS, label="панель",
            log=self.log,
        )
        self.port = self._server.server_address[1]
        if self.status_reader is None:
            from .panel_status_runtime import StatusRuntime

            runtime = StatusRuntime.for_panel(self.paths, self.zapret2_status, self.log)
            if runtime is not None:
                runtime.start()
                self._status_runtime = runtime
                self.status_reader = runtime.read
        self._thread = threading.Thread(
            target=self._server.serve_forever, name="xgw-panel", daemon=True,
            kwargs={"poll_interval": SHUTDOWN_POLL},
        )
        self._thread.start()
        self.log.info("панель управления слушает 127.0.0.1, порт %d", self.port)
        if self.app_port is not None:
            api = AppApi(self, self.phones, port=self.app_port, logger=self.log)
            try:
                api.start()
            except OSError as exc:  # панель работает и без API приложения
                self.log.error("API приложения не запущен (порт %d): %s", self.app_port, exc)
            else:
                self.app_api = api
        self._ts_sync_stop = threading.Event()
        self._ts_sync_thread = threading.Thread(
            target=self._watch_tailnet_name, args=(self._ts_sync_stop,),
            name="xgw-tailnet-name", daemon=True,
        )
        self._ts_sync_thread.start()

    def stop(self) -> None:
        self._ts_sync_stop.set()
        if self._ts_sync_thread is not None:
            self._ts_sync_thread.join(timeout=1)
            self._ts_sync_thread = None
        self._netcheck.close()
        if self._owns_desync_jobs:
            self.desync_jobs.stop()
        self.recorder.stop()
        if self.app_api is not None:
            self.app_api.stop()
            self.app_api = None
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None
        if self._status_runtime is not None:
            self._status_runtime.close()
            self._status_runtime = None
            self.status_reader = None

    # --- что показать -------------------------------------------------------------

    def _capture(self, cfg: Config | None = None) -> Capture:
        return self.capture_factory(self.cfg if cfg is None else cfg, self.paths, logger=self.log)

    def _open_db(self) -> sqlite3.Connection:
        conn = sqlite3.connect(f"{self.paths.db_file.as_uri()}?mode=ro", uri=True, timeout=2)
        conn.row_factory = sqlite3.Row
        return conn

    def _db_once(self, query: str, args: tuple) -> list[sqlite3.Row]:
        with contextlib.closing(self._open_db()) as conn:
            return conn.execute(query, args).fetchall()

    def _db(self, query: str, args: tuple = ()) -> list[sqlite3.Row]:
        """Чтение состояния отдельным соединением только для чтения."""
        try:
            return self._db_once(query, args)
        except sqlite3.Error:
            return []

    def _pin(self, now: float) -> dict | None:
        """Ручной выбор сервера (pin.py): until — null, если бессрочный; down — выбранный
        не отвечает, трафик ведёт автовыбор."""
        rows = self._db("SELECT value FROM meta WHERE key = ?", (pinning.META,))
        return self._pin_view(rows[0]["value"] if rows else None, now)

    @staticmethod
    def _pin_view(raw: str | None, now: float) -> dict | None:
        pin = pinning.read(raw, now)
        if pin is None:
            return None
        return {
            "tag": str(pin["tag"]), "name": str(pin.get("name") or ""),
            "until": None if pin.get("until") is None else float(pin["until"]),
            "down": pin.get("down") or None,
        }

    def _read_state_meta(self, conn: sqlite3.Connection) -> list[sqlite3.Row]:
        with contextlib.closing(conn.execute(*_STATE_META_READ)) as cursor:
            return cursor.fetchall()

    def _state_snapshot(self) -> tuple[list[dict], dict, bool, list[sqlite3.Row]]:
        return self._netcheck.snapshot_with_meta(EVENTS, self._read_state_meta)

    def _state_meta(
        self, cfg: Config, now: float, rows: list[sqlite3.Row],
    ) -> tuple[dict | None, zapret2.ProbeBudget | None]:
        if not rows:
            return None, None
        row = rows[0]
        return (self._pin_view(row["pin"], now),
                zapret2.read_probe_budget(row["probe_budget"], cfg.zapret2.daily_probe_mb, now=now))

    def _selected(self, xray_ok: bool, now: float) -> list[str]:
        """Какой сервер сейчас выбран ядром (или закреплён)."""
        if not xray_ok:
            return []
        stamp, tags = self._selecting
        if now - stamp < SELECT_TTL:
            return tags
        tags = []
        xray_bin = validate.find_xray(None, self.paths)
        if xray_bin is not None:
            with contextlib.suppress(Exception):
                info = engine.make_api(self.paths, xray_bin).balancer_state(BALANCER_TAG)
                tags = [info.override] if info.override else list(info.selects)
        self._selecting = (now, tags)
        return tags

    def _link_label(self, link: str) -> str:
        label = self._labels.get(link)
        if label is None:
            raws, _meta, _warnings = parse_links_text(link, "manual")
            label = f"{raws[0].protocol} · {raws[0].name}" if raws else "не разобрана"
            label = masking.mask_text(label)
            if len(self._labels) > 1000:
                self._labels.clear()
            self._labels[link] = label
        return label

    def _power(self, mode: str, xray_ok: bool, has_servers: bool) -> dict:
        """Можно ли нажать кнопку и, если нет, почему."""
        problem = self.root_problem()
        if problem:
            return {"can_on": False, "can_off": False, "why": problem}
        if mode == "none":
            return {
                "can_on": False, "can_off": False,
                "why": "перехват выключен в config.toml: capture.local = false и не задан "
                       "network.lan_if",
            }
        if mode in ("on", "open"):
            return {"can_on": False, "can_off": True, "why": ""}
        if not has_servers:
            return {"can_on": False, "can_off": False,
                    "why": "сначала добавьте подписку или ссылку сервера"}
        if not xray_ok:
            return {
                "can_on": False, "can_off": False,
                "why": "Xray не отвечает — с включённым VPN машина осталась бы без интернета",
            }
        return {"can_on": True, "can_off": False, "why": ""}

    def _servers(
        self, members: list[dict], spares: list[dict], quotas: dict | None = None,
        *, cfg: Config, countries: dict[str, str] | None = None,
        include_mobile: bool = False,
    ) -> tuple[list[dict], list[dict]]:
        """Все серверы подписок и отдельно — убранные из списка.

        Список ведёт демон (inventory.json): в нём и серверы, которых в конфиге
        Xray нет, — отключённые, отсеянные фильтрами, ещё не применённые.
        quotas — квоты подписок (subscription-userinfo): у серверов подписок с лимитом
        трафика показывается множитель расхода (cost.py).
        """
        disabled, removed = set(cfg.managed.disabled), set(cfg.managed.removed)
        limited = cost.limited_sources(quotas or {})
        listing, complete = engine.load_inventory_snapshot(self.paths)
        forbidden = engine.excluded_inventory_ids(listing)
        listed = {item.get("fingerprint") for item in listing}
        live: dict[str, tuple[str, dict]] = {}
        for role, entries in (("member", members), ("spare", spares)):
            for entry in entries:
                fingerprint = str(entry.get("fingerprint") or entry.get("tag") or "")
                if len(fingerprint) < 8:
                    # Демон ещё не сопоставил узел с подпиской: в статусе только
                    # начало отпечатка (оно есть в теге). Ищем полный в списке.
                    found = [item for item in listed if str(item).startswith(fingerprint)]
                    if fingerprint and len(found) == 1:
                        fingerprint = found[0]
                if fingerprint:
                    if (blocked_server_name(entry.get("name"))
                            or blocked_server_name(entry.get("tag"))):
                        forbidden.add(fingerprint)
                    live[fingerprint] = (role, entry)
        # A delayed core rebuild must not put a withdrawn entry back into a complete feed.
        # Active traffic is still reported separately by members and spares.
        for fingerprint, (_role, entry) in live.items():
            if not complete and fingerprint not in listed:
                listing.append({
                    "fingerprint": fingerprint, "name": entry.get("name") or "",
                    "source": entry.get("source") or "", "protocol": "", "skip": "",
                })
        rows: list[dict] = []
        gone: list[dict] = []
        seen: set[tuple[str, str]] = set()
        for item in listing:
            fingerprint, source = item.get("fingerprint"), item.get("source") or ""
            # A hide is effective before the daemon refreshes its inventory. Apply it
            # per source, after classifying shared endpoints and merging old core rows.
            if source in cfg.managed.hidden:
                continue
            if (not isinstance(fingerprint, str) or not fingerprint
                    or (source, fingerprint) in seen or item.get("skip") == "retained"):
                continue
            mobile = (fingerprint in forbidden or blocked_server_name(item.get("name"))
                      or (len(fingerprint) < 8 and any(fp.startswith(fingerprint)
                                                     for fp in forbidden)))
            locked = mobile and cfg.managed.mobile_lists is not True
            if locked and not include_mobile:
                continue
            seen.add((source, fingerprint))
            role, entry = live.get(fingerprint, ("", {}))
            row = {
                "fingerprint": fingerprint,
                "name": item.get("name") or entry.get("name") or entry.get("tag") or fingerprint,
                "source": source,
                "protocol": item.get("protocol") or "",
                "priority": priority.level_of(cfg.managed.priority, fingerprint),
                # Какое ядро умеет сервер (dual, xray, singbox) и что закреплено вручную.
                "capability": item.get("core") or "dual",
                "core_pin": cfg.managed.core.get(fingerprint, "auto"),
            }
            if source in limited and not item.get("skip"):
                # Подписка с лимитом трафика: столько байт квоты уходит на байт трафика.
                # У служебных записей («Осталось 5 ГБ») множителя нет — это не серверы.
                row["multiplier"] = cost.multiplier(row["name"], cfg.filters.multiplier_regex)
            if fingerprint in removed:
                if not locked:
                    gone.append(row)
                continue
            if mobile:
                row["mobile"] = True
            if fingerprint in disabled:
                # pending — в ядре он ещё есть: демон уберёт его на ближайшем шаге.
                row.update(status="disabled", pending=bool(role))
            elif locked:
                # Never expose a stale live tag or a pin action while consent is off.
                row.update(status="skipped", skip="label")
            elif role == "member":
                row.update(
                    status="member", tag=entry.get("tag"), alive=entry.get("alive"),
                    delay_ms=entry.get("delay_ms"), dead_since=entry.get("dead_since"),
                    selected=bool(entry.get("selected")),
                    # Основной сервер (watch/speed.py).
                    main=bool(entry.get("main")), **_shared(entry),
                )
            elif role == "spare":
                row.update(
                    status="spare", tag=entry.get("tag"), verdict=entry.get("verdict"),
                    delay_ms=entry.get("delay_ms"),
                    scanned=entry.get("scanned"), reserve=bool(entry.get("reserve")),
                    **_shared(entry),
                )
            elif item.get("skip"):
                row.update(status="skipped", skip=item["skip"])
            else:
                row.update(status="waiting")
            if countries is not None and row["status"] != "skipped":
                # Applied endpoint wins over the subscription name/inventory for live rows.
                tag = entry.get("tag")
                code = countries.get(tag) if tag else item.get("endpoint_country")
                if code:
                    row["endpoint_country"] = code
            rows.append(row)
        rows.sort(key=lambda row: (
            _ORDER[row["status"]], not row.get("selected"),
            row.get("delay_ms") if row.get("delay_ms") is not None else 10**9,
            _VERDICTS.get(row.get("verdict"), 3), row["name"],
        ))
        return rows, gone

    def _core(self, now: float, *, cfg: Config) -> tuple[dict, bool, list[dict], list[dict]]:
        """Последний статус демона: сам снимок, отвечает ли Xray, участники
        (с отметкой, кто выбран сейчас) и запасные.

        Вызывающий код передаёт настройки, взятые перед чтением состояния.
        """
        snapshot = status.read_status(self.paths, max_age=float("inf")) or {}
        xray_ok = bool((snapshot.get("xray") or {}).get("ok")) and (
            now - float(snapshot.get("updated") or 0) < 180
        )
        members = [dict(member) for member in snapshot.get("members") or []]
        spares = [dict(spare) for spare in snapshot.get("spares") or []]
        selected = self._selected(xray_ok, now)
        for member in members:
            member["selected"] = member.get("tag") in selected
            # Основной сервер выключен переключателем — демон снимет его на ближайшем шаге,
            # а панель уже не показывает его основным.
            member["main"] = bool(member.get("main")) and cfg.speed.sticky
        return snapshot, xray_ok, members, spares

    def _wan_sample(self, cfg: Config, daemon=None) -> dict | None:
        """Read link counters without launching route queries on each UI poll."""
        meter = getattr(daemon, "meter", None)
        device = lan.wan_interface(cfg) or getattr(meter, "wan_device", "")
        if (not isinstance(device, str) or not lan.valid_interface(device)
                or device == lan.lan_interface(cfg)):
            return None
        link = (self.sys_net or lan.SYS_NET) / device
        try:
            index = int((link / "ifindex").read_text())
            received = int((link / "statistics/rx_bytes").read_text())
            sent = int((link / "statistics/tx_bytes").read_text())
            if (index <= 0 or min(received, sent) < 0
                    or int((link / "ifindex").read_text()) != index):
                return None
        except (OSError, ValueError):
            return None
        return {"device": device, "ifindex": index, "rx": received, "tx": sent,
                "time_ns": time.monotonic_ns()}

    def state(self) -> dict:
        started = previous = time.monotonic()
        timings: dict[str, int] = {}

        def mark(stage: str) -> None:
            nonlocal previous
            now = time.monotonic()
            timings[stage] = round((now - previous) * 1000)
            previous = now

        cfg, daemon = self.cfg, self.daemon
        now = time.time()
        snapshot, xray_ok, members, spares = self._core(now, cfg=cfg)
        mark("core")
        xray = snapshot.get("xray") or {}
        capture = self.capture_factory(cfg, self.paths, logger=self.log)
        info = capture.describe(check=False)
        mark("capture")
        written = snapshot.get("capture") or {}
        loaded = written.get("loaded")
        # Жизненный цикл перехвата считает демон (daemon.Lifecycle): панель его только
        # показывает строкой «Перехват: …». Демона нет — строки нет.
        lifecycle = {
            "lifecycle": written.get("lifecycle") or "",
            "lifecycle_reason": written.get("lifecycle_reason") or "",
            # Пакеты устройств сети не доходят до Xray (Capture.lan_path) — причина.
            "lan_problem": written.get("lan_problem") or "",
        }

        quotas, errors = snapshot.get("quota") or {}, snapshot.get("sub_errors") or {}
        pool_summary = snapshot.get("free_pool")
        flow = (pool_summary or {}).get("traffic") or {}
        tags = {row["tag"] for row in (*members, *spares) if row.get("tag")}
        if flow.get("tag"):
            tags.add(flow["tag"])
        countries = server_geo.applied_countries(self.paths, tags) if xray_ok else {}
        mark("geoip")
        servers, gone = self._servers(members, spares, quotas, cfg=cfg, countries=countries,
                                      include_mobile=True)
        for row in servers:
            if row["status"] in ("member", "spare"):
                row["responding"] = xray_ok and subscription_responding(
                    row, now, snapshot.get("updated"), scan_minutes=cfg.probe.scan_spares_minutes,
                )
        # A shared endpoint can be listed under several subscriptions. It has
        # one route/tag, so expose one mobile row with all its source names.
        mobile = {}
        for row in servers:
            if row.get("mobile"):
                item = mobile.setdefault(row["fingerprint"], row)
                item.setdefault("sources", []).append(row["source"])
                if blocked_server_name(row["name"]):
                    item["name"] = row["name"]
        servers = [row for row in servers if not row.get("mobile")]
        if countries.get(flow.get("tag")):
            pool_summary = {**pool_summary, "traffic": {
                **flow, "endpoint_country": countries[flow["tag"]],
            }}
        limited = cost.limited_sources(quotas)
        # Сколько серверов дала подписка: вместе с отключёнными, без служебных записей.
        per_source = Counter(row["source"] for row in servers if row["status"] != "skipped")
        cache = SubscriptionCache(self.paths.cache_dir)
        subscriptions = []
        for sub in cfg.subscriptions:
            if not sub.url:
                continue
            error = errors.get(sub.name) or {}
            subscriptions.append({
                "name": sub.name,
                "host": masking.mask_url(sub.url),
                "secure": sub.url.lower().startswith("https://"),
                "http": sub.url.lower().startswith("http://"),
                "allow_http": sub.allow_http,
                "managed": sub.name in cfg.managed.subscriptions,
                "servers": per_source.get(sub.name, 0),
                "fetched": cache.saved_at(sub.name) or None,
                "error": error.get("error") or "",
                "quota": quotas.get(sub.name),
                # Лимит трафика есть (total в subscription-userinfo); иначе — безлимитная.
                "limited": sub.name in limited,
                "user_agent": sub.user_agent,
                "headers": sub.headers,
            })
        # Подписки config.toml, убранные в панели (п. 337): имя и адрес под маской — «Вернуть».
        hidden = [{"name": name, "host": masking.mask_url(url) if url else "—"}
                  for name, url in cfg.managed.hidden.items()]
        links = [
            {
                "id": managed.link_id(link),
                "label": self._link_label(link),
                "managed": link in cfg.managed.links,
            }
            for link in cfg.manual.links
        ]
        mark("catalog")

        devices = self._devices(cfg, info)
        gateway = lan.gateway(cfg)
        events, netcheck_card, events_read_failed, meta_rows = self._state_snapshot()
        mark("devices_events")
        scan_wait = getattr(daemon, "scan_wait", "")
        refresh_wait = getattr(daemon, "refresh_wait_reason", "")
        sources = [sub.name for sub in cfg.subscriptions if sub.url]
        if cfg.manual.links or any(row["source"] == MANUAL for row in servers):
            sources.append(MANUAL)
        pin, probe_budget = self._state_meta(cfg, now, meta_rows)
        whitelist = snapshot.get("whitelist")
        if isinstance(whitelist, dict) and isinstance(whitelist.get("offer"), dict):
            offer = whitelist["offer"]
            if blocked_server_name(offer.get("name")) or not any(
                row.get("tag") == offer.get("tag") for row in servers
            ):
                whitelist = {**whitelist, "offer": None}
        result = {
            "version": __version__,
            "now": now,
            "updated": snapshot.get("updated"),
            "watchdog_failed_at": (snapshot.get("watchdog") or {}).get("tick_failed_at"),
            "state": snapshot.get("state"),
            "action": snapshot.get("action") or "",
            "since": snapshot.get("since"),
            "wan_sample": self._wan_sample(cfg, daemon),
            "xray": {"ok": xray_ok, "version": xray.get("version") or ""},
            "capture": {**info, "loaded": loaded, **lifecycle},
            "power": self._power(info["mode"], xray_ok, bool(members)),
            "members": members,
            "spares": spares,
            # Уровень приоритета серверов, что сейчас в работе (priority.py).
            "tier": snapshot.get("tier"),
            # Мёртвого участника заменить некем; лимитированные в работе из-за приоритета,
            # хотя живы безлимитные (status.class_warning). Пусто — всё в порядке.
            "stranded": snapshot.get("stranded") or "",
            "class_warning": snapshot.get("class_warning") or "",
            # Белые списки (анти-ТСПУ 2.0): предупреждение и сервер, который можно включить.
            "whitelist": whitelist,
            # Бесплатный пул: режим и сводка наблюдения.
            "free_pool": {"mode": cfg.free_pool.mode, "pin": cfg.managed.free_pool_pin,
                          "summary": pool_summary},
            # Резервный выход балансировщика (запасной класса хуже, cost.py).
            "reserve": snapshot.get("reserve"),
            # Основной сервер (speed.sticky): весь трафик через него, остальные наготове.
            "main": snapshot.get("main") if cfg.speed.sticky else None,
            "sticky": {
                "on": cfg.speed.sticky,
                # Замеры скорости: 0 — выключены, основной выбирается по задержке.
                "unlimited_hours": cfg.speed.unlimited_hours,
                "limited_hours": cfg.speed.limited_hours,
                "spare_hours": cfg.speed.spare_hours,
                "guard": cfg.speed.guard,
                "gain_pct": cfg.speed.gain_pct,
                "hold_minutes": cfg.speed.hold_minutes,
            },
            "servers": servers,
            "mobile_servers": list(mobile.values()),
            "mobile_lists": cfg.managed.mobile_lists is True,
            "removed": gone,
            "sources": sources,
            "pin": pin,
            "subscriptions": subscriptions,
            "hidden_subscriptions": hidden,
            "links": links,
            "lan": {
                "interface": info["lan_if"],
                "gateway": str(gateway.ip) if gateway and info["lan_if"] else "",
            },
            # Российские адреса ядром мимо Xray (Ф6): у этого компьютера с контейнерами (on; у
            # устройств — «kernel» в их строках), что мешает включить, сколько сетей в direct4.
            "kernel_direct": {
                "on": cfg.routing.kernel_direct,
                "reason": nft.kernel_direct_blocker(cfg),
                "networks": info.get("direct4") or 0,
            },
            "devices": devices,
            "records": self.recorder.state(),
            "events": events,
            "budget": snapshot.get("budget") or {},
            # Сводка разбора подписок и предупреждение «не отвечает сам probe.url».
            "nodes": snapshot.get("nodes") or {},
            "probe_target": snapshot.get("probe_target") or "",
            # 0.1.18: проверочные хосты (ТЗ R3), проверка резолверов (R4a), Tailscale через VPN
            # по аварийному маршруту (R4b), контроль скорости (R5–R8).
            "probe_hosts": snapshot.get("probe_hosts") or {},
            "resolvers": snapshot.get("resolvers") or {},
            "tailscale_via_vpn": bool(snapshot.get("tailscale_via_vpn")),
            "guard": snapshot.get("guard") or {},
            "pending_restart": bool(snapshot.get("pending_restart")),
            # Второе ядро (sing-box): режим [core], установлен ли, отвечает ли, сколько
            # серверов ведёт; singbox_pending — конфиг ждёт окна перезапуска.
            "singbox": snapshot.get("singbox") or {},
            "singbox_pending": bool(snapshot.get("singbox_pending")),
            "scan_wait": scan_wait,
            "refresh_wait": refresh_wait,
            "speed_wait": getattr(daemon, "speed_wait", ""),
            "busy": {
                "refresh": bool(daemon is not None and daemon.refresh_pending),
                "scan": bool(scan_wait or (daemon is not None and daemon.scan_pending)),
                "speed": bool(daemon is not None and daemon.speed_pending),
                # Замер одного сервера (иконка у его скорости): теги, отпечатки и probe-теги,
                # которые ещё ждут замера, — до того, как демон запишет status.json.
                "speed_one": daemon.speed_one_pending() if daemon is not None else [],
                "cores": bool(daemon is not None and daemon.cores_pending),
            },
            # Карточка «Ядра»: выпуски Xray и sing-box на GitHub, обновление и возврат
            # прежней версии (cores.py).
            "cores": self._cores_card(snapshot, now),
            # Прогресс замеров скорости: сколько из скольких (демон пишет в status.json).
            "speed_progress": snapshot.get("speed") or {},
            # Карточка «Проверка сети»: идёт ли проверка и итог последней.
            "netcheck": netcheck_card,
        }
        if events_read_failed:
            result["events_read_failed"] = True
        masked = masking.mask_obj(result)
        assert isinstance(masked, dict)
        mark("response")
        # Карточка — мимо маскирования: ссылка входа в Tailscale нужна целиком, а имя и
        # адрес шлюза в tailnet — не секреты для того, кто вошёл в панель.
        masked["tailscale"] = self._tailscale_card()
        mark("tailscale")
        # Карточка «Телефоны» — тоже мимо маскирования: в QR — адрес и одноразовый код.
        masked["phones"] = self._phones_card()
        mark("phones")
        masked["zapret2"] = self._zapret2_card(
            cfg, snapshot, info, daemon is not None, now, budget=probe_budget,
        )
        masked["zapret2"]["job"] = self.desync_jobs.public()
        mark("zapret2")
        elapsed = previous - started
        if elapsed >= STATE_SLOW_SECONDS:
            with self._state_timing_lock:
                report = previous - self._last_state_timing >= STATE_TIMING_INTERVAL
                if report:
                    self._last_state_timing = previous
            if report:
                sections = " ".join(f"{name}_ms={ms}" for name, ms in timings.items())
                self.log.warning("panel_state_timing elapsed_ms=%d %s",
                                 round(elapsed * 1000), sections)
        return masked

    def _probe_budget(self, cfg, now=None):
        rows = self._db("SELECT (SELECT value FROM meta WHERE key = ?) AS value",
                        (zapret2.BUDGET,))
        return (zapret2.read_probe_budget(rows[0]["value"], cfg.zapret2.daily_probe_mb,
                                         now=time.time() if now is None else now)
                if rows else None)

    def _zapret2_card(self, cfg, snapshot, capture, daemon_ready, now,
                      *, budget: zapret2.ProbeBudget | None):
        from .zapret2_control import card

        return card(cfg, snapshot, capture, daemon_ready, now=now,
                    probe_budget=budget.status() if budget is not None else None)

    def zapret2_status(self) -> dict:
        """Build the IPC status from a bounded daemon snapshot and panel settings."""
        from ..desync import event_socket
        from . import panel_ipc
        from .zapret2_control import card

        cfg, daemon_ready = self.cfg, self.daemon is not None
        try:
            snapshot = event_socket.read_status(self.paths.status_file)
        except (FileNotFoundError, json.JSONDecodeError):
            snapshot = {}
        if not isinstance(snapshot, dict):
            snapshot = {}
        capture = {"mode": self.capture_factory(cfg, self.paths, logger=self.log).mode()}
        return {"zapret2": panel_ipc.project(card(cfg, snapshot, capture, daemon_ready))}

    def zapret2_overview(self) -> dict:
        """Use the same card as the main panel, without building its server and device lists."""
        from ..desync import event_socket

        cfg, daemon_ready = self.cfg, self.daemon is not None
        now = time.time()
        snapshot = status.read_status(self.paths, max_age=float("inf")) or {}
        capture = {"mode": self._capture(cfg).mode()}
        journal = event_socket.cursor_response(snapshot, None, 0, now)
        events = journal["events"]
        visible = 16
        public_fields = ("seq", "at", "phase", "unit", "queue", "generation")
        card = self._zapret2_card(
            cfg, snapshot, capture, daemon_ready, now, budget=self._probe_budget(cfg, now),
        )
        card["job"] = self.desync_jobs.public()
        return {
            "zapret2": card,
            "journal": {
                "available": journal["state"] == "snapshot",
                "epoch": journal.get("epoch"),
                "omitted": journal.get("discarded", 0) + max(0, len(events) - visible),
                "events": [
                    {key: event[key] for key in public_fields + event_socket.event_details(
                        event["phase"]
                    )}
                    for event in reversed(events[-visible:])
                ],
            },
        }

    def pool_servers(self) -> dict:
        """Вкладка «Бесплатные серверы»: строки серверов пула (freepool.pool.server_rows).
        Страница просит их, только пока вкладка открыта, и заново — когда демон пересчитал
        сводку пула (summary.computed_at): сотни строк в /api/state каждые 3 с были бы лишними."""
        result = self._pool.read()
        if result is None:
            raise Refused(
                HTTPStatus.SERVICE_UNAVAILABLE, "Список серверов бесплатного пула недоступен",
            )
        return result

    def traffic(self, days: str) -> dict:
        """Карточка «Трафик»: расход по устройствам, подпискам и выходам (usage.report) за
        1, 7 или 30 дней. Отдельно от /api/state: страница просит его раз в минуту."""
        return self._traffic.read(self.cfg, days)

    def _cores_card(self, snapshot: dict, now: float) -> dict:
        singbox = snapshot.get("singbox") or {}
        installed = {
            "xray": str((snapshot.get("xray") or {}).get("version") or ""),
            "sing-box": str(singbox.get("version") or ""),
        }
        # sing-box — только установленный: ставит его установка, а не обновление из панели.
        shown = bool(singbox.get("installed"))
        return cores.panel_state(self.paths, installed, singbox_shown=shown, now=now)

    def _core_job(self, action: str, body: dict) -> actions.Outcome:
        """Кнопки «Обновить» и «Вернуть …» карточки «Ядра»: задание службе xgw-core."""
        core = body.get("core")
        if core not in cores.CORES:
            return actions.Outcome(2, "ожидается ядро: xray или sing-box")
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        title = cores.TITLES[core]
        if action == "update":
            version = body.get("version")
            latest = cores.saved_offer(self.paths, core)
            if latest is None or not isinstance(version, str) or version != latest.version:
                # Ставится только выпуск, найденный проверкой: его тег, файлы и хеш смотрели.
                return actions.Outcome(
                    2, f"на GitHub не найден {title} {version} — нажмите «Проверить сейчас»",
                )
            error = cores.start(self.paths, core, "update", version=version, runner=self.runner)
            if error:
                return actions.Outcome(1, error)
            self._event(f"обновление {title} до {version} запущено из панели")
            return actions.Outcome(
                0, f"Обновляю {title} до {version}: скачиваю и проверяю — итог появится в "
                   "карточке «Ядра» и в событиях",
            )
        previous = cores.previous(self.paths, core)
        if not previous:
            return actions.Outcome(2, f"прежней версии {title} нет — возвращаться не к чему")
        version = body.get("version", previous)
        if not isinstance(version, str) or cores.parse(version) is None:
            return actions.Outcome(2, "ожидается подтверждённая версия ядра")
        error = cores.start(self.paths, core, "rollback", version=version, runner=self.runner)
        if error:
            return actions.Outcome(1, error)
        self._event(f"возврат прежнего {title} {version} запущен из панели")
        return actions.Outcome(0, f"Возвращаю {title} {version}…")

    def _devices(self, cfg: Config, info: dict) -> list[dict]:
        """Устройства сети: аренды dnsmasq плюс пущенные мимо VPN в панели, которых
        сейчас нет в сети (аренда истекла). managed — переключатель работает;
        иначе устройство задано в config.toml, и панель его не меняет."""
        if not info["lan_if"]:
            return []
        bypass = [ipaddress.IPv4Network(network) for network in info["bypass"]]
        mine = set(cfg.managed.devices)
        routes = cfg.managed.routes  # свой сервер устройства (Ф4): адрес → отпечаток
        kernel = set(cfg.managed.kernel_devices)  # российские адреса мимо Xray (Ф6)
        down = engine.devices_down(self.paths)  # свой сервер не отвечает — идёт основной
        devices = [
            {**device, "bypass": lan.is_bypassed_address(device["ip"], bypass),
             "managed": device["mac"] in mine,
             "route": routes.get(str(device.get("ip")), ""), "kernel": device.get("ip") in kernel,
             "route_down": device.get("ip") in down}
            for device in dnsmasq.read_leases(self.paths)
        ]
        online = {device["mac"] for device in devices}
        leases, _warnings = lan.parse_leases(cfg)
        for lease in leases:
            if (lease.mac in mine or lease.ip in routes or lease.ip in kernel) and (
                    lease.mac not in online):
                devices.append({
                    "mac": lease.mac, "ip": lease.ip, "name": lease.name, "expires": 0,
                    "bypass": lan.is_bypassed_address(lease.ip, bypass),
                    "managed": lease.mac in mine, "offline": True,
                    "route": routes.get(lease.ip, ""), "kernel": lease.ip in kernel,
                })
        return devices

    # --- Tailscale (Т2) --------------------------------------------------------------

    def _tailscale_card(self, *, fresh: bool = False) -> dict:
        """Карточка «Tailscale». Ответ CLI помнится TS_TTL секунд, пока Tailscale работает и
        фоновых заданий нет, иначе TS_TTL_BUSY: страница спрашивает состояние каждые 3 с, а
        это до восьми запусков программ. Кнопки карточки сбрасывают ответ (_ts_card), а
        закончившееся фоновое задание (вход, Serve, Funnel) — читает его заново сразу. Сами
        задания проверяются каждый раз — это дешёво."""
        running = frozenset(name for name in TS_JOBS
                            if (job := self._ts_job(name)) is not None and job.code() is None)
        stamp, card = self._ts_card
        quiet = card is not None and card["state"] == "running" and not running
        if (fresh or card is None or running != self._ts_running
                or time.monotonic() - stamp >= (TS_TTL if quiet else TS_TTL_BUSY)):
            card = self._tailscale_read()
            self._ts_card = (time.monotonic(), card)
        self._ts_running = running
        card = dict(card)
        # «Напрямую» — из panel.json, а не из ответа CLI в памяти и не из конфига демона:
        # переключатель в строке меняется сразу, а не через шаг демона или TS_TTL.
        direct = {item["ip"] for item in managed.load(
            managed.path_for(self.config_path))[0]["tailscale"]["direct"]}
        card["peers"] = [{**peer, "direct": peer["ip"] in direct} for peer in card["peers"]]
        login = self._ts_job("login")
        card["login_pending"] = login is not None and login.code() is None
        if card["state"] == "login" and not card["auth_url"] and card["login_pending"]:
            card["auth_url"] = ts.find_url(login.text())  # status ещё не обновился
        card["auth_qr"] = qr.encode(card["auth_url"]) if card["auth_url"] else []
        for kind in ("serve", "funnel"):
            job = self._ts_job(kind)
            pending = job is not None and job.code() is None
            card[kind] = {
                **card[kind], "pending": pending,
                # Serve ждёт, пока в tailnet включат HTTPS, Funnel — пока его разрешат в
                # правилах tailnet: CLI напечатал, где это сделать.
                "enable_url": ts.find_url(job.text()) if pending and job is not None else "",
            }
        return card

    def _ts_job(self, name: str) -> ts.Job | None:
        return self._ts_jobs.get(name)

    def _tailscale_read(self) -> dict:
        cfg = self.cfg
        serving = cfg.managed.tailscale_serve
        public = cfg.managed.tailscale_funnel
        card: dict = {
            "state": "absent", "backend": "", "name": "", "address": "", "auth_url": "",
            "self_online": None,
            "ssh": None, "route": cfg.tailscale.route,
            "route_panel": cfg.managed.tailscale_route is not None,
            "serve": {"on": bool(serving), "live": None, "url": ""},
            "funnel": {"on": bool(public), "live": None, "url": ""},
            "cgnat": [], "netfilter_off": None, "override_dns": None,
            # Выходной узел (ASSUMPTIONS п. 230): объявлен ли (prefs), одобрен ли (status).
            "exit": {"advertised": None, "approved": None}, "peers": [],
        }
        if self.which("tailscale") is None:
            return card
        if not ts.present(self.paths, self.sys_net):
            card["state"] = "stopped"
            return card
        state = ts.status(self.runner)
        if state is None:
            card["state"] = "unknown"
            return card
        card["backend"] = state.backend
        card["self_online"] = state.self_online
        card["state"] = {"Running": "running", "NeedsLogin": "login"}.get(state.backend, "other")
        card["name"] = state.dns_name
        card["address"] = next((item for item in state.addresses if ":" not in item), "")
        if state.backend != "Running" and state.auth_url.startswith("https://"):
            card["auth_url"] = state.auth_url
        card["peers"] = [
            {"name": peer.name, "ip": peer.address, "os": peer.os, "online": peer.online,
             "direct": False}  # отмечается в _tailscale_card
            for peer in state.peers
        ]
        card["exit"]["approved"] = state.exit_approved
        prefs = ts.prefs(self.runner)
        if prefs is not None:
            card["exit"]["advertised"] = prefs.exit_node
            card["ssh"] = prefs.ssh
            card["netfilter_off"] = (
                None if prefs.netfilter is None else prefs.netfilter == ts.NETFILTER_OFF)
        if state.backend == "Running":
            card["serve"]["live"], card["funnel"]["live"] = ts.serve_live(
                self.port, self.app_api.port if self.app_api is not None else None, self.runner)
        if serving:
            card["serve"]["url"] = tailnet_address(serving)
        elif state.dns_name:
            card["serve"]["url"] = tailnet_address(state.dns_name)
        if public or state.dns_name:
            card["funnel"]["url"] = f"https://{public or state.dns_name}/"
        if card["netfilter_off"] is not True:
            card["cgnat"] = ts.provider_cgnat(cfg, self.runner, skip=(lan.lan_interface(cfg),))
        card["override_dns"] = ts.override_dns(self.runner)
        return card

    def _watch_tailnet_name(self, stop: threading.Event) -> None:
        while not stop.wait(TS_TTL):
            try:
                self._sync_tailnet_name(stop)
            except (managed.ManagedError, OSError) as exc:
                self.log.warning("Не удалось обновить имя Tailscale: %s", exc)

    def _sync_tailnet_name(self, stop: threading.Event) -> None:
        """Переименование шлюза отслеживается и без открытой страницы панели."""
        cfg = self.cfg.managed
        serve, funnel = cfg.tailscale_serve, cfg.tailscale_funnel
        if not (serve or funnel) or self.which("tailscale") is None:
            return
        state = ts.status(self.runner)
        if state is None or state.backend != "Running" or not state.dns_name:
            return
        if all(not name or name == state.dns_name for name in (serve, funnel)):
            return
        with self._lock:
            if stop.is_set():
                return
            if managed.rename_tailscale(
                managed.path_for(self.config_path), state.dns_name, serve=serve, funnel=funnel,
            ):
                self._ts_card = (0.0, None)
                self._wake()

    def _tailscale(self, step: str, body: dict, store_path: Path) -> actions.Outcome:
        """Кнопки карточки «Tailscale»: каждая меняет одну настройку и только по нажатию."""
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        if step == "route":
            # Маршрут — настройка XGW, а не Tailscale: правила перезагрузит демон.
            route = body.get("route")
            if route not in ts.ROUTES:
                return actions.Outcome(2, "ожидается route: direct или vpn")
            if managed.set_tailscale_route(store_path, route):
                way = "напрямую" if route == "direct" else "через VPN"
                self._event(f"маршрут Tailscale: {way}")
                self._wake()
            self._ts_card = (0.0, None)
            if route == "direct":
                return actions.Outcome(0, "Tailscale идёт напрямую, мимо VPN", (
                    "Провайдер видит, что на шлюзе работает Tailscale, но не видит, что внутри",))
            return actions.Outcome(0, "Tailscale идёт через VPN, пока Xray отвечает", (
                "Когда Xray не отвечает или VPN заблокирован — напрямую, чтобы шлюз остался "
                "доступен",))
        if step == "direct":
            return self._tailnet_direct(body, store_path)
        if self.which("tailscale") is None:
            return actions.Outcome(2, "Tailscale не установлен")
        if not ts.present(self.paths, self.sys_net):
            return actions.Outcome(2, "tailscaled не запущен: sudo systemctl start tailscaled")
        try:
            outcome = self._tailscale_step(step, body, store_path)
        except cmd.CommandError as exc:
            outcome = actions.Outcome(1, f"Tailscale не принял команду: {exc}")
        self._ts_card = (0.0, None)
        return outcome

    def _tailscale_step(self, step: str, body: dict, store_path: Path) -> actions.Outcome:
        if step == "login":
            return self._tailscale_login()
        if step == "fix":
            name = body.get("name")
            if name not in ts.FIXES:
                return actions.Outcome(2, "ожидается name: netfilter или dns")
            ts.fix(name, self.runner)
            if name == "netfilter":
                self._event("Tailscale: фаервол Tailscale выключен (netfilter-mode=off)")
                return actions.Outcome(0, "Фаервол Tailscale выключен: правила держит XGW", (
                    "Адреса провайдера из 100.64.0.0/10 больше не отбрасываются",))
            self._event("Tailscale: DNS из tailnet не принимается (accept-dns=false)")
            return actions.Outcome(0, "DNS шлюза снова идёт через VPN", (
                "Имена MagicDNS на самом шлюзе больше не разрешаются; на других устройствах "
                "tailnet всё по-прежнему",))
        state = ts.status(self.runner)
        if state is None or state.backend != "Running":
            return actions.Outcome(2, "сначала войдите в Tailscale")
        if step == "ssh":
            if not isinstance(body.get("on"), bool):
                return actions.Outcome(2, "ожидается on: true или false")
            ts.set_ssh(body["on"], self.runner)
            self._event("Tailscale SSH " + ("включён" if body["on"] else "выключен"))
            if body["on"]:
                return actions.Outcome(0, "SSH через Tailscale включён", (
                    "Вход — по учётной записи tailnet, кто и под каким пользователем — правила "
                    "в консоли tailnet. Порт SSH в интернет не открывается",))
            return actions.Outcome(0, "SSH через Tailscale выключен")
        if step == "serve":
            if not isinstance(body.get("on"), bool):
                return actions.Outcome(2, "ожидается on: true или false")
            return self._tailscale_serve(body["on"], state.dns_name, store_path)
        if step == "funnel":
            if not isinstance(body.get("on"), bool):
                return actions.Outcome(2, "ожидается on: true или false")
            return self._tailscale_funnel(body["on"], state.dns_name, store_path)
        if step == "exit":
            if not isinstance(body.get("on"), bool):
                return actions.Outcome(2, "ожидается on: true или false")
            ts.set_exit_node(body["on"], self.runner)
            self._event("Tailscale: шлюз — выходной узел" if body["on"]
                        else "Tailscale: шлюз больше не выходной узел")
            if not body["on"]:
                return actions.Outcome(0, "Шлюз больше не выходной узел tailnet")
            return actions.Outcome(0, "Шлюз объявлен выходным узлом tailnet", (
                "Одобрите его один раз в консоли Tailscale: Machines → шлюз → Edit route "
                "settings → Use as exit node",
                "Затем на телефоне в приложении Tailscale: Exit node → шлюз. Интернет телефона "
                "пойдёт через Xray шлюза",
            ))
        return actions.Outcome(2, "нет такого действия")

    def _tailnet_direct(self, body: dict, store_path: Path) -> actions.Outcome:
        """Устройство tailnet выходит через шлюз напрямую (direct: true) или через Xray."""
        address, direct = managed.tailnet_address(body.get("ip")), body.get("direct")
        name = body.get("name") if isinstance(body.get("name"), str) else ""
        if address is None or not isinstance(direct, bool):
            return actions.Outcome(2, "ожидается адрес устройства tailnet и direct: true или false")
        previous = managed.load(store_path)[0]["tailscale"]["direct"]
        if not managed.set_tailscale_direct(store_path, address, name, direct=direct):
            return actions.Outcome(0, "Ничего не изменилось")
        problems: list[str] = []
        try:
            new_cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            new_cfg, problems = None, [str(exc)]
        if new_cfg is not None:
            _done, problems = actions.apply_network(
                new_cfg, self.paths, self.capture_factory(new_cfg, self.paths, logger=self.log),
                logger=self.log, runner=self.runner,
            )
        if problems:
            managed.replace_tailscale_direct(store_path, previous)
            return actions.Outcome(
                1, "Сеть не приняла изменение, прежние настройки возвращены: " + "; ".join(problems)
            )
        label = name or address
        self._ts_card = (0.0, None)
        self._wake()
        if direct:
            self._event(f"устройство tailnet «{label}» выходит через шлюз напрямую")
            return actions.Outcome(0, f"«{label}» выходит в интернет через шлюз напрямую", (
                "Мимо Xray: провайдер шлюза видит, куда оно ходит",))
        self._event(f"устройство tailnet «{label}» выходит через шлюз через VPN")
        return actions.Outcome(0, f"«{label}» выходит в интернет через Xray шлюза")

    def _wait_job(self, job: ts.Job, done: Callable[[], bool]) -> None:
        deadline = time.monotonic() + self.ts_wait
        while job.code() is None and not done() and time.monotonic() < deadline:
            time.sleep(0.3)

    def _tailscale_login(self) -> actions.Outcome:
        """`tailscale login` в фоне: CLI ждёт входа в браузере, а ссылка (AuthURL) уже в
        `status --json` — её карточка показывает кнопкой и QR-кодом."""
        state = ts.status(self.runner)
        if state is not None and state.backend == "Running":
            # `tailscale login` начал бы вход в новый, пустой профиль — с другими настройками.
            return actions.Outcome(0, "Шлюз уже в tailnet")
        job = self._ts_job("login")
        if job is not None and job.code() is None:
            return actions.Outcome(0, "Вход уже начат: откройте ссылку в карточке")
        job = ts.Job(ts.login_command(), self.paths.run / "tailscale-login.log", self.spawn)
        self._ts_jobs["login"] = job
        self._event("Tailscale: вход начат из панели")

        def ready() -> bool:
            state = ts.status(self.runner)
            return state is not None and (bool(state.auth_url) or state.backend == "Running")

        self._wait_job(job, ready)
        code, state = job.code(), ts.status(self.runner)
        if state is not None and state.backend == "Running":
            return actions.Outcome(0, "Шлюз в tailnet")
        if code not in (None, 0):
            lines = [line for line in job.text().splitlines() if line.strip()]
            return actions.Outcome(
                1, "tailscale login: " + (lines[-1] if lines else f"код {code}"))
        return actions.Outcome(0, "Откройте ссылку входа — кнопка и QR-код в карточке", (
            "Войдите в учётную запись tailnet; карточка обновится сама",))

    def _tailscale_serve(self, on: bool, name: str, store_path: Path) -> actions.Outcome:
        """Панель по tailnet: `tailscale serve --bg --https=8443 http://127.0.0.1:ПОРТ`.
        Флаг в panel.json — что Serve включил XGW: только тогда панель принимает Host
        «имя:8443», и только такой Serve снимает `xgw uninstall`."""
        job = self._ts_job("serve")
        if not on:
            if job is not None:
                job.stop()
            failed = ""
            try:
                ts.serve_off(self.runner)
            except cmd.CommandError as exc:
                failed = str(exc)
            managed.set_tailscale_serve(store_path, "")
            self._wake()
            self._event("Tailscale: панель по tailnet выключена")
            if failed:
                return actions.Outcome(1, f"панель по tailnet больше не принимается, но Serve "
                                          f"не снят: {failed}")
            return actions.Outcome(0, "Панель по tailnet выключена")
        if not name:
            return actions.Outcome(1, "Tailscale не назвал имя шлюза в tailnet — повторите")
        if job is not None and job.code() is None:
            return actions.Outcome(0, "Serve уже ждёт: разрешите HTTPS в tailnet по кнопке")
        job = ts.Job(ts.serve_command(self.port), self.paths.run / "tailscale-serve.log",
                     self.spawn)
        self._ts_jobs["serve"] = job
        self._wait_job(job, lambda: False)
        code = job.code()
        if code not in (None, 0):
            lines = [line for line in job.text().splitlines() if line.strip()]
            return actions.Outcome(1, "tailscale serve: " + (lines[-1] if lines else f"код {code}"))
        managed.set_tailscale_serve(store_path, name)
        self._wake()
        self._event("Tailscale: панель по tailnet включена")
        if code is None:
            return actions.Outcome(0, "Осталось разрешить HTTPS в tailnet", (
                "Нажмите «Разрешить HTTPS в tailnet» и подтвердите в консоли Tailscale — "
                "панель по tailnet заработает сама",))
        return actions.Outcome(0, "Панель по tailnet включена — адрес в карточке", (
            "Открывается только на устройствах, где включён Tailscale",))

    def _tailscale_funnel(self, on: bool, name: str, store_path: Path) -> actions.Outcome:
        """API приложения в интернет: `tailscale funnel --bg --https=443 http://127.0.0.1:
        <порт API>`. Флаг в panel.json — что Funnel включил XGW: только тогда API
        принимает Host с именем шлюза, и только такой Funnel снимает `xgw uninstall`."""
        job = self._ts_job("funnel")
        if not on:
            if job is not None:
                job.stop()
            self.phones.cancel()
            failed = ""
            try:
                ts.funnel_off(self.runner)
            except cmd.CommandError as exc:
                failed = str(exc)
            managed.set_tailscale_funnel(store_path, "")
            self._wake()
            self._event("Tailscale: приложение на телефоне — Funnel выключен")
            if failed:
                return actions.Outcome(1, f"приложение больше не принимается, но Funnel не "
                                          f"снят: {failed}")
            return actions.Outcome(0, "Funnel выключен: приложение на телефоне до шлюза не "
                                      "достучится, пока его не включить")
        if self.app_api is None:
            return actions.Outcome(1, "API приложения не запущен — подробности в журнале XGW")
        if not name:
            return actions.Outcome(1, "Tailscale не назвал имя шлюза в tailnet — повторите")
        if job is not None and job.code() is None:
            return actions.Outcome(0, "Funnel уже ждёт: разрешите его в tailnet по кнопке")
        job = ts.Job(ts.funnel_command(self.app_api.port), self.paths.run / "tailscale-funnel.log",
                     self.spawn)
        self._ts_jobs["funnel"] = job
        self._wait_job(job, lambda: False)
        code = job.code()
        if code not in (None, 0):
            lines = [line for line in job.text().splitlines() if line.strip()]
            return actions.Outcome(
                1, "tailscale funnel: " + (lines[-1] if lines else f"код {code}"))
        managed.set_tailscale_funnel(store_path, name)
        self._wake()
        self._event("Tailscale: приложение на телефоне — Funnel включён")
        if code is None:
            return actions.Outcome(0, "Осталось разрешить Funnel в tailnet", (
                "Нажмите «Разрешить Funnel в tailnet» и подтвердите в консоли Tailscale — "
                "дальше всё заработает само",))
        return actions.Outcome(0, "Funnel включён: приложение на телефоне достучится до шлюза", (
            "Адрес открыт в интернет, но войти можно только с привязанного телефона",))

    # --- телефоны (А1) --------------------------------------------------------------

    def _phones_card(self) -> dict:
        public = self.cfg.managed.tailscale_funnel
        pairing = self.phones.pairing()
        listing = self.phones.listing()
        names = {phone.id: phone.name for phone in listing}
        job = self._ts_job("funnel")
        waiting = job is not None and job.code() is None
        link = (f"xgw://pair?u=https://{public}&c={pairing['code']}"
                if pairing["code"] and public and not waiting else "")
        return {
            "funnel": bool(public), "waiting": waiting,
            "enable_url": ts.find_url(job.text()) if waiting and job is not None else "",
            "available": self.app_api is not None,
            "pairing": {
                # Ссылка — та же, что в QR: её же берут стенд и программа испытаний.
                "link": link, "qr": qr.encode(link) if link else [],
                "until": pairing["until"] if link else None,
                "paired": names.get(pairing["paired"], ""),
            },
            "list": [
                {"id": phone.id, "name": phone.name, "paired": phone.paired, "seen": phone.seen}
                for phone in listing
            ],
        }

    def _phone_action(self, step: str, body: dict, store_path: Path) -> actions.Outcome:
        if step == "pair":
            if self.app_api is None:
                return actions.Outcome(1, "API приложения не запущен — подробности в журнале XGW")
            if not self.cfg.managed.tailscale_funnel:
                # Одна кнопка для заказчика: Funnel включается тут же.
                outcome = self._tailscale("funnel", {"on": True}, store_path)
                if not outcome.ok:
                    return outcome
            self.phones.new_code()
            job = self._ts_job("funnel")
            if job is not None and job.code() is None:
                return actions.Outcome(0, "Осталось разрешить Funnel в tailnet", (
                    "Нажмите «Разрешить Funnel в tailnet» и подтвердите в консоли Tailscale — "
                    "QR-код появится сам",))
            return actions.Outcome(0, "Наведите камеру приложения XGW на QR-код", (
                "Код действует 10 минут и подходит один раз",))
        if step == "cancel":
            self.phones.cancel()
            return actions.Outcome(0, "QR-код убран")
        identifier = body.get("id")
        if not isinstance(identifier, str):
            return actions.Outcome(2, "ожидается id телефона")
        names = {phone.id: phone.name for phone in self.phones.listing()}
        if identifier not in names:
            return actions.Outcome(2, "такого телефона нет — обновите страницу")
        if step == "rename":
            name = body.get("name")
            if not isinstance(name, str) or not name.strip():
                return actions.Outcome(2, "ожидается имя телефона")
            self.phones.rename(identifier, name)
            return actions.Outcome(0, "Телефон переименован")
        if step == "revoke":
            self.phones.revoke(identifier)
            self._event(f"телефон «{names[identifier]}» отвязан")
            return actions.Outcome(0, f"Телефон «{names[identifier]}» отвязан", (
                "Приложение на нём больше не войдёт: привяжите заново, если нужно",))
        return actions.Outcome(2, "нет такого действия")

    # --- действия -----------------------------------------------------------------

    def _wake(self, *, notify: bool = True) -> None:
        """Перечитать настройки панели. При правке также разбудить демон."""
        try:
            self.cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            self.log.error("%s — панель показывает прежние настройки", exc)
        if notify and self.daemon is not None:
            self.daemon.poke.set()

    def _set_servers(self, body: dict, store_path: Path) -> actions.Outcome:
        """Включить, отключить или убрать серверы — по отпечаткам."""
        chosen, mode = body.get("fingerprints"), body.get("mode")
        if (
            mode not in managed.SERVER_MODES or not isinstance(chosen, list) or not chosen
            or len(chosen) > managed.MAX_SERVERS
            or not all(isinstance(item, str) for item in chosen)
        ):
            return actions.Outcome(2, "ожидается список серверов и действие")
        chosen = list(dict.fromkeys(chosen))
        try:
            cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
        self.cfg = cfg
        _snapshot, _xray_ok, members, spares = self._core(time.time(), cfg=cfg)
        rows, gone = self._servers(members, spares, cfg=cfg)
        names = {row["fingerprint"]: row["name"] for row in [*rows, *gone]}
        if any(item not in names for item in chosen):
            return actions.Outcome(2, "такого сервера в списке нет — обновите страницу")
        notes: tuple[str, ...] = ()
        active = [row for row in rows if row["status"] in ("member", "spare", "waiting")]
        if mode != "enabled" and all(row["fingerprint"] in chosen for row in active):
            # Без единого сервера собрать конфиг нельзя, и ядро осталось бы на прежних.
            if len(chosen) == 1 or not active:
                return actions.Outcome(
                    2, "так не останется ни одного включённого сервера, и VPN работать не "
                       "сможет. Оставьте хотя бы один либо сначала добавьте другую подписку",
                )
            kept = next((row for row in active if row.get("selected")), active[0])
            chosen = [item for item in chosen if item != kept["fingerprint"]]
            notes = (
                f"«{kept['name']}» оставлен включённым, чтобы VPN не остался без серверов. "
                "Включите нужные — и отключите его отдельно",
            )
        exclusions = (set(cfg.managed.disabled), set(cfg.managed.removed))
        changed = managed.set_servers(store_path, chosen, mode, expected_exclusions=exclusions)
        if not changed:
            return actions.Outcome(0, "Ничего не изменилось", changed=False)
        one, many = _SERVER_WORDS[mode]
        returned = {row["fingerprint"] for row in gone}
        if mode == "enabled" and all(item in returned for item in chosen):
            one, many = "возвращён в список", "возвращено в список"
        if len(chosen) == 1:
            text = f"сервер «{names[chosen[0]]}» {one}"
        else:
            text = f"серверов {many}: {len(chosen)}"
        self._event(text)
        self._wake()
        return actions.Outcome(0, text, notes, changed=True)

    def _set_core(self, body: dict, store_path: Path) -> actions.Outcome:
        """Ядро сервера: Авто, только Xray или только sing-box — по отпечатку."""
        fingerprint, core = body.get("fingerprint"), body.get("core")
        if not isinstance(fingerprint, str) or core not in ("auto", "xray", "sing-box"):
            return actions.Outcome(2, "ожидается сервер и ядро: auto, xray или sing-box")
        outcome = actions.set_core(self.paths, store_path, fingerprint, core)
        if outcome.ok:
            if outcome.changed:
                self._event(outcome.text.split(". ")[0])
            self._wake(notify=bool(outcome.changed))
        return outcome

    def _set_priority(self, body: dict, store_path: Path) -> actions.Outcome:
        """Приоритет серверов — высокий, средний или низкий — по отпечаткам."""
        chosen, level = body.get("fingerprints"), body.get("level")
        if (
            level not in priority.LEVELS or not isinstance(chosen, list) or not chosen
            or len(chosen) > managed.MAX_SERVERS
            or not all(isinstance(item, str) for item in chosen)
        ):
            return actions.Outcome(2, "ожидается список серверов и уровень: high, medium или low")
        cfg = self.cfg
        _snapshot, _xray_ok, members, spares = self._core(time.time(), cfg=cfg)
        rows, _gone = self._servers(members, spares, cfg=cfg)
        names = {row["fingerprint"]: row["name"] for row in rows}
        if any(item not in names for item in chosen):
            return actions.Outcome(2, "такого сервера в списке нет — обновите страницу")
        if not managed.set_priority(store_path, chosen, level):
            self._wake(notify=False)
            return actions.Outcome(0, "Ничего не изменилось", changed=False)
        word = priority.NAMES[level]
        if len(chosen) == 1:
            text = f"приоритет сервера «{names[chosen[0]]}»: {word}"
        else:
            text = f"приоритет серверов ({len(chosen)}): {word}"
        self._event(text)
        self._wake()
        return actions.Outcome(0, text[:1].upper() + text[1:], (
            "В работе — серверы самого высокого уровня, на котором есть живые; "
            "уровнем ниже шлюз пользуется, только когда живых выше нет",
        ), changed=True)

    def _record(self, what: str, body: dict) -> actions.Outcome:
        """Запись трафика устройства: start {mac, seconds}, stop, remove {name}."""
        if what == "stop":
            if self.recorder.stop():
                return actions.Outcome(0, "Запись остановлена — файл сохраняется")
            return actions.Outcome(0, "Записи сейчас нет")
        if what == "remove":
            if self.recorder.remove(str(body.get("name") or "")):
                return actions.Outcome(0, "Запись удалена")
            return actions.Outcome(2, "такой записи нет — обновите страницу")
        if what != "start":
            return actions.Outcome(2, f"неизвестное действие записи: {what}")
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        mac, seconds = managed.normalize_mac(body.get("mac")), body.get("seconds", 120)
        if mac is None or not isinstance(seconds, int) or isinstance(seconds, bool):
            return actions.Outcome(2, "ожидается устройство и длительность в секундах")
        interface = lan.lan_interface(self.cfg)
        if not interface:
            return actions.Outcome(2, "сеть для устройств не настроена (network.lan_if)")
        found = {device["mac"]: device for device in dnsmasq.read_leases(self.paths)}.get(mac)
        label = (found or {}).get("name") or mac
        try:
            self.recorder.start(interface, mac, label, seconds)
        except RecordError as exc:
            return actions.Outcome(1, str(exc))
        minutes = f"{seconds // 60} мин" if seconds % 60 == 0 else f"{seconds} с"
        self._event(f"запись трафика «{label}» начата ({minutes})")
        return actions.Outcome(
            0, f"Записываю трафик «{label}» — {minutes}",
            [f"Не дольше {MAX_SECONDS // 60} минут; готовый файл — в карточке «Устройства»"],
        )

    def _set_device(self, body: dict, store_path: Path) -> actions.Outcome:
        """Пустить устройство мимо VPN (bypass: true) или вернуть в VPN (false).

        Шлюз узнаёт устройство по адресу, поэтому его адрес закрепляется статической
        арендой DHCP. Сеть меняется кодом `xgw apply` — правила проверяются до
        загрузки; если сеть изменение не приняла, прежний список возвращается."""
        mac, bypass = managed.normalize_mac(body.get("mac")), body.get("bypass")
        if mac is None or not isinstance(bypass, bool):
            return actions.Outcome(2, "ожидается устройство и bypass: true или false")
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        try:
            cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
        self.cfg = cfg
        gateway = lan.gateway(cfg)
        if not lan.lan_interface(cfg) or gateway is None:
            return actions.Outcome(2, "сеть для устройств не настроена (network.lan_if)")
        mine = mac in cfg.managed.devices
        if bypass and mine:
            return actions.Outcome(0, "Ничего не изменилось", changed=False)

        found = {device["mac"]: device for device in dnsmasq.read_leases(self.paths)}.get(mac)
        lease = next((lease for lease in lan.parse_leases(cfg)[0] if lease.mac == mac), None)
        listed = [host.strip().lower().replace("-", ":") for host in cfg.network.bypass_hosts]
        fixed_addresses, _warnings = lan.bypass_addresses(cfg, include_managed=False)
        fixed_networks = [ipaddress.IPv4Network(network) for network in fixed_addresses]
        fixed = (not mine and mac in listed) or any(
            lan.is_bypassed_address(ip, fixed_networks)
            for ip in ((found or {}).get("ip", ""), lease.ip if lease else "")
        )
        if not bypass:
            if fixed:
                return actions.Outcome(
                    2, "Это устройство мимо VPN по config.toml: уберите его из "
                       "network.bypass_hosts там",
                )
            if not mine:
                return actions.Outcome(0, "Ничего не изменилось", changed=False)
            label = (lease.name if lease else "") or mac
            return self._apply_devices(
                store_path,
                lambda record: managed.set_device(store_path, mac, "", bypass=False, record=record),
                f"Устройство «{label}» снова идёт через VPN", (),
            )
        if found is None:
            return actions.Outcome(2, "такого устройства в сети нет — обновите страницу")
        if fixed:
            return actions.Outcome(
                0, "Это устройство уже мимо VPN: так задано в config.toml", changed=False,
            )
        try:
            address = ipaddress.IPv4Address(found["ip"])
        except ValueError:
            return actions.Outcome(2, "у устройства нет адреса IPv4")
        if address not in gateway.network or address == gateway.ip:
            return actions.Outcome(2, "адрес устройства вне сети шлюза")
        name = found["name"] if lan.valid_hostname(found["name"]) else ""
        return self._apply_devices(
            store_path,
            lambda record: managed.set_device(
                store_path, mac, found["ip"], name, bypass=True, record=record,
            ),
            f"Устройство «{found['name'] or mac}» идёт мимо VPN",
            ("Его трафик не защищён VPN: если Xray остановится, оно по-прежнему выходит в "
             "интернет напрямую",),
        )

    def _set_route(self, body: dict, store_path: Path) -> actions.Outcome:
        """Свой сервер устройства (Ф4) или «авто» (server пуст). Адрес закрепляется
        статической арендой, как у устройств мимо VPN; правило Xray собирает демон."""
        mac, server = managed.normalize_mac(body.get("mac")), body.get("server")
        if mac is None or not isinstance(server, str):
            return actions.Outcome(2, "ожидается устройство и сервер (пусто — авто)")
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        try:
            cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
        self.cfg = cfg
        gateway = lan.gateway(cfg)
        if not lan.lan_interface(cfg) or gateway is None:
            return actions.Outcome(2, "сеть для устройств не настроена (network.lan_if)")
        found = {device["mac"]: device for device in dnsmasq.read_leases(self.paths)}.get(mac)
        lease = {item.mac: item for item in lan.parse_leases(cfg)[0]}.get(mac)
        label = (found or {}).get("name") or (lease.name if lease else "") or mac
        if not server:
            return self._apply_devices(
                store_path,
                lambda record: managed.set_route(store_path, mac, "", "", "", record=record),
                f"Устройство «{label}» снова идёт через основной сервер", (ROUTE_RESTART,),
            )
        ip = (found or {}).get("ip") or (lease.ip if lease else "")
        listed = [host.strip().lower().replace("-", ":") for host in cfg.network.bypass_hosts]
        bypass = (ipaddress.IPv4Network(network) for network in lan.bypass_addresses(cfg)[0])
        if mac in listed or lan.is_bypassed_address(ip, bypass):
            return actions.Outcome(
                2, "Устройство идёт мимо VPN — свой сервер ему не нужен. Сначала верните его в VPN",
            )
        try:
            address = ipaddress.IPv4Address(ip)
        except ValueError:
            return actions.Outcome(2, "такого устройства в сети нет — обновите страницу")
        if address not in gateway.network or address == gateway.ip:
            return actions.Outcome(2, "адрес устройства вне сети шлюза")
        name = (found or {}).get("name") or (lease.name if lease else "")
        if server == managed.POOL_ROUTE:
            # Устройство через бесплатный пул (веха М2б.1): серверы пула проверяет наблюдение.
            if cfg.free_pool.mode == "off":
                return actions.Outcome(2, managed.POOL_OBSERVATION_REQUIRED)
            return self._apply_devices(
                store_path,
                lambda record: managed.set_route(
                    store_path, mac, str(address), name if lan.valid_hostname(name) else "",
                    managed.POOL_ROUTE, record=record,
                ),
                f"Устройство «{label}» идёт через бесплатные серверы",
                (POOL_ROUTE_NOTE, POOL_ROUTE_CLOSED, ROUTE_RESTART),
            )
        _snapshot, _xray_ok, members, spares = self._core(time.time(), cfg=cfg)
        rows, _gone = self._servers(members, spares, cfg=cfg)
        row = next((row for row in rows if row["fingerprint"] == server
                    and row["status"] in ("member", "spare", "waiting")), None)
        if row is None:
            return actions.Outcome(2, managed.SERVER_NOT_ENABLED)
        return self._apply_devices(
            store_path,
            lambda record: managed.set_route(
                store_path, mac, str(address), name if lan.valid_hostname(name) else "", server,
                record=record,
            ),
            f"Устройство «{label}» идёт через сервер «{row['name']}»",
            ("Если этот сервер станет недоступен, устройство временно пойдёт через основной. "
             "Российские сайты — напрямую, как у всех. Адрес устройства закрепится за ним",
             ROUTE_RESTART),
        )

    def _apply_devices(
        self, store_path: Path, change: Callable[[managed.DeviceChangeRecorder], bool],
        done: str, notes: tuple[str, ...],
    ) -> actions.Outcome:
        changes: list[managed.DeviceChange] = []
        return self._apply_network(
            lambda: change(changes.append),
            lambda: managed.rollback_device(store_path, changes[0]),
            done, notes,
        )

    @staticmethod
    def _kernel_refusal(cfg: Config) -> str:
        """Почему разгрузку Ф6 не включить (для отказа панели); пусто — можно."""
        if cfg.routing.proxy_domains:
            return ("В routing.proxy_domains есть домены: с российским адресом они ушли бы мимо "
                    "VPN. Уберите их из config.toml или оставьте разгрузку выключенной")
        blocker = nft.kernel_direct_blocker(cfg)
        return f"Разгрузка не действует: {blocker}" if blocker else ""

    def _set_kernel_device(self, body: dict, store_path: Path) -> actions.Outcome:
        """Российские адреса устройства — ядром мимо Xray (Ф6, пожелание заказчика из отчёта:
        у каждого устройства свой переключатель) либо снова через Xray. Адрес закрепляется
        статической арендой; правила nftables загружаются сразу."""
        mac, on = managed.normalize_mac(body.get("mac")), body.get("on")
        if mac is None or not isinstance(on, bool):
            return actions.Outcome(2, "ожидается устройство и on: true или false")
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        try:
            cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
        self.cfg = cfg
        gateway = lan.gateway(cfg)
        if not lan.lan_interface(cfg) or gateway is None:
            return actions.Outcome(2, "сеть для устройств не настроена (network.lan_if)")
        found = {device["mac"]: device for device in dnsmasq.read_leases(self.paths)}.get(mac)
        lease = {item.mac: item for item in lan.parse_leases(cfg)[0]}.get(mac)
        label = (found or {}).get("name") or (lease.name if lease else "") or mac
        if not on:
            return self._apply_devices(
                store_path,
                lambda record: managed.set_kernel_device(
                    store_path, mac, "", on=False, record=record,
                ),
                f"У устройства «{label}» российские адреса снова идут через Xray", (),
            )
        refusal = self._kernel_refusal(cfg)
        if refusal:
            return actions.Outcome(2, refusal)
        ip = (found or {}).get("ip") or (lease.ip if lease else "")
        listed = [host.strip().lower().replace("-", ":") for host in cfg.network.bypass_hosts]
        bypass = (ipaddress.IPv4Network(network) for network in lan.bypass_addresses(cfg)[0])
        if mac in listed or lan.is_bypassed_address(ip, bypass):
            return actions.Outcome(2, managed.DEVICE_BYPASSES_VPN)
        try:
            address = ipaddress.IPv4Address(ip)
        except ValueError:
            return actions.Outcome(2, "такого устройства в сети нет — обновите страницу")
        if address not in gateway.network or address == gateway.ip:
            return actions.Outcome(2, "адрес устройства вне сети шлюза")
        name = (found or {}).get("name") or (lease.name if lease else "")
        return self._apply_devices(
            store_path,
            lambda record: managed.set_kernel_device(
                store_path, mac, str(address), name if lan.valid_hostname(name) else "",
                on=True, record=record,
            ),
            f"У устройства «{label}» российские адреса идут напрямую, мимо Xray",
            ("Его соединения с ними не зависят от Xray и не рвутся при его перезапуске. DNS — "
             "по-прежнему через Xray. Адрес устройства закрепится за ним",),
        )

    def _set_kernel_direct(self, body: dict, store_path: Path) -> actions.Outcome:
        """Российские адреса самой машины и контейнеров ядром мимо Xray (Ф6,
        routing.kernel_direct): переключатель «Этот компьютер» в карточке «Устройства».
        Правила nftables загружаются сразу, как при `xgw apply`."""
        on = body.get("on")
        if not isinstance(on, bool):
            return actions.Outcome(2, "ожидается on: true или false")
        problem = self.root_problem()
        if problem:
            return actions.Outcome(1, problem)
        try:
            cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
        self.cfg = cfg
        refusal = self._kernel_refusal(cfg) if on else ""
        if refusal:
            return actions.Outcome(2, refusal)
        if on:
            done = "Российские адреса этого компьютера и контейнеров идут напрямую, мимо Xray"
            notes: tuple[str, ...] = (
                "Соединения с ними не зависят от Xray и не рвутся при его перезапуске. DNS — "
                "по-прежнему через Xray",)
        else:
            done = "Российские адреса этого компьютера и контейнеров снова идут через Xray"
            notes = ()

        previous: list[bool | None] = []
        return self._apply_network(
            lambda: managed.set_kernel_direct(store_path, on, record_previous=previous.append),
            lambda: managed.rollback_kernel_direct(store_path, previous[0], on),
            done, notes,
        )

    def _apply_saved_network(self) -> tuple[Config | None, list[str]]:
        try:
            cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return None, [f"не удалось прочитать настройки: {exc}"]
        try:
            _done, problems = actions.apply_network(
                cfg, self.paths, self.capture_factory(cfg, self.paths, logger=self.log),
                logger=self.log, runner=self.runner,
            )
        except OSError as exc:
            problems = [f"не удалось применить сетевые настройки: {exc}"]
        return cfg, problems

    def _apply_network(
        self, change: Callable[[], bool], revert: Callable[[], bool], done: str,
        notes: tuple[str, ...],
    ) -> actions.Outcome:
        """Применить правку к nftables и DHCP; при сбое откатить её и перечитать настройки."""
        if not change():
            return actions.Outcome(0, "Ничего не изменилось", changed=False)
        _cfg, problems = self._apply_saved_network()
        if problems:
            original_error = "; ".join(problems)
            try:
                restored = revert()
            except (managed.ManagedError, OSError) as exc:
                return actions.Outcome(
                    1, f"Сеть не приняла изменение: {original_error}. "
                       f"Откат сохранённых настроек не выполнен: {exc}",
                )
            saved, recovery_problems = self._apply_saved_network()
            if saved is not None:
                self.cfg = saved
            rollback_text = (
                "сохранены настройки из параллельной правки" if restored is False
                else "прежние настройки возвращены"
            )
            text = f"Сеть не приняла изменение, {rollback_text}: {original_error}"
            if recovery_problems:
                text += ". Повторное применение не удалось: " + "; ".join(recovery_problems)
            return actions.Outcome(1, text)
        self._event(done)
        self._wake()
        return actions.Outcome(0, done, notes)

    def _config_names(self) -> set[str]:
        """Имена подписок, вписанных в config.toml: панель их не трогает."""
        mine = set(self.cfg.managed.subscriptions)
        return ({sub.name for sub in self.cfg.subscriptions if sub.name not in mine}
                | set(self.cfg.managed.hidden))

    def act(self, name: str, body: dict, origin: str = "", *,
            check_access: Callable[[], None] | None = None) -> dict:
        """Выполняет действие и возвращает {"ok", "text", "notes"}.

        origin — кто действует, если не панель («с телефона «…»», appapi.py). Тогда о
        действии одно событие «origin: итог» вместо событий панели («… из панели»)."""
        self._acting.origin, self._acting.texts = origin, []
        try:
            with self._lock:
                try:
                    if name.startswith("zapret2/job/"):
                        return self.desync_jobs.command(name.rsplit("/", 1)[1], body)
                    if name in ("zapret2/mode", "zapret2/settings",
                                "zapret2/probe", "zapret2/import"):
                        from . import zapret2_management

                        card = self.zapret2_overview()["zapret2"]
                        result = zapret2_management.command(
                            self.config_path, name.rsplit("/", 1)[1], body,
                            ready=card["fresh"], capture={"mode": self._capture().mode()},
                            budget_reader=self._probe_budget)
                        if result.get("changed"):
                            self._wake()
                        else:
                            # A conflict may originate from a CLI writer, not this Panel.
                            with contextlib.suppress(config.ConfigError):
                                self.cfg, _warnings = config.load(self.config_path)
                        return result
                    if name == "netcheck" and check_access is not None:
                        check_access()
                    if name in ("refresh", "scan", "speed", "speed/one"):
                        outcome = self._request_server_action(name, body, check_access)
                    else:
                        outcome = self._act(name, body)
                except managed.ServerSelectionChanged as exc:
                    self._wake(notify=False)
                    outcome = actions.Outcome(2, str(exc))
                except managed.ManagedError as exc:
                    outcome = actions.Outcome(2, str(exc))
                except OSError as exc:
                    outcome = actions.Outcome(1, f"не удалось записать настройки: {exc}")
        finally:
            self._acting.origin = ""
        self._selecting = (0.0, [])
        result = {
            "ok": outcome.ok,
            "text": masking.mask_text(outcome.text),
            "notes": [masking.mask_text(note) for note in outcome.notes],
        }
        if origin:
            # Не вышло — события панели о том, что успело случиться (обычно их нет).
            texts = self._acting.texts
            if outcome.ok and outcome.changed is not False:
                texts = [result["text"]]
            for text in texts:
                self._event(f"{origin}: {masking.mask_text(text)}")
        return result

    def _request_server_action(
        self, name: panel_server_requests.ServerRequest, body: dict,
        check_access: Callable[[], None] | None,
    ) -> actions.Outcome:
        def current():
            if check_access is not None:
                check_access()
            return self.cfg, self.daemon

        return panel_server_requests.request(
            name, self.paths, self.config_path, current,
            tag=body.get("tag"), lookup_target=self._speed_target,
        )

    def _act(self, name: str, body: dict) -> actions.Outcome:
        cfg, paths = self.cfg, self.paths
        store_path = managed.path_for(self.config_path)
        if name == "power":
            problem = self.root_problem()
            if problem:
                return actions.Outcome(1, problem)
            if body.get("on") is True:
                try:
                    cfg, _warnings = config.load(self.config_path)
                except config.ConfigError as exc:
                    return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
                self.cfg = cfg
                return actions.enable_checked(cfg, paths, self._capture(cfg))
            if body.get("on") is False:
                return actions.disable(cfg, paths, self._capture(cfg))
            return actions.Outcome(2, "ожидается on: true или false")
        if name == "pin":
            # Панель выбирает сервер бессрочно, как клиенты VPN; срок — для совместимости.
            tag, ttl = body.get("tag"), body.get("ttl", pinning.FOREVER)
            if not isinstance(tag, str) or ttl not in (pinning.FOREVER, *PIN_TTLS):
                return actions.Outcome(
                    2, "ожидается тег сервера и срок: " + ", ".join((pinning.FOREVER, *PIN_TTLS)),
                )
            return actions.pin(cfg, paths, tag, ttl, source="panel")
        if name == "unpin":
            return actions.unpin(cfg, paths, source="panel")
        if name == "add":
            return self._add(body, store_path)
        if name == "servers":
            return self._set_servers(body, store_path)
        if name == "priority":
            return self._set_priority(body, store_path)
        if name == "core":
            return self._set_core(body, store_path)
        if name == "device":
            return self._set_device(body, store_path)
        if name == "device/route":
            return self._set_route(body, store_path)
        if name == "direct":
            return self._set_kernel_direct(body, store_path)
        if name == "device/direct":
            return self._set_kernel_device(body, store_path)
        if name.startswith("record/"):
            return self._record(name.removeprefix("record/"), body)
        if name.startswith("tailscale/"):
            return self._tailscale(name.removeprefix("tailscale/"), body, store_path)
        if name.startswith("phones/"):
            return self._phone_action(name.removeprefix("phones/"), body, store_path)
        if name == "cores/check":
            if self.daemon is None:
                return actions.Outcome(1, "демон XGW ещё не готов — повторите через минуту")
            self.daemon.request_core_check()
            return actions.Outcome(0, "Проверяю выпуски Xray и sing-box на GitHub…")
        if name in ("cores/update", "cores/rollback"):
            return self._core_job(name.removeprefix("cores/"), body)
        if name == "subscription/remove":
            sub = body.get("name")
            if not isinstance(sub, str) or not sub:
                return actions.Outcome(2, "такой подписки нет")
            try:
                cfg, _warnings = config.load(self.config_path)
            except config.ConfigError as exc:
                return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
            self.cfg = cfg
            from_panel = sub in cfg.managed.subscriptions
            if from_panel:
                changed = managed.remove_subscription(store_path, sub)
                done = f"Подписка «{sub}» убрана"
            elif any(item.name == sub for item in cfg.subscriptions):
                # Вписана в config.toml (п. 337): файл не переписывается — отметка в panel.json.
                # Кэш ответа остаётся: вернули, а подписка не ответила — серверы всё равно есть.
                changed = managed.hide_subscription(store_path, sub, True)
                done = (f"Подписка «{sub}» убрана; запись в config.toml сохранена — вернуть "
                        "можно в разделе «Подписки»")
            else:
                return actions.Outcome(2, "такой подписки нет")
            if not changed:
                with contextlib.suppress(config.ConfigError):
                    self.cfg, _warnings = config.load(self.config_path)
                return actions.Outcome(2, "такой подписки нет")
            if from_panel:
                SubscriptionCache(paths.cache_dir).forget(sub)
            self._event(f"подписка «{sub}» убрана из панели")
            self._wake()
            return actions.Outcome(0, done)
        if name == "subscription/restore":
            sub = body.get("name")
            if not isinstance(sub, str) or not sub:
                return actions.Outcome(2, "такой убранной подписки нет")
            try:
                self.cfg, _warnings = config.load(self.config_path)
            except config.ConfigError as exc:
                return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
            if sub not in self.cfg.managed.hidden:
                return actions.Outcome(2, "такой убранной подписки нет")
            if not managed.hide_subscription(store_path, sub, False):
                # Другой писатель уже вернул подписку после чтения настроек.
                with contextlib.suppress(config.ConfigError):
                    self.cfg, _warnings = config.load(self.config_path)
                return actions.Outcome(2, "такой убранной подписки нет")
            self._event(f"подписка «{sub}» возвращена из панели")
            self._wake()
            return actions.Outcome(0, f"Подписка «{sub}» возвращена — получаю серверы…")
        if name == "subscription/edit":
            sub = body.get("name")
            if not isinstance(sub, str) or not sub:
                return actions.Outcome(2, "такой подписки нет")
            try:
                self.cfg, _warnings = config.load(self.config_path)
            except config.ConfigError as exc:
                return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
            if sub in self._config_names():
                return actions.Outcome(
                    2, "эту подписку панель изменить не может: она вписана в config.toml"
                )
            if sub not in self.cfg.managed.subscriptions:
                return actions.Outcome(2, "такой подписки нет")
            user_agent = body.get("user_agent")
            headers = body.get("headers")
            allow_http = body.get("allow_http")
            if "allow_http" in body and not isinstance(allow_http, bool):
                return actions.Outcome(2, "allow_http должен быть логическим значением")
            if user_agent is not None and not isinstance(user_agent, str):
                return actions.Outcome(2, "user_agent должен быть строкой")
            if headers is not None and not isinstance(headers, dict):
                return actions.Outcome(2, "headers должен быть объектом")
            if body.get("preset") == "happ":
                user_agent, headers = managed.happ_preset(self.paths.root, headers)
            edit = managed.edit_subscription(
                store_path, sub, user_agent=user_agent, headers=headers, allow_http=allow_http,
            )
            if edit in (managed.SubscriptionEdit.MISSING, managed.SubscriptionEdit.UNCHANGED):
                with contextlib.suppress(config.ConfigError):
                    self.cfg, _warnings = config.load(self.config_path)
                if edit is managed.SubscriptionEdit.MISSING:
                    return actions.Outcome(2, "такой подписки нет")
                return actions.Outcome(0, f"Настройки подписки «{sub}» не изменились")
            if edit is managed.SubscriptionEdit.HEADERS_CHANGED:
                SubscriptionCache(paths.cache_dir).forget(sub)
            self._event(f"подписка «{sub}» изменена в панели")
            self._wake()
            return actions.Outcome(0, f"Подписка «{sub}» изменена — получаю серверы…")
        if name == "link/remove":
            identifier = body.get("id")
            if not isinstance(identifier, str) or not identifier:
                return actions.Outcome(2, "ожидается идентификатор ссылки сервера")
            if any(managed.link_id(link) == identifier and link not in cfg.managed.links
                   for link in cfg.manual.links):
                return actions.Outcome(
                    2, "эту ссылку панель убрать не может: она вписана в config.toml"
                )
            if not managed.remove_link(store_path, identifier):
                return actions.Outcome(2, "этой ссылки больше нет в списке")
            self._event("ссылка сервера убрана из панели")
            self._wake()
            return actions.Outcome(0, "Ссылка сервера убрана")
        if name == "freepool/mode":
            mode = str(body.get("mode") or "")
            outcome = actions.set_pool_mode(
                self.paths, store_path, mode, refuse_closing=True, config_path=self.config_path,
            )
            if outcome.ok:
                self._wake()
            return outcome
        if name == "freepool/pin":
            wanted = body.get("id")
            if not isinstance(wanted, str):
                return actions.Outcome(2, "ожидается id сервера пула или пусто")
            outcome = actions.set_pool_pin(
                self.paths, store_path, cfg, wanted, config_path=self.config_path,
            )
            if outcome.ok:
                self._wake(notify=bool(outcome.changed))
            return outcome
        if name == "freepool/refresh":
            if self.daemon is None or cfg.free_pool.mode == "off":
                return actions.Outcome(2, "сначала включите наблюдение за бесплатным пулом")
            if PoolStore(self.paths).background_paused():
                return actions.Outcome(2, "сначала возобновите фоновую работу бесплатного пула")
            if "source" in body:
                if not isinstance(body["source"], str):
                    return actions.Outcome(2, "ожидается имя источника")
                outcome = actions.request_pool_refresh(self.paths, cfg, body["source"])
                if outcome.ok:
                    self.daemon.poke.set()
                return outcome
            self.daemon.request_freepool_refresh()
            return actions.Outcome(0, "Опрашиваю источники бесплатных серверов через подписку…")
        if name == "freepool/test":
            if self.daemon is None:
                return actions.Outcome(2, "демон ещё не готов к проверке кандидата")
            if not isinstance(body.get("id"), str):
                return actions.Outcome(2, "ожидается полный id кандидата")
            outcome = actions.request_pool_test(self.paths, cfg, body["id"])
            if outcome.ok:
                self.daemon.poke.set()
            return outcome
        if name == "freepool/select":
            if set(body) == {"reset"} and body["reset"] is True:
                region = policy = None
            elif set(body) == {"region", "policy"} and all(
                isinstance(value, str) for value in body.values()
            ):
                region, policy = body["region"], body["policy"]
            else:
                return actions.Outcome(2, "ожидается пара region и policy или reset: true")
            outcome = actions.set_pool_selection(self.paths, self.config_path, region, policy)
            if outcome.ok:
                self._wake()
            return outcome
        if name == "freepool/background":
            if not isinstance(body.get("paused"), bool):
                return actions.Outcome(2, "ожидается paused: true или false")
            outcome = actions.set_pool_background(self.paths, body["paused"])
            if outcome.ok:
                self._wake()
            return outcome
        if name == "mobile-lists":
            on = body.get("on")
            if not isinstance(on, bool) or (on and body.get("confirmed") is not True):
                return actions.Outcome(2, "Подтвердите разрешение для группы «Мобильный интернет».")
            changed = managed.set_mobile_lists(store_path, on)
            if changed:
                self._event("Мобильный интернет — " + ("разрешён для VPN" if on else "отключён"))
            self._wake(notify=changed)
            return actions.Outcome(0, "Настройка группы «Мобильный интернет» сохранена.",
                                   changed=changed)
        if name == "sticky":
            on = body.get("on")
            if not isinstance(on, bool):
                return actions.Outcome(2, "ожидается on: true или false")
            changed = managed.set_sticky(store_path, on)
            if changed:
                self._event(
                    "основной сервер включён в панели" if on
                    else "основной сервер выключен в панели: сервер выбирает ядро по задержке"
                )
            self._wake(notify=changed)
            text = (
                "Основной сервер включён: весь трафик пойдёт через самый быстрый" if on
                else "Основной сервер выключен: сервер выбирает ядро"
            )
            return actions.Outcome(0, text, changed=changed)
        if name == "netcheck":
            return self._netcheck.start(cfg, self.capture_factory)
        return actions.Outcome(2, "нет такого действия")

    def _speed_target(self, tag: str) -> panel_server_requests.SpeedTarget | actions.Outcome:
        """Найти участника или запасного по тегу из строки панели."""
        _snapshot, _xray_ok, members, spares = self._core(time.time(), cfg=self.cfg)
        entry = next(
            (item for item in (*members, *spares)
             if pinning.same_server(str(item.get("tag") or ""), tag)),
            None,
        )
        if entry is None:
            return actions.Outcome(2, "такого сервера сейчас нет ни в работе, ни среди запасных")
        name = entry.get("name") or entry.get("tag") or tag
        if self.cfg.managed.mobile_lists is not True:
            blocked = engine.excluded_inventory_ids(engine.load_inventory(self.paths))
            key = str(entry.get("fingerprint") or tag.rpartition("-")[2])
            if blocked_server_name(name) or (key and any(fp.startswith(key) for fp in blocked)):
                return actions.Outcome(2, "Группа «Мобильный интернет» отключена для VPN.")
        if float(entry.get("cost") or 0.0) >= SKIP_PRICE:
            return actions.Outcome(
                2, f"скорость «{name}» не замеряется: серверы x100 — для LTE"
            )
        return panel_server_requests.SpeedTarget(
            str(entry.get("fingerprint") or entry.get("tag")), name,
        )

    def _add(self, body: dict, store_path: Path) -> actions.Outcome:
        """Вставленный текст: адрес подписки либо ссылки серверов."""
        text = body.get("text")
        name = body.get("name") or ""
        if not isinstance(text, str) or not isinstance(name, str) or not text.strip():
            return actions.Outcome(2, "вставьте адрес подписки или ссылку сервера")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        is_subscription = len(lines) == 1 and lines[0].lower().startswith(("http://", "https://"))
        if not is_subscription and not any(
            line.lower().startswith(_LINK_SCHEMES) for line in lines
        ):
            return actions.Outcome(
                2, "Вставьте адрес подписки (https://…) или поддерживаемую ссылку сервера.",
            )
        try:
            self.cfg, _warnings = config.load(self.config_path)
        except config.ConfigError as exc:
            return actions.Outcome(1, f"не удалось прочитать настройки: {exc}")
        if is_subscription:
            allow_http = body.get("allow_http", False)
            if not isinstance(allow_http, bool):
                return actions.Outcome(2, "allow_http должен быть логическим значением")
            user_agent = body.get("user_agent") if isinstance(body.get("user_agent"), str) else ""
            headers = body.get("headers") if isinstance(body.get("headers"), dict) else {}
            if body.get("preset") == "happ":
                user_agent, headers = managed.happ_preset(self.paths.root, headers)
            added = managed.add_subscription(
                store_path, lines[0], name, taken=self._config_names(),
                user_agent=user_agent, headers=headers, allow_http=allow_http,
            )
            self._event(f"подписка «{added}» добавлена из панели")
            self._wake()
            return actions.Outcome(0, f"Подписка «{added}» добавлена — получаю серверы…")
        mine = set(self.cfg.managed.links)
        taken = {link for link in self.cfg.manual.links if link not in mine}
        count = managed.add_links(store_path, "\n".join(lines), taken=taken)
        if not count:
            return actions.Outcome(2, "эти ссылки уже добавлены")
        self._event(f"ссылок серверов добавлено из панели: {count}")
        self._wake()
        return actions.Outcome(0, f"Добавлено серверов: {count}")

    def _event(self, text: str) -> None:
        if getattr(self._acting, "origin", ""):
            self._acting.texts.append(text)  # событие действия напишет act — одно
            return
        try:
            with actions.open_store(self.paths) as store:
                store.add_event("panel", text)
        except (OSError, sqlite3.Error) as exc:
            self.log.error("событие не записано: %s", exc)

    # --- HTTP ---------------------------------------------------------------------

    @property
    def token(self) -> str:
        # Панель из конфига проверяет токен с диска, чтобы ротация отзывала старые cookie.
        return read_token(self.paths) if self._token is None else self._token

    @staticmethod
    def _cookie(token: str) -> str:
        return hmac.new(token.encode("utf-8"), b"xgw-panel", hashlib.sha256).hexdigest()

    def _tailnet_host(self) -> str:
        """Host панели по tailnet: только пока Serve включён из панели (флаг в panel.json).
        Serve приходит на 127.0.0.1 и передаёт Host, с которым открыта страница."""
        name = self.cfg.managed.tailscale_serve
        return f"{name}:{ts.SERVE_PORT}" if name else ""

    def _hosts(self) -> set[str]:
        hosts = {f"127.0.0.1:{self.port}", f"localhost:{self.port}"}
        tailnet = self._tailnet_host()
        if tailnet:
            hosts.add(tailnet)
        return hosts

    def _authorized(self, handler: BaseHTTPRequestHandler) -> bool:
        token = self.token
        if not token:
            return False
        expected = self._cookie(token).encode("ascii")
        for part in (handler.headers.get("Cookie") or "").split(";"):
            name, _, value = part.strip().partition("=")
            if name == COOKIE and hmac.compare_digest(value.encode("utf-8", "replace"), expected):
                return True
        return False

    def _recheck_access(self, handler: BaseHTTPRequestHandler, host: str) -> None:
        if host not in self._hosts():
            raise Refused(HTTPStatus.FORBIDDEN, "Адрес панели изменился")
        if not self._authorized(handler):
            raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")

    @staticmethod
    def _login_redirect(handler: BaseHTTPRequestHandler, cookie: str = "") -> None:
        handler.send_response(HTTPStatus.SEE_OTHER)
        handler.send_header("Location", "/")
        if cookie:
            handler.send_header("Set-Cookie", cookie)
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("Referrer-Policy", "no-referrer")
        handler.send_header("Content-Length", "0")
        handler.end_headers()

    def handle(self, handler: BaseHTTPRequestHandler, method: str) -> None:
        if getattr(handler, "cut", False):
            handler.close_connection = True  # запрос не дочитан за срок — отвечать некому
            return
        if method != "POST":
            httpbound.request_read(handler)  # тело есть только у POST: его срок снимает _read_body
        body = method != "HEAD"
        try:
            self._route(handler, method, body)
        except Refused as exc:
            self._text(handler, exc.code, str(exc) + "\n", body)

    def _route(self, handler: BaseHTTPRequestHandler, method: str, body: bool) -> None:
        host = (handler.headers.get("Host") or "").strip().lower()
        if host not in self._hosts():
            raise Refused(
                HTTPStatus.FORBIDDEN,
                f"Панель открывается только по адресу http://127.0.0.1:{self.port}/",
            )
        url = urlsplit(handler.path)
        if url.path == "/api/tray" or url.path.startswith("/api/tray/"):
            self._tray(handler, method, url.path, host, body)
            return
        if method == "POST":
            if self.status_reader is not None and url.path == "/api/zapret2/status":
                raise Refused(HTTPStatus.METHOD_NOT_ALLOWED, "Маршрут доступен для чтения")
            self._post(handler, url.path, host)
            return
        if url.path in _STATIC:
            name, content_type = _STATIC[url.path]
            self._file(handler, name, content_type, body)
            return
        query = parse_qs(url.query, keep_blank_values=True)
        if "token" in query:
            # Existing bookmarks lead back to the panel with their current session.
            self._login_redirect(handler)
            return
        once = (query.get("login") or [""])[0]  # одноразовый код (new_login)
        if method == "GET" and url.path == "/" and once:
            token = self.token
            if not token or not use_login(self.paths, once):
                time.sleep(0.5)
                self._file(handler, "login.html", "text/html; charset=utf-8", body,
                           code=HTTPStatus.FORBIDDEN)
                return
            # По tailnet страница открыта по https — cookie туда же и только по https.
            secure = "; Secure" if host == self._tailnet_host() else ""
            self._login_redirect(
                handler,
                f"{COOKIE}={self._cookie(token)}; Path=/; HttpOnly; SameSite=Strict; "
                f"Max-Age=31536000{secure}",
            )
            return
        authorized = self._authorized(handler)
        if url.path == "/":
            self._file(
                handler, "index.html" if authorized else "login.html",
                "text/html; charset=utf-8", body,
            )
        elif url.path == "/zapret2":
            self._file(handler, "zapret2.html" if authorized else "login.html",
                       "text/html; charset=utf-8", body)
        elif url.path == "/api/zapret2/overview":
            if not authorized:
                raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")
            self._json(handler, HTTPStatus.OK, self.zapret2_overview(), body)
        elif self.status_reader is not None and url.path == "/api/zapret2/status":
            origins = handler.headers.get_all("Origin")
            if (host == self._tailnet_host()
                    or (origins is not None and origins != [f"http://{host}"])):
                raise Refused(HTTPStatus.FORBIDDEN, "Недопустимый источник запроса")
            if not authorized:
                raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")
            try:
                status = self.status_reader()
            except (OSError, ValueError):
                raise Refused(HTTPStatus.SERVICE_UNAVAILABLE, "Статус запаздывает") from None
            self._json(handler, HTTPStatus.OK, {"zapret2": status}, body)
        elif url.path == "/api/state":
            if not authorized:
                raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")
            if method == "GET" and host != self._tailnet_host():
                self._page_signal(handler.headers.get("X-XGW-Focus"))
            self._json(handler, HTTPStatus.OK, self.state(), body)
        elif url.path in ("/api/pool", "/api/traffic"):
            if not authorized:
                raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")
            if url.path == "/api/pool":
                report = self.pool_servers()
            else:
                report = self.traffic((query.get("days") or ["1"])[0])
            self._recheck_access(handler, host)
            self._json(handler, HTTPStatus.OK, report, body)
        elif url.path.startswith("/records/"):
            if not authorized:
                raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")
            self._record_file(handler, url.path.removeprefix("/records/"), body)
        else:
            raise Refused(HTTPStatus.NOT_FOUND, "Нет такой страницы")

    def _tray(
        self, handler: BaseHTTPRequestHandler, method: str, path: str, host: str, body: bool,
    ) -> None:
        """Значок в трее (tray.py, ТЗ R9): состояние и два действия — «проверить выпуски
        ядер» и «замерить скорость» — по своему токену трея и только с этой машины (не по
        tailnet). Больше этот токен не открывает ничего."""
        if method == "POST":
            self._read_body(handler)  # дочитать запрос до ответа (см. _read_body)
        if host == self._tailnet_host():
            raise Refused(HTTPStatus.FORBIDDEN, "Значок трея — только на самой машине")
        if not tray.check(self.paths, handler.headers.get(tray.HEADER) or ""):
            time.sleep(0.5)  # перебор токена не должен быть быстрым
            raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен токен трея")
        if method in ("GET", "HEAD") and path == "/api/tray":
            self._json(handler, HTTPStatus.OK, self.tray_state(), body)
            return
        action = path.removeprefix("/api/tray/")
        if method != "POST" or action not in tray.ACTIONS:
            raise Refused(HTTPStatus.NOT_FOUND, "Нет такого действия")
        self._json(handler, HTTPStatus.OK, self.act(action, {}, origin="значок в трее"), True)

    def tray_state(self) -> dict:
        """Сводка для значка: состояние шлюза, версии ядер, через какой сервер идёт трафик
        (страна и скорость), идёт ли задание ядра, заняты ли кнопки, сколько секунд назад
        вкладка панели опрашивала шлюз, была в фокусе, скрылась и закрылась (None — ни разу)."""
        cfg, daemon = self.cfg, self.daemon
        now = time.time()
        snapshot = status.read_status(self.paths, max_age=float("inf")) or {}
        members, spares = snapshot.get("members") or [], snapshot.get("spares") or []
        pin = self._pin(now)
        chosen = None
        if cfg.speed.sticky:
            chosen = next((member for member in members if member.get("main")), None)
        pinned = False
        if pin and not pin.get("down"):
            found = next(
                (entry for entry in (*members, *spares)
                 if pinning.same_server(str(entry.get("tag") or ""), str(pin.get("tag") or ""))),
                None,
            )
            if found is not None:
                chosen, pinned = found, True
        main = None
        if chosen is not None:
            parts = str(chosen.get("tag") or "").split("-")
            main = {
                "name": chosen.get("name") or chosen.get("tag"),
                "country": parts[1].upper() if len(parts) > 2 else "",
                "mbps": chosen.get("speed_mbps"), "pinned": pinned,
            }
        return {
            "enabled": cfg.tray.enabled,
            "version": __version__,
            "state": snapshot.get("state"),
            "action": snapshot.get("action") or "",
            "xray": (snapshot.get("xray") or {}).get("version") or "",
            "singbox": (snapshot.get("singbox") or {}).get("version") or "",
            "core_job": cores.job_active(self.paths, now),
            "main": main,
            "speed_on": bool(cfg.speed.unlimited_hours or cfg.speed.limited_hours),
            "busy": {
                "cores": bool(daemon is not None and daemon.cores_pending),
                "speed": bool(daemon is not None and daemon.speed_pending),
            },
            "panel": address(cfg),
            "page": {
                name: round(time.monotonic() - moment, 1) if moment else None
                for name, moment in self._page.items()
            },
        }

    def _page_signal(self, how: str | None) -> None:
        """Опрос вкладки (X-XGW-Focus: 1 или 0) или её «скрылась» / «закрылась» (app.js)."""
        if how not in ("0", "1", "hidden", "closed"):
            return
        now = time.monotonic()
        if how in ("hidden", "closed"):
            self._page[how] = now
            return
        self._page["seen"] = now
        if how == "1":
            self._page["focused"] = now

    @staticmethod
    def _read_body(handler: BaseHTTPRequestHandler) -> bytes | None:
        """Тело запроса; None — оно больше допустимого.

        Читается до любых проверок: если ответить отказом, не дочитав запрос,
        соединение оборвётся раньше, чем браузер получит ответ.
        """
        try:
            length = int(handler.headers.get("Content-Length") or "0")
        except ValueError as exc:
            raise Refused(HTTPStatus.BAD_REQUEST, "Неверная длина запроса") from exc
        if length < 0:
            raise Refused(HTTPStatus.BAD_REQUEST, "Неверная длина запроса")
        if length <= MAX_BODY:
            data = handler.rfile.read(length)
            httpbound.request_read(handler)
            return data
        left = min(length, MAX_DRAIN)
        while left > 0:
            chunk = handler.rfile.read(min(left, 65536))
            if not chunk:
                break
            left -= len(chunk)
        httpbound.request_read(handler)
        handler.close_connection = True
        return None

    def _post(self, handler: BaseHTTPRequestHandler, path: str, host: str) -> None:
        data = self._read_body(handler)
        if not self._authorized(handler):
            raise Refused(HTTPStatus.UNAUTHORIZED, "Нужен вход в панель")
        # Запрос должен прийти со страницы самой панели: заголовок, которого у
        # формы на чужом сайте быть не может, и источник — тот же адрес.
        origin = handler.headers.get("Origin")
        site = handler.headers.get("Sec-Fetch-Site")
        scheme = "https" if host == self._tailnet_host() else "http"
        if (
            handler.headers.get(HEADER) != "1"
            or (origin is not None and origin.lower() != f"{scheme}://{host}")
            or (site is not None and site.lower() != "same-origin")
        ):
            raise Refused(HTTPStatus.FORBIDDEN, "Запрос не со страницы панели")
        if not path.startswith("/api/"):
            raise Refused(HTTPStatus.NOT_FOUND, "Нет такого действия")
        if data is None:
            raise Refused(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "Запрос слишком большой")
        try:
            payload = json.loads(data or b"{}")
        except (ValueError, UnicodeDecodeError) as exc:
            raise Refused(HTTPStatus.BAD_REQUEST, "Ожидается JSON") from exc
        if not isinstance(payload, dict):
            raise Refused(HTTPStatus.BAD_REQUEST, "Ожидается объект JSON")
        name = path[len("/api/"):]
        if name in ("refresh", "scan", "speed", "speed/one", "netcheck"):
            # Команда может ждать другой операции под _lock, а сессия за это время измениться.
            result = self.act(
                name, payload, check_access=lambda: self._recheck_access(handler, host),
            )
        else:
            result = self.act(name, payload)
        self._json(handler, HTTPStatus.OK, result, True)

    # --- ответы -------------------------------------------------------------------

    def _file(
        self, handler, name: str, content_type: str, body: bool,
        *, code: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        try:
            data = (UI_DIR / name).read_bytes()
        except OSError as exc:
            raise Refused(HTTPStatus.INTERNAL_SERVER_ERROR, f"нет файла панели {name}") from exc
        self._send(handler, code, content_type, data, body)

    def _record_file(self, handler, name: str, body: bool) -> None:
        """Файл записи трафика — скачать (Wireshark открывает .pcap)."""
        path = self.recorder.path(name)
        if path is None:
            raise Refused(HTTPStatus.NOT_FOUND, "Нет такой записи")
        try:
            with recording.download_slot():
                size = path.stat().st_size
                handler.send_response(HTTPStatus.OK)
                handler.send_header("Content-Type", "application/vnd.tcpdump.pcap")
                handler.send_header("Content-Disposition", f'attachment; filename="xgw-{name}"')
                handler.send_header("Content-Length", str(size))
                handler.send_header("Cache-Control", "no-store")
                handler.send_header("X-Content-Type-Options", "nosniff")
                handler.send_header("Content-Security-Policy", _CSP)
                handler.end_headers()
                if body and not recording.send_file(path, size, handler.wfile):
                    handler.close_connection = True
                    self.log.info("панель: скачивание записи прервано — дольше %.0f с",
                                  recording.SEND_DEADLINE)
        except recording.Busy as exc:
            raise Refused(HTTPStatus.TOO_MANY_REQUESTS, str(exc)) from exc

    def _text(self, handler, code: HTTPStatus, text: str, body: bool) -> None:
        self._send(handler, code, "text/plain; charset=utf-8", text.encode("utf-8"), body)

    def _json(self, handler, code: HTTPStatus, payload: dict, body: bool) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(handler, code, "application/json; charset=utf-8", data, body)

    @staticmethod
    def _send(handler, code: HTTPStatus, content_type: str, data: bytes, body: bool) -> None:
        handler.send_response(code)
        handler.send_header("Content-Type", content_type)
        handler.send_header("Content-Length", str(len(data)))
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("Referrer-Policy", "no-referrer")
        handler.send_header("X-Content-Type-Options", "nosniff")
        handler.send_header("X-Frame-Options", "DENY")
        handler.send_header("Content-Security-Policy", _CSP)
        handler.end_headers()
        if body:
            handler.wfile.write(data)
