"""Qt scheduler regression tests for state requests across refresh and visibility changes."""

import json
import os
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PyQt6.QtWidgets")

from xgw.gui import client as clienting  # noqa: E402
from xgw.gui import model  # noqa: E402


class StateReply:
    def __init__(self, status, state=None):
        self.status = status
        self.state = {"now": 1000, "updated": 999} if state is None else state

    def attribute(self, _):
        return self.status

    def readAll(self):
        return json.dumps(self.state).encode()

    def error(self):
        return clienting.QNetworkReply.NetworkError.NoError

    def deleteLater(self):
        pass


@pytest.mark.parametrize("status", [200, 503, 401])
def test_explicit_updates_coalesce_while_state_request_is_pending(qapp, status):
    client = clienting.ApiClient(model.Session(8080, "a" * 64))
    client.running = True
    try:
        old = client.gate.begin()
        visibility_generation = client._visibility_generation
        client.set_visible(False)
        client.set_visible(True)
        client.poll_soon(0.0)
        assert not client.timer.isActive()
        assert client.gate.issued == old

        client._state_done(StateReply(status), old, visibility_generation)
        if status == 401:
            assert not client.timer.isActive() and client.link == clienting.LINK_AUTH
            return
        assert client.timer.isActive() and client.timer.interval() == 0
        assert client.gate.issued == old

        # When the follow-up completes the normal polling interval resumes.
        next_poll = client.gate.begin()
        client._state_done(StateReply(200), next_poll, client._visibility_generation)
        assert client.timer.interval() == int(model.POLL_VISIBLE * 1000)
    finally:
        client.close()


def test_refresh_requested_by_state_signal_precedes_the_regular_timer(qapp):
    client = clienting.ApiClient(model.Session(8080, "a" * 64))
    client.running = True
    client.stateReceived.connect(lambda _: client.poll_soon(0.0))
    try:
        number = client.gate.begin()
        client._state_done(StateReply(200), number, client._visibility_generation)
        assert client.timer.interval() == 0
    finally:
        client.close()


@pytest.mark.parametrize("poll_while_hidden", [False, True], ids=["before-hide", "while-hidden"])
def test_state_poll_omits_wan_sample_from_previous_visibility(qapp, monkeypatch, poll_while_hidden):
    client = clienting.ApiClient(model.Session(8080, "a" * 64))
    payload = {"now": 1000, "updated": 999, "state": "HEALTHY"}
    delayed_sample = {"device": "wan0", "ifindex": 2, "time_ns": 10**9, "rx": 0, "tx": 0}
    fresh_sample = {**delayed_sample, "time_ns": 4 * 10**9, "rx": 375_000}
    replies = iter([
        StateReply(200, {**payload, "wan_sample": delayed_sample}),
        StateReply(200, {**payload, "wan_sample": fresh_sample}),
    ])
    callbacks, states = [], []
    monkeypatch.setattr(client, "network", SimpleNamespace(get=lambda _request: next(replies)))
    monkeypatch.setattr(client, "_send", lambda _reply, callback: callbacks.append(callback))
    client.stateReceived.connect(states.append)
    client.running = True
    try:
        if poll_while_hidden:
            client.set_visible(False)
        client.poll()
        client.set_visible(False)
        client.set_visible(True)
        assert not client.timer.isActive()
        assert client.gate.issued == 1

        callbacks.pop()()
        assert "wan_sample" not in states[-1]
        assert states == [payload] and client.state == payload
        assert client.link == clienting.LINK_OK
        assert client.timer.isActive() and client.timer.interval() == 0

        client.poll()
        client.set_visible(True)
        callbacks.pop()()
        assert states[-1]["wan_sample"] == fresh_sample
        assert client.gate.issued == 2
        assert client.timer.interval() == int(model.POLL_VISIBLE * 1000)
    finally:
        client.close()


@pytest.mark.parametrize("denied", ["/api/state", "/api/pool", "/api/scan"])
@pytest.mark.parametrize("reply_after_login", [False, True])
def test_401_invalidates_current_session_replies(
        qapp, monkeypatch, denied, reply_after_login):
    client = clienting.ApiClient(model.Session(8080, "a" * 64))
    payload = {"now": 1000, "updated": 999, "state": "HEALTHY"}
    replies = {}
    sent = []
    events = []

    def request(req, _body=None):
        path = req.url().path()
        sent.append(path)
        reply = StateReply(200, payload | {"ok": True})
        reply.path = path
        return reply

    def send(reply, callback):
        replies[reply.path] = (reply, callback)

    def complete(path, status):
        reply, callback = replies.pop(path)
        reply.status = status
        callback()

    def loaded(kind):
        return lambda data, error: events.append((kind, data is not None, bool(error)))

    monkeypatch.setattr(client, "network", SimpleNamespace(get=request, post=request))
    monkeypatch.setattr(client, "_send", send)
    client.stateReceived.connect(lambda state: events.append(("state", state)))
    client.actionFinished.connect(lambda key, success, _: events.append((key, success)))
    client.running = True
    try:
        client.poll()
        complete("/api/state", 200)
        assert client.state is not None and client.link == clienting.LINK_OK
        events.clear()

        client.poll()
        assert client.fetch("pool", "/api/pool", loaded("pool"))
        assert client.fetch("traffic", "/api/traffic", loaded("traffic"))
        assert client.act("scan")
        complete(denied, 401)
        assert client.link == clienting.LINK_AUTH and client.state is None
        if denied == "/api/pool":
            assert events == [("pool", False, True)]
        elif denied == "/api/scan":
            assert events == [("scan", False)]
        else:
            assert not events
        events.clear()

        sent_before = sent.copy()
        client.set_visible(False)
        client.set_visible(True)
        client.poll_soon(0)
        client.poll()
        assert not client.fetch("pool", "/api/pool", loaded("refused"))
        assert not client.act("scan") and not client.act("refresh")
        assert sent == sent_before and not client.timer.isActive()
        assert events == [("refused", False, True)]
        events.clear()

        if reply_after_login:
            client.set_session(model.Session(8080, "b" * 64))
            assert client.timer.isActive()
        for path in list(replies):
            complete(path, 200)
        assert not events and client.state is None and not client.actions.busy("scan")
        assert client.link == clienting.LINK_AUTH

        if not reply_after_login:
            client.set_session(model.Session(8080, "b" * 64))
        client.poll()
        complete("/api/state", 200)
        assert client.link == clienting.LINK_OK and events == [("state", payload | {"ok": True})]
        assert client.fetch("pool", "/api/pool", loaded("pool"))
        complete("/api/pool", 200)
        assert events[-1] == ("pool", True, False)
    finally:
        client.close()
