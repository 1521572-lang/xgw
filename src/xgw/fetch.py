"""HTTP- и DoH-клиент XGW на сокетах с SO_MARK.

Подписки, bootstrap-DNS (DoH и DoT по IP, обычный UDP-DNS) и проверки провайдера.
Только стандартная библиотека: http.client, ssl, socket.
"""

from __future__ import annotations

import base64
import contextlib
import errno
import http.client
import io
import ipaddress
import os
import secrets
import select
import socket
import ssl
import struct
import threading
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from . import marknet, masking

DEFAULT_TIMEOUT = 15.0
RETRY_DELAYS = (2.0, 4.0, 8.0)
DEFAULT_UA = "xgw/0.1"
MAX_BODY = 128 * 1024 * 1024  # потолок ответа: архив Xray ~30 МиБ, подписки — килобайты
_RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
CRLF = "\r\n"
HEAD_END = b"\r\n\r\n"  # конец заголовков HTTP
# Ожидание, которое можно прервать (wait_io), идёт кусками такой длины: столько демон самое
# большее ждёт сеть после команды остановки.
CANCEL_SLICE = 0.5

_sleep = time.sleep  # подменяется в тестах
# Резолвер bootstrap, который не ответил, пробуется последним столько секунд (0.1.18, ТЗ R4a):
# DoH-запрос к недоступному адресу ждёт таймаута, и каждый такой резолвер в начале списка
# задерживал бы разрешение имён на секунды. Память — на процесс (демон, установка, служба
# ядер); итог проверки всех резолверов демон пишет в журнал событий и diag (bootstrap.py).
RESOLVER_PAUSE = 600.0
_resolver_down: dict[str, float] = {}
_resolver_lock = threading.Lock()
_tls_lock = threading.Lock()
_tls_cache: tuple[object, ssl.SSLContext] | None = None


def _ca_bundle_stamp() -> tuple[object, str | None, str | None, tuple[int, int, int] | None]:
    paths = ssl.get_default_verify_paths()
    file_stamp: tuple[int, int, int] | None = None
    if paths.cafile:
        try:
            info = os.stat(paths.cafile)
        except OSError:
            file_stamp = None
        else:
            file_stamp = (info.st_ino, info.st_mtime_ns, info.st_size)
    return (ssl.create_default_context, paths.cafile, paths.capath, file_stamp)


def default_tls_context() -> ssl.SSLContext:
    """Общий SSLContext для HTTPS/DoH/DoT без повторного чтения системного набора CA."""
    global _tls_cache
    stamp = _ca_bundle_stamp()
    cached = _tls_cache
    if cached is not None and cached[0] == stamp:
        return cached[1]
    with _tls_lock:
        cached = _tls_cache
        if cached is not None and cached[0] == stamp:
            return cached[1]
        context = ssl.create_default_context()
        _tls_cache = (stamp, context)
        return context
# У DoH и DoT сертификат удостоверяет сервер TLS. Это не проверка DNSSEC.
# Обычный udp:// провайдер перехватывает на порту 53 и на имя
# из реестра блокировок отвечает адресом заглушки — для доменов подписок такие резолверы не
# спрашиваются вовсе (0.2.0, п. 1.1 рекомендаций к аудиту).
ENCRYPTED_SCHEMES = ("https://", "tls://")
DOT_PORT = 853
# Адреса, которых у сервера подписки в интернете быть не может: так отвечает подменённый DNS
# («0.0.0.0», «127.0.0.1», адрес из частной сети провайдера). Документационные сети
# (192.0.2.0/24 и др.) сюда не входят: заглушки ими не пользуются.
_BOGONS = tuple(
    ipaddress.ip_network(net)
    for net in (
        "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8", "169.254.0.0/16",
        "172.16.0.0/12", "192.168.0.0/16", "224.0.0.0/4", "240.0.0.0/4",
    )
)
_NAT64 = ipaddress.ip_network("64:ff9b::/96")


def encrypted(entries: Sequence[str]) -> list[str]:
    """Только шифрованные резолверы — DoH и DoT, без udp://."""
    return [entry for entry in entries if entry.startswith(ENCRYPTED_SCHEMES)]


def is_bogon(address: str) -> bool:
    """Адрес, которым подменённый DNS отвечает вместо настоящего (_BOGONS)."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return True
    return ip.version != 4 or any(ip in net for net in _BOGONS)


def disallowed_address(address: str) -> bool:
    """Адрес, на который подписку запрашивать нельзя: служебные сети (_BOGONS), в том числе
    записанные внутри IPv6, и всё неглобальное в IPv6 (п. 347, A-01). В отличие от is_bogon
    публичный IPv6 здесь разрешён: это проверка назначения, а не ответа на запрос A."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return True
    if ip.version == 6:
        embedded = ip.ipv4_mapped or ip.sixtofour
        if embedded is None:
            # ::a.b.c.d (устаревшая запись IPv4) и NAT64 ведут к IPv4, которого здесь не видно.
            return int(ip) >> 32 == 0 or ip in _NAT64 or ip.is_multicast or not ip.is_global
        ip = embedded
    return any(ip in net for net in _BOGONS)


def resolver_order(entries: Sequence[str], now: float | None = None) -> list[str]:
    """Резолверы в порядке попыток: недавно не ответившие — в конце (порядок внутри групп
    сохраняется)."""
    now = time.monotonic() if now is None else now
    with _resolver_lock:
        down = {entry for entry, until in _resolver_down.items() if until > now}
    return [entry for entry in entries if entry not in down] + [
        entry for entry in entries if entry in down
    ]


def resolver_failed(entry: str, now: float | None = None) -> None:
    now = time.monotonic() if now is None else now
    with _resolver_lock:
        _resolver_down[entry] = now + RESOLVER_PAUSE


def resolver_answered(entry: str) -> None:
    with _resolver_lock:
        _resolver_down.pop(entry, None)


class FetchError(Exception):
    pass


class Cancelled(Exception):
    """Ожидание сети прервано (cancel): демон останавливается."""


