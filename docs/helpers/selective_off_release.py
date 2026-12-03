"""Time one approved Selective shutdown through the existing panel API."""
from __future__ import annotations

import time


def request_off(client, *, profile, queue, clock=time.time):
    card = client.request("/api/state")["zapret2"]
    worker = card.get("worker") or {}
    key = card.get("config_key")
    if (card.get("mode") != "selective" or card.get("state") != "active"
            or card.get("fresh") is not True or card.get("policy_matched") is not True
            or card.get("configured_strategy") != profile or worker.get("profile") != profile
            or worker.get("queue") != queue or not isinstance(key, str) or not key):
        return {"command": "ACTIVE_NOT_CONFIRMED"}

    submitted = clock()
    result = client.request("/api/zapret2/mode", {"mode": "off", "expected": key})
    acknowledged = clock()
    if result.get("ok") is not True or result.get("changed") is not True:
        return {"command": "NOT_APPLIED"}
    return {"command": "ACCEPTED", "submitted_at": submitted, "acknowledged_at": acknowledged}
