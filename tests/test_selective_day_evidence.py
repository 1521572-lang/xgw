"""Replay a day of status samples. No gateway, sleep, real clock or private log."""

import json
import sys
import time
from types import SimpleNamespace

import pytest

from xgw.desync import client
from xgw.zapret2 import CDN_EXPIRED, PROBE_CHARGE, PROBE_DAY_SECONDS, ProbeBudget

DAY = PROBE_DAY_SECONDS
START = 20_000 * DAY + DAY // 2
LIMIT = 512 * 1024**2
CASES = {
    "missing_minute": "sampling_gap",
    "ten_minutes": "sampling_gap",
    "duplicate": "clock_not_increasing",
    "rewind": "clock_not_increasing",
    "api": "api_error",
    "off": "mode_mismatch",
    "standalone": "mode_mismatch",
    "auto": "mode_mismatch",
    "unknown_engine": "mode_mismatch",
    "stale": "unconfirmed_policy",
    "mismatch": "unconfirmed_policy",
    "new_key": "different_revision",
    "status_old": "invalid_status_time",
    "status_future": "invalid_status_time",
    "status_rewound": "status_rewound",
    "status_unknown": "unknown_state",
    "same_stamp": "transition_without_new_status",
    "bad_expiry": "invalid_deadline",
    "no_budget": "budget_unavailable",
    "wrong_balance": "budget_unavailable",
    "new_limit": "budget_intervals_unconfirmed",
    "counter_reset": "budget_intervals_unconfirmed",
    "midnight": "utc_rollover_unconfirmed",
    "initial_fallback": "start_unconfirmed",
    "no_range": "start_unconfirmed",
    "expired_start": "start_unconfirmed",
}


