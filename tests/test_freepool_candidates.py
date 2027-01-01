"""Контракт R50 для объяснения допуска по сохранённой проверке выхода."""

import json
import time
from dataclasses import replace

import pytest

from xgw import cli, config, fetch
from xgw.freepool import pool, probe, traffic
from xgw.freepool.models import Access, Backend, ProviderResult, Status, Variant
from xgw.freepool.store import SOURCE_LEASE, PoolStore
from xgw.paths import Paths
from xgw.watch import checks, scan


@pytest.fixture()
def cache(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text(
        '[free_pool]\nmode = "observe"\nregion = "US"\nregion_policy = "preferred"\n'
        'fallback_regions = ["EU"]\nproviders = ["mahdibland"]\n',
        encoding="utf-8",
    )
    return paths, PoolStore(paths)


def test_candidates_explain_uses_cached_egress_and_strict_region(cache, capsys):
    paths, store = cache
    now = time.time()
    cases = [
        ("US", "OK", 600, Backend.XRAY, Access.FREE, True),
        ("CY", "SLOW", 600, Backend.SINGBOX, Access.FREE, True),
        ("DE", "OK", traffic.FRESH + 300, Backend.XRAY, Access.FREE, True),
        ("DE", "TIMEOUT", traffic.FRESH + 600, Backend.XRAY, Access.FREE, True),
        ("DE", "OK", None, Backend.XRAY, Access.FREE, True),
        ("DE", "OK", 600, Backend.SSTP, Access.FREE, True),
        ("DE", "OK", 600, Backend.XRAY, Access.FREE, False),
        ("private.example", "OK", 600, Backend.XRAY, Access.FREE, True),
        ("DE", "OK", 600, Backend.XRAY, Access.PAID, True),
    ]
    variants, records = [], {}
    for slot, (country, verdict, age, backend, access, literal) in enumerate(cases, 1):
        variant = Variant(
            provider="mahdibland", backend=backend, protocol="fixture", host="private.example",
            address=f"198.51.100.{slot}" if literal else "", port=443 + slot, transport="tcp",
            name="private", country_hint="DE", access=access,
        )
        variants.append(variant)
        if age is not None:
            records[variant.variant_id] = {
                "checked_at": now - age, "egress_country": country, "verdict": verdict,
                "error": "private error",
            }
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants, now))
    store.save_candidates(records)
    before = {file: file.read_bytes() for file in store.dir.rglob("*.json")}

    assert cli.main(["pool", "candidates", "--region", "EU", "--explain", "--json"]) == 0
    output = capsys.readouterr().out
    report = json.loads(output)
    assert (report["region_policy"], report["regions"], report["eligible"], report["found"]) == (
        "strict", ["EU"], 1, 8,
    )
    assert report["by_reason"] == {
        "eligible": 1, "outside_region": 1, "egress_unverified": 1, "stale_check": 1,
        "check_failed": 1,
        "unchecked": 1, "unsupported_backend": 1, "no_ipv4": 1,
    }
    assert {"source": "mahdibland", "reason": "eligible", "country": "CY", "count": 1} in (
        report["groups"]
    )
    assert report["failed_checks"] == [
        {"source": "mahdibland", "backend": "xray", "verdict": "TIMEOUT", "stage": "unknown",
         "phase": "unknown", "kind": "unknown", "http_status": 0, "stale": True, "count": 1},
    ]
    assert "private" not in output and not any(row.variant_id in output for row in variants)
    assert cli.main(["pool", "candidates"]) == 0
    assert "пригодны к добавлению 2" in capsys.readouterr().out

    cfg, _ = config.load(paths.config_file)
    current = traffic.candidate_report(cfg, paths, now)
    assert current["eligible"] == len(traffic.admitted(cfg, paths, now)) == 2
    cfg.free_pool.mode = "off"
    assert traffic.candidate_report(cfg, paths, now)["by_reason"] == {"pool_off": 8}
    assert {file: file.read_bytes() for file in store.dir.rglob("*.json")} == before


