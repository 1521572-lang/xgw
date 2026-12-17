import json

import pytest

from docs.helpers import m4a_sqm_session as session


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def trial(pair, kind, rate):
    return {
        "pair": pair,
        "discipline": kind,
        "qdisc": [{"kind": kind, "root": True}],
        "receive_mbps": rate,
        "loaded_rtt": {"sent": 20, "received": 20, "p95_ms": 4.0},
    }


@pytest.fixture
def readings(tmp_path):
    write(tmp_path / "CALIBRATION.json", trial(1, "fq_codel", 20))
    for pair in range(1, 4):
        order = ["fq_codel", "cake"] if pair % 2 else ["cake", "fq_codel"]
        for offset, kind in enumerate(order):
            rate = 20 if kind == "fq_codel" else 19
            write(tmp_path / f"RUN-{pair}-{offset}.json", trial(pair, kind, rate))
            if kind == "cake":
                write(tmp_path / f"RESTORED-{pair}-{offset}.json", {"status": "restored"})
    return tmp_path


def test_compares_session_with_three_verified_rollbacks(readings):
    result = session.summarize(readings, "synthetic")
    assert result["status"] == "compared"
    assert result["pair_count"] == 3
    assert result["verified_rollbacks"] == 3
    assert result["cake_minus_fq_codel"]["throughput_percent"] == pytest.approx(-5)


@pytest.mark.parametrize("receipt", [None, {"status": "blocked"}, {"status": "already_restored"}])
def test_one_missing_or_failed_rollback_blocks_session(readings, receipt):
    path = readings / "RESTORED-2-0.json"
    if receipt is None:
        path.unlink()
    else:
        write(path, receipt)
    with pytest.raises(ValueError, match="rollback_unverified"):
        session.summarize(readings, "synthetic")


def test_requires_calibration_with_fq_codel(readings):
    write(readings / "CALIBRATION.json", trial(1, "cake", 20))
    with pytest.raises(ValueError, match="invalid_calibration"):
        session.summarize(readings, "wan")


def test_preserves_baseline_drift_result(readings):
    write(readings / "RUN-3-0.json", trial(3, "fq_codel", 25))
    result = session.summarize(readings, "wan")
    assert result["status"] == "baseline_drift"
    assert "cake_minus_fq_codel" not in result
