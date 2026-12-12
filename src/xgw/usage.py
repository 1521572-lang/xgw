"""Учёт расхода трафика по устройствам и подпискам (0.2.0, пожелание заказчика 31.10.2026).

**Устройства сети** — счётчиками nftables в своей таблице `ip xgw_acct`. Полная замена
таблицы `ip xgw` при каждой перезагрузке правил перехвата (net/nft.py) её не трогает. Наборы
dev_up и dev_down — динамические, со счётчиком на адрес (`update @dev_up { ip saddr counter }`):
в prerouting — всё, что пришло из LAN от устройства, в postrouting — всё, что ушло в LAN к нему.
Считается и трафик через Xray (TPROXY), и напрямую (российские адреса, обход VPN). Устройство
ключуется по MAC из аренд DHCP, без аренды — по адресу.

**WAN** — именованные счётчики wan_in и wan_out: всего через провайдера, вместе с накладными
расходами VPN. Разница между WAN и суммой устройств — сам шлюз, проверки серверов, обновления
подписок и служебный трафик VPN.

**Подписки** — счётчики outbound'ов Xray (/debug/vars, stats.outbound, при
policy.system.statsOutbound*): тег → сервер → его подписка (ServerNode.source). Серверы pool-* —
бесплатные серверы, direct — напрямую мимо VPN. «Учтено подпиской» — байты, умноженные на
множитель сервера (x10 — вдесятеро): так считает провайдер с квотой.

Счётчики накопительные — с запуска Xray или с появления элемента набора. Демон берёт разницу с
прошлым отсчётом: у Xray — каждый шаг (счётчик убранного outbound'а пропадает вместе с ним), у
nftables — раз в USAGE_EVERY, тогда же накопленное пишется в базу. Значение меньше прошлого
означает сброс (перезапуск Xray, истёкший элемент набора), и тогда разница — само значение.
Первый отсчёт Xray после запуска демона — только база: счётчики копились и до него, а
записанное прошлым запуском повторять нельзя; таблицу учёта новый демон ставит заново, и её
счётчики идут с нуля. При штатной остановке демон записывает накопленные разницы. В базу
состояния (state.db, таблица usage) пишутся суммы по дням: день, вид, ключ, байт вверх и вниз,
учтено подпиской. Хранятся USAGE_DAYS дней.
"""

from __future__ import annotations

import datetime
import json
import time
from collections.abc import Callable, Mapping, Sequence
from contextlib import closing
from sys import float_info

from . import cost
from .config import Config
from .generator import builder
from .net import cmd, dnsmasq, lan, nft
from .paths import Paths
from .store import Store
from .xraycore import metrics as xray_metrics

TABLE = "xgw_acct"
UP_SET, DOWN_SET = "dev_up", "dev_down"
WAN_IN, WAN_OUT = "wan_in", "wan_out"
SET_SIZE = 4096
SET_TIMEOUT = "1d"  # устройство молчит сутки — его элемент уходит (разница уже записана)
USAGE_EVERY = 60.0
USAGE_DAYS = 400
LABELS_META = "usage_labels"  # ключ устройства → {"name", "ip"} последнего отсчёта
NftCounters = tuple[dict[str, int], dict[str, int], dict[str, int]]
NftSample = tuple[NftCounters, str]
# Виды строк таблицы usage.
DEVICE, SUB, POOL, DIRECT, WAN = "device", "sub", "pool", "direct", "wan"
POOL_PREFIX = "pool-"