def test_candidates_distinguishes_empty_and_unreadable_cache(cache, capsys):
    paths, store = cache
    assert cli.main(["pool", "candidates", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["found"] == 0
    assert not paths.var.exists()

    store.dir.mkdir(parents=True)
    (store.dir / "candidates.json").write_text("broken", encoding="utf-8")
    assert cli.main(["pool", "candidates", "--json"]) == 1
    result = capsys.readouterr()
    assert not result.out and "не удалось прочитать кеш" in result.err


def test_horizons_count_only_currently_eligible_candidates_and_explain_losses(
    cache, monkeypatch, capsys,
):
    _, store = cache
    now = int(time.time())
    monkeypatch.setattr(cli.time, "time", lambda: now)
    expiry = now + 1200
    variants = [
        Variant("mahdibland", Backend.XRAY, "vless", "", f"198.51.100.{slot}",
                443, "tcp", "private", "US", credential_expires_at=expiry if slot == 2 else 0)
        for slot in range(1, 6)
    ]
    first, _, old_check, old_geo, rejected = variants
    assert store.commit(ProviderResult(
        "mahdibland", Status.SUCCESS, [first], now - SOURCE_LEASE + 3600,
        complete_response=True, authoritative=True,
    ))
    assert store.commit(ProviderResult(
        "mahdibland", Status.PARTIAL, variants[1:], now - 120,
    ))
    records = {
        item.variant_id: {"checked_at": now - 120, "verdict": "OK", "egress_country": "US",
                          "credential_expires_at": item.credential_expires_at}
        for item in variants
    }
    records[old_check.variant_id]["checked_at"] = now - traffic.FRESH + 120
    records[old_geo.variant_id]["geo_checked_at"] = now - 6 * 3600 + 600
    records[rejected.variant_id]["egress_country"] = "AU"
    store.save_candidates(records)
    before = {path: path.read_bytes() for path in store.dir.rglob("*.json")}

    base = ["pool", "candidates", "--json"]
    assert cli.main(base) == 0
    plain = json.loads(capsys.readouterr().out)
    args = [item for horizon in (60, 20, 2, 2) for item in ("--horizon-minutes", str(horizon))]
    assert cli.main([*base, *args]) == 0
    raw = capsys.readouterr().out
    expanded = json.loads(raw)
    assert expanded.pop("admission_horizons") == [
        {"minutes": 2, "eligible": 4, "lost_by_reason": {}},
        {"minutes": 20, "eligible": 1, "lost_by_reason": {
            "credentials_expired": 1, "region_evidence_expired": 1, "stale_check": 1,
        }},
        {"minutes": 60, "eligible": 0, "lost_by_reason": {
            "catalog_stale": 1, "credentials_expired": 1,
            "region_evidence_expired": 1, "stale_check": 1,
        }},
    ]
    assert plain == expanded and plain["eligible"] == 4
    assert all(row.variant_id not in raw and row.address not in raw for row in variants)
    assert {path: path.read_bytes() for path in store.dir.rglob("*.json")} == before
    assert cli.main([*base, "--horizon-minutes", "0"]) == 2
    assert "--horizon-minutes" in capsys.readouterr().err


@pytest.mark.parametrize("bad_stamp", ["damaged", True, "nan", "inf", "future"])
def test_invalid_check_time_does_not_block_recovery_or_drop_a_pin(cache, bad_stamp):
    paths, store = cache
    now = time.time()
    cfg, _ = config.load(paths.config_file)
    variant = Variant(
        "mahdibland", Backend.XRAY, "vless", "", "198.51.100.25", 443, "tcp", "private", "US",
    )
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, [variant], now - 60))
    store.save_candidates({variant.variant_id: {
        "checked_at": now + 600 if bad_stamp == "future" else bad_stamp,
        "geo_checked_at": now - 100, "egress_country": "US", "verdict": "OK",
        "recovery": {"until": now + 3600, "country": "US", "failures": 3},
    }})

    worker = pool.FreePool(cfg, paths, clock=lambda: now)
    assert traffic.candidate_report(cfg, paths, now)["by_reason"] == {"unchecked": 1}
    assert traffic.admitted(cfg, paths, now) == []
    assert traffic.pin_gone(cfg, paths, variant.variant_id, now=now) == ""
    assert worker.next_checks(1) == [variant]
    assert worker.summary()["checked"] == worker.summary()["ready"] == 0
    [row] = pool.server_rows(cfg, paths, now)
    assert row["checked_at"] is None and not row["verdict"]
    worker._record(variant, probe.Outcome("OK", egress_country="US"))
    assert traffic.candidate_report(cfg, paths, now)["eligible"] == 1


