"""Хранилище бесплатного пула: /var/lib/xgw/freepool (0700, root).

    snapshots/<источник>.json      последний принятый снимок каталога (варианты, итог опроса)
    snapshots/<источник>.<n>.json  три прежних (R13); у серверов списков GitHub учётка — в
                                   самой ссылке, она в снимке, и снимок тоже 0600
    candidates.json                состояние проверок вариантов (по variant_id)

До вехи М2в (OpenVPN убран 29.10.2026) здесь были secrets.json (учётка VPNBook) и profiles/
(профили OpenVPN) — retire_openvpn удаляет их, а из снимков и проверок — варианты OpenVPN.

Снимок принимается атомарно (запись во временный файл и переименование). Итог опроса с ошибкой
(UNAVAILABLE, SCHEMA_CHANGED, RATE_LIMITED…) меняет только отметку о последней попытке.
Текущий снимок и архив защищены SHA-256. Архив используется для истории; допуск читает
только текущий снимок. Ссылки и контрольные суммы остаются в приватном кеше.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path

from ..model import blocked_server_name
from ..paths import Paths, atomic_write_bytes, atomic_write_json, atomic_write_text, file_lock
from .models import Backend, ProviderResult, Status, Variant
from .providers import MAX_LIST_VARIANTS, MAX_ROWS, PROVIDERS

KEEP_SNAPSHOTS = 3
SNAPSHOT_SHA256 = "snapshot_sha256"
ACCEPTED = (Status.SUCCESS, Status.PARTIAL)
SOURCE_LEASE = 24 * 3600.0
MAX_CARRIED_VARIANTS = max(MAX_LIST_VARIANTS, MAX_ROWS)
MAX_CREDENTIAL_EXPIRIES = 2 * MAX_CARRIED_VARIANTS
KNOWN_BACKENDS = frozenset(str(item) for item in Backend)
VARIANT_ID_RE = re.compile(r"[0-9a-f]{32}")


def root(paths: Paths) -> Path:
    return paths.var / "freepool"


def _read(path: Path, *, strict: bool = False) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        if strict:
            raise
        return {}
    if strict and not isinstance(value, dict):
        raise ValueError("файл кеша пула должен содержать JSON-объект")
    return value if isinstance(value, dict) else {}


def _snapshot_sha256(snapshot: dict) -> str:
    # Сведения о последней попытке отдельно от принятого каталога.
    # Старый XGW тоже обновляет last_attempt при 429, сохраняя принятые поля.
    payload = {key: value for key, value in snapshot.items()
               if key not in (SNAPSHOT_SHA256, "last_attempt")}
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _decode_snapshot(text: str) -> dict:
    snapshot = json.loads(text)
    if not isinstance(snapshot, dict):
        raise ValueError("файл кеша пула должен содержать JSON-объект")
    if SNAPSHOT_SHA256 in snapshot and snapshot[SNAPSHOT_SHA256] != _snapshot_sha256(snapshot):
        raise ValueError("контрольная сумма снимка FreePool не совпала")
    return snapshot


def _read_snapshot(path: Path) -> dict:
    try:
        return _decode_snapshot(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def _write_snapshot(path: Path, snapshot: dict) -> None:
    # Существующий SHA уже проверен при чтении. last_attempt в него не входит.
    if SNAPSHOT_SHA256 not in snapshot:
        snapshot = {**snapshot, SNAPSHOT_SHA256: _snapshot_sha256(snapshot)}
    payload = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
    atomic_write_text(path, payload + "\n", mode=0o600)


def variant_to_dict(variant: Variant) -> dict:
    data = asdict(variant)
    data["hints"] = [list(item) for item in variant.hints]
    data["extra"] = [list(item) for item in variant.extra]
    data["usage_policy"] = list(variant.usage_policy)
    return data


def variant_from_dict(data: object) -> Variant | None:
    """Вариант из снимка; None — не разобрать или бэкенда больше нет (OpenVPN до М2в)."""
    if not isinstance(data, dict) or str(data.get("backend") or "") not in KNOWN_BACKENDS:
        return None
    expiry = data.get("credential_expires_at", 0)
    try:
        return Variant(
            provider=data["provider"], backend=data["backend"], protocol=data["protocol"],
            host=data["host"], address=data["address"], port=int(data["port"]),
            transport=data["transport"], name=data["name"], country_hint=data["country_hint"],
            access=data.get("access", "free"),
            hints=tuple(tuple(item) for item in data.get("hints", ())),
            usage_policy=tuple(data.get("usage_policy", ())),
            outbound=data.get("outbound"), source_url=data.get("source_url", ""),
            extra=tuple(tuple(item) for item in data.get("extra", ())),
            singbox=data.get("singbox") if isinstance(data.get("singbox"), dict) else None,
            credential_expires_at=expiry if type(expiry) is int and expiry > 0 else 0,
        )
    except (KeyError, TypeError, ValueError):
        return None


def _timestamp(when: object) -> float | None:
    return when if type(when) in (int, float) and 0 < when < math.inf else None


def catalog_retrieved_at(snapshot: dict) -> float | None:
    """Время принятых данных. Последняя попытка и проверки серверов срок не продлевают."""
    return _timestamp(snapshot.get("retrieved_at"))


def catalog_fresh(retrieved_at: float | None, now: float) -> bool:
    return retrieved_at is not None and retrieved_at <= now and now - retrieved_at < SOURCE_LEASE


def _variant_dates(snapshot: dict, field: str) -> dict[str, float]:
    values = snapshot.get(field)
    if not isinstance(values, dict):
        return {}
    return {key: when for key, stamp in values.items()
            if VARIANT_ID_RE.fullmatch(key) and (when := _timestamp(stamp)) is not None}


class PoolStore:
    def __init__(self, paths: Paths, *, strict_reads: bool = False) -> None:
        self.dir = root(paths)
        self.strict_reads = strict_reads
        self._background_path = self.dir / "background.json"
        self._background_fspath = os.fspath(self._background_path)
        self._paused_cache: tuple[tuple[int, int, int], bool] | None = None

    def _ensure(self) -> None:
        (self.dir / "snapshots").mkdir(parents=True, exist_ok=True)
        self.dir.chmod(0o700)

    def background_paused(self) -> bool:
        try:
            info = os.stat(self._background_fspath)
        except OSError:
            return False
        stamp = (info.st_ino, info.st_mtime_ns, info.st_size)
        cached = self._paused_cache
        if cached is not None and cached[0] == stamp:
            return cached[1]
        paused = _read(self._background_path).get("paused")
        if type(paused) is bool:
            self._paused_cache = (stamp, paused)
        return paused is True

    def set_background_paused(self, paused: bool) -> None:
        if self.background_paused() != paused:
            self._ensure()
            atomic_write_json(self._background_path, {"paused": paused}, mode=0o600)
            self._paused_cache = None

    def refresh_requests(self) -> tuple[str, ...]:
        path = self.dir / "refresh-requests.json"
        requests = _read(path, strict=True).get("sources", [])
        if not isinstance(requests, list) or any(item not in PROVIDERS for item in requests):
            raise ValueError("неверная очередь источников бесплатного пула")
        return tuple(dict.fromkeys(requests))

    def set_refresh_requested(self, provider: str, pending: bool) -> bool:
        """Добавить или снять один запрос, не затрагивая очередь других источников."""
        if provider not in PROVIDERS:
            raise ValueError("неизвестный источник бесплатного пула")
        self._ensure()
        with file_lock(self.dir / "refresh-requests.lock", timeout=2, mode=0o600):
            requests = list(self.refresh_requests())
            if (provider in requests) == pending:
                return False
            if pending:
                requests.append(provider)
            else:
                requests.remove(provider)
            atomic_write_json(self.dir / "refresh-requests.json", {"sources": requests}, mode=0o600)
        return True

    def test_request(self) -> str | None:
        request = _read(self.dir / "test-request.json", strict=True)
        if not request:
            return None
        variant_id = request.get("id")
        if not isinstance(variant_id, str) or not VARIANT_ID_RE.fullmatch(variant_id):
            raise ValueError("неверный запрос проверки кандидата")
        return variant_id

    def queue_test(self, variant_id: str) -> bool:
        if not VARIANT_ID_RE.fullmatch(variant_id):
            raise ValueError("ожидается полный id кандидата")
        self._ensure()
        with file_lock(self.dir / "test-request.lock", timeout=2, mode=0o600):
            pending = self.test_request()
            if pending == variant_id:
                return False
            if pending is not None:
                raise ValueError("уже ожидает проверка другого кандидата")
            atomic_write_json(self.dir / "test-request.json", {"id": variant_id}, mode=0o600)
        return True

    def finish_test(self, variant_id: str) -> None:
        with file_lock(self.dir / "test-request.lock", timeout=2, mode=0o600):
            if self.test_request() == variant_id:
                atomic_write_json(self.dir / "test-request.json", {}, mode=0o600)

    # --- снимки ---------------------------------------------------------------------------

    def snapshot_path(self, provider: str, generation: int = 0) -> Path:
        suffix = f".{generation}" if generation else ""
        return self.dir / "snapshots" / f"{provider}{suffix}.json"

    def commit(
        self, result: ProviderResult, *, next_refresh_at: float | None = None, failures: int = 0,
    ) -> bool:
        """Принять итог опроса: SUCCESS/PARTIAL — новый снимок (прежние — со сдвигом номеров),
        иначе — только отметка об ошибке рядом с прежним. True — снимок заменён."""
        self._ensure()
        with file_lock(self.dir / "catalog.lock", mode=0o600):
            return self._commit(result, next_refresh_at, failures)

    def _commit(self, result: ProviderResult, next_refresh_at: float | None, failures: int) -> bool:
        status = {
            "status": str(result.status), "retrieved_at": result.retrieved_at,
            "detail": result.detail[:300], "rejected": result.rejected,
            "rejections": dict(list(result.rejections.items())[:20]),
        }
        if next_refresh_at is not None:
            status.update(next_refresh_at=next_refresh_at, failures=failures)
        current = self.snapshot_path(result.provider)
        accepted = result.status in ACCEPTED
        encoded = b""
        damaged = False
        try:
            if accepted:
                encoded = current.read_bytes()
                previous = _decode_snapshot(encoded.decode("utf-8"))
            else:
                previous = _read_snapshot(current)
        except FileNotFoundError:
            previous = {}
        except ValueError:
            previous = {}
            damaged = True
        when = _timestamp(result.retrieved_at)
        latest = catalog_retrieved_at(previous)
        if accepted and when is not None and latest is not None and when < latest:
            return False
        if not accepted:
            if not damaged:
                if previous.get("variants") is None:
                    previous = {"variants": []}
                _write_snapshot(current, {**previous, "last_attempt": status})
            return False
        credentials = self._archived_credentials(result.provider) if damaged else previous
        variants, expiries = self._credential_history(result, credentials)
        snapshot = {
            **status, "complete_response": result.complete_response,
            "authoritative": result.authoritative, "last_attempt": status,
            "variants": [variant_to_dict(variant) for variant in variants],
            **self._absence_evidence(result, previous),
        }
        if expiries:
            snapshot["credential_expiries"] = expiries
        if damaged:
            self._forget_checks(variants)
        elif previous:
            for generation in range(KEEP_SNAPSHOTS, 1, -1):
                older = self.snapshot_path(result.provider, generation - 1)
                if older.exists():
                    older.replace(self.snapshot_path(result.provider, generation))
            archive = self.snapshot_path(result.provider, 1)
            if SNAPSHOT_SHA256 in previous:
                atomic_write_bytes(archive, encoded, mode=0o600)
            else:
                _write_snapshot(archive, previous)
        _write_snapshot(current, snapshot)
        return True

    def _archived_credentials(self, provider: str) -> dict:
        # При восстановлении старые строки не становятся текущим каталогом.
        for generation in range(1, KEEP_SNAPSHOTS + 1):
            archive = self.snapshot(provider, generation, strict=False)
            if archive:
                return archive
        return {}

    def _forget_checks(self, variants: list[Variant]) -> None:
        keys = {variant.variant_id for variant in variants}
        self.discard_candidates(lambda key, _record: key in keys)

    def _credential_history(
        self, result: ProviderResult, previous: dict,
    ) -> tuple[list[Variant], dict[str, int]]:
        """Срок привязан к ключу. Частичная публикация может только сократить прежний срок."""
        dates = {key: int(stamp) for key, stamp in
                 _variant_dates(previous, "credential_expiries").items()}
        current = {}
        variants = []
        full = result.status == Status.SUCCESS and result.complete_response
        for variant in result.variants:
            key = variant.variant_id
            old = dates.get(key, 0)
            expiry = variant.credential_expires_at or old
            if old and not full:
                expiry = min(old, expiry)
            if expiry:
                current[key] = expiry
            variants.append(replace(variant, credential_expires_at=expiry))
        # Сначала сохраняем актуальные сроки, затем историю отсутствующих ключей.
        dates = {**current, **{key: value for key, value in dates.items() if key not in current}}
        return variants, dict(list(dates.items())[:MAX_CREDENTIAL_EXPIRIES])

    def _absence_evidence(self, result: ProviderResult, previous: dict) -> dict:
        """Два полных снимка разных опросов подтверждают снятие. Метки не содержат ссылок."""
        when = _timestamp(result.retrieved_at)
        first = _variant_dates(previous, "missing_since")
        withdrawn = _variant_dates(previous, "withdrawn")
        entries = self._entries(previous)
        seen = {variant.variant_id for variant in result.variants}
        for key in seen:
            first.pop(key, None)
            withdrawn.pop(key, None)
        last_poll = catalog_retrieved_at(previous)
        proves_absence = (result.status == Status.SUCCESS and result.complete_response
                          and result.authoritative and when is not None
                          and (last_poll is None or when > last_poll))
        if proves_absence:
            assert when is not None
            for key, missing_at in list(first.items()):
                if missing_at < when:
                    withdrawn[key] = when
                    del first[key]
            for variant, _ in entries:
                key = variant.variant_id
                if key not in seen and key not in withdrawn:
                    first.setdefault(key, when)

        carried = []
        for variant, last_seen in entries:
            key = variant.variant_id
            if key in seen or key in withdrawn or not catalog_fresh(last_seen, result.retrieved_at):
                continue
            seen.add(key)
            carried.append({**variant_to_dict(variant), "last_seen": last_seen})
        carried.sort(key=lambda row: row["last_seen"], reverse=True)
        evidence = {}
        if carried:
            evidence["carried_variants"] = carried[:MAX_CARRIED_VARIANTS]
        for field, dates in (("missing_since", first), ("withdrawn", withdrawn)):
            if dates:
                newest = sorted(dates, key=dates.__getitem__, reverse=True)[:MAX_CARRIED_VARIANTS]
                evidence[field] = {key: dates[key] for key in newest}
        return evidence

    def snapshot(self, provider: str, generation: int = 0, *, strict: bool | None = None) -> dict:
        strict = self.strict_reads if strict is None else strict
        try:
            return _read_snapshot(self.snapshot_path(provider, generation))
        except (OSError, ValueError):
            if strict:
                raise
            return {}

    def variants(self, provider: str) -> list[Variant]:
        return [variant for variant, _ in self._entries(self.snapshot(provider))]

    def withdrawn(self, provider: str) -> dict[str, float]:
        return _variant_dates(self.snapshot(provider), "withdrawn")

    def catalog(self, provider: str, now: float) -> list[tuple[Variant, bool]]:
        """Варианты и срок каждого из них по последней подтверждённой публикации."""
        return self.catalog_entries(self.snapshot(provider), now)

    def catalog_evidence(self, provider: str) -> list[tuple[Variant, float | None]]:
        """Варианты одного снимка и время публикации каждой строки."""
        return self._entries(self.snapshot(provider))

    def catalog_entries(self, snapshot: dict, now: float) -> list[tuple[Variant, bool]]:
        """Срок вариантов из уже прочитанного снимка."""
        return [(variant, catalog_fresh(last_seen, now))
                for variant, last_seen in self._entries(snapshot)]

    def _entries(self, snapshot: dict) -> list[tuple[Variant, float | None]]:
        retrieved_at = catalog_retrieved_at(snapshot)
        return [
            *((variant, retrieved_at) for variant, _ in self._decode_rows(snapshot, "variants")),
            *self._decode_rows(snapshot, "carried_variants"),
        ]

    def _decode_rows(self, snapshot: dict, key: str) -> list[tuple[Variant, float | None]]:
        items = snapshot.get(key, [])
        if self.strict_reads and not isinstance(items, list):
            raise ValueError("варианты в кеше пула должны быть JSON-массивом")
        if not isinstance(items, list):
            return []
        return [(variant, _timestamp(row.get("last_seen")))
                for row in items if (variant := variant_from_dict(row)) is not None
                and not blocked_server_name(variant.name)]

    def prune(self, keep: tuple[str, ...]) -> list[str]:
        """Удалить снимки источников не из keep (убранных из XGW); их имена."""
        removed: set[str] = set()
        for path in sorted((self.dir / "snapshots").glob("*.json")):
            provider = path.name.split(".", 1)[0]
            if provider not in keep:
                path.unlink()
                removed.add(provider)
        return sorted(removed)

    def retire_openvpn(self) -> list[str]:
        """Остатки OpenVPN (до вехи М2в): учётка VPNBook, профили, итоги проверок туннелей
        OpenVPN. Варианты OpenVPN в снимках не читаются (variant_from_dict), а со следующим
        опросом источника уходят и из файла. Что убрано — для журнала."""
        removed: list[str] = []
        secrets = self.dir / "secrets.json"
        if secrets.exists():
            secrets.unlink()
            removed.append("учётка VPNBook")
        profiles = self.dir / "profiles"
        if profiles.is_dir():
            shutil.rmtree(profiles)
            removed.append("профили OpenVPN")
        count = self.discard_candidates(
            lambda key, value: not key.startswith("_") and value.get("backend") == "openvpn",
        )
        if count:
            removed.append(f"итоги проверок OpenVPN ({count})")
        return removed

    # --- состояние проверок -----------------------------------------------------------------

    def candidates(self) -> dict[str, dict]:
        """Чтение одного атомарного снимка, в том числе из панели и CLI."""
        data = _read(self.dir / "candidates.json", strict=self.strict_reads)
        return {key: value for key, value in data.items() if isinstance(value, dict)}

    def save_candidates(self, data: dict[str, dict]) -> None:
        self._ensure()
        with file_lock(self.dir / "candidates.lock", mode=0o600):
            self._write_candidates(data)

    @contextmanager
    def edit_candidates(self) -> Iterator[dict[str, dict]]:
        """Обновить итог и журналы в одном снимке под общей блокировкой писателей."""
        self._ensure()
        with file_lock(self.dir / "candidates.lock", mode=0o600):
            state = self.candidates()
            yield state
            self._write_candidates(state)

    def discard_candidates(self, remove: Callable[[str, dict], bool]) -> int:
        if not (self.dir / "candidates.json").exists():
            return 0
        with file_lock(self.dir / "candidates.lock", mode=0o600):
            state = self.candidates()
            kept = {key: value for key, value in state.items() if not remove(key, value)}
            count = len(state) - len(kept)
            if count:
                self._write_candidates(kept)
            return count

    def _write_candidates(self, data: dict[str, dict]) -> None:
        atomic_write_json(self.dir / "candidates.json", data, mode=0o600)
