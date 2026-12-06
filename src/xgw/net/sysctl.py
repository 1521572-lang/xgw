"""sysctl шлюза (раздел 6.2): форвардинг IPv4 включён, IPv6 — выключен.

Форвардинг нужен только для устройств в обход VPN, ICMP и режима «перехват
снят»: трафик через TPROXY доставляется локально. Значения меняются записью в
/proc/sys; постоянный файл /etc/sysctl.d/90-xgw.conf ставит `xgw install`.

Там же — disable_ipv6 карты WAN, когда IPv6 на ней нельзя выключить профилем
NetworkManager (профиль описан в netplan, см. nm.netplan_defined). Имя карты может
содержать точку (VLAN), поэтому такой ключ записан через «/» — sysctl.d это понимает.

Лимиты буферов QUIC повышаются при запуске xgw-net после системного sysctl.d.
Журнал в /run позволяет вернуть значения в пределах текущей загрузки.
"""

from __future__ import annotations

import contextlib
import json
import re
from pathlib import Path

from ..paths import Paths, atomic_write_json, atomic_write_text

PROC_SYS = Path("/proc/sys")
CONNTRACK_ACCT = "net/netfilter/nf_conntrack_acct"
IP_FORWARD = "net/ipv4/ip_forward"
# Алгоритм управления перегрузкой TCP (network.tcp_bbr): ставит и возвращает перехват
# (capture.Capture._congestion) — как форвардинг, по записи в /proc/sys.
TCP_CONGESTION = "net/ipv4/tcp_congestion_control"
QUIC_BUFFERS = ("net/core/rmem_max", "net/core/wmem_max")
QUIC_BUFFER_MIN = 8 * 1024 * 1024
# Проверка источника с учётом метки пакета. XGW её не ставит (её ставит, например,
# tailscaled): перехват LAN работает при любом значении (iprule.py, маршрут throw), а
# проверка пути LAN называет её в причине сбоя.
SRC_VALID_MARK = "net/ipv4/conf/all/src_valid_mark"
# Обратная проверка пути — мягкая (2, как по умолчанию в Ubuntu), и в conf.all, и в
# conf.default: ядро берёт наибольшее из conf.all и значения интерфейса, а мосты Docker
# (br-*), создаваемые позже, получают значение conf.default. Строгая (1) на мосту при
# src_valid_mark = 1 (его ставит tailscaled) отбрасывает пакеты контейнеров: обратный маршрут
# с меткой контейнеров ведёт в TUN, а не в мост (п. 1.3 рекомендаций к аудиту 0.1.18).
# src_valid_mark XGW не ставит: перехват LAN работает при любом его значении (маршрут throw,
# iprule.py), а значение 1 само было причиной отказа LAN в issue #1.
RP_FILTER = {"net.ipv4.conf.all.rp_filter": "2", "net.ipv4.conf.default.rp_filter": "2"}
SETTINGS = {"net.ipv4.ip_forward": "1", "net.ipv6.conf.all.forwarding": "0", **RP_FILTER}
_WAN_IPV6 = re.compile(r"net/ipv6/conf/[A-Za-z0-9_.@-]{1,15}/disable_ipv6")


def wan_ipv6_key(device: str) -> str:
    return f"net/ipv6/conf/{device}/disable_ipv6"


def wanted(*, forwarding: bool, wan_ipv6_off: str = "") -> dict[str, str]:
    """Ключи 90-xgw.conf: форвардинг — когда есть сеть LAN; disable_ipv6 — для карты
    WAN, если IPv6 на ней выключается здесь, а не в профиле NetworkManager."""
    settings = dict(SETTINGS) if forwarding else {}
    if wan_ipv6_off:
        settings[wan_ipv6_key(wan_ipv6_off)] = "1"
    return settings


def _ours(name: str) -> bool:
    """Ключ, который XGW ставит сам: только такие возвращаются по журналу."""
    return name in SETTINGS or bool(_WAN_IPV6.fullmatch(name))


def _path(name: str) -> str:
    return name if "/" in name else name.replace(".", "/")


def file_text(settings: dict[str, str] | None = None) -> str:
    """Содержимое /etc/sysctl.d/90-xgw.conf."""
    settings = SETTINGS if settings is None else settings
    lines = ["# Создано XGW: форвардинг для устройств в обход VPN и ICMP; IPv6 на WAN;",
             "# мягкая обратная проверка пути (rp_filter = 2, как по умолчанию в Ubuntu)."]
    lines.extend(f"{key} = {value}" for key, value in settings.items())
    return "\n".join(lines) + "\n"


def read(key: str, root: Path = PROC_SYS) -> str | None:
    try:
        return (root / key).read_text(encoding="ascii").strip()
    except OSError:
        return None


def conntrack_accounting(root: Path = PROC_SYS) -> bool:
    return read(CONNTRACK_ACCT, root) == "1"


def write(key: str, value: str, root: Path = PROC_SYS) -> None:
    (root / key).write_text(f"{value}\n", encoding="ascii")


