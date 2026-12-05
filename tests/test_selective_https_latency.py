import json
import sys
from types import SimpleNamespace

import pytest

from docs.helpers import selective_https_latency as latency

PEERS = {"page": "192.0.2.1", "cdn": "192.0.2.2"}


def test_schedule_uses_same_bounded_alternation_for_each_target():
    now = 0.0
    calls = []

    def clock():
        return now

    def sleep(seconds):
        nonlocal now
        now += seconds

    def request(target, peer):
        nonlocal now
        calls.append((now, target, peer))
        if len(calls) == 3:
            now += 6
            return None
        duration = 870.4 if target == "page" else 1757.1
        now += duration / 1000
        return duration, 57427 if target == "page" else 0

    result = latency.collect(PEERS, request=request, clock=clock, sleep=sleep)
    assert len(calls) == 40
    assert calls[:2] == [(0.0, "page", PEERS["page"]), (7.0, "cdn", PEERS["cdn"])]
    assert calls[-1] == (273.0, "cdn", PEERS["cdn"])
    assert len(result["samples"]["page"]) == len(result["samples"]["cdn"]) == 20
    assert result["samples"]["page"][1] is None
    assert result["interval_s"] == 7
    assert result["max_start_lag_ms"] == 0

    now = 0.0
    calls.clear()
    result = latency.collect(PEERS, count=10, request=request, clock=clock, sleep=sleep)
    assert len(result["samples"]["page"]) == len(result["samples"]["cdn"]) == 10
    assert calls[-1] == (133.0, "cdn", PEERS["cdn"])


@pytest.mark.parametrize(("state", "code", "payload"), [
    ("active", 0, {
        "samples": {"page": [], "cdn": []},
        "pre_series": {"result": "READY"},
    }),
    ("pending", 3, {
        "result": "BLOCKED_ADMISSION",
        "pre_series": {
            "result": "SNAPSHOT_UNCONFIRMED", "snapshot": 3, "reason": "expected_active",
        },
    }),
    ("bad_json", 2, {"result": "INVALID_SNAPSHOTS"}),
])
def test_collect_selective_checks_admission_before_starting_https(
    tmp_path, monkeypatch, capsys, state, code, payload,
):
    snapshots = tmp_path / "path.jsonl"
    rows = [
        {"queue_start_unix": t, "queue_end_unix": t + 0.1, "state": "active",
         "gate": {"marked": True}, "outgoing": {"handle": 1, "packets": 0},
         "revision": "some-policy", "worker_invocation": "some-invocation", "generation": 1,
         "queue": {"peer": 7, "sequence": 0, "kernel_drops": 0, "socket_drops": 0}}
        for t in (10, 11, 12)
    ]
    rows[-1]["state"] = state
    snapshots.write_text("\n".join(map(json.dumps, rows)) if state != "bad_json" else "{",
                         encoding="utf-8")
    calls = []

    def collect(peers, *, count):
        calls.append((peers, count))
        return {"samples": {"page": [], "cdn": []}}

    monkeypatch.setattr(latency, "collect", collect)
    monkeypatch.setattr(sys, "argv", [
        "selective_https_latency", "collect-selective", str(snapshots),
        "--page-peer", "8.8.8.8", "--cdn-peer", "1.1.1.1",
    ])
    assert latency.main() == code
    assert json.loads(capsys.readouterr().out) == payload
    assert calls == ([({"page": "8.8.8.8", "cdn": "1.1.1.1"}, 20)] if code == 0 else [])


def test_schedule_stops_instead_of_catching_up_after_long_request():
    now = 0.0

    def request(target, peer):
        nonlocal now
        now += 7.55
        return None

    result = latency.collect(PEERS, request=request, clock=lambda: now)
    assert result["samples"] == {"page": [None], "cdn": []}
    assert result["max_start_lag_ms"] == 550


