import json
import sys
from pathlib import Path

import pytest

from docs.helpers import noble_stand_cleanup as cleanup


@pytest.mark.parametrize("active", ("deactivating", "inactive"))
def test_scope_and_other_stand_resources_are_observed(monkeypatch, active):
    root = Path("/var/lib/xgw-stand test")

    def rows(*command):
        return {
            "machinectl": [["foreign", "container", "os"], ["xgwm", "container", "os"]],
            "systemctl": [[cleanup.SCOPE, "loaded", active, "stop-sigterm", "Test"]],
            "ip": [["xgwm-lan", "(id:", "0)"], ["foreign"]],
        }[command[0]]

    monkeypatch.setattr(cleanup, "_rows", rows)
    monkeypatch.setattr(Path, "iterdir", lambda self: iter([Path("lo"), Path("xgwm-wan")]))
    monkeypatch.setattr(Path, "read_text", lambda *args, **kwargs: (
        r"1 0 0:1 / /var/lib/xgw-stand\040test-other rw - tmpfs tmpfs rw" "\n"
        r"2 1 0:2 / /var/lib/xgw-stand\040test/root/child rw - tmpfs tmpfs rw" "\n"
    ))
    expected = ["machine:xgwm", "netns:xgwm-lan", "link:xgwm-wan", "mount:stand"]
    if active == "deactivating":
        expected.insert(1, f"scope:{cleanup.SCOPE}")
    assert cleanup.remaining_resources(root) == expected


def test_wait_records_transient_scope_and_only_passes_after_it_stops(monkeypatch):
    observations = iter([[f"scope:{cleanup.SCOPE}"], []])
    monkeypatch.setattr(cleanup, "remaining_resources", lambda root: next(observations))
    monkeypatch.setattr(cleanup.time, "sleep", lambda seconds: None)
    result = cleanup.check_cleanup(Path("/var/lib/xgw-stand-test"), wait_seconds=5)
    assert result["state"] == "PASS"
    assert result["initial"] == [f"scope:{cleanup.SCOPE}"]
    assert result["remaining"] == []


@pytest.mark.parametrize(("resource", "state", "code"), (
    (None, "PASS", 0),
    ("scope:machine-xgwm.scope", "BUSY", 1),
    ("observer-error", "UNCONFIRMED", 2),
))
def test_cli_keeps_busy_and_unconfirmed_separate_from_success(
    monkeypatch, capsys, resource, state, code,
):
    def observe(root):
        if resource == "observer-error":
            raise OSError("observer unavailable")
        return [resource] if resource else []

    monkeypatch.setattr(sys, "argv", ["noble_stand_cleanup", "--root", "/var/lib/xgw-stand-test"])
    monkeypatch.setattr(cleanup, "remaining_resources", observe)
    assert cleanup.main() == code
    assert json.loads(capsys.readouterr().out)["state"] == state
