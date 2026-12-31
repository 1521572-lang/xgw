"""Rehearse the accepted GUI tests against an exact Linux release archive."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from .acceptance_test_gate import read
from .gui_dashboard_prefix import stage

ROOT = Path(__file__).resolve().parents[2]
TEST_FILE = "tests/test_vpn_ui_dashboard.py"
INPUT_FILES = (TEST_FILE, "tests/conftest.py", "tests/fixtures/gui/state-work.json")
QT_TEST_FILE = "tests/test_gui_qt.py"
YOUTUBE_INPUTS = (
    QT_TEST_FILE, "tests/panel_demo.py", "tests/fake_tailscale.py",
    "tests/test_zapret2_panel.py", "docs/helpers/gui_dashboard_demo.py",
)
YOUTUBE_FILES = (
    "gui/operations.py", "gui/zapret2.py", "ui/zapret2.css", "ui/zapret2.html",
    "ui/zapret2.js", "watch/zapret2_control.py", "watch/zapret2_management.py",
)
SIDEBAR_TEST_FILE = "tests/test_vpn_ui_sidebar.py"
SIDEBAR_CASES = ("removed-tree", "empty-search", "session_unavailable-tree",
                 "updated-choose", "outside-outside")
ASSET_TEST_FILE = "docs/helpers/release_archive_asset_session.py"
ASSET_CASES = ("map", "icon", "illustration", "missing-icon")
COMPACT_CASES = ("expand", "search", "countries", "shortcut", "disabled-opener", "outside")
RECENT_MAP_CASES = ("history", "search", "source", "new-session")
X11_TOOLS = ("xvfb-run", "Xvfb", "xauth", "dbus-run-session")
TEST_DRIVER = """
import sys
from pathlib import Path

import pytest

lib, checks, junit, tests = map(Path, sys.argv[1:5])
desktop = lib / "xgw/_desktop"
sys.path[:0] = [str(lib), str(desktop)]

from vpn_ui.xgw import catalog, locations, overview, panels, sidebar, window
from xgw.gui import client

for module, root in ((client, lib / "xgw"), (catalog, desktop), (locations, desktop), (overview, desktop),
                     (panels, desktop), (sidebar, desktop), (window, desktop)):
    if not Path(module.__file__).resolve().is_relative_to(root):
        raise RuntimeError(f"Imported {module.__name__} outside the installed prefix")

if sys.argv[6].startswith("PACKED_SUBSCRIPTION_"):
    from vpn_ui.xgw import backend
    from xgw import model
    from xgw.gui import listing

    for module, relative in ((backend, "_desktop/vpn_ui/xgw/backend.py"),
                             (listing, "gui/listing.py"), (model, "model.py")):
        if Path(module.__file__).resolve() != lib / "xgw" / relative:
            raise RuntimeError(f"Imported {module.__name__} outside the installed prefix")

if sys.argv[6].startswith("PACKED_YOUTUBE_"):
    from xgw.gui import operations, zapret2
    from xgw.watch import zapret2_control, zapret2_management

    for module in (operations, zapret2, zapret2_control, zapret2_management):
        if not Path(module.__file__).resolve().is_relative_to(lib / "xgw"):
            raise RuntimeError(f"Imported {module.__name__} outside the installed prefix")
    # Only the staged fixtures and test modules are visible alongside the installed code.
    sys.path[2:2] = [str(checks), str(checks / "tests")]

