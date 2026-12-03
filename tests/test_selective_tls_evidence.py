import json

from docs.helpers.selective_tls_evidence import summarize


def sample(*, stamp=108, observed=119, at=120, **overrides):
    return {
        "mode": "selective", "fresh": True, "policy_matched": True,
        "config_key": "private-key", "observed_at": observed, "at": at,
        "probes": {"page": {
            "ok": False, "phase": "tls", "kind": "timeout", "elapsed_ms": 10087,
            "http": 0, "connect_http": 0, "bytes": 0, "started_at": stamp,
            "tls_wait": {"limit": "total", "pre_tls_ms": 87, "budget_ms": 9913,
                         "wait_ms": 10000, "tcp_sent_bytes": 517, "tcp_received_bytes": 0,
                         "private": "private-socket"},
            "url": "private-url",
        }},
        **overrides,
    }


def test_current_attempt_only_and_zero_tcp_is_preserved():
    rows = [sample(stamp=99), sample(config_key="other"), sample(fresh=False),
            sample(policy_matched=False), sample(at=131), sample(), sample(at=122)]
    result = summarize(rows, "private-key", 100, 130)
    assert result["result"] == "TLS_TIMEOUT"
    assert result["attempts"] == 1
    assert result["page"]["tls_wait"]["tcp_received_bytes"] == 0
    assert result["cdn"] is None
    assert "private" not in json.dumps(result)
    assert "started_at" not in result["page"]


def test_missing_tls_wait_and_multiple_attempts_remain_distinct():
    row = sample()
    del row["probes"]["page"]["tls_wait"]
    assert summarize([row], "private-key", 100, 130)["result"] == "PARTIAL"
    assert summarize([row, sample(stamp=109)], "private-key", 100, 130) == {
        "result": "AMBIGUOUS", "attempts": 2,
    }
    assert summarize([sample(stamp=121), sample(stamp=99)], "private-key", 100, 130) == {
        "result": "NOT_OBSERVED", "attempts": 0,
    }


def test_cdn_timestamp_must_follow_current_page():
    row = sample()
    row["probes"]["page"].update(ok=True, phase="body", kind="ok", http=200)
    del row["probes"]["page"]["tls_wait"]
    row["probes"]["cdn"] = {"ok": True, "phase": "body", "kind": "ok",
                            "http": 204, "bytes": 0, "started_at": 107}
    old = summarize([row], "private-key", 100, 130)
    assert old["result"] == "PAGE_PASS"
    assert old["cdn"] is None
    row["probes"]["cdn"]["started_at"] = 109
    current = summarize([row], "private-key", 100, 130)
    assert current["cdn"]["http"] == 204
    assert current["cdn"]["bytes"] == 0