def quic_buffer_size(key: str, root: Path = PROC_SYS) -> int | None:
    try:
        value = read(key, root)
    except UnicodeError:
        return None
    return int(value) if value and re.fullmatch(r"[0-9]{1,10}", value) else None


def _save_quic_buffers(journal: Path, before: dict[str, int]) -> None:
    if before:
        atomic_write_json(journal, before, mode=0o600)
    else:
        journal.unlink(missing_ok=True)


def quic_buffers(root: Path, journal: Path, *, enabled: bool) -> None:
    """Сохраняет исходные лимиты до записи. Журнал в /run относится к текущей загрузке."""
    try:
        before = json.loads(journal.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if not enabled:
            return
        before = {}
    except (UnicodeError, ValueError) as exc:
        raise OSError("журнал буферов QUIC не читается") from exc
    if not isinstance(before, dict) or any(
        key not in QUIC_BUFFERS or type(value) is not int or not 0 <= value < QUIC_BUFFER_MIN
        for key, value in before.items()
    ):
        raise OSError("недопустимые значения в журнале буферов QUIC")

    errors = []
    for key in QUIC_BUFFERS:
        current = quic_buffer_size(key, root)
        try:
            if enabled and current is not None and current < QUIC_BUFFER_MIN:
                if before.get(key) != current:
                    updated = {**before, key: current}
                    _save_quic_buffers(journal, updated)
                    before = updated
                if quic_buffer_size(key, root) == current:
                    try:
                        write(key, str(QUIC_BUFFER_MIN), root)
                    except OSError:
                        if quic_buffer_size(key, root) == current:
                            updated = {name: value for name, value in before.items() if name != key}
                            _save_quic_buffers(journal, updated)
                            before = updated
                        raise
                    continue
            elif enabled and current == QUIC_BUFFER_MIN:
                continue
            if key not in before:
                continue
            if current is None:
                raise OSError("текущий лимит не прочитан")
            if current == QUIC_BUFFER_MIN:
                write(key, str(before[key]), root)
            updated = {name: value for name, value in before.items() if name != key}
            _save_quic_buffers(journal, updated)
            before = updated
        except OSError as exc:
            errors.append(f"{key}: {exc}")
    if errors:
        raise OSError(", ".join(errors))


def ipv6_usable(root: Path = PROC_SYS) -> bool:
    """IPv6 в ядре работает: при ipv6.disable=1 нет каталога net/ipv6, а при
    disable_ipv6=1 нет ::1 на lo — Xray не открыл бы на нём TPROXY-inbound."""
    if not (root / "net" / "ipv6").is_dir():
        return False
    return all(
        read(f"net/ipv6/conf/{where}/disable_ipv6", root) != "1" for where in ("all", "lo")
    )


def install(
    paths: Paths, root: Path = PROC_SYS, settings: dict[str, str] | None = None,
    *, preserve_wan: bool = False,
) -> dict[str, str]:
    """Ставит 90-xgw.conf (settings — по умолчанию SETTINGS) и применяет значения.
    Возвращает прежние — для журнала. preserve_wan сохраняет старые boot-ключи WAN
    в файле, но не записывает WAN в /proc, даже если ключ передан в settings."""
    settings = SETTINGS if settings is None else settings
    if preserve_wan:
        settings = {name: value for name, value in settings.items()
                    if not _WAN_IPV6.fullmatch(name)}
    persisted = dict(settings)
    if preserve_wan:
        # Старый netplan-WAN мог быть выключен этим файлом. Сохраняем boot-настройку,
        # не применяя её заново к /proc и не возвращая старое значение незаметно.
        try:
            old = paths.sysctl_file.read_text(encoding="utf-8")
        except FileNotFoundError:
            old = ""
        for line in old.splitlines():
            name, sep, value = line.partition("=")
            if sep and _WAN_IPV6.fullmatch(name.strip()) and value.strip() in ("0", "1"):
                persisted[name.strip()] = value.strip()
    previous: dict[str, str] = {}
    for name in settings:
        value = read(_path(name), root)
        if value is not None:
            previous[name] = value
    if persisted:
        atomic_write_text(paths.sysctl_file, file_text(persisted), mode=0o644)
    else:
        paths.sysctl_file.unlink(missing_ok=True)
    for name, value in settings.items():
        # Ключа может не быть: IPv6 выключен в ядре целиком.
        with contextlib.suppress(OSError):
            write(_path(name), value, root)
    return previous


def put_back(previous: dict[str, str], names, root: Path = PROC_SYS) -> None:
    """Возвращает прежние значения перечисленных ключей (файл не трогает)."""
    for name in names:
        if _ours(name) and name in previous:
            with contextlib.suppress(OSError):  # карты уже нет — возвращать некуда
                write(_path(name), previous[name], root)


def restore(previous: dict[str, str], paths: Paths, root: Path = PROC_SYS) -> None:
    """Убирает 90-xgw.conf и возвращает значения, которые были до установки."""
    paths.sysctl_file.unlink(missing_ok=True)
    put_back(previous, list(previous), root)
