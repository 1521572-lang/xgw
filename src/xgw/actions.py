"""Действия, общие для команд CLI и панели управления.

Кнопка в панели делает ровно то же, что команда в терминале: `xgw enable` и
«Включить», `xgw pin` и «Закрепить» — один и тот же код с теми же проверками.
Функции ничего не печатают: возвращают итог, а показывает его вызывающий.
"""

from __future__ import annotations

import contextlib
import os
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from . import config, engine
from . import pin as pinning
from .generator import builder, validate
from .generator.builder import BALANCER_TAG
from .model import blocked_server_name
from .net import cmd, dnsmasq
from .net.capture import Capture, CaptureError
from .paths import LockTimeout, Paths
from .store import Store
from .watch import status
from .xraycore.api import ApiError

MAX_PIN_SECONDS = 24 * 3600


@dataclass(frozen=True)
class Outcome:
    code: int  # 0 — выполнено; иначе код возврата команды
    text: str  # что произошло либо почему не получилось
    notes: tuple[str, ...] = ()  # что ещё стоит знать (печатается следом)
    hints: tuple[str, ...] = ()  # подсказки с командами терминала: панель их не показывает
    changed: bool | None = None  # записана ли правка, если действие сообщает этот исход

    @property
    def ok(self) -> bool:
        return self.code == 0


def root_problem(cfg: config.Config | None = None) -> str | None:
    """Почему сетью управлять нельзя; None — можно."""
    if not sys.platform.startswith("linux"):
        return "управление сетью работает только в Linux"
    if os.geteuid() != 0:
        return "нужны права root: sudo xgw …"
    return None


@contextlib.contextmanager
def open_store(paths: Paths):
    store = Store(paths.db_file)
    try:
        yield store
    finally:
        store.close()


def scope(info: dict) -> str:
    parts = [f"сеть {info['lan_if']}"] if info["lan"] else []
    if info["local"]:
        parts.append("эта машина")
    return " и ".join(parts)


# --- перехват ------------------------------------------------------------------


def enable(cfg: config.Config, paths: Paths, capture: Capture) -> Outcome:
    if not capture.capturing:
        return Outcome(
            2,
            "в конфиге нечего перехватывать: capture.local = false, а для capture.lan "
            "нужен network.lan_if",
        )
    paths.ensure()
    try:
        loaded = capture.enable()
    except CaptureError as exc:
        return Outcome(1, f"перехват не включён: {exc}")
    held = str(getattr(capture, "held", "") or "")
    if held:
        # Перехват не загружен: в применённом конфиге Xray нет нужного inbound'а
        # (изменение настроек ещё не применено) либо нет интерфейса TUN — правила отправили
        # бы пакеты в никуда. Загружен режим blocked (capture.hold = "block") или «снят».
        # Выбор «включено» запомнен: демон загрузит правила, как только Xray
        # перезапустится с новым конфигом.
        now = (
            "Трафик заблокирован, мимо VPN ничего не уходит (capture.hold = block)"
            if loaded == "blocked" else "Трафик идёт напрямую"
        )
        return Outcome(
            1,
            f"перехват пока не включён: {held} — правила отправили бы трафик в никуда. "
            f"{now}; перехват включится сам, когда Xray перезапустится с новым конфигом",
            hints=("применить сейчас: sudo xgw apply --now", "проверить: sudo xgw status"),
        )
    info = capture.describe(check=False)
    text = f"перехват включён: {scope(info)} — через Xray"
    if info["bypass"]:
        text += "; мимо VPN: " + ", ".join(info["bypass"])
    with open_store(paths) as store:
        store.add_event("capture", text)
    if engine.healthy_http_in(cfg) is None:
        return Outcome(
            0, text,
            ("внимание: Xray не отвечает — пока он не запущен, перехваченный трафик "
             "никуда не уходит",),
            ("вернуть прямой интернет: sudo xgw disable",),
        )
    return Outcome(0, text)


def enable_checked(cfg: config.Config, paths: Paths, capture: Capture) -> Outcome:
    """Включение для тех, кто не видит терминала (панель, бот): пока Xray не отвечает,
    не включает — с fail-closed машина осталась бы без интернета, а человек без
    возможности вернуть его. Команда `xgw enable` включает и предупреждает."""
    if engine.healthy_http_in(cfg) is None:
        return Outcome(
            1, "Xray не отвечает — VPN не включён: иначе машина осталась бы без интернета. "
               "Проверьте подписку и серверы",
        )
    return enable(cfg, paths, capture)


