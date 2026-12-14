"""Compare applied Xray sections to a read-only projection of the current settings."""

from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from pathlib import Path

from xgw import config, engine, managed
from xgw.freepool import traffic
from xgw.generator import builder
from xgw.generator.diff import diff_configs
from xgw.model import ServerNode
from xgw.net.capture import capture_inbounds
from xgw.paths import Paths
from xgw.watch import target
from xgw.xraycore import metrics

BASE_OUTBOUND_TAGS = {"direct", "direct-noise", "block", "dns-out"}
PROBE_FIELDS = ("destination", "connectivity", "interval", "sampling", "timeout", "httpMethod")
METRICS_RULE = {"type": "field", "inboundTag": [metrics.INBOUND_TAG], "outboundTag": metrics.TAG}


class ProjectionError(ValueError):
    """The existing input files could not be compared consistently."""


def _stamp(path: Path) -> tuple | None:
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _project(paths: Paths, cfg: config.Config) -> dict:
    # One synthetic participant is enough to build the fixed sections. No servers are
    # resolved, tested or activated. Dynamic outbounds are disregarded below.
    placeholder = ServerNode(
        "c0decafe", "diagnostic", "xx", "vless", "127.0.0.1", 9,
        {"protocol": "vless", "streamSettings": {}}, "diagnostic",
    )
    return builder.build(
        cfg, builder.Selection(members=[placeholder]), hosts={}, probe_password="diagnostic",
        probe_url=target.observatory_url(cfg, paths), containers_tun=engine.containers_tun(cfg),
        api_listen=str(paths.xray_api_socket), metrics_socket=paths.xray_metrics_socket,
        pool_devices=traffic.pool_devices(cfg), pool_all=traffic.whole_house(cfg),
    ).config


def _fixed(config: dict) -> dict:
    # A synthetic selection cannot reproduce arbitrary subscription chains or outbounds.
    outbounds = [row for row in config.get("outbounds", []) if row.get("tag") in BASE_OUTBOUND_TAGS]
    return {**config, "outbounds": outbounds}


def _probe_fields(applied: dict, projected: dict) -> list[str]:
    old = applied.get("burstObservatory") or {}
    new = projected.get("burstObservatory") or {}
    fields = ["subjectSelector"] if old.get("subjectSelector") != new.get("subjectSelector") else []
    old_ping = old.get("pingConfig") or {}
    new_ping = new.get("pingConfig") or {}
    return fields + [field for field in PROBE_FIELDS if old_ping.get(field) != new_ping.get(field)]


def staged_config(applied: dict, projected: dict, metrics_path: Path) -> dict:
    """Reconcile the metrics listener and existing builtin outbounds in memory."""
    metrics.applied_endpoint(applied, metrics_path)
    if metrics.applied_endpoint(projected, metrics_path) != metrics_path:
        raise ProjectionError("UNSUPPORTED_PROJECTED_METRICS")
    desired = [row for row in projected["inbounds"] if row.get("tag") == metrics.INBOUND_TAG]
    existing = [row for row in applied["inbounds"] if row.get("tag") == metrics.INBOUND_TAG]
    if len(desired) != 1 or len(existing) > 1:
        raise ProjectionError("AMBIGUOUS_METRICS_INBOUND")
    current_rules = applied["routing"]["rules"]
    own_rules = [rule for rule in current_rules
                 if metrics.INBOUND_TAG in (rule.get("inboundTag") or ())]
    if any(rule != METRICS_RULE for rule in own_rules):
        raise ProjectionError("CUSTOM_METRICS_RULE")

    staged = deepcopy(applied)
    staged["metrics"] = deepcopy(projected["metrics"])
    if existing:
        staged["inbounds"] = [deepcopy(desired[0]) if row.get("tag") == metrics.INBOUND_TAG else row
                              for row in staged["inbounds"]]
    else:
        staged["inbounds"].append(deepcopy(desired[0]))
    rules = [rule for rule in staged["routing"]["rules"] if rule != METRICS_RULE]
    staged["routing"]["rules"] = [deepcopy(METRICS_RULE), *rules]
    builtin = {row["tag"]: row for row in projected["outbounds"]
               if row.get("tag") in BASE_OUTBOUND_TAGS}
    # Preserve the outbound topology. Every applied tag remains available and at the same index.
    staged["outbounds"] = [deepcopy(builtin[row["tag"]]) if row.get("tag") in builtin else row
                           for row in staged["outbounds"]]
    return staged


def reconcile(applied: dict, projected: dict, metrics_path: Path) -> dict:
    staged = staged_config(applied, projected, metrics_path)
    remaining = diff_configs(_fixed(staged), _fixed(projected)).restart_reasons
    before_transport = metrics.applied_endpoint(applied, metrics_path)
    return {
        "state": "blocked" if remaining else "unchanged" if staged == applied else "staged",
        "metrics_before": "unix" if before_transport == metrics_path else "tcp",
        "metrics_after": "unix",
        "capture_change_required": capture_inbounds(staged) != capture_inbounds(projected),
        "restart_reasons": diff_configs(applied, staged).restart_reasons,
        "remaining_restart_reasons": remaining,
    }


def compare(paths: Paths, *, include_reconcile: bool = False) -> dict:
    inputs = (paths.config_file, managed.path_for(paths.config_file), paths.xray_config_file,
              target._fallback_file(paths))
    before = tuple(_stamp(path) for path in inputs)
    applied = engine.read_json(paths.xray_config_file)
    if not applied:
        raise ProjectionError("XRAY_CONFIG_UNREADABLE")
    cfg, _warnings = config.load(paths.config_file)
    projected = _project(paths, cfg)
    if before != tuple(_stamp(path) for path in inputs):
        raise ProjectionError("INPUTS_CHANGED")
    result = {
        "restart_reasons": diff_configs(_fixed(applied), _fixed(projected)).restart_reasons,
        "observatory_fields": _probe_fields(applied, projected),
    }
    if include_reconcile:
        result["reconcile"] = reconcile(applied, projected, paths.xray_metrics_socket)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/"))
    parser.add_argument("--reconcile", action="store_true", help="Report a staged static plan")
    args = parser.parse_args()
    try:
        result = compare(Paths(root=args.root.resolve()), include_reconcile=args.reconcile)
    except ProjectionError as error:
        print(str(error), file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError,
            config.ConfigError, builder.BuildError):
        print("XRAY_PROJECTION_UNAVAILABLE", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
