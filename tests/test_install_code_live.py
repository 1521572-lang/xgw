from pathlib import Path

import pytest

from docs.helpers import install_code_live as live


@pytest.mark.parametrize("outcome", ("pass", "drift", "failed"))
def test_update_gates_and_rolls_back_on_failed_start_check(tmp_path, monkeypatch, outcome):
    old, new = tmp_path / "old", tmp_path / "new"
    saved = tmp_path / "backup"
    before = {name: "before" for name in (live.DAEMON, *live.CORES)}
    events = []
    snapshots = [before, {**before, live.DAEMON: "other"} if outcome == "drift" else before]
    monkeypatch.setattr(live, "units", lambda: snapshots.pop(0))
    monkeypatch.setattr(live, "entrypoint", lambda: b"old launcher")
    monkeypatch.setattr(live.health, "settings", lambda _root: {"settings": "same"})
    monkeypatch.setattr(live.health, "runtime", lambda _root, _now: ("legacy", 10809))
    monkeypatch.setattr(live, "https", lambda port: events.append(("https", port)))
    monkeypatch.setattr(live, "disk",
                        lambda a, b, state: events.append(("disk", a, b, state)))
    monkeypatch.setattr(live, "backup", lambda _old, _new: saved)
    monkeypatch.setattr(live, "install", lambda source: events.append(("install", source)))
    monkeypatch.setattr(live, "rollback",
                        lambda dst, *_: events.append(("rollback", dst)))
    monkeypatch.setattr(live, "run", lambda *_args, **_kwargs: '{"sources": [{"leases": {}}]}')

    def verify(*_args):
        events.append(("verify",))
        if outcome == "failed":
            raise live.WindowError("PROCESS_IDENTITY_MISMATCH")

    monkeypatch.setattr(live, "start_and_verify", verify)
    if outcome == "pass":
        live.apply(old, new)
    else:
        with pytest.raises(live.WindowError, match={
            "drift": "PRE_UPDATE_DRIFT", "failed": "CANDIDATE_REJECTED",
        }[outcome]):
            live.apply(old, new)
    assert events[:3] == [
        ("disk", old, new, "BASELINE"),
        ("https", 10809),
        ("disk", saved / "baseline", saved / "candidate", "BASELINE"),
    ]
    if outcome == "drift":
        assert len(events) == 3
    else:
        assert events[3:6] == [
            ("install", saved / "candidate"),
            ("disk", saved / "baseline", saved / "candidate", "CANDIDATE"),
            ("verify",),
        ]
        assert events[6:] == ([("rollback", saved)] if outcome == "failed" else [])


def test_baseline_code_step_does_not_pass_a_callback(tmp_path, monkeypatch):
    captured = []

    def run(argv, **kwargs):
        captured.append((argv, kwargs))

    monkeypatch.setattr(live.subprocess, "run", run)
    live.install(tmp_path / "baseline", pause=False)
    [argv, params] = captured[0]
    assert argv[-2:] == [str(tmp_path / "baseline"), "stopped"]
    assert params["env"]["PYTHONPATH"] == str(Path(argv[-2]) / "src")
