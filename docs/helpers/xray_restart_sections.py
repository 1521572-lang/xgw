"""Compare applied Xray sections to a read-only projection of the current settings."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from xgw import config, cores, engine, fetch, managed
from xgw.apply import singbox_process
from xgw.apply.applier import Applier, ApplyOutcome, ApplySource
from xgw.apply.singbox_generation import rotation_projection
from xgw.freepool import traffic
from xgw.generator import builder
from xgw.generator.diff import diff_configs
from xgw.model import ServerNode
from xgw.net.capture import CAPTURE_TAGS, capture_inbounds
from xgw.paths import Paths
from xgw.watch import checks, target
from xgw.xraycore import metrics
from xgw.xraycore.service import SystemdXrayService, XrayServiceError

BASE_OUTBOUND_TAGS = {"direct", "direct-noise", "block", "dns-out"}
PROBE_FIELDS = ("destination", "connectivity", "interval", "sampling", "timeout", "httpMethod")
METRICS_RULE = {"type": "field", "inboundTag": [metrics.INBOUND_TAG], "outboundTag": metrics.TAG}
CAPTURE_FIELDS = ("protocol", "listen", "port", "settings", "streamSettings", "sniffing")
SNIFFING_FIELDS = ("enabled", "destOverride", "routeOnly", "domainsExcluded", "metadataOnly")
DNS_FIELDS = ("servers", "queryStrategy")
DNS_SERVER_FIELDS = ("address", "port", "tag", "domains", "skipFallback")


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


def _changed_fields(old: dict, new: dict, allowed: tuple[str, ...]) -> list[str]:
    changed = [key for key in old.keys() | new.keys()
               if key not in old or key not in new or old[key] != new[key]]
    fields = [key for key in allowed if key in changed]
    return [*fields, "other"] if len(fields) != len(changed) else fields


def _stage_capture_sniffing(staged: dict, projected: dict) -> dict:
    """Stage only sniffing on matching capture listeners and expose fixed field names."""
    old_capture = capture_inbounds(staged)
    desired_capture = capture_inbounds(projected)
    old_rows, new_rows = ([json.loads(row) for row in rows] for rows in
                          (old_capture, desired_capture))
    old = {row["tag"]: row for row in old_rows if row.get("tag") in CAPTURE_TAGS}
    new = {row["tag"]: row for row in new_rows if row.get("tag") in CAPTURE_TAGS}
    unmanaged = len(old_rows) != len(old) or len(new_rows) != len(new)
    added = [tag for tag in CAPTURE_TAGS if tag in new and tag not in old]
    removed = [tag for tag in CAPTURE_TAGS if tag in old and tag not in new]
    changed = {
        tag: _changed_fields(old[tag], new[tag], CAPTURE_FIELDS)
        for tag in CAPTURE_TAGS if tag in old and tag in new and old[tag] != new[tag]
    }
    sniffing_fields = {}
    for tag in changed:
        before, after = old[tag].get("sniffing", {}), new[tag].get("sniffing", {})
        if isinstance(before, dict) and isinstance(after, dict) and before != after:
            sniffing_fields[tag] = _changed_fields(before, after, SNIFFING_FIELDS)
    sniffing_only = (not unmanaged and not added and not removed and bool(changed)
                     and all(fields == ["sniffing"] and isinstance(new[tag].get("sniffing"), dict)
                             for tag, fields in changed.items()))
    if sniffing_only:
        for row in staged["inbounds"]:
            tag = row.get("tag")
            if tag in changed:
                row["sniffing"] = deepcopy(new[tag]["sniffing"])
    return {
        "state": ("sniffing_staged" if sniffing_only else
                  "aligned" if old_capture == desired_capture else "blocked"),
        "added": added, "removed": removed, "changed": changed,
        "sniffing_fields": sniffing_fields, "unmanaged_or_duplicate": unmanaged,
    }


def _reconciliation(applied: dict, projected: dict, metrics_path: Path,
                    *, include_capture_sniffing: bool) -> tuple[dict, dict]:
    staged = staged_config(applied, projected, metrics_path)
    capture = _stage_capture_sniffing(staged, projected) if include_capture_sniffing else None
    remaining = diff_configs(_fixed(staged), _fixed(projected)).restart_reasons
    before_transport = metrics.applied_endpoint(applied, metrics_path)
    result = {
        "state": "blocked" if remaining else "unchanged" if staged == applied else "staged",
        "metrics_before": "unix" if before_transport == metrics_path else "tcp",
        "metrics_after": "unix",
        "capture_change_required": capture_inbounds(staged) != capture_inbounds(projected),
        "restart_reasons": diff_configs(applied, staged).restart_reasons,
        "remaining_restart_reasons": remaining,
    }
    if capture is not None:
        result["capture"] = capture
    return staged, result


def reconcile(applied: dict, projected: dict, metrics_path: Path,
              *, include_capture_sniffing: bool = False) -> dict:
    _, result = _reconciliation(applied, projected, metrics_path,
                                include_capture_sniffing=include_capture_sniffing)
    return result


def _projection_paths(paths: Paths) -> tuple[Path, ...]:
    return (paths.config_file, managed.path_for(paths.config_file), paths.xray_config_file,
            target._fallback_file(paths))


def dns_input_status(paths: Paths) -> dict:
    """Check only file metadata and read access. Never open or return configuration data."""
    labels = ("settings", "panel", "xray", "probe_fallback")
    states = {}
    for label, path in zip(labels, _projection_paths(paths), strict=True):
        try:
            info = path.stat()
        except FileNotFoundError:
            states[label] = "missing"
        except PermissionError:
            states[label] = "denied"
        except OSError:
            states[label] = "unknown"
        else:
            if not stat.S_ISREG(info.st_mode):
                states[label] = "not_regular"
            elif os.access(path, os.R_OK):
                states[label] = "readable"
            else:
                states[label] = "denied"
    # A missing panel or fallback is supported by config.load and observatory_url.
    # Access is advisory. The actual projection must still revalidate all inputs.
    eligible = all(state == "readable" or (
        state == "missing" and label in ("panel", "probe_fallback")
    ) for label, state in states.items())
    return {"inputs": states, "eligible": eligible}


def _projection_inputs(paths: Paths) -> tuple[bytes, dict, dict, config.Config]:
    inputs = _projection_paths(paths)
    before = tuple(_stamp(path) for path in inputs)
    try:
        original = paths.xray_config_file.read_bytes()
        applied = json.loads(original)
    except (OSError, ValueError, RecursionError):
        raise ProjectionError("XRAY_CONFIG_UNREADABLE") from None
    if not isinstance(applied, dict) or not applied:
        raise ProjectionError("XRAY_CONFIG_UNREADABLE")
    cfg, _warnings = config.load(paths.config_file)
    projected = _project(paths, cfg)
    if before != tuple(_stamp(path) for path in inputs):
        raise ProjectionError("INPUTS_CHANGED")
    return original, applied, projected, cfg


def _dns_server_changes(old: list, new: list) -> dict:
    """Compare ordered resolver lists without exposing addresses, domains or unknown keys."""
    result = {"before_count": len(old), "after_count": len(new), "fields": []}
    if old == new:
        return result | {"change": "unchanged"}
    if len(old) != len(new):
        return result | {"change": "count"}
    # Keep duplicate entries significant. Canonical keys are local to the comparison.
    before = Counter(json.dumps(row, sort_keys=True) for row in old)
    after = Counter(json.dumps(row, sort_keys=True) for row in new)
    if before == after:
        return result | {"change": "order"}
    changed = set()
    for left, right in zip(old, new, strict=True):
        if left == right:
            continue
        if type(left) is not type(right):
            changed.add("format")
        elif isinstance(left, dict):
            changed.update(_changed_fields(left, right, DNS_SERVER_FIELDS))
        else:
            changed.add("address")
    return result | {"change": "content", "fields": sorted(changed)}


def dns_projection(paths: Paths) -> dict:
    """Explain the current static DNS difference, without preparing or applying a generation."""
    try:
        _, applied, projected, _cfg = _projection_inputs(paths)
    except config.ConfigError as exc:
        # A path, subscription or validation detail must never reach stderr.
        if isinstance(exc.__cause__, PermissionError):
            raise ProjectionError("XRAY_SETTINGS_UNREADABLE") from None
        raise ProjectionError("XRAY_SETTINGS_LOAD_FAILED") from None
    except builder.BuildError:
        raise ProjectionError("XRAY_DNS_BUILD_FAILED") from None
    except PermissionError:
        raise ProjectionError("XRAY_INPUT_ACCESS_DENIED") from None
    old, new = applied.get("dns"), projected.get("dns")
    for dns in (old, new):
        if (not isinstance(dns, dict) or not isinstance(dns.get("servers"), list)
                or any(not isinstance(server, (dict, str)) for server in dns["servers"])):
            raise ProjectionError("XRAY_DNS_UNREADABLE")
    # Use the same restart decision as sing-box preparation. The synthetic projection
    # has no subscription IPs, so hosts differences are only evidence of deferral.
    diff = diff_configs({"dns": old}, {"dns": new})
    fields = _changed_fields({k: v for k, v in old.items() if k != "hosts"},
                             {k: v for k, v in new.items() if k != "hosts"}, DNS_FIELDS)
    return {
        "restart_required": bool(diff.restart_reasons),
        "hosts_deferred": bool(diff.deferred),
        "fields": fields,
        "servers": _dns_server_changes(old["servers"], new["servers"]),
        "encrypted_servers": {
            "applied": builder.encrypted_dns_servers(applied),
            "projected": builder.encrypted_dns_servers(projected),
        },
    }


def compare(paths: Paths, *, include_reconcile: bool = False,
            include_capture_sniffing: bool = False) -> dict:
    _, applied, projected, _cfg = _projection_inputs(paths)
    result = {
        "restart_reasons": diff_configs(_fixed(applied), _fixed(projected)).restart_reasons,
        "observatory_fields": _probe_fields(applied, projected),
    }
    if include_reconcile or include_capture_sniffing:
        result["reconcile"] = reconcile(
            applied, projected, paths.xray_metrics_socket,
            include_capture_sniffing=include_capture_sniffing,
        )
    return result


def rotation_preflight(paths: Paths, *, include_automatic: bool = False) -> dict:
    """Read both configurations and compare plans without preparing a generation."""
    singbox_path = paths.singbox_config_file
    inputs = (*_projection_paths(paths), singbox_path)
    if include_automatic:
        inputs += (engine.inventory_file(paths),)
    before = {path: _stamp(path) for path in inputs}
    singbox = engine.read_json(singbox_path)
    _, applied, projected, cfg = _projection_inputs(paths)
    if before[singbox_path] != _stamp(singbox_path):
        raise ProjectionError("INPUTS_CHANGED")
    if not singbox:
        raise ProjectionError("SINGBOX_CONFIG_UNREADABLE")
    staged, reconcile_plan = _reconciliation(applied, projected, paths.xray_metrics_socket,
                                            include_capture_sniffing=True)
    if reconcile_plan["state"] == "blocked":
        rotation = {"reason": "reconciliation_blocked"}
    else:
        rotation = rotation_projection(cfg, singbox, applied, staged)
    result = {"reconcile": reconcile_plan, "rotation": rotation}
    if include_automatic:
        automatic = rotation
        if rotation["reason"] == "no_active_bridge":
            automatic = rotation_projection(
                cfg, singbox, applied, staged, require_active_bridge=False,
            )
        admission = engine.singbox_admission(
            cfg, paths, applied, singbox, include_unresolved_reasons=True,
        )
        result.update(automatic_rotation=automatic, admission=admission)
    if before != {path: _stamp(path) for path in inputs}:
        raise ProjectionError("INPUTS_CHANGED")
    return result


def _rehearsal_payload(paths: Paths) -> tuple[dict[str, bytes], dict]:
    original, applied, projected, _cfg = _projection_inputs(paths)
    staged, plan = _reconciliation(applied, projected, paths.xray_metrics_socket,
                                   include_capture_sniffing=True)
    if plan["state"] != "staged":
        raise ProjectionError("REHEARSAL_" + plan["state"].upper())
    return {
        "baseline.json": original,
        "candidate.json": (json.dumps(staged, ensure_ascii=False, indent=2) + "\n").encode(),
    }, plan


def _rehearsal_manifest(configs: dict[str, bytes]) -> bytes:
    return "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                   for name, data in configs.items()).encode("ascii")


def export_rehearsal(paths: Paths, output: Path) -> dict:
    """Write the candidate and the byte-exact rollback copy in a new private directory."""
    parent = output.parent.resolve(strict=True)
    owner = parent.stat()
    if owner.st_uid != os.geteuid() or owner.st_mode & 0o077:
        raise ProjectionError("OUTPUT_PARENT_NOT_PRIVATE")
    configs, plan = _rehearsal_payload(paths)
    manifest = _rehearsal_manifest(configs)
    directory = parent / output.name
    try:
        directory.mkdir(mode=0o700)
    except FileExistsError:
        raise ProjectionError("OUTPUT_EXISTS") from None
    try:
        for name, data in (*configs.items(), ("configs.sha256", manifest)):
            fd = os.open(directory / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
    except OSError:
        shutil.rmtree(directory)
        raise
    return plan


def _read_rehearsal(pair: Path, *, manifest_sha256: str | None = None) -> dict[str, bytes]:
    try:
        directory = os.open(pair, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            owner = os.fstat(directory)
            if owner.st_uid != os.geteuid() or stat.S_IMODE(owner.st_mode) != 0o700:
                raise ProjectionError("PAIR_NOT_PRIVATE")
            files = {}
            for name in ("baseline.json", "candidate.json", "configs.sha256"):
                flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                with os.fdopen(os.open(name, flags, dir_fd=directory), "rb") as stream:
                    file = os.fstat(stream.fileno())
                    if (not stat.S_ISREG(file.st_mode) or file.st_uid != owner.st_uid
                            or stat.S_IMODE(file.st_mode) != 0o600 or file.st_nlink != 1):
                        raise ProjectionError("PAIR_NOT_PRIVATE")
                    files[name] = stream.read()
        finally:
            os.close(directory)
    except OSError:
        raise ProjectionError("PAIR_UNREADABLE") from None
    manifest = files.pop("configs.sha256")
    if manifest != _rehearsal_manifest(files):
        raise ProjectionError("PAIR_CHECKSUM_MISMATCH")
    if manifest_sha256 is not None and hashlib.sha256(manifest).hexdigest() != manifest_sha256:
        raise ProjectionError("PAIR_MANIFEST_PIN_MISMATCH")
    return files


def _verified_rehearsal(
    paths: Paths, pair: Path, *, manifest_sha256: str | None = None,
) -> tuple[dict[str, bytes], dict]:
    markers = (paths.api_dirty_file, paths.pending_config_file, singbox_process.state_path(paths))
    stamps = tuple(_stamp(path) for path in markers)
    if stamps[0] is not None:
        raise ProjectionError("XRAY_API_DIRTY")
    if stamps[1] is not None:
        raise ProjectionError("XRAY_RESTART_PENDING")
    try:
        generation = singbox_process.read(paths)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise ProjectionError("GENERATION_STATE_UNREADABLE") from None
    if generation.get("pending") or generation.get("draining"):
        raise ProjectionError("GENERATION_BUSY")

    files = _read_rehearsal(pair, manifest_sha256=manifest_sha256)
    current, plan = _rehearsal_payload(paths)
    if stamps != tuple(_stamp(path) for path in markers):
        raise ProjectionError("INPUTS_CHANGED")
    if current["baseline.json"] != files["baseline.json"]:
        raise ProjectionError("BASELINE_CHANGED")
    if current["candidate.json"] != files["candidate.json"]:
        raise ProjectionError("CANDIDATE_CHANGED")
    return files, plan


def verify_rehearsal(paths: Paths, pair: Path, *, manifest_sha256: str | None = None) -> dict:
    """Verify a prepared pair against current inputs without applying either file."""
    _, plan = _verified_rehearsal(paths, pair, manifest_sha256=manifest_sha256)
    return {"state": "verified", "reconcile": plan}


def validate_rehearsal(pair: Path, manifest_sha256: str, xray: Path, assets: Path) -> dict:
    """Run the pinned Xray config test on snapshots of both private files."""
    configs = _read_rehearsal(pair, manifest_sha256=manifest_sha256)
    xray = xray.resolve(strict=True)
    assets = assets.resolve(strict=True)
    if not xray.is_file() or not assets.is_dir():
        raise ProjectionError("XRAY_REHEARSAL_RUNTIME_UNAVAILABLE")
    results = {}
    with TemporaryDirectory(prefix="xgw-xray-rehearsal-") as work:
        for name, data in configs.items():
            path = Path(work) / name
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
            try:
                verdict = subprocess.run(
                    [str(xray), "run", "-test", "-c", str(path)], cwd=work, timeout=60,
                    env={**os.environ, "XRAY_LOCATION_ASSET": str(assets)},
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                results[path.stem] = "accepted" if verdict.returncode == 0 else "rejected"
            except subprocess.TimeoutExpired:
                results[path.stem] = "timeout"
            except OSError:
                results[path.stem] = "unavailable"
    if configs != _read_rehearsal(pair):
        raise ProjectionError("PAIR_CHANGED_DURING_VALIDATION")
    return {"state": "verified" if set(results.values()) == {"accepted"} else "failed",
            "configs": results}


def verify_window_result(
    paths: Paths, pair: Path, *, expected_state: str | None = None, require_metrics: bool = False,
    manifest_sha256: str | None = None,
) -> dict:
    """Identify which verified configuration is on disk at the end of the window."""
    watch = (paths.xray_config_file, paths.api_dirty_file, paths.pending_config_file)
    before = tuple(_stamp(path) for path in watch)
    if before[1] is not None:
        raise ProjectionError("XRAY_API_DIRTY")
    if before[2] is not None:
        raise ProjectionError("XRAY_RESTART_PENDING")
    files = _read_rehearsal(pair, manifest_sha256=manifest_sha256)
    applied = paths.xray_config_file.read_bytes()
    if before != tuple(_stamp(path) for path in watch):
        raise ProjectionError("INPUTS_CHANGED")
    if applied == files["baseline.json"]:
        state = "baseline"
    elif applied == files["candidate.json"]:
        state = "candidate"
    else:
        raise ProjectionError("WINDOW_RESULT_CONFIG_MISMATCH")
    if expected_state is not None and state != expected_state:
        raise ProjectionError("WINDOW_RESULT_UNEXPECTED_STATE")
    endpoint = metrics.applied_endpoint(json.loads(applied), paths.xray_metrics_socket)
    result = {"state": state, "metrics_transport": "unix" if isinstance(endpoint, Path) else "tcp"}
    if require_metrics:
        try:
            snapshot = metrics.fetch_metrics(endpoint, timeout=5.0)
        except (fetch.FetchError, OSError, RuntimeError, ValueError):
            snapshot = None
        if before != tuple(_stamp(path) for path in watch):
            raise ProjectionError("INPUTS_CHANGED")
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get("stats"), dict):
            raise ProjectionError("WINDOW_METRICS_UNCONFIRMED")
        result["metrics"] = "confirmed"
    return result


def apply_rehearsal(
    applier: Applier, pair: Path, *, path_ready: Callable[[], bool],
    manifest_sha256: str | None = None,
) -> ApplyOutcome:
    """Apply a verified pair under the XGW lock and restore it if traffic fails."""
    source = ApplySource.RECONCILE_WINDOW

    def traffic_confirmed() -> bool:
        try:
            return path_ready() is True
        except Exception as exc:
            applier.log.warning(
                "проверка трафика в окне Xray завершилась ошибкой: %s", type(exc).__name__,
            )
            return False

    with applier._lock():
        files, _ = _verified_rehearsal(applier.paths, pair, manifest_sha256=manifest_sha256)
        candidate = json.loads(files["candidate.json"])
        if applier.validator(candidate)[0] is not True:
            return ApplyOutcome("rejected", detail="CANDIDATE_KERNEL_REJECTED")
        if not traffic_confirmed():
            return ApplyOutcome("rejected", detail="BASELINE_TRAFFIC_UNCONFIRMED")
        confirmed, _ = _verified_rehearsal(applier.paths, pair, manifest_sha256=manifest_sha256)
        if confirmed != files:
            raise ProjectionError("INPUTS_CHANGED")
        outcome = applier._apply_locked(candidate, restart_now=True, source=source)
        if outcome.mode in ("api", "restart") and not traffic_confirmed():
            outcome = applier._rollback(reason="CANDIDATE_TRAFFIC_UNCONFIRMED", source=source)
        if outcome.mode == "rollback" and not traffic_confirmed():
            return ApplyOutcome("failed", detail="ROLLBACK_TRAFFIC_UNCONFIRMED")
        return outcome


def window_https(paths: Paths, cfg: config.Config) -> bool:
    """Prove a nonempty HTTPS 200 through the applied Xray HTTP listener."""
    url = cfg.probe.trace_url
    address = urlsplit(url)
    if address.scheme != "https" or not address.hostname or address.username is not None:
        raise ProjectionError("XRAY_HTTPS_PROBE_URL_INVALID")
    applied = engine.read_json(paths.xray_config_file) or {}
    listeners = [row for row in applied.get("inbounds", []) if row.get("tag") == "http-in"]
    expected = {"protocol": "http", "listen": "127.0.0.1", "port": cfg.xray.http_port}
    if len(listeners) != 1 or any(listeners[0].get(key) != value
                                   for key, value in expected.items()):
        raise ProjectionError("XRAY_HTTP_INBOUND_UNAVAILABLE")
    proof = checks.http_get_via_proxy(
        "127.0.0.1", cfg.xray.http_port, url, timeout=5.0, max_total=12.0,
        min_body=1, max_bytes=4096, user_agent=cfg.probe.user_agent,
    )
    return proof.ok and proof.status == 200 and proof.downloaded > 0


def apply_window(
    paths: Paths, pair: Path, *, confirmed: bool, manifest_sha256: str | None = None,
) -> ApplyOutcome:
    """Run the verified transaction for the installed Xray during an approved window."""
    if not confirmed:
        raise ProjectionError("WINDOW_CONFIRMATION_REQUIRED")
    if paths.root != Path("/") or os.geteuid() != 0:
        raise ProjectionError("WINDOW_REQUIRES_ROOT_ON_GATEWAY")
    daemon = SystemdXrayService("xgw.service")
    service = SystemdXrayService()
    binary = paths.xray_bin

    def daemon_paused() -> bool:
        return daemon._systemctl("show", "-p", "ActiveState", "--value") == "inactive"

    def installed_xray_running() -> bool:
        runtime = service.measurement_runtime()
        return bool(runtime and runtime.executable and runtime.executable.samefile(binary))

    if not daemon_paused():
        raise ProjectionError("XGW_DAEMON_ACTIVE")
    if "xray" in cores.pending_updates(paths):
        raise ProjectionError("XRAY_CORE_UPDATE_PENDING")
    if not installed_xray_running():
        raise ProjectionError("XRAY_RUNTIME_UNCONFIRMED")
    cfg, _warnings = config.load(paths.config_file)
    applier = Applier(cfg, paths, engine.make_api(paths, binary), service, xray_bin=binary)

    def path_ready() -> bool:
        return (daemon_paused() and "xray" not in cores.pending_updates(paths)
                and installed_xray_running() and window_https(paths, cfg))

    return apply_rehearsal(applier, pair, path_ready=path_ready, manifest_sha256=manifest_sha256)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/"))
    parser.add_argument("--reconcile", action="store_true", help="Report a staged static plan")
    parser.add_argument("--capture-sniffing", action="store_true",
                        help="Include sniffing-only reconciliation for identical capture listeners")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--export-rehearsal", type=Path,
                        help="Write both Xray configs to a new directory under a private parent")
    action.add_argument("--verify-rehearsal", type=Path,
                        help="Verify a private rehearsal pair against fresh inputs")
    action.add_argument("--validate-rehearsal", type=Path,
                        help="Test both private Xray configs in a disposable guest")
    parser.add_argument("--pair-sha256", help="SHA-256 of configs.sha256 recorded at export")
    parser.add_argument("--xray-bin", type=Path, help="Verified Xray executable for validation")
    parser.add_argument("--xray-assets", type=Path, help="Verified Xray assets for validation")
    action.add_argument("--verify-window-result", type=Path,
                        help="Identify the installed file against a private rehearsal pair")
    action.add_argument("--rotation-preflight", action="store_true",
                        help="Compare plans against the same applied sing-box configuration")
    action.add_argument("--dns-projection", action="store_true",
                        help="Report only safe DNS field names, counts and restart requirements")
    action.add_argument("--dns-input-status", action="store_true",
                        help="Check access to projection inputs without opening their contents")
    action.add_argument("--automatic-rotation-preflight", action="store_true",
                        help="Also compare the daemon plan and count cached bridge candidates")
    action.add_argument("--probe-window", action="store_true",
                        help="Check HTTPS through the applied Xray HTTP listener")
    action.add_argument("--apply-window", type=Path,
                        help="Apply a private rehearsal pair in a confirmed maintenance window")
    parser.add_argument("--confirm-window", action="store_true",
                        help="Confirm explicit owner approval for the maintenance window")
    parser.add_argument("--expect-window-state", choices=("baseline", "candidate"),
                        help="Require a particular result from --verify-window-result")
    parser.add_argument("--verify-window-metrics", action="store_true",
                        help="Require a live metrics response with --verify-window-result")
    args = parser.parse_args()
    if (args.dns_projection or args.dns_input_status) and (args.reconcile or args.capture_sniffing):
        parser.error("DNS diagnostics are separate read-only actions")
    if args.validate_rehearsal is not None:
        if any(value is None for value in (args.pair_sha256, args.xray_bin, args.xray_assets)):
            parser.error("Pass --pair-sha256, --xray-bin and --xray-assets with --validate-rehearsal")
    elif args.xray_bin is not None or args.xray_assets is not None:
        parser.error("binary options require --validate-rehearsal")
    if args.pair_sha256 is not None:
        if not re.fullmatch(r"[a-f0-9]{64}", args.pair_sha256):
            parser.error("--pair-sha256 requires a full lowercase SHA-256")
        if all(action is None for action in (args.validate_rehearsal, args.verify_rehearsal,
                                             args.verify_window_result, args.apply_window)):
            parser.error("--pair-sha256 requires a pair verification, validation or application")
    if args.verify_window_result is None and (
        args.expect_window_state or args.verify_window_metrics
    ):
        parser.error(
            "--expect-window-state and --verify-window-metrics require --verify-window-result"
        )
    exit_code = 0
    try:
        paths = Paths(root=args.root.resolve())
        if args.apply_window is not None:
            outcome = apply_window(paths, args.apply_window, confirmed=args.confirm_window,
                                   manifest_sha256=args.pair_sha256)
            safe_reasons = {
                "BASELINE_TRAFFIC_UNCONFIRMED", "CANDIDATE_KERNEL_REJECTED",
                "CANDIDATE_TRAFFIC_UNCONFIRMED", "ROLLBACK_TRAFFIC_UNCONFIRMED",
            }
            result = {"state": outcome.mode,
                      "reason": outcome.detail if outcome.detail in safe_reasons else None}
            exit_code = 0 if outcome.mode == "restart" else 3
        elif args.probe_window:
            cfg, _warnings = config.load(paths.config_file)
            ready = window_https(paths, cfg)
            result = {"https": "confirmed" if ready else "unconfirmed"}
            exit_code = 0 if ready else 3
        elif args.dns_input_status:
            result = dns_input_status(paths)
        elif args.dns_projection:
            result = dns_projection(paths)
        elif args.rotation_preflight or args.automatic_rotation_preflight:
            result = rotation_preflight(paths, include_automatic=args.automatic_rotation_preflight)
        elif args.verify_rehearsal is not None:
            result = verify_rehearsal(
                paths, args.verify_rehearsal, manifest_sha256=args.pair_sha256,
            )
        elif args.validate_rehearsal is not None:
            result = validate_rehearsal(
                args.validate_rehearsal, args.pair_sha256, args.xray_bin, args.xray_assets,
            )
            exit_code = 0 if result["state"] == "verified" else 3
        elif args.verify_window_result is not None:
            result = verify_window_result(
                paths, args.verify_window_result, expected_state=args.expect_window_state,
                require_metrics=args.verify_window_metrics,
                manifest_sha256=args.pair_sha256,
            )
        elif args.export_rehearsal is None:
            result = compare(paths, include_reconcile=args.reconcile,
                             include_capture_sniffing=args.capture_sniffing)
        else:
            result = export_rehearsal(paths, args.export_rehearsal)
    except ProjectionError as error:
        print(str(error), file=sys.stderr)
        return 2
    except XrayServiceError:
        print("XRAY_WINDOW_SERVICE_UNAVAILABLE", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError,
            config.ConfigError, builder.BuildError):
        print("XRAY_PROJECTION_UNAVAILABLE", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