def wait_io(sock: socket.socket, op, timeout: float, cancel: threading.Event | None = None):
    """op() — одна операция с сокетом (recv, рукопожатие TLS) с таймаутом timeout, как при
    sock.settimeout(timeout). С cancel ожидание идёт кусками по CANCEL_SLICE: событие
    выставлено — Cancelled. Повторять op после таймаута можно: recv ещё ничего не забрал,
    рукопожатие TLS продолжается с того места, где ждало данных."""
    if cancel is None:
        sock.settimeout(timeout)
        return op()
    deadline = time.monotonic() + timeout
    while True:
        if cancel.is_set():
            raise Cancelled
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("timed out")
        sock.settimeout(min(left, CANCEL_SLICE))
        try:
            return op()
        except TimeoutError:
            continue


def wait_connect(
    sock: socket.socket, address: tuple[str, int], timeout: float,
    cancel: threading.Event | None = None,
) -> None:
    """sock.connect(address) с таймаутом timeout. С cancel соединение ждётся кусками по
    CANCEL_SLICE, как в wait_io: событие выставлено — Cancelled."""
    if cancel is None:
        sock.settimeout(timeout)
        sock.connect(address)
        return
    if cancel.is_set():
        raise Cancelled
    deadline = time.monotonic() + timeout
    sock.setblocking(False)
    code = sock.connect_ex(address)
    while code in (errno.EINPROGRESS, errno.EALREADY, errno.EWOULDBLOCK):
        if cancel.is_set():
            raise Cancelled
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("timed out")
        _readable, writable, _failed = select.select([], [sock], [], min(left, CANCEL_SLICE))
        if writable:
            code = sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
    if code:
        raise OSError(code, os.strerror(code))
    sock.settimeout(timeout)


class ProxyError(FetchError):
    """http-inbound Xray не открыл туннель (нет связи, 407, 5xx)."""

    def __init__(self, message: str, status: int = 0) -> None:
        super().__init__(message)
        self.status = status


class ProxyConnectTimeout(TimeoutError):
    """TCP со входом прокси открыт, обмен HTTP CONNECT не завершился в срок."""


class ResolveError(Exception):
    pass


class NoSuchDomain(ResolveError):
    """Резолвер ответил определённо: имени нет (NXDOMAIN) либо у него нет адреса IPv4.

    В отличие от сбоя резолвера (таймаут, отказ) повтор сразу ничего не даст: сервер с
    таким адресом недоступен, пока владелец домена его не вернёт.
    """


@dataclass
class FetchResult:
    status: int
    headers: dict[str, str]
    body: bytes
    url: str = ""
    # Прямой запрос к имени хоста: имя (последнего адреса после перенаправлений), IP-адрес, с
    # которым прошло рукопожатие TLS, и взят ли он из запасных (fallback), а не от резолвера.
    host: str = ""
    address: str = ""
    from_fallback: bool = False
    # IP, переданный в CONNECT для HTTPS и подтверждённый сертификатом по имени.
    tunnel_address: str = ""


def fetch_url(
    url: str,
    *,
    headers: dict[str, str] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    mark: int | None = None,
    retries: int = 3,
    backoffs: tuple[float, ...] = RETRY_DELAYS,
    bootstrap: Sequence[str] | None = None,
    proxy: tuple[str, int] | None = None,
    data: bytes | None = None,
    cancel: threading.Event | None = None,
    strict_dns: bool = False,
    fallback: dict[str, list[str]] | None = None,
    allow_private: bool = False,
    max_body: int | None = None,
    same_origin_http: bool = False,
    follow_redirects: bool = True,
) -> FetchResult:
    """GET (или POST, если задано тело `data`): первая попытка и до `retries`
    повторов с паузами 2, 4 и 8 с.

    Повторяются только временные сбои: сетевые ошибки и ответы 429/5xx.
    `bootstrap` — резолверы для имени хоста (сокетами с той же меткой); без них
    имя разрешает системный резолвер, то есть запрос DNS пойдёт через перехват.
    `proxy` — http-inbound Xray (127.0.0.1:<http_port>): запрос идёт CONNECT-туннелем
    через балансировщик, метка и bootstrap тогда не нужны.
    file:// читается с диска без повторов.
    `cancel` — демон останавливается: новая попытка не начинается, пауза перед ней и
    ожидание сети (разрешение имени, соединение, CONNECT, TLS, ответ) прерываются —
    Cancelled. Такой итог ничего не говорит ни о подписке, ни о сервере.
    `strict_dns` — имя спрашивается только у шифрованных резолверов (encrypted), а адреса
    служебных сетей в ответе (is_bogon) считаются подменой; так разрешаются домены
    подписок. `fallback` — имя хоста → адреса, с которыми запрос уже удавался (кэш
    store.HostCache): по ним идёт соединение, если резолверы не ответили или ни один из
    их адресов не соединился. Сертификат TLS проверяется по имени хоста и тогда.
    С `strict_dns` действует и политика адреса назначения (п. 347, A-01): ни прямо, ни через
    перенаправление, ни через CONNECT запрос не уходит на служебный адрес. `allow_private` —
    исключение для самого `url` (тот же источник); перенаправление на другой его не наследует.
    `max_body` при необходимости снижает предел ответа до указанного числа байт.
    С `same_origin_http` переход по HTTP разрешён только в пределах исходного origin.
    При `follow_redirects=False` возвращается исходный HTTP-ответ с перенаправлением.
    """
    if max_body is not None and max_body < 0:
        raise ValueError("отрицательный предел размера ответа")
    if url.startswith("file://"):
        return _fetch_file(url, max_body)
    limit = MAX_BODY if max_body is None else min(max_body, MAX_BODY)
    dns = _Dns(bootstrap, strict_dns, fallback or {},
               trusted=_origin(url) if allow_private else None)
    attempts = max(0, retries) + 1
    last_error: Exception | None = None
    result: FetchResult | None = None
    for attempt in range(attempts):
        if cancel is not None and cancel.is_set():
            raise Cancelled
        try:
            result = _request_with_redirects(
                url, headers or {}, timeout, mark, dns, proxy, data, cancel, limit,
                same_origin_http=same_origin_http, follow_redirects=follow_redirects,
            )
        except ssl.SSLCertVerificationError as exc:
            if not dns.untried():
                # Повтор не поможет: сертификат не тот у всех адресов имени.
                raise FetchError(f"не удалось получить {masking.mask_url(url)}: {exc}") from exc
            # У этого адреса сертификат чужой (заглушка по дороге), а у имени есть ещё не
            # испробованные адреса: следующая попытка — на другой. Проверка не отключается.
            last_error = exc
            result = None
        except (
            FetchError,
            marknet.MarkUnavailable,
            ValueError,  # в т. ч. UnicodeError: URL или имя хоста не разобрать
        ) as exc:
            # Повтор не поможет: неверный URL, нет SO_MARK.
            raise FetchError(f"не удалось получить {masking.mask_url(url)}: {exc}") from exc
        except (OSError, http.client.HTTPException, ResolveError) as exc:
            last_error = exc
            result = None
        else:
            if result.status not in _RETRY_STATUSES:
                return result
        if attempt < attempts - 1:
            _pause(backoffs[min(attempt, len(backoffs) - 1)] if backoffs else 0.0, cancel)
    if result is not None:
        return result  # 429/5xx после всех повторов — код проверит вызывающий
    raise FetchError(f"не удалось получить {masking.mask_url(url)}: {last_error}") from last_error