def test_collect_records_request_and_timeout_windows_with_a_common_epoch():
    now = 15.0

    def sleep(seconds):
        nonlocal now
        now += seconds

    def request(target, peer):
        if target == "page":
            sleep(5)
            return "curl_exit_28_tls"
        sleep(0.125)
        return 125, 0

    result = latency.collect(
        PEERS, count=1, request=request, clock=lambda: now, wall_clock=lambda: 2500.0, sleep=sleep
    )
    assert result["started_unix"] == 2500
    assert result["ended_unix"] == 2507.125
    assert result["timeout_windows"] == [
        {"target": "page", "attempt": 1, "reason": "curl_exit_28_tls",
         "start_ms": 0, "end_ms": 5000}
    ]
    assert result["request_windows"] == [
        {"target": "page", "attempt": 1, "start_ms": 0, "end_ms": 5000},
        {"target": "cdn", "attempt": 1, "start_ms": 7000, "end_ms": 7125},
    ]
    assert "192.0.2" not in json.dumps(result["request_windows"])


def test_fetch_verifies_actual_peer_status_and_body(monkeypatch):
    observations = iter(("200\t57427\t0.159\t192.0.2.1\t.01\t.02\t.03",
                         "200\t57427\t0.159\t192.0.2.9\t.01\t.02\t.03",
                         "204\t12\t0.040\t192.0.2.1\t.01\t.02\t.03"))

    def run(argv, **kwargs):
        assert "--resolve" in argv and "--noproxy" in argv and kwargs["timeout"] == 6
        return SimpleNamespace(returncode=0, stdout=next(observations))

    monkeypatch.setattr(latency.subprocess, "run", run)
    assert latency.fetch("page", PEERS["page"]) == (159, 57427, {
        "connect": 10, "tls": 10, "after_tls_to_first_byte": 10, "body": 129,
    })
    assert latency.fetch("page", PEERS["page"]) == "peer_mismatch"
    assert latency.fetch("cdn", PEERS["page"]) == "unexpected_body_size"


def test_fetch_preserves_failure_codes_without_curl_output(monkeypatch):
    results = iter((
        SimpleNamespace(returncode=28, stdout="", stderr="private"),
        SimpleNamespace(returncode=0, stdout="503\t42\t0.159\t192.0.2.1\t.01\t.02\t.03"),
        SimpleNamespace(returncode=0, stdout="unexpected"),
    ))
    monkeypatch.setattr(latency.subprocess, "run", lambda *args, **kwargs: next(results))
    assert latency.fetch("page", PEERS["page"]) == "curl_exit_28_unknown"
    assert latency.fetch("page", PEERS["page"]) == "http_status_503"
    assert latency.fetch("page", PEERS["page"]) == "invalid_writeout"


@pytest.mark.parametrize(("peer", "timing", "stage"), [
    ("", "0\t0\t0", "connect"),
    ("192.0.2.1", "0.1\t0\t0", "tls"),
    ("192.0.2.1", "0.1\t0.2\t0", "first_byte"),
    ("192.0.2.1", "0.1\t0.2\t0.3", "body"),
    ("192.0.2.1", "0.3\t0.2\t0.1", "unknown"),
])
def test_fetch_preserves_stage_of_timeout(monkeypatch, peer, timing, stage):
    row = SimpleNamespace(returncode=28, stdout=f"000\t0\t5\t{peer}\t{timing}")
    monkeypatch.setattr(latency.subprocess, "run", lambda *args, **kwargs: row)
    assert latency.fetch("page", PEERS["page"]) == f"curl_exit_28_{stage}"


def run(times, size=57427, count=20):
    return {
        "peers": PEERS,
        "samples": {"page": [(times, size)] * count, "cdn": [(7, 0)] * count},
        "max_start_lag_ms": 10,
    }


def test_comparison_requires_matching_body_counts_and_complete_series():
    result = latency.compare(run(10), run(14))
    assert result["result"] == "COMPARABLE_CLIENT_TIMES"
    assert result["delta_ms"] == {"page": {"p50_ms": 4, "p95_ms": 4},
                                  "cdn": {"p50_ms": 0, "p95_ms": 0}}
    assert "192.0.2" not in json.dumps(result)
    assert latency.compare(run(10), run(14, 57428))["result"] == "PARTIAL"
    assert latency.compare(run(10), {**run(14), "interval_s": 7})["result"] == "PARTIAL"
    active = run(14)
    active["samples"]["page"][0] = None
    assert "delta_ms" not in latency.compare(run(10), active)


