import json

import pytest

from xgw.desync import client


def sample(at, overflow, netlink, **fields):
    return {"at": at, "epoch": "a" * 32, "series": 1,
            "overflow": overflow, "netlink": netlink} | fields


def row(at, counters, **fields):
    return {"at": at, "config_key": "private", "mode": "selective", "engine_mode": "off",
            "fresh": True, "policy_matched": True, "state": "active",
            "queue_loss_sample": counters} | fields


def summarize(tmp_path, *rows):
    path = tmp_path / "queue.jsonl"
    path.write_text("\n".join(json.dumps(item) for item in rows), encoding="utf-8")
    return client.analyze(path)["queue_losses"]


def test_monitor_uses_kernel_sample_time_and_exports_only_aggregate_drops(tmp_path, monkeypatch):
    monkeypatch.setattr(client.time, "time", lambda: 110)
    counter = sample(100, 10, 30, socket="private")
    state = {"zapret2": {"evidence": {"queue_loss_sample": counter}}}
    assert client.observation(state)["queue_loss_sample"] == sample(100, 10, 30)

    stats = summarize(tmp_path, row(110, counter), row(120, counter),
                      row(150, sample(140, 13, 30)), row(167, sample(160, 13, 33)))
    assert stats == {
        "samples_with_counters": 4,
        "by_policy": {"selective/off": {
            "intervals": 2, "seconds": 60, "overflow_delta": 3, "netlink_delta": 3}},
    }
    assert counter["epoch"] not in json.dumps(stats)


@pytest.mark.parametrize("after", [
    row(130, None), row(130, sample(130, 50, 50, series=2)),
    row(130, sample(130, 50, 50, epoch="b" * 32)),
    row(130, sample(130, 50, 50), config_key="changed"),
    row(130, sample(130, 50, 50), state="fallback"),
    row(130, sample(130, 50, 50), policy_matched=False),
    row(130, sample(130, 50, 50), fresh=False),
    row(130, sample(39, 50, 50)), row(130, sample(131, 50, 50)),
    row(130, sample(130, 11, 7)), row(130, sample(130, 50, True)),
    row(800, sample(795, 50, 50)), row(89, sample(82, 50, 50)),
])
def test_monitor_does_not_add_drops_across_discontinuities(tmp_path, after):
    stats = summarize(tmp_path, row(100, sample(90, 10, 8)), after)
    assert stats["by_policy"] == {}


def test_monitor_distinguishes_measured_zero_from_unavailable_counters(tmp_path):
    result = summarize(tmp_path, row(100, sample(95, 8, 6)), row(120, sample(110, 8, 6)))
    assert result["by_policy"]["selective/off"] == {
        "intervals": 1, "seconds": 15, "overflow_delta": 0, "netlink_delta": 0,
    }
    assert summarize(tmp_path, row(100, None), row(120, None)) == {
        "samples_with_counters": 0, "by_policy": {},
    }


def test_monitor_reports_observed_peak_pending_separately_from_loss(tmp_path, monkeypatch):
    monkeypatch.setattr(client.time, "time", lambda: 100)
    counter = sample(95, 8, 6, pending_packets=7, socket="private")
    state = {"zapret2": {"evidence": {"queue_loss_sample": counter}}}
    assert client.observation(state)["queue_loss_sample"] == sample(95, 8, 6, pending_packets=7)
    stats = summarize(
        tmp_path, row(100, counter),
        row(120, sample(115, 8, 6, pending_packets=0)),
        row(140, sample(135, 9, 6, pending_packets=True)),
        row(160, sample(155, 9, 6, pending_packets=99), policy_matched=False),
        row(180, sample(80, 9, 6, pending_packets=99)),
        row(200, sample(195, 9, 6, pending_packets=0), mode="off", engine_mode="auto"),
    )
    assert stats["peak_pending_packets_by_policy"] == {"selective/off": 7, "off/auto": 0}
    assert stats["by_policy"]["selective/off"]["overflow_delta"] == 1


