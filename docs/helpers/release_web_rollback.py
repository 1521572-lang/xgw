"""Audit the FreePool and optional selective routing rehearsal against both archives."""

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
PICKER_FILES = {
    "GUI_BACKEND": "vpn_ui/xgw/backend.py",
    "GUI_OVERVIEW": "vpn_ui/xgw/overview.py",
}
PICKER_DELTA = frozenset({
    "STATUS", "GUI_LISTING", "GUI_PAGES", "GUI_CATALOG", "SIDEBAR", *PICKER_FILES,
})
ROUTES = {
    "ROUTE_BUILDER": "src/xgw/generator/builder.py",
    "ROUTE_SELECTIVE": "src/xgw/zapret2.py",
}
POOL = {
    "GUI_LISTING": "src/xgw/gui/listing.py",
    "GUI_PAGES": "src/xgw/gui/pages.py",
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
UPGRADED_PHASES = {"FRESH", "UPGRADE"}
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
ROUTE_TARGET = {"test_release_selective_probe": 10}
POOL_TARGET = {"test_release_pool_replies_probe": 18}
MOBILE_TARGET = {"test_release_mobile_probe": 10}
ARCHIVE_QT = {
    "test_full_catalog_retains_ranked_rows": 8,
    "test_rejects_missing_or_unsuccessful_measurement": 16,
    "test_two_qt_lists_share_reply_and_expiry": 19,
    "test_requires_gateway_clock": 5,
    "test_filter_before_formatting_thousands_of_unchecked_rows": 1,
    "test_default_filter_order_counts_search_and_manual_choice": 1,
    "test_pinned_server_expires_without_summary_change": 1,
    "test_cached_warning_session_and_disabled_pool": 1,
    "test_limit_after_search_preserves_hidden_pin": 1,
}


def verify_junit(directory: Path, *, routes: bool = False, replies: bool = False,
                 mobile: bool = False, status_only: bool = False,
                 picker: bool = False, pinned_sidebars: bool = False,
                 pinned_panels: bool = False) -> None:
    target = TARGET | ROUTE_TARGET if routes else TARGET
    if replies:
        target = target | POOL_TARGET
    if mobile:
        target = target | MOBILE_TARGET
    if status_only or picker:
        target = target | {"test_release_status_rollback": 6}
    if picker:
        target = target | {"test_release_subscription_rollback": 34 if pinned_panels else 22}
    suites = ("TARGET", "SYSTEM", "ARCHIVE_QT") if replies else ("TARGET", "SYSTEM")
    for suite in suites:
        cases = read(directory / f"{suite}.xml", Path.cwd())
        if any(case["outcome"] != "passed" for case in cases.values()):
            raise ValueError(f"{suite}_outcome")
        names = [name.removeprefix("tests.").removeprefix("stand.") for name in cases]
        if suite == "SYSTEM":
            if names != [SYSTEM_CASE]:
                raise ValueError("system_case")
        elif suite == "ARCHIVE_QT":
            expected = {"test_gui_pool_replies::" + key: n for key, n in ARCHIVE_QT.items()}
            if (len(set(names)) != len(names)
                    or Counter(name.partition("[")[0] for name in names) != expected):
                raise ValueError("archive_qt_cases")
        else:
            actual = Counter(name.partition("::")[0] for name in names)
            # The original picker audit also reads retained R4 reports.
            legacy = picker and not pinned_panels and not pinned_sidebars and actual == (
                target | {"test_release_subscription_rollback": 12})
            if len(set(names)) != len(names) or (actual != target and not legacy):
                raise ValueError("target_cases")


def hashes(path: Path, expected: str, *, routes: bool = False,
           replies: bool = False, status_only: bool = False,
           picker: bool = False) -> dict[str, str]:
    if digest(path) != expected:
        raise ValueError("archive_digest")
    result = {}
    with tarfile.open(path, "r:gz") as archive:
        files = WEB | FILES | (ROUTES if routes else {}) | (POOL if replies else {})
        if picker:
            files.update(PICKER_FILES)
        if status_only or picker:
            files["STATUS"] = "src/xgw/watch/status.py"
        for key, name in files.items():
            member = archive.getmember("xgw/" + name)
            if not member.isfile() or not member.size:
                raise ValueError(key)
            with archive.extractfile(member) as stream:
                result[key] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def verify(lines: list[str], base: dict[str, str], new: dict[str, str],
           base_stamp: str, new_stamp: str, *, routes: bool = False,
           replies: bool = False, mobile: bool = False, status_only: bool = False,
           picker: bool = False, sidebars: tuple[str, str] | None = None,
           panels: tuple[str, str] | None = None) -> Counter:
    if base_stamp == new_stamp:
        raise ValueError("same_stamp")
    # R4 and R5 share the NUMBERED catalog and the same seven changed paths.
    # Check the closed-picker implementation independently of the archive labels.
    if panels is not None and sidebars is None:
        raise ValueError("panel_inputs")
    for key, name, pins in (("SIDEBAR", "sidebar", sidebars), ("PANEL_CODE", "panel", panels)):
        if pins is None:
            continue
        if not picker or pins[0] == pins[1]:
            raise ValueError(f"{name}_inputs")
        for label, files, expected_hash in zip(("baseline", "upgrade"), (base, new), pins,
                                               strict=True):
            if files.get(key) != expected_hash:
                raise ValueError(f"{label}_{name}")
    route_files = ROUTES if routes else {}
    pool_files = POOL if replies else {}
    if not mobile and any(line.startswith("RELEASE_MOBILE_GROUP") for line in lines):
        raise ValueError("mobile_group_required")
    if mobile and not replies:
        raise ValueError("pool_replies_required")
    if not replies and any(line.startswith(("RELEASE_POOL_REPLIES", "RELEASE_GUI_LISTING",
                                            "RELEASE_GUI_PAGES")) for line in lines):
        raise ValueError("pool_replies_required")
    if not routes and (replies or any(line.startswith("RELEASE_ROUTE_") for line in lines)):
        raise ValueError("selective_routes_required")
    if picker:
        required = {*WEB, *FILES, *ROUTES, *POOL, *PICKER_FILES, "STATUS"}
        if status_only or not mobile or base.keys() != required or new.keys() != required:
            raise ValueError("picker_inputs")
        expected_delta = PICKER_DELTA | {"PANEL_CODE"} if panels is not None else PICKER_DELTA
        if {key for key in base if base[key] != new[key]} != expected_delta:
            raise ValueError("picker_delta")
    elif any(line.startswith(("RELEASE_SUBSCRIPTION_PICKER", "RELEASE_GUI_BACKEND ",
                              "RELEASE_GUI_OVERVIEW ")) for line in lines):
        raise ValueError("picker_required")
    elif status_only:
        if not mobile or "STATUS" not in base or base.keys() != new.keys():
            raise ValueError("status_only_inputs")
        if {key for key in base if base[key] != new[key]} != {"STATUS"}:
            raise ValueError("status_only_delta")
    else:
        changed = ("PANEL_HTML", "PANEL_JS", "PANEL_CSS", "PANEL_CODE", "PANEL_NETCHECK",
                   *route_files)
        if replies:
            changed += (*POOL, "GUI_CATALOG")
        for key in changed:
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
    if routes:
        keys += (*ROUTES, "ROUTE_POLICY")
    if replies:
        keys += (*POOL, "POOL_REPLIES")
    if mobile:
        keys += ("MOBILE_GROUP",)
    if status_only or picker:
        keys += ("STATUS", "STATUS_COUNTS")
    if picker:
        keys += (*PICKER_FILES, "SUBSCRIPTION_PICKER")
    if panels is not None:
        keys += ("HIDDEN_SUBSCRIPTION",)
    elif any(line.startswith("RELEASE_HIDDEN_SUBSCRIPTION ") for line in lines):
        raise ValueError("panel_inputs")
    records = {key: series(key) for key in keys}
    for key, rows in records.items():
        if len(rows) != len(PHASES):
            raise ValueError(f"{key}_count")
    snapshots = Counter()
    for i, phase in enumerate(PHASES):
        upgraded = phase in UPGRADED_PHASES
        expected = new if upgraded else base
        modern = upgraded or status_only or picker
        scope = "TRUE" if modern else "ABSENT"
        checks = {key: f"SHA256={expected[key]}" for key in
                  (*WEB, *FILES, *route_files, *pool_files)}
        if routes:
            checks["ROUTE_POLICY"] = "R2" if modern else "V020"
        if replies:
            checks["POOL_REPLIES"] = "FRESH_ONLY" if modern else "V020"
        if mobile:
            checks["MOBILE_GROUP"] = "LOCKED" if modern else "V020"
        if picker:
            for label in PICKER_FILES:
                checks[label] = f"SHA256={expected[label]}"
            checks["SUBSCRIPTION_PICKER"] = "NUMBERED" if upgraded else "LEGACY"
        if panels is not None:
            checks["HIDDEN_SUBSCRIPTION"] = "FILTERED" if upgraded else "LEGACY"
        if status_only or picker:
            checks["STATUS"] = f"SHA256={expected['STATUS']}"
            allowed_counts = ("MATCH",) if upgraded else ("MATCH", "STALE")
            if records["STATUS_COUNTS"][i] not in {f"{phase} {value}" for value in allowed_counts}:
                raise ValueError(f"{phase}_STATUS_COUNTS")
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
    parser.add_argument("--selective-routes", action="store_true")
    parser.add_argument("--pool-replies", action="store_true")
    parser.add_argument("--mobile-group", action="store_true")
    delta = parser.add_mutually_exclusive_group()
    delta.add_argument("--subscription-picker", action="store_true",
                       help="check the subscription picker and status changes from R2")
    parser.add_argument("--subscription-sidebars", nargs=2, metavar=("OLD_SHA256", "NEW_SHA256"),
                        help="pin the two sidebar files for --subscription-picker")
    parser.add_argument("--subscription-panels", nargs=2, metavar=("OLD_SHA256", "NEW_SHA256"),
                        help="also require the hidden subscription fix and pin both panel files")
    delta.add_argument("--status-only", action="store_true",
                       help="require the R2 to R3 status.py change and both mobile policies")
    for label in ("baseline", "upgrade"):
        parser.add_argument(f"--{label}-sha256", required=True)
        parser.add_argument(f"--{label}-stamp", required=True)
    args = parser.parse_args(argv)
    mobile = args.mobile_group or args.status_only or args.subscription_picker
    replies = args.pool_replies or mobile
    routes = args.selective_routes or replies
    options = {"routes": routes, "replies": replies}
    try:
        options.update(status_only=args.status_only, picker=args.subscription_picker)
        verify_junit(args.log.parent, mobile=mobile, pinned_sidebars=bool(args.subscription_sidebars),
                     pinned_panels=bool(args.subscription_panels), **options)
        base = hashes(args.inputs / "baseline.tar.gz", args.baseline_sha256, **options)
        new = hashes(args.inputs / "upgrade.tar.gz", args.upgrade_sha256, **options)
        sidebars = tuple(args.subscription_sidebars) if args.subscription_sidebars else None
        panels = tuple(args.subscription_panels) if args.subscription_panels else None
        result = verify(args.log.read_text(encoding="utf-8").splitlines(), base, new,
                        args.baseline_stamp, args.upgrade_stamp, mobile=mobile,
                        sidebars=sidebars, panels=panels, **options)
    except (OSError, KeyError, ValueError, EOFError, tarfile.TarError, ParseError) as exc:
        reason = str(exc) if isinstance(exc, ValueError) and str(exc).isidentifier() else (
            type(exc).__name__
        )
        print(f"AUDIT=FAIL REASON={reason}")
        return 2
    size = len(PHASES)
    files = len(FILES) + (len(ROUTES) if routes else 0) + (len(POOL) if replies else 0)
    extra = f" ROUTE_POLICY={size}" if routes else ""
    if replies:
        extra += f" POOL_REPLIES={size} ARCHIVE_QT={sum(ARCHIVE_QT.values())}"
    if mobile:
        extra += f" MOBILE_GROUP={size}"
    if args.subscription_picker:
        files += len(PICKER_FILES)
        extra += f" SUBSCRIPTION_PICKER={size}"
        if sidebars:
            upgraded = len(UPGRADED_PHASES)
            extra += f" SIDEBAR_BASE={size - upgraded} SIDEBAR_UPGRADE={upgraded}"
        if panels:
            extra += f" HIDDEN_SUBSCRIPTION={size} PANEL_BASE={size - upgraded} PANEL_UPGRADE={upgraded}"
    if args.status_only or args.subscription_picker:
        files += 1
        extra += f" STATUS_COUNTS={size}"
    print(f"AUDIT=PASS PHASES={size} REJECTED={len(REJECTIONS)} HTTP={size * len(WEB)} "
          f"FILE_HASHES={size * files} PANEL_STATE={sum(result.values())} "
          f"EMPTY={result['EMPTY']} PRESERVED={result['PRESERVED']} NEXT_DAY={result['NEXT_DAY']}"
          f"{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
