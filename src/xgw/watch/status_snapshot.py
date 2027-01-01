"""Чтение, проверка и атомарная запись снимка демона XGW."""

from __future__ import annotations

import datetime
import json
import math
import time
from pathlib import Path

from ..paths import Paths, atomic_write_json


def load_json_object(path: Path) -> dict | None:
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return None
    return loaded if isinstance(loaded, dict) else None


def write_status(paths: Paths, status: dict) -> None:
    atomic_write_json(paths.status_file, status, mode=0o644)


def set_watchdog_failure(paths: Paths, failed_at: float | None) -> None:
    """Update the watchdog marker while preserving the timestamp of the data."""
    snapshot = load_json_object(paths.status_file)
    if snapshot is None and failed_at is None:
        return
    snapshot = snapshot or {}
    watchdog = snapshot.get("watchdog")
    snapshot["watchdog"] = {
        **(watchdog if isinstance(watchdog, dict) else {}),
        "tick_failed_at": failed_at,
    }
    write_status(paths, snapshot)


def _displayable_timestamp(value: object) -> bool:
    if value is None:
        return True
    if type(value) not in (int, float):
        return False
    try:
        datetime.datetime.fromtimestamp(value)
    except (OSError, OverflowError, ValueError):
        return False
    return True


def displayable_events(value: object) -> list[dict]:
    """События, которые можно вывести, включая старые записи без времени."""
    events = []
    if not isinstance(value, list):
        return events
    for event in value:
        if not isinstance(event, dict) or not all(
            isinstance(event.get(key), str) for key in ("kind", "detail")
        ):
            continue
        if _displayable_timestamp(event.get("ts")):
            events.append(event)
    return events


def _valid_snapshot_quota(quota: object) -> bool:
    if not isinstance(quota, dict) or not _displayable_timestamp(quota.get("expire")):
        return False
    amounts = tuple(quota.get(key, 0) for key in ("upload", "download", "total"))
    if not all(type(amount) in (int, float) for amount in amounts):
        return False
    upload, download, total = amounts
    try:
        used = upload + download
        return all(math.isfinite(amount) for amount in (*amounts, used, total - used))
    except OverflowError:
        return False


def _valid_snapshot_subscription(subscription: object) -> bool:
    return (
        isinstance(subscription, dict)
        and isinstance(subscription.get("name"), str)
        and isinstance(subscription.get("limited"), bool | None)
        and isinstance(subscription.get("cache_reason"), str | None)
        and _displayable_timestamp(subscription.get("last_ok_ts"))
    )


DAILY_BUDGET_FIELDS = frozenset(("total_mb", "probes_mb", "scans_mb", "limit_mb", "e2e_mb"))
MONTHLY_BUDGET_FIELDS = frozenset(("all_mb", "month_gb"))
_BUDGET_NUMBERS = DAILY_BUDGET_FIELDS | MONTHLY_BUDGET_FIELDS | {
    "speed_mb", "probe_bytes", "members", "spares", "interval_s", "scan_minutes", "cheap",
}


def _finite_status_number(value: object) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _valid_budget_amounts(value: object) -> bool:
    return value is None or (
        isinstance(value, dict) and all(_finite_status_number(amount) for amount in value.values())
    )


def _valid_snapshot_ledger(ledger: object) -> bool:
    if not isinstance(ledger, dict) or not all(
        _finite_status_number(ledger.get(key)) for key in ("bytes", "attempts")
    ):
        return False
    purposes = ledger.get("by_purpose")
    return _valid_budget_amounts(ledger.get("quota_bytes")) and (
        purposes is None or (
            isinstance(purposes, dict)
            and all(
                isinstance(counters, dict) and _finite_status_number(counters.get("bytes"))
                for counters in purposes.values()
            )
        )
    )