def disable(cfg: config.Config, paths: Paths, capture: Capture) -> Outcome:
    paths.ensure()
    try:
        capture.disable()
    except CaptureError as exc:
        return Outcome(1, f"перехват не снят: {exc}")
    text = "перехват снят: трафик идёт напрямую, мимо VPN"
    hints = ("вернуть перехват: sudo xgw enable",)
    if capture.lan_if:
        text += f"; шлюз остаётся роутером для сети {capture.lan_if}"
    with open_store(paths) as store:
        store.add_event("capture", text)
    return Outcome(0, text, hints=hints)


# --- сеть после изменения настроек ---------------------------------------------


def apply_network(
    cfg: config.Config, paths: Paths, capture: Capture, *, logger,
    runner: Callable[..., str] = cmd.run,
) -> tuple[list[str], list[str]]:
    """Доводит до конфига правила nftables (bypass_hosts, exclude_cidrs) и DHCP
    (dhcp_range, static_leases). Возвращает (что сделано, что не удалось): сбой одного
    шага не отменяет другой. Правила nft перед загрузкой проверяются `nft -c` и
    заменяются целиком одной транзакцией."""
    done: list[str] = []
    problems: list[str] = []
    if capture.configured:
        try:
            capture.up()
        except CaptureError as exc:
            problems.append(f"правила сети не обновлены: {exc}")
    if not capture.lan_if:
        return done, problems
    try:
        backup = dnsmasq.snapshot_conf(paths)
    except (OSError, UnicodeDecodeError) as exc:
        problems.append(f"настройки DHCP не изменены: прежний файл не прочитан ({exc})")
        return done, problems
    changed, warnings = dnsmasq.write_conf(cfg, paths)
    for warning in warnings:
        logger.warning("%s", warning)
    if changed:
        try:
            runner(["systemctl", "restart", dnsmasq.UNIT], timeout=60.0)
            done.append("dnsmasq: настройки DHCP обновлены")
        except cmd.CommandError as exc:
            problems.append(_rollback_dhcp(paths, backup, runner, exc))
    return done, problems


def _rollback_dhcp(
    paths: Paths, backup: dnsmasq.ConfSnapshot, runner: Callable[..., str],
    apply_error: cmd.CommandError,
) -> str:
    """Новый конфиг dnsmasq не запустился: вернуть прежний, иначе следующий перезапуск применил
    бы непроверенный (п. 347, A-08). Правила nftables этот сбой не откатывает: шаги независимы."""
    try:
        dnsmasq.restore_conf(paths, backup)
        runner(["systemctl", "restart", dnsmasq.UNIT], timeout=60.0)
    except (OSError, cmd.CommandError) as rollback_error:
        return f"dnsmasq не перезапущен ({apply_error}), откат не подтверждён: {rollback_error}"
    return f"dnsmasq не перезапущен, прежние настройки DHCP возвращены: {apply_error}"


# --- ручное закрепление --------------------------------------------------------


