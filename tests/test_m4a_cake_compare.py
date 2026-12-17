import pytest

from docs.helpers import m4a_cake_compare as comparison


def trial(pair, discipline, mbps, p95, *, received=40):
    return {
        "pair": pair,
        "discipline": discipline,
        "qdisc": [{"kind": discipline, "root": True, "device": "private-device"}],
        "receive_mbps": mbps,
        "loaded_rtt": {"p95_ms": p95, "sent": 40, "received": received},
    }


@pytest.fixture
def payload():
    return {
        "calibration_mbps": 8.0,
        "runs": [
            trial(1, "fq_codel", 8.00, 110.0),
            trial(1, "cake", 6.81, 24.0),
            trial(2, "cake", 7.00, 19.0),
            trial(2, "fq_codel", 8.43, 92.4),
            trial(3, "fq_codel", 8.09, 98.2),
            trial(3, "cake", 6.88, 28.6, received=39),
        ],
    }


def test_comparison_uses_pairs_and_reports_latency_throughput_and_loss(payload):
    result = comparison.compare(payload, "synthetic")
    assert result["scope"] == "synthetic"
    assert result["pair_count"] == 3
    assert result["status"] == "compared"
    assert result["max_fq_codel_drift_percent"] == pytest.approx(5.375)
    assert result["cake_minus_fq_codel"] == pytest.approx({
        "loaded_p95_ms": -73.4,
        "throughput_percent": (6.88 / 8.09 - 1) * 100,
        "loss_percentage_points": 0.0,
    })
    assert result["paired_deltas"][2]["loss_percentage_points"] == 2.5
    assert "private-device" not in repr(result)


def test_control_drift_prevents_pooled_result(payload):
    payload["runs"][3]["receive_mbps"] = 9.3
    result = comparison.compare(payload, "wan")
    assert result["status"] == "baseline_drift"
    assert result["max_fq_codel_drift_percent"] == pytest.approx(16.25)
    assert "cake_minus_fq_codel" not in result


def test_accepts_existing_fifteen_percent_boundary(payload):
    payload["runs"][0]["receive_mbps"] = 9.2
    assert comparison.compare(payload, "synthetic")["status"] == "compared"


def test_total_ping_loss_cannot_look_like_a_latency_improvement(payload):
    payload["runs"][5]["loaded_rtt"].update(received=0, p95_ms=None)
    result = comparison.compare(payload, "wan")
    assert result["status"] == "missing_loaded_rtt"
    assert result["runs_without_replies"] == 1
    assert "cake_minus_fq_codel" not in result


def test_unpaired_input_cannot_be_compared(payload):
    payload["runs"].pop()
    with pytest.raises(ValueError, match="expected_complete_pairs"):
        comparison.compare(payload, "synthetic")


def test_non_alternating_order_is_rejected(payload):
    payload["runs"][2:4] = reversed(payload["runs"][2:4])
    with pytest.raises(ValueError, match="expected_alternating_disciplines"):
        comparison.compare(payload, "synthetic")


@pytest.mark.parametrize(("field", "value", "code"), [
    ("pair", 2, "invalid_pair_order"),
    ("receive_mbps", float("nan"), "invalid_number"),
    ("qdisc", [{"kind": "cake", "root": True}], "unexpected_root_qdisc"),
    ("loaded_rtt", {"sent": 41, "received": 39, "p95_ms": 90}, "unequal_ping_budgets"),
    ("loaded_rtt", {"sent": 40, "received": 0, "p95_ms": 0}, "rtt_reported_without_replies"),
])
def test_bad_input_cannot_be_used_as_evidence(payload, field, value, code):
    payload["runs"][0][field] = value
    with pytest.raises(ValueError, match=code):
        comparison.compare(payload, "synthetic")
