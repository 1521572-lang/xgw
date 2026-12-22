"""VPN restoration and subscription proof using private, synthetic data only."""

import json
from types import SimpleNamespace

import pytest
import test_selective_vpn_seek as runner
import test_zapret2_panel as panel
from test_playback_seek_flow import _trace
from test_playback_seek_replay import _write
from test_selective_admission import active

from docs.helpers import selective_admission as trial
from docs.helpers import selective_flow_evidence as flow

CONFLICTS = {
    "restoring": {"gateway_route": "vpn_restoring"},
    "standalone": {"without_vpn": True},
    "requested": {"reason": "vpn_requested"},
}


@runner.pytestmark
@pytest.mark.parametrize("stage", ["vpn-before", "vpn-after"])
@pytest.mark.parametrize("conflict", CONFLICTS)
def test_reject_premature_return(tmp_path, monkeypatch, stage, conflict):
    prepare = runner._inputs

    def inputs(root, case):
        prepare(root, case)
        path = root / f"{stage}.input"
        path.write_text(json.dumps(json.loads(path.read_text()) | CONFLICTS[conflict]))

    monkeypatch.setattr(runner, "_inputs", inputs)
    code, steps = runner._run(tmp_path, "xray")
    assert code == 2
    assert {key: rc for key, rc in steps.items() if rc} == {stage: 2}
    if stage == "vpn-before":
        assert "play-seek" not in steps and not (tmp_path / "journal-request").exists()
    else:
        runner._finish(steps)
        assert steps["flow-seek"] == 0


def _unqualified(case):
    tag = {"pool": "pool-private", "unknown": "custom-private"}.get(case, "proxy-private")
    # Leave an active bridge in the same trace. Every matched stream must qualify.
    trace = _trace([tag, "proxy-bridge"])
    before, after = trace[-2:]
    if tag != "proxy-private":
        for snap in (before, after):
            snap["tags"][tag] = snap["tags"]["proxy-private"].copy()
    elif case == "idle":
        after["tags"][tag]["uplink"] = before["tags"][tag]["uplink"]
    else:
        after["tags"][tag]["downlink"] = None
    return trace


@runner.pytestmark
@pytest.mark.parametrize("case", ["pool", "unknown", "idle", "missing"])
def test_reject_unqualified_vpn(tmp_path, monkeypatch, case):
    monkeypatch.setattr(runner, "_trace", lambda *_args, **_kwargs: _unqualified(case))
    code, steps = runner._run(tmp_path, "both")
    assert code == 2
    runner._finish(steps)
    assert {key: rc for key, rc in steps.items() if rc} == {"flow-seek": 2}
    payload = (tmp_path / "flow-seek.out").read_text()
    assert all(value not in payload for value in ("private", "proxy-", "192.0.", "198.51."))
    result = json.loads(payload)
    assert not result["ok"] and not result["subscription_verified"]
    assert result["flow_seek"] == "SUBSCRIPTION_UNCONFIRMED"


@pytest.mark.parametrize("case", ["pool", "unknown", "idle", "missing"])
def test_generic_vpn_is_unchanged(tmp_path, case):
    summary, rows, journal, before, after = _unqualified(case)
    result = flow.seek_flow(*_write(tmp_path, summary, rows), journal, before, after, "vpn")
    assert result["ok"] and result["flow_seek"] == "VPN_CONFIRMED"
    assert "subscription_verified" not in result


@pytest.mark.parametrize("tag", ["proxy-private", "proxy-bridge", "spare-private"])
def test_subscription_evidence(tmp_path, tag):
    summary, rows, journal, before, after = _trace([tag])
    for snap in (before, after):
        snap["tags"]["spare-private"] = snap["tags"]["proxy-private"].copy()
    files = _write(tmp_path, summary, rows)
    result = flow.seek_flow(*files, journal, before, after, "subscription")
    assert result["ok"] and result["subscription_verified"]
    assert result["flow_seek"] == "VPN_CONFIRMED" and tag not in json.dumps(result)


def _cards():
    cfg, snap = panel.fixture(engine="off", state="off")
    pending = panel.view(cfg, snap | {"standalone_path": "vpn_restoring"})
    ready = panel.view(cfg, snap)
    assert pending["gateway_route"] == "vpn_restoring" and ready["gateway_route"] is None
    assert pending["state"] == pending["mode"] == "off" and trial.matched(pending)
    assert not trial.off(pending) and trial.off(ready)
    return pending, ready


@pytest.mark.parametrize("mode", ["selective", "standalone"])
def test_no_admission_while_restoring(tmp_path, mode):
    pending, _ = _cards()
    receipt = tmp_path / "receipt"

    def request(path, body=None):
        assert path == trial.OVERVIEW and body is None
        return {"zapret2": pending}

    client = SimpleNamespace(request=request)
    with pytest.raises(trial.TrialError, match="expected_fresh_off"):
        if mode == "standalone":
            trial.start_standalone(client, receipt)
        else:
            trial.activate(client, SimpleNamespace(receipt=receipt))
    assert not receipt.exists()


@pytest.mark.parametrize("mode", ["selective", "standalone"])
@pytest.mark.parametrize("end", ["ready", "timeout", "policy_changed"])
def test_disable_waits_without_reposting(tmp_path, monkeypatch, mode, end):
    pending, ready = _cards()
    if end == "policy_changed":
        ready["config_key"] = "different"
    receipt = tmp_path / "receipt"
    receipt.write_text("trial\n")
    cards = [{"config_key": "trial", "mode": mode}, pending, ready]
    posts = []
    clock = [0]

    def request(path, body=None):
        if body is None:
            assert path == trial.OVERVIEW
            return {"zapret2": cards.pop(0)}
        posts.append((path, body))
        return {"ok": True, "config_key": pending["config_key"]}

    def sleep(seconds):
        clock[0] += 55 if end == "timeout" else seconds

    monkeypatch.setattr(trial, "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep))
    client = SimpleNamespace(request=request)
    if end == "ready":
        assert trial.disable(client, receipt) == 0
    else:
        reason = "off_deadline" if end == "timeout" else "policy_changed"
        with pytest.raises(trial.TrialError, match=reason):
            trial.disable(client, receipt)
    assert posts == [(trial.MODE, {"expected": "trial", "mode": "off"})]
    assert len(cards) == (1 if end == "timeout" else 0)


@pytest.mark.parametrize("conflict", CONFLICTS)
def test_active_cdn_does_not_override_routing(monkeypatch, conflict):
    sample = active(110) | CONFLICTS[conflict]
    monkeypatch.setattr(trial, "observations", lambda *_args: iter([sample]))
    assert trial.observe_admission(None, "key", 1, 100, 180) == 2


@pytest.mark.parametrize("route", ["standalone_pending", "vpn_restoring", None])
def test_standalone_requires_consistent_route(route):
    _, card = _cards()
    card.update(mode="standalone", state="active", without_vpn=True, gateway_route=route)
    assert not trial.standalone_ready(card)