def pin(
    cfg: config.Config, paths: Paths, tag: str, ttl_text: str,
    *, source: Literal["cli", "panel"],
) -> Outcome:
    """Ручной выбор сервера (pinning.py): участника или запасного, на срок или бессрочно
    (ttl_text = pinning.FOREVER). Перестанет отвечать — трафик временно ведёт автовыбор, а
    когда ответит — снова он (демон, _manual_step)."""
    xray_bin = validate.find_xray(None, paths)
    if xray_bin is None:
        return Outcome(1, f"xray не найден (ожидается {paths.xray_bin} либо XGW_XRAY_BIN)")
    forever = ttl_text == pinning.FOREVER
    ttl = None if forever else config.parse_seconds(ttl_text)
    if not forever and (ttl is None or not 0 < ttl <= MAX_PIN_SECONDS):
        return Outcome(
            2, "--ttl: ожидается срок вида 30s, 10m или 2h, не больше 24h, или forever — "
            "бессрочно",
        )
    view = builder.applied_nodes(engine.read_json(paths.xray_config_file))
    if not any(info.tag == tag for info in view):
        members = [info.tag for info in view if info.role == "proxy"]
        return Outcome(
            2, f"{tag} — такого сервера нет ни в работе, ни среди запасных; в работе: "
            f"{', '.join(members) or 'нет'} (все — xgw servers)",
        )
    inventory, complete = engine.load_inventory_snapshot(paths)
    excluded = engine.excluded_inventory_ids(inventory)
    with open_store(paths) as store:
        row = next((row for row in store.all_nodes() if row["tag"] == tag), {})
        name = row.get("name") or tag
        key = row.get("fingerprint") or next(info.fingerprint for info in view if info.tag == tag)
        if cfg.managed.mobile_lists is not True and (
                blocked_server_name(name) or blocked_server_name(tag)
                or any(fp.startswith(key) for fp in excluded)):
            return Outcome(2, "Группа «Мобильный интернет» (белые списки) отключена для VPN.")
        candidates = [item for item in inventory
                      if isinstance(item.get("fingerprint"), str)
                      and item["fingerprint"].startswith(key)]
        if (complete or candidates) and not any(
                item.get("skip") != "retained" for item in candidates):
            return Outcome(2, "Сервер отсутствует в текущем списке подписки.")
        try:
            engine.make_api(paths, xray_bin).pin(BALANCER_TAG, tag)
        except ApiError as exc:
            return Outcome(1, str(exc))
        now = time.time()
        record = {
            "tag": tag, "name": name, "until": None if forever else now + (ttl or 0),
            "since": now, "down": None,
        }
        detail = f"[{source}:set] «{name}» выбран вручную" + ("" if forever else f" на {ttl_text}")
        store.set_meta_with_event(pinning.META, pinning.dumps(record), "pin", detail)
    daemon_up = status.read_status(paths, max(3.0 * cfg.watchdog.interval_s, 180.0)) is not None
    notes: tuple[str, ...] = ()
    if not daemon_up:
        notes = (
            "внимание: демон XGW не запущен — если сервер перестанет отвечать, трафик встанет"
            + ("" if forever else "; по истечении срока снимите выбор сами"),
        )
    head = f"«{name}» выбран вручную" + (
        ": весь трафик идёт через него, пока не вернёте автовыбор" if forever
        else f" на {ttl_text}: весь трафик идёт через него"
    )
    return Outcome(
        0,
        head + ". Перестанет отвечать — трафик временно поведёт автовыбор, а когда он "
        "снова ответит, — опять он",
        notes,
        ("вернуть автовыбор: xgw unpin",),
    )


def unpin(cfg: config.Config, paths: Paths, *, source: Literal["cli", "panel"]) -> Outcome:
    xray_bin = validate.find_xray(None, paths)
    if xray_bin is None:
        return Outcome(1, f"xray не найден (ожидается {paths.xray_bin} либо XGW_XRAY_BIN)")
    try:
        engine.make_api(paths, xray_bin).unpin(BALANCER_TAG)
    except ApiError as exc:
        return Outcome(1, str(exc))
    with open_store(paths) as store:
        store.set_meta_with_event(
            pinning.META, "", "pin", f"[{source}:unpin] команда возврата к автовыбору выполнена",
        )
    if cfg.speed.sticky:
        return Outcome(
            0, "автовыбор: через минуту шлюз снова закрепит основной сервер — самый быстрый "
            "из серверов в работе",
        )
    return Outcome(0, "автовыбор: сервер снова выбирает Xray")


# --- бесплатный пул ---------------------------------------------------------------------

POOL_MODE_TEXT = {
    "off": "Бесплатный пул выключен",
    "observe": "Наблюдение за бесплатным пулом включено: списки серверов собираются через "
               "подписку, серверы проверяются, а трафик идёт как прежде — через подписку",
    "on": "Весь дом идёт через бесплатные серверы: устройства, эта машина, Docker и DNS. "
          "Подписка — только несущий канал: списки бесплатных серверов, подписки, обновления. "
          "Вернуть — «Вернуть режим подписок» в панели или sudo xgw pool mode observe",
}
POOL_MODE_EVENT = {
    "off": "бесплатный пул выключен",
    "observe": "бесплатный пул: наблюдение включено",
    "on": "бесплатный пул: весь дом через бесплатные серверы",
}


class _PoolAdmissionRequired(Exception):
    """Для действия нужен допущенный выход из пула."""