def render(lan_if: str, lan_net: str, wan_if: str) -> str:
    """Таблица учёта для `nft -f` — полной заменой; пусто — считать нечего (нет ни LAN, ни
    WAN). Счётчики пересозданной таблицы начинаются заново — Meter это видит как сброс."""
    blocks: list[list[str]] = []
    pre: list[str] = []
    post: list[str] = []
    if lan_if and lan_net:
        for name in (UP_SET, DOWN_SET):
            blocks.append([f"set {name} {{", "    type ipv4_addr", f"    size {SET_SIZE}",
                           "    flags dynamic,timeout", f"    timeout {SET_TIMEOUT}", "}"])
        pre.append(f'iifname "{lan_if}" ip saddr {lan_net} update @{UP_SET} {{ ip saddr counter }}')
        post.append(
            f'oifname "{lan_if}" ip daddr {lan_net} update @{DOWN_SET} {{ ip daddr counter }}')
    if wan_if:
        for name in (WAN_IN, WAN_OUT):
            blocks.append([f"counter {name} {{", "    packets 0 bytes 0", "}"])
        pre.append(f'iifname "{wan_if}" counter name "{WAN_IN}"')
        post.append(f'oifname "{wan_if}" counter name "{WAN_OUT}"')
    if not pre:
        return ""
    # Учёт — раньше всех (raw) на входе и позже всех на выходе; политика accept: таблица
    # только считает и ничего не меняет.
    blocks.append(["chain pre {", "    type filter hook prerouting priority -300; policy accept;",
                   *(f"    {rule}" for rule in pre), "}"])
    blocks.append(["chain post {", "    type filter hook postrouting priority 300; policy accept;",
                   *(f"    {rule}" for rule in post), "}"])
    lines = [f"table ip {TABLE}", f"delete table ip {TABLE}", f"table ip {TABLE} {{"]
    for index, block in enumerate(blocks):
        if index:
            lines.append("")
        lines.extend(f"    {line}" for line in block)
    lines.append("}")
    return "\n".join(lines) + "\n"


def remove(runner: cmd.Runner) -> None:
    """Удалить таблицу учёта, в том числе если она уже отсутствует."""
    runner(["nft", "-f", "-"], input=f"table ip {TABLE}\ndelete table ip {TABLE}\n")


def _nft_bytes(counter: dict) -> int:
    value = xray_metrics.byte_counter(counter.get("bytes"))
    if value is None:
        raise ValueError("некорректное значение счётчика nftables")
    return value


def parse(listing: str) -> NftCounters:
    """`nft -j list table ip xgw_acct` → байт по адресам от устройств, к устройствам и
    именованные счётчики. Элемент набора со счётчиком в JSON nft — {"elem": {"val": адрес,
    "counter": {"packets", "bytes"}, …}}; без счётчика элемент пропускается."""
    sets: dict[str, dict[str, int]] = {UP_SET: {}, DOWN_SET: {}}
    named: dict[str, int] = {}
    data = json.loads(listing)
    items = data.get("nftables") if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise ValueError("нет списка счётчиков nftables")
    for item in items:
        if not isinstance(item, dict):
            continue
        found = item.get("set")
        name = found.get("name") if isinstance(found, dict) else None
        if isinstance(name, str) and name in sets:
            elements = found.get("elem")
            if elements is not None and not isinstance(elements, list):
                raise ValueError("некорректный список элементов nftables")
            for elem in elements or []:
                body = elem.get("elem") if isinstance(elem, dict) else None
                counter = body.get("counter") if isinstance(body, dict) else None
                if isinstance(counter, dict) and isinstance(body.get("val"), str):
                    sets[name][body["val"]] = _nft_bytes(counter)
        counter = item.get("counter")
        name = counter.get("name") if isinstance(counter, dict) else None
        if isinstance(name, str) and name:
            named[name] = _nft_bytes(counter)
    return sets[UP_SET], sets[DOWN_SET], named


def outbound_counters(metrics: Mapping) -> dict[str, tuple[int, int]]:
    """Счётчики outbound'ов Xray: тег → (uplink, downlink) байт с запуска ядра."""
    result: dict[str, tuple[int, int]] = {}
    for tag, counters in (xray_metrics.outbound_stats(metrics) or {}).items():
        if isinstance(counters, Mapping):
            up, down = counters.get("uplink"), counters.get("downlink")
            result[str(tag)] = (up if isinstance(up, int) else 0,
                                down if isinstance(down, int) else 0)
    return result


