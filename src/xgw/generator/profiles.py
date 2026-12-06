"""Профили обхода блокировок: каким ядром и как шлюз ведёт сервер.

Профили, от лёгкого к тяжёлому:

    xray:default           Xray, обычное соединение (ClientHello как у Chrome)
    xray:fragment          Xray, ClientHello режется на части (generator/fragment.py)
    xray:split             Xray, первые пакеты соединения режутся на TCP-сегменты (0.1.18)
    xray:finalmask         Xray, дополнительный профиль ClientHello (fragment.finalmask)
    nfqws2:seqovl          внешний nfqws2, multisplit с перекрытием sequence
    nfqws2:hostfakesplit   внешний nfqws2, fake TLS и hostfakesplit
    nfqws2:disorder-badseq внешний nfqws2, fake TLS с badseq и multidisorder
    singbox:default        sing-box, обычное соединение (другая реализация TLS и UDP)
    singbox:tls_fragment   sing-box, ClientHello режется на TCP-сегменты и записи TLS
    singbox:mux_padded     sing-box, мультиплексирование h2mux с паддингом поверх записей TLS

Серверы, которые умеет только sing-box (hysteria2, TUIC, AnyTLS, WireGuard, Shadowsocks с
плагином), работают на singbox:*; остальные — на xray:*, пока блокировка не заставит их
переехать. Профиль сервера в работающем ядре виден по применённому конфигу Xray (какой у него
outbound — прямой, через дробление или мост к sing-box), поэтому он переживает перезапуск
демона и обновление подписки, как состав участников (generator/builder.py). Незавершённую пробу
(сервер на ступени лестницы) по конфигу от выученного профиля не отличить — её демон держит в
базе (daemon.TRIALS_META, 0.1.14) и после перезапуска продолжает.

Лестница при блокировке (ступень выбирает вердикт скана, daemon.py):
  «заморозка» (FROZEN, BODY_RESET, STALL_BEFORE_BODY): xray:fragment → xray:split → xray:finalmask →
  nfqws2:seqovl → nfqws2:hostfakesplit → nfqws2:disorder-badseq (если установлен nfqws2) →
  singbox:default → singbox:tls_fragment → singbox:mux_padded;
  отказ в соединении (CONNECT_FAIL, TIMEOUT): по одной попытке xray:fragment, xray:split, xray:finalmask,
  singbox:default и singbox:tls_fragment.
Сервер в работе (0.1.18, ТЗ R1) при «заморозке» или отказе не списывается сразу: он
проверяется на ступенях обхода в Xray (xray:fragment, xray:split, затем nfqws2 при наличии) —
на месте, без замены; мёртвым он считается, только если не ответил и там.
У серверов, которые умеет только sing-box, singbox:default — база, и лестница начинается с
singbox:tls_fragment.

Обычный sing-box у сервера с базой Xray (0.1.13) — тоже выученный профиль, но тот же профиль
дают и настройки: закрепление ядра sing-box (`xgw core`) и [core] mode = "sing-box". По конфигу
Xray их не различить, поэтому при каждой применённой сборке в базу пишется снимок настроек ядра
(core_settings, engine.persist): singbox:default сохраняется, только если ядро сервера в
настройках с прошлой сборки не менялось. После `xgw core … auto` и возврата mode = "auto"
сервер возвращается на базу, а не остаётся на sing-box.
"""

from __future__ import annotations

import hashlib
from collections.abc import Collection, Mapping

from .. import nfqws2
from ..config import Config
from ..model import ServerNode, variant_key
from ..net import sysctl
from . import fragment as fragmenting

XRAY_DEFAULT = "xray:default"
XRAY_FRAGMENT = "xray:fragment"
XRAY_SPLIT = "xray:split"
XRAY_FINALMASK = "xray:finalmask"
NFQ_SEQOVL = "nfqws2:seqovl"
NFQ_HOSTFAKESPLIT = "nfqws2:hostfakesplit"
NFQ_DISORDER = "nfqws2:disorder-badseq"
NFQ_PROFILES = (NFQ_SEQOVL, NFQ_HOSTFAKESPLIT, NFQ_DISORDER)
SB_DEFAULT = "singbox:default"
SB_FRAGMENT = "singbox:tls_fragment"
SB_MUX = "singbox:mux_padded"
ALL = (XRAY_DEFAULT, XRAY_FRAGMENT, XRAY_SPLIT, XRAY_FINALMASK, *NFQ_PROFILES,
       SB_DEFAULT, SB_FRAGMENT, SB_MUX)
# Ступени дробления в Xray — их проходит сервер в работе, прежде чем его признают мёртвым.
XRAY_FRAGMENTS = (XRAY_FRAGMENT, XRAY_SPLIT, XRAY_FINALMASK)


def nfq_tag(profile: str) -> str:
    return "nfqws2-" + profile.removeprefix("nfqws2:")


# Буква варианта в тегах и логине моста (generator/singbox.py).
LETTERS = {SB_DEFAULT: "d", SB_FRAGMENT: "f", SB_MUX: "m"}
PROFILE_OF_LETTER = {letter: profile for profile, letter in LETTERS.items()}