def test_device_pilot_distinguishes_cached_eligibility_from_an_active_route(cache, capsys):
    paths, store = cache
    with paths.config_file.open("a", encoding="utf-8") as config_file:
        config_file.write('\n[network]\nlan_if = "lan0"\nlan_address = "192.168.50.1/24"\n')
    now = time.time()
    status = {
        "daemon": True, "updated": now, "xray": {"ok": True},
        "capture": {"mode": "on", "loaded": True, "blocked": False},
        "free_pool": {"mode": "observe"},
    }
    paths.run.mkdir(parents=True)
    paths.status_file.write_text(json.dumps(status), encoding="utf-8")
    variant = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="fixture", host="private.example",
        address="198.51.100.15", port=443, transport="tcp", name="private", country_hint="US",
    )
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, [variant], now))

    args = ["pool", "candidates", "--json"]
    assert cli.main([*args, "--pilot"]) == 0
    pilot = json.loads(capsys.readouterr().out)["pilot"]
    assert (pilot["ready_for_device"], pilot["cached_eligible"], pilot["reason"]) == (
        False, 0, "no_cached_candidate",
    )
    store.save_candidates({
        variant.variant_id: {"checked_at": now, "egress_country": "US", "verdict": "OK"},
    })
    before = {file: file.read_bytes() for file in store.dir.rglob("*.json")}
    assert cli.main(args) == 0
    plain = json.loads(capsys.readouterr().out)
    assert cli.main([*args, "--pilot"]) == 0
    output = capsys.readouterr().out
    expanded = json.loads(output)
    pilot = expanded.pop("pilot")
    assert expanded == plain
    assert pilot == {
        "ready_for_device": True, "cached_eligible": 1, "reason": "ready_for_device",
        "route": {"mode": "observe", "scope": "none", "assigned_devices": 0,
                  "live_exits": 0, "ready": False, "reason": "traffic_unassigned"},
    }
    assert "private" not in output and variant.address not in output
    assert variant.variant_id not in output
    assert {file: file.read_bytes() for file in store.dir.rglob("*.json")} == before

    assert cli.main(["pool", "candidates", "--pilot"]) == 2
    assert cli.main([*args, "--pilot", "--region", "EU"]) == 2
    assert capsys.readouterr().err.count("--pilot требует --json") == 2


def test_probe_failure_metadata_is_recorded_and_rendered(cache, monkeypatch, capsys):
    paths, store = cache
    cfg, _ = config.load(paths.config_file)
    now = time.time()
    variant = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="fixture", host="private.example",
        address="198.51.100.22", port=443, transport="tcp", name="private", country_hint="DE",
    )
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, [variant], now))
    monkeypatch.setattr(
        scan, "http_get_via_proxy",
        lambda *args, **kwargs: checks.DownloadResult(
            ok=False, kind="http", status=503, phase="headers", error="private response",
        ),
    )
    outcome = probe._probe(1, "", cfg)
    pool.FreePool(cfg, paths, clock=lambda: now)._record(variant, outcome)

    assert cli.main(["pool", "candidates", "--explain", "--json"]) == 0
    output = capsys.readouterr().out
    assert "private" not in output
    assert json.loads(output)["failed_checks"] == [
        {"source": "mahdibland", "backend": "xray", "verdict": "CONNECT_FAIL",
         "stage": "download", "phase": "headers", "kind": "http", "http_status": 503,
         "stale": False, "count": 1},
    ]

    record = store.candidates()[variant.variant_id]
    store.save_candidates({variant.variant_id: {
        **record, "verdict": "private", "stage": "private", "probe_phase": "private",
        "probe_kind": "private", "http_status": True,
    }})
    [group] = traffic.candidate_report(cfg, paths, now, explain=True)["failed_checks"]
    assert (group["verdict"], group["stage"], group["phase"], group["kind"]) == ("unknown",) * 4
    assert group["http_status"] == 0


def test_core_stop_failure_keeps_traffic_and_explains_rejection(cache):
    paths, store = cache
    cfg, _ = config.load(paths.config_file)
    now = time.time()
    variant = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="vless", host="",
        address="198.51.100.22", port=443, transport="tcp", name="fixture", country_hint="DE",
    )
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, [variant], now))
    worker = pool.FreePool(cfg, paths, clock=lambda: now)
    worker._record(variant, probe.Outcome("UNTESTED", bytes_used=17, stage="core_stop"))
    saved = store.candidates()
    assert saved["_list_ledger"]["items"] == [[now, 17]]
    assert saved[variant.variant_id]["verdict"] == "UNTESTED"
    [group] = traffic.candidate_report(cfg, paths, now, explain=True)["failed_checks"]
    assert (group["stage"], group["verdict"], group["count"]) == ("core_stop", "UNTESTED", 1)


