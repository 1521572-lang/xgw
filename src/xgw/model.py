"""Модель сервера из подписки: отпечаток, страна, исходный outbound.

Отпечаток — первые 8 hex SHA-256 от протокола, адреса, порта, credential
(id или пароля) и транспорта; по нему схлопываются дубли.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from collections.abc import Collection
from dataclasses import dataclass, field

from .parsers.common import RawServer, SingboxSpec

_COUNTRIES = set(
    """
    AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ
    BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM
    DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS
    GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN
    KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ
    MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM
    PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV
    SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI
    VN VU WF WS YE YT ZA ZM ZW
    """.split()
)

_FLAG_BASE = 0x1F1E6
_TOKEN_RE = re.compile(r"\b[A-Z]{2}\b")


# Numbers attached to a label are common. Only adjacent letters extend the word.
_LIST = r"спис(?:ки|ков|кам|ками|ках|ок|ка|ку|ком|ке)"
_MOBILE = r"(?:моб(?:ильн(?:ый|ого|ые|ых|ом|ая|ой|ую|ым))?|сотов(?:ый|ого|ых|ые))"
_MOBILE_NET = rf"{_MOBILE} ?(?:интернет[ае]?|сеть|сети|сетей|инет[а]?)"
_NETWORK = rf"(?:{_MOBILE_NET}|mobile (?:internet|data|network)|lte|[345]g)"
_WHITE_LIST = re.compile(
    rf"(?<![^\W\d_])(?:бел(?:ые|ых|ым|ыми|ый|ого|ому|ом)? ?{_LIST}"
    rf"|(?:white|allow) ?lists?|{_MOBILE} ?{_LIST}"
    rf"|(?:{_LIST}|бс|wl) (?:(?:для|под) )?{_NETWORK}|{_NETWORK} (?:{_LIST}|бс|wl|lists?)"
    rf"|{_LIST} (?:для |под )?{_MOBILE} (?:оператор(?:а|ов)?|связи|трафика)"
    rf"|{_LIST} (?:для |под )?мобил(?:ы|ьных|ку|ок|ки)|mobile lists?"
    rf"|{_MOBILE_NET}|mobile (?:internet|data) lists?"
    r"|обход бс)(?![^\W\d_])"
)
_CYRILLIC_LOOKALIKES = str.maketrans("acekox", "асекох")


def blocked_server_name(name: object) -> bool:
    """Provider labels, including inflections and decorative separators. No price heuristic."""
    if not isinstance(name, str) or not name:
        return False
    folded = unicodedata.normalize("NFKC", name).casefold()
    folded = "".join(c for c in folded if unicodedata.category(c) not in ("Cf", "Mn", "Me"))
    words = re.sub(r"[\W_]+", " ", folded)
    return bool(_WHITE_LIST.search(words)
                or _WHITE_LIST.search(words.translate(_CYRILLIC_LOOKALIKES)))


def subscription_responding(row: dict, now: object, updated: object, *,
                            scan_minutes: int = 60) -> bool:
    """A current positive observation, independent of inclusion in the configuration."""
    if row.get("responding", True) is not True:
        return False
    if (type(now) not in (int, float) or type(updated) not in (int, float)
            or not math.isfinite(now) or not math.isfinite(updated)
            or updated <= 0 or not -1 <= now - updated <= 90):
        return False
    if row.get("status") == "member":
        return row.get("alive") is True
    if row.get("status") != "spare" or row.get("verdict") not in ("OK", "SLOW"):
        return False
    # Never advertise a previous scan indefinitely, including on an older panel.
    scanned = row.get("scanned")
    lifetime = min(max(1, scan_minutes), 60) * 60
    return type(scanned) in (float, int) and 0 < scanned <= now and now - scanned <= lifetime


def country_from_name(name: str) -> str:
    """Флаг-эмодзи или отдельный код ISO в имени; иначе xx."""
    for i, ch in enumerate(name):
        if _FLAG_BASE <= ord(ch) <= _FLAG_BASE + 25 and i + 1 < len(name):
            nxt = name[i + 1]
            if _FLAG_BASE <= ord(nxt) <= _FLAG_BASE + 25:
                first = chr(ord(ch) - _FLAG_BASE + ord("A"))
                second = chr(ord(nxt) - _FLAG_BASE + ord("A"))
                return (first + second).lower()
    for token in _TOKEN_RE.findall(name):
        if token in _COUNTRIES:
            return token.lower()
    return "xx"


def make_fingerprint(
    protocol: str, address: str, port: int, credential: str, transport: str
) -> str:
    basis = f"{protocol.lower()}|{address.lower()}|{port}|{credential}|{transport}"
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:8]


# Поля, по которым серверы с одними протоколом, адресом, портом, ключом и транспортом ведут к
# разным выходам: путь и Host (CDN, где у каждого сервера свой путь), режим XHTTP, имя службы
# gRPC, SNI и ключ REALITY (пятый аудит, T2).
_STREAM_KEYS = (
    "wsSettings", "httpupgradeSettings", "xhttpSettings", "splithttpSettings", "grpcSettings",
    "httpSettings",
)
_STREAM_FIELDS = ("path", "host", "mode", "serviceName")
_SB_FIELDS = (
    ("tls", ("server_name",)), ("reality", ("public_key",)),
    ("transport", ("path", "host", "service_name")),
)


@dataclass
class ServerNode:
    fingerprint: str
    name: str
    country: str
    protocol: str
    address: str
    port: int
    outbound: dict
    source: str
    # Исходный тег outbound из JSON-подписки (цепочки sockopt.dialerProxy
    # переносятся целиком и обязаны сохранить тег, иначе связь порвётся).
    keep_tag: str | None = None
    warnings: list[str] = field(default_factory=list)
    # Описание для sing-box (None — сервер умеет только Xray). outbound пуст у серверов,
    # которые умеет только sing-box.
    singbox: SingboxSpec | None = None
    # Retained only for REALITY generation stability, absent from the latest feed.
    retained: bool = False

    @property
    def capability(self) -> str:
        """Какое ядро умеет этот сервер: dual — оба, xray или singbox — только одно."""
        if self.outbound and self.singbox is not None:
            return "dual"
        return "xray" if self.outbound else "singbox"


def raw_to_node(raw: RawServer, source: str) -> ServerNode:
    fingerprint = make_fingerprint(
        raw.protocol, raw.address, raw.port, raw.credential, raw.transport
    )
    # Пробелы по краям имени из подписки («🇹🇷 Турция ») в списке серверов и событиях
    # не видны, а поиск по имени ломают (отчёт А3.2).
    name = raw.name.strip() or f"{raw.address}:{raw.port}"
    return ServerNode(
        fingerprint=fingerprint,
        name=name,
        country=country_from_name(name),
        protocol=raw.protocol,
        address=raw.address,
        port=raw.port,
        outbound=raw.outbound,
        source=source,
        keep_tag=raw.keep_tag,
        warnings=list(raw.warnings),
        singbox=raw.singbox,
    )


def xray_hysteria2(node: ServerNode) -> bool:
    settings = node.outbound.get("settings") if node.protocol == "hysteria" else None
    return isinstance(settings, dict) and settings.get("version") == 2 and not node.keep_tag


def variant_key(node: ServerNode, *, legacy: bool = False) -> str:
    """Параметры транспорта и проверки сервера, которых нет в make_fingerprint.
    Host — и из устаревшей записи headers.Host (R01 кросс-аудита 4cc96b9: серверы одного CDN,
    различимые только ею, схлопывались в один). legacy — прежний ключ без headers.Host,
    Gecko и авторизации транспорта Hysteria 2."""
    parts: dict[str, object] = {}
    stream = node.outbound.get("streamSettings") if node.outbound else None
    if not legacy and xray_hysteria2(node):
        # Keep the existing endpoint fingerprint. Even the intermediate variant key
        # must not contain the transport credential in clear text.
        options = stream.get("hysteriaSettings") if isinstance(stream, dict) else None
        auth = options.get("auth") if isinstance(options, dict) else None
        secret = auth if isinstance(auth, str) else ""
        parts["hysteriaSettings.auth"] = hashlib.sha256(
            secret.encode("utf-8", errors="surrogatepass")
        ).hexdigest()
    if isinstance(stream, dict):
        if stream.get("finalmask"):
            parts["finalmask"] = stream["finalmask"]
        for key in _STREAM_KEYS:
            settings = stream.get(key)
            if isinstance(settings, dict):
                for name in _STREAM_FIELDS:
                    if settings.get(name):
                        parts[f"{key}.{name}"] = settings[name]
                headers = settings.get("headers")
                if not legacy and f"{key}.host" not in parts and isinstance(headers, dict):
                    host = next((value for name, value in headers.items()
                                 if str(name).lower() == "host" and value), None)
                    if host:
                        parts[f"{key}.host"] = host
        for key in ("tlsSettings", "realitySettings"):
            settings = stream.get(key)
            if isinstance(settings, dict):
                for name in ("serverName", "publicKey"):
                    if settings.get(name):
                        parts[f"{key}.{name}"] = settings[name]
        reality = stream.get("realitySettings")
        if isinstance(reality, dict) and reality.get("mldsa65Verify"):
            parts["realitySettings.mldsa65Verify"] = reality["mldsa65Verify"]
    elif node.singbox is not None:
        main = node.singbox.main
        tls = main.get("tls") if isinstance(main.get("tls"), dict) else {}
        sources = {
            "tls": tls,
            "reality": tls.get("reality") if isinstance(tls.get("reality"), dict) else {},
            "transport": main.get("transport") if isinstance(main.get("transport"), dict) else {},
        }
        for prefix, names in _SB_FIELDS:
            for name in names:
                if sources[prefix].get(name):
                    parts[f"{prefix}.{name}"] = sources[prefix][name]
        obfs = main.get("obfs")
        if (not legacy and node.protocol == "hysteria2"
                and isinstance(obfs, dict) and obfs.get("type") == "gecko"):
            parts["hysteria2.gecko"] = obfs
    return json.dumps(parts, sort_keys=True, ensure_ascii=False, default=str)


def _variant_digest(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def _variant_fingerprint(fingerprint: str, key: str) -> str:
    return hashlib.sha256(f"{fingerprint}|{key}".encode()).hexdigest()[:8]


def needs_hysteria_migration(node: ServerNode, known: dict[str, dict[str, list]]) -> bool:
    if not xray_hysteria2(node):
        return False
    if not known:
        return True
    legacy = _variant_digest(variant_key(node, legacy=True))
    return legacy in known.get(node.fingerprint, {})


def remember_applied_hysteria(
    node: ServerNode, prefix: str, known: dict[str, dict[str, list]],
    previous: Collection[str], now: float,
) -> None:
    """Bind a pre-upgrade tag to the credential in the applied Xray configuration.

    Old history contains no auth digest. Neither order nor a shared endpoint tells
    us which profile was actually used. Do not overwrite an existing assignment.
    """
    base = node.fingerprint
    key = variant_key(node)
    digest = _variant_digest(key)
    legacy_key = variant_key(node, legacy=True)
    old = _variant_digest(legacy_key)
    seen = known.get(base, {})
    if digest in seen:
        return
    if old in seen:
        if str(seen[old][0]).startswith(prefix):
            seen[digest] = seen.pop(old)
    elif previous:
        candidates = {base, _variant_fingerprint(base, legacy_key), _variant_fingerprint(base, key)}
        matches = [fp for fp in candidates if fp in previous and fp.startswith(prefix)]
        if len(matches) == 1 and not any(entry[0] == matches[0] for entry in seen.values()):
            known.setdefault(base, {})[digest] = [matches[0], now]


def split_variants(
    nodes: list[ServerNode], known: dict[str, dict[str, list]] | None = None, *,
    previous: Collection[str] = (), now: float = 0.0,
) -> int:
    """Серверы с одним отпечатком (протокол, адрес, порт, ключ, транспорт), но разными путём,
    Host, SNI, ключом REALITY или режимом XHTTP — разные выходы, а не дубли: им отпечаток с
    этими полями. Единственный вариант своего отпечатка его и сохраняет — закрепления, история
    и замеры не теряются; настоящие дубли (поля те же) по-прежнему схлопывает builder.

    known — история выдачи (engine.fingerprints_file): отпечаток → {сводка полей варианта →
    [выданный отпечаток, когда виден]}; дополняется здесь. По ней отпечаток сервера не зависит
    от соседей в списке (R01 кросс-аудита 4cc96b9): раньше A → A+B → A менял отпечаток A дважды,
    и с ним терялись выбор вручную, замеры и итоги проверок. Единственный вариант с новой сводкой
    — тот же сервер, сменивший путь, SNI или другое поле (у части подписок одно из них другое при
    каждом скачивании — отчёт audit6b): он наследует отпечаток единственного варианта прошлого
    опроса, а без такого — общий; запись прежней сводки при этом уходит. previous — отпечатки
    прошлого списка серверов (engine.load_inventory), нужны только без истории (первый запуск
    после обновления): сервер, чья сводка полей изменилась с этой правкой, сохраняет прежний
    отпечаток.

    Для Xray Hysteria 2 старый выбор привязывается к записи применённой конфигурации
    до разделения. Новый профиль не наследует общий тег по совпадению адреса.

    Возвращает, сколько серверов получили отпечаток варианта, а не общий."""
    known = {} if known is None else known
    groups: dict[str, list[ServerNode]] = {}
    for node in nodes:
        groups.setdefault(node.fingerprint, []).append(node)
    changed = 0
    for fingerprint, group in groups.items():
        if len(group) > 1 and all(xray_hysteria2(node) for node in group):
            # Resolve short-tag collisions deterministically without reordering the inventory.
            group.sort(key=variant_key)
        keys = [variant_key(node) for node in group]
        digests = [_variant_digest(key) for key in keys]
        seen = known.setdefault(fingerprint, {})
        # Варианты прошлого опроса — записи с самой поздней отметкой (один опрос — одно now).
        latest = max((float(entry[1] or 0) for entry in seen.values()), default=None)
        last = {str(entry[0]) for entry in seen.values() if float(entry[1] or 0) == latest}
        current_digests = set(digests)
        single = len(current_digests) < 2
        for node, key, digest in zip(group, keys, digests, strict=True):
            entry = seen.get(digest)
            # A different auth must never silently inherit a previous pin, even
            # when the subscription replaces one account with a single other one.
            account = xray_hysteria2(node)
            legacy = _variant_fingerprint(fingerprint, variant_key(node, legacy=True))
            if entry is not None:
                chosen = str(entry[0])
            elif (not account and legacy in previous
                  and legacy != _variant_fingerprint(fingerprint, key)
                  and not any(item in current_digests and value[0] == legacy
                              for item, value in seen.items())):
                chosen = legacy
            elif single and (not account or (not seen and fingerprint not in previous)):
                chosen = next(iter(last)) if len(last) == 1 else fingerprint
                for other in [item for item, value in seen.items() if value[0] == chosen]:
                    del seen[other]  # отпечаток переходит к новой сводке полей
            else:
                chosen = _variant_fingerprint(fingerprint, key)
                taken = {str(value[0]) for item, value in seen.items() if item != digest}
                salt = 0
                # Pins use the tag, initially just four hex digits of the fingerprint.
                occupied = {fp[:4] for fp in taken} if account else set()
                if account:
                    occupied.add(fingerprint[:4])
                    if legacy in previous:
                        occupied.add(legacy[:4])
                while (chosen in taken or chosen == fingerprint
                       or (salt < 32 and chosen[:4] in occupied)):
                    salt += 1
                    chosen = _variant_fingerprint(fingerprint, f"{key}#{salt}")
            seen[digest] = [chosen, now]
            changed += chosen != fingerprint
            node.fingerprint = chosen
    return changed
