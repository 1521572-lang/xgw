from pathlib import Path

import pytest

from docs.helpers import release_archive_gui as release


@pytest.mark.parametrize(("enabled", "focus_rc", "expected"), [
    (False, 0, 0), (True, 0, 0), (True, 77, 77), (True, 1, 1),
])
def test_server_focus_rehearsal_runs_from_installed_prefix(
    monkeypatch, tmp_path, enabled, focus_rc, expected,
):
    sidebar = Path("vpn_ui/xgw/sidebar.py")
    body = b"# exact release sidebar\n"
    phases = []

    def prepare(_archive, _checksum, unpacked):
        source = unpacked / "xgw" / sidebar
        source.parent.mkdir(parents=True)
        source.write_bytes(body)

    def stage(source, prefix, _env):
        installed = prefix / "opt/xgw/lib/xgw/_desktop" / sidebar
        installed.parent.mkdir(parents=True)
        installed.write_bytes((source / sidebar).read_bytes())

    def check(
        phase, platform, test, cases, prefix, checks, output, env, *, test_file=release.TEST_FILE,
    ):
        phases.append((phase, platform))
        assert (prefix / "opt/xgw/lib/xgw/_desktop" / sidebar).read_bytes() == body
        if phase.startswith("PACKED_SERVER_FOCUS"):
            assert test_file == release.SIDEBAR_TEST_FILE and (checks / test_file).is_file()
            assert test == "test_server_action_focus_after_refresh"
            assert cases == ("removed-tree", "empty-search", "session_unavailable-tree",
                             "updated-choose", "outside-outside")
            return focus_rc if platform == "xcb" else 0
        assert test_file == release.TEST_FILE
        assert (checks / release.SIDEBAR_TEST_FILE).is_file() == enabled
        return 0

    monkeypatch.setattr(release, "prepare_archive", prepare)
    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release, "check_gui", check)
    assert release.rehearse(tmp_path / "archive.tar.gz", "sum", tmp_path / "logs",
                            server_action_focus=enabled) == expected
    expected_phases = [("PACKED_DEGRADED", "offscreen"), ("PACKED_MOUSE_HANDOFF", "xcb")]
    if enabled:
        expected_phases.extend([
            ("PACKED_SERVER_FOCUS", "offscreen"), ("PACKED_SERVER_FOCUS_X11", "xcb"),
        ])
    assert phases == expected_phases