def test_comparison_keeps_both_halves_of_off_control_and_counts_errors():
    before, after = run(10, count=10), run(30, count=10)
    active = run(14)
    result = latency.compare(before, active, off_after=after)
    assert result["result"] == "COMPARABLE_CLIENT_TIMES"
    assert result["groups"]["off_before"]["page"]["p50_ms"] == 10
    assert result["groups"]["off_after"]["page"]["p50_ms"] == 30
    assert result["groups"]["off"]["page"]["attempted"] == 20
    assert result["delta_ms"]["page"]["p50_ms"] == -6

    active["samples"]["page"][0] = "curl_exit_28"
    result = latency.compare(before, active, off_after=after)
    assert result["result"] == "PARTIAL"
    assert result["groups"]["selective"]["page"]["error_counts"] == {"curl_exit_28": 1}
    assert "delta_ms" not in result
    assert latency.compare(run(10), run(14), off_after=after)["result"] == "PARTIAL"


@pytest.mark.parametrize("issue", ["timeout", "different_peer", "different_sizes", "schedule"])
def test_split_control_compares_complete_targets_independently(issue):
    before, after = run(10, count=10), run(30, count=10)
    active = run(40)
    expected_reason = {
        "timeout": "incomplete_series",
        "different_peer": "peer_mismatch",
        "different_sizes": "response_sizes_mismatch",
        "schedule": "schedule_mismatch",
    }[issue]
    if issue == "timeout":
        active["samples"]["cdn"][0] = "curl_exit_28_tls"
    elif issue == "different_peer":
        after["peers"] = {**after["peers"], "cdn": "192.0.2.3"}
    elif issue == "different_sizes":
        active["samples"]["cdn"][0] = (7, 1)
    else:
        after["interval_s"] = 7
    comparison = latency.compare(before, active, off_after=after)
    assert comparison["result"] == "PARTIAL" and "delta_ms" not in comparison
    page, cdn = (comparison["target_comparisons"][target] for target in ("page", "cdn"))
    assert cdn["result"] == "PARTIAL" and "delta_ms" not in cdn
    assert expected_reason in cdn["reasons"]
    if issue == "schedule":
        assert page == {"result": "PARTIAL", "reasons": ["schedule_mismatch"]}
    else:
        assert page == {
            "result": "COMPARABLE_CLIENT_TIMES", "delta_ms": {"p50_ms": 20, "p95_ms": 10},
            "control_drift_ms": {"p50_ms": 20, "p95_ms": 20},
            "delta_by_control_ms": {
                "off_before": {"p50_ms": 30, "p95_ms": 30},
                "off_after": {"p50_ms": 10, "p95_ms": 10},
            },
        }
    if issue == "timeout":
        assert cdn["reasons"] == ["incomplete_series"]
        assert cdn["incomplete_series"] == ["selective"]
    if issue in ("different_peer", "schedule"):
        assert comparison["outcome_comparisons"]["cdn"] == {
            "result": "PARTIAL", "reasons": [expected_reason],
        }
    if issue == "schedule":
        assert comparison["outcome_comparisons"]["page"] == {
            "result": "PARTIAL", "reasons": ["schedule_mismatch"],
        }


def test_split_control_reports_drift_independently_of_latency_and_client_outcomes():
    before, after = run(65, count=10), run(100, count=10)
    before["samples"]["cdn"] = [(100, 0)] * 10
    after["samples"]["cdn"] = [(59, 0)] * 10
    active = run(77)
    result = latency.compare(before, active, off_after=after)
    assert result["result"] == "COMPARABLE_CLIENT_TIMES"
    assert result["control_drift_limit_pct"] == 35
    assert result["control_comparable"] is False
    assert result["control_stability"] == {
        "page": {"result": "STABLE", "p50_drift_pct": 35.0},
        "cdn": {"result": "DRIFT", "p50_drift_pct": 41.0},
    }
    assert result["client_latency_ready_by_target"] == {"page": True, "cdn": False}
    assert result["client_latency_ready"] is False

    after["samples"]["cdn"] = [(100, 0)] * 10
    result = latency.compare(before, active, off_after=after)
    assert result["client_latency_ready_by_target"] == {"page": True, "cdn": True}
    assert result["client_latency_ready"] is True

    active["samples"]["page"][0] = "curl_exit_28_tls"
    result = latency.compare(before, active, off_after=after)
    assert result["client_latency_ready_by_target"] == {"page": False, "cdn": True}
    assert result["client_latency_ready"] is False

    after["samples"]["cdn"][0] = "curl_exit_28_tls"
    result = latency.compare(before, active, off_after=after)
    assert result["result"] == "PARTIAL"
    assert result["control_stability"]["page"] == {"result": "STABLE", "p50_drift_pct": 35.0}
    assert result["control_stability"]["cdn"] == {
        "result": "UNCOMPARABLE", "reason": "incomplete_series",
    }
    assert result["outcome_comparisons"]["cdn"]["result"] == "COMPARABLE_CLIENT_OUTCOMES"


