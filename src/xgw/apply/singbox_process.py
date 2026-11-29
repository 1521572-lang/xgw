"""Два процесса sing-box; transient units исчезают при reboot, обычный unit читает current."""

from __future__ import annotations

import grp
import json
import math
import os
import pwd
import time
from pathlib import Path

from ..generator import singbox as sb
from ..net import cmd
from ..paths import atomic_write_json
from ..xraycore.service import XrayServiceError

SLOTS = ("blue", "green")
DRAIN_SECONDS = 300
LEGACY = "xgw-singbox.service"


def owner_start(pid):
    return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[19]


def unit(slot):
    if slot not in (*SLOTS, "legacy"):
        raise ValueError("неизвестное поколение sing-box")
    return LEGACY if slot == "legacy" else f"xgw-singbox-{slot}.service"


def state_path(paths):
    return paths.run / "singbox-generations.json"


def marker_path(paths):
    return paths.run / "singbox-managed"


def read(paths):
    try:
        state = json.loads(state_path(paths).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"active": "legacy", "draining": None, "pending": None}
    if (state.get("active") not in (*SLOTS, "legacy")
            or any(state.get(k) and state[k]["slot"] not in (*SLOTS, "legacy")
                   for k in ("draining", "pending"))):
        raise ValueError("состояние поколений sing-box повреждено")
    return state


def write(paths, state):
    atomic_write_json(state_path(paths), state, mode=0o600)


def resume_requested(state):
    return state["active"] == "legacy" and state.get("resume_managed") is True


def config_path(paths, slot):
    unit(slot)
    return paths.singbox_config_dir / f"generation-{slot}.json"


def config_write(paths, slot, config):
    path = config_path(paths, slot)
    atomic_write_json(path, config)
    # atomic_write создаёт новый inode от root; наследовать группу как у каталога ядра.
    os.chown(path, 0, paths.singbox_config_dir.stat().st_gid)


def start(core, slot, config):
    """Те же ограничения, что у установленного обычного unit; без capabilities и SIGHUP."""
    from ..cores import BOOT_UNIT, boot_unit, pending_updates

    if "sing-box" in pending_updates(core.paths):
        raise XrayServiceError("обновление sing-box требует восстановления перед сменой поколения")
    path = config_path(core.paths, slot)
    properties = []
    if (core.paths.systemd_dir / BOOT_UNIT).is_file():
        dependency = boot_unit("sing-box")
        properties.extend(["--property", f"Requires={dependency}",
                           "--property", f"After={dependency}"])
    allowed = {
        "User", "Group", "AmbientCapabilities", "CapabilityBoundingSet", "NoNewPrivileges",
        "Restart", "RestartSec", "LimitNOFILE", "ProtectSystem", "ProtectHome", "PrivateTmp",
        "ReadOnlyPaths", "ProtectKernelTunables", "ProtectKernelModules", "ProtectKernelLogs",
        "ProtectClock", "ProtectHostname", "RestrictNamespaces", "RestrictRealtime",
        "RestrictSUIDSGID", "LockPersonality", "SystemCallArchitectures", "RestrictAddressFamilies",
    }
    service = False
    settings = {}
    for line in (core.paths.systemd_dir / LEGACY).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("["):
            service = line == "[Service]"
        if service and "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            if key in allowed:
                settings[key] = value
                properties.extend(["--property", line])
    if any(settings.get(k) != v for k, v in {
        "User": "xgw-singbox", "Group": "xgw-singbox", "AmbientCapabilities": "",
        "CapabilityBoundingSet": "", "NoNewPrivileges": "true", "ProtectSystem": "strict",
    }.items()):
        raise XrayServiceError("обычный unit sing-box не подтверждает ограничения")
    binary = sb.find_binary(None, core.paths)
    if binary is None:
        raise XrayServiceError("бинарник sing-box не найден")
    cmd.run(["systemd-run", "--quiet", "--collect", "--unit", unit(slot),
             "--property", "Type=exec", *properties,
             str(binary), "--disable-color", "run", "-c", str(path)], timeout=60)


CORE_USER = "xgw-singbox"
_CAPS = ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")


def main_pid(slot):
    output = cmd.run(["systemctl", "show", unit(slot), "-p", "MainPID"], check=False, timeout=10)
    fields = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    try:
        return int(fields.get("MainPID") or 0)
    except ValueError:
        return 0


def generation_run(slot) -> tuple[int, str] | None:
    """Identify the systemd MainPID and its birth time without reading /proc/PID/exe."""
    try:
        pid = main_pid(slot)
        if pid > 0:
            born = owner_start(pid)
            if born.isascii() and born.isdecimal() and main_pid(slot) == pid:
                return pid, born
    except (cmd.CommandError, OSError, IndexError):
        pass
    return None


