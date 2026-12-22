"""Join private panel and route snapshots before checking a fresh post-failure player.

Inputs are full panel status cards and route_evidence snapshots, never a pasted
verdict. The panel projects a failed gate closure as blocked, not fallback.
"""

import re

from docs.helpers.selective_media_evidence import number
from xgw.desync.monitor_probes import exact_range_verified, matched_policy
from xgw.watch.zapret2_control import FRESH_SECONDS
from xgw.xraycore.access import journal_identity
from xgw.zapret2 import OUT


def _selected(card):
    return (card["mode"] == "selective" and card["engine_mode"] == "off"
            and card["source"] == "selected" and card["gateway_route"] is None
            and card["without_vpn"] is False and card["youtube_scope"] is True
            and card["youtube_transport_probe"] is True)


def _rule_removed(old, new):
    # The rule may be replaced in place or by a new Xray process. In either
    # case both clocks must describe the same interval on the same boot.
    if (old["client_zapret2_rule"] is not True or new["client_zapret2_rule"] is not False
            or old["tags"].get(OUT, {}).get("group") != "zapret2"
            or journal_identity(old["xray_epoch"])[0] != journal_identity(new["xray_epoch"])[0]):
        return False
    for snap in (old, new):
        if (type(snap["monotonic_ns"]) is not int or snap["monotonic_ns"] <= 0
                or not re.fullmatch("[0-9a-f]{64}", snap["config_sha256"])):
            return False
    if old["config_sha256"] == new["config_sha256"]:
        return False
    if "config_semantic_sha256" in old or "config_semantic_sha256" in new:
        a, b = (s["config_semantic_sha256"] for s in (old, new))
        if a == b or not all(re.fullmatch("[0-9a-f]{64}", value) for value in (a, b)):
            return False
    if "config_sections_sha256" in old or "config_sections_sha256" in new:
        a, b = (s["config_sections_sha256"]["routing"] for s in (old, new))
        if a == b or not all(re.fullmatch("[0-9a-f]{64}", value) for value in (a, b)):
            return False
    wall = new["unix"] - old["unix"]
    elapsed = (new["monotonic_ns"] - old["monotonic_ns"]) / 1e9
    return elapsed > 0 and abs(wall - elapsed) <= 1


def worker_return(active, applied, fallback, before):
    """Check a bounded active → worker failure → restored route sequence."""
    if (not matched_policy(active, fallback)
            or not re.fullmatch("[0-9a-f]{64}", active["config_key"])
            or not _selected(active) or not _selected(fallback)
            or active["state"] != "active" or active["reason"] != "youtube_transport_ok"
            or fallback["state"] != "fallback"
            or fallback["reason"] not in ("worker_down", "queue_stalled")):
        return False

    original = active["evidence"]
    cdn = original["transport_probes"]["cdn"]
    if (type(active["check_seconds"]) is not int or not 60 <= active["check_seconds"] <= 900
            or original["transport"] != "https_reachable"
            or original["transport_probes"]["page"]["ok"] is not True
            or not exact_range_verified(cdn, cdn.get("ok"))):
        return False
    # For worker and queue failures the controller checks the page once.
    # A previous CDN retry is not evidence for the current route change.
    control = fallback["evidence"]
    at = control["vpn_control_at"]
    attempts = control["vpn_control_attempts"]
    if (control["vpn_control"] != "pass" or control["vpn_control_reason"] != "ok"
            or control["vpn_control_target"] != "page"
            or control["vpn_control_retry_pending"] is not False
            or not isinstance(attempts, list) or len(attempts) != 1):
        return False
    attempt = attempts[0]
    if (attempt["verdict"] != "pass" or attempt["reason"] != "ok"
            or not number(attempt["at"]) or attempt["at"] != at):
        return False

    start, finish = active["observed_at"], fallback["observed_at"]
    probe, verified = cdn["started_at"], original["last_transport_ok_at"]
    if not all(map(number, (probe, verified, start, applied["unix"], at, finish, before["unix"]))):
        return False
    return (0 < probe <= verified <= start <= applied["unix"] < at <= finish <= before["unix"]
            and start - verified <= active["check_seconds"]
            and before["unix"] - start <= FRESH_SECONDS
            and _rule_removed(applied, before))
