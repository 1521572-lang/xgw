import json

import pytest

from docs.helpers import install_code_runtime as check


def _write(root, path, data):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def _units(active):
    return {slot: ("loaded", "active", 42) if slot == active else ("not-found", "inactive", 0)
            for slot in check.SERVICE}


@pytest.mark.parametrize("slot", ("legacy", "blue", "green"))
def test_runtime_accepts_only_a_consistent_stable_generation(tmp_path, monkeypatch, slot):
    _write(tmp_path, "etc/xgw/config.toml", b"[xray]\nhttp_port = 10900\n")
    _write(tmp_path, "etc/xgw/panel.json", b"{}")
    _write(tmp_path, check.BASE_CONFIG, b"{}")
    generations = {"active": slot, "pending": None, "draining": None, "resume_managed": False}
    _write(tmp_path, "run/xgw/status.json", json.dumps({
        "daemon": True, "updated": 100, "pending_restart": False,
        "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
        "singbox": {"generations": generations},
    }).encode())
    states = {check.SERVICE[name]: state for name, state in _units(slot).items()}
    states.update({name: ("loaded", "active", 100)
                   for name in ("xgw.service", "xgw-xray.service")})
    monkeypatch.setattr(check, "unit_state", states.__getitem__)

    if slot != "legacy":
        _write(tmp_path, check.STATE, json.dumps(generations).encode())
        _write(tmp_path, check.MARKER, b"managed\n")
        active_config = check.BASE_CONFIG.with_name(f"generation-{slot}.json")
        with pytest.raises(check.StateError, match="SINGBOX_ACTIVE_CONFIG_MISSING"):
            check.runtime(tmp_path, 101)
        _write(tmp_path, active_config, b"{}")
        assert check.settings(tmp_path)[check.STATE.as_posix()] != "ABSENT"
    else:
        initial = check.settings(tmp_path)
        assert initial[check.STATE.as_posix()] == initial[check.MARKER.as_posix()] == "ABSENT"
        assert check.runtime(tmp_path, 101) == ("legacy", 10900)
        assert check.settings(tmp_path) == initial
        _write(tmp_path, check.STATE, json.dumps(generations).encode())
        assert check.settings(tmp_path) != initial
    assert check.runtime(tmp_path, 101) == (slot, 10900)


@pytest.mark.parametrize(("state", "marker", "summary", "units", "error"), [
    (None, None, {"active": "blue"}, _units("blue"), "STATE_MISMATCH"),
    (None, b"managed\n", {"active": "legacy"}, _units("legacy"), "MARKER_MISMATCH"),
    (None, None, {"active": "legacy"}, _units("blue"), "EXPECTED_UNIT_INACTIVE"),
    (None, None, {"active": "legacy", "resume_managed": True}, _units("legacy"), "TRANSITION"),
    ({"active": "blue", "draining": {"slot": "green"}}, b"managed\n",
     {"active": "blue"}, _units("blue"), "TRANSITION"),
    (None, None, {"active": "legacy"},
     {**_units("legacy"), "green": ("loaded", "active", 43)}, "OTHER_UNIT_PRESENT"),
])
def test_runtime_rejects_partial_or_contradictory_state(state, marker, summary, units, error):
    with pytest.raises(check.StateError, match=error):
        check.stable_slot(state, marker, summary, units)
