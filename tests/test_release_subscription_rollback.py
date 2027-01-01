"""Contract for the isolated subscription UI install, rejection and restore trace."""

from pathlib import Path

import pytest

from docs.helpers import release_subscription_probe as probe
from docs.helpers import release_web_rollback as audit
from test_release_web_rollback import NEW, OLD, _log

ROOT = Path(__file__).resolve().parents[1]


def test_two_configured_sources_in_checkout():
    assert probe.observe(ROOT / "src/xgw", ROOT) == "NUMBERED"


def test_reject_foreign_catalog(tmp_path):
    with pytest.raises(AssertionError):
        probe.observe(ROOT / "src/xgw", tmp_path)


def test_hidden_source_is_filtered_in_checkout():
    assert probe.observe_hidden(ROOT / "src/xgw") == "FILTERED"


def test_reject_foreign_panel(tmp_path):
    with pytest.raises(AssertionError):
        probe.observe_hidden(tmp_path)


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("extra", "picker_delta"),
    ("partial", "picker_delta"),
    ("absent", "picker_inputs"),
    ("wrong_previous", "PREVIOUS_SUBSCRIPTION_PICKER"),
    ("old_picker", "UPGRADE_SUBSCRIPTION_PICKER"),
    ("lost_restore", "LOCAL_RESTORE_SUBSCRIPTION_PICKER"),
    ("missing", "SUBSCRIPTION_PICKER_count"),
    ("wrong_hash", "RESTORE_GUI_BACKEND"),
    ("stale", "UPGRADE_STATUS_COUNTS"),
    ("pinned", ""),
    ("wrong_base", "baseline_sidebar"),
    ("numbered_only", "upgrade_sidebar"),
    ("same_sidebar", "sidebar_inputs"),
    ("no_picker", "sidebar_inputs"),
    ("fresh_old", "FRESH_SIDEBAR"),
    ("upgrade_old", "UPGRADE_SIDEBAR"),
    ("restore_new", "RESTORE_SIDEBAR"),
    ("local_new", "LOCAL_RESTORE_SIDEBAR"),
    ("rejection_new", "REJECTED_SIDEBAR_SIDEBAR"),
    ("panel_pinned", ""),
    ("panel_wrong_base", "baseline_panel"),
    ("panel_old", "upgrade_panel"),
    ("panel_same", "panel_inputs"),
    ("panel_no_sidebar", "panel_inputs"),
    ("panel_missing", "HIDDEN_SUBSCRIPTION_count"),
    ("panel_stale", "UPGRADE_HIDDEN_SUBSCRIPTION"),
    ("panel_restore", "RESTORE_HIDDEN_SUBSCRIPTION"),
    ("panel_local", "LOCAL_RESTORE_PANEL_CODE"),
    ("panel_rejected", "REJECTED_SIDEBAR_PANEL_CODE"),
])
def test_subscription_release_trace(fault, reason):
    base = {key: "c" * 64 for key in audit.WEB | audit.FILES | audit.ROUTES | audit.POOL}
    base.update(dict.fromkeys(audit.PICKER_FILES, "a" * 64))
    base["STATUS"] = "d" * 64
    updated = {**base, **dict.fromkeys(audit.PICKER_DELTA, "b" * 64)}
    if fault.startswith("panel_"):
        updated["PANEL_CODE"] = "e" * 64
    lines = _log(base, updated)
    for phase in audit.PHASES:
        upgraded = phase in ("FRESH", "UPGRADE")
        if not upgraded:
            for tag, value in (("YOUTUBE_SCOPE", "SCOPE=TRUE MODE=off"),
                               ("ROUTE_POLICY", "R2"), ("POOL_REPLIES", "FRESH_ONLY")):
                index = next(i for i, line in enumerate(lines)
                             if line.startswith(f"RELEASE_{tag} {phase} "))
                lines[index] = f"RELEASE_{tag} {phase} {value}"
        counts = "MATCH" if upgraded else "STALE"
        mode = "NUMBERED" if upgraded else "LEGACY"
        lines.extend([f"RELEASE_STATUS_COUNTS {phase} {counts}",
                      f"RELEASE_MOBILE_GROUP {phase} LOCKED",
                      f"RELEASE_SUBSCRIPTION_PICKER {phase} {mode}"])
        if fault.startswith("panel_"):
            result = "FILTERED" if upgraded else "LEGACY"
            lines.append(f"RELEASE_HIDDEN_SUBSCRIPTION {phase} {result}")

    if fault == "extra":
        updated["PANEL_JS"] = "e" * 64
    elif fault == "partial":
        updated["GUI_PAGES"] = base["GUI_PAGES"]
    elif fault == "absent":
        del base["GUI_OVERVIEW"], updated["GUI_OVERVIEW"]
    elif fault in ("wrong_previous", "old_picker", "lost_restore"):
        phase = {"wrong_previous": "PREVIOUS", "old_picker": "UPGRADE",
                 "lost_restore": "LOCAL_RESTORE"}[fault]
        start = f"RELEASE_SUBSCRIPTION_PICKER {phase} "
        index = next(i for i, line in enumerate(lines) if line.startswith(start))
        lines[index] = start + ("LEGACY" if phase == "UPGRADE" else "NUMBERED")
    elif fault == "missing":
        lines.remove("RELEASE_SUBSCRIPTION_PICKER RESTORE LEGACY")
    elif fault == "wrong_hash":
        index = lines.index(f"RELEASE_GUI_BACKEND RESTORE SHA256={base['GUI_BACKEND']}")
        lines[index] = f"RELEASE_GUI_BACKEND RESTORE SHA256={updated['GUI_BACKEND']}"
    elif fault == "stale":
        index = lines.index("RELEASE_STATUS_COUNTS UPGRADE MATCH")
        lines[index] = "RELEASE_STATUS_COUNTS UPGRADE STALE"

    options = dict(routes=True, replies=True, mobile=True, picker=True)
    if fault.startswith("panel_"):
        options["sidebars"] = (base["SIDEBAR"], updated["SIDEBAR"])
        before, after = base["PANEL_CODE"], updated["PANEL_CODE"]
        if fault == "panel_wrong_base":
            before = "f" * 64
        elif fault == "panel_old":
            after = "f" * 64
        elif fault == "panel_same":
            after = before
        elif fault == "panel_no_sidebar":
            del options["sidebars"]
        elif fault == "panel_missing":
            lines.remove("RELEASE_HIDDEN_SUBSCRIPTION PREVIOUS LEGACY")
        elif fault == "panel_stale":
            lines[lines.index("RELEASE_HIDDEN_SUBSCRIPTION UPGRADE FILTERED")] = (
                "RELEASE_HIDDEN_SUBSCRIPTION UPGRADE LEGACY")
        elif fault == "panel_restore":
            lines[lines.index("RELEASE_HIDDEN_SUBSCRIPTION RESTORE LEGACY")] = (
                "RELEASE_HIDDEN_SUBSCRIPTION RESTORE FILTERED")
        elif fault in ("panel_local", "panel_rejected"):
            phase = "LOCAL_RESTORE" if fault == "panel_local" else "REJECTED_SIDEBAR"
            prefix = f"RELEASE_PANEL_CODE {phase} SHA256="
            lines[lines.index(prefix + before)] = prefix + after
        options["panels"] = (before, after)
    if fault in {"pinned", "wrong_base", "numbered_only", "same_sidebar", "no_picker"}:
        before, after = base["SIDEBAR"], updated["SIDEBAR"]
        if fault == "wrong_base":
            before = "e" * 64
        elif fault == "numbered_only":
            # The journal agrees with the intermediate release, but R5 was requested.
            after = "f" * 64
        elif fault == "same_sidebar":
            after = before
        elif fault == "no_picker":
            options["picker"] = False
        options["sidebars"] = (before, after)
    elif fault in {"fresh_old", "upgrade_old", "restore_new", "local_new", "rejection_new"}:
        phase = {"fresh_old": "FRESH", "upgrade_old": "UPGRADE", "restore_new": "RESTORE",
                 "local_new": "LOCAL_RESTORE", "rejection_new": "REJECTED_SIDEBAR"}[fault]
        start = f"RELEASE_SIDEBAR {phase} SHA256="
        index = next(i for i, line in enumerate(lines) if line.startswith(start))
        lines[index] = start + (base if phase in audit.UPGRADED_PHASES else updated)["SIDEBAR"]
        options["sidebars"] = (base["SIDEBAR"], updated["SIDEBAR"])
    if reason:
        with pytest.raises(ValueError, match=reason):
            audit.verify(lines, base, updated, OLD, NEW, **options)
    else:
        assert audit.verify(lines, base, updated, OLD, NEW, **options).total() == len(audit.PHASES)
