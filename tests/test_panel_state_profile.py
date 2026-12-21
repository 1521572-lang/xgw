"""Exercise the full dashboard profiler using only disposable fixtures."""

import json
import os
import sqlite3
from contextlib import closing
from types import SimpleNamespace

import pytest

from docs.helpers import panel_sqlite_profile as pairs
from docs.helpers import panel_state_profile as state
from xgw.store import Store
from xgw.watch.panel import Panel


def _fixture(root, journal="delete"):
    seed = root / "seed.db"
    day = state.prepare_seed(seed, None)
    return state.fixture(root / "panel", seed, journal), day


@pytest.mark.parametrize("journal", ["delete", "wal"])
def test_warm_backup_fresh_read_and_stopped_restore(tmp_path, capsys, journal):
    paths, day = _fixture(tmp_path, journal)
    assert state.restore_probe(paths, journal, day)
    output = capsys.readouterr().out.strip()
    checks = json.loads(output.removeprefix("STATE_RESTORE "))
    assert checks.pop("journal") == journal
    assert checks == dict.fromkeys(
        ("denied", "initial", "fresh", "closed", "portable", "restored", "cleanup"), True,
    )
    assert "proxy-test" not in output and "xgw_panel" not in output


@pytest.mark.parametrize("reader", ["combined", "reused"])
def test_full_http_excludes_warmup_and_keeps_reader_accounting(tmp_path, reader):
    paths, day = _fixture(tmp_path)
    row = state.measure_state(paths, day, reader=reader, requests=8, workers=2, write=False)
    assert row["ok"] and row["outcomes"]["ok"] == row["meta_reads"] == 8
    assert row["meta_latency"] and row["http_all"] == row["http_ok"]
    assert row["fd_delta_after_stop"] == row["writer_commits"] == 0
    assert "sql_statements_per_request" not in row and "sqlite_pair_ok" not in row
    if reader == "reused":
        stats = row["reuse_stats"]
        assert stats["opened"] + stats["hits"] == 8 + pairs.WARMUP
        assert stats["idle"] == stats["leased"] == 0
    else:
        assert "reuse_stats" not in row


@pytest.mark.parametrize("busy", [True, False])
def test_http_200_does_not_hide_unavailable_metadata(tmp_path, monkeypatch, busy):
    paths, day = _fixture(tmp_path)

    def fail(_self):
        exc = sqlite3.OperationalError("fixture failure")
        exc.sqlite_errorcode = sqlite3.SQLITE_BUSY if busy else sqlite3.SQLITE_IOERR
        raise exc

    monkeypatch.setattr(Panel, "_open_db", fail)
    row = state.measure_state(paths, day, reader="combined", requests=2, workers=1, write=False)
    assert not row["ok"] and row["outcomes"]["mismatch"] == 2
    assert row["warmup_failures"] == pairs.WARMUP
    assert row["meta_errors" if busy else "meta_busy"] == 0
    assert row["meta_busy" if busy else "meta_errors"] == pairs.WARMUP + 2
    assert row["meta_reads"] == 0 and row["meta_latency"] is None


@pytest.mark.parametrize("field", ["pin", "budget", "events", "netcheck", "servers"])
def test_incomplete_dashboard_fails_even_with_valid_json(tmp_path, field):
    paths, day = _fixture(tmp_path)
    panel = state.StatePanel(paths, "combined", day)
    try:
        payload = panel.state()
    finally:
        panel.stop()
    assert state.matches(payload, 1, day)
    if field == "budget":
        payload["zapret2"]["probe_budget"] = None
    elif field == "netcheck":
        payload["netcheck"]["read_failed"] = True
    else:
        payload[field] = None
    assert not state.matches(payload, 1, day)


@pytest.mark.parametrize("problem", ["writable", "sidecar", "link"])
def test_snapshot_must_be_standalone_on_read_only_disk(tmp_path, monkeypatch, problem):
    source = tmp_path / "source.db"
    source.write_bytes(b"untouched")
    flags = 0 if problem == "writable" else os.ST_RDONLY
    if problem == "sidecar":
        (tmp_path / "source.db-wal").touch()
    if problem == "link":
        link = tmp_path / "link"
        link.symlink_to(source)
        source = link
    _mock_disk(monkeypatch, flags)
    with pytest.raises(ValueError, match="portable snapshot"):
        state.prepare_seed(tmp_path / "copy.db", source)
    assert source.read_bytes() == b"untouched"
    assert not (tmp_path / "copy.db").exists()


def _mock_disk(monkeypatch, flags):
    # Model a mount without changing the real os module or requiring privileges.
    monkeypatch.setattr(state, "os", SimpleNamespace(
        ST_RDONLY=os.ST_RDONLY, statvfs=lambda path: SimpleNamespace(f_flag=flags),
    ))


def test_snapshot_changes_only_the_copy_and_does_not_serve_prior_values(tmp_path, monkeypatch):
    from xgw import netcheck

    source = tmp_path / "source.db"
    secret = "private-event-marker"
    with closing(Store(source)) as store:
        store.set_meta(netcheck.META, json.dumps({"took": 42}))
        store.add_event("old", secret)
    before = source.read_bytes()
    seed = tmp_path / "copy.db"
    with monkeypatch.context() as mount:
        _mock_disk(mount, os.ST_RDONLY)
        day = state.prepare_seed(seed, source)
    assert source.read_bytes() == before
    paths = state.fixture(tmp_path / "panel", seed, "delete")
    panel = state.StatePanel(paths, "reused", day)
    try:
        panel.start()
        status, data = panel.get_state(panel.cookie)
        assert status == 200 and secret.encode() not in data
        assert state.matches(json.loads(data), 1, day)
    finally:
        panel.stop()


def test_pair_profile_retains_sql_counts_and_timings(tmp_path):
    paths, _ = _fixture(tmp_path)
    row = pairs.measure(paths, reader="combined", requests=4, workers=1, write=False)
    assert row["outcomes"]["ok"] == 4 and "reuse_stats" not in row
    assert row["read_connections_per_request"] == row["sql_statements_per_request"] == 1
    assert row["sqlite_pair_ok"] and row["sqlite_pair_busy"] is None


@pytest.mark.parametrize(("scenario", "expected"), [
    ("lower", "both_lower"), ("median", "inconclusive"), ("tail", "inconclusive"),
    ("tie", "inconclusive"), ("error", "invalid"), ("order", "invalid"), ("mixed", "invalid"),
])
def test_comparison_requires_both_metrics_in_both_orders(scenario, expected):
    rows = [
        {"reader": reader, "batch": batch, "ok": True, "writer": True, "journal": "delete",
         "source": "synthetic", "workers": 6, "requests": 128,
         "http_ok": {"median_us": mid, "p95_us": tail}}
        for reader, batch, mid, tail in [
            ("combined", 1, 10, 20), ("reused", 1, 5, 15),
            ("reused", 2, 8, 18), ("combined", 2, 12, 24),
        ]
    ]
    if scenario == "median":
        rows[2]["http_ok"]["median_us"] = 13
    elif scenario == "tail":
        rows[1]["http_ok"]["p95_us"] = 21
    elif scenario == "tie":
        rows[2]["http_ok"]["p95_us"] = 24
    elif scenario == "error":
        rows[3]["ok"] = False
    elif scenario == "order":
        rows.reverse()
    elif scenario == "mixed":
        rows[1]["writer"] = False
    result = state.compare_orders(rows)
    assert result["result"] == expected
    if scenario == "lower":
        assert result["http_delta_us"] == [
            {"median_us": -5, "p95_us": -5}, {"median_us": -4, "p95_us": -6},
        ]
