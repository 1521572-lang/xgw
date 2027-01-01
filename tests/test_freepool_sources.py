"""Контракт чтения каталогов FreePool для R50."""

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from xgw import actions, cli, fetch
from xgw import paths as path_module
from xgw.config import Config
from xgw.freepool import pool, providers, traffic
from xgw.freepool import store as storage
from xgw.freepool.models import Access, Backend, ProviderResult, Status, Variant
from xgw.freepool.store import SNAPSHOT_SHA256, SOURCE_LEASE, PoolStore
from xgw.paths import Paths, atomic_write_json


def test_sources_keeps_last_good_catalog_after_failed_refresh(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "gateway"))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text(
        '[free_pool]\nmode = "observe"\nproviders = ["vpngate", "vpnbook"]\n', encoding="utf-8"
    )
    store = PoolStore(paths)
    now = int(time.time())
    when = now - SOURCE_LEASE - 60
    variant = Variant(
        provider="vpngate", backend=Backend.SSTP, protocol="sstp", host="private.example",
        address="", port=443, transport="tcp", name="private", country_hint="NL",
        source_url="https://private.example/catalog?token=private",
    )
    paid = replace(variant, host="paid.example", access=Access.PAID)
    assert store.commit(ProviderResult("vpngate", Status.SUCCESS, [variant, paid], when))
    assert not store.commit(ProviderResult(
        "vpngate", Status.RATE_LIMITED, retrieved_at=now, detail="private refresh response",
    ))
    files = {file: file.read_bytes() for file in store.dir.rglob("*.json")}

    def unexpected_pool(*args, **kwargs):
        raise AssertionError("sources must not start a pool runtime")

    monkeypatch.setattr(pool, "FreePool", unexpected_pool)
    assert cli.main(["pool", "sources", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "mode": "observe",
        "sources": [
            {"id": "vpngate", "status": "RATE_LIMITED", "retrieved_at": when,
             "attempted_at": now, "variants": 2, "stale": True},
            {"id": "vpnbook", "status": "—", "retrieved_at": None, "attempted_at": None,
             "variants": 0, "stale": False},
        ],
    }
    assert cli.main(["pool", "sources"]) == 0
    text = capsys.readouterr().out
    assert "просит реже" in text and "список устарел" in text and "списка ещё нет" in text
    assert "private" not in text

    assert cli.main(["pool", "sources", "--json", "--leases"]) == 0
    expanded = capsys.readouterr().out
    assert json.loads(expanded) == {
        "mode": "observe",
        "sources": [
            {**payload["sources"][0], "leases": {"fresh": 0, "stale": 1}},
            {**payload["sources"][1], "leases": {"fresh": 0, "stale": 0}},
        ],
    }
    assert "private" not in expanded and "paid.example" not in expanded
    assert cli.main(["pool", "sources", "--leases"]) == 0
    assert "свежих записей 0 · просроченных записей 1" in capsys.readouterr().out
    assert {file: file.read_bytes() for file in store.dir.rglob("*.json")} == files
    assert not paths.db_file.exists()


@pytest.mark.parametrize(("status", "complete", "authoritative"), [
    (Status.PARTIAL, False, True),
    (Status.SUCCESS, True, False),
])
def test_catalog_lease_follows_each_variant_when_an_update_is_incomplete(
    tmp_path, status, complete, authoritative,
):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["igareck"]
    store = PoolStore(paths)
    now = 1_800_000_000.0
    old = Variant(
        provider="igareck", backend=Backend.XRAY, protocol="vless", host="",
        address="198.51.100.10", port=443, transport="tcp", name="fixture A", country_hint="DE",
    )
    visible = replace(old, address="198.51.100.11", name="fixture B")
    assert store.commit(ProviderResult("igareck", Status.SUCCESS, [old, visible], now, True, True))
    for hours in (1, 23):
        at = now + hours * 3600
        assert store.commit(
            ProviderResult("igareck", status, [visible], at, complete, authoritative),
        )
    end = now + SOURCE_LEASE
    assert not store.commit(ProviderResult("igareck", Status.RATE_LIMITED, retrieved_at=end))
    store = PoolStore(paths, strict_reads=True)
    snap = store.snapshot("igareck")
    assert [row["name"] for row in snap["variants"]] == ["fixture B"]
    assert [row["last_seen"] for row in snap["carried_variants"]] == [now]
    assert store.variants("igareck") == [visible, old]
    clock = [end - 1]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    assert set(v.variant_id for v in worker.next_checks(None)) == {
        old.variant_id, visible.variant_id,
    }
    clock[0] = end
    assert worker.next_checks(None) == [visible]
    assert worker.next_checks(1, requested=old.variant_id) == [old]
    [before] = pool.sources(cfg, paths, end - 1, leases=True)["sources"]
    [boundary] = pool.sources(cfg, paths, end, leases=True)["sources"]
    assert before["leases"] == {"fresh": 2, "stale": 0}
    assert boundary["leases"] == {"fresh": 1, "stale": 1}
    assert boundary["stale"] is False and boundary["variants"] == 1

    store.save_candidates({variant.variant_id: {
        "checked_at": end - 1, "verdict": "OK", "egress_country": "DE", "provider": "igareck",
    } for variant in (old, visible)})
    assert {item.variant.variant_id for item in traffic.admitted(cfg, paths, end - 1)} == {
        old.variant_id, visible.variant_id,
    }
    assert [item.variant for item in traffic.admitted(cfg, paths, end)] == [visible]
    report = traffic.candidate_report(cfg, paths, end)
    assert report["by_reason"] == {"eligible": 1, "catalog_stale": 1}
    assert pool.FreePool(cfg, paths, clock=lambda: end).summary()["ready"] == 1
    assert traffic.pin_gone(cfg, paths, old.variant_id) == ""

    assert store.commit(
        ProviderResult("igareck", status, [visible], end + 1, complete, authoritative),
    )
    assert store.variants("igareck") == [visible]
    assert store.commit(
        ProviderResult("igareck", status, [old, visible], end + 2, complete, authoritative),
    )
    assert traffic.candidate_report(cfg, paths, end + 2)["eligible"] == 2
    store.save_candidates({})
    clock[0] = end + 2
    assert {v.variant_id for v in worker.next_checks(None)} == {old.variant_id, visible.variant_id}
    [returned] = pool.sources(cfg, paths, clock[0], leases=True)["sources"]
    assert returned["leases"] == {"fresh": 2, "stale": 0}


def test_list_scheduler_skips_expired_exploration_and_probes_priority_variants(
    tmp_path, monkeypatch,
):
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.region = "EU"
    cfg.free_pool.providers = ["igareck"]
    cfg.free_pool.list_checks_per_step = 8
    now = 1_800_000_000.0
    paths = Paths(tmp_path)
    worker = pool.FreePool(cfg, paths, clock=lambda: now)
    first = Variant("igareck", Backend.XRAY, "vless", "", "192.0.2.10", 443, "tcp", "", "DE")
    urgent, member, requested, recovering, ignored = variants = [
        replace(first, port=port) for port in range(443, 448)
    ]
    result = ProviderResult("igareck", Status.SUCCESS, variants, now - SOURCE_LEASE)
    assert worker.store.commit(result)
    worker.members = frozenset({urgent.variant_id[:8], member.variant_id[:8]})
    worker.urgent = frozenset({urgent.variant_id[:8]})
    worker.store.save_candidates({recovering.variant_id: {
        "checked_at": now - 60, "verdict": "TIMEOUT",
        "recovery": {"failures": 1, "until": now, "country": "DE"},
    }})
    assert actions.request_pool_test(paths, cfg, requested.variant_id).ok
    assert worker.next_checks(None, requested=requested.variant_id) == variants[:-1]

    seen = []

    def check(variant, **_kwargs):
        seen.append(variant)
        return pool.probing.Outcome("TIMEOUT")

    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    monkeypatch.setattr(worker, "_check_proxy", check)
    assert worker.check_some(mark=None, xray_bin=None) == 4
    assert seen == variants[:-1]
    assert worker.store.test_request() is None
    assert ignored.variant_id not in worker.store.candidates()


def test_withdrawal_requires_two_distinct_complete_catalogs(tmp_path):
    paths = Paths(tmp_path)
    store = PoolStore(paths)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpnbook"]
    old = Variant("vpnbook", Backend.XRAY, "fixture", "", "198.51.100.10", 443, "tcp", "A", "DE")
    visible = replace(old, address="198.51.100.11", name="B")
    key = old.variant_id
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [old, visible], 100, True, True))
    store.save_candidates({key: {"checked_at": 200, "verdict": "OK", "egress_country": "DE"}})
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [visible], 200, True, True))
    assert store.snapshot("vpnbook")["missing_since"] == {key: 200}
    assert store.variants("vpnbook") == [visible, old]
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [visible], 200, True, True))
    assert not store.commit(ProviderResult("vpnbook", Status.SUCCESS, [visible], 190, True, True))
    assert not store.commit(ProviderResult("vpnbook", Status.RATE_LIMITED, retrieved_at=210))
    assert store.commit(ProviderResult("vpnbook", Status.PARTIAL, [visible], 220))
    store = PoolStore(paths)
    assert store.snapshot("vpnbook")["missing_since"] == {key: 200}
    assert not store.withdrawn("vpnbook")
    assert [item.variant for item in traffic.admitted(cfg, paths, 220)] == [old]
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [visible], 300, True, True))
    assert store.variants("vpnbook") == [visible]
    assert store.withdrawn("vpnbook") == {key: 300}
    assert traffic.admitted(cfg, paths, 300, members={key[:8]}) == []
    report = traffic.candidate_report(cfg, paths, 300, explain=True)
    assert report["found"] == 1 and report["withdrawn"] == {"vpnbook": 1}
    assert "WITHDRAWN" in traffic.render_candidate_report(report) and key not in str(report)
    assert "двумя полными каталогами" in traffic.pin_gone(cfg, paths, key)
    assert store.commit(ProviderResult("vpnbook", Status.PARTIAL, [old], 310))
    assert not store.withdrawn("vpnbook")
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [visible], 320, True, True))
    assert store.snapshot("vpnbook")["missing_since"] == {key: 320}
    assert not store.withdrawn("vpnbook")


