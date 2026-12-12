"""Дневник бесплатного пула (М3): счётчики по дням, время через пул и закрытого, средняя
скорость ведущего, запись раз в минуту, `xgw pool stats` с трафиком пула и подписки."""

import datetime
import json
import sqlite3
import time
from contextlib import closing

import pytest

from xgw import cli, config
from xgw.freepool import stats, traffic
from xgw.paths import Paths
from xgw.store import Store

NOW = datetime.datetime(2026, 10, 31, 12, 0).timestamp()
DAY = stats.day_of(NOW)
YESTERDAY = stats.day_of(NOW - 86400)


@pytest.fixture()
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    opened = Store(paths.db_file)
    yield opened
    opened.close()


def test_diary_counts_time_speed_and_switches(store):
    """Время через пул — между шагами с трафиком (разрыв длиннее STEP_CAP — сон или остановка, не
    в счёт); закрытое — отдельно; скорость ведущего — средняя по времени; в базу — не чаще раза в
    SAVE_EVERY, при остановке — сразу."""
    clock = [NOW]
    diary = stats.Diary(store, clock=lambda: clock[0])
    diary.tick(closed=False, mbps=None)
    clock[0] += 20
    diary.tick(closed=False, mbps=60.0)
    clock[0] += 20
    diary.tick(closed=False, mbps=20.0)
    diary.count("switch_speed")
    assert stats.load(store)[DAY]["active_s"] == 20.0  # первая запись — сразу, дальше раз в минуту
    clock[0] += 20
    diary.tick(closed=True, mbps=None)
    diary.count("closures")
    clock[0] += stats.STEP_CAP + 1  # демон стоял
    diary.tick(closed=False, mbps=10.0)
    diary.idle()
    clock[0] += 20
    diary.tick(closed=False, mbps=10.0)  # после простоя — новый отрезок
    diary.flush(force=True)
    saved = stats.load(store)[DAY]
    assert saved == {"active_s": 60.0, "closed_s": 20.0, "speed_s": 1600.0, "speed_dt": 40.0,
                     "switch_speed": 1.0, "closures": 1.0}


def test_diary_keeps_a_month(store):
    clock = [NOW - 40 * 86400]
    diary = stats.Diary(store, clock=lambda: clock[0])
    diary.count("measured")
    diary.flush(force=True)
    clock[0] = NOW
    diary.count("measured")
    diary.flush(force=True)
    assert list(stats.load(store)) == [DAY]


@pytest.mark.parametrize("local_time", [
    datetime.datetime(2026, 4, 4, 0, 30),
    datetime.datetime(2026, 11, 2, 23, 30),
], ids=["spring", "autumn"])
def test_diary_retention_uses_local_dates_across_dst(store, monkeypatch, local_time):
    newest = local_time.date()
    oldest = newest - datetime.timedelta(days=stats.KEEP_DAYS)
    expired = oldest - datetime.timedelta(days=1)
    store.set_meta(stats.STATS_META, json.dumps({
        oldest.isoformat(): {"measured": 2}, expired.isoformat(): {"measured": 3},
    }))

    try:
        with monkeypatch.context() as timezone:
            timezone.setenv("TZ", "CET-1CEST,M3.5.0,M10.5.0/3")
            time.tzset()
            now = local_time.timestamp()
            boundary = (local_time - datetime.timedelta(days=stats.KEEP_DAYS)).timestamp()
            assert abs(now - boundary - stats.KEEP_DAYS * 86400) == 3600
            stats.Diary(store, clock=lambda: now).count("measured")
    finally:
        time.tzset()

    assert stats.load(store) == {
        oldest.isoformat(): {"measured": 2}, newest.isoformat(): {"measured": 1},
    }


