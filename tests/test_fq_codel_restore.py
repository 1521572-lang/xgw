import json

import pytest

from docs.helpers import fq_codel_restore as restore


@pytest.fixture
def baseline():
    return [{
        "root": True,
        "kind": "fq_codel",
        "handle": "1a:",
        "refcnt": 2,
        "options": {
            "limit": 2048,
            "flows": 512,
            "quantum": 1000,
            "target": 6999,
            "interval": 109999,
            "memory_limit": 4194304,
            "drop_batch": 32,
            "ce_threshold": 1999,
            "ce_threshold_selector": 1,
            "ce_threshold_mask": 3,
        },
    }]


def test_explicit_queue_preserves_handle_units_and_disabled_ecn(baseline):
    queue = restore.parse_queue(baseline, "wan0")
    assert restore.restore_plan(queue, [], "wan0", "") == {
        "mode": "explicit",
        "restore_argv": [
            "tc", "qdisc", "replace", "dev", "wan0", "root", "handle", "1a:", "fq_codel",
            "limit", "2048", "flows", "512", "quantum", "1000", "target", "7000us",
            "interval", "110000us", "memory_limit", "4194304", "drop_batch", "32", "noecn",
            "ce_threshold", "2000us", "ce_threshold_selector", "0x1/0x3",
        ],
    }


def test_exact_tick_and_zero_ce_threshold_need_no_adjustment(baseline):
    baseline[0]["options"].update(target=128, interval=12800, ce_threshold=0)
    queue = restore.parse_queue(baseline, "wan0")
    argv = restore.restore_plan(queue, [], "wan0", "")["restore_argv"]
    assert argv[argv.index("target") + 1] == "128us"
    assert argv[argv.index("interval") + 1] == "12800us"
    assert argv[argv.index("ce_threshold") + 1] == "0us"


@pytest.mark.parametrize(("field", "dumped_us"), [
    ("target", 42),
    ("interval", 2**32 - 1),
    ("ce_threshold", 2**32 - 2),
])
def test_unrepresentable_time_blocks_plan(baseline, field, dumped_us):
    baseline[0]["options"][field] = dumped_us
    queue = restore.parse_queue(baseline, "wan0")
    with pytest.raises(ValueError, match="unrepresentable_time"):
        restore.restore_plan(queue, [], "wan0", "")


def test_default_queue_requires_matching_kernel_default(baseline):
    baseline[0]["handle"] = "0:"
    queue = restore.parse_queue(baseline, "wan0")
    with pytest.raises(ValueError, match="kernel_default_is_not_fq_codel"):
        restore.restore_plan(queue, [], "wan0", "cake")
    assert restore.restore_plan(queue, [], "wan0", "fq_codel") == {
        "mode": "kernel_default",
        "restore_argv": ["tc", "qdisc", "del", "dev", "wan0", "root"],
    }


@pytest.mark.parametrize(("key", "value", "code"), [
    ("kind", "cake", "expected_fq_codel_root"),
    ("dev", "lan0", "expected_fq_codel_root"),
    ("handle", "1:2", "invalid_handle"),
    ("offloaded", True, "unsupported_queue_attachment"),
    ("ingress_block", 4, "unsupported_queue_attachment"),
])
def test_unrestorable_metadata_is_rejected(baseline, key, value, code):
    baseline[0][key] = value
    with pytest.raises(ValueError, match=code):
        restore.parse_queue(baseline, "wan0")


@pytest.mark.parametrize(("key", "value", "code"), [
    ("unknown", 1, "unsupported_options"),
    ("drop_batch", None, "invalid_option"),
    ("target", True, "invalid_option"),
    ("memory_limit", 2**32 - 1, "invalid_option"),
    ("ce_threshold_selector", 255, "invalid_option"),
    ("ecn", "on", "invalid_option"),
])
def test_unrestorable_options_are_rejected(baseline, key, value, code):
    baseline[0]["options"][key] = value
    with pytest.raises(ValueError, match=code):
        restore.parse_queue(baseline, "wan0")


def test_additional_qdisc_or_filter_blocks_restore(baseline):
    with pytest.raises(ValueError, match="expected_single_root"):
        restore.parse_queue([*baseline, {"kind": "clsact"}], "wan0")
    queue = restore.parse_queue(baseline, "wan0")
    with pytest.raises(ValueError, match="expected_empty_root_filters"):
        restore.restore_plan(queue, [{"kind": "flower"}], "wan0", "")


@pytest.mark.parametrize("changed", [None, "ecn", "target"])
def test_verify_ignores_counters_but_checks_queue_options(
    tmp_path, baseline, capsys, monkeypatch, changed,
):
    original = tmp_path / "before.json"
    previous_filters = tmp_path / "filters.json"
    restored = tmp_path / "after.json"
    original.write_text(json.dumps(baseline))
    previous_filters.write_text("[]")
    baseline[0]["refcnt"] = 1
    baseline[0]["drops"] = 5
    if changed == "ecn":
        baseline[0]["options"]["ecn"] = True
    if changed == "target":
        baseline[0]["options"]["target"] -= 1
    restored.write_text(json.dumps(baseline))
    monkeypatch.setattr("sys.argv", [
        "fq_codel_restore", "--interface", "wan0", "--filters", str(previous_filters),
        "--restored", str(restored), str(original),
    ])
    assert restore.main() == int(changed is not None)
    assert json.loads(capsys.readouterr().out) == (
        {"status": "blocked", "reason": "queue_changed"} if changed else {"status": "restored"}
    )