print("IMPORTS=INSTALLED_PREFIX", flush=True)
options = []
if sys.argv[6].startswith("PACKED_SUBSCRIPTION_POPUP"):
    # Keep the choice and retry properties in the private JUnit report.
    options = ["-o", "junit_family=xunit1"]
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "-p", "no:cacheprovider", "--junitxml", str(junit), *options, f"{tests}::{sys.argv[5]}",
]))
"""


def prepare_archive(archive: Path, checksum: str, unpacked: Path) -> None:
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
            raise ValueError("archive SHA-256 differs from the accepted report")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:gz") as payload:
            payload.extractall(unpacked, filter="data")
    print(f"ARCHIVE=PASS SHA256={checksum}", flush=True)


def check_gui(
    phase: str, platform: str, test: str, cases: tuple[str, ...],
    prefix: Path, checks: Path, output: Path, env: dict[str, str],
    *, test_file: str = TEST_FILE,
) -> int:
    command = []
    if platform == "xcb":
        missing = [tool for tool in X11_TOOLS if not shutil.which(tool, path=env["PATH"])]
        if missing:
            print(f"{phase}=BLOCKED MISSING={','.join(missing)}", flush=True)
            return 77
        command = ["xvfb-run", "-a", "-s", "-screen 0 1280x800x24 -nolisten tcp",
                   "dbus-run-session", "--"]
    junit = output / f"{phase}.xml"
    command += [
        sys.executable, "-I", "-B", "-c", TEST_DRIVER, str(prefix / "opt/xgw/lib"),
        str(checks), str(junit), str(checks / test_file), test, phase,
    ]
    try:
        with (output / f"{phase}.log").open("w", encoding="utf-8") as log:
            result = subprocess.run(
                ["timeout", "-k", "5s", "120s", *command], cwd=checks,
                env={**env, "QT_QPA_PLATFORM": platform, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
                stdout=log, stderr=subprocess.STDOUT,
            )
        if result.returncode:
            raise ValueError(f"pytest exit {result.returncode}")
        report = read(junit, checks)
        expected = {f"{test}[{case}]" for case in cases} if cases else {test}
        passed = {key.partition("::")[2] for key, row in report.items()
                  if row["outcome"] == "passed"}
        if expected != passed or len(report) != len(expected):
            raise ValueError("JUnit does not contain exactly the expected passing cases")
    except (OSError, ParseError, ValueError) as exc:
        print(f"{phase}=FAIL {exc}", flush=True)
        return 1
    print(f"{phase}=PASS CASES={len(expected)}", flush=True)
    return 0


def rehearse(
    archive: Path, checksum: str, output: Path,
    *, server_action_focus: bool = False, asset_handover: bool = False,
    compact_server_focus: bool = False, recent_map_markers: bool = False,
    source_refresh: bool = False, country_refresh: bool = False, country_search: bool = False,
    location_scroll: bool = False, search_shortcut: bool = False, search_escape: bool = False,
    search_results_focus: bool = False, search_return_focus: bool = False,
    freepool_reply_latency: bool = False, youtube_selective: bool = False,
    subscription_choices: bool = False, subscription_input: bool = False,
    subscription_switch: bool = False, subscription_refresh: bool = False,
) -> int:
    output.mkdir(mode=0o700)
    with TemporaryDirectory(prefix="prefix-", dir=output) as temp:
        work = Path(temp)
        unpacked, prefix, checks = (work / name for name in ("unpacked", "prefix", "checks"))
        for directory in (unpacked, prefix, checks):
            directory.mkdir()
        prepare_archive(archive, checksum, unpacked)
        env = {"PATH": os.defpath, "LANG": "C.UTF-8", "XGW_UI_QT": "PyQt6"}
        for key in ("XDG_RUNTIME_DIR", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME",
                    "XDG_STATE_HOME"):
            directory = work / key
            directory.mkdir(mode=0o700)
            env[key] = str(directory)
        source = unpacked / "xgw"
        stage(source, prefix, {**env, "XGW_ROOT": str(prefix)})
        print("PREFIX=PASS", flush=True)
        inputs = list(INPUT_FILES)
        if youtube_selective:
            inputs.extend(YOUTUBE_INPUTS)
            for name in YOUTUBE_FILES:
                packed = (source / "src/xgw" / name).read_bytes()
                installed = prefix / "opt/xgw/lib/xgw" / name
                if not packed or installed.read_bytes() != packed:
                    raise ValueError(f"the installed {name} differs from the release archive")
            print(f"PACKED_YOUTUBE_BYTES=MATCH FILES={len(YOUTUBE_FILES)}", flush=True)
        check_locations = country_refresh or country_search or location_scroll
        check_switch = subscription_switch or subscription_refresh
        check_input = subscription_input or check_switch
        check_subscriptions = subscription_choices or check_input
        if server_action_focus or source_refresh or check_locations or search_return_focus:
            inputs.append(SIDEBAR_TEST_FILE)
        if (server_action_focus or recent_map_markers or source_refresh
                or search_shortcut or search_results_focus or search_return_focus
                or freepool_reply_latency or check_subscriptions):
            sidebar = Path("vpn_ui/xgw/sidebar.py")
            installed = prefix / "opt/xgw/lib/xgw/_desktop" / sidebar
            expected = (source / sidebar).read_bytes()
            if not expected or installed.read_bytes() != expected:
                raise ValueError("the installed sidebar differs from the release archive")
            print("PACKED_SIDEBAR_BYTES=MATCH", flush=True)
        if freepool_reply_latency or check_subscriptions:
            catalog = Path("vpn_ui/xgw/catalog.py")
            installed = prefix / "opt/xgw/lib/xgw/_desktop" / catalog
            expected = (source / catalog).read_bytes()
            if not expected or installed.read_bytes() != expected:
                raise ValueError("the installed catalog differs from the release archive")
            print("PACKED_CATALOG_BYTES=MATCH", flush=True)
        if check_subscriptions:
            lib = prefix / "opt/xgw/lib/xgw"
            for relative, installed in (
                ("src/xgw/model.py", lib / "model.py"),
                ("src/xgw/gui/listing.py", lib / "gui/listing.py"),
                ("vpn_ui/xgw/backend.py", lib / "_desktop/vpn_ui/xgw/backend.py"),
            ):
                packed = (source / relative).read_bytes()
                if not packed or installed.read_bytes() != packed:
                    raise ValueError(f"the installed {relative} differs from the release archive")
            print("PACKED_SUBSCRIPTION_BYTES=MATCH", flush=True)
        if check_locations:
            locations = Path("vpn_ui/xgw/locations.py")
            installed = prefix / "opt/xgw/lib/xgw/_desktop" / locations
            expected = (source / locations).read_bytes()
            if not expected or installed.read_bytes() != expected:
                raise ValueError("the installed locations module differs from the release archive")
            print("PACKED_LOCATIONS_BYTES=MATCH", flush=True)
        if asset_handover:
            inputs.append(ASSET_TEST_FILE)
            lib = prefix / "opt/xgw/lib/xgw"
            for relative, installed in (
                ("vpn_ui/main_xgw.py", lib / "_desktop/vpn_ui/main_xgw.py"),
                ("src/xgw/gui/proton-files.txt", lib / "gui/proton-files.txt"),
            ):
                packed = (source / relative).read_bytes()
                if not packed or installed.read_bytes() != packed:
                    raise ValueError(f"the installed {relative} differs from the release archive")
            print("PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH", flush=True)
        if compact_server_focus or search_shortcut or search_escape:
            window = Path("vpn_ui/xgw/window.py")
            installed = prefix / "opt/xgw/lib/xgw/_desktop" / window
            expected = (source / window).read_bytes()
            if not expected or installed.read_bytes() != expected:
                raise ValueError(f"the installed {window} differs from the release archive")
            print("PACKED_WINDOW_BYTES=MATCH", flush=True)
        for name in inputs:
            target = checks / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        status = check_gui(
            "PACKED_DEGRADED", "offscreen", "test_degraded_gateway_exposes_member_probe_counts",
            ("known", "pending", "no-results", "invalid-members"), prefix, checks, output, env,
        )
        mouse = check_gui(
            "PACKED_MOUSE_HANDOFF", "xcb", "test_f1_tooltip_yields_to_mouse_help",
            ("same", "other", "empty"), prefix, checks, output, env,
        )
        outcomes = [status, mouse]
        if server_action_focus:
            for phase, platform in (("PACKED_SERVER_FOCUS", "offscreen"), ("PACKED_SERVER_FOCUS_X11", "xcb")):
                outcomes.append(check_gui(
                    phase, platform, "test_server_action_focus_after_refresh", SIDEBAR_CASES,
                    prefix, checks, output, env, test_file=SIDEBAR_TEST_FILE,
                ))
        if asset_handover:
            for phase, platform in (("PACKED_ASSET_HANDOVER", "offscreen"),
                                    ("PACKED_ASSET_HANDOVER_X11", "xcb")):
                outcomes.append(check_gui(
                    phase, platform, "test_installed_asset_handover", ASSET_CASES,
                    prefix, checks, output, env, test_file=ASSET_TEST_FILE,
                ))
        if compact_server_focus:
            for phase, platform in (("PACKED_COMPACT_FOCUS", "offscreen"),
                                    ("PACKED_COMPACT_FOCUS_X11", "xcb")):
                outcomes.append(check_gui(
                    phase, platform, "test_compact_server_pane_restores_focus", COMPACT_CASES,
                    prefix, checks, output, env,
                ))
        if recent_map_markers:
            for phase, platform in (("PACKED_RECENT_MAP", "offscreen"),
                                    ("PACKED_RECENT_MAP_X11", "xcb")):
                outcomes.append(check_gui(
                    phase, platform, "test_map_markers_follow_visible_recent_servers",
                    RECENT_MAP_CASES, prefix, checks, output, env,
                ))
        if check_subscriptions:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_SUBSCRIPTION_COUNT{suffix}", platform,
                    "test_subscription_picker_never_counts_enabled_rows_as_live", (),
                    prefix, checks, output, env,
                ))
                outcomes.append(check_gui(
                    f"PACKED_SUBSCRIPTION_MAP{suffix}", platform,
                    "test_subscription_map_tracks_fresh_replies_and_label_changes", (),
                    prefix, checks, output, env,
                ))
                if check_input:
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_PICKER{suffix}", platform,
                        "test_subscription_picker_shows_both_catalogs_with_one_reply", (),
                        prefix, checks, output, env,
                    ))
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_INPUT{suffix}", platform,
                        "test_subscription_input_reaches_second_catalog",
                        ("live-keyboard", "live-mouse", "stale-keyboard",
                         "stale-mouse", "unmeasured-keyboard", "unmeasured-mouse"),
                        prefix, checks, output, env,
                    ))
                if check_switch:
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_SWITCH{suffix}", platform,
                        "test_other_subscription_switches_without_opening_popup", ("mouse", "keyboard"),
                        prefix, checks, output, env,
                    ))
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_IDENTITY{suffix}", platform,
                        "test_other_subscription_tracks_identity_across_refresh", (),
                        prefix, checks, output, env,
                    ))
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_NAME{suffix}", platform,
                        "test_other_subscription_fits_and_keeps_literal_name", (),
                        prefix, checks, output, env,
                    ))
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_DIRECTORY{suffix}", platform,
                        "test_subscription_directory_distinguishes_mobile_only_from_hidden", (),
                        prefix, checks, output, env,
                    ))
                if subscription_refresh:
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_PRESS{suffix}", platform,
                        "test_other_subscription_refresh_during_press",
                        ("details-mouse", "details-keyboard", "reorder-mouse", "reorder-keyboard",
                         "replacement-mouse", "replacement-keyboard", "hidden-mouse", "hidden-keyboard",
                         "third-mouse", "third-keyboard", "manual-mouse", "manual-keyboard"),
                        prefix, checks, output, env,
                    ))
                    outcomes.append(check_gui(
                        f"PACKED_SUBSCRIPTION_POPUP{suffix}", platform,
                        "test_subscription_popup_refresh_during_choice",
                        ("details-mouse", "details-keyboard", "reorder-mouse", "reorder-keyboard",
                         "replacement-mouse", "replacement-keyboard", "hidden-mouse", "hidden-keyboard"),
                        prefix, checks, output, env,
                    ))
        if source_refresh:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_SOURCE_REFRESH{suffix}", platform,
                    "test_source_metadata_refresh_keeps_rows_and_pending_source",
                    ("subscriptions", "countries"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
                outcomes.append(check_gui(
                    f"PACKED_SOURCE_STRUCTURE{suffix}", platform,
                    "test_source_list_handles_structural_refresh",
                    ("reorder", "remove"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
        if country_refresh:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_COUNTRY_HEADING{suffix}", platform,
                    "test_country_refresh_preserves_selected_heading",
                    ("country", "unknown"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
                outcomes.append(check_gui(
                    f"PACKED_COUNTRY_EXPANSION{suffix}", platform,
                    "test_country_refresh_respects_expansion",
                    ("same-active", "new-active"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
        if country_search:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_COUNTRY_SEARCH{suffix}", platform,
                    "test_country_search_restores_expansion",
                    ("same-active", "new-active"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
                outcomes.append(check_gui(
                    f"PACKED_COUNTRY_SEARCH_DEFAULTS{suffix}", platform,
                    "test_country_search_starts_with_default_expansion",
                    ("initial", "other-source"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
        if location_scroll:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_LOCATION_SCROLL{suffix}", platform,
                    "test_location_refresh_retains_first_visible_row",
                    ("country-server", "country-heading", "recent-server"),
                    prefix, checks, output, env, test_file=SIDEBAR_TEST_FILE,
                ))
                outcomes.append(check_gui(
                    f"PACKED_LOCATION_SCROLL_FALLBACK{suffix}", platform,
                    "test_recent_refresh_keeps_newest_visible_or_falls_back",
                    ("top", "removed"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
        if search_shortcut:
            for phase, platform in (("PACKED_SEARCH_SHORTCUT", "offscreen"),
                                    ("PACKED_SEARCH_SHORTCUT_X11", "xcb")):
                outcomes.append(check_gui(
                    phase, platform, "test_search_shortcut_reselects_current_query",
                    ("wide-shortcut", "compact-shortcut", "compact-button"),
                    prefix, checks, output, env,
                ))
        if search_escape:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_SEARCH_ESCAPE{suffix}", platform, "test_search_escape_clears_only_focused_query",
                    ("wide", "compact", "outside"), prefix, checks, output, env,
                ))
        if search_results_focus:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_SEARCH_RESULTS_FOCUS{suffix}", platform, "test_search_down_focuses_first_result",
                    ("countries", "compact", "subscriptions", "recent", "no-match", "empty"),
                    prefix, checks, output, env,
                ))
        if search_return_focus:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_SEARCH_RETURN_FOCUS{suffix}", platform,
                    "test_search_up_returns_focus_at_top_of_results",
                    ("countries", "compact", "collapsed", "subscriptions", "recent"),
                    prefix, checks, output, env,
                ))
                outcomes.append(check_gui(
                    f"PACKED_SEARCH_UNFILTERED{suffix}", platform,
                    "test_search_up_leaves_unfiltered_tree_navigation_unchanged",
                    ("countries", "subscriptions"), prefix, checks, output, env,
                ))
                outcomes.append(check_gui(
                    f"PACKED_SEARCH_EMPTY_REFRESH{suffix}", platform,
                    "test_empty_search_result_focus_after_refresh",
                    ("tree-subscriptions", "tree-countries", "outside-subscriptions",
                     "outside-countries"), prefix, checks, output, env,
                    test_file=SIDEBAR_TEST_FILE,
                ))
        if freepool_reply_latency:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_FREEPOOL_REPLY{suffix}", platform,
                    "test_pool_sidebar_defaults_to_fresh_replies", (), prefix, checks, output, env,
                ))
        if youtube_selective:
            for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
                outcomes.append(check_gui(
                    f"PACKED_YOUTUBE_PRIMARY{suffix}", platform,
                    "test_zapret2_primary_keeps_vpn_and_separates_gateway_actions", (),
                    prefix, checks, output, env, test_file=QT_TEST_FILE,
                ))
                outcomes.append(check_gui(
                    f"PACKED_YOUTUBE_PRESETS{suffix}", platform,
                    "test_zapret2_youtube_presets_only_edit_the_draft", (),
                    prefix, checks, output, env, test_file=QT_TEST_FILE,
                ))
                outcomes.append(check_gui(
                    f"PACKED_YOUTUBE_PREVIEW{suffix}", platform,
                    "test_preview_renders_zapret2_on_open_and_refresh", ("dark", "light"),
                    prefix, checks, output, env,
                ))
    return 1 if 1 in outcomes else max(outcomes)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path,
                        help="new directory for logs and JUnit")
    parser.add_argument("--server-action-focus", action="store_true",
                        help="Also verify server action focus from the installed Qt sidebar")
    parser.add_argument("--asset-handover", action="store_true",
                        help="Also verify Qt instance replacement after installed assets change")
    parser.add_argument("--compact-server-focus", action="store_true",
                        help="Also verify keyboard focus in the installed compact Qt server pane")
    parser.add_argument("--recent-map-markers", action="store_true",
                        help="Also compare installed Qt map markers with recent server rows")
    parser.add_argument("--subscription-choices", action="store_true",
                        help="Verify installed Qt counts and map as scans expire and labels change")
    parser.add_argument("--subscription-input", action="store_true",
                        help="Also verify the second subscription by mouse and keyboard in both Qt backends")
    parser.add_argument("--subscription-switch", action="store_true",
                        help="Include subscription input and the closed picker in both Qt backends")
    parser.add_argument("--subscription-refresh", action="store_true",
                        help="Include subscription switching, pending choices and retries during refresh")
    parser.add_argument("--source-refresh", action="store_true",
                        help="Also verify source selection during refresh in the installed Qt sidebar")
    parser.add_argument("--country-refresh", action="store_true",
                        help="Also verify country selection and expansion during refresh")
    parser.add_argument("--country-search", action="store_true",
                        help="Also verify restoration of country groups after clearing search")
    parser.add_argument("--location-scroll", action="store_true",
                        help="Also verify scroll position after country and recent lists refresh")
    parser.add_argument("--search-shortcut", action="store_true",
                        help="Also verify replacing the current query with Ctrl+F")
    parser.add_argument("--search-escape", action="store_true",
                        help="Also verify Escape and focus in the installed Qt server search")
    parser.add_argument("--search-results-focus", action="store_true",
                        help="Also verify moving focus to installed Qt search results with Down Arrow")
    parser.add_argument("--search-return-focus", action="store_true",
                        help="Also verify returning focus to search and empty-result refresh")
    parser.add_argument("--freepool-reply-latency", action="store_true",
                        help="Also verify recent FreePool replies and latency in the installed Qt UI")
    parser.add_argument("--youtube-selective", action="store_true",
                        help="Also verify packed YouTube and VPN controls, themes and web assets")
    args = parser.parse_args()
    try:
        result = rehearse(args.archive.resolve(), args.sha256, args.output.absolute(),
                          server_action_focus=args.server_action_focus,
                          asset_handover=args.asset_handover,
                          compact_server_focus=args.compact_server_focus,
                          recent_map_markers=args.recent_map_markers,
                          subscription_choices=args.subscription_choices,
                          subscription_input=args.subscription_input,
                          subscription_switch=args.subscription_switch,
                          subscription_refresh=args.subscription_refresh,
                          source_refresh=args.source_refresh,
                          country_refresh=args.country_refresh,
                          country_search=args.country_search,
                          location_scroll=args.location_scroll,
                          search_shortcut=args.search_shortcut,
                          search_escape=args.search_escape,
                          search_results_focus=args.search_results_focus,
                          search_return_focus=args.search_return_focus,
                          freepool_reply_latency=args.freepool_reply_latency,
                          youtube_selective=args.youtube_selective)
    except (OSError, ValueError, tarfile.TarError, subprocess.SubprocessError) as exc:
        print(f"PACKED_GUI=FAIL {exc}", flush=True)
        return 1
    state = {0: "PASS", 1: "FAIL", 77: "BLOCKED"}[result]
    print(f"PACKED_GUI={state}", flush=True)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