def set_pool_mode(
    paths: Paths, store_path: Path, mode: str, *, refuse_closing: bool = False,
    ready: int | None = None, config_path: Path | None = None,
) -> Outcome:
    """Режим бесплатного пула (panel.json; демон применит на ближайшем шаге): off, observe или
    on — весь дом через пул (веха М2б.2). Устройства «через бесплатные серверы» (М2б.1) при
    выключенном пуле закрыты, а весь дом без допущенных серверов (ready — их число,
    traffic.admitted) остался бы без зарубежных сайтов: панель (refuse_closing) тогда режим не
    меняет, команда меняет и говорит об этом."""
    from . import managed

    if mode not in POOL_MODE_TEXT:
        return Outcome(2, "режим — off, observe или on")
    def require_admission() -> None:
        available = ready
        if config_path is not None:
            from .freepool import traffic as fptraffic

            cfg, _warnings = config.load(config_path)
            available = len(fptraffic.admitted(cfg, paths, time.time()))
        if not available:
            raise _PoolAdmissionRequired(
                "Допущенных бесплатных серверов сейчас нет (или наблюдение выключено): "
                "весь дом остался бы без зарубежных сайтов. Включите наблюдение и "
                "дождитесь допущенных серверов — их видно на вкладке «Бесплатные серверы»"
            )

    preflight = require_admission if mode == "on" and refuse_closing else None
    saved: list[managed.PoolModeState] = []
    try:
        changed = managed.set_free_pool_mode(
            store_path, mode, refuse_closing=refuse_closing, record_previous=saved.append,
            preflight=preflight,
        )
    except (managed.PoolRoutesInUse, _PoolAdmissionRequired) as exc:
        return Outcome(2, str(exc))
    except config.ConfigError as exc:
        return Outcome(1, f"не удалось прочитать настройки: {exc}")
    except managed.ManagedError as exc:
        return Outcome(1, str(exc))
    except OSError as exc:
        return Outcome(1, f"режим не записан: {exc} — запустите команду через sudo")
    previous = saved[0]
    if changed:
        event = POOL_MODE_EVENT[mode]
        if previous.mode == "on" and mode == "observe":
            event = "бесплатный пул: режим подписок возвращён, наблюдение продолжается"
        with open_store(paths) as store:
            store.add_event("freepool", event)
    text = POOL_MODE_TEXT[mode]
    if mode == "on" and not refuse_closing and not ready:
        text += (". Допущенных бесплатных серверов сейчас нет — зарубежные сайты закрыты, пока "
                 "они не появятся")
    if mode == "off" and previous.devices:
        text += (". Устройства через бесплатные серверы (" + ", ".join(previous.devices)
                 + ") остались "
                 "без зарубежных сайтов — верните их на подписку в списке устройств панели")
    return Outcome(0, text)


def set_pool_background(paths: Paths, paused: bool) -> Outcome:
    from .freepool.store import PoolStore

    try:
        PoolStore(paths).set_background_paused(paused)
    except OSError as exc:
        return Outcome(1, f"состояние фоновой работы не записано: {exc}")
    text = ("Пауза фоновой работы бесплатного пула сохранена" if paused
            else "Возобновление фоновой работы бесплатного пула сохранено")
    return Outcome(0, text)


def request_pool_refresh(paths: Paths, cfg: config.Config, provider: str) -> Outcome:
    """Заказать один опрос через штатный планировщик бесплатного пула."""
    from .freepool.store import PoolStore

    if provider not in cfg.free_pool.providers:
        return Outcome(2, "источник не настроен в бесплатном пуле")
    if cfg.free_pool.mode == "off":
        return Outcome(2, "сначала включите наблюдение за бесплатным пулом")
    store = PoolStore(paths)
    if store.background_paused():
        return Outcome(2, "сначала возобновите фоновую работу бесплатного пула")
    try:
        added = store.set_refresh_requested(provider, True)
    except (OSError, ValueError, LockTimeout) as exc:
        return Outcome(1, f"запрос опроса не сохранён: {exc}")
    text = ("опрос поставлен в очередь до разрешённого срока" if added
            else "запрос опроса уже ожидает разрешённого срока")
    return Outcome(0, f"{provider}: {text}")


def request_pool_test(paths: Paths, cfg: config.Config, variant_id: str) -> Outcome:
    """Поставить кандидата из включённого каталога в обычную очередь проверок."""
    from .freepool.models import Access
    from .freepool.store import VARIANT_ID_RE, PoolStore

    variant_id = variant_id.lower()
    if not VARIANT_ID_RE.fullmatch(variant_id):
        return Outcome(2, "ожидается полный id кандидата из 32 шестнадцатеричных знаков")
    if cfg.free_pool.mode == "off":
        return Outcome(2, "сначала включите наблюдение за бесплатным пулом")
    store = PoolStore(paths, strict_reads=True)
    if store.background_paused():
        return Outcome(2, "сначала возобновите фоновую работу бесплатного пула")
    try:
        candidate = next((
            variant
            for provider in cfg.free_pool.providers
            for variant in store.variants(provider)
            if variant.access == Access.FREE and variant.variant_id == variant_id
        ), None)
        if candidate is None:
            return Outcome(2, "кандидат не найден среди бесплатных вариантов включённых источников")
        if candidate.credentials_expired(time.time()):
            return Outcome(2, "объявленный срок учётных данных кандидата истёк")
        added = store.queue_test(variant_id)
    except (OSError, ValueError, LockTimeout) as exc:
        return Outcome(1, f"запрос проверки не сохранён: {exc}")
    text = ("проверка поставлена в очередь до разрешённого срока" if added
            else "проверка уже ожидает своего срока")
    return Outcome(0, text)


