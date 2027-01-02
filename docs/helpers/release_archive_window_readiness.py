"""Compare an accepted release archive, installed files, and the latest gateway snapshot."""

import argparse
import json
import os
import re
import shlex
import stat
import subprocess
import sys
import tarfile
import time
from collections import defaultdict
from collections.abc import Set
from configparser import ConfigParser, Error as ConfigError
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from xgw.install import LAUNCHER, UNIT_FILES
from xgw.paths import Paths

from . import install_code_readiness as files
from . import install_code_runtime as runtime
from .release_archive_gui import prepare_archive

SYSTEMD_FRAGMENTS = {
    "xgw.service": "xgw.service",
    "xgw-net.service": "xgw-net.service",
    "xgw-core.service": "xgw-core.service",
    "xgw-core-recover@xray.service": "xgw-core-recover@.service",
    "xgw-core-recover@sing-box.service": "xgw-core-recover@.service",
}
SYSTEMD_PROPERTIES = ("LoadState", "FragmentPath", "DropInPaths", "NeedDaemonReload")
DAEMON_PROPERTIES = ("LoadState", "ActiveState", "InvocationID", "MainPID")
SYSTEMD_BLOCKERS = {
    "unconfirmed": "SYSTEMD_UNIT_STATE_UNCONFIRMED",
    "fragment_mismatch": "SYSTEMD_UNIT_FRAGMENT_MISMATCH",
    "drop_ins": "SYSTEMD_UNIT_OVERRIDES_PRESENT",
    "reload_pending": "SYSTEMD_RELOAD_PENDING",
}
UNIT_SECTIONS = frozenset({"Unit", "Service", "Socket", "Install"})
ENTRYPOINT_BLOCKERS = {
    "launcher": "XGW_LAUNCHER_NOT_CONFIRMED",
    "desktop_file": "XGW_DESKTOP_ENTRY_NOT_CONFIRMED",
}
HEALTH_POLL_S = 10
HEALTH_WINDOW_S = 300
HEALTH_TIMEOUT_S = 1800
MOBILE_STATUS_SHA256 = "9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b"

SUBSCRIPTION_PICKER_SHA256 = "d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee"
SUBSCRIPTION_PICKER_R5_SHA256 = "d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634"
SUBSCRIPTION_PICKER_R6_SHA256 = "4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48"
SIDEBAR = files.PACKAGE / "_desktop/vpn_ui/xgw/sidebar.py"
PANEL = files.PACKAGE / "watch/panel.py"
STATUS = files.PACKAGE / "watch/status.py"
R5_SIDEBARS = (
    "0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603",
    "a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd",
)
SUBSCRIPTION_PICKER_CHANGES = frozenset({
    files.PACKAGE / "gui/listing.py",
    files.PACKAGE / "gui/pages.py",
    STATUS,
    files.PACKAGE / "_desktop/vpn_ui/xgw/backend.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/catalog.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/overview.py",
    SIDEBAR,
})
R6_CHANGES = SUBSCRIPTION_PICKER_CHANGES | {PANEL}
A31_ARCHIVE_NAME = "xgw-0.2.0-linux-x86_64-zapret2.tar.gz"
A31_ARCHIVE_SHA256 = "1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710"
A31_SIDECAR_SHA256 = "55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb"
A31_DEFERRED_HOSTS_SHA256 = "a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa"
A31_DEFERRED_HOSTS_SIDECAR_SHA256 = "8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985"
A31_DEFERRED_HOSTS_APPLIER_SHA256 = "ae8c11948f48e669772b24c9411318cacfaea36d401b90a8a39013466076c1e0"
A31_APPLIER = files.PACKAGE / "apply/applier.py"
A31_CHANGES = frozenset({
    Path("opt/xgw/packaging/README.md"),
    Path("opt/xgw/packaging/verify_release.py"),
    files.PACKAGE / "actions.py",
    A31_APPLIER,
    files.PACKAGE / "apply/singbox_generation.py",
    files.PACKAGE / "apply/singbox_process.py",
    files.PACKAGE / "cli.py",
    files.PACKAGE / "config.py",
    files.PACKAGE / "cores.py",
    files.PACKAGE / "cost.py",
    files.PACKAGE / "daemon.py",
    files.PACKAGE / "desync/cache.py",
    files.PACKAGE / "desync/client.py",
    files.PACKAGE / "desync/experiment.py",
    files.PACKAGE / "desync/flowseal.py",
    files.PACKAGE / "desync/monitor_recovery.py",
    files.PACKAGE / "desync/schema.py",
    files.PACKAGE / "desync/vpn_control.py",
    files.PACKAGE / "desync/worker.py",
    files.PACKAGE / "diag.py",
    files.PACKAGE / "engine.py",
    files.PACKAGE / "freepool/pool.py",
    files.PACKAGE / "freepool/probe.py",
    files.PACKAGE / "freepool/stats.py",
    files.PACKAGE / "freepool/store.py",
    files.PACKAGE / "freepool/traffic.py",
    files.PACKAGE / "generator/builder.py",
    files.PACKAGE / "generator/diff.py",
    files.PACKAGE / "generator/phone.py",
    files.PACKAGE / "generator/profiles.py",
    files.PACKAGE / "gui/app.py",
    files.PACKAGE / "gui/listing.py",
    files.PACKAGE / "gui/model.py",
    files.PACKAGE / "gui/operations.py",
    files.PACKAGE / "gui/pages.py",
    files.PACKAGE / "gui/theme.py",
    files.PACKAGE / "gui/traffic.py",
    files.PACKAGE / "gui/window.py",
    files.PACKAGE / "gui/zapret2.py",
    files.PACKAGE / "install.py",
    files.PACKAGE / "logs.py",
    files.PACKAGE / "managed.py",
    files.PACKAGE / "net/lan.py",
    files.PACKAGE / "nfqws2.py",
    files.PACKAGE / "parsers/common.py",
    files.PACKAGE / "parsers/convert.py",
    files.PACKAGE / "parsers/sbjson.py",
    files.PACKAGE / "parsers/xray_json.py",
    files.PACKAGE / "paths.py",
    files.PACKAGE / "store.py",
    files.PACKAGE / "uninstall.py",
    files.PACKAGE / "watch/panel.py",
    files.PACKAGE / "watch/panel_status_runtime.py",
    files.PACKAGE / "watch/shadow.py",
    files.PACKAGE / "watch/standalone.py",
    files.PACKAGE / "watch/status.py",
    files.PACKAGE / "watch/status_page.py",
    files.PACKAGE / "watch/status_snapshot.py",
    files.PACKAGE / "watch/zapret2_control.py",
    files.PACKAGE / "watch/zapret2_management.py",
    files.PACKAGE / "xraycore/binary.py",
    files.PACKAGE / "xraycore/service.py",
    files.PACKAGE / "zapret2.py",
    files.PACKAGE / "_desktop/vpn_ui/main_xgw.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/backend.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/catalog.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/overview.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/panels.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/sidebar.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/tools_window.py",
    files.PACKAGE / "_desktop/vpn_ui/xgw/window.py",
})
R6_PANELS = (
    "957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956",
    "2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d",
)
R6_STATUS = (
    "3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68",
    "85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb",
)