@pytest.mark.parametrize(("mode", "engine", "strategy", "expected"), [
    ("off", "auto", "hostfakesplit", "hostfakesplit"),
    ("selective", "off", "multisplit", "multisplit"),
    ("standalone", "auto", "multisplit", "multisplit"),
    ("selective", "off", "hostfakesplit", None),
    ("off", "auto", "multisplit", None),
    ("off", "off", "seqovl", None),
    ("standalone", "off", "private-label", None),
])
def test_monitor_whitelists_the_effective_strategy(mode, engine, strategy, expected, monkeypatch):
    monkeypatch.setattr(client.time, "time", lambda: 100)
    counter = sample(95, 1, 0, pending_packets=2)
    card = row(100, counter, mode=mode, engine_mode=engine, strategy=strategy)
    card["configured_strategy"] = "unused-strategy"
    card["evidence"] = {"queue_loss_sample": counter}
    assert client.observation({"zapret2": card}).get("strategy") == expected
    assert "strategy" not in client.observation({"zapret2": {**card, "policy_matched": False}})
    assert "strategy" not in client.observation({"zapret2": {**card, "evidence": {}}})


def test_monitor_separates_strategy_intervals_without_changing_policy_totals(tmp_path):
    stats = summarize(
        tmp_path, row(100, sample(95, 0, 0, pending_packets=0), strategy="multisplit"),
        row(120, sample(115, 2, 1, pending_packets=7), strategy="multisplit"),
        row(140, sample(135, 9, 4, pending_packets=1), strategy="multidisorder"),
        row(160, sample(155, 9, 5, pending_packets=2), strategy="multidisorder"),
        row(180, sample(80, 10, 5, pending_packets=99), strategy="multisplit"),
        row(200, sample(195, 10, 5, pending_packets=99), strategy="private-label"),
        row(220, sample(215, 10, 5, pending_packets=99),
            strategy="multisplit", policy_matched=False),
        row(240, sample(235, 10, 5, pending_packets=99), strategy="multisplit", state="fallback"),
    )
    assert stats["by_policy"]["selective/off"] == {
        "intervals": 3, "seconds": 60, "overflow_delta": 9, "netlink_delta": 5,
    }
    assert stats["by_strategy"] == {"selective/off": {
        "multisplit": {
            "samples_with_counters": 2, "peak_pending_packets": 7,
            "intervals": 1, "seconds": 20, "overflow_delta": 2, "netlink_delta": 1,
        },
        "multidisorder": {
            "samples_with_counters": 2, "peak_pending_packets": 2,
            "intervals": 1, "seconds": 20, "overflow_delta": 0, "netlink_delta": 1,
        },
    }}


def test_monitor_requires_the_same_revision_and_owner_series_for_profile_losses(tmp_path):
    stats = summarize(
        tmp_path, row(100, sample(95, 0, 0, series=1), strategy="seqovl"),
        row(120, sample(115, 2, 1, series=2), strategy="seqovl"),
        row(140, sample(135, 3, 1, series=2), strategy="seqovl", config_key="another"),
        row(160, sample(155, 5, 1, series=2), strategy="seqovl", config_key="another"),
    )
    assert stats["by_strategy"]["selective/off"]["seqovl"] == {
        "samples_with_counters": 4,
        "intervals": 1, "seconds": 20, "overflow_delta": 2, "netlink_delta": 0,
    }


def test_monitor_reports_observed_drains_and_largest_sample_gap(tmp_path):
    stats = summarize(
        tmp_path, row(100, sample(95, 1, 0, pending_packets=5), strategy="multisplit"),
        row(110, sample(101, 1, 0, pending_packets=0), strategy="multisplit"),
        row(120, sample(117, 1, 0, pending_packets=4), strategy="multisplit"),
        row(145, sample(140, 2, 0, pending_packets=0), strategy="multisplit"),
        row(155, sample(151, 2, 0, pending_packets=0), strategy="multisplit"),
    )
    profile = stats["by_strategy"]["selective/off"]["multisplit"]
    assert profile["observed_drains"] == 2
    assert profile["max_drain_sample_gap_s"] == 23
    assert stats["by_policy"]["selective/off"]["seconds"] == 56