SUBSCRIPTION_MODULES = (
    ("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),
    ("vpn_ui/xgw/catalog.py", "installed catalog differs"),
    ("src/xgw/model.py", r"installed src/xgw/model\.py differs"),
    ("src/xgw/gui/listing.py", r"installed src/xgw/gui/listing\.py differs"),
    ("vpn_ui/xgw/backend.py", r"installed vpn_ui/xgw/backend\.py differs"),
)
SUBSCRIPTION_CHOICES = (
    ("PACKED_SUBSCRIPTION_COUNT",
     "test_subscription_picker_never_counts_enabled_rows_as_live", (), release.TEST_FILE),
    ("PACKED_SUBSCRIPTION_MAP",
     "test_subscription_map_tracks_fresh_replies_and_label_changes", (), release.TEST_FILE),
)
SUBSCRIPTION_INPUT = (
    *SUBSCRIPTION_CHOICES,
    ("PACKED_SUBSCRIPTION_PICKER",
     "test_subscription_picker_shows_both_catalogs_with_one_reply", (), release.TEST_FILE),
    ("PACKED_SUBSCRIPTION_INPUT",
     "test_subscription_input_reaches_second_catalog",
     ("live-keyboard", "live-mouse", "stale-keyboard",
      "stale-mouse", "unmeasured-keyboard", "unmeasured-mouse"), release.TEST_FILE),
)
SUBSCRIPTION_SWITCH = (
    *SUBSCRIPTION_INPUT,
    ("PACKED_SUBSCRIPTION_SWITCH",
     "test_other_subscription_switches_without_opening_popup",
     ("mouse", "keyboard"), release.TEST_FILE),
    ("PACKED_SUBSCRIPTION_IDENTITY",
     "test_other_subscription_tracks_identity_across_refresh",
     (), release.TEST_FILE),
    ("PACKED_SUBSCRIPTION_NAME",
     "test_other_subscription_fits_and_keeps_literal_name",
     (), release.TEST_FILE),
    ("PACKED_SUBSCRIPTION_DIRECTORY",
     "test_subscription_directory_distinguishes_mobile_only_from_hidden",
     (), release.TEST_FILE),
)


@pytest.mark.parametrize(("enabled", "xcb_rc", "expected"), [
    (False, 0, 0), (True, 0, 0), (True, 77, 77), (True, 1, 1),
])
def test_asset_handover_rehearsal_runs_from_installed_prefix(
    monkeypatch, tmp_path, enabled, xcb_rc, expected,
):
    phases = []
    files = {
        "vpn_ui/main_xgw.py": "_desktop/vpn_ui/main_xgw.py",
        "src/xgw/gui/proton-files.txt": "gui/proton-files.txt",
    }

    def prepare(_archive, _checksum, unpacked):
        for name in files:
            path = unpacked / "xgw" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")

    def stage(source, prefix, _env):
        for name, installed in files.items():
            path = prefix / "opt/xgw/lib/xgw" / installed
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((source / name).read_bytes())

    def check(
        phase, platform, test, cases, prefix, checks, output, env, *, test_file=release.TEST_FILE,
    ):
        phases.append((phase, platform))
        assert (checks / release.ASSET_TEST_FILE).is_file() == enabled
        if phase.startswith("PACKED_ASSET_HANDOVER"):
            assert test_file == release.ASSET_TEST_FILE
            assert test == "test_installed_asset_handover"
            assert cases == ("map", "icon", "illustration", "missing-icon")
            return xcb_rc if platform == "xcb" else 0
        assert test_file == release.TEST_FILE
        return 0

    monkeypatch.setattr(release, "prepare_archive", prepare)
    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release, "check_gui", check)
    assert release.rehearse(tmp_path / "archive.tar.gz", "sum", tmp_path / "logs",
                            asset_handover=enabled) == expected
    expected_phases = [("PACKED_DEGRADED", "offscreen"), ("PACKED_MOUSE_HANDOFF", "xcb")]
    if enabled:
        expected_phases.extend([("PACKED_ASSET_HANDOVER", "offscreen"),
                                ("PACKED_ASSET_HANDOVER_X11", "xcb")])
    assert phases == expected_phases