def today(clock: Callable[[], float] = time.time) -> str:
    return datetime.date.fromtimestamp(clock()).isoformat()


class Meter:
    """Отсчёты счётчиков и запись разниц в базу (Daemon._usage_step). Переходит к новому
    демону при перечитывании настроек (Daemon._resume) вместе с прошлыми отсчётами и
    накопленным, но ещё не записанным."""

    def __init__(self, cfg: Config, paths: Paths, *, runner: cmd.Runner | None = cmd.run,
                 clock: Callable[[], float] = time.time, logger=None) -> None:
        """runner None — без nftables (демон без перехвата, тесты): только счётчики Xray."""
        self.cfg, self.paths, self.runner, self.clock, self.log = cfg, paths, runner, clock, logger
        self.wan_device = ""  # Последний подтверждённый интерфейс для графика панели.
        self._table = ""  # текст таблицы учёта, которую поставил этот демон
        # Прошлые отсчёты (id счётчика → байт); None — отсчётов ещё не было (первый — база).
        self._xray_last: dict[str, int | None] | None = None
        self._nft_last: dict[str, int] | None = None
        self._pending: dict[tuple[str, str, str], list[int]] = {}  # (день, вид, ключ) → расход
        self._pending_labels: dict[str, dict] = {}
        self._last_cycle: float | None = None
        self._pruned = ""
        self._warned = ""

    def step(self, store: Store, metrics: Mapping, applied: Mapping | None,
             nodes: Sequence) -> bool:
        """Счётчики Xray — на каждом шаге демона: outbound пересобранного или убранного сервера
        пропадает вместе со счётчиком, и чем реже отсчёт, тем больше его трафика теряется (отчёт
        usage: 26,8 МБ из 30 у подписки). nftables и запись накопленного в базу — раз в
        USAGE_EVERY. True — записано."""
        now = self.clock()
        counters = xray_metrics.outbound_stats(metrics)
        if counters is not None:
            readings, owners = self._xray(counters, applied, nodes)
            xray_day = datetime.date.fromtimestamp(now).isoformat()
            self._add(self._xray_last, readings, owners, day=xray_day)
            self._xray_last = readings
        if self._last_cycle is not None and 0 <= now - self._last_cycle < USAGE_EVERY:
            return False
        self._last_cycle = now
        sample, reset_nft_baseline = self._nft()
        day = today(self.clock)
        if sample is not None:
            counted, sample_day = sample
            readings, owners, labels = self._devices(counted)
            self._add(self._nft_last, readings, owners, day=sample_day)
            self._nft_last = readings
            self._pending_labels.update(labels)
        if reset_nft_baseline:
            self._nft_last = {}  # Первый отсчёт следующей таблицы считается с нуля.
        written = self.flush(store)
        if self._pruned != day:
            before = datetime.date.fromisoformat(day) - datetime.timedelta(days=USAGE_DAYS)
            store.prune_usage(before.isoformat())
            self._pruned = day
        return written

    def flush(self, store: Store) -> bool:
        """Записать накопленный расход и подписи. True, если записан расход."""
        rows = [(*identity, *counters) for identity, counters in sorted(self._pending.items())]
        if rows:
            store.add_usage_batch(rows)
            self._pending.clear()
        if self._pending_labels:
            self._save_labels(store, self._pending_labels)
            self._pending_labels.clear()
        return bool(rows)

    def _add(self, last: Mapping[str, int | None] | None, readings: Mapping[str, int | None],
             owners: dict[str, tuple[str, str, str, float]], *, day: str) -> None:
        """Добавить разницы ко дню отсчёта. Первый отсчёт задаёт базу."""
        if last is None:
            return
        for ident, value in readings.items():
            before = last.get(ident, 0)
            if value is None or before is None:
                continue
            delta = value - before if value >= before else value
            if delta <= 0:
                continue
            kind, key, direction, factor = owners[ident]
            row = self._pending.setdefault((day, kind, key), [0, 0, 0])
            row[0 if direction == "up" else 1] += delta
            row[2] += round(delta * factor)

    def _xray(self, counters: Mapping, applied: Mapping | None, nodes: Sequence):
        """Счётчики outbound'ов Xray: id → байт, id → (вид, ключ, направление, множитель)."""
        readings: dict[str, int | None] = {}
        owners: dict[str, tuple[str, str, str, float]] = {}
        infos = {info.tag: info for info in builder.applied_nodes(applied, nodes)}
        by_fingerprint = {node.fingerprint: node for node in nodes}
        pattern = self.cfg.filters.multiplier_regex
        previous = self._xray_last or {}
        for raw_tag, entry in counters.items():
            tag = str(raw_tag)
            if tag == "direct":
                kind, key, factor = DIRECT, DIRECT, 0.0
            elif tag.startswith(POOL_PREFIX):
                kind, key, factor = POOL, POOL, 0.0
            elif tag in infos:
                node = by_fingerprint.get(infos[tag].fingerprint)
                kind, key = SUB, (node.source if node is not None else "") or "?"
                factor = cost.multiplier(node.name, pattern) if node is not None else 1.0
            else:
                continue  # dns-out, block, api — не трафик пользователей
            sample = entry if isinstance(entry, Mapping) else {}
            for direction in ("up", "down"):
                ident = f"xray:{tag}:{direction}"
                value = xray_metrics.byte_counter(sample.get(f"{direction}link"))
                readings[ident] = value if value is not None else previous.get(ident)
                owners[ident] = kind, key, direction, factor
        return readings, owners

    def _devices(self, counted: NftCounters):
        """Счётчики nftables с владельцами, направлениями и подписями устройств."""
        readings: dict[str, int] = {}
        owners: dict[str, tuple[str, str, str, float]] = {}
        labels: dict[str, dict] = {}
        ups, downs, named = counted
        macs = {device["ip"]: device for device in dnsmasq.read_leases(self.paths)}
        for direction, found in (("up", ups), ("down", downs)):
            for ip, value in found.items():
                device = macs.get(ip)
                key = device["mac"] if device else f"ip:{ip}"
                labels[key] = {"name": device["name"] if device else "", "ip": ip}
                ident = f"nft:{direction}:{ip}"
                readings[ident], owners[ident] = value, (DEVICE, key, direction, 0.0)
        for name, direction in ((WAN_OUT, "up"), (WAN_IN, "down")):
            if name in named:
                ident = f"nft:{name}"
                readings[ident], owners[ident] = named[name], (WAN, WAN, direction, 0.0)
        return readings, owners, labels

    def _nft(self) -> tuple[NftSample | None, bool]:
        """Вернуть отсчёт действующей таблицы и признак её замены или удаления после чтения."""
        if self.runner is None:
            return None, False
        gateway = lan.gateway(self.cfg)
        lan_net = str(gateway.network) if gateway is not None and self.cfg.network.lan_if else ""
        wan_if = lan.wan_interface(self.cfg) or lan.read_default_route_interface(self.runner)
        self.wan_device = wan_if or ""
        if wan_if is None and self._table:
            wanted = self._table
        else:
            wanted = render(self.cfg.network.lan_if, lan_net, wan_if or "")
        if not wanted and not self._table:
            return None, False
        if wanted == self._table:
            return self._read_nft(self.runner), False

        sample = self._read_nft(self.runner) if self._table else None
        try:
            if wanted:
                self.runner(["nft", "-f", "-"], input=wanted)
            elif self._table:
                remove(self.runner)
        except (cmd.CommandError, OSError, ValueError) as exc:
            self._warn_nft(exc)
            return sample, False
        self._table = wanted
        return sample, True

    def _read_nft(self, runner: cmd.Runner) -> NftSample | None:
        try:
            listing = runner(["nft", "-j", "list", "table", "ip", TABLE])
            day = today(self.clock)
            return parse(listing), day
        except (cmd.CommandError, OSError, ValueError, RecursionError) as exc:
            if isinstance(exc, cmd.CommandError) and nft.table_missing(exc):
                self._table = ""
            self._warn_nft(exc)
            return None

    def _warn_nft(self, exc: Exception) -> None:
        text = str(exc).splitlines()[0] if str(exc) else type(exc).__name__
        if text != self._warned and self.log is not None:
            self.log.warning("учёт трафика устройств: %s", text)
        self._warned = text

    def _save_labels(self, store: Store, labels: dict[str, dict]) -> None:
        saved = _load_metadata(store.get_meta(LABELS_META))
        merged = {**saved, **labels}
        if merged != saved:
            store.set_meta(LABELS_META, json.dumps(merged, ensure_ascii=False, sort_keys=True))