class DaemonIdentity(NamedTuple):
    invocation: str
    pid: int
    started: float


def _unit_properties(unit: str, properties: tuple[str, ...]) -> dict[str, str]:
    output = subprocess.check_output(
        ["systemctl", "--system", "--no-pager", "show", "--all",
         "--property=" + ",".join(properties), "--", unit],
        text=True, timeout=5, stderr=subprocess.PIPE,
    )
    return dict(line.split("=", 1) for line in output.splitlines())


def systemd_registration() -> dict:
    issues: dict[str, list[str]] = {key: [] for key in SYSTEMD_BLOCKERS}
    for unit, fragment in SYSTEMD_FRAGMENTS.items():
        try:
            values = _unit_properties(unit, SYSTEMD_PROPERTIES)
        except (OSError, ValueError, subprocess.SubprocessError):
            issues["unconfirmed"].append(unit)
            continue
        if (values.keys() != set(SYSTEMD_PROPERTIES) or values["LoadState"] != "loaded"
                or values["NeedDaemonReload"] not in ("no", "yes")):
            issues["unconfirmed"].append(unit)
            continue
        if values["FragmentPath"] != str(Path("/") / files.SYSTEMD / fragment):
            issues["fragment_mismatch"].append(unit)
        if values["DropInPaths"]:
            issues["drop_ins"].append(unit)
        if values["NeedDaemonReload"] == "yes":
            issues["reload_pending"].append(unit)
    affected = {unit for names in issues.values() for unit in names}
    return {"checked": len(SYSTEMD_FRAGMENTS), "confirmed": len(SYSTEMD_FRAGMENTS) - len(affected),
            **issues}


def _registration_delta(first: dict, second: dict) -> dict:
    """Compare issue membership, not just totals, without exposing local paths."""
    changed = set()
    for key in SYSTEMD_BLOCKERS:
        changed.update(set(first[key]) ^ set(second[key]))
    if first["unconfirmed"] or second["unconfirmed"]:
        state = "UNCONFIRMED"
    else:
        state = "CHANGED" if changed else "STABLE"
    return {
        "state": state,
        "changed_units": sorted(changed),
        "pending_before": len(first["reload_pending"]),
        "pending_after": len(second["reload_pending"]),
        "second": second,
    }


def daemon_identity() -> DaemonIdentity | None:
    try:
        values = _unit_properties("xgw.service", DAEMON_PROPERTIES)
        if (values.keys() != set(DAEMON_PROPERTIES)
                or (values["LoadState"], values["ActiveState"]) != ("loaded", "active")):
            return None
        invocation = values["InvocationID"]
        pid = int(values["MainPID"])
        if not re.fullmatch(r"[a-f0-9]{32}", invocation) or invocation == "0" * 32 or pid <= 0:
            return None
        # Read the raw realtime timestamp in microseconds so a restart within the same
        # second cannot make the previous process's snapshot look current.
        started = subprocess.check_output(
            ["busctl", "--system", "--no-pager", "get-property", "org.freedesktop.systemd1",
             "/org/freedesktop/systemd1/unit/xgw_2eservice", "org.freedesktop.systemd1.Service",
             "ExecMainStartTimestamp"],
            text=True, timeout=5, stderr=subprocess.PIPE,
        )
        stamp = re.fullmatch(r"t ([0-9]+)", started.strip())
        since = int(stamp[1]) if stamp else 0
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if not 0 < since < 2**64 - 1:
        return None
    return DaemonIdentity(invocation, pid, since / 1_000_000)


def _unit_assignments(path: Path) -> list[tuple[str, str]]:
    if not path.is_file() or path.resolve() != path:
        raise ValueError("expected a regular unit fragment")
    assignments = []
    section = pending = ""
    for physical in path.read_text(encoding="utf-8").split("\n"):
        line = physical.strip()
        if not line or line.startswith(("#", ";")):
            continue
        line = pending + line
        pending = ""
        if line.endswith("\\"):
            pending = line[:-1] + " "
        elif line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            if section not in UNIT_SECTIONS:
                raise ValueError("unknown unit section")
        else:
            key, eq, value = line.partition("=")
            key = key.strip()
            if not section or not eq or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,63}", key):
                raise ValueError("unrecognized unit assignment")
            assignments.append((f"{section}.{key}", value.strip()))
    if pending or not section:
        raise ValueError("incomplete unit fragment")
    return assignments