# Короткая отметка в `xgw servers` и панели.
LABELS = {
    XRAY_DEFAULT: "xray", XRAY_FRAGMENT: "xray+frag", XRAY_SPLIT: "xray+split",
    XRAY_FINALMASK: "xray+finalmask",
    NFQ_SEQOVL: "nfq+seqovl", NFQ_HOSTFAKESPLIT: "nfq+hostfake",
    NFQ_DISORDER: "nfq+disorder",
    SB_DEFAULT: "sb", SB_FRAGMENT: "sb+frag", SB_MUX: "sb+mux",
}
NAMES = {
    XRAY_DEFAULT: "Xray",
    XRAY_FRAGMENT: "Xray с дроблением ClientHello",
    XRAY_SPLIT: "Xray с нарезкой первых пакетов",
    XRAY_FINALMASK: "Xray с FinalMask",
    NFQ_SEQOVL: "nfqws2 multisplit с перекрытием sequence",
    NFQ_HOSTFAKESPLIT: "nfqws2 hostfakesplit с фальшивым TLS",
    NFQ_DISORDER: "nfqws2 multidisorder с badseq",
    SB_DEFAULT: "sing-box",
    SB_FRAGMENT: "sing-box с дроблением TLS",
    SB_MUX: "sing-box с мультиплексированием и паддингом",
}
# Профили, которым сервер обучается блокировкой: они сохраняются между сборками. Остальные —
# выбор настроек (база), поэтому следуют за настройками. Обычный sing-box у сервера с базой
# Xray — тоже выученный, но с условием (resolve, pin_unchanged).
LEARNED = (*XRAY_FRAGMENTS, *NFQ_PROFILES, SB_FRAGMENT, SB_MUX)
# Снимок настроек ядра, по которым собран применённый конфиг (ключ meta в базе состояния).
CORE_META = "core_settings"
# Пробы профилей, время смены профиля и выученный обход серверов (daemon.py, 0.1.14/0.1.18).
TRIALS_META = "profile_trials"

# Обрыв посреди ответа (BODY_RESET, кросс-аудит 4cc96b9) — тот же признак, что «заморозка»:
# путь режет поток после начала ответа.
FROZEN_VERDICTS = ("FROZEN", "BODY_RESET", "STALL_BEFORE_BODY")
REFUSED_VERDICTS = ("CONNECT_FAIL", "TIMEOUT")
TRIGGER_VERDICTS = FROZEN_VERDICTS + REFUSED_VERDICTS
# Вердикты, при которых сервер в работе переводится на дробление, а не списывается (ТЗ R1).
ESCALATE_VERDICTS = ("STALL_BEFORE_BODY", "FROZEN", "BODY_RESET", "CONNECT_FAIL")


# Память профилей (п. 336) — в той же записи базы (TRIALS_META), что пробы, по отпечатку сервера
# (протокол, адрес, порт, ключ, транспорт — не имя) и ключу его параметров (params_key: путь, Host,
# SNI, ключ REALITY). Профиль, на котором сервер ответил после пробы, идёт первым в следующей
# лестнице WORKED_KEEP; профиль, на котором проба не помогла, — последним FAILED_KEEP (он не
# исключается: другого может и не быть). Сменились параметры — запись несовместима и не
# действует; запись из будущего (часы ушли назад) — тоже: ни ложного успеха, ни вечного запрета.
WORKED_KEEP = 7 * 86400.0
FAILED_KEEP = 6 * 3600.0  # как daemon.PROFILE_RETRY: следующая лестница сервера — не раньше


def params_key(node: ServerNode) -> str:
    """Ключ существенных параметров подключения, которых нет в отпечатке."""
    return hashlib.sha256(variant_key(node).encode()).hexdigest()[:16]


def fresh(when: object, now: float, keep: float) -> bool:
    """Отметка when свежа: не старше keep и не из будущего."""
    return isinstance(when, (int, float)) and not isinstance(when, bool) and (
        0.0 <= now - float(when) < keep)


def remembered(
    steps: list[str], *, key: str, now: float,
    worked: Mapping | None = None, failed: Mapping | None = None,
) -> list[str]:
    """Ступени лестницы в порядке памяти: свежий удачный профиль этого сервера с теми же
    параметрами — первым, недавно не помогшие — последними; остальное — как в ladder."""
    good = worked.get("profile") if (
        isinstance(worked, Mapping) and worked.get("key") == key
        and fresh(worked.get("ts"), now, WORKED_KEEP)) else None
    record = failed.get("steps") if (
        isinstance(failed, Mapping) and failed.get("key") == key) else None
    bad = {profile for profile, when in (record.items() if isinstance(record, Mapping) else ())
           if fresh(when, now, FAILED_KEEP)}
    return sorted(steps, key=lambda step: 0 if step == good else 2 if step in bad else 1)


def core_of(profile: str) -> str:
    return "sing-box" if profile.startswith("singbox:") else "xray"