def _pause(seconds: float, cancel: threading.Event | None) -> None:
    """Пауза перед повтором; остановка демона её прерывает (Cancelled)."""
    if cancel is None:
        _sleep(seconds)
    elif cancel.wait(seconds):
        raise Cancelled


def require_subscription_transport(url: str, *, allow_http: bool = False) -> None:
    """Отклоняет HTTP до разрешения имени и подключения, включая прокси."""
    try:
        scheme = urlsplit(url).scheme
    except ValueError as exc:
        raise FetchError("адрес подписки не разобрать") from exc
    if scheme == "http" and allow_http is not True:
        raise FetchError("для подписки требуется HTTPS либо явное разрешение HTTP")


def fetch_subscription(
    url: str,
    *,
    user_agent: str = "",
    headers: dict[str, str] | None = None,
    mark: int | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    bootstrap: Sequence[str] | None = None,
    proxy: tuple[str, int] | None = None,
    retries: int = 3,
    cancel: threading.Event | None = None,
    fallback: dict[str, list[str]] | None = None,
    allow_private: bool = False,
    allow_http: bool = False,
) -> FetchResult:
    """Подписка: таймаут 15 с, до 3 повторов. Ответ не 200 — ошибка, а не «пустая подписка».
    Имя хоста — только через шифрованные резолверы (strict_dns в fetch_url); fallback и
    cancel — см. fetch_url. HTTP требует разрешения для исходного адреса."""
    require_subscription_transport(url, allow_http=allow_http)
    merged = dict(headers or {})
    if user_agent:
        merged["User-Agent"] = user_agent
    result = fetch_url(
        url, headers=merged, mark=mark, timeout=timeout, bootstrap=bootstrap, proxy=proxy,
        retries=retries, cancel=cancel, strict_dns=True, fallback=fallback,
        allow_private=allow_private, same_origin_http=True,
    )
    if result.status != 200:
        raise FetchError(f"{masking.mask_url(url)}: HTTP {result.status}")
    return result


def parse_userinfo(header: str) -> dict[str, int]:
    """subscription-userinfo: upload=…; download=…; total=…; expire=…"""
    result: dict[str, int] = {}
    for part in header.split(";"):
        key, sep, value = part.partition("=")
        key = key.strip().lower()
        if sep and key in ("upload", "download", "total", "expire"):
            try:
                result[key] = int(float(value.strip()))
            except (ValueError, OverflowError):
                continue
    return result


# --- низкий уровень -----------------------------------------------------------


def _fetch_file(url: str, max_body: int | None = None) -> FetchResult:
    raw = url[len("file://") :]
    raw = raw.split("?", 1)[0].split("#", 1)[0]
    path = Path(unquote(raw))
    try:
        with path.open("rb") as source:
            body = source.read(-1 if max_body is None else max_body + 1)
    except OSError as exc:
        raise FetchError(f"не удалось прочитать {path}: {exc}") from exc
    if max_body is not None and len(body) > max_body:
        raise FetchError(f"ответ больше {max_body} байт")
    return FetchResult(status=200, headers={}, body=body, url=url)


@dataclass
class _Dns:
    """Как разрешать имя хоста при прямом запросе (fetch_url): резолверы, строгий режим
    (только шифрованные, без служебных адресов) и запасные адреса по именам."""

    bootstrap: Sequence[str] | None
    strict: bool = False
    fallback: dict[str, list[str]] = field(default_factory=dict)
    # Адреса имени, с которыми соединение было, а рукопожатие TLS или ответ не прошли: в
    # следующей попытке того же запроса они идут последними. ТСПУ душит отдельные адреса
    # хостинга (соединение есть, данные замирают), другой адрес того же имени может отвечать
    # (пятый аудит, D1). seen — все адреса, что были в выборе.
    failed: set[str] = field(default_factory=set)
    seen: set[str] = field(default_factory=set)
    # Политика адреса назначения для текущего запроса (check_target, disallowed_address).
    # trusted — источник, для которого её снял администратор (subscriptions.allow_private).
    guard: bool = False
    trusted: tuple[str, str, int | None] | None = None

    def untried(self) -> bool:
        """Есть адрес, на котором рукопожатие и ответ ещё не срывались."""
        return bool(self.seen - self.failed)