def _assignment_delta(installed: list[tuple[str, str]], reference: list[tuple[str, str]]) -> dict:
    groups: tuple[dict[str, list[str]], dict[str, list[str]]] = (defaultdict(list), defaultdict(list))
    for assignments, values in zip((installed, reference), groups, strict=True):
        for key, value in assignments:
            values[key].append(value)
    actual, expected = groups
    added = sorted(actual.keys() - expected.keys())
    removed = sorted(expected.keys() - actual.keys())
    changed = sorted(key for key in actual.keys() & expected.keys() if actual[key] != expected[key])
    return {
        "added_locally": added,
        "missing_locally": removed,
        "changed_values": changed,
        "reordered_only": not (added or removed or changed) and installed != reference,
    }


def unit_directive_changes(baseline: Path, source: Path, root: Path, names: list[str]) -> dict:
    registered, old, release = root.resolve() / files.SYSTEMD, baseline.resolve(), source.resolve()
    result = {}
    for name in names:
        try:
            installed = _unit_assignments(registered / name)
        except (OSError, ValueError):
            result[name] = {"state": "unclassified"}
            continue
        comparisons = {}
        for label, checkout in (("baseline", old), ("release", release)):
            try:
                reference = _unit_assignments(checkout / "packaging" / name)
            except (OSError, ValueError):
                comparisons[label] = None
            else:
                comparisons[label] = _assignment_delta(installed, reference)
        result[name] = {"state": "observed", **comparisons}
    return result


def _entrypoint_bytes(path: Path) -> tuple[str, bytes]:
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or path.resolve() != path or info.st_size > 16_384:
            return "UNCONFIRMED", b""
        with path.open("rb") as stream:
            body = stream.read(16_385)
    except FileNotFoundError:
        return "MISSING", b""
    except (OSError, RuntimeError):
        return "UNCONFIRMED", b""
    if len(body) > 16_384:
        return "UNCONFIRMED", b""
    return "READ", body


def _desktop_file_status(status: str, contents: bytes, command: str) -> tuple[str, str | None]:
    if status != "READ":
        return status, None
    parser = ConfigParser(interpolation=None)
    parser.optionxform = str
    try:
        parser.read_string(contents.decode("utf-8"))
        entry = parser["Desktop Entry"]
        commands = (entry["Exec"], parser["Desktop Action browser"]["Exec"],
                    parser["Desktop Action login"]["Exec"])
        if parser.defaults() or any("\n" in command for command in commands):
            raise ValueError("invalid desktop entry")
        window, browser, login = map(shlex.split, commands)
        url = (re.fullmatch(r"http://127\.0\.0\.1:([0-9]{1,5})/", window[3])
               if len(window) == 4 else None)
        matches = (
            entry.get("Type") == "Application"
            and {"browser", "login"} <= set(entry.get("Actions", "").split(";"))
            and not entry.getboolean("Hidden", fallback=False)
            and not entry.getboolean("NoDisplay", fallback=False)
            and not entry.getboolean("DBusActivatable", fallback=False)
            and entry.get("TryExec", command) == command
            and len(window) == len(browser) == 4
            and window[:3] == [command, "tray", "--window"]
            and browser[:3] == [command, "tray", "--open"]
            and url is not None and 0 < int(url[1]) <= 65_535 and window[3] == browser[3]
            and login == [command, "panel", "--login"]
        )
    except (ConfigError, KeyError, ValueError):
        return "UNCONFIRMED", None
    return ("MATCH", window[3]) if matches else ("DIFFERENT", None)


def desktop_entrypoints(root: Path) -> dict[str, str]:
    paths = Paths(root.resolve())
    launcher, contents = _entrypoint_bytes(paths.launcher)
    if launcher == "READ":
        expected = LAUNCHER.format(lib=paths.lib_dir.as_posix()).encode()
        if contents != expected:
            launcher = "DIFFERENT"
        else:
            launcher = "MATCH" if os.access(paths.launcher, os.X_OK) else "NOT_EXECUTABLE"
    shortcut, contents = _entrypoint_bytes(paths.desktop_file)
    shortcut, _ = _desktop_file_status(shortcut, contents, paths.launcher.as_posix())
    return {"launcher": launcher, "desktop_file": shortcut}