def test_diary_rechecks_retention_after_save_failure(store):
    now = NOW
    diary = stats.Diary(store, clock=lambda: now)
    diary.count("measured")
    now += 1
    diary.count("closures")  # Значение ещё не сохранено.
    store.conn.execute(
        "CREATE TEMP TRIGGER fail_diary_save BEFORE INSERT ON meta "
        "WHEN NEW.key = 'pool_stats' "
        "BEGIN SELECT RAISE(ABORT, 'fixture write failure'); END"
    )
    now += (stats.KEEP_DAYS + 2) * 86400
    assert not diary.flush(force=True)
    assert stats.load(store) == {DAY: {"measured": 1}}
    store.conn.execute("DROP TRIGGER fail_diary_save")

    now = NOW + stats.SAVE_EVERY
    assert diary.flush()
    assert stats.load(store) == {DAY: {"measured": 1, "closures": 1}}


def test_diary_resumes_saving_after_the_wall_clock_moves_back(store):
    now = datetime.datetime(2026, 12, 13, 12).timestamp()
    corrected = datetime.datetime(2026, 12, 12, 12).timestamp()
    diary = stats.Diary(store, clock=lambda: now)
    diary.count("measured")
    now += 10
    diary.count("closures")
    assert stats.load(store) == {"2026-12-13": {"measured": 1}}

    now = corrected
    diary.count("failed")
    assert stats.load(store) == {
        "2026-12-12": {"failed": 1}, "2026-12-13": {"measured": 1, "closures": 1},
    }
    now += 10
    diary.count("failed")
    assert stats.load(store)["2026-12-12"]["failed"] == 1
    now = corrected + stats.SAVE_EVERY
    assert diary.flush()
    assert stats.load(store)["2026-12-12"]["failed"] == 2


@pytest.mark.parametrize("closed", [False, True])
def test_diary_splits_a_watchdog_interval_at_local_midnight(store, closed):
    midnight = datetime.datetime(2026, 10, 31).timestamp()
    clock = [midnight - 5]
    diary = stats.Diary(store, clock=lambda: clock[0])
    diary.tick(closed=closed, mbps=20.0)
    clock[0] += 12
    diary.tick(closed=closed, mbps=20.0)
    diary.flush(force=True)
    rows = stats.load(store)
    assert [rows[day]["active_s"] for day in (YESTERDAY, DAY)] == [5, 7]
    if closed:
        assert [rows[day]["closed_s"] for day in (YESTERDAY, DAY)] == [5, 7]
        assert all("speed_s" not in row for row in rows.values())
    else:
        assert [rows[day]["speed_s"] for day in (YESTERDAY, DAY)] == [100, 140]
        assert [rows[day]["speed_dt"] for day in (YESTERDAY, DAY)] == [5, 7]


def test_stats_text_by_day_with_pool_and_subscription_traffic(store):
    clock = [NOW]
    diary = stats.Diary(store, clock=lambda: clock[0])
    diary.tick(closed=False, mbps=None)
    for _ in range(180):  # час с ведущим 54 Мбит/с
        clock[0] += 20
        diary.tick(closed=False, mbps=54.0)
    for field in ("switch_first", "switch_speed", "switch_dead", "switch_dead", "measured",
                  "measured", "failed", "spared", "closures", "rechecked", "rechecked",
                  "refreshed", "switch_youtube", "youtube_checked", "youtube_checked",
                  "youtube_checked", "youtube_slow", "youtube_blocked", "youtube_unknown"):
        diary.count(field)
    diary.count("dropped", 2)
    diary.flush(force=True)
    store.add_usage(DAY, [("pool", "pool", 120_000_000, 3_200_000_000, 3_200_000_000),
                          ("sub", "aaaa1111", 5_000_000, 40_000_000, 40_000_000)])
    store.add_usage(YESTERDAY, [("sub", "aaaa1111", 1_000_000, 900_000_000, 900_000_000)])
    rows = stats.report(store, 2, clock=lambda: clock[0])
    assert [row["day"] for row in rows] == [YESTERDAY, DAY]
    assert stats.text(rows).splitlines() == [
        "Бесплатный пул по дням (трафик через пул — весь дом или устройства):",
        f"{YESTERDAY}: через пул никто не шёл; трафик через пул ↓ 0 КБ ↑ 0 КБ, через подписку "
        "↓ 900 МБ ↑ 1,0 МБ",
        f"{DAY}: через пул 1 ч 0 мин, закрыто 0 с (1 раз)",
        "  смен сервера 5: первый выбор 1, на более быстрый 1, прежний не отвечал 2, прежний вне "
        "состава 0, вручную 0, через прежний плох YouTube 1",
        "  средняя скорость ведущего 54 Мбит/с; замеров 2, не удались 1; проба ядра опоздала под "
        "нагрузкой: 1",
        "  восстановление: молчащих перепроверено вне очереди 2, выбыло из состава 2, списки "
        "обновлены при закрытом пуле 1",
        "  YouTube: проверок 3, не пропускал 1, тормозил 1, скорость не узнать 1",
        "  трафик через пул ↓ 3,2 ГБ ↑ 120 МБ, через подписку ↓ 40,0 МБ ↑ 5,0 МБ",
    ]
    assert stats.times(3) == "3 раза" and stats.times(12) == "12 раз"


