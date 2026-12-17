"""Read-only comparison of two staged XGW payloads with an installed prefix."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path

PACKAGE = Path("opt/xgw/lib/xgw")
SYSTEMD = Path("etc/systemd/system")
LAYOUT = (
    (Path("src/xgw"), PACKAGE),
    (Path("vpn_ui"), PACKAGE / "_desktop/vpn_ui"),
    (Path("packaging"), Path("opt/xgw/packaging")),
)
EXAMPLE = Path("opt/xgw/config.example.toml")
PENDING = (
    Path("opt/xgw/.install-code-pending.json"),
    *(PACKAGE.with_name("xgw" + suffix) for suffix in (".new", ".old")),
    *(Path("opt/xgw/packaging" + suffix) for suffix in (".new", ".old")),
    *(EXAMPLE.with_name(EXAMPLE.name + suffix) for suffix in (".new", ".old")),
    Path("usr/local/bin/.xgw.install.old"),
)


def files(directory: Path) -> Iterator[Path]:
    for path in directory.rglob("*"):
        if "__pycache__" in path.parts:
            continue
        if path.is_symlink() or not path.is_dir():
            yield path


def digest(path: Path) -> str:
    if not path.is_file() or path.resolve() != path:
        raise ValueError("expected a regular file in the mapped tree")
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def manifest(tree: Path) -> dict[Path, str]:
    tree = tree.resolve()
    expected = {EXAMPLE: digest(tree / "config.example.toml")}
    for source, destination in LAYOUT:
        directory = tree / source
        paths = list(files(directory))
        if directory.resolve() != directory or not paths:
            raise ValueError("incomplete staged payload")
        for path in paths:
            expected[destination / path.relative_to(directory)] = digest(path)
    return expected


def readiness(baseline: Path, candidate: Path, root: Path) -> dict:
    return _compare(manifest(baseline), manifest(candidate), root)


def installed_matches(expected: dict[Path, str], root: Path) -> bool:
    """Compare the prefix to the path and digest snapshot taken before installation."""
    return bool(expected) and _compare(expected, expected, root)["state"] == "BASELINE"


def _compare(old: dict[Path, str], new: dict[Path, str], root: Path) -> dict:
    paths = old.keys() | new.keys()
    changed = {path for path in paths if old.get(path) != new.get(path)}
    code_only = old.keys() == new.keys() and all(
        path.is_relative_to(PACKAGE) and not path.is_relative_to(PACKAGE / "_desktop")
        for path in changed
    )
    root = root.resolve()
    interrupted = any((root / path).exists() or (root / path).is_symlink() for path in PENDING)
    installed = {
        path.relative_to(root) for directory in (PACKAGE, Path("opt/xgw/packaging"))
        for path in files(root / directory)
    }
    if (root / EXAMPLE).exists() or (root / EXAMPLE).is_symlink():
        installed.add(EXAMPLE)
    matched_old = matched_new = drift = 0
    for path in installed & paths:
        try:
            current = digest(root / path)
        except (OSError, ValueError):
            drift += 1
            continue
        if current != old.get(path) and current != new.get(path):
            drift += 1
        matched_old += current == old.get(path)
        matched_new += current == new.get(path)
    exact_old = installed == old.keys() and matched_old == len(old)
    exact_new = installed == new.keys() and matched_new == len(new)
    expected = old.keys() if exact_old else new.keys() if exact_new else paths
    missing = len(expected - installed)
    extra = len(installed - expected)
    if interrupted:
        state = "INTERRUPTED"
    elif exact_old:
        state = "BASELINE"
    elif exact_new:
        state = "CANDIDATE"
    elif missing or extra or drift:
        state = "DRIFT"
    else:
        state = "MIXED"
    return {"state": state, "code_only": code_only, "expected": len(expected),
            "changed": len(changed), "missing": missing, "extra": extra, "drift": drift,
            "matched_baseline": matched_old, "matched_candidate": matched_new}


def registered_units(
    candidate: Path, root: Path, names: list[str], *, baseline: Path | None = None,
) -> dict:
    """Compare only the unit files managed by the installer."""
    if len(set(names)) != len(names) or any(
        not re.fullmatch(r"xgw(?:-[a-z0-9_.@-]+)?\.(?:service|socket)", name) for name in names
    ):
        raise ValueError("invalid managed unit names")
    package = candidate.resolve() / "packaging"
    previous_package = baseline.resolve() / "packaging" if baseline is not None else None
    installed = root.resolve() / SYSTEMD
    missing, modified = [], []
    differences: dict[str, list[str]] = {
        "matches_baseline": [], "differs_from_both": [], "baseline_unavailable": [],
        "installed_unreadable": [],
    }
    for name in sorted(names):
        expected = digest(package / name)
        target = installed / name
        if not target.exists() and not target.is_symlink():
            missing.append(name)
            continue
        try:
            actual = digest(target)
        except (OSError, ValueError):
            actual = None
        if actual == expected:
            continue
        modified.append(name)
        if previous_package is None:
            continue
        if actual is None:
            differences["installed_unreadable"].append(name)
            continue
        try:
            previous = digest(previous_package / name)
        except (OSError, ValueError):
            differences["baseline_unavailable"].append(name)
        else:
            key = "matches_baseline" if actual == previous else "differs_from_both"
            differences[key].append(name)
    result = {"expected": len(names), "matched": len(names) - len(missing) - len(modified),
              "missing": missing, "modified": modified}
    if baseline is not None:
        result["differences"] = differences
    return result


def release_bundle_status(candidate: Path, root: Path) -> dict[str, str]:
    """Inspect the same versioned target as the full installer, without writing it."""
    from xgw import zapret2_bundle

    version = zapret2_bundle.VERSION
    try:
        manifest = zapret2_bundle.validate(candidate / zapret2_bundle.RELATIVE)
    except (OSError, ValueError, TypeError, KeyError):
        return {"version": version, "source": "INVALID", "target": "NOT_CHECKED"}
    try:
        installed = zapret2_bundle.check_install_target(root.resolve() / "opt/xgw", manifest)
    except (OSError, ValueError, TypeError, KeyError):
        target = "BLOCKED"
    else:
        target = "MATCH" if installed is not None else "ABSENT"
    return {"version": version, "source": "VALID", "target": target}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--unit", action="append", default=[],
                        help="installed systemd unit listed by the candidate installer")
    parser.add_argument("--release-bundle", action="store_true",
                        help="also inspect the zapret2 target and compare units to both releases")
    args = parser.parse_args()
    try:
        result = readiness(args.baseline, args.candidate, args.root)
        units = args.unit
        if args.release_bundle:
            from xgw.install import UNIT_FILES

            result["release_bundle"] = release_bundle_status(args.candidate, args.root)
            units = units or list(UNIT_FILES)
        if units:
            result["registered_units"] = registered_units(
                args.candidate, args.root, units,
                baseline=args.baseline if args.release_bundle else None,
            )
    except (OSError, ValueError):
        print("Не удалось прочитать или сверить деревья XGW", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
