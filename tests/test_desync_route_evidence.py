import hashlib
import io
import json
import logging
import sys
import time
from contextlib import contextmanager

import pytest

from docs.helpers import xray_config_writes
from docs.helpers.selective_route_status_watch import status_row
from xgw.apply.applier import Applier, ApplySource
from xgw.desync import route_evidence
from xgw.generator import singbox
from xgw.log import MaskingFormatter
from xgw.paths import Paths


def snapshot(ns, zapret, xray, sb):
    applied = {"outbounds": [
        {"tag": "xgw-zapret2", "protocol": "freedom"},
        {"tag": "proxy-x", "protocol": "vless"},
        {"tag": "proxy-sb", **singbox.bridge_outbound(12345, "d", "secret")},
        {"tag": "proxy-idle", "protocol": "vless"},
        {"tag": "probe-foo", "protocol": "vless"},
    ]}
    totals = {"stats": {"outbound": {
        "xgw-zapret2": {"downlink": zapret, "uplink": 7},
        "proxy-x": {"downlink": xray, "uplink": 11},
        "proxy-sb": {"downlink": sb, "uplink": 13},
        "probe-foo": {"downlink": 99999999, "uplink": 99999999},
    }}}
    return {"monotonic_ns": ns, "xray_epoch": "same", "config_sha256": "same",
            "client_zapret2_rule": True, "tags": route_evidence.counters(applied, totals)}


def test_delta_separates_direct_and_both_vpn_cores_and_does_not_assume_missing_zero():
    before = snapshot(1_000_000_000, 100, 200, 300)
    after = snapshot(3_000_000_000, 1100, 210, 900)
    result = route_evidence.deltas(before, after)
    assert result["seconds"] == 2
    groups = result["groups"]
    assert [groups[group]["downlink"] for group in route_evidence.GROUPS] == [1000, 10, 600]
    assert groups["xray"]["tags_with_unknown_counters"] == 1
    for snap in (before, after):
        del snap["tags"]["proxy-sb"]
    groups = route_evidence.deltas(before, after)["groups"]
    assert groups["sing-box"]["downlink"] is None
    assert "secret" not in str(before)


def test_rejects_restart_config_change_and_counter_reset():
    before = snapshot(1, 10, 10, 10)
    after = snapshot(2, 20, 20, 20)
    for modification in ({"xray_epoch": "new"}, {"config_sha256": "changed"}):
        with pytest.raises(ValueError, match="incomparable_snapshots"):
            route_evidence.deltas(before, after | modification)
    with pytest.raises(ValueError, match="counter_reset_or_invalid"):
        route_evidence.deltas(before, snapshot(2, 9, 20, 20))


@pytest.mark.parametrize("prefix", ["tcp:", "//"])
def test_cdn_access_match_uses_socket_window_and_xray_epoch(prefix):
    from docs.helpers.standalone_cdn_compare import route_match

    boot = "12345678123412341234123456789abc"
    epoch = f"{boot}:42:120"
    before = {**snapshot(1, 10, 10, 10), "unix": 100, "xray_epoch": epoch}
    after = {**snapshot(2, 10, 20, 10), "unix": 124, "xray_epoch": epoch}
    sample = {"local_ip": "192.0.2.1", "local_port": 50123, "actual_peer": "1.1.1.1",
              "peer": "1.1.1.1", "started": 104, "finished": 114}
    entry = {"_SYSTEMD_UNIT": "xgw-xray.service", "_BOOT_ID": boot, "_PID": "42",
             "__REALTIME_TIMESTAMP": "105000000",
             "MESSAGE": f"from 192.0.2.1:50123 accepted {prefix}1.1.1.1:443 "
                        "[tproxy-in -> xgw-zapret2]"}
    wrong_process = {**entry, "_PID": "43"}
    later = {**entry, "__REALTIME_TIMESTAMP": "120000000"}
    assert route_match(sample, [entry, wrong_process, later], before, after) == {
        "state": "observed", "group": "zapret2",
    }
    assert route_match(sample, [wrong_process, later], before, after) == {
        "state": "no_access_record",
    }
    other_prefix = "//" if prefix == "tcp:" else "tcp:"
    duplicate = {**entry, "MESSAGE": entry["MESSAGE"].replace(
        f"accepted {prefix}", f"accepted {other_prefix}",
    )}
    assert route_match(sample, [entry, duplicate], before, after) == {"state": "ambiguous"}
    assert route_match(sample, [entry], before, {**after, "xray_epoch": "changed"})["state"] == (
        "snapshots_incomparable"
    )


@pytest.mark.parametrize("prefix", ["tcp:", "//"])
def test_xray_reload_trial_matches_only_the_current_connect(tmp_path, monkeypatch, prefix):
    from docs.helpers.cdn_reload_xray_check import MEDIA, observe_route

    log = tmp_path / "xray-access.log"
    # An earlier row with the same endpoints lies outside the appended window.
    line = f"2026/11/24 19:00:00.000001 from 127.0.0.1:41000 accepted {prefix}{MEDIA}:443"
    log.write_text(f"{line} [tproxy-in -> old]\n", encoding="utf-8")

    class Connection:
        def getsockname(self):
            return ("127.0.0.1", 41000)

        def sendall(self, data):
            assert data.startswith(f"CONNECT {MEDIA}:443 ".encode())
            with log.open("a", encoding="utf-8") as stream:
                stream.write(f"{line.replace(':41000', ':41001')} [tproxy-in -> other]\n")
                stream.write(f"{line} [probe-in -> other]\n")
                stream.write(f"{line} [tproxy-in -> vpn-fixture]\n")

        def recv(self, _size):
            return b"HTTP/1.1 200 Connection established\r\n\r\n"

    @contextmanager
    def connect(_address, *, timeout):
        assert timeout == 2
        yield Connection()

    monkeypatch.setattr("docs.helpers.cdn_reload_xray_check.socket.create_connection", connect)
    assert observe_route(log, MEDIA, "vpn-fixture")


