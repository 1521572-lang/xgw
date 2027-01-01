"""Универсальный L3/L4-движок nfqws2, отдельный от selective-режима zapret2."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import threading
import time
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from .desync import h05, preflight, worker
from .net import cmd, sysctl
from .paths import atomic_write_json, sync_directory

if TYPE_CHECKING:
    from .config import Config

FAKE_MARK = 0x40000000
UNIT = worker.ENGINE_UNIT
# MD5 candidates are explicit engine settings, not steps in the VPN server ladder.
PROFILES = ("seqovl", "hostfakesplit", "disorder-badseq",
            "hostfakesplit-md5", "fakedsplit-md5", "fake-static-md5", "fake-clone-md5")
BLOBS = (
    "tls_clienthello_www_google_com.bin",
    "quic_initial_www_google_com.bin",
    "stun.bin",
)
GENERIC_GRO = "generic-receive-offload"
UDP_GRO_FORWARDING = "rx-udp-gro-forwarding"
GRO_LIST = "rx-gro-list"
OFFLOADS = (GENERIC_GRO, "generic-segmentation-offload",
            "tcp-segmentation-offload", "tx-checksum-ip-generic")
TSO_MANGLEID = "tx-tcp-mangleid-segmentation"
OFFLOAD_JOURNAL = "nfqws2-offload.json"
READY_TIMEOUT = 3.0
READY_POLL = 0.1
LaunchKey = tuple[tuple[str, ...], bool, str]


@dataclass(frozen=True)
class Installation:
    binary: Path
    lua_dir: Path
    blobs: dict[str, Path | None]


def validate(cfg: Config) -> list[str]:
    z = cfg.zapret2
    warnings = []
    if z.engine not in ("auto", "off"):
        warnings.append("zapret2.engine: ожидается auto или off — выключен")
        z.engine = "off"
    if z.engine_profile not in PROFILES:
        warnings.append("zapret2.engine_profile: неизвестный профиль — seqovl")
        z.engine_profile = "seqovl"
    if not 1 <= z.engine_queue <= 65535:
        warnings.append("zapret2.engine_queue: ожидается 1–65535 — 200")
        z.engine_queue = 200
    if z.blob_dir and (not z.blob_dir.startswith("/")
                       or any(char in z.blob_dir for char in "\r\n\x00")):
        warnings.append("zapret2.blob_dir: нужен абсолютный Linux-путь — автопоиск")
        z.blob_dir = ""
    return warnings


def enabled(cfg: Config) -> bool:
    return cfg.zapret2.engine == "auto" and not cfg.zapret2.selected_enabled


def xray_user_uid() -> int | None:
    """UID of the dedicated xgw-xray service account."""
    try:
        import pwd

        return pwd.getpwnam("xray").pw_uid or None
    except (ImportError, KeyError):
        return None


def selected_profiles(applied: Collection[str]) -> set[str]:
    """Различные профили Engine в применённой конфигурации серверов."""
    return {profile for profile in PROFILES if f"nfqws2:{profile}" in applied}


def _is_file(path: Path) -> bool:
    try:
        return path.is_file()
    except OSError:
        return False  # В том числе каталог, недоступный из sandbox демона.


def find_binary(cfg: Config) -> Path | None:
    candidates = [Path(cfg.zapret2.binary)]
    explicit = os.environ.get("XGW_NFQWS2_BIN")
    if explicit:
        candidates.append(Path(explicit))
    with contextlib.suppress(OSError):
        candidates.extend(sorted(Path("/opt/xgw/zapret2").glob("*/nfqws2"), reverse=True))
    candidates.extend((Path("/usr/local/sbin/nfqws2"), Path("/usr/sbin/nfqws2")))
    found = shutil.which("nfqws2")
    if found:
        candidates.append(Path(found))
    for candidate in candidates:
        if _is_file(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def find_installation(cfg: Config) -> Installation | None:
    binary = find_binary(cfg)
    if binary is None:
        return None
    lua_candidates = [Path(cfg.zapret2.lua_dir), binary.parent / "lua",
                      binary.parent.parent / "lua"]
    lua_dir = next((directory for directory in lua_candidates
                    if _is_file(directory / "zapret-lib.lua")
                    and _is_file(directory / "zapret-antidpi.lua")), None)
    if lua_dir is None:
        return None
    blob_candidates = []
    if cfg.zapret2.blob_dir:
        blob_candidates.append(Path(cfg.zapret2.blob_dir))
    blob_candidates.extend((binary.parent / "blobs", binary.parent / "files",
                            lua_dir.parent / "blobs", lua_dir.parent / "files"))
    blobs: dict[str, Path | None] = {}
    for name in BLOBS:
        blobs[name] = next((directory / name for directory in blob_candidates
                            if _is_file(directory / name)), None)
    return Installation(binary, lua_dir, blobs)


def _ports(values: Collection[str]) -> str:
    return ",".join(dict.fromkeys(value.strip() for value in values if value.strip()))


def stun_ports(cfg: Config) -> list[str]:
    ports = []
    for endpoint in cfg.network.stun_servers:
        _host, separator, port = endpoint.rpartition(":")
        if separator and port.isdigit():
            ports.append(port)
    return ports


def arguments(cfg: Config, installation: Installation, profile: str | None = None) -> list[str]:
    profile = (profile or cfg.zapret2.engine_profile).removeprefix("nfqws2:")
    if profile not in PROFILES:
        raise ValueError("unknown_profile")
    args = [str(installation.binary), f"--qnum={cfg.zapret2.engine_queue}",
            f"--fwmark={FAKE_MARK:#x}",
            f"--lua-init=@{installation.lua_dir / 'zapret-lib.lua'}",
            f"--lua-init=@{installation.lua_dir / 'zapret-antidpi.lua'}"]
    tcp = _ports(["443", *cfg.routing.cloudflare_tcp_ports])
    args += [f"--filter-tcp={tcp}", "--filter-l7=tls", "--payload=tls_client_hello"]
    if profile == "seqovl":
        args.append("--lua-desync=multisplit:pos=2,sniext+1:seqovl=679")
    elif profile == "hostfakesplit-md5":
        args.append("--lua-desync=hostfakesplit:midhost=midsld:tcp_md5")
    elif profile == "fakedsplit-md5":
        args.append("--lua-desync=fakedsplit:pos=midsld:tcp_md5")
    elif profile in ("fake-static-md5", "fake-clone-md5"):
        args += h05.arguments("static" if profile == "fake-static-md5" else "clone")
    elif profile == "hostfakesplit":
        args += [
            "--lua-desync=fake:blob=fake_default_tls:tls_mod=rnd,dupsid,sni=www.google.com:"
            "tcp_ts=+100",
            "--lua-desync=hostfakesplit:host=www.google.com:tcp_ts=+100",
        ]
    else:
        args += [
            "--lua-desync=fake:blob=fake_default_tls:tls_mod=rnd,dupsid,sni=www.google.com:"
            "tcp_seq=-10000",
            "--lua-desync=multidisorder:pos=1,midsld",
        ]
    # L7 filters replace each other within one nfqws2 profile. Keep protocols separate.
    args += ["--new", "--filter-udp=443", "--filter-l7=quic", "--payload=quic_initial",
             "--lua-desync=fake:repeats=2:blob=fake_default_quic"]
    voice = _ports(cfg.routing.discord_udp_ports)
    if voice:
        args += ["--new", f"--filter-udp={voice}", "--filter-l7=discord,stun",
                 "--payload=discord_ip_discovery,stun",
                 "--lua-desync=fake:repeats=2:blob=fake_default_quic"]
    stun = stun_ports(cfg)
    stun_blob = installation.blobs["stun.bin"]
    if stun and stun_blob:
        args += [f"--blob=fake_default_stun:@{stun_blob}", "--new",
                 f"--filter-udp={_ports(stun)}",
                 "--filter-l7=stun", "--payload=stun",
                 "--lua-desync=fake:repeats=2:blob=fake_default_stun"]
    return args


def launch_key(cfg: Config, installation: Installation, profile: str) -> LaunchKey:
    """Все параметры процесса: при reload нельзя оставить старые Lua, порты или offload."""
    offload = cfg.zapret2.engine_offload and profile == "disorder-badseq"
    return (tuple(arguments(cfg, installation, profile)), offload,
            cfg.network.wan_if.strip() if offload else "")


class OffloadError(cmd.CommandError):
    """Код отказа offload для статуса; команды и приватные пути туда не попадают."""


@dataclass(frozen=True)
class OffloadFlag:
    enabled: bool
    fixed: bool


class Offload:
    def __init__(self, runner=cmd.run, *, journal: Path | None = None):
        self.runner = runner
        self.journal = journal
        self.interface = ""
        self.saved: dict[str, bool] = {}
        self.identity: tuple[int, str] | None = None

    def _link_identity(self, interface: str) -> tuple[int, str]:
        output = self.runner(["ip", "-j", "link", "show", "dev", interface], timeout=5)
        link, = json.loads(output)
        index, address = link["ifindex"], link["address"]
        if link["ifname"] != interface or type(index) is not int or index <= 0:
            raise ValueError("offload_interface")
        if not isinstance(address, str) or not address:
            raise ValueError("offload_interface")
        return index, address

    def pending(self) -> bool:
        """Поднимает снимок предыдущего процесса и сохраняет его до сверки флагов."""
        if self.interface:
            return True
        if self.journal is None:
            return False
        try:
            data = json.loads(self.journal.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("schema") != 1:
                raise ValueError("schema")
            interface, flags = data["interface"], data["flags"]
            index, address = data["ifindex"], data["address"]
            if not isinstance(interface, str) or not interface or len(interface) > 15:
                raise ValueError("interface")
            if type(index) is not int or index <= 0 or not isinstance(address, str) or not address:
                raise ValueError("identity")
            if (not isinstance(flags, dict) or not flags.keys() & set(OFFLOADS)
                    or any(name not in (*OFFLOADS, TSO_MANGLEID) or type(value) is not bool
                           for name, value in flags.items())):
                raise ValueError("flags")
        except FileNotFoundError:
            return False
        except (OSError, KeyError, ValueError) as exc:
            raise OffloadError("offload_restore") from exc
        self.interface, self.saved, self.identity = interface, flags, (index, address)
        return True

    def _check_identity(self) -> None:
        if self.identity is not None and self._link_identity(self.interface) != self.identity:
            raise OffloadError("offload_restore")

    def wan_interface(self) -> str:
        result = self.runner(["ip", "-j", "route", "show", "default"], timeout=5)
        for route in json.loads(result or "[]"):
            if isinstance(route, dict) and route.get("dev"):
                return str(route["dev"])
        raise ValueError("offload_interface")

    @staticmethod
    def _parse_features(listing: str, names: Collection[str]) -> dict[str, OffloadFlag]:
        features = {}
        for line in listing.splitlines():
            name, _separator, value = line.partition(":")
            name = name.strip()
            if name not in names:
                continue  # Заголовок Features for ..., пустые строки и прочие функции NIC.
            words = value.split()
            if not words or words[0] not in ("on", "off") or name in features:
                raise OffloadError("offload_state")
            features[name] = OffloadFlag(words[0] == "on", "[fixed]" in words)
        return features

    @staticmethod
    def parse(listing: str) -> dict[str, OffloadFlag]:
        features = Offload._parse_features(listing, (*OFFLOADS, TSO_MANGLEID))
        if not any(name in features for name in OFFLOADS):
            raise OffloadError("offload_state")
        return features

    def _read_listing(self, interface: str) -> str:
        try:
            return self.runner(["ethtool", "-k", interface], timeout=10)
        except (OSError, cmd.CommandError) as exc:
            raise OffloadError("offload_read") from exc

    def _read(self, interface: str) -> dict[str, OffloadFlag]:
        return self.parse(self._read_listing(interface))

    def read_udp_gro(self, interface: str) -> dict[str, OffloadFlag]:
        """Читает UDP GRO отдельно от флагов, которыми управляет Engine."""
        return self._parse_features(
            self._read_listing(interface), (GENERIC_GRO, UDP_GRO_FORWARDING, GRO_LIST),
        )

    def _set(self, values: dict[str, bool]) -> None:
        if values:
            self._check_identity()
            args = ["ethtool", "-K", self.interface]
            for name, enabled in values.items():
                args += [name, "on" if enabled else "off"]
            self.runner(args, timeout=10)

    def disable(self, interface: str) -> None:
        self.restore()  # Не затирать снимок, чей откат пока не подтверждён.
        interface = interface or self.wan_interface()
        try:
            identity = self._link_identity(interface) if self.journal is not None else None
        except (OSError, cmd.CommandError, TypeError, KeyError, ValueError) as exc:
            raise OffloadError("offload_interface") from exc
        current = self._read(interface)
        managed = {name: current[name] for name in OFFLOADS if name in current}
        if any(flag.enabled and flag.fixed for flag in managed.values()):
            raise OffloadError("offload_fixed")
        changes = {name: False for name, flag in managed.items() if flag.enabled}
        # ethtool может изменить часть флагов и завершиться ошибкой: откат всё равно нужен.
        saved = {name: flag.enabled for name, flag in current.items()}
        if self.journal is not None and identity is not None:
            try:
                atomic_write_json(self.journal, {
                    "schema": 1, "interface": interface, "ifindex": identity[0],
                    "address": identity[1], "flags": saved,
                }, mode=0o600, strict_sync=True)
            except OSError as exc:
                raise OffloadError("offload_snapshot") from exc
        self.interface, self.saved, self.identity = interface, saved, identity
        try:
            self._set(changes)
            actual = self._read(interface) if changes else current
            if any(name not in actual or actual[name].enabled for name in managed):
                raise OffloadError("offload_apply")
        except (OSError, cmd.CommandError, TypeError, KeyError, ValueError) as exc:
            raise OffloadError("offload_apply") from exc

    def restore(self) -> None:
        if not self.pending():
            return
        try:
            self._check_identity()
            current = self._read(self.interface)
            changes = {}
            for name, enabled_before in self.saved.items():
                if name == TSO_MANGLEID:
                    continue
                if name not in current:
                    raise OffloadError("offload_restore")
                if current[name].enabled != enabled_before:
                    if current[name].fixed:
                        raise OffloadError("offload_restore")
                    changes[name] = enabled_before
            self._set(changes)
            actual = self._read(self.interface) if changes else current
            if TSO_MANGLEID in self.saved:
                # Включение TSO может включить mangleid. Сравниваем после восстановления TSO.
                flag = actual.get(TSO_MANGLEID)
                enabled_before = self.saved[TSO_MANGLEID]
                if flag is None:
                    raise OffloadError("offload_restore")
                if flag.enabled != enabled_before:
                    if flag.fixed:
                        raise OffloadError("offload_restore")
                    self._set({TSO_MANGLEID: enabled_before})
                    actual = self._read(self.interface)
            if any(name not in actual or actual[name].enabled != value
                   for name, value in self.saved.items()):
                raise OffloadError("offload_restore")
            self._check_identity()
            if self.journal is not None:
                self.journal.unlink(missing_ok=True)
                sync_directory(self.journal.parent)
        except (OSError, cmd.CommandError, TypeError, KeyError, ValueError) as exc:
            # Снимок остаётся до успешного чтения и подтверждения исходных значений.
            raise OffloadError("offload_restore") from exc
        self.interface, self.saved, self.identity = "", {}, None


class Runtime:
    QUEUE_STATE = worker.QUEUE_STATE

    def __init__(self, runner=cmd.run, *, slot: worker.WorkerSlot | None = None,
                 offload_journal: Path | None = None):
        self.runner = runner
        self.offload = Offload(runner, journal=offload_journal)
        self.key: LaunchKey | None = None
        self.slot = slot if slot is not None else worker.WorkerSlot()
        self.lease: worker.Lease | None = None

    @classmethod
    def occupied(cls, queue: int) -> bool:
        return worker.occupied(queue, cls.QUEUE_STATE)

    def alive(self, queue: int) -> bool:
        lease = self.lease
        state = self.runner(["systemctl", "is-active", UNIT], check=False, timeout=5).strip()
        verified = self._owns_queue(lease, queue, active=state == "active")
        if lease is not None and lease.queue == queue and state in worker.STOPPED:
            self.slot.observe_stopped(lease, self.runner)
        return verified

    def _owns_queue(self, lease: worker.Lease | None, queue: int, *, active: bool = True) -> bool:
        if lease is None or self.slot.lease is not lease or lease.queue != queue:
            return False
        owner = (worker.owner_sample(self.runner, UNIT, queue)
                 if active and self.occupied(queue) else None)
        return self.slot.observe_owner(lease, owner is not None, owner)

    def wait_ready(self, queue: int, cancel: threading.Event | None = None) -> bool:
        """Type=exec подтверждает execve, очередь nfqws2 привязывает позже."""
        lease = self.lease
        deadline = time.monotonic() + READY_TIMEOUT
        while cancel is None or not cancel.is_set():
            left = deadline - time.monotonic()
            if left <= 0:
                raise ValueError("worker_start_timeout")
            state = self.runner(["systemctl", "is-active", UNIT], check=False,
                                timeout=min(1.0, left)).strip()
            if cancel is not None and cancel.is_set():
                return False
            if state == "active" and self._owns_queue(lease, queue):
                return cancel is None or not cancel.is_set()
            if state not in ("active", "activating"):
                if lease is not None and lease.queue == queue and state in worker.STOPPED:
                    self.slot.observe_stopped(lease, self.runner)
                return False
            pause = min(READY_POLL, max(0.0, deadline - time.monotonic()))
            if cancel is None:
                time.sleep(pause)
            else:
                cancel.wait(pause)
        return False

    def start(self, cfg: Config, installation: Installation, profile: str) -> None:
        key = launch_key(cfg, installation, profile)
        if self.lease is not None:
            self.stop()
        worker.require_stopped(self.runner, UNIT)
        self.offload.restore()
        if self.occupied(cfg.zapret2.engine_queue):
            raise ValueError("queue_busy")
        args = preflight.check(list(key[0]), self.runner)
        worker.require_stopped(self.runner, worker.SELECTED_UNIT)
        self.lease = self.slot.reserve(UNIT, cfg.zapret2.engine_queue,
                                       policy_key=worker.policy_revision(cfg.zapret2))
        if cfg.zapret2.engine_offload and profile == "disorder-badseq":
            self.offload.disable(cfg.network.wan_if.strip())
        properties = [
            "Type=exec", "BindsTo=xgw.service", "After=xgw.service", "Restart=no",
            "ProtectSystem=strict", "ProtectHome=yes", "PrivateTmp=yes", "NoNewPrivileges=yes",
            "CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW", "ProtectKernelTunables=yes",
            "ProtectKernelModules=yes",
            "RestrictAddressFamilies=AF_INET AF_INET6 AF_NETLINK AF_UNIX",
            self.slot.log_property(self.lease),
        ]
        # Таймаут systemd-run не гарантирует, что unit не создан. С этого момента
        # требуется остановка, даже если подтверждения запуска мы не получили.
        self.key = key
        self.runner(["systemd-run", "--quiet", "--collect", "--unit", UNIT,
                     *[arg for item in properties for arg in ("--property", item)], *args],
                    timeout=15)

    def recover_offload(self) -> None:
        """Восстанавливает снимок прерванного запуска, когда прежний воркер остановлен."""
        if self.lease is not None or not self.offload.pending():
            return
        try:
            worker.require_stopped(self.runner, UNIT)
        except (OSError, cmd.CommandError, ValueError) as exc:
            raise OffloadError("offload_restore") from exc
        self.offload.restore()

    def stop(self) -> None:
        if self.lease is None:
            self.recover_offload()
            return
        if self.slot.lease is not self.lease:
            return
        if self.key is not None:
            self.runner(["systemctl", "stop", UNIT], check=False, timeout=10)
            state = self.runner(["systemctl", "is-active", UNIT], check=False, timeout=5).strip()
            if state not in worker.STOPPED:
                raise cmd.CommandError("nfqws2: остановка не подтверждена")
            self.key = None
        self.offload.restore()
        self.slot.release(self.lease)
        self.lease = None


class Controller:
    def __init__(self, runtime=None):
        self.runtime = runtime or Runtime()
        self.profile = ""
        self.installation: Installation | None = None
        self._stall_retry_at = 0.0
        self.view = {"state": "off", "reason": "off"}

    def _stop(self) -> str:
        try:
            self.runtime.stop()
        except OffloadError:
            return "offload_restore"
        except (OSError, cmd.CommandError):
            return "worker_stop_failed"
        self.profile, self.installation = "", None
        return ""

    def recover_offload(self) -> None:
        try:
            self.runtime.recover_offload()
        except OffloadError:
            self.view = {"state": "fallback", "reason": "offload_restore"}
        else:
            if self.runtime.lease is None and self.view["reason"] == "offload_restore":
                self.view = {"state": "off", "reason": "off"}

    def _off(self, reason: str) -> None:
        error = self._stop()
        self.view = {"state": "fallback" if error else "off", "reason": error or reason}

    def step(self, cfg: Config, applied: Collection[str], *, active: bool,
             cancel: threading.Event | None = None) -> None:
        if cancel is not None and cancel.is_set():
            self._off("stopping")
            return
        if not enabled(cfg):
            self._off("disabled")
            return
        if not active:
            self._off("inactive")
            return
        profiles = selected_profiles(applied)
        if not profiles:
            self._off("no_selected_profile")
            return
        if len(profiles) > 1:
            self._off("conflicting_profiles")
            return
        profile, = profiles
        if xray_user_uid() is None:
            self._off("xray_identity_missing")
            return
        installation = find_installation(cfg)
        if installation is None:
            self._off("not_found")
            return
        if not sysctl.conntrack_accounting():
            error = self._stop()
            self.view = {"state": "fallback", "reason": error or "conntrack_accounting_required"}
            return
        try:
            if time.monotonic() < self._stall_retry_at:
                if self.view["state"] != "fallback":
                    self.view = {"state": "fallback", "reason": "queue_stalled", "profile": profile}
                return
            key = launch_key(cfg, installation, profile)
            if (self.view["state"] == "active" and key == self.runtime.key
                    and self.runtime.alive(cfg.zapret2.engine_queue)):
                self.view = {"state": "active", "profile": profile,
                             "queue": cfg.zapret2.engine_queue}
                return
            if worker.runtime_stalled(self.runtime):
                error = self._stop()
                self._stall_retry_at = time.monotonic() + cfg.zapret2.retry_seconds
                self.view = {
                    "state": "fallback", "reason": error or "queue_stalled", "profile": profile
                }
                return
            self.runtime.start(cfg, installation, profile)
            if not self.runtime.wait_ready(cfg.zapret2.engine_queue, cancel):
                if cancel is not None and cancel.is_set():
                    self._off("stopping")
                    return
                raise ValueError("worker_down")
        except (OSError, ValueError, cmd.CommandError) as exc:
            reason = str(exc) if isinstance(exc, (ValueError, OffloadError)) and str(exc) in {
                "queue_busy", "unsafe_files", "unsafe_directory", "worker_down",
                "bundle_mismatch", "bad_worker_options", "lua_init_failed",
                "offload_interface", "unknown_profile", "worker_start_timeout",
                "offload_state", "offload_read", "offload_fixed", "offload_apply",
                "offload_restore", "offload_snapshot",
                "worker_unit_busy", "worker_handoff_pending",
            } else "runtime_failed"
            error = self._stop()
            self.view = {"state": "fallback", "reason": error or reason, "profile": profile}
            return
        self.profile, self.installation = profile, installation
        self.view = {"state": "active", "profile": profile, "queue": cfg.zapret2.engine_queue}

    def close(self) -> None:
        self.runtime.stop()
        self.profile, self.installation = "", None
        self.view = {"state": "off", "reason": "off"}