@pytest.mark.parametrize(("enabled", "xcb_rc", "expected"), [
    (False, 0, 0), (True, 0, 0), (True, 77, 77), (True, 1, 1), (True, 0, None),
])
@pytest.mark.parametrize(("option", "modules", "groups"), [
    pytest.param(
        "compact_server_focus",
        (("vpn_ui/xgw/window.py", r"installed vpn_ui/xgw/window\.py differs"),),
        (("PACKED_COMPACT_FOCUS", "test_compact_server_pane_restores_focus",
          ("expand", "search", "countries", "shortcut", "disabled-opener", "outside"),
          release.TEST_FILE),),
        id="compact",
    ),
    pytest.param(
        "recent_map_markers", (("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),),
        (("PACKED_RECENT_MAP", "test_map_markers_follow_visible_recent_servers",
          ("history", "search", "source", "new-session"), release.TEST_FILE),),
        id="recent",
    ),
    pytest.param(
        "subscription_choices", SUBSCRIPTION_MODULES, SUBSCRIPTION_CHOICES,
        id="subscription-choices",
    ),
    pytest.param(
        "subscription_input", SUBSCRIPTION_MODULES,
        SUBSCRIPTION_INPUT,
        id="subscription-input",
    ),
    pytest.param(
        "subscription_switch", SUBSCRIPTION_MODULES, SUBSCRIPTION_SWITCH,
        id="subscription-switch",
    ),
    pytest.param(
        "subscription_refresh", SUBSCRIPTION_MODULES,
        (
            *SUBSCRIPTION_SWITCH,
            ("PACKED_SUBSCRIPTION_PRESS", "test_other_subscription_refresh_during_press",
             tuple(f"{change}-{method}" for change in
                   ("details", "reorder", "replacement", "hidden", "third", "manual")
                   for method in ("mouse", "keyboard")), release.TEST_FILE),
            ("PACKED_SUBSCRIPTION_POPUP", "test_subscription_popup_refresh_during_choice",
             tuple(f"{change}-{method}" for change in
                   ("details", "reorder", "replacement", "hidden")
                   for method in ("mouse", "keyboard")), release.TEST_FILE),
        ),
        id="subscription-refresh",
    ),
    pytest.param(
        "source_refresh", (("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),),
        (
            ("PACKED_SOURCE_REFRESH", "test_source_metadata_refresh_keeps_rows_and_pending_source",
             ("subscriptions", "countries"), release.SIDEBAR_TEST_FILE),
            ("PACKED_SOURCE_STRUCTURE", "test_source_list_handles_structural_refresh",
             ("reorder", "remove"), release.SIDEBAR_TEST_FILE),
        ),
        id="source-refresh",
    ),
    pytest.param(
        "country_refresh", (("vpn_ui/xgw/locations.py", "installed locations module differs"),),
        (
            ("PACKED_COUNTRY_HEADING", "test_country_refresh_preserves_selected_heading",
             ("country", "unknown"), release.SIDEBAR_TEST_FILE),
            ("PACKED_COUNTRY_EXPANSION", "test_country_refresh_respects_expansion",
             ("same-active", "new-active"), release.SIDEBAR_TEST_FILE),
        ),
        id="country-refresh",
    ),
    pytest.param(
        "country_search", (("vpn_ui/xgw/locations.py", "installed locations module differs"),),
        (
            ("PACKED_COUNTRY_SEARCH", "test_country_search_restores_expansion",
             ("same-active", "new-active"), release.SIDEBAR_TEST_FILE),
            ("PACKED_COUNTRY_SEARCH_DEFAULTS", "test_country_search_starts_with_default_expansion",
             ("initial", "other-source"), release.SIDEBAR_TEST_FILE),
        ),
        id="country-search",
    ),
    pytest.param(
        "location_scroll", (("vpn_ui/xgw/locations.py", "installed locations module differs"),),
        (
            ("PACKED_LOCATION_SCROLL", "test_location_refresh_retains_first_visible_row",
             ("country-server", "country-heading", "recent-server"), release.SIDEBAR_TEST_FILE),
            ("PACKED_LOCATION_SCROLL_FALLBACK",
             "test_recent_refresh_keeps_newest_visible_or_falls_back",
             ("top", "removed"), release.SIDEBAR_TEST_FILE),
        ),
        id="location-scroll",
    ),
    pytest.param(
        "search_shortcut", (
            ("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),
            ("vpn_ui/xgw/window.py", r"installed vpn_ui/xgw/window\.py differs"),
        ),
        (("PACKED_SEARCH_SHORTCUT", "test_search_shortcut_reselects_current_query",
          ("wide-shortcut", "compact-shortcut", "compact-button"), release.TEST_FILE),),
        id="search-shortcut",
    ),
    pytest.param(
        "search_escape", (("vpn_ui/xgw/window.py", r"installed vpn_ui/xgw/window\.py differs"),),
        (("PACKED_SEARCH_ESCAPE", "test_search_escape_clears_only_focused_query",
          ("wide", "compact", "outside"), release.TEST_FILE),),
        id="search-escape",
    ),
    pytest.param(
        "search_results_focus", (("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),),
        (("PACKED_SEARCH_RESULTS_FOCUS", "test_search_down_focuses_first_result",
          ("countries", "compact", "subscriptions", "recent", "no-match", "empty"),
          release.TEST_FILE),),
        id="search-results-focus",
    ),
    pytest.param(
        "search_return_focus", (("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),),
        (
            ("PACKED_SEARCH_RETURN_FOCUS", "test_search_up_returns_focus_at_top_of_results",
             ("countries", "compact", "collapsed", "subscriptions", "recent"), release.TEST_FILE),
            ("PACKED_SEARCH_UNFILTERED",
             "test_search_up_leaves_unfiltered_tree_navigation_unchanged",
             ("countries", "subscriptions"), release.TEST_FILE),
            ("PACKED_SEARCH_EMPTY_REFRESH", "test_empty_search_result_focus_after_refresh",
             ("tree-subscriptions", "tree-countries", "outside-subscriptions", "outside-countries"),
             release.SIDEBAR_TEST_FILE),
        ),
        id="search-return-focus",
    ),
    pytest.param(
        "freepool_reply_latency", (
            ("vpn_ui/xgw/sidebar.py", "installed sidebar differs"),
            ("vpn_ui/xgw/catalog.py", "installed catalog differs"),
        ),
        (("PACKED_FREEPOOL_REPLY", "test_pool_sidebar_defaults_to_fresh_replies",
          (), release.TEST_FILE),),
        id="freepool-reply-latency",
    ),
    pytest.param(
        "youtube_selective",
        tuple((f"src/xgw/{name}", f"installed {name} differs") for name in (
            "gui/operations.py", "gui/zapret2.py", "ui/zapret2.css", "ui/zapret2.html",
            "ui/zapret2.js", "watch/zapret2_control.py", "watch/zapret2_management.py",
        )),
        (
            ("PACKED_YOUTUBE_PRIMARY",
             "test_zapret2_primary_keeps_vpn_and_separates_gateway_actions", (),
             "tests/test_gui_qt.py"),
            ("PACKED_YOUTUBE_PRESETS", "test_zapret2_youtube_presets_only_edit_the_draft",
             (), "tests/test_gui_qt.py"),
            ("PACKED_YOUTUBE_PREVIEW", "test_preview_renders_zapret2_on_open_and_refresh",
             ("dark", "light"), release.TEST_FILE),
        ),
        id="youtube-selective",
    ),
])
def test_gui_rehearsals_check_installed_modules(
    monkeypatch, tmp_path, enabled, xcb_rc, expected, option, modules, groups,
):
    body = b"# exact release module\n"
    phases = []
    drift = None

    def prepare(_archive, _checksum, unpacked):
        for module, _ in modules:
            source = unpacked / "xgw" / module
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(body)

    def installed_path(prefix, module):
        lib = prefix / "opt/xgw/lib"
        if module.startswith("src/"):
            return lib / module.removeprefix("src/")
        return lib / "xgw/_desktop" / module

    def stage(source, prefix, _env):
        for module, _ in modules:
            installed = installed_path(prefix, module)
            installed.parent.mkdir(parents=True, exist_ok=True)
            installed.write_bytes(
                b"# drift\n" if module == drift else (source / module).read_bytes(),
            )

    def check(phase, platform, test, selected, prefix, checks, output, env,
              *, test_file=release.TEST_FILE):
        phases.append((phase, platform))
        assert (checks / test_file).is_file()
        for name in ("tests/test_gui_qt.py", "tests/panel_demo.py", "tests/fake_tailscale.py",
                     "tests/test_zapret2_panel.py", "docs/helpers/gui_dashboard_demo.py"):
            assert (checks / name).is_file() == (enabled and option == "youtube_selective")
        assert not (checks / "src").exists() and not (checks / "vpn_ui").exists()
        assert (checks / release.SIDEBAR_TEST_FILE).is_file() == (
            enabled and any(path == release.SIDEBAR_TEST_FILE for _, _, _, path in groups)
        )
        if phase in ("PACKED_DEGRADED", "PACKED_MOUSE_HANDOFF"):
            assert test_file == release.TEST_FILE
            return 0
        for module, _ in modules:
            assert installed_path(prefix, module).read_bytes() == body
        stem = phase.removesuffix("_X11")
        expected_cases = {phase_stem: (node, cases, path)
                          for phase_stem, node, cases, path in groups}
        assert (test, selected, test_file) == expected_cases[stem]
        return xcb_rc if platform == "xcb" else 0

    monkeypatch.setattr(release, "prepare_archive", prepare)
    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release, "check_gui", check)
    archive = tmp_path / "archive.tar.gz"
    if expected is None:
        for module, diagnostic in modules:
            drift = module
            with pytest.raises(ValueError, match=diagnostic):
                release.rehearse(archive, "sum", tmp_path / Path(module).name, **{option: enabled})
        assert not phases
        return
    assert release.rehearse(archive, "sum", tmp_path / "logs", **{option: enabled}) == expected
    expected_phases = [("PACKED_DEGRADED", "offscreen"), ("PACKED_MOUSE_HANDOFF", "xcb")]
    if enabled:
        for suffix, platform in (("", "offscreen"), ("_X11", "xcb")):
            expected_phases.extend((f"{phase}{suffix}", platform) for phase, _, _, _ in groups)
    assert phases == expected_phases