def test_candidates_show_timeout_phases_for_recent_cached_checks(cache, capsys):
    paths, store = cache
    now = int(time.time())
    since = now - 60
    cases = [
        (since - 1, "TIMEOUT", "", Backend.XRAY, Access.FREE),
        (since, "TIMEOUT", "tls", Backend.XRAY, Access.FREE),
        (since + 1, "TIMEOUT", "private value", Backend.SINGBOX, Access.FREE),
        (now, "OK", "", Backend.XRAY, Access.FREE),
        (now + 86400, "TIMEOUT", "body", Backend.XRAY, Access.FREE),
        (since, "TIMEOUT", "body", Backend.XRAY, Access.PAID),
        ("invalid", "TIMEOUT", "connect", Backend.XRAY, Access.FREE),
    ]
    variants, records = [], {}
    for index, (stamp, verdict, phase, backend, access) in enumerate(cases, 1):
        variant = Variant(
            provider="mahdibland", backend=backend, protocol="fixture", host="private.example",
            address=f"198.51.100.{index}", port=443, transport="tcp",
            name="private", country_hint="DE", access=access,
        )
        variants.append(variant)
        records[variant.variant_id] = {
            "checked_at": stamp, "verdict": verdict, "probe_phase": phase,
            "stage": "download", "error": "private error",
        }
        if index == 2:
            records[variant.variant_id]["check_phase_schema"] = 1
        if index == 3:
            records[variant.variant_id]["check_phase_schema"] = True
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants, now))
    store.save_candidates(records)
    before = {file: file.read_bytes() for file in store.dir.rglob("*.json")}
    assert cli.main(["pool", "candidates", "--explain", "--json"]) == 0
    original = json.loads(capsys.readouterr().out)

    command = ["pool", "candidates", "--explain", "--checked-since", str(since)]
    assert cli.main([*command, "--json"]) == 0
    output = capsys.readouterr().out
    assert "private" not in output and not any(row.variant_id in output for row in variants)
    report = json.loads(output)
    window = report.pop("check_window")
    assert report == original
    assert window == {
        "since": since, "checked": 3, "timeouts": 2, "check_phase_schema": 1,
        "schema_records": 1,
        "by_backend": [
            {"backend": "sing-box", "checked": 1, "timeouts": 1, "known_phase_timeouts": 0,
             "schema_records": 0},
            {"backend": "xray", "checked": 2, "timeouts": 1, "known_phase_timeouts": 1,
             "schema_records": 1},
        ],
        "by_protocol": [
            {"backend": "sing-box", "protocol": "unknown", "checked": 1, "timeouts": 1},
            {"backend": "xray", "protocol": "unknown", "checked": 2, "timeouts": 1},
        ],
        "endpoints_by_backend": [
            {"backend": "sing-box", "checked_endpoints": 1, "endpoints_with_timeout": 1,
             "endpoints_all_timeouts": 1, "checked_variants_without_endpoint": 0},
            {"backend": "xray", "checked_endpoints": 2, "endpoints_with_timeout": 1,
             "endpoints_all_timeouts": 1, "checked_variants_without_endpoint": 0},
        ],
        "timeout_groups": [
            {"backend": "sing-box", "stage": "download", "phase": "unknown", "count": 1},
            {"backend": "xray", "stage": "download", "phase": "tls", "count": 1},
        ],
    }
    assert cli.main(command) == 0
    rendered = capsys.readouterr().out
    assert "таймаутов 2" in rendered
    assert "xray · таймаутов 1 из 2" in rendered

    cfg, _ = config.load(paths.config_file)
    cfg.free_pool.mode = "off"
    paused = traffic.candidate_report(cfg, paths, now, checked_since=since)
    assert paused["check_window"] == window
    assert paused["eligible"] == 0
    assert traffic.candidate_report(cfg, paths, now, checked_since=now)["check_window"] == {
        "since": now, "checked": 1, "timeouts": 0, "timeout_groups": [],
        "check_phase_schema": 1, "schema_records": 0,
        "by_backend": [
            {"backend": "xray", "checked": 1, "timeouts": 0, "known_phase_timeouts": 0,
             "schema_records": 0},
        ],
        "by_protocol": [
            {"backend": "xray", "protocol": "unknown", "checked": 1, "timeouts": 0},
        ],
        "endpoints_by_backend": [
            {"backend": "xray", "checked_endpoints": 1, "endpoints_with_timeout": 0,
             "endpoints_all_timeouts": 0, "checked_variants_without_endpoint": 0},
        ],
    }
    assert {file: file.read_bytes() for file in store.dir.rglob("*.json")} == before


