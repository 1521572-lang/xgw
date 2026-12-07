"""Bounded HTTPS verification through an existing sing-box listener."""

from urllib.parse import urlsplit

from .. import engine, fetch
from ..config import Config, probe_bytes
from ..generator import builder, validate
from ..generator import singbox as sb
from ..paths import Paths
from ..watch import checks
from ..xraycore import metrics
from ..xraycore.api import ApiClient, ApiError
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


def _xray_inbound(xray: dict, fingerprint: str, bridge: dict) -> tuple[str, int, str] | None:
    members = [node for node in builder.applied_nodes(xray)
               if node.role == "proxy" and fingerprint.startswith(node.fingerprint)]
    if len(members) != 1:
        return None
    node = members[0]
    outbounds = [item for item in xray["outbounds"] if item.get("tag") == node.tag]
    inbounds = [item for item in xray["inbounds"] if item.get("tag") == node.probe_tag]
    if len(outbounds) != 1 or len(inbounds) != 1:
        return None
    expected = sb.bridge_outbound(bridge["listen_port"], "d", bridge["users"][0]["password"])
    if any(outbounds[0].get(key) != value for key, value in expected.items()):
        return None
    inbound = inbounds[0]
    accounts = inbound["settings"].get("accounts")
    if (inbound.get("protocol") != "http" or inbound.get("listen") != sb.LOCAL
            or not 1024 <= node.probe_port < 65536
            or not isinstance(accounts, list) or len(accounts) != 1):
        return None
    account = accounts[0]
    if account.get("user") != builder.PROBE_USER or not account.get("pass"):
        return None
    route = {"type": "field", "inboundTag": [node.probe_tag], "outboundTag": node.tag}
    for rule in xray["routing"]["rules"]:
        tags = rule.get("inboundTag")
        if isinstance(tags, str):
            tags = [tags]
        if not tags:
            return None
        if node.probe_tag in tags:
            return (node.tag, node.probe_port, account["pass"]) if rule == route else None
    return None


def _downlink(paths: Paths, applied: dict, tag: str) -> int | None:
    try:
        endpoint = metrics.applied_endpoint(applied, paths.xray_metrics_socket)
        snapshot = metrics.fetch_metrics(endpoint, timeout=3)
    except (fetch.FetchError, OSError, RuntimeError, ValueError):
        return None
    return metrics.outbound_downlinks(snapshot).get(tag)


def _bridge_problem(
    api: ApiClient, bridge: tuple[str, int, str, str], *, mismatch: str,
) -> str | None:
    try:
        return None if api.socks_bridge_matches(*bridge) else mismatch
    except ApiError:
        return "xray_api_unavailable"


def probe(cfg: Config, paths: Paths, *, via_xray: bool = False) -> dict:
    """Check one identifiable member through its configured listener, without writing state."""
    result = {"ok": False, "attempted": False, "reason": None, "http_status": 0, "bytes": 0}
    if cfg.zapret2.mode == "standalone":
        return result | {"reason": "standalone"}
    if paths.api_dirty_file.exists() or paths.pending_config_file.exists():
        return result | {"reason": "xray_unsettled"}
    state = processes.read(paths)
    active = state["active"]
    if state["pending"] or (state["draining"] and not via_xray):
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

    port = inbound["listen_port"]
    user = inbound["users"][0]
    username, password = user["username"], user["password"]
    xray_service, xray_run, before = None, None, None
    api = None
    if via_xray:
        result["xray_downlink_delta"] = None
        target = _xray_inbound(xray, candidates[0], inbound)
        binary = validate.find_xray(None, paths)
        if target is None or binary is None:
            return result | {"reason": "xray_probe_route_unconfirmed"}
        tag, port, password = target
        username = builder.PROBE_USER
        xray_service = engine.make_service(paths, binary)
        xray_run = xray_service.runtime_generation()
        if xray_run is None:
            return result | {"reason": "xray_process_unconfirmed"}
        api = engine.make_api(paths, binary)
        bridge = (tag, inbound["listen_port"], user["username"], user["password"])
        if problem := _bridge_problem(api, bridge, mismatch="xray_bridge_unconfirmed"):
            return result | {"reason": problem}
        before = _downlink(paths, xray, tag)
        if before is None:
            return result | {"reason": "xray_counters_unavailable"}

    def stable() -> bool:
        return (processes.read(paths) == state
                and engine.read_json(paths.xray_config_file) == xray
                and engine.read_json(paths.singbox_config_file) == current
                and engine.read_json(slot_path) == current
                and engine.singbox_direct_candidates(cfg, paths, xray, current) == candidates
                and not paths.api_dirty_file.exists() and not paths.pending_config_file.exists()
                and (xray_service is None or xray_service.runtime_generation() == xray_run)
                and processes.generation_run(active) == run)

    if not stable():
        return result | {"reason": "state_changed"}
    reply = checks.http_get_via_proxy(
        sb.LOCAL, port, cfg.probe.url,
        proxy_user=username, proxy_pass=password, user_agent=cfg.probe.user_agent,
        max_total=MAX_SECONDS, max_bytes=BODY_LIMIT, min_body=expected or 1,
    )
    result["attempted"] = True
    after, bridge_problem = None, None
    if api is not None and reply.ok:
        after = _downlink(paths, xray, tag)
        bridge_problem = _bridge_problem(api, bridge, mismatch="xray_bridge_changed")
    if not stable():
        return result | {"reason": "state_changed"}
    result.update(http_status=reply.status, bytes=reply.downloaded)
    if reply.downloaded >= BODY_LIMIT:
        return result | {"reason": "body_limit"}
    if not reply.ok:
        return result | {"reason": reply.kind or "request_failed"}
    if before is not None:
        delta = after - before if after is not None and after >= before else None
        result["xray_downlink_delta"] = delta
        if bridge_problem:
            return result | {"reason": bridge_problem}
        if delta is None:
            return result | {"reason": "xray_counters_unavailable"}
        if delta < reply.downloaded:
            return result | {"reason": "xray_traffic_unconfirmed"}
    return result | {"ok": True}