def set_pool_selection(
    paths: Paths, config_path, region: str | None, policy: str | None,
) -> Outcome:
    """Сохранить регион и политику после проверки состава действующего пула."""
    from . import managed
    from .freepool import traffic as fptraffic

    def preflight() -> None:
        cfg, _warnings = config.load(config_path)
        if cfg.free_pool.mode == "off" or not fptraffic.pool_active(cfg):
            return
        before = fptraffic.wanted_regions(cfg)
        if region is None:
            cfg, _warnings = config.load(config_path, ignore_pool_selection=True)
        else:
            assert policy is not None
            cfg.free_pool.region, cfg.free_pool.region_policy = region, policy
        if fptraffic.wanted_regions(cfg) == before:
            return
        applied = engine.read_json(paths.xray_config_file)
        members = {info.fingerprint for info in builder.applied_pool(applied)}
        if not fptraffic.admitted(cfg, paths, time.time(), members=members):
            raise ValueError("в новом регионе нет допущенных выходов для действующего пула")

    try:
        changed = managed.set_free_pool_selection(
            managed.path_for(config_path), region, policy, preflight=preflight,
        )
    except ValueError as exc:
        return Outcome(2, str(exc))
    except (managed.ManagedError, config.ConfigError, OSError) as exc:
        return Outcome(1, f"регион бесплатного пула не записан: {exc}")
    if not changed:
        return Outcome(0, "региональная настройка бесплатного пула уже сохранена")
    text = (f"Сохранён регион бесплатного пула {region} ({policy})" if region is not None
            else "Возвращены регион и политика бесплатного пула из config.toml")
    return Outcome(0, text + ". Демон применит настройки при пересборке")


HOUSE_BOOT_EVENT = ("бесплатный пул: весь дом снят после перезагрузки — трафик через подписку, "
                    "наблюдение продолжается; включить снова — кнопкой на вкладке")


def house_after_boot(paths: Paths, store_path) -> bool:
    """Весь дом через пул не переживает перезагрузку (отчёт m2b2fix, дефект 1): удалённый
    доступ к шлюзу пропал, а режим вернулся сам после двух перезагрузок подряд — снять его,
    когда шлюз недоступен, было нечем. Метки этой загрузки (Paths.house_file) нет — режим on
    становится observe; True — режим изменён (настройки перечитать)."""
    from . import managed

    if paths.house_file.exists():
        return False
    try:
        changed = managed.set_free_pool_mode(store_path, "observe")
    except (managed.ManagedError, OSError):
        return False
    if changed:
        with open_store(paths) as store:
            store.add_event("freepool", HOUSE_BOOT_EVENT)
    return changed