def label(profile: str) -> str:
    return LABELS.get(profile, profile)


def _pin(mode: object, pins: object, fingerprint: str) -> str:
    pinned = pins.get(fingerprint) if isinstance(pins, dict) else None
    if pinned in ("xray", "sing-box"):
        return pinned  # type: ignore[return-value]
    return "sing-box" if mode == "sing-box" else "auto"


def pin_of(cfg: Config, fingerprint: str) -> str:
    """Ядро, закреплённое за сервером: xray, sing-box или auto (выбирает шлюз)."""
    return _pin(cfg.core.mode, cfg.managed.core, fingerprint)


def core_settings(cfg: Config) -> dict:
    """Снимок настроек ядра для базы состояния (CORE_META)."""
    return {"mode": cfg.core.mode, "pins": dict(cfg.managed.core)}


def pin_unchanged(cfg: Config, saved: object, fingerprint: str) -> bool:
    """Ядро сервера в настройках то же, что при сборке применённого конфига. saved — снимок
    core_settings из базы; нет его (первая сборка, обновление с 0.1.12) — False."""
    if not isinstance(saved, dict):
        return False
    return _pin(saved.get("mode"), saved.get("pins"), fingerprint) == pin_of(cfg, fingerprint)


def available(node: ServerNode, cfg: Config, bridged: Collection[str]) -> list[str]:
    """Профили, в которых сервер может работать сейчас.

    bridged — буквы вариантов sing-box, заведённых для него в работающем sing-box
    (generator/singbox.py); без них профилей sing-box нет."""
    pin = pin_of(cfg, node.fingerprint)
    sb = [profile for profile, letter in LETTERS.items() if letter in bridged]
    if cfg.fragment.mode == "off":
        sb = [profile for profile in sb if profile != SB_FRAGMENT]
    xr: list[str] = []
    if node.outbound:
        xr.append(XRAY_DEFAULT)
        if cfg.fragment.mode != "off" and fragmenting.eligible(node.outbound):
            xr += [XRAY_FRAGMENT, *([XRAY_SPLIT] if cfg.fragment.split else [])]
            if cfg.fragment.finalmask:
                xr.append(XRAY_FINALMASK)
        if (nfqws2.enabled(cfg) and nfqws2.xray_user_uid() is not None
                and sysctl.conntrack_accounting()
                and nfqws2.find_installation(cfg) is not None):
            xr.extend(NFQ_PROFILES)
    if pin == "sing-box" and sb:
        xr = []
    elif pin == "xray" and xr:
        sb = []
    return xr + sb


def base(cfg: Config, avail: list[str]) -> str:
    """Профиль по настройкам, без обучения блокировкой."""
    if XRAY_DEFAULT in avail:
        if cfg.fragment.mode == "always" and XRAY_FRAGMENT in avail:
            return XRAY_FRAGMENT
        return XRAY_DEFAULT
    if cfg.fragment.mode == "always" and SB_FRAGMENT in avail:
        return SB_FRAGMENT
    if SB_DEFAULT in avail:
        return SB_DEFAULT
    return avail[0] if avail else XRAY_DEFAULT


def resolve(
    node: ServerNode, cfg: Config, bridged: Collection[str],
    current: str | None = None, override: str | None = None, same_pin: bool = True,
) -> str:
    """Профиль, в котором сервер будет в новом конфиге.

    override — решение демона (проба профиля, возврат); current — профиль в применённом
    конфиге: обученный блокировкой сохраняется, пока он допустим настройками. Обычный sing-box
    у сервера с базой Xray — только при same_pin: ядро сервера в настройках не менялось с
    прошлой сборки (иначе этот профиль дало закрепление, а не блокировка)."""
    avail = available(node, cfg, bridged)
    default = base(cfg, avail)
    if override is not None:
        return override if override in avail else default
    if current in avail and (
        current in LEARNED
        or (current == SB_DEFAULT and same_pin and core_of(default) == "xray")
    ):
        return current  # type: ignore[return-value]
    return default


def ladder(verdict: str, current: str, default: str, avail: list[str]) -> list[str]:
    """Профили, которые стоит проверить серверу с таким вердиктом, по порядку.

    Сначала возврат на базу (если сервер на обученном профиле и перестал отвечать — может,
    сломал его самый профиль), затем ступени лестницы после нынешней. Обычный sing-box стоит
    раньше дробления в sing-box: тот же TLS, но без лишней задержки рукопожатия."""
    frozen = verdict in FROZEN_VERDICTS
    order = [*XRAY_FRAGMENTS, SB_DEFAULT, SB_FRAGMENT]
    if frozen:
        order = [*XRAY_FRAGMENTS, *NFQ_PROFILES, SB_DEFAULT, SB_FRAGMENT, SB_MUX]
    steps: list[str] = []
    if current != default and default in avail:
        steps.append(default)
    start = order.index(current) + 1 if current in order else 0
    steps += [
        profile for profile in order[start:]
        if profile in avail and profile not in (default, current) and profile not in steps
    ]
    return steps