def test_live_snapshots_compare_reformatted_config_and_reject_routing_order_changes(
    tmp_path, monkeypatch,
):
    paths = Paths(root=tmp_path)
    path = paths.xray_config_file
    path.parent.mkdir(parents=True)
    config = {
        "outbounds": [{"protocol": "freedom", "tag": "xgw-zapret2"}],
        "metrics": {"listen": "127.0.0.1:2234"},
        "routing": {"rules": [
            {"outboundTag": "xgw-zapret2", "domain": ["domain:example.org"]},
            {"outboundTag": "proxy-a", "network": "tcp"},
        ]},
    }
    lock_held = False

    @contextmanager
    def lock(lock_path, **kwargs):
        nonlocal lock_held
        assert lock_path == paths.lock_file
        lock_held = True
        try:
            yield
        finally:
            lock_held = False

    stamps = iter((10, 20, 30))
    totals = iter((100, 300, 450))

    def fetch(_port, **kwargs):
        assert lock_held
        count = next(totals)
        return {"stats": {"outbound": {"xgw-zapret2": {"uplink": 10, "downlink": count}}}}

    monkeypatch.setattr(route_evidence, "file_lock", lock)
    monkeypatch.setattr(route_evidence, "_xray_epoch", lambda: "epoch")
    monkeypatch.setattr(route_evidence.metrics, "fetch_metrics", fetch)
    monkeypatch.setattr(route_evidence.time, "monotonic_ns", lambda: next(stamps))

    path.write_text(json.dumps(config), encoding="utf-8")
    first = route_evidence.snapshot(path, paths=paths)
    path.write_text(json.dumps(config, sort_keys=True, indent=4), encoding="utf-8")
    second = route_evidence.snapshot(path, paths=paths)
    result = route_evidence.deltas(first, second)
    assert result["config_bytes_changed"]
    assert result["groups"]["zapret2"]["downlink"] == 200

    legacy = {key: item for key, item in first.items() if key != "config_semantic_sha256"}
    with pytest.raises(route_evidence.EvidenceError, match="incomparable_snapshots") as error:
        route_evidence.deltas(legacy, second)
    assert error.value.field == "applied_config"

    config["routing"]["rules"].reverse()
    path.write_text(json.dumps(config), encoding="utf-8")
    third = route_evidence.snapshot(path, paths=paths)
    with pytest.raises(route_evidence.EvidenceError, match="incomparable_snapshots") as error:
        route_evidence.deltas(second, third)
    assert error.value.field == "applied_config"
    assert error.value.details() == {"field": "applied_config", "changed_sections": ["routing"]}


def test_config_comparison_groups_unrecognized_sections_without_exposing_values():
    before = snapshot(1, 10, 10, 10)
    after = snapshot(2, 20, 20, 20) | {"config_sha256": "different"}
    before["config_sections_sha256"] = route_evidence._section_hashes({"policy": {}})
    after["config_sections_sha256"] = route_evidence._section_hashes({
        "policy": {}, "private_extension": {"value": "private-secret"},
    })
    with pytest.raises(route_evidence.EvidenceError, match="incomparable_snapshots") as error:
        route_evidence.deltas(before, after)
    assert error.value.details() == {"field": "applied_config", "changed_sections": ["other"]}
    assert "private_extension" not in str(after) and "private-secret" not in str(after)


def test_snapshot_refuses_unconfirmed_live_api_state(tmp_path, monkeypatch):
    paths = Paths(root=tmp_path)
    paths.api_dirty_file.parent.mkdir(parents=True)
    paths.api_dirty_file.touch()

    @contextmanager
    def lock(*args, **kwargs):
        yield

    monkeypatch.setattr(route_evidence, "file_lock", lock)
    with pytest.raises(route_evidence.EvidenceError, match="xray_api_state_uncertain"):
        route_evidence.snapshot(paths.xray_config_file, paths=paths)


def test_config_write_matches_masked_journal_to_exact_disk_bytes(tmp_path):
    paths = Paths(root=tmp_path)
    stream = io.StringIO()
    logger = logging.Logger("xgw.apply")
    handler = logging.StreamHandler(stream)
    handler.setFormatter(MaskingFormatter("%(name)s: %(message)s"))
    logger.addHandler(handler)
    applier = Applier(None, paths, None, None, logger=logger, validator=lambda _: (True, ""))
    boot = "e6debe06-8450-4f46-8065-6625a1f166b6"
    before = {"xray_epoch": f"{boot}:31:1", "config_sha256": "0" * 64,
              "monotonic_ns": time.monotonic_ns()}
    applier._write_current('{"secret": "test-private-value"}\n',
                           source=ApplySource.SINGBOX_GENERATION, method="api")
    after = before | {
        "config_sha256": hashlib.sha256(paths.xray_config_file.read_bytes()).hexdigest(),
        "monotonic_ns": time.monotonic_ns(),
    }
    message = stream.getvalue().strip()
    row = {"_BOOT_ID": boot.replace("-", ""), "_SYSTEMD_UNIT": "xgw.service",
           "_UID": "0", "MESSAGE": message}
    result = xray_config_writes.analyze(before, after, [row, row | {"_UID": "1000"}])
    assert result["state"] == "attributed" and result["writes"] == 1
    assert result["final_write"]["source"] == "singbox_generation"
    assert result["final_write"]["method"] == "api"
    assert "test-private-value" not in message and "fingerprint" not in str(result)
    assert xray_config_writes.analyze(before, after, [])["state"] == "unattributed"
    foreign = after | {"config_sha256": "2" * 64}
    assert xray_config_writes.analyze(before, foreign, [row])["state"] == "unattributed"