def test_failed_catalog_write_keeps_current_snapshot(tmp_path, monkeypatch):
    store = PoolStore(Paths(tmp_path))
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=100))
    current = store.snapshot_path("vpnbook")
    original = current.read_bytes()
    write = storage.atomic_write_text

    def fail_current(path, payload, **kwargs):
        if path == current:
            assert current.read_bytes() == original
            raise OSError("fixture write failure")
        write(path, payload, **kwargs)

    monkeypatch.setattr(storage, "atomic_write_text", fail_current)
    with pytest.raises(OSError, match="fixture write failure"):
        store.commit(ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=200))
    assert current.read_bytes() == original


def test_snapshot_checksum_covers_payload_and_three_archives(tmp_path):
    store = PoolStore(Paths(tmp_path), strict_reads=True)
    for when in (100, 200, 300, 400, 500):
        assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=when))
    snapshots = [store.snapshot("vpnbook", generation) for generation in range(4)]
    assert [snap["retrieved_at"] for snap in snapshots] == [500, 400, 300, 200]
    assert len({snap[SNAPSHOT_SHA256] for snap in snapshots}) == 4
    path = store.snapshot_path("vpnbook")
    previous = snapshots[0]
    atomic_write_json(path, dict(reversed(list(previous.items()))), mode=0o600)
    assert store.snapshot("vpnbook") == previous
    assert not store.commit(ProviderResult("vpnbook", Status.RATE_LIMITED, retrieved_at=600))
    assert store.snapshot("vpnbook")[SNAPSHOT_SHA256] == previous[SNAPSHOT_SHA256]
    assert store.snapshot("vpnbook")["retrieved_at"] == 500
    assert store.snapshot("vpnbook", 1) == snapshots[1]