def test_candidates_count_endpoints_across_sources_without_leaking_catalog_fields(cache):
    paths, store = cache
    cfg, _ = config.load(paths.config_file)
    cfg.free_pool.providers = ["mahdibland", "igareck"]
    now = int(time.time())
    first = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="vless", host="Private.Example.",
        address="", port=443, transport="tcp", name="private", country_hint="DE",
    )
    success = replace(first, provider="igareck", protocol="vmess", host="private.example")
    variants = [
        first,
        replace(first, transport="udp"),
        replace(first, port=444, protocol="private protocol"),
        replace(first, host=""),
    ]
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants, now))
    assert store.commit(ProviderResult("igareck", Status.SUCCESS, [success], now))
    verdicts = ("TIMEOUT", "TIMEOUT", "CONNECT_FAIL", "TIMEOUT")
    records = {variant.variant_id: {"checked_at": now, "verdict": verdict}
               for variant, verdict in zip(variants, verdicts, strict=True)}
    records[success.variant_id] = {"checked_at": now - 60, "verdict": "OK"}
    store.save_candidates(records)

    report = traffic.candidate_report(cfg, paths, now, checked_since=now - 60)
    window = report["check_window"]
    assert window["by_protocol"] == [
        {"backend": "xray", "protocol": "unknown", "checked": 1, "timeouts": 0},
        {"backend": "xray", "protocol": "vless", "checked": 3, "timeouts": 3},
        {"backend": "xray", "protocol": "vmess", "checked": 1, "timeouts": 0},
    ]
    assert window["endpoints_by_backend"] == [
        {"backend": "xray", "checked_endpoints": 3, "endpoints_with_timeout": 2,
         "endpoints_all_timeouts": 1, "checked_variants_without_endpoint": 1},
    ]
    recent = traffic.candidate_report(cfg, paths, now, checked_since=now)["check_window"]
    assert recent["endpoints_by_backend"][0]["endpoints_all_timeouts"] == 2
    assert "private" not in json.dumps(report).lower()
    rendered = traffic.render_candidate_report(report)
    assert "xray · vless · таймаутов 3 из 3" in rendered
    assert "адресов с таймаутом 2 из 3" in rendered


@pytest.mark.parametrize("stamp", ["0", "999999999999"])
def test_candidates_reject_invalid_check_window(cache, capsys, stamp):
    assert cli.main(["pool", "candidates", "--checked-since", stamp]) == 2
    result = capsys.readouterr()
    assert not result.out and "--checked-since" in result.err


def test_freepool_saves_tls_timeout_timing_from_probe(cache, monkeypatch):
    paths, store = cache
    cfg, _ = config.load(paths.config_file)
    variant = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="vless",
        host="", address="198.51.100.25", port=443, transport="tcp",
        name="fixture", country_hint="US",
    )
    timing = checks.TLSWait("total", 5500, 2500, 2500, tcp_sent_bytes=517, tcp_received_bytes=0)
    monkeypatch.setattr(
        scan, "http_get_via_proxy",
        lambda *args, **kwargs: checks.DownloadResult(
            ok=False, kind="timeout", phase="tls", tls_wait=timing,
        ),
    )
    outcome = probe._probe(1234, "", cfg)
    assert outcome.verdict == "TIMEOUT" and outcome.tls_wait == timing
    pool.FreePool(cfg, paths)._record(variant, outcome)
    assert store.candidates()[variant.variant_id]["tls_wait"] == {
        "limit": "total", "pre_tls_ms": 5500, "budget_ms": 2500, "wait_ms": 2500,
        "tcp_sent_bytes": 517, "tcp_received_bytes": 0,
    }