def _load_metadata(raw: str | None) -> dict:
    try:
        value = json.loads(raw or "{}")
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def _quota_number(value: object) -> int | None:
    if value is None:
        return 0
    if type(value) not in (int, float, str):
        return None
    try:
        number = int(value)
    except (ValueError, OverflowError):
        return None
    return number if 0 <= number <= float_info.max else None


def _report_quota(value: object) -> dict | None:
    if not isinstance(value, Mapping):
        return None
    total = _quota_number(value.get("total"))
    upload = _quota_number(value.get("upload"))
    download = _quota_number(value.get("download"))
    if not total or upload is None or download is None:
        return None
    used = upload + download
    if used > float_info.max:
        return None
    expiry = _quota_number(value.get("expire")) or 0
    if expiry:
        try:
            datetime.date.fromtimestamp(expiry)
        except (OverflowError, OSError, ValueError):
            expiry = 0
    return {"used": used, "total": total, "expire": expiry}


def summary(rows: Sequence[Mapping], labels: Mapping[str, object], quotas: Mapping,
            devices: Sequence[Mapping], *, days: int, since: str) -> dict:
    """Сводка для панели и `xgw traffic` из сумм usage_since. Подписи устройств — из аренд
    сейчас, иначе из последнего отсчёта. «Шлюз и служебное» — WAN минус устройства (не меньше
    нуля): в WAN ещё и накладные расходы VPN, проверки серверов, обновления."""
    names = {str(device.get("mac")): device for device in devices}
    by_kind: dict[str, list[Mapping]] = {}
    for row in rows:
        by_kind.setdefault(str(row["kind"]), []).append(row)

    def pair(row: Mapping | None) -> dict:
        return {"up": int((row or {}).get("up") or 0), "down": int((row or {}).get("down") or 0)}

    device_rows = []
    for row in by_kind.get(DEVICE, []):
        key = str(row["key"])
        label = labels.get(key)
        label = label if isinstance(label, Mapping) else {}
        name, ip = label.get("name"), label.get("ip")
        lease = names.get(key) or {}
        device_rows.append({
            "key": key,
            "name": lease.get("name") or (name if isinstance(name, str) else ""),
            "ip": lease.get("ip") or (ip if isinstance(ip, str) else "") or key.removeprefix("ip:"),
            **pair(row),
        })
    device_rows.sort(key=lambda item: -(item["up"] + item["down"]))
    subs = []
    for row in by_kind.get(SUB, []):
        name = str(row["key"])
        subs.append({"name": name, **pair(row), "billed": int(row.get("billed") or 0),
                     "quota": _report_quota(quotas.get(name))})
    subs.sort(key=lambda item: -(item["up"] + item["down"]))
    total = {"up": sum(item["up"] for item in device_rows),
             "down": sum(item["down"] for item in device_rows)}
    wan_rows = by_kind.get(WAN, [])
    wan = pair(wan_rows[0]) if wan_rows else None
    gateway = ({"up": max(0, wan["up"] - total["up"]), "down": max(0, wan["down"] - total["down"])}
               if wan else None)
    return {"days": days, "since": since, "devices": device_rows, "devices_total": total,
            "subscriptions": subs, "pool": pair((by_kind.get(POOL) or [None])[0]),
            "direct": pair((by_kind.get(DIRECT) or [None])[0]), "wan": wan, "gateway": gateway}