def test_catalog_writes_compact_json_and_rotates_verified_bytes(tmp_path, monkeypatch):
    store = PoolStore(Paths(tmp_path), strict_reads=True)
    variant = Variant(
        "vpnbook", Backend.SSTP, "sstp", "vpn.example", "", 443, "tcp", "Сервер", "DE",
    )
    current = store.snapshot_path("vpnbook")
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [variant], 100))
    assert current.stat().st_mode & 0o777 == 0o600
    assert len(current.read_bytes().splitlines()) == 1
    previous = store.snapshot("vpnbook")
    stamp = previous[SNAPSHOT_SHA256]
    checksum = storage._snapshot_sha256
    called = []

    def count(snapshot):
        called.append(snapshot["retrieved_at"])
        return checksum(snapshot)

    monkeypatch.setattr(storage, "_snapshot_sha256", count)
    assert not store.commit(ProviderResult("vpnbook", Status.RATE_LIMITED, retrieved_at=110))
    assert called == [100]
    failed = json.loads(current.read_bytes())
    assert failed[SNAPSHOT_SHA256] == stamp and failed["retrieved_at"] == 100
    assert failed["last_attempt"]["status"] == "RATE_LIMITED"
    # Even a predecessor written by an older, indented serializer is copied once verified.
    archived_bytes = json.dumps(failed, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    current.write_bytes(archived_bytes)
    called.clear()
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [variant], 120))
    assert called == [100, 120]
    archive = store.snapshot_path("vpnbook", 1)
    assert archive.read_bytes() == archived_bytes
    assert archive.stat().st_mode & 0o777 == 0o600
    assert store.variants("vpnbook") == [variant]