def test_selective_rule_changes_match_only_the_latest_trusted_write_in_the_sample_window():
    boot = "e6debe06-8450-4f46-8065-6625a1f166b6"
    records = [
        {"observed_mono_ns": 1_000_000_000, "client_rule": True, "fingerprint": "a" * 20},
        {"observed_mono_ns": 2_000_000_000, "client_rule": False, "fingerprint": "b" * 20},
        {"observed_mono_ns": 3_000_000_000, "client_rule": True, "fingerprint": "c" * 20},
        {"event": "end", "counts": {}},
    ]

    def write(at, fingerprint):
        return {
            "_BOOT_ID": boot.replace("-", ""), "_SYSTEMD_UNIT": "xgw.service", "_UID": "0",
            "MESSAGE": ("xgw.apply: xray_config_write source=singbox_generation method=api "
                        f"fingerprint={fingerprint * 20} mono_ns={at}"),
        }

    journal = [
        write(500_000_000, "b"),
        write(1_500_000_000, "b"),
        write(1_900_000_000, "d") | {"_UID": "1000"},
        write(3_100_000_000, "c"),
    ]
    result = xray_config_writes.analyze_rule_changes(records, journal, boot)
    assert result == {"state": "observed", "changes": [
        {"rule": "removed", "state": "attributed", "previous_ms": 0, "observed_ms": 1000,
         "written_ms": 500, "source": "singbox_generation", "method": "api"},
        {"rule": "restored", "state": "unattributed", "previous_ms": 1000, "observed_ms": 2000},
    ]}
    assert "fingerprint" not in str(result)
    journal.append(write(1_900_000_000, "d"))
    assert xray_config_writes.analyze_rule_changes(records, journal, boot)["changes"][0] == {
        "rule": "removed", "state": "unattributed", "previous_ms": 0, "observed_ms": 1000,
    }
    journal.append(write(1_900_000_000, "b"))
    assert xray_config_writes.analyze_rule_changes(records, journal, boot)["changes"][0] == {
        "rule": "removed", "state": "ambiguous", "previous_ms": 0, "observed_ms": 1000,
    }


@pytest.mark.parametrize("case", ["outside_delay", "competing_write", "changed_again", "last_read"])
def test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed(case):
    boot = "e6debe06-8450-4f46-8065-6625a1f166b6"
    first = {"observed_mono_ns": 1_000_000_000, "client_rule": False, "fingerprint": "a" * 20}
    changed = {"observed_mono_ns": 2_000_000_000, "client_rule": True, "fingerprint": "b" * 20}
    following = changed | {"observed_mono_ns": 3_000_000_000}
    trusted = {"_BOOT_ID": boot.replace("-", ""), "_SYSTEMD_UNIT": "xgw.service", "_UID": "0"}
    delay = 101_000_000 if case == "outside_delay" else 36_000_000
    journal = [
        trusted | {"__MONOTONIC_TIMESTAMP": "1500000", "MESSAGE": "health check"},
        trusted | {
            "MESSAGE": ("xgw.apply: xray_config_write source=zapret2_route method=api "
                        f"fingerprint={'b' * 20} mono_ns={2_000_000_000 + delay}"),
        },
    ]
    if case == "competing_write":
        journal.append(trusted | {
            "MESSAGE": ("xgw.apply: xray_config_write source=daemon_rebuild method=api "
                        f"fingerprint={'c' * 20} mono_ns=2040000000"),
        })
    if case == "changed_again":
        following["fingerprint"] = "c" * 20
    observations = [first, changed]
    if case != "last_read":
        observations.append(following)
    observations.append({"event": "end"})
    result = xray_config_writes.analyze_rule_changes(
        observations, journal, boot, service_journal=True,
    )
    assert result["changes"] == [
        {"rule": "restored", "state": "unattributed", "previous_ms": 0, "observed_ms": 1000},
    ]


def test_selective_service_journal_distinguishes_no_writes_from_missing_coverage():
    boot = "e6debe0684504f4680656625a1f166b6"
    first = {"observed_mono_ns": 1_000_000_000, "client_rule": True, "fingerprint": "a" * 20}
    second = first | {"observed_mono_ns": 2_000_000_000}
    observations = [first, second, {"event": "end", "counts": {}}]
    service_record = {
        "_BOOT_ID": boot, "_SYSTEMD_UNIT": "xgw.service", "_UID": "0",
        "__MONOTONIC_TIMESTAMP": "1500000", "MESSAGE": "private watchdog message",
    }
    old_record = service_record | {"__MONOTONIC_TIMESTAMP": "900000"}
    foreign_record = service_record | {"_BOOT_ID": "f" * 32}
    records = [old_record, foreign_record]
    assert xray_config_writes.analyze_rule_changes(
        observations, records, boot, service_journal=True,
    ) == {"state": "inconclusive", "reason": "journal_coverage_unverified"}
    assert xray_config_writes.analyze_rule_changes(
        observations, [*records, service_record], boot, service_journal=True,
    ) == {"state": "no_rule_changes", "changes": [], "service_rows": 1, "writes": 0}


def test_selective_attributed_absence_counts_only_paired_writes_inside_series():
    first = {"observed_unix": 100, "observed_mono_ns": 10**9, "client_rule": True}
    last = first | {"observed_unix": 120, "observed_mono_ns": 21 * 10**9}
    observations = [first, last, {"event": "end", "observed_unix": 121}]
    series = {"started_unix": 103, "ended_unix": 115}
    changes = [
        {"rule": rule, "state": state, "written_ms": stamp,
         "previous_ms": stamp - 100, "observed_ms": stamp + 100}
        for rule, state, stamp in [
            ("removed", "attributed", 1000), ("restored", "attributed", 5000),
            ("removed", "ambiguous", 6000), ("restored", "attributed", 7000),
            ("removed", "attributed", 11000), ("restored", "attributed", 16000),
        ]
    ]
    assert xray_config_writes.series_exposure(changes, observations, series) == {
        "state": "observed",
        "series_ms": 12000,
        "attributed_absence_ms": 6000,
        "attributed_intervals": [{"start_ms": 0, "end_ms": 2000},
                                 {"start_ms": 8000, "end_ms": 12000}],
        "attributed_boundaries": {"withdrawal": [8000], "restoration": [2000, 4000]},
        "unpaired_removals": 1,
        "absent_at_first_read": False,
    }
    last["observed_unix"] += 1
    assert xray_config_writes.series_exposure(changes, observations, series) == {
        "state": "inconclusive", "reason": "series_alignment",
    }