def report(cfg: Config, paths: Paths, days: int, *, clock: Callable[[], float] = time.time,
           store: Store | None = None) -> dict:
    """Сводка за последние days дней, включая сегодня (1 — только сегодня)."""
    current_day = datetime.date.fromtimestamp(clock())
    if not 1 <= days <= current_day.toordinal():
        raise ValueError("период отчёта о трафике выходит за пределы календаря")
    since = (current_day - datetime.timedelta(days=days - 1)).isoformat()
    through = current_day.isoformat()
    if store is not None:
        rows, saved_labels, saved_quotas = store.usage_snapshot(since, LABELS_META, through=through)
    else:
        try:
            paths.db_file.stat()
        except FileNotFoundError:
            rows, saved_labels, saved_quotas = [], None, None
        else:
            with closing(Store(paths.db_file, read_only=True)) as reader:
                rows, saved_labels, saved_quotas = reader.usage_snapshot(
                    since, LABELS_META, through=through,
                )
    return summary(rows, _load_metadata(saved_labels), _load_metadata(saved_quotas),
                   dnsmasq.read_leases(paths),
                   days=days, since=since)


def size(value: int) -> str:
    """Байты по-русски: 850 КБ, 12,4 МБ, 3,1 ГБ."""
    if value < 1_000_000:
        return f"{max(0, round(value / 1000))} КБ"
    if value < 1_000_000_000:
        number, unit = value / 1_000_000, "МБ"
    else:
        number, unit = value / 1_000_000_000, "ГБ"
    text = f"{number:.0f}" if number >= 100 else f"{number:.1f}"
    return f"{text.replace('.', ',')} {unit}"


