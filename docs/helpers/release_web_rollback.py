"""Audit the FreePool system rehearsal against both read-only Linux archives."""

import argparse
import hashlib
import tarfile
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import ParseError

from .acceptance_test_gate import read
from .noble_image_cache import digest

WEB = {
    "PANEL_JS": "src/xgw/ui/app.js",
    "PANEL_CSS": "src/xgw/ui/app.css",
    "PANEL_HTML": "src/xgw/ui/index.html",
    "PANEL_ZAPRET2_JS": "src/xgw/ui/zapret2.js",
    "PANEL_ZAPRET2_CSS": "src/xgw/ui/zapret2.css",
    "PANEL_ZAPRET2_HTML": "src/xgw/ui/zapret2.html",
}
FILES = {
    "PANEL_CODE": "src/xgw/watch/panel.py",
    "PANEL_NETCHECK": "src/xgw/watch/panel_netcheck.py",
    "SIDEBAR": "vpn_ui/xgw/sidebar.py",
    "GUI_CATALOG": "vpn_ui/xgw/catalog.py",
    "GUI_WINDOW": "vpn_ui/xgw/window.py",
    "GUI_LOCATIONS": "vpn_ui/xgw/locations.py",
    "LAUNCHER": "vpn_ui/main_xgw.py",
    "GUI_MANIFEST": "src/xgw/gui/proton-files.txt",
    "GUI_MAP": "vpn_ui/assets/map_points.json",
    "GUI_OPERATIONS": "src/xgw/gui/operations.py",
    "GUI_ZAPRET2": "src/xgw/gui/zapret2.py",
    "ZAPRET2_CONTROL": "src/xgw/watch/zapret2_control.py",
    "ZAPRET2_MANAGEMENT": "src/xgw/watch/zapret2_management.py",
}
REJECTIONS = {
    "REJECTED": "PANEL",
    "REJECTED_PANEL_CSS": "PANEL_CSS",
    "REJECTED_PANEL_JS": "PANEL_JS",
    "REJECTED_ZAPRET2_HTML": "ZAPRET2_HTML",
    "REJECTED_ZAPRET2_CSS": "ZAPRET2_CSS",
    "REJECTED_ZAPRET2_JS": "ZAPRET2_JS",
    "REJECTED_SIDEBAR": "GUI",
    "REJECTED_GUI_CATALOG": "GUI_CATALOG",
    "REJECTED_GUI_MAP": "GUI_MAP",
    "REJECTED_GUI_WINDOW": "GUI_WINDOW",
    "REJECTED_GUI_LOCATIONS": "GUI_LOCATIONS",
}
PHASES = ("FRESH", "PREVIOUS", *REJECTIONS, "UPGRADE", "RESTORE", "LOCAL_RESTORE")
REQUIRED = (
    "FRESH_OK", "UPGRADE_OK", "RESTORE_OK", "LAN_SINGBOX_OK", "REMOVAL_OK",
    "UNITS_LOCAL_MODEL_OK", "UNITS_REJECTED_UNCHANGED", "UNITS_EFFECTIVE_OK",
    "UNITS_BASELINE_OK", "UNITS_BACKUP_OK", "UNITS_LOCAL_RESTORE_OK", "PANEL_FIXTURE_SEEDED",
)
TARGET = {
    "test_noble_stand_cleanup": 6,
    "test_noble_vm_shutdown": 4,
    "test_release_panel_snapshot": 23,
    "test_release_web_rollback": 20,
}
SYSTEM_CASE = "test_machine::test_release_archive_install_upgrade_and_restore"


def verify_junit(directory: Path) -> None:
    for suite in ("TARGET", "SYSTEM"):
        cases = read(directory / f"{suite}.xml", Path.cwd())
        if any(case["outcome"] != "passed" for case in cases.values()):
            raise ValueError(f"{suite}_outcome")
        names = [name.removeprefix("tests.").removeprefix("stand.") for name in cases]
        if suite == "SYSTEM":
            if names != [SYSTEM_CASE]:
                raise ValueError("system_case")
        elif (len(set(names)) != len(names)
              or Counter(name.partition("::")[0] for name in names) != TARGET):
            raise ValueError("target_cases")