@pytest.mark.parametrize(("speed_counters", "expected"), [
    ({"speed_dt": 20}, None),
    ({"speed_s": 1000}, None),
    ({"speed_s": float("inf"), "speed_dt": 20}, None),
    ({"speed_s": -1, "speed_dt": 20}, None),
    ({"speed_s": 1000, "speed_dt": -1}, None),
    ({"speed_s": 1000, "speed_dt": 0}, None),
    ({"speed_s": 1e308, "speed_dt": 0.01}, None),
    ({"speed_s": 10**310, "speed_dt": 1}, None),
    ({"speed_s": 0, "speed_dt": 20}, "0,0 Мбит/с"),
    ({"speed_s": 1000, "speed_dt": 20}, "50 Мбит/с"),
])
def test_cli_diary_keeps_other_totals_with_partial_speed(
    store, monkeypatch, capsys, speed_counters, expected,
):
    paths = Paths.from_env()
    paths.config_file.parent.mkdir(parents=True, exist_ok=True)
    paths.config_file.touch()
    original = stats.read_report
    monkeypatch.setattr(stats, "read_report", lambda paths, days: original(
        paths, days, clock=lambda: NOW
    ))
    store.set_meta(stats.STATS_META, json.dumps({DAY: {
        "active_s": 30, "measured": 1, **speed_counters,
    }}))
    store.add_usage(DAY, [("pool", "pool", 3000, 9000, 0)])
    before = store.path.read_bytes()

    assert cli.main(["pool", "stats", "--days", "1"]) == 0
    output = capsys.readouterr()
    speed = expected if expected is not None else "— (не замерялся)"
    assert f"средняя скорость ведущего {speed}; замеров 1" in output.out
    assert "через пул 30 с" in output.out and "↓ 9 КБ ↑ 3 КБ" in output.out
    assert not output.err
    assert store.path.read_bytes() == before


