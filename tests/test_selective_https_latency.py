import json
from types import SimpleNamespace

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


def test_schedule_stops_instead_of_catching_up_after_long_request():
    now = 0.0

    def request(target, peer):
        nonlocal now
        now += 7.55
        return None

    result = latency.collect(PEERS, request=request, clock=lambda: now)
    assert result["samples"] == {"page": [None], "cdn": []}
    assert result["max_start_lag_ms"] == 550


def test_fetch_verifies_actual_peer_status_and_body(monkeypatch):
    observations = iter(("200 57427 0.159 192.0.2.1", "200 57427 0.159 192.0.2.9",
                         "204 12 0.040 192.0.2.1"))

    def run(argv, **kwargs):
        assert "--resolve" in argv and "--noproxy" in argv and kwargs["timeout"] == 6
        return SimpleNamespace(returncode=0, stdout=next(observations))

    monkeypatch.setattr(latency.subprocess, "run", run)
    assert latency.fetch("page", PEERS["page"]) == (159, 57427)
    assert latency.fetch("page", PEERS["page"]) is None
    assert latency.fetch("cdn", PEERS["page"]) is None


def run(times, size=57427):
    return {
        "peers": PEERS, "samples": {"page": [(times, size)] * 20, "cdn": [(7, 0)] * 20},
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