def set_pool_pin(
    paths: Paths, store_path: Path, cfg: config.Config, wanted: str, *,
    config_path: Path | None = None,
) -> Outcome:
    """Сервер бесплатного пула, выбранный вручную (panel.json; демон применит на ближайшем
    шаге): wanted — id варианта или его начало (не короче 6 знаков) среди допущенных к трафику;
    пусто или «auto» — выбирает шлюз. Выбранный держится, пока жив; молчит — трафик ведёт
    выбранный шлюзом, а вернётся выбранный, когда снова ответит."""
    from . import managed
    from .freepool import traffic as fptraffic

    wanted = wanted.strip().lower()
    chosen: fptraffic.TrafficServer | None = None

    def resolve(prefix: str) -> str:
        nonlocal cfg, chosen
        if config_path is not None:
            cfg, _warnings = config.load(config_path)
        found = [item for item in fptraffic.admitted(cfg, paths, time.time())
                 if len(prefix) >= 6 and item.node.fingerprint.startswith(prefix)]
        if len(found) != 1:
            raise _PoolAdmissionRequired(
                "Такого сервера среди допущенных к трафику нет (или начало id "
                "подходит нескольким): выбрать можно только сервер без причины "
                "недопуска на вкладке «Бесплатные серверы»"
            )
        chosen = found[0]
        return chosen.node.fingerprint

    try:
        if wanted in ("", "auto"):
            changed = managed.set_free_pool_pin(store_path, "")
        else:
            changed = managed.set_free_pool_pin(store_path, wanted, resolve=resolve)
    except _PoolAdmissionRequired as exc:
        return Outcome(2, str(exc))
    except config.ConfigError as exc:
        return Outcome(1, f"не удалось прочитать настройки: {exc}")
    except managed.ManagedError as exc:
        return Outcome(1, str(exc))
    except OSError as exc:
        return Outcome(1, f"выбор не записан: {exc} — запустите команду через sudo")
    if chosen is None:
        text = "Сервер бесплатного пула снова выбирает шлюз"
        event = "бесплатный пул: выбор сервера вручную снят — сервер выбирает шлюз"
    else:
        country = chosen.node.country.upper()
        label = f"«{chosen.node.name}»" + (f" ({country})" if country != "XX" else "")
        text = (f"Выбран {label}: трафик пула идёт через него, пока он отвечает; молчит — "
                "через выбранный шлюзом")
        event = f"бесплатный пул: сервер {label} выбран вручную"
    if changed:
        with open_store(paths) as store:
            store.add_event("freepool", event)
    if not fptraffic.pool_active(cfg):
        text += ". Сейчас через бесплатные серверы никто не идёт — выбор подействует, когда пойдёт"
    return Outcome(0, text, changed=changed)


# --- ядро сервера ----------------------------------------------------------------------


def pick_server(paths: Paths, wanted: str) -> tuple[dict | None, str]:
    """Сервер из списка серверов подписок по тегу (proxy-…, spare-…), отпечатку или имени.
    Возвращает (запись списка, пусто) либо (None, что не так)."""
    listing = engine.load_inventory(paths)
    wanted = wanted.strip()
    match = builder.TAG_RE.match(wanted)
    if match:
        found = [item for item in listing if str(item.get("fingerprint", "")).startswith(
            match.group(3))]
    else:
        found = [item for item in listing if wanted in (item.get("fingerprint"), item.get("name"))]
    fingerprints = {str(item.get("fingerprint")) for item in found}
    if not fingerprints:
        return None, (
            f"сервер «{wanted}» не найден: его нет в списке серверов подписок "
            "(xgw servers — теги, панель — имена)"
        )
    if len(fingerprints) > 1:
        return None, f"«{wanted}» подходит нескольким серверам — укажите тег или отпечаток"
    return found[0], ""


CORE_NAMES = {"auto": "выбирает шлюз", "xray": "только Xray", "sing-box": "только sing-box"}


def set_core(paths: Paths, store_path: Path, wanted: str, core: str) -> Outcome:
    """Закрепляет за сервером ядро: xray, sing-box или auto (panel.json; демон применит на
    ближайшем шаге). Сервер, который умеет одно ядро, на другое не закрепляется."""
    from . import managed

    if core not in ("auto", "xray", "sing-box"):
        return Outcome(2, "ядро — auto, xray или sing-box")
    item, problem = pick_server(paths, wanted)
    if item is None:
        return Outcome(2, problem)
    fingerprint, name = str(item["fingerprint"]), item.get("name") or str(item["fingerprint"])
    capability = str(item.get("core") or "dual")
    if core == "xray" and capability == "singbox":
        return Outcome(2, f"«{name}» умеет только sing-box ({item.get('protocol') or '?'}) — "
                          "на Xray его не перевести")
    if core == "sing-box" and capability == "xray":
        return Outcome(2, f"«{name}» умеет только Xray — на sing-box его не перевести")
    try:
        changed = managed.set_core(store_path, [fingerprint], core)
    except managed.ManagedError as exc:
        return Outcome(1, str(exc))
    except OSError as exc:
        return Outcome(1, f"ядро не записано: {exc} — запустите команду через sudo")
    word = CORE_NAMES[core]
    if not changed:
        return Outcome(0, f"ядро сервера «{name}» уже: {word}", changed=False)
    with open_store(paths) as store:
        store.add_event("core", f"ядро сервера «{name}»: {word}")
    return Outcome(
        0, f"ядро сервера «{name}»: {word}. Демон применит его на ближайшем шаге", changed=True,
    )