def test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets():
    first = {"observed_unix": 100, "observed_mono_ns": 10**9, "client_rule": True}
    last = first | {"observed_unix": 375, "observed_mono_ns": 276 * 10**9}
    observations = [first, last, {"event": "end", "observed_unix": 376}]
    series = {"started_unix": 100, "ended_unix": 373.175}
    changes = [
        {"rule": "removed", "state": "attributed", "written_ms": 1000},
        {"rule": "restored", "state": "attributed", "written_ms": 1500},
        {"rule": "removed", "state": "attributed", "written_ms": 121602, "previous_ms": 120594},
        {"rule": "restored", "state": "attributed_late_log", "previous_ms": 123247,
         "observed_ms": 127095},
        {"rule": "removed", "state": "attributed", "written_ms": 157604, "previous_ms": 155681},
        {"rule": "restored", "state": "attributed_late_log", "previous_ms": 161181,
         "observed_ms": 166319},
    ]

    result = xray_config_writes.series_exposure(changes, observations, series)

    assert result["attributed_absence_ms"] == 500
    assert result["paired_absence_bounds_ms"] == {"min": 5722, "max": 14708}
    assert result["untimed_intervals"] == [
        {"start_ms": 120594, "end_ms": 127095}, {"start_ms": 155681, "end_ms": 166319},
    ]
    assert result["unpaired_removals"] == 0


def test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure():
    first = {"observed_unix": 100, "observed_mono_ns": 10**9, "client_rule": True}
    last = first | {"observed_unix": 120, "observed_mono_ns": 21 * 10**9}
    observations = [first, last, {"event": "end", "observed_unix": 121}]
    series = {"started_unix": 103, "ended_unix": 115}
    changes = [
        {"rule": "removed", "state": "ambiguous", "previous_ms": 1000, "observed_ms": 1600},
        {"rule": "restored", "state": "attributed", "written_ms": 3000},
        {"rule": "removed", "state": "attributed", "written_ms": 4000},
        {"rule": "restored", "state": "attributed", "written_ms": 6000},
        {"rule": "removed", "state": "attributed", "written_ms": 15000},
    ]

    result = xray_config_writes.series_exposure(changes, observations, series)

    assert result["unpaired_removals"] == 0
    assert result["unpaired_removals_outside_series"] == 2
    assert result["attributed_absence_ms"] == 2000
    assert result["attributed_intervals"] == [{"start_ms": 1000, "end_ms": 3000}]
    assert "untimed_intervals" not in result


def test_selective_unpaired_withdrawal_before_start_extends_into_series():
    first = {"observed_unix": 100, "observed_mono_ns": 10**9, "client_rule": True}
    last = first | {"observed_unix": 120, "observed_mono_ns": 21 * 10**9}
    observations = [first, last, {"event": "end", "observed_unix": 121}]
    series = {"started_unix": 103, "ended_unix": 115}
    changes = [{"rule": "removed", "state": "attributed", "written_ms": 2000}]

    result = xray_config_writes.series_exposure(changes, observations, series)

    assert result["unpaired_removals"] == 1
    assert result["untimed_intervals"] == [{"start_ms": 0, "end_ms": 12000}]


@pytest.mark.parametrize(("timeout", "counts"), [
    pytest.param("curl_exit_28_tls", {"tls_timeouts": 1}, id="tls"),
    pytest.param("curl_exit_28_first_byte", {"tls_timeouts": 0, "first_byte_timeouts": 1},
                 id="first-byte"),
])
def test_request_overlap_uses_guaranteed_and_possible_brackets(timeout, counts):
    first = {"observed_unix": 100, "observed_mono_ns": 10**9, "client_rule": True}
    last = first | {"observed_unix": 110, "observed_mono_ns": 11 * 10**9}
    observations = [first, last, {"event": "end", "observed_unix": 111}]
    changes = [
        {"rule": "removed", "state": "attributed_late_log",
         "previous_ms": 2000, "observed_ms": 4000},
        {"rule": "restored", "state": "attributed_late_log",
         "previous_ms": 7000, "observed_ms": 9000},
    ]
    series = {
        "started_unix": 100,
        "ended_unix": 110,
        "samples": {"page": [timeout, [100, 100]], "cdn": [[100, 0], [100, 0]]},
        "request_windows": [
            {"target": "page", "attempt": 1, "start_ms": 2500, "end_ms": 3020},
            {"target": "cdn", "attempt": 1, "start_ms": 3600, "end_ms": 4220},
            {"target": "page", "attempt": 2, "start_ms": 5000, "end_ms": 5100},
            {"target": "cdn", "attempt": 2, "start_ms": 9200, "end_ms": 9300},
        ],
    }

    exposure = xray_config_writes.series_exposure(changes, observations, series)
    assert exposure["bounded_intervals"] == [{"possible": [2000, 9000], "guaranteed": [4000, 7000]}]
    assert exposure["paired_absence_bounds_ms"] == {"min": 3000, "max": 7000}
    result = xray_config_writes.request_overlap(series, exposure)
    bounded = result["bounded_groups"]
    assert bounded["inside"]["page"] == {"attempted": 1, "succeeded": 1, "tls_timeouts": 0}
    assert bounded["overlap"]["cdn"] == {"attempted": 1, "succeeded": 1, "tls_timeouts": 0}
    expected = {"attempted": 1, "succeeded": 0, **counts}
    assert bounded["possible"]["page"] == expected
    assert result["groups"]["unmeasured"]["page"] == {**expected, "attempted": 2, "succeeded": 1}
    assert result["groups"]["unmeasured"]["page"]["attempted"] == 2
    assert result["groups"]["outside"]["cdn"]["attempted"] == 1
    assert result["intersecting_requests"] == 0
    if timeout == "curl_exit_28_first_byte":
        assert result["first_byte_timeout_attempts"] == [{
            "target": "page", "attempt": 1, "start_ms": 2500, "end_ms": 3020,
            "groups": ["unmeasured", "bounded_possible"],
        }]
    else:
        assert "first_byte_timeout_attempts" not in result