def identity(core, slot, proc: Path | None = None):
    """Пусто — процесс поколения работает от xgw-singbox без capabilities, с NoNewPrivileges и
    это бинарник sing-box; иначе причина. Проверяется работающий MainPID после готовности, до
    переключения Xray (открытый вопрос G1: права в момент запуска). Читается только то, что
    открыто демону и без CAP_SYS_PTRACE: status, cmdline и время рождения до и после чтения —
    тот же процесс, а не новый с тем же номером."""
    proc = proc or Path("/proc")
    pid = main_pid(slot)
    if pid <= 0:
        return "процесс нового поколения sing-box не найден"
    base = proc / str(pid)
    try:
        born = (base / "stat").read_text().rsplit(")", 1)[1].split()[19]
        status = (base / "status").read_text()
        argv = (base / "cmdline").read_bytes().split(bytes(1))
        again = (base / "stat").read_text().rsplit(")", 1)[1].split()[19]
    except (OSError, IndexError):
        return "процесс нового поколения sing-box исчез во время проверки прав"
    if again != born:
        return "процесс нового поколения sing-box сменился во время проверки прав"
    values = {key: value.split() for key, _, value in
              (line.partition(":") for line in status.splitlines())}
    try:
        uid, gid = pwd.getpwnam(CORE_USER).pw_uid, grp.getgrnam(CORE_USER).gr_gid
    except KeyError:
        return f"нет пользователя или группы {CORE_USER}"
    if values.get("Uid") != [str(uid)] * 4 or values.get("Gid") != [str(gid)] * 4:
        return f"процесс нового поколения sing-box работает не от {CORE_USER}"
    for key in _CAPS:
        field = values.get(key) or [""]
        try:
            empty = int(field[0], 16) == 0
        except ValueError:
            empty = False
        if not empty:
            return f"у процесса нового поколения sing-box есть capabilities ({key})"
    if values.get("NoNewPrivs") != ["1"]:
        return "у процесса нового поколения sing-box не включён NoNewPrivileges"
    binary = sb.find_binary(None, core.paths)
    if binary is None or not argv or argv[0].decode(errors="replace") != str(binary):
        return "процесс нового поколения — не бинарник sing-box"
    return ""


def ports(config):
    return set(sb.bridge_ports(config).values())


def stop(slot):
    cmd.run(["systemctl", "stop", "--no-block", unit(slot)], check=False, timeout=10)


def stopped(slot):
    output = cmd.run(["systemctl", "show", unit(slot), "-p", "MainPID", "-p", "LoadState",
                      "-p", "ActiveState"], check=False, timeout=10)
    fields = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    return (fields.get("LoadState") == "not-found"
            or (fields.get("MainPID") == "0"
                and fields.get("ActiveState") in {"inactive", "failed"}))


def xray_ports(config):
    return {
        outbound["settings"]["servers"][0]["port"]
        for outbound in (config or {}).get("outbounds", []) if sb.bridge_variant(outbound)
    }


def _drain_deadline(old):
    until = old.get("until")
    if type(until) not in (int, float) or isinstance(until, float) and not math.isfinite(until):
        return None
    return until


def drain_phase(paths, old, *, now):
    """Read the persisted prerequisites for reaping the previous generation."""
    if old is None:
        return "none"
    until = _drain_deadline(old)
    if until is None:
        return "deadline_unknown"
    if now < until:
        return "grace_period"
    if paths.api_dirty_file.exists():
        return "api_dirty"
    ports = old.get("ports")
    if not isinstance(ports, list) or any(type(port) is not int for port in ports):
        return "old_ports_unknown"
    try:
        config = json.loads(paths.xray_config_file.read_text(encoding="utf-8"))
        if not isinstance(config, dict) or not isinstance(config.get("outbounds"), list):
            return "config_unavailable"
        reachable = xray_ports(config)
    except (OSError, ValueError, AttributeError, LookupError, TypeError):
        return "config_unavailable"
    if any(type(port) is not int for port in reachable):
        return "config_unavailable"
    if reachable.intersection(ports):
        return "old_bridge_referenced"
    return "awaiting_cleanup"


def reap(core):
    """Вызывается под общей блокировкой; не останавливать процесс, на который ещё ссылаются."""
    state = read(core.paths)
    if state["active"] in SLOTS and "resume_managed" in state:
        # A previous build or rollback can leave the legacy handoff flag behind.
        state.pop("resume_managed")
        write(core.paths, state)
    old = state["draining"]
    if old and drain_phase(core.paths, old, now=time.monotonic()) == "awaiting_cleanup":
        stop(old["slot"])
        if stopped(old["slot"]):
            state["draining"] = None
            write(core.paths, state)
    if state["active"] == "legacy" and not state["pending"] and not state["draining"]:
        marker_path(core.paths).unlink(missing_ok=True)
    return state


def _history(state):
    now = time.time()
    items = [item for item in state.get("history") or []
             if isinstance(item, dict) and now - float(item.get("ts") or 0) < 86400]
    reasons = {}
    for item in items:
        for part in item.get("parts") or ["rotate"]:
            reasons[part] = reasons.get(part, 0) + 1
    fields = {}
    for item in items:
        for name in item.get("fields") or []:
            if not str(name).startswith("servers="):
                fields[name] = fields.get(name, 0) + 1
    return {"switches_24h": len(items), "switch_reasons_24h": reasons,
            "last_switch_parts": (items[-1].get("parts") or ["rotate"]) if items else None,
            # Поля серверов, что меняла подписка за сутки (без значений), и последний раз.
            "switch_fields_24h": fields,
            "last_switch_fields": (items[-1].get("fields") or []) if items else None}


def _identity_ok(state):
    """Report confirmation only while the checked systemd process is current."""
    slot = state["active"]
    proof = state.get("identity")
    if not isinstance(proof, dict) or proof.get("slot") != slot or slot not in SLOTS:
        return None
    checked = proof.get("run")
    if not isinstance(checked, list) or len(checked) != 2:
        return None
    current = generation_run(slot)
    return True if current is not None and checked == list(current) else None


def summary(paths):
    state = read(paths)
    old = state["draining"]
    now = time.monotonic()
    until = _drain_deadline(old) if old else None
    return {
        "active": state["active"], "draining": old["slot"] if old else None,
        "drain_left_s": math.ceil(max(0, until - now)) if until is not None else 0,
        "drain_phase": drain_phase(paths, old, now=now),
        "pending": state["pending"]["phase"] if state["pending"] else None,
        "resume_managed": resume_requested(state),
        "process_limit": 2,
        "identity_ok": _identity_ok(state),
        # Смены поколения за сутки и что их вызвало (singbox_generation.changed_parts).
        **_history(state),
    }