def _valid_snapshot_forecast(value: dict) -> bool:
    warnings = value.get("warnings")
    valid_warnings = warnings is None or (
        isinstance(warnings, list) and all(isinstance(warning, str) for warning in warnings)
    )
    return (
        valid_warnings
        and all(
            value.get(key) is None or _finite_status_number(value[key]) for key in _BUDGET_NUMBERS
        )
        and all(_valid_budget_amounts(value.get(key)) for key in ("quota_mb", "quota_share"))
    )


def _snapshot_budget(value: object) -> dict:
    """Keep the forecast and recorded traffic independently when one part is damaged."""
    if not isinstance(value, dict):
        return {}
    budget = dict(value) if _valid_snapshot_forecast(value) else {}
    actual = value.get("scan_actual_24h")
    if actual is not None:
        if _valid_snapshot_ledger(actual):
            budget["scan_actual_24h"] = actual
        else:
            budget.pop("scan_actual_24h", None)
    return budget


def _discard_invalid_measurement_numbers(row: dict, keys: tuple[str, ...]) -> None:
    for key in keys:
        value = row.get(key)
        if value is not None and (not _finite_status_number(value) or value < 0):
            row.pop(key)


def _valid_nonnegative_measurement(value: object) -> bool:
    try:
        measured = float(value) if isinstance(value, str) else value
    except ValueError:
        return False
    return _finite_status_number(measured) and measured >= 0


def _valid_probe_host(row: object) -> bool:
    return (
        isinstance(row, dict)
        and isinstance(row.get("host"), str)
        and isinstance(row.get("url"), str | None)
        and isinstance(row.get("last_error"), str | None)
        and all(_finite_status_number(row.get(key, 0)) and row.get(key, 0) >= 0
                for key in ("ok", "errors"))
        and _displayable_timestamp(row.get("paused_until"))
        and _displayable_timestamp(row.get("last_ok"))
    )


def _valid_resolver_result(row: object) -> bool:
    return (
        isinstance(row, dict)
        and isinstance(row.get("entry"), str)
        and isinstance(row.get("ok"), bool)
        and isinstance(row.get("error"), str | None)
        and (row.get("ms") is None or (_finite_status_number(row["ms"]) and row["ms"] >= 0))
    )


def normalize_network_diagnostics(snapshot: dict) -> None:
    """Keep the observations that can be shown without inferring the outcome of missing checks."""
    for key, rows_key, valid_row in (
        ("probe_hosts", "hosts", _valid_probe_host),
        ("resolvers", "results", _valid_resolver_result),
    ):
        section = snapshot.get(key)
        if section is None:
            continue
        if not isinstance(section, dict):
            snapshot[key] = {}
            continue
        public = dict(section)
        rows = public.get(rows_key)
        if rows is not None:
            public[rows_key] = (
                [row for row in rows if valid_row(row)]
                if isinstance(rows, list) else []
            )
        snapshot[key] = public
    hosts = snapshot.get("probe_hosts")
    if hosts is not None and not isinstance(hosts.get("current"), str | None):
        hosts.pop("current")
    resolvers = snapshot.get("resolvers")
    if resolvers is not None and not _displayable_timestamp(resolvers.get("ts")):
        resolvers.pop("ts")


def _discard_invalid_member_measurements(members: list[dict]) -> None:
    for member in members:
        _discard_invalid_measurement_numbers(member, ("delay_ms",))
        for key in ("dead_since", "speed_ts"):
            if not _displayable_timestamp(member.get(key)):
                member.pop(key)
        if not isinstance(member.get("alive"), bool | None):
            member.pop("alive")
        speed = member.get("speed_mbps")
        if speed is not None and not _valid_nonnegative_measurement(speed):
            member.pop("speed_mbps")


def _discard_invalid_spare_measurements(spares: list[dict]) -> None:
    for spare in spares:
        _discard_invalid_measurement_numbers(spare, ("bytes", "seconds", "delay_ms"))
        if not _displayable_timestamp(spare.get("scanned")):
            spare.pop("scanned")
        if not isinstance(spare.get("verdict"), str | None):
            spare.pop("verdict")


def _has_server_tag(row: object) -> bool:
    return isinstance(row, dict) and isinstance(row.get("tag"), str) and bool(row["tag"])