def test_request_overlap_counts_client_outcomes_and_requires_each_attempt_window():
    exposure = {
        "state": "observed", "attributed_intervals": [{"start_ms": 2000, "end_ms": 6000}],
    }
    series = {
        "started_unix": 100,
        "ended_unix": 110,
        "samples": {"page": ["curl_exit_28_tls", [100, 100]], "cdn": [[100, 0], "curl_exit_6"]},
        "request_windows": [
            {"target": "page", "attempt": 1, "start_ms": 2000, "end_ms": 3000},
            {"target": "cdn", "attempt": 1, "start_ms": 5000, "end_ms": 7000},
            {"target": "page", "attempt": 2, "start_ms": 8000, "end_ms": 9000},
            {"target": "cdn", "attempt": 2, "start_ms": 10000, "end_ms": 10000},
        ],
    }
    result = xray_config_writes.request_overlap(series, exposure)
    assert result["state"] == "observed"
    assert result["overlap_state"] == "observed" and result["intersecting_requests"] == 2
    assert result["groups"]["inside"]["page"] == {
        "attempted": 1, "succeeded": 0, "tls_timeouts": 1,
    }
    assert result["groups"]["overlap"]["cdn"]["succeeded"] == 1
    assert result["boundary_crossings"]["restoration"]["cdn"]["succeeded"] == 1
    assert result["boundary_crossings"]["withdrawal"]["page"]["attempted"] == 0
    assert result["groups"]["outside"]["page"]["succeeded"] == 1
    assert result["groups"]["unmeasured"]["cdn"]["attempted"] == 1
    no_overlap = exposure | {"attributed_intervals": [{"start_ms": 9000, "end_ms": 9500}]}
    disjoint = xray_config_writes.request_overlap(series, no_overlap)
    assert disjoint["overlap_state"] == "not_observed"
    assert disjoint["overlap_reason"] == "no_intersecting_requests"
    series["request_windows"].pop()
    assert xray_config_writes.request_overlap(series, exposure) == {
        "state": "inconclusive", "reason": "invalid_request_windows",
    }
    del series["request_windows"]
    assert xray_config_writes.request_overlap(series, exposure) == {
        "state": "not_available", "reason": "request_windows_missing",
    }


@pytest.mark.parametrize(("timeout", "counts"), [
    pytest.param("curl_exit_28_tls", {"tls_timeouts": 1}, id="tls"),
    pytest.param("curl_exit_28_first_byte", {"tls_timeouts": 0, "first_byte_timeouts": 1},
                 id="first-byte"),
])
def test_request_overlap_counts_both_boundary_types_but_only_one_attempt(timeout, counts):
    exposure = {
        "state": "observed", "attributed_intervals": [{"start_ms": 2000, "end_ms": 3000}],
    }
    series = {
        "started_unix": 100,
        "ended_unix": 110,
        "samples": {"page": [[100, 100]], "cdn": [timeout]},
        "request_windows": [
            {"target": "page", "attempt": 1, "start_ms": 0, "end_ms": 1000},
            {"target": "cdn", "attempt": 1, "start_ms": 1000, "end_ms": 4000},
        ],
    }
    result = xray_config_writes.request_overlap(series, exposure)
    assert result["intersecting_requests"] == 1
    assert result["crossing_requests"] == 1
    expected = {"attempted": 1, "succeeded": 0, **counts}
    assert result["groups"]["overlap"]["cdn"] == expected
    for boundary in ("withdrawal", "restoration"):
        assert result["boundary_crossings"][boundary]["cdn"] == expected
    if timeout == "curl_exit_28_first_byte":
        assert result["first_byte_timeout_attempts"] == [{
            "target": "cdn", "attempt": 1, "start_ms": 1000, "end_ms": 4000,
            "groups": ["overlap", "withdrawal", "restoration"],
        }]
    else:
        assert "first_byte_timeout_attempts" not in result