def test_candidate_update_keeps_concurrent_handshake_and_ledger(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    worker = pool.FreePool(Config(), paths, clock=lambda: 100.0)
    store = PoolStore(paths)
    store.save_candidates({"_ledger": {"items": [[90, 12]]}})
    waiting = threading.Event()
    try_lock = path_module._try_lock

    def watch_attempt(handle):
        try:
            try_lock(handle)
        except BlockingIOError:
            waiting.set()
            raise

    monkeypatch.setattr(path_module, "_try_lock", watch_attempt)
    with ThreadPoolExecutor(max_workers=1) as executor:
        with store.edit_candidates() as state:
            state["_ledger"]["items"].append([100, 34])
            task = executor.submit(worker._note_handshake, "vpngate")
            assert waiting.wait(5)
        task.result(timeout=5)

    assert store.candidates() == {
        "_ledger": {"items": [[90, 12], [100, 34]]},
        "_handshakes": {"items": [[100, "vpngate"]]},
    }
    assert (store.dir / "candidates.lock").stat().st_mode & 0o777 == 0o600


def test_concurrent_catalog_commit_rejects_an_older_poll_after_the_writer(tmp_path, monkeypatch):
    store = PoolStore(Paths(tmp_path))
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=100))
    current = store.snapshot_path("vpnbook")
    writing, waiting, release = threading.Event(), threading.Event(), threading.Event()
    write = storage.atomic_write_text
    try_lock = path_module._try_lock

    def wait_before_publish(path, payload, **kwargs):
        if path == current and json.loads(payload)["retrieved_at"] == 300:
            writing.set()
            assert release.wait(5)
        write(path, payload, **kwargs)

    def watch_attempt(handle):
        try:
            try_lock(handle)
        except BlockingIOError:
            waiting.set()
            raise

    monkeypatch.setattr(storage, "atomic_write_text", wait_before_publish)
    monkeypatch.setattr(path_module, "_try_lock", watch_attempt)
    newer = ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=300)
    older = ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=200)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(store.commit, newer)
        try:
            assert writing.wait(5)
            second = pool.submit(store.commit, older)
            assert waiting.wait(5)
        finally:
            release.set()
        assert first.result(timeout=5) and not second.result(timeout=5)
    assert store.snapshot("vpnbook")["retrieved_at"] == 300
    assert store.snapshot("vpnbook", 1)["retrieved_at"] == 100
    assert store.snapshot("vpnbook", 2) == {}