def session_data_dirs() -> tuple[Path, ...]:
    home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not home.is_absolute():
        home = Path.home() / ".local/share"
    dirs = (Path(value) for value in
            (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"))
    return tuple(path for path in (home, *dirs) if path.is_absolute())


def session_desktop_entrypoint(root: Path, data_dirs: tuple[Path, ...]) -> dict[str, str]:
    """Resolve the XGW desktop ID in session precedence order without launching it."""
    paths = Paths(root.resolve())
    command = paths.launcher.as_posix()
    system_status, contents = _entrypoint_bytes(paths.desktop_file)
    _, system_url = _desktop_file_status(system_status, contents, command)
    for directory in data_dirs:
        applications = paths.root / directory.relative_to("/") / "applications"
        # Both names have the desktop file ID xgw-panel.desktop.
        found = []
        for path in (applications / "xgw-panel.desktop", applications / "xgw/panel.desktop"):
            status, contents = _entrypoint_bytes(path)
            if status != "MISSING":
                found.append((path, status, contents))
        if not found:
            continue
        if len(found) != 1:
            return {"state": "AMBIGUOUS", "source": "unresolved"}
        path, status, contents = found[0]
        state, url = _desktop_file_status(status, contents, command)
        if state == "MATCH" and (system_url is None or url != system_url):
            state = "DIFFERENT"
        return {"state": state, "source": "system" if path == paths.desktop_file else "override"}
    return {"state": "MISSING", "source": "unresolved"}


def _measured_health_reasons(raw: dict, *, allow_checkpoint: bool = False) -> list[str]:
    """Apply the working update criteria to one local snapshot, without probing servers."""
    reasons = []
    # HEALTHY is also valid at startup before the observatory has measured every member.
    # Inspect the original list because the display summary omits malformed rows.
    members = raw.get("members")
    if (not isinstance(members, list) or not members
            or any(not isinstance(member, dict) for member in members)):
        reasons.append("XGW_MEMBERS_UNCONFIRMED")
    else:
        if any(type(member.get("alive")) is not bool for member in members):
            reasons.append("XGW_MEMBERS_UNMEASURED")
        if any(member.get("alive") is False for member in members):
            reasons.append("XGW_MEMBERS_UNAVAILABLE")

    watchdog = raw.get("watchdog")
    if not isinstance(watchdog, dict) or "tick_failed_at" not in watchdog:
        reasons.append("XGW_WATCHDOG_UNCONFIRMED")
    else:
        if watchdog["tick_failed_at"] is not None:
            reasons.append("XGW_WATCHDOG_TICK_FAILED")
        phase = watchdog.get("phase")
        if phase != "complete" and not (allow_checkpoint and phase == "checks"):
            reasons.append("XGW_WATCHDOG_INCOMPLETE")
        # A status rewrite can refresh updated without a new health observation.
        # The daemon records health_observed on the local monotonic clock.
        observed = watchdog.get("health_observed")
        if (runtime.snapshot_time_state(observed, time.monotonic()) != "fresh"
                or observed <= 0):
            reasons.append("XGW_HEALTH_OBSERVATION_NOT_FRESH")
    assembly = raw.get("assembly")
    if not isinstance(assembly, dict) or assembly.get("state") != "idle":
        reasons.append("XGW_ASSEMBLY_IDLE_UNCONFIRMED")
    return reasons


def _read_snapshot(root: Path) -> dict | None:
    try:
        return runtime.read_snapshot(root)
    except runtime.StateError:
        return None


def _member_keys(members: list[dict]) -> set[tuple[str, str]] | None:
    # Keep identifiers local. A fallback tag must never match another node's fingerprint.
    keys = set()
    for member in members:
        field = "fingerprint" if member.get("fingerprint") not in (None, "") else "tag"
        value = member.get(field)
        if not isinstance(value, str) or not value.strip() or (field, value) in keys:
            return None
        keys.add((field, value))
    return keys


def _observe_health(
    root: Path, daemon: DaemonIdentity | None, *, wait_for_idle: bool = False,
    wait_for_members: bool = False,
) -> tuple[dict | None, dict]:
    """Measure one continuous idle interval with a fully observed, unchanged roster."""
    start = time.monotonic()
    first_read = first_observed = last_complete = last_read = None
    last_seen = last_updated = since = keys = None
    completed = repeated = checkpoints = 0
    busy_reads = idle_resets = unmeasured_reads = measurement_resets = 0
    last_interruption = None
    longest_idle = 0.0
    duration = span = 0.0
    reason = None
    while True:
        raw = _read_snapshot(root)
        clock, wall = time.monotonic(), time.time()
        if daemon is None or daemon.started > wall:
            reason = "SYSTEMD_DAEMON_STATE_UNCONFIRMED"
            break
        if raw is None:
            reason = "XGW_SNAPSHOT_UNREADABLE"
            break
        fresh = runtime.snapshot_time_state(raw.get("updated"), wall) == "fresh"
        issues = runtime.snapshot_reasons(raw, fresh=fresh)
        issues.extend(_measured_health_reasons(raw, allow_checkpoint=True))
        assembly = raw.get("assembly")
        busy = (wait_for_idle and isinstance(assembly, dict)
                and assembly.get("state") in ("queued", "building", "ready"))
        if busy:
            issues.remove("XGW_ASSEMBLY_IDLE_UNCONFIRMED")
        # Only an explicit null means that the observatory has yet to measure
        # a member. Missing fields, malformed values and concurrent faults fail.
        unmeasured = (wait_for_members and "XGW_MEMBERS_UNMEASURED" in issues
                      and all("alive" in member and (member["alive"] is None
                              or type(member["alive"]) is bool) for member in raw["members"]))
        if unmeasured:
            issues.remove("XGW_MEMBERS_UNMEASURED")
        if issues:
            reason = issues[0]
            break
        remaining = HEALTH_TIMEOUT_S - (clock - start)
        if remaining < 0:
            reason = "XGW_HEALTH_WINDOW_TIMEOUT"
            break
        updated, observed = raw["updated"], raw["watchdog"]["health_observed"]
        if updated < daemon.started:
            reason = "XGW_SNAPSHOT_PREDATES_DAEMON"
            break
        state = runtime.snapshot_time_state(raw.get("since"), updated, not_before=daemon.started)
        if state != "fresh":
            reason = "XGW_HEALTH_SINCE_UNCONFIRMED"
            break
        if since is not None and since != raw["since"]:
            reason = "XGW_HEALTH_STATE_CHANGED"
            break
        current = _member_keys(raw["members"])
        if current is None:
            reason = "XGW_MEMBER_IDENTITIES_UNCONFIRMED"
            break
        if keys is not None and current != keys:
            reason = "XGW_MEMBERS_CHANGED"
            break
        if last_seen is not None:
            if observed < last_seen or updated < last_updated:
                reason = "XGW_HEALTH_TIME_REGRESSED"
                break
            # CLOCK_MONOTONIC does not include time spent suspended on Linux.
            if runtime.snapshot_time_state(last_updated, updated) != "fresh":
                reason = "XGW_HEALTH_OBSERVATION_GAP"
                break
        if last_complete is not None and (
            runtime.snapshot_time_state(last_complete, observed) != "fresh"
            or runtime.snapshot_time_state(last_read, clock) != "fresh"
        ):
            reason = "XGW_HEALTH_OBSERVATION_GAP"
            break
        keys, since = current, raw["since"]
        last_seen, last_updated = observed, updated
        if busy or unmeasured:
            busy_reads += int(busy)
            unmeasured_reads += int(unmeasured)
            last_interruption = observed
            if first_read is not None:
                if busy:
                    idle_resets += 1
                else:
                    measurement_resets += 1
            first_read = first_observed = None
            completed = 0
            duration = span = 0.0
        # A checkpoint or a republished measurement never advances the window.
        if raw["watchdog"]["phase"] == "checks":
            checkpoints += 1
        elif observed == last_complete:
            repeated += 1
        else:
            last_complete, last_read = observed, clock
            if last_interruption is None or observed > last_interruption:
                if first_observed is None:
                    first_observed, first_read = observed, clock
                completed += 1
                duration, span = clock - first_read, observed - first_observed
                longest_idle = max(longest_idle, min(duration, span))
                if min(duration, span) >= HEALTH_WINDOW_S:
                    break
        if remaining == 0:
            reason = "XGW_HEALTH_WINDOW_TIMEOUT"
            break
        time.sleep(min(HEALTH_POLL_S, remaining))
    window = {
        "reason": reason, "completed": completed, "repeated": repeated,
        "checkpoints": checkpoints, "required_s": HEALTH_WINDOW_S,
        "observed_s": round(duration, 3), "measurement_span_s": round(span, 3),
    }
    if wait_for_idle:
        window.update(busy_reads=busy_reads, idle_resets=idle_resets,
                      longest_idle_s=round(longest_idle, 3))
    if wait_for_members:
        window.update(unmeasured_reads=unmeasured_reads, measurement_resets=measurement_resets)
    return raw, window


def assess(
    baseline: Path, source: Path, root: Path, *, inspect_systemd: bool = False,
    inspect_unit_directives: bool = False, inspect_desktop_entrypoints: bool = False,
    desktop_data_dirs: tuple[Path, ...] | None = None, recheck_systemd: bool = False,
    require_measured_health: bool = False, require_stable_health: bool = False,
    strict_window: bool = False, wait_for_idle: bool = False, wait_for_members: bool = False,
    follow_member_failure: bool = False,
) -> dict:
    if follow_member_failure and not strict_window:
        raise ValueError("member failure follow-up requires a strict window")
    if wait_for_members and not wait_for_idle:
        raise ValueError("waiting for measurements requires waiting for idle")
    if wait_for_idle and not strict_window:
        raise ValueError("waiting for idle requires a strict window")
    if strict_window and not (require_stable_health and inspect_unit_directives
                              and inspect_desktop_entrypoints and desktop_data_dirs is not None):
        raise ValueError("strict window requires stable health, unit and desktop checks")
    if recheck_systemd and not inspect_systemd:
        raise ValueError("systemd recheck requires systemd inspection")
    if require_stable_health and not (recheck_systemd and require_measured_health):
        raise ValueError("stable health requires measured health and systemd recheck")
    window = followup = None
    if require_stable_health:
        before = daemon_identity()
        registration = systemd_registration()
        raw, window = _observe_health(
            root, before, wait_for_idle=wait_for_idle, wait_for_members=wait_for_members,
        )
        if (follow_member_failure and before is not None and raw is not None
                and window["reason"] in ("XGW_GATEWAY_NOT_HEALTHY", "XGW_MEMBERS_UNAVAILABLE")
                and isinstance(raw.get("watchdog"), dict) and raw["watchdog"].get("phase") == "checks"
                and _measured_health_reasons(raw, allow_checkpoint=True) in (
                    ["XGW_MEMBERS_UNAVAILABLE"],
                    ["XGW_MEMBERS_UNAVAILABLE", "XGW_ASSEMBLY_IDLE_UNCONFIRMED"],
                )):
            from .release_health_watch import follow_member_failure as observe_failure

            followup = observe_failure(root, before, raw)
    installed = files.readiness(baseline, source, root)
    units = files.registered_units(source, root, list(UNIT_FILES), baseline=baseline)
    bundle = files.release_bundle_status(source, root)
    if not require_stable_health:
        before = daemon_identity() if recheck_systemd else None
        registration = systemd_registration() if inspect_systemd else None
        if inspect_systemd and not recheck_systemd:
            before = daemon_identity()
        raw = _read_snapshot(root)
    second = systemd_registration() if recheck_systemd else None
    after = daemon_identity() if inspect_systemd else None
    now = time.time()
    snapshot = (runtime.snapshot_summary(raw, now, include_rotation=True) if raw is not None
                else {"ready": False, "reasons": ["XGW_SNAPSHOT_UNREADABLE"]})
    if require_measured_health:
        snapshot["measured_health_required"] = True
        if raw is not None:
            snapshot["reasons"].extend(_measured_health_reasons(raw))
            snapshot["ready"] = not snapshot["reasons"]
    reasons = []
    if installed["state"] != "BASELINE":
        reasons.append("BASELINE_FILES_NOT_MATCHED")
    if bundle["source"] != "VALID" or bundle["target"] not in ("ABSENT", "MATCH"):
        reasons.append("RELEASE_BUNDLE_BLOCKED")
    if units["missing"] or units["differences"]["installed_unreadable"]:
        reasons.append("REGISTERED_UNITS_INCOMPLETE")
    if strict_window and units["modified"]:
        # A readable local override can be parsed successfully but is not evidence
        # that the corresponding baseline file would be restored by a rollback.
        if set(units["modified"]) != set(units["differences"]["matches_baseline"]):
            reasons.append("REGISTERED_UNITS_OUTSIDE_BASELINE")
    reasons.extend(snapshot["reasons"])
    result = {
        "installed": installed,
        "registered_units": units,
        "release_bundle": bundle,
        "snapshot": snapshot,
        "blocked_by": reasons,
    }
    if inspect_unit_directives:
        directives = unit_directive_changes(baseline, source, root, units["modified"])
        result["unit_directives"] = directives
        if any(row.get("baseline") is None or row.get("release") is None
               for row in directives.values()):
            reasons.append("SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED")
    if inspect_desktop_entrypoints:
        entrypoints = desktop_entrypoints(root)
        result["desktop_entrypoints"] = entrypoints
        reasons.extend(ENTRYPOINT_BLOCKERS[key] for key, state in entrypoints.items()
                       if state != "MATCH")
    if desktop_data_dirs is not None:
        effective = session_desktop_entrypoint(root, desktop_data_dirs)
        result["session_desktop_entrypoint"] = effective
        if effective["state"] != "MATCH":
            reasons.append("XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED")
    if inspect_systemd:
        result["systemd"] = registration
        reasons.extend(reason for key, reason in SYSTEMD_BLOCKERS.items()
                       if registration[key] or (second is not None and second[key]))
        if second is not None:
            delta = _registration_delta(registration, second)
            result["systemd_recheck"] = delta
            if delta["changed_units"]:
                reasons.append("SYSTEMD_REGISTRATION_CHANGED_DURING_READ")
        daemon_issue = None
        if before is None or after is None or before.started > now or after.started > now:
            result["daemon_snapshot"] = "unconfirmed"
            daemon_issue = "SYSTEMD_DAEMON_STATE_UNCONFIRMED"
        elif before != after:
            result["daemon_snapshot"] = "changed"
            daemon_issue = "SYSTEMD_DAEMON_CHANGED_DURING_READ"
        elif snapshot.get("snapshot_time_state") != "fresh":
            result["daemon_snapshot"] = "not_fresh"
        elif raw["updated"] < before.started:
            result["daemon_snapshot"] = "previous"
            daemon_issue = "XGW_SNAPSHOT_PREDATES_DAEMON"
        else:
            result["daemon_snapshot"] = "current"
        if daemon_issue is not None:
            reasons.append(daemon_issue)
    if recheck_systemd:
        if window is not None:
            # Bind the whole series to the same daemon and revalidate the final snapshot
            # after file and unit inspection. Keep separate installation blockers intact.
            if window["reason"] is None:
                window["reason"] = daemon_issue or next(iter(snapshot["reasons"]), None)
            window["stable"] = window["reason"] is None
            if not window["stable"] and window["reason"] not in reasons:
                reasons.append(window["reason"])
            result["health_window"] = window
            if followup is not None:
                # Never replace the failed snapshot or its blockers. Discard
                # comparisons if the daemon changed during the follow-up.
                result["member_followup"] = (followup if daemon_issue is None else {
                    "status": "BLOCKED", "reason": daemon_issue,
                })
        # A healthy snapshot alone says nothing about the installation or systemd.
        checks = ("unit_directives", "desktop_entrypoints", "session_desktop_entrypoint")
        missing = [key for key in checks if key not in result]
        state = "INCOMPLETE" if missing else "CHECKS_PASSED"
        result["window_check"] = {
            "state": "BLOCKED" if reasons else state,
            "missing_checks": missing,
            "reload_pending_only": not missing and reasons == ["SYSTEMD_RELOAD_PENDING"],
        }
    return result


def check_archive_changes(baseline: Path, candidate: Path, expected: Set[Path], label: str,
                          *, sidebars: tuple[str, str] | None = None,
                          applier_sha256: str | None = None) -> None:
    """Reject partial desktop payloads and substitutions before observing the host."""
    before = files.manifest(baseline)
    after = files.manifest(candidate)
    if len(before) != 636 or before.keys() != after.keys():
        raise ValueError(f"unexpected {label} layout")
    changed = {path for path in before if before[path] != after[path]}
    if changed != expected:
        raise ValueError(f"unexpected {label} change")
    if applier_sha256 is not None and after.get(A31_APPLIER) != applier_sha256:
        raise ValueError(f"unexpected {label} applier")
    # R6 keeps the R5 picker and adds filtering in the web panel.
    if expected == R6_CHANGES:
        sidebars = R5_SIDEBARS
        if (before[PANEL], after[PANEL]) != R6_PANELS:
            raise ValueError(f"unexpected {label} panel")
        if (before[STATUS], after[STATUS]) != R6_STATUS:
            raise ValueError(f"unexpected {label} status")
    if sidebars is not None and (before.get(SIDEBAR), after.get(SIDEBAR)) != sidebars:
        raise ValueError(f"unexpected {label} sidebar")


def check_a31_sidecar(archive: Path, *, deferred_hosts: bool = False) -> str:
    """Bind the checksum file to the selected A31 archive and return its verified digest."""
    sidecar = archive.absolute().with_name(archive.name + ".sha256")
    expected = A31_DEFERRED_HOSTS_SIDECAR_SHA256 if deferred_hosts else A31_SIDECAR_SHA256
    if archive.name != A31_ARCHIVE_NAME or files.digest(sidecar) != expected:
        raise ValueError("unexpected A31 archive name or checksum file")
    return expected


def subscription_baseline_matches(installed: dict, expected_changes: int) -> bool:
    return (
        installed.get("state") == "BASELINE" and installed.get("code_only") is False
        and installed.get("expected") == installed.get("matched_baseline") == 636
        and installed.get("changed") == expected_changes
        and installed.get("matched_candidate") == 636 - expected_changes
        and all(installed.get(field) == 0 for field in ("missing", "extra", "drift"))
    )


def check_mobile_installation(result: dict, *, status_only: bool = False,
                              subscription_picker: bool = False, subscription_picker_r6: bool = False,
                              a31: bool = False) -> None:
    """Require the exact installed layout rehearsed for the mobile subscription release."""
    installed = result["installed"]
    units = result["registered_units"]
    reasons = []
    expected_changes = 1 if status_only else 37
    if a31:
        expected_changes = len(A31_CHANGES)
    elif subscription_picker or subscription_picker_r6:
        expected_changes = len(R6_CHANGES if subscription_picker_r6 else SUBSCRIPTION_PICKER_CHANGES)
    if a31 or subscription_picker or subscription_picker_r6:
        if not subscription_baseline_matches(installed, expected_changes):
            reasons.append("SUBSCRIPTION_PICKER_BASELINE_MISMATCH")
    if (installed["expected"], installed["changed"]) != (636, expected_changes):
        reasons.append("MOBILE_INSTALL_LAYOUT_MISMATCH")
    if status_only and (
        installed["state"] != "BASELINE" or not installed["code_only"]
        or (installed["matched_baseline"], installed["matched_candidate"]) != (636, 635)
    ):
        reasons.append("MOBILE_STATUS_BASELINE_MISMATCH")
    if (units["expected"], units["matched"]) != (10, 10):
        reasons.append("MOBILE_REGISTERED_UNITS_MISMATCH")
    if a31 and result["release_bundle"].get("source") != "VALID":
        reasons.append("A31_RELEASE_BUNDLE_INVALID")
    if result["release_bundle"]["target"] != "MATCH":
        reasons.append("MOBILE_RELEASE_BUNDLE_NOT_MATCHED")
    if reasons:
        result["blocked_by"].extend(reasons)
        result["window_check"].update(state="BLOCKED", reload_pending_only=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="digest from the accepted report")
    previous = parser.add_mutually_exclusive_group(required=True)
    previous.add_argument("--baseline", type=Path, help="Previously unpacked baseline tree")
    previous.add_argument("--baseline-archive", type=Path, help="Accepted rollback archive")
    parser.add_argument("--baseline-sha256", help="Digest of the accepted rollback archive")
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--systemd", action="store_true",
                        help="Also read effective systemd units on the current system")
    parser.add_argument("--systemd-recheck", action="store_true",
                        help="With --systemd, bracket the snapshot with two unit observations")
    parser.add_argument("--require-measured-health", action="store_true",
                        help="Require a fresh completed local watchdog check, all members "
                             "measured and alive, and idle assembly in this snapshot")
    parser.add_argument("--require-stable-health", action="store_true",
                        help="Require five minutes of distinct completed watchdog observations "
                             "within 30 minutes, stopping on failure (requires "
                             "--require-measured-health and --systemd-recheck)")
    parser.add_argument("--unit-directives", action="store_true",
                        help="Summarize textual assignment differences without showing values")
    parser.add_argument("--desktop-entrypoints", action="store_true",
                        help="Read the installed command and system desktop entry")
    parser.add_argument("--session-desktop-entrypoint", action="store_true",
                        help="Resolve the effective XGW desktop entry using session XDG data directories")
    parser.add_argument("--strict-window", action="store_true",
                        help="Require a pinned archive pair and all checks. Reject unrecognized "
                             "local units and exit 3 for a blocked window after printing JSON.")
    mobile = parser.add_mutually_exclusive_group()
    mobile.add_argument("--mobile-group", action="store_true",
                        help="Require the rehearsed mobile archive pair and installation layout")
    mobile.add_argument("--mobile-status", action="store_true",
                        help="Require the exact mobile R2 to R3 status.py update")
    mobile.add_argument("--subscription-picker", action="store_true",
                        help="Require the rehearsed R2 to R4 subscription picker and status update")
    mobile.add_argument("--subscription-picker-r5", action="store_true",
                        help="Require the R2 to R5 update with both subscription labels visible")
    mobile.add_argument("--subscription-picker-r6", action="store_true",
                        help="Require R2 to R6 with both labels and hidden subscriptions filtered")
    mobile.add_argument("--a31-subscription", action="store_true",
                        help="Require the accepted R2 and A31 subscription archives and checksum file")
    mobile.add_argument("--a31-deferred-hosts", action="store_true",
                        help="Require the R2 to A31 update with the deferred dns.hosts window fix")
    parser.add_argument("--wait-for-idle-window", action="store_true",
                        help="Restart the strict idle interval after assembly work within the "
                             "original 30 minute limit.")
    parser.add_argument("--wait-for-fresh-members", action="store_true",
                        help="With --wait-for-idle-window, restart the interval after a member "
                             "with alive=null. Require a newer full measurement within the same limit.")
    parser.add_argument("--follow-member-failure", action="store_true",
                        help="After a blocked checkpoint, observe the next completion for up to "
                             "120 seconds. The blocked result is unchanged.")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for this read-only check")
    if not re.fullmatch(r"[a-f0-9]{64}", args.sha256):
        parser.error("Use the full SHA-256 from the accepted report")
    if args.baseline_archive is not None:
        if not re.fullmatch(r"[a-f0-9]{64}", args.baseline_sha256 or ""):
            parser.error("--baseline-archive requires a full --baseline-sha256")
        if args.baseline_sha256 == args.sha256:
            parser.error("The baseline and upgrade archives must be distinct")
    elif args.baseline_sha256 is not None:
        parser.error("--baseline-sha256 requires --baseline-archive")
    if args.systemd and args.root.resolve() != Path("/"):
        parser.error("--systemd requires the current system root")
    if args.systemd_recheck and not args.systemd:
        parser.error("--systemd-recheck requires --systemd")
    if args.require_stable_health and not (args.require_measured_health and args.systemd_recheck):
        parser.error("--require-stable-health requires --require-measured-health "
                     "and --systemd-recheck")
    if args.session_desktop_entrypoint and args.root.resolve() != Path("/"):
        parser.error("--session-desktop-entrypoint requires the current system root")
    if args.strict_window and not (args.baseline_archive is not None and args.require_stable_health
                                   and args.unit_directives and args.desktop_entrypoints
                                   and args.session_desktop_entrypoint):
        parser.error("--strict-window requires --baseline-archive, --require-stable-health, "
                     "--unit-directives, --desktop-entrypoints and --session-desktop-entrypoint")
    if args.wait_for_idle_window and not args.strict_window:
        parser.error("--wait-for-idle-window requires --strict-window")
    if args.wait_for_fresh_members and not args.wait_for_idle_window:
        parser.error("--wait-for-fresh-members requires --wait-for-idle-window")
    if args.follow_member_failure and not args.strict_window:
        parser.error("--follow-member-failure requires --strict-window")
    picker = args.subscription_picker or args.subscription_picker_r5 or args.subscription_picker_r6
    a31 = args.a31_subscription or args.a31_deferred_hosts
    mobile_check = args.mobile_group or args.mobile_status or picker or a31
    if mobile_check:
        from .release_native_audit import BASE_SHA256, MOBILE_REHEARSAL

        if not args.strict_window:
            parser.error("mobile archive checks require --strict-window")
        pair = (args.baseline_sha256, args.sha256)
        if args.mobile_group and pair != (BASE_SHA256, MOBILE_REHEARSAL):
            parser.error("--mobile-group requires the accepted v0.2.0 and mobile R2 archives")
        if args.mobile_status and pair != (MOBILE_REHEARSAL, MOBILE_STATUS_SHA256):
            parser.error("--mobile-status requires the accepted mobile R2 and R3 archives")
        if args.subscription_picker and pair != (MOBILE_REHEARSAL, SUBSCRIPTION_PICKER_SHA256):
            parser.error("--subscription-picker requires the accepted R2 and R4 archives")
        if args.subscription_picker_r5 and pair != (MOBILE_REHEARSAL, SUBSCRIPTION_PICKER_R5_SHA256):
            parser.error("--subscription-picker-r5 requires the accepted R2 and R5 archives")
        if args.subscription_picker_r6 and pair != (MOBILE_REHEARSAL, SUBSCRIPTION_PICKER_R6_SHA256):
            parser.error("--subscription-picker-r6 requires the accepted R2 and R6 archives")
        if args.a31_subscription and pair != (MOBILE_REHEARSAL, A31_ARCHIVE_SHA256):
            parser.error("--a31-subscription requires the accepted R2 and A31 archives")
        if args.a31_deferred_hosts and pair != (MOBILE_REHEARSAL, A31_DEFERRED_HOSTS_SHA256):
            parser.error("--a31-deferred-hosts requires the accepted R2 and deferred hosts archives")
    try:
        if a31:
            sidecar_sha256 = check_a31_sidecar(args.archive, deferred_hosts=args.a31_deferred_hosts)
        with TemporaryDirectory(prefix="xgw-release-window-") as work:
            dest = Path(work) / "upgrade"
            dest.mkdir()
            baseline = args.baseline
            with redirect_stdout(sys.stderr):
                if args.baseline_archive is not None:
                    old = Path(work) / "baseline"
                    old.mkdir()
                    prepare_archive(args.baseline_archive, args.baseline_sha256, old)
                    baseline = old / "xgw"
                prepare_archive(args.archive, args.sha256, dest)
            if a31:
                applier = A31_DEFERRED_HOSTS_APPLIER_SHA256 if args.a31_deferred_hosts else None
                check_archive_changes(baseline, dest / "xgw", A31_CHANGES, "A31", applier_sha256=applier)
            elif picker:
                sidebars = R5_SIDEBARS if args.subscription_picker_r5 else None
                changes = R6_CHANGES if args.subscription_picker_r6 else SUBSCRIPTION_PICKER_CHANGES
                check_archive_changes(baseline, dest / "xgw", changes, "subscription", sidebars=sidebars)
            elif args.mobile_status:
                check_archive_changes(baseline, dest / "xgw", {files.PACKAGE / "watch/status.py"},
                                      "mobile status")
            result = assess(
                baseline, dest / "xgw", args.root, inspect_systemd=args.systemd,
                recheck_systemd=args.systemd_recheck,
                require_measured_health=args.require_measured_health,
                require_stable_health=args.require_stable_health,
                strict_window=args.strict_window,
                wait_for_idle=args.wait_for_idle_window,
                wait_for_members=args.wait_for_fresh_members,
                follow_member_failure=args.follow_member_failure,
                inspect_unit_directives=args.unit_directives,
                inspect_desktop_entrypoints=args.desktop_entrypoints,
                desktop_data_dirs=session_data_dirs() if args.session_desktop_entrypoint else None,
            )
            if args.baseline_archive is not None:
                result["archives"] = {
                    "baseline_sha256": args.baseline_sha256, "upgrade_sha256": args.sha256,
                }
            if a31:
                result["archives"]["sidecar_sha256"] = sidecar_sha256
            if mobile_check:
                check_mobile_installation(result, status_only=args.mobile_status,
                                          subscription_picker=picker,
                                          subscription_picker_r6=args.subscription_picker_r6,
                                          a31=a31)
    except (OSError, ValueError, EOFError, tarfile.TarError) as error:
        print(f"READINESS=ERROR {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    if args.strict_window and result["window_check"]["state"] != "CHECKS_PASSED":
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
