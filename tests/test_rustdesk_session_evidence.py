"""Synthetic, private session records. No client, service or network is started."""

import json
import sys

import pytest

from docs.helpers import rustdesk_session_evidence as check

BOOT = "01234567-abcd-0123-abcd-0123456789ab"
TAG = "proxy-private"


def _session(*, stage="selective", transport="tcp", site="gateway", core="xray"):
    source = "192.0.2.10:48200"
    target = "198.51.100.10:21116"
    record = {
        "stage": stage, "site": site, "transport": transport, "session": "connected",
        "inbound": "tproxy-in", "source": source, "target": target,
        "start_us": 100_100_000, "end_us": 100_900_000,
    }
    row = {
        "_SYSTEMD_UNIT": "xgw-xray.service", "_PID": "42", "_BOOT_ID": BOOT.replace("-", ""),
        "__REALTIME_TIMESTAMP": "100500000",
        "MESSAGE": f"from {transport}:{source} accepted {transport}:{target} [tproxy-in -> {TAG}]",
    }
    before = {
        "unix": 100.0, "monotonic_ns": 10**9, "xray_epoch": f"{BOOT}:42:1",
        "client_zapret2_rule": stage == "selective", "config_sha256": "a" * 64,
        "tags": {TAG: {"group": core, "uplink": 10, "downlink": 20}},
    }
    after = before | {"unix": 101.0, "monotonic_ns": 2 * 10**9,
                      "tags": {TAG: {"group": core, "uplink": 11, "downlink": 21}}}
    return record, [row], before, after


@pytest.mark.parametrize(("site", "stage", "transport", "core"), [
    ("gateway", "before", "tcp", "xray"),
    ("gateway", "selective", "udp", "sing-box"),
    ("gateway", "restored", "tcp", "sing-box"),
    ("lan", "before", "udp", "xray"),
    ("lan", "selective", "tcp", "sing-box"),
    ("lan", "restored", "udp", "xray"),
])
def test_rustdesk_session_matches_both_locations_and_transports(site, stage, transport, core):
    session = _session(site=site, stage=stage, transport=transport, core=core)
    assert check.verify(*session) == {
        "site": site, "stage": stage, "transport": transport, "session": "connected",
        "route": "subscription", "core": core,
    }


def test_rustdesk_session_rejects_other_socket_peer_process_and_transport():
    record, journal, before, after = _session()
    row = journal[0]
    message = row["MESSAGE"]
    wrong = [row | {"MESSAGE": message.replace(old, new)} for old, new in (
        ("48200", "48201"), ("198.51.100.10", "198.51.100.11"),
        ("tproxy-in", "http-in"), ("tcp:", "udp:"), ("21116", "21115"),
    )]
    wrong += [row | {"_PID": "43"}, row | {"_SYSTEMD_UNIT": "other"},
              row | {"__REALTIME_TIMESTAMP": "100000001"}]
    assert check.verify(record, wrong, before, after)["route"] == "no_access_record"
    assert check.verify(record, wrong + journal, before, after)["route"] == "subscription"


def test_rustdesk_session_does_not_infer_route_from_duplicates_or_truncation():
    record, journal, before, after = _session()
    assert check.verify(record, journal * 2, before, after)["route"] == "ambiguous"
    assert check.verify(record, journal * 512, before, after)["route"] == "journal_limit"


def test_rustdesk_session_rejects_unsupported_service_ports():
    record, journal, before, after = _session()
    for transport, port in (("tcp", 21120), ("udp", 21117), ("tcp", 443)):
        with pytest.raises(ValueError, match="invalid_service"):
            check.verify(record | {"transport": transport, "target": f"198.51.100.10:{port}"},
                         journal, before, after)


def test_rustdesk_session_rejects_changes_to_process_config_and_clock():
    record, journal, before, after = _session()
    for change in ({"xray_epoch": "changed"}, {"config_sha256": "b" * 64},
                   {"client_zapret2_rule": False}):
        verdict = check.verify(record, journal, before, after | change)
        assert verdict["route"] == "snapshots_incomparable"
    verdict = check.verify(record, journal, before, after | {"unix": 111.0})
    assert verdict["route"] == "window_unconfirmed"
    verdict = check.verify(record | {"stage": "before"}, journal, before, after)
    assert verdict["route"] == "stage_unconfirmed"


def test_rustdesk_session_requires_both_counters_on_the_matched_tag():
    record, journal, before, after = _session()
    for value in (10, None):
        after["tags"][TAG]["uplink"] = value
        assert check.verify(record, journal, before, after)["route"] == "subscription_unconfirmed"


def test_rustdesk_session_distinguishes_direct_blocked_and_other_routes():
    record, journal, before, after = _session()
    row = journal[0]
    for tag, outcome in (("direct", "direct"), ("block", "blocked"), ("pool-private", "other")):
        event = row | {"MESSAGE": row["MESSAGE"].replace(TAG, tag)}
        result = check.verify(record, [event], before, after)
        assert result["route"] == outcome and "private" not in json.dumps(result)


def test_rustdesk_session_cli_requires_a_connected_session_and_private_files(
    tmp_path, monkeypatch, capsys
):
    record, journal, before, after = _session()
    paths = [tmp_path / name for name in ("record", "journal", "before", "after")]
    monkeypatch.setattr(sys, "argv", ["check", *map(str, paths)])
    for path, value in zip(paths, (record, journal[0], before, after), strict=True):
        path.write_text(json.dumps(value), encoding="utf-8")
        path.chmod(0o600)
    assert check.main() == 0
    output = capsys.readouterr().out
    assert "private" not in output and BOOT not in output and "192.0.2." not in output
    paths[0].write_text(json.dumps(record | {"session": "failed"}), encoding="utf-8")
    assert check.main() == 3
    assert json.loads(capsys.readouterr().out)["route"] == "subscription"
    paths[1].chmod(0o644)
    assert check.main() == 3
    assert json.loads(capsys.readouterr().out) == {"route": "invalid_input"}