def _sample(at):
    spent = (at % DAY // 180) * PROBE_CHARGE
    return {
        "at": at, "observed_at": at, "mode": "selective", "engine_mode": "off",
        "config_key": "private-key", "fresh": True, "policy_matched": True,
        "state": "active", "reason": "youtube_transport_ok", "transport": "https_reachable",
        "budget": ProbeBudget(at // DAY, spent, LIMIT).status(),
        "probes": {"cdn": {"ok": True, "phase": "body", "http": 206, "bytes": 65536,
                           "started_at": at - 2, "range_verified": True}},
    }


def _rows(case):
    rows = [_sample(START + n * 60) for n in range(1441)]
    row = rows[100]
    at = row["at"]
    changes = {
        "api": {"error": "private-api-error"}, "off": {"mode": "off"},
        "standalone": {"mode": "standalone"}, "auto": {"engine_mode": "auto"},
        "unknown_engine": {"engine_mode": None}, "stale": {"fresh": False},
        "mismatch": {"policy_matched": 1}, "new_key": {"config_key": "other-private-key"},
        "status_old": {"observed_at": at - 91}, "status_future": {"observed_at": at + 1},
        "status_rewound": {"observed_at": at - 61}, "status_unknown": {"state": "private"},
        "same_stamp": {"state": "blocked", "observed_at": at - 60},
        "bad_expiry": {"cdn_expires_at": True}, "no_budget": {"budget": {}},
    }
    if case in changes:
        row.update(changes[case])
    elif case in ("missing_minute", "ten_minutes"):
        del rows[100:101 if case == "missing_minute" else 109]
    elif case in ("duplicate", "rewind"):
        rows.insert(100, rows[99 if case == "duplicate" else 90].copy())
    elif case == "wrong_balance":
        row["budget"]["remaining_bytes"] = 1
    elif case == "new_limit":
        row["budget"] = ProbeBudget(at // DAY, row["budget"]["spent_bytes"], LIMIT // 2).status()
    elif case == "counter_reset":
        row["budget"] = ProbeBudget(at // DAY, 0, LIMIT).status()
    elif case == "midnight":
        rows[720]["budget"]["remaining_bytes"] -= 1
    elif case == "initial_fallback":
        rows[0]["state"] = "fallback"
    elif case == "no_range":
        rows[0]["probes"]["cdn"]["range_verified"] = False
    elif case == "expired_start":
        rows[0]["cdn_expires_at"] = START
    return rows


def _write(tmp_path, rows):
    path = tmp_path / "secret.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    path.chmod(0o600)
    return path


def _run(path, monkeypatch, capsys):
    from docs.helpers import selective_day_evidence as daily

    def no_session():
        pytest.fail("offline analysis must not open the panel")

    monkeypatch.setattr(client, "Client", no_session)
    monkeypatch.setattr(sys, "argv", ["day", str(path)])
    rc = daily.main()
    raw, errors = capsys.readouterr()
    assert not errors
    assert all(value not in raw for value in ("private", "secret.jsonl", str(path), "config_key",
                                              "192.0.2.", "googlevideo", "observed_at"))
    result = json.loads(raw)
    assert rc == (0 if result["day_record_complete"] else 2)
    return result


@pytest.mark.parametrize("case", CASES)
def test_elapsed_and_reset_pair_alone(tmp_path, case):
    analysis = client.analyze(_write(tmp_path, _rows(case)))
    assert analysis["elapsed_seconds"] == DAY and analysis["utc_boundary_sample_pairs"] == 1
    assert "day_record_complete" not in analysis


@pytest.mark.parametrize("case", CASES)
def test_partial_day_rejected(tmp_path, monkeypatch, capsys, case):
    result = _run(_write(tmp_path, _rows(case)), monkeypatch, capsys)
    assert result["elapsed_seconds"] == DAY and not result["day_record_complete"]
    assert result["issues"][CASES[case]] >= 1
    if case in ("api", "missing_minute", "new_key"):
        assert result["unconfirmed_seconds"] == 120
    if case == "ten_minutes":
        assert result["unconfirmed_seconds"] == 600
    if case in ("duplicate", "rewind"):
        assert result["unconfirmed_seconds"] == 60
    assert (sum(result["state_seconds"].values()) + result["transition_seconds"]
            + result["unconfirmed_seconds"]) == DAY


@pytest.mark.parametrize("engine", ["off", "auto"])
def test_real_monitor_format_with_virtual_day(tmp_path, monkeypatch, capsys, engine):
    now = [START]

    def advance(seconds):
        now[0] += seconds

    clock = SimpleNamespace(monotonic=lambda: now[0], time=lambda: now[0], sleep=advance,
                            strftime=time.strftime, gmtime=time.gmtime)
    monkeypatch.setattr(client, "time", clock)

    def request(endpoint):
        assert endpoint == "/api/state"
        row = _sample(now[0])
        if now[0] in (START + 60, START + 120):
            row.update(state="fallback", reason="worker_down")
        if now[0] in (START + 180, START + 240):
            row.update(state="blocked", reason="private")
        row.update(engine_mode=engine, probe_budget=row.pop("budget"),
                   evidence={"transport": row["transport"], "transport_probes": row["probes"]})
        return {"zapret2": row}

    path = tmp_path / "secret.jsonl"
    record = client.monitor(SimpleNamespace(request=request), path, DAY, 60, require_selective=True)
    before = path.read_bytes()
    result = _run(path, monkeypatch, capsys)
    assert path.read_bytes() == before and result["samples"] == record["samples"] == 1441
    assert result["day_record_complete"] and result["issues"] == {}
    assert result["state_seconds"] == {"active": DAY - 300, "fallback": 60, "blocked": 60}
    assert result["transition_seconds"] == 180 and result["unconfirmed_seconds"] == 0
    assert result["fallback_seconds_by_reason"] == {"worker_down": 60}
    assert result["budget"]["confirmed_utc_rollovers"] == 1
    assert len(result["budget"]["days"]) == 2
    assert not result["playback_verified"] and not result["ordinary_vpn_verified"]


@pytest.mark.parametrize("case", ["fallback", "blocked", "no_reaction", "private_reason"])
def test_expiry_is_independent_of_coverage(tmp_path, monkeypatch, capsys, case):
    rows = _rows("normal")
    deadline = rows[720]["at"]
    for row in rows:
        row["cdn_expires_at"] = deadline
        if row["at"] >= deadline and case != "no_reaction":
            state = "fallback" if case == "private_reason" else case
            reason = "private-192.0.2.1-googlevideo" if case == "private_reason" else CDN_EXPIRED
            row.update(state=state, reason=reason)
    result = _run(_write(tmp_path, rows), monkeypatch, capsys)
    assert result["day_record_complete"] and result["cdn_expiry"]["observed_crossings"] == 1
    reactions = result["cdn_expiry"]["confirmed_expiry_reactions"]
    assert reactions == ({case: 1} if case in ("fallback", "blocked") else {})
    assert result["active_samples_after_expiry"] == (721 if case == "no_reaction" else 0)
    if case == "private_reason":
        assert result["fallback_seconds_by_reason"] == {"unconfirmed": DAY // 2}


@pytest.mark.parametrize("case", ["short", "tail", "overshoot", "repeated", "rollover"])
def test_window_edges(tmp_path, monkeypatch, capsys, case):
    rows = _rows("normal")
    if case == "short":
        rows.pop()
    elif case == "overshoot":
        rows.append(_sample(START + DAY + 1))
    elif case == "repeated":
        rows[1]["observed_at"] = START
        rows[1]["probes"] = rows[0]["probes"]
    elif case == "rollover":
        rows = [_sample(START + DAY // 2 + i * 60) for i in range(1441)]
    path = _write(tmp_path, rows)
    if case == "tail":
        with path.open("ab") as stream:
            stream.write(b'{"private":')
    result = _run(path, monkeypatch, capsys)
    assert result["day_record_complete"] == (case not in ("short", "tail"))
    if case == "short":
        assert result["state_seconds"]["active"] == DAY - 60
    elif case == "tail":
        assert result["samples"] == 1441 and result["issues"] == {"unfinished_line": 1}
    elif case == "overshoot":
        assert result["elapsed_seconds"] == DAY + 1
    elif case == "repeated":
        assert result["observed_probe_attempts"]["direct_cdn"]["range_verified"] == 1440
    else:
        assert result["budget"]["confirmed_utc_rollovers"] == 1


@pytest.mark.parametrize("case", [
    "missing", "empty", "large", "rows", "public", "directory", "symlink", "broken",
    "duplicate_key", "bool_time", "nan", "not_object", "unicode",
])
def test_unusable_journal(tmp_path, monkeypatch, capsys, case):
    path = tmp_path / "secret.jsonl"
    if case == "directory":
        path.mkdir()
    elif case == "symlink":
        path.symlink_to(_write(tmp_path, [_sample(START)]).rename(tmp_path / "real"))
    elif case != "missing":
        bad = {
            "empty": b"", "rows": b'{"at":1}\n' * 6003, "broken": b'{"private"\n',
            "duplicate_key": b'{"at":1,"at":2}\n', "bool_time": b'{"at":true}\n',
            "nan": b'{"at":NaN}\n', "not_object": b'[]\n', "unicode": b'\xff\n',
        }
        path.write_bytes(bad.get(case, b'{"at":1}\n'))
        path.chmod(0o644 if case == "public" else 0o600)
        if case == "large":
            with path.open("ab") as stream:
                stream.truncate(16 * 1024 * 1024 + 1)
    assert _run(path, monkeypatch, capsys) == {
        "day_record_complete": False, "error": "invalid_or_unavailable_journal",
    }
