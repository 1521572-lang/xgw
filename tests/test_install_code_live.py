from pathlib import Path

import pytest

from docs.helpers import install_code_live as live


@pytest.mark.parametrize("outcome", ("pass", "drift", "failed"))
@pytest.mark.parametrize("use_custom", [False, True])
def test_update_gates_and_rolls_back_on_failed_start_check(tmp_path, monkeypatch, outcome,
                                                          use_custom):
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
    monkeypatch.setattr(live, "backup", lambda _old, _new: saved)
    monkeypatch.setattr(live, "install", lambda source: events.append(("install", source)))

    def disk(a, b, state):
        events.append(("disk", a, b, state))

    def unexpected_disk(*_args):
        pytest.fail("the default layout check was used")

    monkeypatch.setattr(live, "disk", unexpected_disk if use_custom else disk)
    options = {"verify_disk": disk} if use_custom else {}

    def rollback(dst, *_args, verify_disk):
        assert verify_disk is disk
        events.append(("rollback", dst))

    monkeypatch.setattr(live, "rollback", rollback)
    monkeypatch.setattr(live, "run", lambda *_args, **_kwargs: '{"sources": [{"leases": {}}]}')

    def verify(*_args):
        events.append(("verify",))
        if outcome == "failed":
            raise live.WindowError("PROCESS_IDENTITY_MISMATCH")

    monkeypatch.setattr(live, "start_and_verify", verify)
    if outcome == "pass":
        live.apply(old, new, **options)
    else:
        with pytest.raises(live.WindowError, match={
            "drift": "PRE_UPDATE_DRIFT", "failed": "CANDIDATE_REJECTED",
        }[outcome]):
            live.apply(old, new, **options)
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


@pytest.mark.parametrize(("nfqueue", "state", "paths", "changed", "code_only"), [
    (False, "BASELINE", 624, 9, True),
    (False, "CANDIDATE", 624, 9, True),
    (True, "BASELINE", 627, 36, False),
    (True, "CANDIDATE", 628, 36, False),
])
def test_disk_checks_selected_layout(tmp_path, monkeypatch, nfqueue, state, paths, changed,
                                     code_only):
    view = {"state": state, "expected": paths, "changed": changed, "code_only": code_only,
            "missing": 0, "extra": 0, "drift": 0}
    monkeypatch.setattr(live.attestation, "readiness", lambda *_args: view)
    live.disk(tmp_path, tmp_path, state, nfqueue_layout=nfqueue)
    with pytest.raises(live.WindowError, match="INSTALLED_PAYLOAD_MISMATCH"):
        live.disk(tmp_path, tmp_path, state, nfqueue_layout=not nfqueue)
    view["drift"] = 1
    with pytest.raises(live.WindowError, match="INSTALLED_PAYLOAD_MISMATCH"):
        live.disk(tmp_path, tmp_path, state, nfqueue_layout=nfqueue)


@pytest.mark.parametrize("state", ("BASELINE", "CANDIDATE"))
def test_selective_tls_layout_matches_exact_changed_paths(tmp_path, monkeypatch, state):
    baseline, candidate = tmp_path / "old", tmp_path / "new"
    other = live.attestation.PACKAGE / "daemon.py"
    old = dict.fromkeys(live.SELECTIVE_TLS_FILES | {other}, "old")
    new = old | dict.fromkeys(live.SELECTIVE_TLS_FILES, "new")
    view = {"state": state, "expected": 628, "changed": 3, "code_only": True,
            "missing": 0, "extra": 0, "drift": 0}
    monkeypatch.setattr(live.attestation, "readiness", lambda *_args: view)
    monkeypatch.setattr(live.attestation, "manifest", lambda path: old if path == baseline else new)
    live.disk(baseline, candidate, state, selective_tls_layout=True)

    unchanged = next(iter(live.SELECTIVE_TLS_FILES))
    new[unchanged], new[other] = "old", "new"
    with pytest.raises(live.WindowError, match="INSTALLED_PAYLOAD_MISMATCH"):
        live.disk(baseline, candidate, state, selective_tls_layout=True)
