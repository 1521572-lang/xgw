#!/usr/bin/env bash
# Check the Noble GA guest packages and optionally prepare a disposable offline run.
set -euo pipefail
export LC_ALL=C
export PATH=/usr/sbin:/usr/bin:/sbin:/bin

prepare_offline=false
case "$#:${1:-}" in
    0:) ;;
    1:--prepare-offline-guest) prepare_offline=true ;;
    *)
        printf 'Usage: %s [--prepare-offline-guest]\n' "${0##*/}" >&2
        exit 2
        ;;
esac

offline_blocked() {
    printf 'OFFLINE_GUEST=BLOCKED reason=%s\n' "$1"
    exit 2
}

if (( EUID == 0 )) || ! systemd-detect-virt --vm --quiet; then
    if "$prepare_offline"; then offline_blocked unprivileged_vm_required; fi
    printf 'PACKAGES=BLOCKED reason=unprivileged_vm_required\n'
    exit 2
fi

. /etc/os-release
if [[ "${ID:-}" != ubuntu || "${VERSION_ID:-}" != 24.04 || "${VERSION_CODENAME:-}" != noble ]] ||
    [[ "$(dpkg --print-architecture)" != amd64 ]]; then
    if "$prepare_offline"; then offline_blocked unsupported_guest; fi
    printf 'PACKAGES=BLOCKED reason=unsupported_guest\n'
    exit 2
fi