def hashes(path: Path, expected: str) -> dict[str, str]:
    if digest(path) != expected:
        raise ValueError("archive_digest")
    result = {}
    with tarfile.open(path, "r:gz") as archive:
        for key, name in (WEB | FILES).items():
            member = archive.getmember("xgw/" + name)
            if not member.isfile() or not member.size:
                raise ValueError(key)
            with archive.extractfile(member) as stream:
                result[key] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def verify(lines: list[str], base: dict[str, str], new: dict[str, str],
           base_stamp: str, new_stamp: str) -> Counter:
    if base_stamp == new_stamp:
        raise ValueError("same_stamp")
    for key in ("PANEL_HTML", "PANEL_JS", "PANEL_CSS", "PANEL_CODE", "PANEL_NETCHECK"):
        if base[key] == new[key]:
            raise ValueError(f"unchanged_{key}")

    def series(key):
        prefix = f"RELEASE_{key} "
        return [s[len(prefix):] for s in lines if s.startswith(prefix)]

    counts = Counter(lines)
    for name in REQUIRED:
        if counts[f"RELEASE_{name}"] != 1:
            raise ValueError(name)
    rejected = [s for s in lines if s.startswith("RELEASE_INCOMPLETE_")]
    if rejected != [f"RELEASE_INCOMPLETE_{name}_REJECTED" for name in REJECTIONS.values()]:
        raise ValueError("rejections")
    keys = (*WEB, *FILES, "FILES", "GUI_STAMP", "YOUTUBE_SCOPE", "PANEL_SNAPSHOT")
    records = {key: series(key) for key in keys}
    for key, rows in records.items():
        if len(rows) != len(PHASES):
            raise ValueError(f"{key}_count")
    snapshots = Counter()
    for i, phase in enumerate(PHASES):
        upgraded = phase in ("FRESH", "UPGRADE")
        expected = new if upgraded else base
        scope = "TRUE" if upgraded else "ABSENT"
        checks = {key: f"SHA256={expected[key]}" for key in (*WEB, *FILES)}
        checks["FILES"] = "MATCH=636 BUNDLE=MATCH DB=OK"
        checks["GUI_STAMP"] = new_stamp if upgraded else base_stamp
        checks["YOUTUBE_SCOPE"] = f"SCOPE={scope} MODE=off"
        for key, value in checks.items():
            if records[key][i] != f"{phase} {value}":
                raise ValueError(f"{phase}_{key}")
        allowed = ("EMPTY",) if phase == "FRESH" else ("PRESERVED", "NEXT_DAY")
        for marker in allowed:
            if records["PANEL_SNAPSHOT"][i] == f"{phase} META={marker} PIN=EMPTY EVENTS=OK":
                snapshots[marker] += 1
                break
        else:
            raise ValueError(f"{phase}_snapshot")
    return snapshots


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--inputs", required=True, type=Path)
    for label in ("baseline", "upgrade"):
        parser.add_argument(f"--{label}-sha256", required=True)
        parser.add_argument(f"--{label}-stamp", required=True)
    args = parser.parse_args(argv)
    try:
        verify_junit(args.log.parent)
        base = hashes(args.inputs / "baseline.tar.gz", args.baseline_sha256)
        new = hashes(args.inputs / "upgrade.tar.gz", args.upgrade_sha256)
        result = verify(args.log.read_text(encoding="utf-8").splitlines(), base, new,
                        args.baseline_stamp, args.upgrade_stamp)
    except (OSError, KeyError, ValueError, EOFError, tarfile.TarError, ParseError) as exc:
        reason = str(exc) if isinstance(exc, ValueError) and str(exc).isidentifier() else (
            type(exc).__name__
        )
        print(f"AUDIT=FAIL REASON={reason}")
        return 2
    size = len(PHASES)
    print(f"AUDIT=PASS PHASES={size} REJECTED={len(REJECTIONS)} HTTP={size * len(WEB)} "
          f"FILE_HASHES={size * len(FILES)} PANEL_STATE={sum(result.values())} "
          f"EMPTY={result['EMPTY']} PRESERVED={result['PRESERVED']} NEXT_DAY={result['NEXT_DAY']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
