"""Compare independent native builds with both pinned Linux archives. Never extract them."""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import tarfile
from pathlib import Path

from .install_code_readiness import digest
from .release_archive_delta import compare, snapshot
from .release_repack import BASE_SHA256

REHEARSAL = "b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e"
CHANGES = "d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd"
MOBILE_REHEARSAL = "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
MOBILE_CHANGES = "3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8"
GCC = "13.3.0-6ubuntu2~24.04.2"
GLIBC = "2.39-0ubuntu8.13"
NATIVE = "xgw/zapret2/1.0.9/"
MANIFEST = NATIVE + "bundle.json"
BINARY = NATIVE + "nfqws2"


def manifest(archive: Path) -> dict:
    with tarfile.open(archive, "r:gz") as payload:
        member = payload.getmember(MANIFEST)
        if not member.isfile() or not 0 < member.size <= 1024 * 1024:
            raise ValueError("Invalid bundle manifest")
        with payload.extractfile(member) as stream:
            data = json.load(stream)
    if not isinstance(data, dict) or not isinstance(data.get("packages"), dict):
        raise ValueError("Missing package inventory")
    return data


def environment(baseline: Path) -> dict:
    if digest(baseline) != BASE_SHA256:
        raise ValueError("Expected the accepted Linux v0.2.0 archive")
    reference = manifest(baseline)
    packages = {**reference["packages"], "gcc-13": GCC, "libc6": GLIBC,
                "libc6-dev": GLIBC, "libc-bin": GLIBC}
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}

    def read(*args: str) -> str:
        return subprocess.check_output(args, text=True, timeout=15, env=env).strip()

    installed = {name: read("dpkg-query", "-W", "-f=${Version}", name)
                 for name in sorted(packages)}
    compiler = read("cc", "--version").splitlines()[0]
    release = platform.freedesktop_os_release()
    differences = [name for name in installed if installed[name] != packages[name]]
    if compiler != reference["compiler"]:
        differences.append("compiler")
    if release != reference["build_system"]:
        differences.append("build_system")
    if platform.machine() != reference["machine"]:
        differences.append("machine")
    return {"ok": not differences, "differences": differences, "installed": installed,
            "compiler": compiler, "release": release.get("PRETTY_NAME")}


def inspect_build(archive: Path, reference: Path, expected: str) -> dict:
    actual = digest(archive)
    old, new = snapshot(reference, expected), snapshot(archive, actual)
    sidecar = archive.with_name(archive.name + ".sha256")
    checksum_ok = (sidecar.is_file() and sidecar.resolve() == sidecar
                   and sidecar.read_bytes() == f"{actual}  {archive.name}\n".encode("ascii"))
    changed = {name for name in old.keys() | new.keys() if old.get(name) != new.get(name)}
    prior, current = manifest(reference), manifest(archive)
    fields = ("compiler", "build_system", "machine", "commit", "source_date_epoch",
              "binary_version", "packages", "files")
    packages = prior["packages"]
    return {
        "ok": actual == expected and checksum_ok,
        "sha256": actual, "bytes": archive.stat().st_size, "members": len(new),
        "sidecar_ok": checksum_ok, "same_order": list(old) == list(new),
        "changed_members": len(changed),
        "changed_outside_bundle": sum(not name.startswith(NATIVE) for name in changed),
        "binary_sha256": new[BINARY][1], "manifest_sha256": new[MANIFEST][1],
        "binary_changed": BINARY in changed, "manifest_changed": MANIFEST in changed,
        "manifest_fields": [key for key in fields if prior.get(key) != current.get(key)],
        "package_differences": sorted(k for k in packages
                                      if packages[k] != current["packages"].get(k)),
        "extra_packages": len(current["packages"].keys() - packages.keys()),
    }


def audit(baseline: Path, rehearsal: Path, control: Path, first: Path, second: Path,
          changes: Path, source: Path, *, mobile_group: bool = False) -> dict:
    reference = MOBILE_REHEARSAL if mobile_group else REHEARSAL
    expected_changes = MOBILE_CHANGES if mobile_group else CHANGES
    paths = (baseline, rehearsal, control, first, second)
    if len({(p.stat().st_dev, p.stat().st_ino) for p in paths}) != len(paths):
        raise ValueError("Expected distinct input and output files")
    if len({p.parent.resolve() for p in paths[2:]}) != 3:
        raise ValueError("Expected three independent output directories")
    if digest(changes) != expected_changes:
        raise ValueError("Unexpected release input list")
    names = changes.read_text(encoding="utf-8").splitlines()
    count = compare(baseline, BASE_SHA256, rehearsal, reference, source, names)
    check = inspect_build(control, baseline, BASE_SHA256)
    a = inspect_build(first, rehearsal, reference)
    b = inspect_build(second, rehearsal, reference)
    return {
        "ok": check["ok"] and a["ok"] and b["ok"],
        "reproducible": a["sha256"] == b["sha256"],
        "reference_members": count, "reference_changes": len(names),
        "control": check, "first": a, "second": b,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("environment").add_argument("--baseline", type=Path, required=True)
    check = commands.add_parser("compare")
    check.add_argument("--mobile-group", action="store_true",
                       help="verify the pinned mobile subscription archive and its change list")
    for name in ("baseline", "rehearsal", "control", "first", "second", "changes", "source"):
        check.add_argument("--" + name, type=Path, required=True)
    args = vars(parser.parse_args())
    action = args.pop("action")
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for release comparisons")
    try:
        result = environment(**args) if action == "environment" else audit(**args)
    except (OSError, KeyError, ValueError, tarfile.TarError, EOFError,
            subprocess.SubprocessError) as error:
        print(json.dumps({"ok": False, "error": type(error).__name__}))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
