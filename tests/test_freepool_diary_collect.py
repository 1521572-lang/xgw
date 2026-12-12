import json
import time
from contextlib import closing

import pytest

from xgw.freepool import diary_collect, diary_window, stats
from xgw.paths import Paths, atomic_write_json
from xgw.store import Store


def write_ready(paths, *, closed=False):
    atomic_write_json(paths.status_file, {
        "updated": time.time(), "daemon": True, "xray": {"ok": True},
        "capture": {"mode": "on", "loaded": True, "blocked": False},
        "free_pool": {"mode": "observe", "traffic": {"all": False, "closed": closed,
                      "alive": 0 if closed else 1, "devices": ["private-device"]}},
    })


def test_collect_keeps_day_and_route_evidence_separate(tmp_path):
    paths = Paths(tmp_path)
    paths.run.mkdir(parents=True)
    with closing(Store(paths.db_file)) as store:
        store.add_usage(stats.day_of(time.time()), [("pool", "private-outbound", 0, 220, 0)])
    write_ready(paths)
    rows = []
    now = 0

    def advance(seconds):
        nonlocal now
        now += seconds
        write_ready(paths, closed=now < 10)

    before = paths.db_file.read_bytes()
    assert diary_collect.collect(paths, 10, 5, require_ready=True, emit=rows.append,
                                 clock=lambda: now, sleep=advance) == 0
    assert [item["elapsed_s"] for item in rows] == [0, 5, 10]
    assert [item["routing"]["reason"] for item in rows] == ["ready", "no_live_exit", "ready"]
    assert all(item["snapshot"]["days"][-1]["pool_down"] == 220 for item in rows)
    assert "private-" not in json.dumps(rows)
    assert paths.db_file.read_bytes() == before
    summary = diary_window.summarize(rows)
    assert summary["routing_reasons"] == {"ready": 2, "no_live_exit": 1}
    assert summary["routing_transitions"] == {"ready_to_not_ready": 1, "not_ready_to_ready": 1}


def test_require_ready_reports_incomplete_baseline_and_does_not_create_db(tmp_path):
    paths = Paths(tmp_path)
    rows = []
    assert diary_collect.collect(paths, 60, 20, require_ready=True, emit=rows.append) == 3
    assert len(rows) == 1 and rows[0]["snapshot"] is None
    assert rows[0]["routing"]["state"] == "status_unavailable"
    assert not paths.db_file.exists()


def test_collector_keeps_diary_and_recovers_after_status_decoder_failure(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    paths.ensure()
    with closing(Store(paths.db_file)):
        pass
    failed_data = b'{"sample":"unreadable"}'
    decode = json.loads

    def decode_status(raw, *args, **kwargs):
        if raw == failed_data:
            raise RecursionError("injected decoder failure")
        return decode(raw, *args, **kwargs)

    monkeypatch.setattr(json, "loads", decode_status)
    paths.status_file.write_bytes(failed_data)
    before = paths.db_file.read_bytes()
    rows = []
    now = 0

    def advance(seconds):
        nonlocal now
        now += seconds
        write_ready(paths)

    assert diary_collect.collect(paths, 5, 5, require_ready=False, emit=rows.append,
                                 clock=lambda: now, sleep=advance) == 0
    assert [row["routing"]["reason"] for row in rows] == ["status_unavailable", "ready"]
    assert all(row["snapshot"] is not None for row in rows)
    assert paths.db_file.read_bytes() == before


def test_collector_skips_overdue_ticks_and_takes_deadline_sample(tmp_path):
    paths = Paths(tmp_path)
    rows = []
    now = 100

    def advance(seconds):
        nonlocal now
        now += seconds + 55

    assert diary_collect.collect(paths, 180, 20, require_ready=False, emit=rows.append,
                                 clock=lambda: now, sleep=advance) == 0
    assert [item["elapsed_s"] for item in rows] == [0, 75, 135, 195]


@pytest.mark.parametrize(("read_seconds", "expected"), [
    (40, [0, 40, 60, 80, 95]),
    (45, [0, 60, 80, 95]),
    (105, [0, 105]),
], ids=["on-tick", "between-ticks", "past-deadline"])
def test_collector_schedules_after_slow_read(tmp_path, monkeypatch, read_seconds, expected):
    now = 100
    rows = []

    def read_snapshot(*_args, **_kwargs):
        nonlocal now
        if not rows:
            now += read_seconds
        return {"schema": 1}

    def advance(seconds):
        nonlocal now
        now += seconds

    monkeypatch.setattr(stats, "read_snapshot", read_snapshot)
    assert diary_collect.collect(Paths(tmp_path), 95, 20, require_ready=False, emit=rows.append,
                                 clock=lambda: now, sleep=advance) == 0
    assert [row["elapsed_s"] for row in rows] == expected


@pytest.mark.parametrize("args", [
    ["--duration-s", "86401"],
    ["--duration-s", "86400", "--interval-s", "1"],
    ["--duration-s", "10", "--interval-s", "0"],
])
def test_cli_rejects_invalid_observation_budget(args):
    with pytest.raises(SystemExit) as error:
        diary_collect.main(args)
    assert error.value.code == 2
