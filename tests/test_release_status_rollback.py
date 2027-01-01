"""Verify the R2 to R3 audit without booting the disposable gateway."""

import pytest

from docs.helpers import release_web_rollback as audit
from test_release_web_rollback import NEW, OLD, _log


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("unchanged", "status_only_delta"),
    ("other_file", "status_only_delta"),
    ("stale", "UPGRADE_STATUS_COUNTS"),
    ("wrong_restore", "RESTORE_STATUS"),
    ("missing", "STATUS_COUNTS_count"),
])
def test_status_only_rollback(fault, reason):
    base = {key: "c" * 64 for key in audit.WEB | audit.FILES | audit.ROUTES | audit.POOL}
    base["STATUS"] = "a" * 64
    new = {**base, "STATUS": "b" * 64}
    lines = _log(base, new)
    for phase in audit.PHASES:
        upgraded = phase in ("FRESH", "UPGRADE")
        if not upgraded:
            for key, value in (("YOUTUBE_SCOPE", "SCOPE=TRUE MODE=off"),
                               ("ROUTE_POLICY", "R2"), ("POOL_REPLIES", "FRESH_ONLY")):
                index = next(i for i, line in enumerate(lines)
                             if line.startswith(f"RELEASE_{key} {phase} "))
                lines[index] = f"RELEASE_{key} {phase} {value}"
        counts = "MATCH" if upgraded else "STALE"
        lines.extend([f"RELEASE_STATUS_COUNTS {phase} {counts}",
                      f"RELEASE_MOBILE_GROUP {phase} LOCKED"])

    if fault == "unchanged":
        new["STATUS"] = base["STATUS"]
    elif fault == "other_file":
        new["PANEL_JS"] = "d" * 64
    elif fault == "stale":
        lines[lines.index("RELEASE_STATUS_COUNTS UPGRADE MATCH")] = (
            "RELEASE_STATUS_COUNTS UPGRADE STALE"
        )
    elif fault == "wrong_restore":
        index = lines.index(f"RELEASE_STATUS RESTORE SHA256={base['STATUS']}")
        lines[index] = f"RELEASE_STATUS RESTORE SHA256={new['STATUS']}"
    elif fault == "missing":
        lines.remove("RELEASE_STATUS_COUNTS LOCAL_RESTORE STALE")
    options = dict(routes=True, replies=True, mobile=True, status_only=True)
    if reason:
        with pytest.raises(ValueError, match=reason):
            audit.verify(lines, base, new, OLD, NEW, **options)
    else:
        assert audit.verify(lines, base, new, OLD, NEW, **options).total() == len(audit.PHASES)