def text(found: Mapping) -> str:
    """`xgw traffic`: сводка строками."""
    days = int(found["days"])
    head = "сегодня" if days == 1 else f"за {days} дн. (с {found['since']})"
    lines = [f"Трафик {head}: ↓ получено, ↑ отправлено.", "", "Устройства:"]
    for item in found["devices"]:
        name = item["name"] or "без имени"
        lines.append(f"  {name} ({item['ip']}): ↓ {size(item['down'])}, ↑ {size(item['up'])}")
    if not found["devices"]:
        lines.append("  данных нет (нет сети LAN или учёт ещё не начался)")
    lines += ["", "Подписки и выходы:"]
    for item in found["subscriptions"]:
        line = f"  {item['name']}: ↓ {size(item['down'])}, ↑ {size(item['up'])}"
        if item["quota"]:
            quota = item["quota"]
            line += (f"; учтено подпиской ≈ {size(item['billed'])}; по данным подписки — "
                     f"{size(quota['used'])} из {size(quota['total'])}")
        lines.append(line)
    pool, direct = found["pool"], found["direct"]
    if pool["up"] or pool["down"]:
        lines.append(f"  бесплатные серверы: ↓ {size(pool['down'])}, ↑ {size(pool['up'])}")
    lines.append(f"  напрямую (мимо VPN): ↓ {size(direct['down'])}, ↑ {size(direct['up'])}")
    if found["wan"]:
        wan, gateway = found["wan"], found["gateway"]
        lines += ["", f"Всего через провайдера (WAN): ↓ {size(wan['down'])}, ↑ {size(wan['up'])}",
                  f"Шлюз и служебное (WAN минус устройства): ↓ {size(gateway['down'])}, "
                  f"↑ {size(gateway['up'])}"]
    return "\n".join(lines)
