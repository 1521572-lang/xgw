import subprocess
from pathlib import Path

import pytest

from docs.helpers import shutdown_invocation_acceptance as fixture


UNIT = "xgw-journal-fixture.service"
INVOCATION = "a1" * 16


def test_fixture_waits_for_journal_while_unit_is_alive(tmp_path, monkeypatch, capsys):
    phases = []

    def run(*argv):
        if argv[0] == "systemd-run":
            assert "--wait" not in argv
            assert "--property=RuntimeMaxSec=35s" in argv
            Path(argv[-2]).write_text(INVOCATION, encoding="ascii")
            phases.append("start")
        elif argv[0] == "journalctl":
            assert argv[-2:] == (f"_SYSTEMD_INVOCATION_ID={INVOCATION}", f"_SYSTEMD_USER_UNIT={UNIT}")
            phases.append("probe")
            if phases.count("probe") == 1:
                return subprocess.CompletedProcess(argv, 1, "", "nonfatal journal hint")
            return subprocess.CompletedProcess(argv, 0, "{}", "")
        elif argv[2] == "stop":
            phases.append("stop")
        else:
            assert argv[2] == "show"
            phases.append("unload")
            return subprocess.CompletedProcess(argv, 1, "not-found", "")
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(fixture, "_run", run)
    monkeypatch.setattr(fixture.time, "sleep", lambda _: None)
    assert fixture._run_fixture(UNIT, tmp_path, 0.21) == INVOCATION
    assert phases == ["start", "probe", "probe", "stop", "unload"]
    assert "INVOCATION_READY attempts=2" in capsys.readouterr().out


def test_fixture_distinguishes_missing_access_from_pending_rows(tmp_path, monkeypatch):
    def run(*argv):
        if argv[0] == "systemd-run":
            Path(argv[-2]).write_text(INVOCATION, encoding="ascii")
            return subprocess.CompletedProcess(argv, 0, "", "")
        assert argv[0] == "journalctl"
        return subprocess.CompletedProcess(argv, 2, "", "private permission hint")

    monkeypatch.setattr(fixture, "_run", run)
    with pytest.raises(RuntimeError, match="journal query failed before unit stop") as exc:
        fixture._run_fixture(UNIT, tmp_path, 0.21)
    assert "private permission hint" not in str(exc.value)