@pytest.mark.parametrize("after", [
    row(120, sample(106, 1, 0, pending_packets=0), strategy="multidisorder"),
    row(120, sample(106, 1, 0, pending_packets=0), strategy="multisplit", config_key="another"),
    row(120, sample(106, 1, 0, pending_packets=0, series=2), strategy="multisplit"),
    row(120, sample(106, 1, 0), strategy="multisplit"),
    row(120, sample(95, 1, 0, pending_packets=0), strategy="multisplit"),
    row(120, sample(30, 1, 0, pending_packets=0), strategy="multisplit"),
    row(120, sample(29, 1, 0, pending_packets=0), strategy="multisplit"),
    row(120, sample(106, 1, 0, pending_packets=0), strategy="multisplit", state="fallback"),
    row(710, sample(705, 1, 0, pending_packets=0), strategy="multisplit"),
])
def test_monitor_does_not_infer_a_drain_without_continuous_depth_samples(tmp_path, after):
    first = row(100, sample(95, 1, 0, pending_packets=8), strategy="multisplit")
    stats = summarize(tmp_path, first, after)
    for profile in stats["by_strategy"]["selective/off"].values():
        assert "observed_drains" not in profile
        assert "max_drain_sample_gap_s" not in profile


def test_monitor_uses_matching_denominators_for_netlink_delivery(tmp_path):
    stats = summarize(
        tmp_path, row(100, sample(95, 8, 6, packet_ids=20)),
        row(120, sample(115, 15, 34, packet_ids=52)),
        row(140, sample(135, 15, 36)),
        row(160, sample(155, 15, 36, packet_ids=60)),
        row(180, sample(175, 15, 36, packet_ids=68)),
    )
    assert stats["by_policy"]["selective/off"]["netlink_delta"] == 30
    assert stats["netlink_delivery_by_policy"] == {
        "selective/off": {
            "intervals": 2, "seconds": 40, "assigned_ids": 40, "failed_delivery": 28,
            "loss_fraction": 0.7,
        },
    }


@pytest.mark.parametrize("packet_ids", [True, -1, 40, 51, 1 << 32])
def test_monitor_excludes_inconsistent_delivery_denominators(tmp_path, packet_ids):
    stats = summarize(tmp_path, row(100, sample(95, 0, 10, packet_ids=50)),
                      row(120, sample(115, 0, 12, packet_ids=packet_ids)))
    assert stats["by_policy"]["selective/off"]["netlink_delta"] == 2
    assert "netlink_delivery_by_policy" not in stats


def test_monitor_profiles_only_use_matching_delivery_intervals(tmp_path):
    stats = summarize(
        tmp_path, row(100, sample(95, 0, 0, packet_ids=0), strategy="multisplit"),
        row(120, sample(115, 2, 1, packet_ids=4), strategy="multisplit"),
        row(140, sample(135, 2, 2, packet_ids=7), strategy="multidisorder"),
        row(160, sample(155, 2, 2, packet_ids=7), strategy="multidisorder"),
        row(180, sample(175, 2, 2, packet_ids=8), strategy="multidisorder", config_key="another"),
        row(200, sample(195, 2, 3, packet_ids=8), strategy="multidisorder", config_key="another"),
    )
    assert stats["netlink_delivery_by_policy"] == {
        "selective/off": {
            "intervals": 3, "seconds": 60, "assigned_ids": 7, "failed_delivery": 2,
            "loss_fraction": 2 / 7,
        },
    }
    assert stats["netlink_delivery_by_strategy"] == {"selective/off": {
        "multisplit": {
            "intervals": 1, "seconds": 20, "assigned_ids": 4, "failed_delivery": 1,
            "loss_fraction": 0.25,
        },
        "multidisorder": {
            "intervals": 1, "seconds": 20, "assigned_ids": 0, "failed_delivery": 0,
            "loss_fraction": None,
        },
    }}


def test_monitor_no_assigned_ids_means_no_loss_fraction(tmp_path):
    stats = summarize(tmp_path, row(100, sample(95, 0, 0, packet_ids=0)),
                      row(120, sample(115, 1, 0, packet_ids=0)))
    assert stats["netlink_delivery_by_policy"]["selective/off"] == {
        "intervals": 1, "seconds": 20, "assigned_ids": 0, "failed_delivery": 0,
        "loss_fraction": None,
    }