def _request_with_redirects(
    url: str,
    headers: dict[str, str],
    timeout: float,
    mark: int | None,
    dns: _Dns | Sequence[str] | None,
    proxy: tuple[str, int] | None = None,
    data: bytes | None = None,
    cancel: threading.Event | None = None,
    max_body: int = MAX_BODY,
    *,
    same_origin_http: bool = False,
    follow_redirects: bool = True,
) -> FetchResult:
    if not isinstance(dns, _Dns):
        dns = _Dns(dns)
    current = url
    sent = dict(headers)
    for _ in range(5):
        if dns.strict:  # и первый адрес, и каждое перенаправление
            dns.guard = _origin(current) != dns.trusted
            if dns.guard:
                check_target(current)
        result = _request_once(current, sent, timeout, mark, dns, proxy, data, cancel, max_body)
        # Тело за перенаправлением не отправляется: запрос с телом не повторяется по чужому
        # адресу.
        if follow_redirects and data is None and result.status in (301, 302, 303, 307, 308):
            location = result.headers.get("location", "")
            if not location:
                return result
            target = urljoin(current, location)
            sent = redirect_headers(current, target, sent)
            if (same_origin_http and urlsplit(target).scheme == "http"
                    and _origin(target) != _origin(url)):
                raise FetchError("перенаправление HTTP на другой источник подписки запрещено")
            current = target
            continue
        return result
    raise FetchError(f"слишком много перенаправлений: {masking.mask_url(url)}")


# Заголовки с учётными данными: на другой адрес (схема, хост или порт) они не уходят — как у
# curl и requests (четвёртый аудит 0.2.0, ASSUMPTIONS п. 253). Остальные заголовки подписки
# (X-Hwid, модель устройства) идут дальше: провайдеры перенаправляют на свои же зеркала.
CREDENTIAL_HEADERS = frozenset({"authorization", "proxy-authorization", "cookie"})


def _origin(url: str) -> tuple[str, str, int | None]:
    parts = urlsplit(url)
    default = 443 if parts.scheme == "https" else 80
    return parts.scheme, (parts.hostname or "").lower(), parts.port or default


def redirect_headers(current: str, target: str, headers: dict[str, str]) -> dict[str, str]:
    """Заголовки для запроса по перенаправлению current → target. С https на http — отказ:
    подписку (в ней ключи серверов) и заголовки увидел бы любой по дороге, в том числе ТСПУ."""
    if urlsplit(current).scheme == "https" and urlsplit(target).scheme != "https":
        raise FetchError(
            f"подписка перенаправила с https на {urlsplit(target).scheme or '(нет схемы)'}: "
            f"{masking.mask_url(target)} — без шифрования не запрашиваю"
        )
    if _origin(current) == _origin(target):
        return headers
    return {name: value for name, value in headers.items()
            if name.lower() not in CREDENTIAL_HEADERS}


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def _literal(host: str) -> str | None:
    """Адрес, если host записан числом в любом виде: обычном, «127.1», «0x7f.0.0.1»,
    «2130706433» — системный резолвер понимает их все. None — это имя."""
    host = host.rstrip(".")
    if _is_ip(host):
        return host
    try:
        return socket.inet_ntoa(socket.inet_aton(host))
    except (OSError, ValueError):
        return None


TARGET_REFUSED = "адрес назначения — служебная сеть: подписки с него не запрашиваются"