def test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error():
    before, after = run(10, count=10), run(30, count=10)
    active = run(40)
    before["samples"]["page"][0] = "curl_exit_28_tls"
    active["samples"]["page"][:2] = ["curl_exit_28_tls", "curl_exit_28_tls"]
    active["samples"]["cdn"][0] = "process_timeout"

    result = latency.compare(before, active, off_after=after)
    assert result["result"] == "PARTIAL" and "delta_ms" not in result
    assert result["outcome_comparisons"]["page"] == {
        "result": "COMPARABLE_CLIENT_OUTCOMES",
        "delta_pp": {"failure": 5, "tls_timeout": 5},
        "delta_by_control_pp": {
            "off_before": {"failure": 0, "tls_timeout": 0},
            "off_after": {"failure": 10, "tls_timeout": 10},
        },
    }
    assert result["outcome_comparisons"]["cdn"]["delta_pp"] == {"failure": 5, "tls_timeout": 0}

    after["samples"]["page"].pop()
    result = latency.compare(before, active, off_after=after)
    assert result["outcome_comparisons"]["page"] == {
        "result": "PARTIAL", "reasons": ["incomplete_attempts"], "incomplete_series": ["off_after"],
    }
    assert result["outcome_comparisons"]["cdn"]["result"] == "COMPARABLE_CLIENT_OUTCOMES"


def test_comparison_summarizes_successful_phase_timings_without_using_failed_requests():
    before = run(40, count=10)
    after = run(80, count=10)
    active = run(40)
    before["samples"]["page"][0] = (40, 57427, {"tls": 15})
    after["samples"]["page"][0] = (80, 57427, {"tls": 42})
    active["samples"]["page"][0] = "curl_exit_28_tls"
    result = latency.compare(before, active, off_after=after)
    groups = result["groups"]
    assert groups["off_before"]["page"]["phase_ms"]["tls"]["p50_ms"] == 15
    assert groups["off_after"]["page"]["phase_ms"]["tls"]["p50_ms"] == 42
    assert groups["off"]["page"]["phase_ms"]["tls"]["succeeded"] == 2
    assert groups["selective"]["page"]["phase_ms"] == {}
    assert "delta_ms" not in result


def test_profile_comparison_names_both_modes_and_rejects_partial_or_mismatched_results():
    seqovl, hostfakesplit = run(40), run(30)
    result = latency.compare(seqovl, hostfakesplit, profiles=True)
    assert set(result["groups"]) == {"seqovl", "hostfakesplit_md5"}
    assert result["delta_ms"]["page"] == {"p50_ms": -10, "p95_ms": -10}
    assert latency.compare(seqovl, run(30, size=1), profiles=True)["result"] == "PARTIAL"
    hostfakesplit["samples"]["page"][0] = "curl_exit_28_tls"
    assert "delta_ms" not in latency.compare(seqovl, hostfakesplit, profiles=True)


