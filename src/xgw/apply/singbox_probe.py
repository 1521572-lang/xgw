"""Bounded HTTPS verification through an existing sing-box listener."""

from urllib.parse import urlsplit

from .. import engine
from ..config import Config, probe_bytes
from ..generator import singbox as sb
from ..paths import Paths
from ..watch import checks
from . import singbox_process as processes

MAX_SECONDS = 12.0
BODY_LIMIT = 128 * 1024


def _direct_inbound(current: dict, fingerprint: str) -> dict | None:
    tag = sb.tag_in(fingerprint, "d")
    matching = [item for item in current["inbounds"] if item.get("tag") == tag]
    if len(matching) != 1:
        return None
    inbound = matching[0]
    port = inbound.get("listen_port")
    users = inbound.get("users")
    if (inbound.get("listen") != sb.LOCAL or inbound.get("type") != "mixed"
            or type(port) is not int or not 1024 <= port < 65536
            or not isinstance(users, list) or len(users) != 1 or not isinstance(users[0], dict)
            or not all(isinstance(users[0].get(key), str) and users[0][key]
                       for key in ("username", "password"))):
        return None
    outbound = sb.tag_out(fingerprint, "d")
    for rule in current["route"]["rules"]:
        if (set(rule) != {"action", "inbound", "outbound"} or rule["action"] != "route"
                or not isinstance(rule["inbound"], list)):
            return None
        if tag in rule["inbound"]:
            return inbound if rule["inbound"] == [tag] and rule["outbound"] == outbound else None
    return None


def probe(cfg: Config, paths: Paths) -> dict:
    """Check one identifiable member through its configured listener, without writing state."""
    result = {"ok": False, "attempted": False, "reason": None, "http_status": 0, "bytes": 0}
    if cfg.zapret2.mode == "standalone":
        return result | {"reason": "standalone"}
    if paths.api_dirty_file.exists() or paths.pending_config_file.exists():
        return result | {"reason": "xray_unsettled"}
    state = processes.read(paths)
    active = state["active"]
    if state["pending"] or state["draining"]:
        return result | {"reason": "generation_busy"}
    if active not in processes.SLOTS:
        return result | {"reason": "managed_generation_required"}

    xray = engine.read_json(paths.xray_config_file)
    current = engine.read_json(paths.singbox_config_file)
    slot_path = processes.config_path(paths, active)
    if xray is None or current is None:
        return result | {"reason": "config_unavailable"}
    if engine.read_json(slot_path) != current:
        return result | {"reason": "active_config_mismatch"}
    candidates = engine.singbox_direct_candidates(cfg, paths, xray, current)
    if candidates is None:
        return result | {"reason": "inventory_unavailable"}
    if len(candidates) != 1:
        return result | {"reason": "no_candidate" if not candidates else "multiple_candidates"}
    inbound = _direct_inbound(current, candidates[0])
    if inbound is None:
        return result | {"reason": "listener_unconfirmed"}

    url = urlsplit(cfg.probe.url)
    expected = probe_bytes(cfg.probe.url)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or (expected is not None and not 1 <= expected < BODY_LIMIT)):
        return result | {"reason": "unsupported_probe_url"}
    run = processes.generation_run(active)
    if run is None:
        return result | {"reason": "active_process_unconfirmed"}

    def stable() -> bool:
        return (processes.read(paths) == state
                and engine.read_json(paths.xray_config_file) == xray
                and engine.read_json(paths.singbox_config_file) == current
                and engine.read_json(slot_path) == current
                and engine.singbox_direct_candidates(cfg, paths, xray, current) == candidates
                and not paths.api_dirty_file.exists() and not paths.pending_config_file.exists()
                and processes.generation_run(active) == run)

    if not stable():
        return result | {"reason": "state_changed"}
    user = inbound["users"][0]
    reply = checks.http_get_via_proxy(
        sb.LOCAL, inbound["listen_port"], cfg.probe.url,
        proxy_user=user["username"], proxy_pass=user["password"], user_agent=cfg.probe.user_agent,
        max_total=MAX_SECONDS, max_bytes=BODY_LIMIT, min_body=expected or 1,
    )
    result["attempted"] = True
    if not stable():
        return result | {"reason": "state_changed"}
    result.update(http_status=reply.status, bytes=reply.downloaded)
    if reply.downloaded >= BODY_LIMIT:
        return result | {"reason": "body_limit"}
    if not reply.ok:
        return result | {"reason": reply.kind or "request_failed"}
    return result | {"ok": True}