def check_target(url: str) -> None:
    """Можно ли запрашивать подписку с этого URL: схема, порт, адрес, записанный числом (п. 347,
    A-01). Адреса имени проверяются позже — каждый перед соединением (_connect, _tunnel_target)."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise FetchError(f"неподдерживаемая схема: {parts.scheme or '(нет)'}")
    if not parts.hostname:
        raise FetchError("в URL нет хоста")
    if parts.port == 0:
        raise FetchError("в URL нулевой порт")
    literal = _literal(parts.hostname)
    if literal is not None and disallowed_address(literal):
        raise FetchError(TARGET_REFUSED)


def _system_addresses(host: str, port: int) -> list[str]:
    """Адреса host от системного резолвера, без служебных: соединение идёт уже с адресом, и
    ответ DNS не может смениться между проверкой и соединением."""
    literal = _literal(host)
    if literal is not None:
        found = [literal]
    else:
        found = list(dict.fromkeys(
            str(info[4][0])
            for info in socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)))
    allowed = [address for address in found if not disallowed_address(address)]
    if not allowed:
        raise FetchError(TARGET_REFUSED)
    return allowed


def _tunnel_target(
    host: str, dns: _Dns, proxy: tuple[str, int] | AuthenticatedProxy,
    cancel: threading.Event | None,
) -> str:
    """Что назвать в CONNECT. Xray разрешил бы имя сам, и проверка здесь ничего бы не значила,
    а правило geoip:private ведёт такие адреса в сеть шлюза. Поэтому при политике в CONNECT идёт
    проверенный адрес, а имя остаётся для TLS и Host. Имя разрешают шифрованные резолверы через
    тот же туннель: путь через Xray не должен зависеть от прямого доступа к ним (п. 347)."""
    if not dns.guard:
        return host
    literal = _literal(host)
    if literal is not None:
        return literal  # проверен в check_target
    spare = [ip for ip in dns.fallback.get(host, []) if _is_ip(ip)]
    entries = encrypted(dns.bootstrap or ())
    addresses: list[str] = []
    try:
        if not entries:
            raise ResolveError(
                "нет шифрованных резолверов: в dns.resolvers нужен хотя бы один https:// или tls://")
        addresses = resolve_domain(host, entries, cancel=cancel, public_only=True, proxy=proxy)
    except ResolveError:
        if not spare:
            raise
    candidates = [ip for ip in dict.fromkeys([*addresses, *spare]) if not disallowed_address(ip)]
    if not candidates:
        raise FetchError(TARGET_REFUSED)
    dns.seen.update(candidates)
    candidates.sort(key=lambda address: address in dns.failed)
    return candidates[0]


def _connect(
    host: str, port: int, timeout: float, mark: int | None, dns: _Dns | Sequence[str] | None,
    cancel: threading.Event | None = None,
) -> tuple[socket.socket, bool]:
    """Соединение с host:port; второе значение — адрес взят из запасных (dns.fallback)."""
    if not isinstance(dns, _Dns):
        dns = _Dns(dns)

    def connect(sock: socket.socket, address: tuple[str, int]) -> None:
        wait_connect(sock, address, timeout, cancel)

    if not dns.guard and (not dns.bootstrap or _is_ip(host)):
        sock = marknet.connect_marked(host, port, timeout=timeout, mark=mark, connect=connect)
        return sock, False
    last_error: OSError | None = None
    # None preserves the unmarked compatibility path. An empty configured
    # resolver list still follows the strict DNS policy.
    if dns.guard and (dns.bootstrap is None or _literal(host) is not None):
        for address in _system_addresses(host, port):
            try:
                sock = marknet.connect_marked(
                    address, port, timeout=timeout, mark=mark, connect=connect
                )
            except OSError as exc:
                last_error = exc
                continue
            return sock, False
        raise last_error or OSError(f"нет адресов для {host}")
    spare = [ip for ip in dns.fallback.get(host, []) if _is_ip(ip)]
    entries = encrypted(dns.bootstrap or ()) if dns.strict else list(dns.bootstrap or ())
    try:
        if not entries:
            raise ResolveError(
                "нет шифрованных резолверов: в dns.resolvers нужен хотя бы один https:// или tls://")
        addresses = resolve_domain(
            host, entries, mark=mark, cancel=cancel, public_only=dns.guard,
        )
    except ResolveError:
        if not spare:
            raise
        addresses = []
    candidates = list(dict.fromkeys([*addresses, *spare]))
    if dns.guard:
        candidates = [address for address in candidates if not disallowed_address(address)]
        if not candidates:
            raise FetchError(TARGET_REFUSED)
    dns.seen.update(candidates)
    candidates.sort(key=lambda address: address in dns.failed)  # сорвавшиеся — последними
    for address in candidates:
        try:
            sock = marknet.connect_marked(
                address, port, timeout=timeout, mark=mark, connect=connect
            )
        except OSError as exc:
            last_error = exc
            continue
        return sock, address not in addresses
    raise last_error or OSError(f"нет адресов для {host}")


DIRECT_CHECK_TIMEOUT = 5.0


def check_direct(
    host: str,
    port: int = 443,
    *,
    bootstrap: Sequence[str],
    mark: int | None,
    timeout: float = DIRECT_CHECK_TIMEOUT,
    cancel: threading.Event | None = None,
) -> str:
    """Прямой путь к серверу подписки, которая пришла через Xray: имя — только у шифрованных
    резолверов без служебных адресов (как у прямого запроса подписки), соединение с меткой
    мимо перехвата и рукопожатие TLS с проверкой сертификата по имени. Запроса HTTP нет:
    адрес подписки с её ключом напрямую не уходит, провайдер видит только имя сервера в
    рукопожатии — как и при прямом запросе, когда Xray не отвечает. Возвращает адрес, с
    которым рукопожатие прошло (для store.HostCache).

    ResolveError, OSError (в т. ч. ssl.SSLError: чужой сертификат) — путь не проверен;
    Cancelled — демон останавливается."""
    sock, _spare = _connect(
        host, port, timeout, mark, _Dns(bootstrap, strict=True, guard=True), cancel)
    try:
        address = str(sock.getpeername()[0])
        context = default_tls_context()
        sock = context.wrap_socket(sock, server_hostname=host, do_handshake_on_connect=False)
        wait_io(sock, sock.do_handshake, timeout, cancel)
    finally:
        with contextlib.suppress(OSError):
            sock.close()
    return address


@dataclass(frozen=True)
class AuthenticatedProxy:
    address: tuple[str, int]
    user: str
    password: str = field(repr=False)


def open_tunnel(
    proxy: tuple[str, int] | AuthenticatedProxy,
    host: str,
    port: int,
    *,
    timeout: float,
    user: str = "",
    password: str = "",
    cancel: threading.Event | None = None,
    deadline: float | None = None,
) -> socket.socket:
    """CONNECT-туннель через http-inbound Xray к host:port.

    Ответ прокси читается ровно до пустой строки: следом идут данные туннеля
    (TLS-рукопожатие), и ни один лишний байт забрать или оставить нельзя.
    cancel — прервать ожидание ответа (Cancelled), см. wait_io. deadline (time.monotonic) —
    общий срок: ответ по байту не растягивает ожидание сверх него (C03 кросс-аудита 4cc96b9).
    """

    def left() -> float:
        if deadline is None:
            return timeout
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("общий срок пробы исчерпан")
        return min(timeout, remaining)

    try:
        host = host if ":" in host else host.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ProxyError(f"недопустимое имя хоста: {host}") from exc
    if isinstance(proxy, AuthenticatedProxy):
        user, password = proxy.user, proxy.password
        proxy = proxy.address
    sock = socket.create_connection(proxy, timeout=left())
    try:
        target = f"[{host}]:{port}" if ":" in host else f"{host}:{port}"
        lines = [f"CONNECT {target} HTTP/1.1", f"Host: {target}"]
        if user:
            token = base64.b64encode(f"{user}:{password}".encode()).decode("ascii")
            lines.append(f"Proxy-Authorization: Basic {token}")
        sock.settimeout(left())
        sock.sendall((CRLF.join(lines) + CRLF * 2).encode("ascii"))
        head = bytearray()
        while not head.endswith(HEAD_END):
            chunk = wait_io(sock, lambda: sock.recv(1), left(), cancel)
            if not chunk:
                raise ProxyError("прокси закрыл соединение, не ответив на CONNECT")
            head.extend(chunk)
            if len(head) > 16384:
                raise ProxyError("слишком длинный ответ прокси на CONNECT")
        status_line = bytes(head).split(CRLF.encode("ascii"), 1)[0].decode("latin-1")
        fields = status_line.split()
        if len(fields) < 2 or not fields[0].startswith("HTTP/1.") or not fields[1].isdigit():
            raise ProxyError("прокси ответил на CONNECT не по HTTP")
        if not fields[1].startswith("2"):
            raise ProxyError(f"CONNECT отклонён: {status_line}", status=int(fields[1]))
    except TimeoutError as exc:
        sock.close()
        raise ProxyConnectTimeout(*exc.args) from exc
    except BaseException:
        sock.close()
        raise
    return sock


def _request_once(
    url: str,
    headers: dict[str, str],
    timeout: float,
    mark: int | None,
    dns: _Dns | Sequence[str] | None = None,
    proxy: tuple[str, int] | AuthenticatedProxy | None = None,
    data: bytes | None = None,
    cancel: threading.Event | None = None,
    max_body: int = MAX_BODY,
) -> FetchResult:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise FetchError(f"неподдерживаемая схема: {parts.scheme or '(нет)'}")
    host = parts.hostname
    if not host:
        raise FetchError("в URL нет хоста")
    default_port = 443 if parts.scheme == "https" else 80
    port = parts.port or default_port
    if cancel is not None and cancel.is_set():
        raise Cancelled
    address, from_fallback, tunnelled = "", False, ""
    if proxy is not None:
        target = _tunnel_target(host, dns, proxy, cancel) if isinstance(dns, _Dns) else host
        tunnelled = target if target != host else ""
        sock = open_tunnel(proxy, target, port, timeout=timeout, cancel=cancel)
    else:
        sock, from_fallback = _connect(host, port, timeout, mark, dns, cancel)
        # Адрес соединения — для кэша адресов подписок (store.HostCache); подставной сокет
        # тестов getpeername может не знать — тогда адреса нет, и кэш не пишется.
        with contextlib.suppress(OSError, AttributeError):
            address = str(sock.getpeername()[0])
    try:
        if parts.scheme == "https":
            context = default_tls_context()
            sock = context.wrap_socket(sock, server_hostname=host, do_handshake_on_connect=False)
            wait_io(sock, sock.do_handshake, timeout, cancel)
        conn = http.client.HTTPConnection(host, port, timeout=timeout)
        conn.sock = _WaitingSocket(sock, timeout, cancel)
        path = parts.path or "/"
        if parts.query:
            path = f"{path}?{parts.query}"
        host_header = f"[{host}]" if ":" in host else host
        if port != default_port:
            host_header = f"{host_header}:{port}"
        request_headers = {
            "Host": host_header,
            "User-Agent": DEFAULT_UA,
            "Accept": "*/*",
            "Connection": "close",
            **headers,
        }
        if data is None:
            conn.request("GET", path, headers=request_headers)
        else:
            conn.request("POST", path, body=data, headers=request_headers)
        response = conn.getresponse()
        body = _read_response_body(response, max_body + 1)
        if len(body) > max_body:
            raise FetchError(f"ответ больше {max_body} байт")
        return FetchResult(
            status=response.status,
            headers={k.lower(): v for k, v in response.getheaders()},
            body=body,
            url=url,
            host=host if address and not _is_ip(host) else "",
            address=address,
            from_fallback=from_fallback,
            tunnel_address=tunnelled if parts.scheme == "https" else "",
        )
    except (OSError, http.client.HTTPException):
        if (address or tunnelled) and isinstance(dns, _Dns):
            dns.failed.add(address or tunnelled)  # соединение было, а рукопожатие или ответ — нет
        raise
    finally:
        with contextlib.suppress(OSError):
            sock.close()


def _read_response_body(response: http.client.HTTPResponse, limit: int) -> bytes:
    if not response.chunked:
        return response.read(limit)
    # HTTPResponse.read собирает все фрагменты перед склейкой. Для большого ответа
    # читаем частями и сразу освобождаем отдельные фрагменты.
    with io.BytesIO() as body:
        while body.tell() < limit:
            part = response.read(min(64 * 1024, limit - body.tell()))
            if not part:
                break
            body.write(part)
        return body.getvalue()


class _WaitingSocket:
    """Сокет для http.client: ответ читается через wait_io, и остановка демона (cancel)
    прерывает ожидание заголовков и тела."""

    def __init__(self, sock: socket.socket, timeout: float, cancel: threading.Event | None):
        self._sock = sock
        self._timeout = timeout
        self._cancel = cancel

    def sendall(self, data) -> None:
        self._sock.settimeout(self._timeout)
        self._sock.sendall(data)

    def makefile(self, *_args, **_kwargs) -> io.BufferedReader:
        return io.BufferedReader(_WaitingReader(self._sock, self._timeout, self._cancel))

    def close(self) -> None:
        """Ничего не делает: http.client закрывает соединение, ещё не прочитав тело
        (Connection: close), а сокет закрывает _request_once, когда ответ прочитан."""


class _WaitingReader(io.RawIOBase):
    def __init__(self, sock: socket.socket, timeout: float, cancel: threading.Event | None):
        super().__init__()
        self._sock = sock
        self._timeout = timeout
        self._cancel = cancel

    def readable(self) -> bool:
        return True

    def readinto(self, buffer) -> int:
        sock = self._sock
        return wait_io(sock, lambda: sock.recv_into(buffer), self._timeout, self._cancel)


# --- DNS: wire-формат, DoH и обычный UDP --------------------------------------


def _dns_query(name: str, qtype: int = 1) -> bytes:
    qid = secrets.randbits(16)
    header = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    try:
        ascii_name = name.rstrip(".").encode("idna")
    except UnicodeError as exc:
        raise ResolveError(f"недопустимое имя: {name}") from exc
    labels = ascii_name.split(b".")
    if len(ascii_name) > 253 or any(not label or len(label) > 63 for label in labels):
        raise ResolveError(f"недопустимое имя: {name}")
    qname = b"".join(bytes([len(label)]) + label for label in labels) + b"\x00"
    return header + qname + struct.pack(">HH", qtype, 1)


def _read_name(payload: bytes, offset: int) -> tuple[tuple[bytes, ...], int]:
    end: int | None = None
    jumps = 0
    labels = []
    size = 1
    while True:
        if offset >= len(payload):
            raise ResolveError("битый DNS-ответ: обрезано имя")
        length = payload[offset]
        if length & 0xC0 == 0xC0:
            if offset + 1 >= len(payload):
                raise ResolveError("битый DNS-ответ: обрезан указатель")
            if end is None:
                end = offset + 2
            pointer = ((length & 0x3F) << 8) | payload[offset + 1]
            if not 12 <= pointer < offset:
                raise ResolveError("битый DNS-ответ: неверный указатель")
            offset = pointer
            jumps += 1
            if jumps > 32:
                raise ResolveError("битый DNS-ответ: зацикленное имя")
            continue
        offset += 1
        if length == 0:
            return tuple(labels), end if end is not None else offset
        size += length + 1
        if length > 63 or size > 255 or offset + length > len(payload):
            raise ResolveError("битый DNS-ответ: неверная длина имени")
        labels.append(payload[offset:offset + length].lower())
        offset += length


def _skip_name(payload: bytes, offset: int) -> int:
    return _read_name(payload, offset)[1]


def _matches_query(payload: bytes, query: bytes) -> bool:
    # Вопрос один, перед ним нет имён для сжатия. Сверяем до разбора RCODE, в том числе
    # для NXDOMAIN, иначе чужой отрицательный ответ отправит сервер в карантин.
    return (len(payload) >= len(query) and payload[:2] == query[:2]
            and payload[2] & 0xF8 == 0x80 and payload[4:6] == b"\x00\x01"
            and payload[12:len(query)].lower() == query[12:].lower())


def _parse_a_answers(payload: bytes) -> list[str]:
    """Адреса IPv4 из ответа. Пустой список — имя есть, но A-записей у него нет."""
    if len(payload) < 12:
        raise ResolveError("битый DNS-ответ: короче заголовка")
    if payload[2] & 0xFA != 0x80:
        raise ResolveError("битый DNS-ответ: неподходящие флаги или обрезанный ответ")
    rcode = payload[3] & 0x0F
    if rcode not in (0, 3):
        # SERVFAIL, REFUSED и прочее — сбой резолвера, а не сведения о домене.
        raise ResolveError(f"резолвер ответил ошибкой (RCODE {rcode})")
    qdcount, ancount, nscount, arcount = struct.unpack(">HHHH", payload[4:12])
    if qdcount != 1:
        raise ResolveError("битый DNS-ответ: ожидался один вопрос")
    name, offset = _read_name(payload, 12)
    offset += 4
    aliases = {}
    addresses = {}
    for index in range(ancount + nscount + arcount):
        owner, offset = _read_name(payload, offset)
        if offset + 10 > len(payload):
            raise ResolveError("битый DNS-ответ: обрезана запись")
        rtype, rclass, _ttl, rdlength = struct.unpack(">HHIH", payload[offset : offset + 10])
        offset += 10
        start = offset
        offset += rdlength
        if offset > len(payload):
            raise ResolveError("битый DNS-ответ: обрезаны данные")
        if index >= ancount:
            continue
        if rclass != 1:
            raise ResolveError("битый DNS-ответ: неверный класс ответа")
        if rtype == 1:
            if rdlength != 4:
                raise ResolveError("битый DNS-ответ: неверная длина A")
            addresses.setdefault(owner, []).append(socket.inet_ntoa(payload[start:offset]))
        elif rtype == 5:
            target, end = _read_name(payload, start)
            if end != offset or aliases.setdefault(owner, target) != target:
                raise ResolveError("битый DNS-ответ: неверный CNAME")
    if offset != len(payload):
        raise ResolveError("битый DNS-ответ: длина не совпадает с заголовком")
    seen = set()
    while name in aliases:
        if name in seen or name in addresses:
            raise ResolveError("битый DNS-ответ: противоречивый CNAME")
        seen.add(name)
        name = aliases[name]
    if addresses and (name not in addresses or rcode == 3):
        raise ResolveError("битый DNS-ответ: A не соответствует вопросу или RCODE")
    if rcode == 3:
        raise NoSuchDomain("такого имени нет (NXDOMAIN)")
    return addresses.get(name, [])


def doh_query(
    bootstrap_url: str, name: str, *, timeout: float = 8.0, mark: int | None = None,
    cancel: threading.Event | None = None,
    proxy: tuple[str, int] | AuthenticatedProxy | None = None,
) -> list[str]:
    parts = urlsplit(bootstrap_url)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None:
        raise ResolveError("для DoH нужен HTTPS без учётных данных")
    path = parts.path or "/dns-query"
    wire = _dns_query(name)
    encoded = base64.urlsafe_b64encode(wire).rstrip(b"=").decode("ascii")
    url = f"{parts.scheme}://{parts.netloc}{path}?dns={encoded}"
    headers = {"Accept": "application/dns-message"}
    if isinstance(proxy, AuthenticatedProxy):
        # Проба закреплена за одним TLS-резолвером и служебным входом VPN.
        result = _request_once(url, headers, timeout, None, proxy=proxy, cancel=cancel,
                               max_body=65535)
    else:
        result = fetch_url(url, headers=headers, timeout=timeout, mark=mark,
                           retries=0, cancel=cancel, proxy=proxy, max_body=65535,
                           follow_redirects=False)
    if result.status != 200:
        raise ResolveError(f"DoH: HTTP {result.status}")
    if not _matches_query(result.body, wire):
        raise ResolveError("ответ DoH на чужой запрос")
    media_type = result.headers.get("content-type", "").partition(";")[0].strip().lower()
    if media_type != "application/dns-message":
        raise ResolveError("неверный тип ответа DoH")
    return _parse_a_answers(result.body)


def plain_dns(
    server: str, name: str, *, timeout: float = 5.0, mark: int | None = None, port: int = 53,
    cancel: threading.Event | None = None,
) -> list[str]:
    wire = _dns_query(name)
    sock = marknet.marked_udp(mark)
    try:
        deadline = time.monotonic() + timeout
        sock.sendto(wire, (server, port))
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("нет ответа DNS")
            data, peer = wait_io(sock, lambda: sock.recvfrom(4096), remaining, cancel)
            # Чужие и подложенные датаграммы пропускаем: сверяем отправителя и ID запроса.
            if peer == (server, port) and _matches_query(data, wire):
                return _parse_a_answers(data)
    finally:
        sock.close()


def _read_exact(
    sock: socket.socket, size: int, timeout: float, cancel: threading.Event | None
) -> bytes:
    data = b""
    while len(data) < size:
        want = size - len(data)
        chunk = wait_io(sock, lambda want=want: sock.recv(want), timeout, cancel)
        if not chunk:
            raise ResolveError("резолвер закрыл соединение, не ответив")
        data += chunk
    return data


def dot_query(
    server: str, name: str, *, port: int = DOT_PORT, timeout: float = 8.0,
    mark: int | None = None, cancel: threading.Event | None = None,
    proxy: tuple[str, int] | AuthenticatedProxy | None = None,
) -> list[str]:
    """DNS-over-TLS (RFC 7858): запрос DNS с двухбайтовой длиной в соединении TLS к адресу
    резолвера. Сертификат проверяется по самому IP — так у Яндекса, Quad9, AdGuard,
    Cloudflare и Google (проверено 26.10.2026); чужой сертификат — ssl.SSLError."""

    def connect(sock: socket.socket, address: tuple[str, int]) -> None:
        wait_connect(sock, address, timeout, cancel)

    wire = _dns_query(name)
    raw = (open_tunnel(proxy, server, port, timeout=timeout, cancel=cancel) if proxy is not None
           else marknet.connect_marked(server, port, timeout=timeout, mark=mark, connect=connect))
    try:
        context = default_tls_context()
        sock = context.wrap_socket(raw, server_hostname=server, do_handshake_on_connect=False)
    except BaseException:
        raw.close()
        raise
    try:
        wait_io(sock, sock.do_handshake, timeout, cancel)
        sock.settimeout(timeout)
        sock.sendall(struct.pack(">H", len(wire)) + wire)
        (length,) = struct.unpack(">H", _read_exact(sock, 2, timeout, cancel))
        payload = _read_exact(sock, length, timeout, cancel)
    finally:
        with contextlib.suppress(OSError):
            sock.close()
    if not _matches_query(payload, wire):
        raise ResolveError("ответ DoT на чужой запрос")
    return _parse_a_answers(payload)


def _host_port(text: str, default: int) -> tuple[str, int]:
    """«адрес» или «адрес:порт» → (адрес, порт)."""
    server, sep, port = text.rpartition(":")
    if sep and port.isdigit():
        return server, int(port)
    return text, default


def resolve_domain(
    name: str, bootstrap: list[str], *, mark: int | None = None,
    cancel: threading.Event | None = None, public_only: bool = False,
    proxy: tuple[str, int] | AuthenticatedProxy | None = None,
) -> list[str]:
    """Разрешение домена через bootstrap-резолверы (DoH и DoT по IP, обычный UDP).

    Адреса возвращаются отсортированными: DNS-ротация не должна менять
    dns.hosts (и тем самым конфиг) от запуска к запуску.

    public_only — адреса служебных сетей (is_bogon) отбрасываются: ответ из одних таких —
    подмена, резолвер считается отказавшим, и спрашивается следующий.

    NoSuchDomain — нет адресов и получен NXDOMAIN либо пустой ответ. При наличии DoH/DoT
    учитываем только их отрицательные ответы. Прочие сбои — ResolveError. cancel — см. fetch_url.
    proxy — шифрованные резолверы спрашиваются через CONNECT-туннель; о прямой доступности
    резолвера такой ответ не говорит, поэтому память RESOLVER_PAUSE он не меняет.
    """
    errors: list[str] = []
    absent = ""
    via = {"proxy": proxy} if proxy is not None else {}
    went_down = resolver_failed if proxy is None else (lambda _entry: None)
    answered = resolver_answered if proxy is None else (lambda _entry: None)
    entries = encrypted(bootstrap) if proxy is not None else bootstrap
    has_tls = bool(encrypted(entries))
    for entry in resolver_order(entries):
        if cancel is not None and cancel.is_set():
            raise Cancelled
        try:
            if entry.startswith("https://"):
                ips = doh_query(entry, name, mark=mark, cancel=cancel, **via)
            elif entry.startswith("tls://"):
                server, port = _host_port(entry[len("tls://") :].rstrip("/"), DOT_PORT)
                ips = dot_query(server, name, port=port, mark=mark, cancel=cancel, **via)
            elif entry.startswith("udp://"):
                server, port = _host_port(entry[len("udp://") :], 53)
                ips = plain_dns(server, name, mark=mark, port=port, cancel=cancel)
            else:
                errors.append(f"неизвестный bootstrap: {entry}")
                continue
            if public_only and ips:
                public = [ip for ip in ips if not is_bogon(ip)]
                if not public:
                    went_down(entry)
                    errors.append(
                        f"{masking.mask_url(entry)}: подменённый ответ ({', '.join(ips[:3])})"
                    )
                    continue
                ips = public
            answered(entry)
            if ips:
                return sorted(set(ips), key=ipaddress.ip_address)
            if not has_tls or entry.startswith(ENCRYPTED_SCHEMES):
                absent = absent or "у имени нет адреса IPv4"
            errors.append(f"{masking.mask_url(entry)}: пустой ответ")
        except NoSuchDomain as exc:
            answered(entry)  # ответил — определённо, а не сбой
            # Если зашифрованные резолверы молчат, один UDP-ответ не подтверждает
            # отсутствие имени. ResolveError позволяет движку проверить имя через VPN.
            if not has_tls or entry.startswith(ENCRYPTED_SCHEMES):
                absent = str(exc)
            errors.append(f"{masking.mask_url(entry)}: {exc}")
        except Cancelled:
            raise
        except Exception as exc:
            went_down(entry)
            errors.append(f"{masking.mask_url(entry)}: {exc}")
    if absent:
        raise NoSuchDomain(f"домен {name} не разрешается: {absent}")
    raise ResolveError(f"не удалось разрешить {name}: {'; '.join(errors[:3])}")
