"""Contract for the isolated R2 to R4 install, rejection and restore trace."""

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
])
def test_subscription_release_trace(fault, reason):
    base = {key: "c" * 64 for key in audit.WEB | audit.FILES | audit.ROUTES | audit.POOL}
    base.update(dict.fromkeys(audit.PICKER_FILES, "a" * 64))
    base["STATUS"] = "d" * 64
    updated = {**base, **dict.fromkeys(audit.PICKER_DELTA, "b" * 64)}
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
    if reason:
        with pytest.raises(ValueError, match=reason):
            audit.verify(lines, base, updated, OLD, NEW, **options)
    else:
        assert audit.verify(lines, base, updated, OLD, NEW, **options).total() == len(audit.PHASES)