def test_cli_json_reads_existing_diary_without_opening_config(store, monkeypatch, capsys):
    original_snapshot = stats.snapshot
    monkeypatch.setattr(stats, "snapshot", lambda db, days: original_snapshot(
        db, days, clock=lambda: NOW
    ))
    store.set_meta(stats.STATS_META, json.dumps({
        DAY: {"active_s": 21.4, "closed_s": float("inf"), "day": 123, "internal_123": 456},
    }))
    store.add_usage(DAY, [("pool", "pool", 33, 59, 0), ("sub", "private-source", 1, 2, 2)])
    store.conn.execute("DROP TABLE scan_bodies")
    store.conn.commit()
    before = store.path.read_bytes()

    assert cli.main(["pool", "stats", "--days", "1000", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["schema"] == 1
    assert payload["observed_at_unix"] == NOW
    assert len(payload["days"]) == stats.KEEP_DAYS
    assert payload["days"][-1] == {
        "day": DAY, "active_s": 21.4, "pool_up": 33, "pool_down": 59, "sub_up": 1, "sub_down": 2,
    }
    assert store.path.read_bytes() == before


def test_cli_json_does_not_create_database(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    assert cli.main(["pool", "stats", "--json"]) == 1
    assert not paths.var.exists()
    output = capsys.readouterr()
    assert not output.out and "дневник пула не прочитан" in output.err


@pytest.mark.parametrize("layout", ["missing", "empty", "meta", "usage"])
def test_cli_text_preserves_empty_and_legacy_diaries(tmp_path, monkeypatch, capsys, layout):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    original = stats.read_report
    monkeypatch.setattr(stats, "read_report", lambda paths, days: original(
        paths, days, clock=lambda: NOW
    ))
    paths = Paths.from_env()
    paths.config_file.parent.mkdir(parents=True)
    paths.config_file.touch()
    db_file = paths.db_file
    before = None
    if layout != "missing":
        db_file.parent.mkdir(parents=True)
        with closing(sqlite3.connect(db_file)) as db, db:
            if layout == "meta":
                db.execute("CREATE TABLE META (key, value)")
                db.execute("INSERT INTO META VALUES (?, ?)",
                           (stats.STATS_META, json.dumps({DAY: {"active_s": 30}})))
            elif layout == "usage":
                db.execute("CREATE TABLE usage (day, kind, key, up, down, billed)")
                db.execute("INSERT INTO usage VALUES (?, 'pool', 'pool', 3000, 9000, 0)", (DAY,))
        before = db_file.read_bytes()

    assert cli.main(["pool", "stats", "--days", "1"]) == 0
    text = capsys.readouterr().out
    if layout == "meta":
        assert f"{DAY}: через пул 30 с" in text
    else:
        assert f"{DAY}: через пул никто не шёл" in text
    pool = "↓ 9 КБ ↑ 3 КБ" if layout == "usage" else "↓ 0 КБ ↑ 0 КБ"
    assert f"трафик через пул {pool}" in text
    if before is None:
        assert not db_file.exists()
    else:
        assert db_file.read_bytes() == before


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_diary_reads_counters_and_usage_in_one_transaction(store, monkeypatch, output_format):
    paths = Paths.from_env()
    assert store.conn.execute("PRAGMA journal_mode = WAL").fetchone()[0] == "wal"
    store.set_meta(stats.STATS_META, json.dumps({DAY: {"active_s": 30}}))
    store.add_usage(DAY, [("pool", "pool", 3000, 9000, 0)])
    read_meta = Store.get_meta
    original_snapshot = stats.snapshot
    monkeypatch.setattr(stats, "snapshot", lambda reader, days: original_snapshot(
        reader, days, clock=lambda: NOW
    ))

    def read_then_update(reader, key):
        assert reader.conn.in_transaction
        data = read_meta(reader, key)
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            reader.conn.execute("UPDATE meta SET value = ''")
        with store.conn:
            store.conn.execute("UPDATE meta SET value = ? WHERE key = ?",
                               (json.dumps({DAY: {"active_s": 60}}), stats.STATS_META))
            store.conn.execute("UPDATE usage SET down = 12000 WHERE day = ?", (DAY,))
        return data

    def read():
        if output_format == "json":
            return stats.read_snapshot(paths, 1)["days"][0]
        return stats.read_report(paths, 1, clock=lambda: NOW)[0]

    with monkeypatch.context() as patch:
        patch.setattr(Store, "get_meta", read_then_update)
        first = read()
    second = read()
    assert (first["active_s"], first["pool_down"]) == (30, 9000)
    assert (second["active_s"], second["pool_down"]) == (60, 12000)


@pytest.mark.parametrize("output_format", ["text", "json"])
def test_diary_aggregates_only_requested_local_days(store, monkeypatch, output_format):
    paths = Paths.from_env()
    today = datetime.date.fromtimestamp(NOW)
    tomorrow = today + datetime.timedelta(days=1)
    after_tomorrow = today + datetime.timedelta(days=2)
    now = NOW
    original_snapshot = stats.snapshot
    monkeypatch.setattr(stats, "snapshot", lambda reader, days: original_snapshot(
        reader, days, clock=lambda: now
    ))

    store.add_usage(YESTERDAY, [("sub", "older", 4, 9, 9)])
    store.add_usage(DAY, [("pool", "pool", 13, 30, 0), ("sub", "current", 5, 11, 11)])
    store.add_usage(tomorrow.isoformat(), [("pool", "pool", 17, 40, 0)])
    # Each value fits in SQLite. Summing this group outside the window would overflow.
    store.add_usage(after_tomorrow.isoformat(), [
        ("sub", "later-a", 0, 2**62, 0), ("sub", "later-b", 0, 2**62, 0),
    ])
    before = store.path.read_bytes()

    def read():
        if output_format == "json":
            return stats.read_snapshot(paths, 2)["days"]
        return stats.read_report(paths, 2, clock=lambda: now)

    rows = read()
    assert [(row["day"], row["pool_down"], row["sub_down"]) for row in rows] == [
        (YESTERDAY, 0, 9), (DAY, 30, 11),
    ]

    now = datetime.datetime.combine(tomorrow, datetime.time.min).timestamp()
    rows = read()
    assert [(row["day"], row["pool_down"], row["sub_down"]) for row in rows] == [
        (DAY, 30, 11), (tomorrow.isoformat(), 40, 0),
    ]
    assert store.path.read_bytes() == before


def test_diary_ignores_only_damaged_values_in_a_daily_traffic_group(store):
    store.add_usage(DAY, [("pool", "good", 3, 9, 0)])
    with store.conn:
        store.conn.executemany(
            "INSERT INTO usage (day, kind, key, up, down, billed) VALUES (?, ?, ?, ?, ?, ?)",
            [(DAY, "pool", "bad", float("inf"), 5, 0), (DAY, "sub", "bad", -20, "invalid", 0)],
        )
    before = store.path.read_bytes()
    expected = {"day": DAY, "pool_up": 3, "pool_down": 14, "sub_up": 0, "sub_down": 0}

    assert stats.read_report(Paths.from_env(), 1, clock=lambda: NOW) == [expected]
    assert stats.snapshot(store, 1, clock=lambda: NOW)["days"] == [expected]
    assert store.path.read_bytes() == before


def test_diary_reports_exact_large_daily_totals(store):
    store.add_usage(DAY, [
        ("pool", "first", 3, 2**62 + 5, 0), ("pool", "second", 10, 2**62 + 7, 0),
        ("pool", "damaged", -30, -30, 0), ("sub", "main", 3, 50, 0),
    ])
    before = store.path.read_bytes()
    expected = {"day": DAY, "pool_up": 13, "pool_down": 2**63 + 12, "sub_up": 3, "sub_down": 50}

    assert stats.read_report(Paths.from_env(), 1, clock=lambda: NOW) == [expected]
    assert stats.snapshot(store, 1, clock=lambda: NOW)["days"] == [expected]
    assert store.path.read_bytes() == before


def test_diary_preserves_traffic_after_counter_decode_failure(store, monkeypatch):
    paths = Paths.from_env()
    failed_data = '{"sample":"unreadable"}'
    decode = json.loads

    def decode_counters(raw, *args, **kwargs):
        if raw == failed_data:
            raise RecursionError("injected decoder failure")
        return decode(raw, *args, **kwargs)

    monkeypatch.setattr(json, "loads", decode_counters)
    store.set_meta(stats.STATS_META, failed_data)
    store.add_usage(DAY, [("pool", "pool", 3, 9, 0)])
    before = store.path.read_bytes()

    def read():
        return stats.read_report(paths, 1, clock=lambda: NOW)[0]

    row = read()
    assert row == {"day": DAY, "pool_up": 3, "pool_down": 9, "sub_up": 0, "sub_down": 0}
    assert store.path.read_bytes() == before
    assert store.get_meta(stats.STATS_META) == failed_data

    diary = stats.Diary(store, clock=lambda: NOW)
    diary.count("measured")
    row = read()
    assert row["measured"] == 1 and row["pool_down"] == 9


def test_cli_diary_readiness_uses_status_without_config_or_private_route_details(
    store, monkeypatch, capsys,
):
    monkeypatch.setattr(cli.time, "time", lambda: NOW)
    paths = Paths.from_env()
    status = {
        "updated": NOW - 4, "daemon": True, "xray": {"ok": True},
        "capture": {"mode": "on", "loaded": True, "blocked": False},
        "free_pool": {
            "mode": "observe", "traffic": {
                "all": False, "closed": False, "alive": 1, "devices": ["private-device"],
                "tag": "private-server",
            },
        },
    }
    paths.status_file.write_text(json.dumps(status))
    assert cli.main(["pool", "stats", "--json"]) == 0
    original = json.loads(capsys.readouterr().out)
    assert cli.main(["pool", "stats", "--json", "--readiness"]) == 0
    output = capsys.readouterr().out
    result = json.loads(output)
    summary = result.pop("readiness")
    assert summary == {"mode": "observe", "scope": "devices", "assigned_devices": 1,
                       "live_exits": 1, "ready": True, "reason": "ready"}
    assert result["schema"] == original["schema"] and result["days"] == original["days"]
    assert "private" not in output
    assert not paths.config_file.exists()
    assert cli.main(["pool", "stats", "--readiness"]) == 2
    assert "--readiness требует --json" in capsys.readouterr().err

    status["free_pool"].pop("traffic")
    paths.status_file.write_text(json.dumps(status))
    assert cli.main(["pool", "stats", "--json", "--readiness"]) == 0
    assert json.loads(capsys.readouterr().out)["readiness"]["reason"] == "traffic_unassigned"
    paths.status_file.write_text("{broken")
    assert cli.main(["pool", "stats", "--json", "--readiness"]) == 0
    assert json.loads(capsys.readouterr().out)["readiness"]["reason"] == "status_unavailable"


@pytest.mark.parametrize("blocker", ("future", "stale", "closed", "capture", "xray", "off"))
def test_diary_readiness_rejects_known_blockers(blocker):
    flow = {"all": True, "alive": 2, "closed": blocker == "closed"}
    capture = {"mode": "on", "loaded": True, "blocked": blocker == "capture"}
    stamps = {"future": NOW + 1, "stale": NOW - stats.STATUS_MAX_AGE - 1}
    state = {
        "daemon": True, "updated": stamps.get(blocker, NOW),
        "free_pool": {"mode": "off" if blocker == "off" else "on", "traffic": flow},
        "capture": capture, "xray": {"ok": blocker != "xray"},
    }
    summary = stats.readiness(state, NOW)
    assert not summary["ready"]
    assert summary["reason"] == {
        "future": "status_stale", "stale": "status_stale", "closed": "no_live_exit",
        "capture": "capture_unready", "xray": "xray_unready", "off": "pool_off",
    }[blocker]


@pytest.mark.parametrize("reason", (
    "status_stale", "observe_required", "pool_route_present", "lan_unconfigured",
    "standalone_active", "capture_unready", "xray_unready",
))
def test_device_pilot_fails_closed_even_with_a_cached_candidate(reason):
    cfg = config.Config()
    cfg.free_pool.mode = "observe"
    cfg.network.lan_if = "" if reason == "lan_unconfigured" else "lan0"
    if reason == "pool_route_present":
        cfg.managed.routes["192.168.50.11"] = traffic.POOL_ROUTE
    if reason == "standalone_active":
        cfg.zapret2.mode = "standalone"
    updated = NOW - stats.STATUS_MAX_AGE - 1 if reason == "status_stale" else NOW
    status = {
        "daemon": True, "updated": updated,
        "free_pool": {"mode": "on" if reason == "observe_required" else "observe"},
        "xray": {"ok": reason != "xray_unready"},
        "capture": {"mode": "on", "loaded": True, "blocked": reason == "capture_unready"},
    }
    result = stats.pilot_readiness(cfg, status, NOW, 1)
    assert result["reason"] == reason
    assert not result["ready_for_device"]


def test_cli_json_distinguishes_missing_usage_table_from_zero_traffic(store, capsys):
    store.conn.execute("DROP TABLE usage")
    store.conn.commit()
    assert cli.main(["pool", "stats", "--json"]) == 1
    assert not capsys.readouterr().out


def test_cli_text_uses_error_for_missing_table_in_current_database(store, capsys):
    paths = Paths.from_env()
    paths.config_file.parent.mkdir(parents=True, exist_ok=True)
    paths.config_file.touch()
    store.conn.execute("DROP TABLE usage")
    store.conn.commit()
    before = store.path.read_bytes()
    assert cli.main(["pool", "stats"]) == 1
    output = capsys.readouterr()
    assert not output.out and "дневник пула не прочитан" in output.err
    assert store.path.read_bytes() == before