@pytest.mark.parametrize("scenario", ["stable", "paired", "open_start", "late_log"])
def test_request_overlap_cli_replays_stable_and_changed_routes(
    tmp_path, monkeypatch, capsys, scenario,
):
    boot = "e6debe0684504f4680656625a1f166b6"
    route_path = tmp_path / "route.jsonl"
    series_path = tmp_path / "series.json"

    def observation(wall_time, present, fingerprint):
        return {
            "observed_unix": wall_time, "observed_mono_ns": round((wall_time - 89) * 1e9),
            "client_rule": present, "fingerprint": fingerprint * 20,
        }

    trusted = {"_BOOT_ID": boot.replace("-", ""), "_SYSTEMD_UNIT": "xgw.service", "_UID": "0"}
    present_at_first_read = scenario != "open_start"
    observations = [observation(99, present_at_first_read, "a" if present_at_first_read else "b")]
    journal = [trusted | {"__MONOTONIC_TIMESTAMP": "12000000", "MESSAGE": "health check"}]
    writes = []
    if scenario in ("paired", "late_log"):
        writes.append((13_000_000_000, 102.2, False, "b", "daemon_rebuild"))
    if scenario != "stable":
        restore_ns = 18_236_000_000 if scenario == "late_log" else 18_000_000_000
        writes.append((restore_ns, 107.2, True, "a", "zapret2_route"))
    for time_ns, wall_time, present, key, source in writes:
        observations.append(observation(wall_time, present, key))
        journal.append(trusted | {
            "__MONOTONIC_TIMESTAMP": str(time_ns // 1000),
            "MESSAGE": (f"xgw.apply: xray_config_write source={source} method=api "
                        f"fingerprint={key * 20} mono_ns={time_ns}"),
        })
    if scenario == "paired":
        def status(wall_time, state, reason, *, present=False, fresh=True, probes=None):
            applied = {"routing": {"rules": [{"outboundTag": "xgw-zapret2"}]}} if present else {}
            view = {"state": state, "reason": reason, "transport_probes": probes}
            return observation(wall_time, present, "a" if present else "b") | status_row(
                applied, {"zapret2": view}, fresh,
            )

        observations.extend([
            status(102.25, "preparing", "probe_inbound", fresh=False),
            status(102.30, "pending", "route_reconcile"),
            status(104.0, "preparing", "probe_inbound"),
            status(107.3, "active", "youtube_transport_ok", present=True, probes={
                "page": {"ok": True, "started_at": 105, "elapsed_ms": 400, "url": "private-probe"},
                "cdn": {"ok": True, "started_at": 101, "elapsed_ms": 300},
            }),
        ])
        observations.sort(key=lambda row: row["observed_mono_ns"])
    observations.extend([observation(109.2, True, "a"), {"event": "end", "observed_unix": 110}])
    route_path.write_text("\n".join(map(json.dumps, observations)), encoding="utf-8")
    series_path.write_text(json.dumps({
        "started_unix": 100, "ended_unix": 109,
        "samples": {"page": [[100, 100]], "cdn": ["curl_exit_28_tls"]},
        "request_windows": [
            {"target": "page", "attempt": 1, "start_ms": 2100, "end_ms": 2500},
            {"target": "cdn", "attempt": 1, "start_ms": 6500, "end_ms": 7500},
        ],
    }), encoding="utf-8")
    stdin = io.TextIOWrapper(io.BytesIO("\n".join(map(json.dumps, journal)).encode("utf-8")))
    monkeypatch.setattr(sys, "stdin", stdin)
    monkeypatch.setattr(sys, "argv", [
        "xray_config_writes", "--rule-observations", str(route_path), "--boot-id", boot,
        "--service-journal", "--series", str(series_path),
    ])
    assert xray_config_writes.main() == 0
    output = capsys.readouterr().out
    assert "fingerprint" not in output and boot not in output and "private-probe" not in output
    result = json.loads(output)
    overlap = result["request_overlap"]
    if scenario == "paired":
        assert result["series_exposure"]["attributed_absence_ms"] == 5000
        assert result["recovery_phases"] == {"state": "observed", "pairs": [{
            "withdrawal_ms": 2000, "restoration_ms": 7000,
            "phases": {"route_reconcile_ms": 2300, "probe_inbound_ms": 4000, "active_ms": 7300},
            "service_probes": {"page": {"start_ms": 5000, "end_ms": 5400}},
        }]}
        assert overlap["overlap_state"] == "observed" and overlap["intersecting_requests"] == 2
        assert overlap["groups"]["inside"]["page"]["succeeded"] == 1
        assert overlap["groups"]["overlap"]["cdn"]["tls_timeouts"] == 1
        assert overlap["boundary_crossings"]["restoration"]["cdn"]["tls_timeouts"] == 1
    elif scenario == "late_log":
        assert result["changes"][-1] == {
            "rule": "restored", "state": "attributed_late_log", "source": "zapret2_route",
            "method": "api", "previous_ms": 3200, "observed_ms": 8200,
            "logged_ms": 8236, "log_delay_ms": 36,
        }
        exposure = result["series_exposure"]
        assert exposure["unpaired_removals"] == 0
        assert exposure["attributed_absence_ms"] == 0
        assert exposure["untimed_intervals"] == [{"start_ms": 0, "end_ms": 7200}]
        assert result["recovery_phases"] == {
            "state": "observed", "pairs": [], "pairs_with_bounds": [{
                "withdrawal_bounds_ms": [2000, 2000], "restoration_bounds_ms": [2200, 7200],
                "restoration_window": "within_series", "phases": {}, "service_probes": {},
            }],
        }
        assert exposure["attributed_boundaries"] == {"withdrawal": [2000], "restoration": []}
        assert overlap["groups"]["unmeasured"]["cdn"]["tls_timeouts"] == 1
        assert overlap["groups"]["outside"]["cdn"]["attempted"] == 0
        assert overlap["boundary_crossings"]["restoration"]["cdn"]["attempted"] == 0
    elif scenario == "open_start":
        exposure = result["series_exposure"]
        assert exposure["absent_at_first_read"]
        assert exposure["attributed_absence_ms"] == 0
        assert exposure["attributed_boundaries"] == {"withdrawal": [], "restoration": [7000]}
        assert overlap["intersecting_requests"] == 0 and overlap["crossing_requests"] == 1
        assert overlap["boundary_crossings"]["restoration"]["cdn"]["tls_timeouts"] == 1
    else:
        assert result["state"] == "no_rule_changes" and result["writes"] == 0
        assert overlap["overlap_state"] == "not_observed"
        assert overlap["overlap_reason"] == "no_attributed_intervals"
        assert overlap["groups"]["outside"]["cdn"]["tls_timeouts"] == 1


@pytest.mark.parametrize("before_fresh", [True, False])
def test_recovery_phases_identify_a_probe_result_retained_across_withdrawal(before_fresh):
    series = {"started_unix": 100, "ended_unix": 109}
    old_cdn = {"started_at": 99.1, "elapsed_ms": 200}
    samples = [
        {"observed_unix": 99.5, "observed_mono_ns": 10_000_000_000,
         "state": "active", "client_rule": True, "status_is_newer": before_fresh,
         "successful_probes": {"cdn": old_cdn,
                               "page": {"started_at": 99, "elapsed_ms": 100}}},
        {"observed_unix": 103.5, "observed_mono_ns": 14_000_000_000,
         "state": "pending", "reason": "route_reconcile", "client_rule": False,
         "status_is_newer": True},
        {"observed_unix": 106.5, "observed_mono_ns": 17_000_000_000,
         "state": "active", "client_rule": True, "status_is_newer": True,
         "successful_probes": {"cdn": dict(old_cdn),
                               "page": {"started_at": 104, "elapsed_ms": 300}}},
        {"event": "end", "observed_unix": 110},
    ]
    changes = [
        {"rule": "removed", "state": "attributed", "written_ms": 3000,
         "source": "singbox_generation", "previous_ms": 0},
        {"rule": "restored", "state": "attributed", "written_ms": 6500,
         "source": "zapret2_route", "previous_ms": 4000},
    ]
    exposure = xray_config_writes.series_exposure(changes, samples, series)
    result = xray_config_writes.recovery_phases(changes, samples, series, exposure)
    pair, = result["pairs"]
    assert pair["service_probes"] == {"page": {"start_ms": 4000, "end_ms": 4300}}
    if before_fresh:
        assert pair["retained_probes"] == {"cdn": {"start_ms": -900, "end_ms": -700}}
    else:
        assert "retained_probes" not in pair


@pytest.mark.parametrize(("start", "late", "placement"), [
    (100, False, "before_series"),
    (100, True, "straddles_series_start"),
    (106, False, None),
])
def test_recovery_phases_keep_pairs_crossing_client_series_start(start, late, placement):
    series = {"started_unix": start, "ended_unix": 110}
    observations = [
        {"observed_unix": 97, "observed_mono_ns": 10_000_000_000,
         "status_is_newer": True, "state": "active", "client_rule": True},
        {"observed_unix": 101, "observed_mono_ns": 14_000_000_000,
         "status_is_newer": True, "state": "pending", "reason": "route_reconcile",
         "client_rule": False},
        {"observed_unix": 106, "observed_mono_ns": 19_000_000_000,
         "status_is_newer": True, "state": "active", "client_rule": True},
        {"event": "end", "observed_unix": 111},
    ]
    removal = {"rule": "removed", "state": "attributed", "written_ms": 1000,
               "previous_ms": 0, "observed_ms": 4000}
    if late:
        removal.update(state="attributed_late_log", logged_ms=4022)
        del removal["written_ms"]
    changes = [removal, {"rule": "restored", "state": "attributed", "written_ms": 8633,
                         "previous_ms": 4000, "observed_ms": 9000}]
    exposure = xray_config_writes.series_exposure(changes, observations, series)
    result = xray_config_writes.recovery_phases(changes, observations, series, exposure)

    if placement is None:
        assert result == {"state": "not_observed", "pairs": []}
        assert exposure["attributed_absence_ms"] == 0
        return
    assert result == {"state": "observed", "pairs": [], "pairs_with_bounds": [{
        "withdrawal_bounds_ms": [-3000, 1000] if late else [-2000, -2000],
        "withdrawal_window": placement, "restoration_bounds_ms": [5633, 5633],
        "restoration_window": "within_series",
        "phases": {"route_reconcile_ms": 1000, "active_ms": 6000}, "service_probes": {},
    }]}
    assert exposure["attributed_absence_ms"] == (0 if late else 5633)
    assert exposure["attributed_boundaries"] == {"withdrawal": [], "restoration": [5633]}


@pytest.mark.parametrize("wall_offset", [0.0, 0.000626], ids=["aligned", "wall-rounds-up"])
@pytest.mark.parametrize("final_status", ["fresh", "stale", "legacy", "bad_end"])
def test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration(
    final_status, wall_offset,
):
    series = {"started_unix": 100, "ended_unix": 110}
    observations = [
        {"observed_unix": 99, "observed_mono_ns": 10_000_000_000, "client_rule": True},
        {"observed_unix": 104, "observed_mono_ns": 15_000_000_000, "client_rule": False,
         "status_is_newer": True, "state": "pending", "reason": "route_reconcile"},
        {"observed_unix": 111, "observed_mono_ns": 22_000_000_000, "client_rule": False,
         "status_is_newer": True, "state": "preparing", "reason": "probe_inbound"},
        {"observed_unix": 113, "observed_mono_ns": 24_000_000_000, "client_rule": True,
         "status_is_newer": True, "state": "active", "successful_probes": {
             "page": {"started_at": 111.5, "elapsed_ms": 400},
             "cdn": {"started_at": 103, "elapsed_ms": 100},
         }},
        {"observed_unix": 113.6 + wall_offset, "observed_mono_ns": 24_600_000_000,
         "client_rule": True, "status_is_newer": False},
        {"event": "end", "observed_unix": 114 + wall_offset},
    ]
    changes = [
        {"rule": "removed", "state": "attributed_late_log", "previous_ms": 1000,
         "observed_ms": 5000, "logged_ms": 5022},
        {"rule": "restored", "state": "attributed", "previous_ms": 12000,
         "observed_ms": 14000, "written_ms": 13300},
    ]
    observations[-3]["status_is_newer"] = final_status == "fresh"
    if final_status != "legacy":
        observations[-1]["observed_mono_ns"] = (
            23_000_000_000 if final_status == "bad_end" else 25_000_000_000
        )
    exposure = xray_config_writes.series_exposure(changes, observations, series)
    assert exposure["attributed_absence_ms"] == 0
    assert exposure["attributed_boundaries"]["restoration"] == []
    result = xray_config_writes.recovery_phases(changes, observations, series, exposure)
    expected = {
        "withdrawal_bounds_ms": [0, 4000], "restoration_bounds_ms": [12300, 12300],
        "restoration_window": "after_series",
        "phases": {"route_reconcile_ms": 4000, "probe_inbound_ms": 11000},
        "service_probes": {},
        "last_rule_sample_ms": 13600,
    }
    if final_status in ("fresh", "stale"):
        expected["observer_end_ms"] = 14000
    if final_status == "fresh":
        expected["phases"]["active_ms"] = 13000
        expected["service_probes"]["page"] = {"start_ms": 11500, "end_ms": 11900}
    assert result == {"state": "observed", "pairs": [], "pairs_with_bounds": [expected]}


def test_recovery_phases_keeps_pairs_wholly_after_series_separate():
    first = {"observed_unix": 99, "observed_mono_ns": 10_000_000_000, "client_rule": True}
    observations = [
        first,
        {"observed_unix": 112, "observed_mono_ns": 23_000_000_000, "client_rule": False,
         "status_is_newer": True, "state": "pending", "reason": "route_reconcile"},
        {"observed_unix": 115, "observed_mono_ns": 26_000_000_000, "client_rule": True,
         "status_is_newer": True, "state": "active"},
        {"event": "end", "observed_unix": 116, "observed_mono_ns": 27_000_000_000},
    ]
    series = {"started_unix": 100, "ended_unix": 110}
    changes = [
        {"rule": "removed", "state": "attributed", "previous_ms": 0,
         "observed_ms": 13000, "written_ms": 12000},
        {"rule": "restored", "state": "attributed", "previous_ms": 13000,
         "observed_ms": 16000, "written_ms": 15000},
    ]
    exposure = xray_config_writes.series_exposure(changes, observations, series)
    assert exposure["attributed_intervals"] == []
    assert exposure["attributed_boundaries"] == {"withdrawal": [], "restoration": []}
    assert exposure["attributed_absence_ms"] == 0
    assert xray_config_writes.recovery_phases(changes, observations, series, exposure) == {
        "state": "not_observed", "pairs": [], "post_series_pairs": [{
            "withdrawal_bounds_ms": [11000, 11000], "withdrawal_window": "after_series",
            "restoration_bounds_ms": [14000, 14000], "restoration_window": "after_series",
            "phases": {"route_reconcile_ms": 12000, "active_ms": 15000},
            "service_probes": {}, "last_rule_sample_ms": 15000, "observer_end_ms": 16000,
        }],
    }


@pytest.mark.parametrize(("active_ms", "last_read", "expected"), [
    (15000, 115, {"result": "CONTINUOUS", "last_listener_ms": 15000, "samples": 5}),
    (15000, 114, {"result": "END_UNOBSERVED", "last_listener_ms": 14000, "samples": 4}),
    (15000, 110, {"result": "END_UNOBSERVED", "last_listener_ms": 10000, "samples": 1}),
    (None, 114, {"result": "CONTINUOUS", "last_listener_ms": 14000, "samples": 4}),
])
def test_post_series_queue_coverage_checks_the_recovery_bounds(active_ms, last_read, expected):
    pair = {
        "withdrawal_bounds_ms": [11000, 11500], "restoration_bounds_ms": [13500, 14000],
        "phases": {"active_ms": active_ms} if active_ms is not None else {},
    }
    queue_rows = [
        {"queue_start_unix": at - 0.1, "queue_end_unix": at, "queue_read_state": "listener",
         "queue": {"peer": 7, "backlog": 0, "sequence": 21, "kernel_drops": 0, "socket_drops": 0}}
        for at in range(110, last_read + 1)
    ]
    xray_config_writes.add_post_series_queue_coverage(
        {"post_series_pairs": [pair]}, 100, queue_rows,
    )
    assert pair["queue_coverage"] == {
        "from_ms": 11000, "through_ms": active_ms or 14000, "packet_ids": 0,
        "kernel_drops": 0, "socket_drops": 0, **expected,
    }


@pytest.mark.parametrize("absent_state", ["no_listener", "denied"])
def test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured(
    tmp_path, monkeypatch, capsys, absent_state,
):
    boot = "e6debe06-8450-4f46-8065-6625a1f166b6"
    observed = tmp_path / "route.jsonl"
    series = tmp_path / "series.json"
    queue = tmp_path / "queue.jsonl"
    observations = []
    for wall, present in [(99, True), (104.1, False), (105.2, False), (109.1, False)]:
        row = {
            "observed_unix": wall, "observed_mono_ns": round((wall - 89) * 1e9),
            "client_rule": present, "fingerprint": ("a" if present else "b") * 20,
        }
        if wall == 105.2:
            row.update(
                state="fallback", status_is_newer=True, reason="youtube_page_probe_failed",
                failed_probe={
                    "started_at": 101, "elapsed_ms": 2000, "phase": "tls", "kind": "timeout",
                },
            )
        observations.append(row)
    observations.append({"event": "end", "observed_unix": 110})
    observed.write_text("\n".join(map(json.dumps, observations)), encoding="utf-8")
    series.write_text(json.dumps({
        "started_unix": 100, "ended_unix": 109,
        "samples": {"page": ["curl_exit_28_tls", [100, 100]], "cdn": [[100, 0]]},
        "request_windows": [
            {"target": "cdn", "attempt": 1, "start_ms": 1500, "end_ms": 1800},
            {"target": "page", "attempt": 1, "start_ms": 3800, "end_ms": 4900},
            {"target": "page", "attempt": 2, "start_ms": 6500, "end_ms": 7500},
        ],
    }), encoding="utf-8")
    readings = [
        {"queue_start_unix": stamp, "queue_end_unix": stamp,
         "queue_read_state": state, "queue": {
            "peer": 7, "backlog": 0, "sequence": 1, "kernel_drops": 0, "socket_drops": 0,
        }}
        for stamp, state in [(99.5, "listener"), (101, "listener"), (102.5, "listener"),
                             (103.8, "listener"),
                             (104.6, absent_state)]
    ]
    queue.write_text("\n".join(map(json.dumps, readings)), encoding="utf-8")
    journal = {
        "_BOOT_ID": boot.replace("-", ""), "_SYSTEMD_UNIT": "xgw.service", "_UID": "0",
        "__MONOTONIC_TIMESTAMP": "15000000",
        "MESSAGE": ("xgw.apply: xray_config_write source=zapret2_route method=api "
                    f"fingerprint={'b' * 20} mono_ns=15000000000"),
    }
    stdin = io.TextIOWrapper(io.BytesIO(json.dumps(journal).encode("utf-8")))
    monkeypatch.setattr(sys, "stdin", stdin)
    monkeypatch.setattr(sys, "argv", [
        "xray_config_writes", "--rule-observations", str(observed), "--boot-id", boot,
        "--service-journal", "--series", str(series), "--queue-journal", str(queue),
    ])
    assert xray_config_writes.main() == 0
    result = json.loads(capsys.readouterr().out)
    exposure = result["series_exposure"]
    assert exposure["attributed_absence_ms"] == 0 and exposure["unpaired_removals"] == 1
    assert exposure["untimed_intervals"] == [{"start_ms": 4000, "end_ms": 9000}]
    assert result["request_overlap"]["groups"]["unmeasured"]["page"]["attempted"] == 2

    timeline = result["fallback_requests"]
    if absent_state == "denied":
        assert timeline == {"state": "inconclusive", "reason": "listener_loss_unconfirmed"}
        return
    assert timeline["state"] == "observed"
    assert (timeline["last_listener_ms"], timeline["first_absent_read_ms"]) == (3800, 4600)
    assert timeline["withdrawal_ms"] == 4000 and timeline["fallback_observed_ms"] == 5200
    attempts = timeline["attempts"]
    assert [row["target"] for row in attempts["probe_overlap"]] == ["cdn"]
    assert [row["attempt"] for row in attempts["after_first_absent_read"]] == [2]
    assert attempts["withdrawal_crossings"] == attempts["listener_loss_overlap"]
    assert attempts["withdrawal_crossings"][0]["tls_timeout"] is True