def _valid_snapshot_capture(capture: dict) -> bool:
    mode, bypass = capture.get("mode"), capture.get("bypass")
    flags = ("lan", "local", "ipv6", "tun", "containers", "docker", "loaded", "blocked",
             "capture_failed")
    labels = ("lan_if", "inbound_missing", "failure_reason", "lifecycle", "lifecycle_reason",
              "tun_problem", "routes_unknown", "lan_problem")
    return (
        mode in (None, "none", "off", "open", "on")
        and (
            bypass is None
            or (isinstance(bypass, list) and all(isinstance(ip, str) for ip in bypass))
        )
        and all(isinstance(capture.get(key), bool | None) for key in flags)
        and all(isinstance(capture.get(key), str | None) for key in labels)
    )


def _discard_invalid_route_summaries(snapshot: dict) -> None:
    for key in ("pin", "main", "reserve"):
        row = snapshot.get(key)
        if row is None:
            continue
        if not _has_server_tag(row):
            snapshot[key] = None
        elif not isinstance(row.get("name"), str | None):
            row.pop("name")

    pin = snapshot.get("pin")
    if pin and (
        not _displayable_timestamp(pin.get("until"))
        or not (isinstance(pin.get("down"), bool) or _displayable_timestamp(pin.get("down")))
    ):
        snapshot["pin"] = None
    reserve = snapshot.get("reserve")
    if reserve and not _valid_nonnegative_measurement(reserve.get("cost", 0)):
        snapshot["reserve"] = None
    main = snapshot.get("main")
    if main:
        if not _displayable_timestamp(main.get("since")):
            main.pop("since")
        if main.get("mbps") is not None and not _valid_nonnegative_measurement(main["mbps"]):
            main.pop("mbps")


def read_status(paths: Paths, max_age: float) -> dict | None:
    """Снимок штатного формата с возрастом от нуля до max_age секунд."""
    snapshot = load_json_object(paths.status_file)
    if snapshot is None:
        return None
    try:
        updated = float(snapshot.get("updated", 0))
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(updated) or not 0 <= time.time() - updated <= max_age:
        return None
    for key in ("xray", "singbox", "capture"):
        section = snapshot.get(key)
        if section is not None and not isinstance(section, dict):
            return None
    capture = snapshot.get("capture")
    if capture is not None and not _valid_snapshot_capture(capture):
        snapshot["capture"] = None
    for key in ("members", "spares"):
        rows = snapshot.get(key)
        if rows is None:
            continue
        if not isinstance(rows, list) or not all(_has_server_tag(row) for row in rows):
            return None
    _discard_invalid_member_measurements(snapshot.get("members") or [])
    _discard_invalid_spare_measurements(snapshot.get("spares") or [])
    selecting = snapshot.get("selecting")
    if selecting is not None:
        snapshot["selecting"] = (
            [tag for tag in selecting if isinstance(tag, str) and tag]
            if isinstance(selecting, list) else []
        )
    _discard_invalid_route_summaries(snapshot)
    quotas = snapshot.get("quota")
    if quotas is not None and (
        not isinstance(quotas, dict)
        or not all(_valid_snapshot_quota(quota) for quota in quotas.values())
    ):
        return None
    subscriptions = snapshot.get("subscriptions")
    if subscriptions is not None and (
        not isinstance(subscriptions, list)
        or not all(_valid_snapshot_subscription(row) for row in subscriptions)
    ):
        return None
    errors = snapshot.get("sub_errors")
    if errors is not None and (
        not isinstance(errors, dict) or any(
            error is not None
            and (not isinstance(error, dict) or not isinstance(error.get("error"), str | None))
            for error in errors.values()
        )
    ):
        return None
    events = snapshot.get("events")
    if events is not None:
        snapshot["events"] = displayable_events(events)
    budget = snapshot.get("budget")
    if budget is not None:
        snapshot["budget"] = _snapshot_budget(budget)
    normalize_network_diagnostics(snapshot)
    return snapshot
