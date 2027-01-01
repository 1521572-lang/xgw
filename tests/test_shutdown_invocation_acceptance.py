import json
import subprocess

import pytest

from docs.helpers import shutdown_invocation_acceptance as fixture

UNIT = "xgw-journal-fixture.service"
INVOCATION = "a1" * 16


def journal_row(total):
    event = {"result": "complete", "total_s": total, "phases_s": {"store": 0.001}}
    return json.dumps({"MESSAGE": "shutdown=" + json.dumps(event),
                       "__REALTIME_TIMESTAMP": "1764490000000000"})


def test_fixture_waits_for_journal_while_unit_is_alive(monkeypatch, capsys):
    phases = []

    def run(*argv):
        if argv[0] == "systemd-run":
            assert "--wait" not in argv
            assert "--property=RuntimeMaxSec=35s" in argv
            assert argv[-2:] == (fixture.EMIT, "0.21")
            phases.append("start")
        elif "--property=InvocationID" in argv:
            phases.append("identity")
            return subprocess.CompletedProcess(argv, 0, INVOCATION, "")
        elif argv[0] == "journalctl":
            assert argv[-2:] == (
                f"_SYSTEMD_INVOCATION_ID={INVOCATION}", f"_SYSTEMD_USER_UNIT={UNIT}"
            )
            phases.append("probe")
            if phases.count("probe") == 1:
                return subprocess.CompletedProcess(argv, 1, "", "nonfatal journal hint")
            return subprocess.CompletedProcess(argv, 0, journal_row(0.21), "")
        elif argv[2] == "stop":
            phases.append("stop")
        else:
            assert argv[2] == "show"
            phases.append("unload")
            return subprocess.CompletedProcess(argv, 1, "not-found", "")
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(fixture, "_run", run)
    monkeypatch.setattr(fixture.time, "sleep", lambda _: None)
    assert fixture._run_fixture(UNIT, 0.21) == INVOCATION
    assert phases == ["start", "identity", "probe", "probe", "stop", "unload"]
    assert "INVOCATION_READY attempts=2" in capsys.readouterr().out


def test_fixture_reports_journal_query_errors_without_raw_details(monkeypatch):
    def run(*argv):
        if argv[0] == "systemd-run":
            return subprocess.CompletedProcess(argv, 0, "", "")
        if "--property=InvocationID" in argv:
            return subprocess.CompletedProcess(argv, 0, INVOCATION, "")
        assert argv[0] == "journalctl"
        return subprocess.CompletedProcess(argv, 2, "", "private permission hint")

    monkeypatch.setattr(fixture, "_run", run)
    with pytest.raises(fixture.FixtureFailure, match="journal_query_failed") as exc:
        fixture._run_fixture(UNIT, 0.21)
    assert exc.value.code == 23
    assert "private permission hint" not in str(exc.value)


@pytest.mark.parametrize(("diagnostic_total", "expected_code"), [(0.42, 25), (0.21, 24)])
def test_fixture_distinguishes_current_and_previous_record(
    monkeypatch, diagnostic_total, expected_code,
):
    clock = iter((0, 0, 13))

    def run(*argv):
        if argv[0] == "systemd-run":
            return subprocess.CompletedProcess(argv, 0, "", "")
        if "--property=InvocationID" in argv:
            return subprocess.CompletedProcess(argv, 0, INVOCATION, "")
        assert argv[0] == "journalctl"
        if f"_SYSTEMD_INVOCATION_ID={INVOCATION}" in argv:
            return subprocess.CompletedProcess(argv, 1, "", "")
        return subprocess.CompletedProcess(argv, 0, journal_row(diagnostic_total), "")

    monkeypatch.setattr(fixture, "_run", run)
    monkeypatch.setattr(fixture.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(fixture.time, "sleep", lambda _: None)
    with pytest.raises(fixture.FixtureFailure) as exc:
        fixture._run_fixture(UNIT, 0.42)
    assert exc.value.code == expected_code