def test_compare_window_uses_standard_files_and_reports_incomplete_input(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(sys, "argv", ["selective_https_latency", "compare-window", str(tmp_path)])
    for filename, values in (
        ("off-before.json", run(40, count=10)),
        ("hostfakesplit_md5.json", run(35)),
        ("off-after.json", run(50, count=10)),
    ):
        (tmp_path / filename).write_text(json.dumps(values), encoding="utf-8")
    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["result"] == "COMPARABLE_CLIENT_TIMES"
    assert result["delta_ms"]["page"]["p50_ms"] == -10
    assert "latency_acceptance" not in result
    assert result["latency_readiness"] == {
        "windows": [{
            "client_latency_ready": True,
            "client_latency_ready_by_target": {"page": True, "cdn": True},
        }],
        "ready_windows": 1,
        "ready_windows_by_target": {"page": 1, "cdn": 1},
    }

    selected = run(35)
    selected["samples"]["cdn"][0] = "curl_exit_28_tls"
    (tmp_path / "hostfakesplit_md5.json").write_text(json.dumps(selected), encoding="utf-8")
    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["result"] == "PARTIAL" and "delta_ms" not in result
    assert result["target_comparisons"]["page"]["delta_ms"]["p50_ms"] == -10
    assert result["target_comparisons"]["cdn"]["incomplete_series"] == ["selective"]
    assert result["outcome_comparisons"]["cdn"]["delta_pp"] == {"failure": 5, "tls_timeout": 5}
    assert result["latency_readiness"] == {
        "windows": [{
            "client_latency_ready": False,
            "client_latency_ready_by_target": {"page": True, "cdn": False},
        }],
        "ready_windows": 0,
        "ready_windows_by_target": {"page": 1, "cdn": 0},
    }

    (tmp_path / "off-after.json").write_text("", encoding="utf-8")
    assert latency.main() == 2
    assert json.loads(capsys.readouterr().out) == {"result": "INVALID_SERIES"}
    (tmp_path / "off-after.json").unlink()
    assert latency.main() == 2
    assert json.loads(capsys.readouterr().out) == {"result": "MISSING_SERIES"}


@pytest.mark.parametrize("command", ["compare-window", "compare"])
@pytest.mark.parametrize(("off", "active", "timeout", "client_blockers", "profile_blockers"), [
    ("CONFIRMED_NO_PATH", "PASS", False, [], []),
    ("CONFIRMED_NO_PATH", "UNCONFIRMED", False, [], ["selective_path_unconfirmed"]),
    ("CONFIRMED_NO_PATH", "PASS", True, ["client_latency_not_ready"], ["client_latency_not_ready"]),
    ("UNCONFIRMED", "PASS", False, ["off_path_unconfirmed"], ["off_path_unconfirmed"]),
    ("CONFIRMED_NO_PATH", None, False, [], ["selective_path_unconfirmed"]),
])
def test_compare_window_reports_client_and_profile_latency_acceptance(
    tmp_path, monkeypatch, capsys, command, off, active, timeout, client_blockers, profile_blockers,
):
    selected = run(35)
    if timeout:
        selected["samples"]["page"][0] = "curl_exit_28_tls"
    for filename, values in (
        ("off-before.json", run(40, count=10)),
        ("hostfakesplit_md5.json", selected),
        ("off-after.json", run(50, count=10)),
    ):
        (tmp_path / filename).write_text(json.dumps(values), encoding="utf-8")
    argv = ["selective_https_latency", command]
    if command == "compare-window":
        argv.append(str(tmp_path))
    else:
        argv.extend((
            str(tmp_path / "off-before.json"), str(tmp_path / "hostfakesplit_md5.json"),
            "--off-after", str(tmp_path / "off-after.json"),
        ))
    argv.extend(("--path-off", off))
    if active is not None:
        argv.extend(("--path-selective", active))
    monkeypatch.setattr(sys, "argv", argv)
    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["latency_readiness"]["ready_windows"] == int(not timeout)
    assert result["latency_readiness"]["ready_windows_by_target"] == {
        "page": int(not timeout), "cdn": 1,
    }
    assert result["latency_acceptance"] == {
        "client": {
            "result": "UNCOMPARABLE" if client_blockers else "OBSERVED",
            "blockers": client_blockers,
        },
        "profile": {
            "result": "UNCOMPARABLE" if profile_blockers else "OBSERVED",
            "blockers": profile_blockers,
        },
    }


def test_compare_requires_split_control_when_path_verdicts_are_provided(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [
        "selective_https_latency", "compare", "before.json", "active.json",
        "--path-off", "CONFIRMED_NO_PATH",
    ])
    with pytest.raises(SystemExit) as exc:
        latency.main()
    assert exc.value.code == 2
    assert "require --off-after" in capsys.readouterr().err


def test_compare_outcome_windows_combines_attempts_and_keeps_target_checks(
    tmp_path, monkeypatch, capsys,
):
    windows = []
    for index, (page_timeouts, cdn_timeouts) in enumerate(((2, 1), (1, 0))):
        directory = tmp_path / str(index)
        directory.mkdir()
        windows.append(directory)
        before, active, after = run(10, count=10), run(14), run(10, count=10)
        for target, count in (("page", page_timeouts), ("cdn", cdn_timeouts)):
            active["samples"][target][:count] = ["curl_exit_28_tls"] * count
        filenames = ("off-before.json", "hostfakesplit_md5.json", "off-after.json")
        for leg, (name, data) in enumerate(zip(filenames, (before, active, after), strict=True)):
            started = 100 * index + 10 * leg
            data.update(started_unix=started, ended_unix=started + 5)
            (directory / name).write_text(json.dumps(data), encoding="utf-8")
    argv = ["selective_https_latency", "compare-outcome-windows", *map(str, windows)]
    monkeypatch.setattr(sys, "argv", argv)

    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["result"] == "COMPARABLE_CLIENT_OUTCOMES"
    assert result["outcome_comparisons"]["page"]["groups"]["selective"] == {
        "attempted": 40, "failed": 3, "error_counts": {"curl_exit_28_tls": 3},
    }
    assert result["outcome_comparisons"]["page"]["delta_pp"] == {"failure": 7.5, "tls_timeout": 7.5}
    cdn = result["outcome_comparisons"]["cdn"]
    assert cdn["delta_pp"] == {"failure": 2.5, "tls_timeout": 2.5}
    assert [row["page"]["delta_pp"]["failure"] for row in result["windows"]] == [10, 5]
    assert result["latency_readiness"] == {
        "windows": [
            {
                "client_latency_ready": False,
                "client_latency_ready_by_target": {"page": False, "cdn": False},
            },
            {
                "client_latency_ready": False,
                "client_latency_ready_by_target": {"page": False, "cdn": True},
            },
        ],
        "ready_windows": 0,
        "ready_windows_by_target": {"page": 0, "cdn": 1},
    }
    assert "192.0.2" not in json.dumps(result)

    for file in windows[1].glob("*.json"):
        data = json.loads(file.read_text(encoding="utf-8"))
        data["peers"]["page"] = "192.0.2.3"
        file.write_text(json.dumps(data), encoding="utf-8")
    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["result"] == "PARTIAL"
    assert result["outcome_comparisons"]["page"] == {
        "result": "PARTIAL", "reasons": ["peer_mismatch"],
    }
    assert result["outcome_comparisons"]["cdn"] == cdn

    monkeypatch.setattr(sys, "argv", [*argv, str(windows[0])])
    assert latency.main() == 2
    assert json.loads(capsys.readouterr().out) == {"result": "INVALID_SERIES"}


def test_compare_outcome_windows_reports_observed_delta_ranges():
    windows = []
    for index, (page_timeouts, cdn_timeouts) in enumerate(((2, 1), (1, 0), (6, 0))):
        before, active, after = run(10, count=10), run(14), run(10, count=10)
        active["samples"]["page"][:page_timeouts] = ["curl_exit_28_tls"] * page_timeouts
        active["samples"]["cdn"][:cdn_timeouts] = ["curl_exit_28_tls"] * cdn_timeouts
        for leg, series in enumerate((before, active, after)):
            started = 100 * index + 10 * leg
            series.update(started_unix=started, ended_unix=started + 5)
        windows.append((before, active, after))

    result = latency.compare_outcome_windows(windows)

    assert result["result"] == "COMPARABLE_CLIENT_OUTCOMES"
    page, cdn = (result["outcome_comparisons"][target] for target in ("page", "cdn"))
    assert page["groups"]["selective"]["failed"] == 9
    assert page["groups"]["off"]["attempted"] == 60
    assert page["delta_pp"] == {"failure": 15, "tls_timeout": 15}
    assert page["delta_pp_range"] == {
        "failure": {"min": 5, "max": 30}, "tls_timeout": {"min": 5, "max": 30},
    }
    assert cdn["delta_pp"] == {"failure": 1.667, "tls_timeout": 1.667}
    assert cdn["delta_pp_range"] == {
        "failure": {"min": 0, "max": 5}, "tls_timeout": {"min": 0, "max": 5},
    }


def test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range():
    windows = []
    for index in range(2):
        before, active, after = run(10, count=10), run(14), run(10, count=10)
        if index == 1:
            active["samples"]["page"][:3] = ["curl_exit_28_tls"] * 2 + ["curl_exit_28_first_byte"]
        for leg, series in enumerate((before, active, after)):
            started = 100 * index + 10 * leg
            series.update(started_unix=started, ended_unix=started + 5)
        windows.append((before, active, after))

    result = latency.compare_outcome_windows(windows)

    assert result["windows"][1]["page"]["delta_pp"] == {
        "failure": 15, "tls_timeout": 10, "first_byte_timeout": 5,
    }
    by_control = result["windows"][1]["page"]["delta_by_control_pp"]
    assert by_control["off_before"]["first_byte_timeout"] == 5
    assert by_control["off_after"]["first_byte_timeout"] == 5
    page = result["outcome_comparisons"]["page"]
    assert page["delta_pp"] == {"failure": 7.5, "tls_timeout": 5, "first_byte_timeout": 2.5}
    assert page["delta_pp_range"]["first_byte_timeout"] == {"min": 0, "max": 5}
    assert page["groups"]["selective"]["error_counts"]["curl_exit_28_first_byte"] == 1
    assert "first_byte_timeout" not in result["outcome_comparisons"]["cdn"]["delta_pp"]


def test_compare_outcome_windows_keeps_unconfirmed_path_separate(tmp_path, monkeypatch, capsys):
    directories = []
    filenames = ("off-before.json", "hostfakesplit_md5.json", "off-after.json")
    for index in range(4):
        directory = tmp_path / str(index)
        directory.mkdir()
        directories.append(str(directory))
        before, active, after = run(10, count=10), run(14), run(10, count=10)
        if index == 2:
            active["samples"]["page"][0] = "curl_exit_28_tls"
            active["samples"]["cdn"][0] = "curl_exit_28_tls"
        elif index == 3:
            active["samples"]["page"][:8] = ["curl_exit_28_tls"] * 8
        for leg, (name, data) in enumerate(zip(filenames, (before, active, after), strict=True)):
            started = 100 * index + 10 * leg
            data.update(started_unix=started, ended_unix=started + 5)
            (directory / name).write_text(json.dumps(data), encoding="utf-8")
    argv = ["selective_https_latency", "compare-outcome-windows", *directories[:2]]
    monkeypatch.setattr(sys, "argv", [*argv, "--unconfirmed-window", directories[2]])

    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    page = result["outcome_comparisons"]["page"]
    assert page["groups"]["selective"]["attempted"] == 40
    assert page["delta_pp"] == {"failure": 0, "tls_timeout": 0}
    assert len(result["windows"]) == 2
    assert result["unconfirmed_windows"][0]["page"]["delta_pp"] == {"failure": 5, "tls_timeout": 5}
    assert "unconfirmed_summary" not in result
    assert "192.0.2" not in json.dumps(result)

    monkeypatch.setattr(sys, "argv", [
        *argv, "--unconfirmed-window", directories[2], "--unconfirmed-window", directories[3],
    ])
    assert latency.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["outcome_comparisons"]["page"] == page
    page_summary = result["unconfirmed_summary"]["page"]
    cdn_summary = result["unconfirmed_summary"]["cdn"]
    assert page_summary["groups"]["selective"]["attempted"] == 40
    assert page_summary["delta_pp"] == {"failure": 22.5, "tls_timeout": 22.5}
    assert page_summary["delta_pp_range"]["tls_timeout"] == {"min": 5, "max": 40}
    assert cdn_summary["delta_pp"] == {"failure": 2.5, "tls_timeout": 2.5}
    assert cdn_summary["delta_pp_range"]["tls_timeout"] == {"min": 0, "max": 5}
    assert len(result["unconfirmed_windows"]) == 2
    assert result["latency_readiness"]["ready_windows"] == 2
    assert result["latency_readiness"]["ready_windows_by_target"] == {"page": 2, "cdn": 2}
    unconfirmed_readiness = result["unconfirmed_latency_readiness"]
    assert unconfirmed_readiness["ready_windows"] == 0
    assert unconfirmed_readiness["ready_windows_by_target"] == {"page": 0, "cdn": 1}

    monkeypatch.setattr(sys, "argv", [*argv, "--unconfirmed-window", directories[0]])
    assert latency.main() == 2
    assert json.loads(capsys.readouterr().out) == {"result": "INVALID_SERIES"}