def test_legacy_snapshot_rotates_with_a_digest(tmp_path):
    store = PoolStore(Paths(tmp_path), strict_reads=True)
    path = store.snapshot_path("vpnbook")
    path.parent.mkdir(parents=True)
    atomic_write_json(path, {"retrieved_at": 100, "variants": []}, mode=0o600)
    assert SNAPSHOT_SHA256 not in store.snapshot("vpnbook")
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=200))
    assert SNAPSHOT_SHA256 in store.snapshot("vpnbook")
    history = store.snapshot("vpnbook", 1)
    assert history["retrieved_at"] == 100 and SNAPSHOT_SHA256 in history


@pytest.mark.parametrize("damage", ["digest_mismatch", "invalid_json"])
def test_corrupt_catalog_waits_for_refresh_and_new_checks(tmp_path, damage):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpnbook"]
    store = PoolStore(paths)
    source = "vpnbook"
    item = Variant(source, Backend.XRAY, "fixture", "", "198.51.100.10", 443, "tcp",
                   "private name", "DE", credential_expires_at=500)
    omitted = replace(item, address="198.51.100.11")
    for when in (100, 200, 300):
        accepted = ProviderResult(source, Status.SUCCESS, [item, omitted], when, True, True)
        assert store.commit(accepted)
    healthy = {"checked_at": 300, "verdict": "OK", "egress_country": "DE",
               "credential_expires_at": 500}
    store.save_candidates({item.variant_id: healthy, "_ledger": {"items": [[300, 99]]}})
    assert [entry.variant for entry in traffic.admitted(cfg, paths, 301)] == [item]
    current = store.snapshot_path(source)
    previous = store.snapshot(source)
    if damage == "invalid_json":
        current.write_bytes(b"{broken")
    else:
        previous["variants"][0]["credential_expires_at"] = 0
        atomic_write_json(current, previous, mode=0o600)
    invalid = current.read_bytes()
    archive_one = store.snapshot_path(source, 1)
    archive_one.write_bytes(b"{also broken")
    archives = [store.snapshot_path(source, index).read_bytes() for index in (1, 2)]

    assert traffic.admitted(cfg, paths, 302, members={item.variant_id[:8]}) == []
    with pytest.raises(ValueError):
        traffic.pin_gone(cfg, paths, item.variant_id)
    payload = pool.sources(cfg, paths, 302)
    [row] = payload["sources"]
    assert row["status"] == "CACHE_INVALID" and row["variants"] == 0
    assert "private" not in str(payload) and SNAPSHOT_SHA256 not in str(payload)
    expanded = pool.sources(cfg, paths, 302, leases=True)
    assert expanded["sources"] == [{**row, "leases": None}]
    assert "сроки публикаций недоступны" in pool.render_sources(expanded, 302)
    with pytest.raises(ValueError):
        traffic.candidate_report(cfg, paths, 302)
    assert not store.commit(ProviderResult(source, Status.RATE_LIMITED, retrieved_at=303))
    assert current.read_bytes() == invalid

    offered = replace(item, credential_expires_at=0)
    assert store.commit(ProviderResult(source, Status.PARTIAL, [offered], 304))
    assert [store.snapshot_path(source, index).read_bytes() for index in (1, 2)] == archives
    assert store.variants(source) == [item]  # срок из проверенного архива, прежних строк нет
    assert store.candidates() == {"_ledger": {"items": [[300, 99]]}}
    assert traffic.candidate_report(cfg, paths, 304)["by_reason"] == {"unchecked": 1}
    worker = pool.FreePool(cfg, paths, clock=lambda: 304)
    worker._record(item, pool.probing.Outcome("OK", 0.5, 60_000, "DE"))
    assert [entry.variant for entry in traffic.admitted(cfg, paths, 304)] == [item]