if "$prepare_offline"; then
    interfaces=(/sys/class/net/*)
    if [[ "${#interfaces[@]}" != 1 || "${interfaces[0]}" != /sys/class/net/lo ]]; then
        offline_blocked network_adapter_present
    fi
fi

below=0
unknown=0

check_package() {
    local phase=$1 package=$2 floor=$3 sources=$4 image=${5:-}
    local fields status arch version source owner rc=0 outcome
    if ! fields=$(dpkg-query -W -f='${Status}\t${Architecture}\t${Version}\t${source:Package}' \
        "$package" 2>/dev/null); then
        fields=''
    fi
    IFS=$'\t' read -r status arch version source <<<"$fields"
    if [[ "$status" != 'install ok installed' || "$arch" != amd64 || -z "$version" ]] ||
        [[ ! "$source" =~ ^($sources)$ ]]; then
        printf '%s=UNKNOWN package=%s reason=package_metadata\n' "$phase" "$package"
        unknown=1
        return
    fi
    if [[ -n "$image" ]]; then
        owner=$(dpkg-query -S -- "$image" 2>/dev/null) || owner=''
        if [[ ! -f "$image" ||
            ( "$owner" != "$package: $image" && "$owner" != "$package:amd64: $image" ) ]]; then
            printf '%s=UNKNOWN package=%s reason=boot_image_owner\n' "$phase" "$package"
            unknown=1
            return
        fi
        if [[ "$kernel_signature" != "Ubuntu ${version}-generic "* ]]; then
            printf '%s=UNKNOWN package=%s reason=boot_package_version_mismatch\n' "$phase" "$package"
            unknown=1
            return
        fi
    fi
    dpkg --compare-versions "$version" ge "$floor" || rc=$?
    case "$rc" in
        0) outcome=MEETS ;;
        1) outcome=BELOW; below=1 ;;
        *) outcome=UNKNOWN; unknown=1 ;;
    esac
    printf '%s=%s package=%s version=%s floor=%s source=%s\n' \
        "$phase" "$outcome" "$package" "$version" "$floor" "$source"
}

running=$(uname -r)
printf 'RUNNING_KERNEL=%s\n' "$running"
kernel_signature=''
if [[ -r /proc/version_signature ]]; then
    kernel_signature=$(cat /proc/version_signature)
    printf 'KERNEL_SIGNATURE=%s\n' "$kernel_signature"
fi
if [[ "$running" =~ ^6\.8\.0-[0-9]+-generic$ ]]; then
    image=/boot/vmlinuz-$running
    check_package KERNEL_CVE "linux-image-$running" 6.8.0-149.149 'linux|linux-signed' "$image"
    check_package KERNEL_USN "linux-image-$running" 6.8.0-155.155 'linux|linux-signed' "$image"
else
    printf 'KERNEL_CVE=UNKNOWN reason=unsupported_kernel_series\n'
    printf 'KERNEL_USN=UNKNOWN reason=unsupported_kernel_series\n'
    unknown=1
fi
check_package PYTHON_MINIMAL python3.12-minimal 3.12.3-1ubuntu0.18 'python3\.12'
check_package PYTHON_STDLIB libpython3.12-stdlib 3.12.3-1ubuntu0.18 'python3\.12'
check_package SQLITE libsqlite3-0 3.45.1-1ubuntu2.12 'sqlite3'

if ! /usr/bin/python3 -I -B -c '
import sqlite3
import sys

with sqlite3.connect(":memory:") as connection:
    if connection.execute("PRAGMA quick_check").fetchone() != ("ok",):
        sys.exit(1)
print(f"RUNTIME=PASS python={sys.version.split()[0]} sqlite={sqlite3.sqlite_version}")
'; then
    printf 'RUNTIME=FAIL\n'
    unknown=1
fi

if (( below )); then
    printf 'PACKAGES=REFRESH_REQUIRED\n'
    exit 1
fi
if (( unknown )); then
    printf 'PACKAGES=BLOCKED\n'
    exit 2
fi
printf 'PACKAGES=PASS\n'

check_idle_updates() {
    local unit state rc=0
    for unit in apt-daily.service apt-daily-upgrade.service; do
        if ! state=$(timeout 8s systemctl show --property=ActiveState --value "$unit"); then
            offline_blocked update_state_unavailable
        fi
        case "$state" in
            inactive|failed) ;;
            active|activating|deactivating|reloading|refreshing) offline_blocked apt_unit_active ;;
            *) offline_blocked update_state_unavailable ;;
        esac
    done
    # Probe the same advisory locks as apt and dpkg. Never create or remove lock files.
    timeout 8s sudo -n /usr/bin/python3 -I -B - <<'PYTHON' || rc=$?
import errno
import fcntl
import os
import stat
import sys
from contextlib import ExitStack

with ExitStack() as locks:
    for path in ("/var/lib/dpkg/lock-frontend", "/var/lib/dpkg/lock",
                 "/var/lib/apt/lists/lock", "/var/cache/apt/archives/lock"):
        try:
            fd = os.open(path, os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            continue
        locks.callback(os.close, fd)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            sys.exit(2)
        try:
            fcntl.lockf(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno in (errno.EACCES, errno.EAGAIN):
                sys.exit(3)
            raise
PYTHON
    case "$rc" in
        0) ;;
        3) offline_blocked package_lock_held ;;
        *) offline_blocked package_lock_check_unavailable ;;
    esac
}

if "$prepare_offline"; then
    timers=(apt-daily.timer apt-daily-upgrade.timer)
    jobs=(apt-daily.service apt-daily-upgrade.service)
    shutdown_helper=unattended-upgrades.service
    units=("${timers[@]}" "${jobs[@]}" "$shutdown_helper")

    check_idle_updates
    timeout 20s sudo -n /usr/bin/systemctl mask --runtime "${units[@]}" ||
        offline_blocked runtime_mask_failed
    timeout 20s sudo -n /usr/bin/systemctl stop "${timers[@]}" ||
        offline_blocked timer_stop_failed
    check_idle_updates
    timeout -k 5s 45s sudo -n /usr/bin/systemctl stop "$shutdown_helper" ||
        offline_blocked shutdown_helper_stop_failed

    for unit in "${units[@]}"; do
        state=$(timeout 8s systemctl show --property=ActiveState --value "$unit") ||
            offline_blocked update_state_unavailable
        case "$state" in
            inactive|failed) ;;
            *) offline_blocked unit_not_quiet ;;
        esac
        if [[ "$(readlink "/run/systemd/system/$unit")" != /dev/null ]]; then
            offline_blocked runtime_mask_unconfirmed
        fi
    done
    check_idle_updates
    printf 'OFFLINE_GUEST=PASS\n'
fi