def test_tls_timing_window_keeps_missing_counters_and_legacy_records_distinct(cache, capsys):
    _paths, store = cache
    now = int(time.time())
    since = now - 60
    timing = {"limit": "handshake", "pre_tls_ms": 73, "budget_ms": 15000, "wait_ms": 15016,
              "tcp_sent_bytes": 517, "tcp_received_bytes": 0}
    base = {"checked_at": since, "verdict": "TIMEOUT", "stage": "download", "probe_phase": "tls"}
    cases = [
        (Backend.XRAY, {**base, "tls_wait": timing}),
        (Backend.XRAY, {**base, "tls_wait": {**timing, "limit": "total", "wait_ms": 10000,
                                           "tcp_received_bytes": 6}}),
        (Backend.XRAY, {**base, "tls_wait": {**timing, "limit": "before_handshake",
                                           "budget_ms": 0, "wait_ms": 0}}),
        (Backend.XRAY, {**base, "tls_wait": {**timing, "wait_ms": True}}),
        (Backend.XRAY, base),
        (Backend.XRAY, {**base, "checked_at": since - 1, "tls_wait": timing}),
        (Backend.XRAY, {**base, "probe_phase": "proxy_connect", "tls_wait": timing}),
        (Backend.SINGBOX, {**base, "tls_wait": {**timing, "tcp_received_bytes": None}}),
    ]
    variants, records = [], {}
    for offset, (backend, record) in enumerate(cases, 1):
        variant = Variant(
            "mahdibland", backend, "vless", "", f"198.51.100.{offset}", 443, "tcp", "private", "US",
        )
        variants.append(variant)
        records[variant.variant_id] = {**record, "error": "private"}
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants, now))
    store.save_candidates(records)

    command = ["pool", "candidates", "--checked-since", str(since)]
    assert cli.main([*command, "--json"]) == 0
    plain = json.loads(capsys.readouterr().out)
    assert cli.main([*command, "--tls-timing", "--json"]) == 0
    output = capsys.readouterr().out
    report = json.loads(output)
    singbox, xray = report["check_window"].pop("tls_timeouts")
    assert report == plain and "private" not in output
    assert xray["backend"] == "xray" and xray["timeouts"] == 5
    assert (xray["timing_records"], xray["missing_timing"], xray["invalid_timing"]) == (3, 1, 1)
    assert xray["limits"] == {"handshake": 1, "total": 1, "before_handshake": 1}
    assert xray["milliseconds"]["wait_ms"] == {"min": 0, "median": 10000, "max": 15016}
    assert (xray["tcp_observed"], xray["tcp_sent_no_receive"], xray["tcp_received"]) == (2, 1, 1)
    assert singbox["backend"] == "sing-box" and singbox["timing_records"] == 1
    assert singbox["tcp_observed"] == singbox["tcp_received"] == 0

    assert cli.main([*command, "--tls-timing"]) == 0
    assert "TLS: замеров 3 из 5" in capsys.readouterr().out
    assert cli.main(["pool", "candidates", "--tls-timing"]) == 2
    assert "--tls-timing требует --checked-since" in capsys.readouterr().err


def test_freepool_saves_timeout_waiting_for_connect_reply(cache, monkeypatch):
    paths, store = cache
    cfg, _ = config.load(paths.config_file)
    now = int(time.time())
    variant = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="fixture", host="",
        address="198.51.100.25", port=443, transport="tcp", name="fixture", country_hint="US",
    )
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, [variant], now))

    def timed_out(*_args, **_kwargs):
        raise fetch.ProxyConnectTimeout("fixture")

    monkeypatch.setattr(fetch, "open_tunnel", timed_out)
    outcome = probe._probe(1, "", cfg)
    assert (outcome.verdict, outcome.stage, outcome.probe_kind, outcome.probe_phase) == (
        "TIMEOUT", "download", "timeout", "proxy_connect",
    )
    store.save_candidates({
        variant.variant_id: {"checked_at": now - 60, "verdict": "OK", "egress_country": "US"},
    })
    worker = pool.FreePool(cfg, paths, clock=lambda: now)
    worker._record(variant, outcome)
    saved = store.candidates()[variant.variant_id]
    assert "recovery" not in saved and saved["check_phase_schema"] == 1
    assert worker.summary()["check_phase_schema"] == 1
    report = traffic.candidate_report(cfg, paths, now, checked_since=now)
    assert report["check_window"]["schema_records"] == 1
    assert report["check_window"]["timeout_groups"] == [
        {"backend": "xray", "stage": "download", "phase": "proxy_connect", "count": 1},
    ]