@pytest.mark.parametrize("incomplete", ["lines", "variants", "document", "parse"])
def test_list_without_full_parser_coverage_cannot_confirm_absence(monkeypatch, incomplete):
    link = "vless://c85694a2-d018-4f17-b86d-4a61b51bd438@198.51.100.10:443?security=tls&type=tcp"
    other = link.replace("100.10", "100.11")
    documents = [("fixture-a", f"{link}\n{other}")]
    if incomplete == "lines":
        monkeypatch.setattr(providers, "MAX_LIST_LINES", 1)
    elif incomplete == "variants":
        monkeypatch.setattr(providers, "MAX_LIST_VARIANTS", 1)
    elif incomplete == "document":
        documents.append(("fixture-b", "<html>missing inventory</html>"))
    else:
        documents.append(("fixture-b", f"{link}\nvless://broken"))
    result = providers.parse_link_list("igareck", documents, now=100)
    assert result.status is Status.PARTIAL and result.variants and not result.complete_response


def test_announced_credential_expiry_blocks_cached_and_applied_candidates(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["igareck"]
    clock = [1_800_000_000.0]
    expiry = int(clock[0] + 100)
    headers = {}
    urls = providers.LIST_URLS["igareck"]
    link = b"vless://c85694a2-d018-4f17-b86d-4a61b51bd438@198.51.100.10:443?security=tls&type=tcp"

    def fetcher(url, **_):
        value = headers.get(url, 0)
        if value == 429:
            return fetch.FetchResult(429, {}, b"", url)
        return fetch.FetchResult(200, {"subscription-userinfo": f"expire={value}"}, link, url)

    def worker_at_clock():
        return pool.FreePool(
            cfg, paths, clock=lambda: clock[0], fetcher=fetcher, sleep=lambda _: None,
        )

    def refresh(worker):
        [result] = worker.refresh_due(via=None, mark=None, force=True)
        return result

    headers.update({urls[0]: expiry + 200, urls[1]: expiry})
    worker = worker_at_clock()
    assert refresh(worker).status == Status.SUCCESS
    [variant] = worker.variants()
    assert variant.credential_expires_at == expiry
    key = variant.variant_id
    good = pool.probing.Outcome("OK", 1.0, 600_000, "DE")
    worker._record(variant, good)
    assert traffic.admitted(cfg, paths, expiry - 1)
    worker.store.queue_test(key)
    clock[0] = float(expiry)
    assert worker.next_checks(None, requested=key) == [] and worker.store.test_request() is None
    assert traffic.admitted(cfg, paths, clock[0], members={key[:8]}) == []
    assert traffic.candidate_report(cfg, paths, clock[0])["by_reason"] == {"credentials_expired": 1}
    assert worker.summary()["ready"] == 0
    assert "истёк" in traffic.pin_gone(cfg, paths, key, now=clock[0])
    monkeypatch.setattr(actions.time, "time", lambda: clock[0])
    assert actions.request_pool_test(paths, cfg, key).code == 2

    worker = worker_at_clock()
    clock[0] += 1
    headers.update({urls[0]: expiry + 200, urls[1]: 429})
    assert refresh(worker).status == Status.PARTIAL
    assert worker.variants()[0].credential_expires_at == expiry
    clock[0] += 1
    headers.clear()
    assert refresh(worker).status == Status.SUCCESS
    assert worker.variants()[0].credential_expires_at == expiry
    clock[0] += 1
    headers.update({urls[0]: expiry + 200, urls[1]: expiry + 200})
    assert refresh(worker).status == Status.SUCCESS
    [renewed] = worker.variants()
    assert renewed.variant_id == key and renewed.credential_expires_at == expiry + 200
    assert traffic.candidate_report(cfg, paths, clock[0])["by_reason"] == {"credentials_recheck": 1}
    assert worker.next_checks(None) == [renewed]
    worker._record(renewed, good)
    assert traffic.admitted(cfg, paths, clock[0])
