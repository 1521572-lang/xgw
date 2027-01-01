"""Check the installed-policy probe and the extended release log contract."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from test_release_web_rollback import NEW, OLD, make_rehearsal

from docs.helpers import release_selective_probe as probe
from docs.helpers import release_web_rollback as audit


def test_policy_in_checkout():
    assert probe.observe(Path(__file__).resolve().parents[1] / "src/xgw") == "R2"


def test_foreign_import_root_is_rejected(tmp_path):
    with pytest.raises(AssertionError):
        probe.observe(tmp_path)


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("missing", "ROUTE_POLICY_count"),
    ("duplicate", "ROUTE_POLICY_count"),
    ("upgrade", "UPGRADE_ROUTE_BUILDER"),
    ("restore", "RESTORE_ROUTE_SELECTIVE"),
    ("rejection", "REJECTED_PANEL_CSS_ROUTE_POLICY"),
    ("local", "LOCAL_RESTORE_ROUTE_POLICY"),
    ("target", "target_cases"),
])
def test_policy_evidence(tmp_path, capsys, fault, reason):
    old, new, lines = make_rehearsal(tmp_path, routes=True)
    if fault == "target":
        xml = ET.parse(tmp_path / "TARGET.xml")
        xml.getroot().remove(xml.getroot()[-1])
        xml.write(tmp_path / "TARGET.xml")
    elif fault == "missing":
        lines.remove("RELEASE_ROUTE_POLICY FRESH R2")
    elif fault == "duplicate":
        lines.append("RELEASE_ROUTE_POLICY UPGRADE R2")
    elif fault == "upgrade":
        i = lines.index("RELEASE_ROUTE_BUILDER UPGRADE SHA256=" + new["ROUTE_BUILDER"])
        lines[i] = "RELEASE_ROUTE_BUILDER UPGRADE SHA256=" + old["ROUTE_BUILDER"]
    elif fault == "restore":
        i = lines.index("RELEASE_ROUTE_SELECTIVE RESTORE SHA256=" + old["ROUTE_SELECTIVE"])
        lines[i] = "RELEASE_ROUTE_SELECTIVE RESTORE SHA256=" + new["ROUTE_SELECTIVE"]
    elif fault in ("rejection", "local"):
        phase = "LOCAL_RESTORE" if fault == "local" else "REJECTED_PANEL_CSS"
        i = lines.index(f"RELEASE_ROUTE_POLICY {phase} V020")
        lines[i] = f"RELEASE_ROUTE_POLICY {phase} R2"
    log = tmp_path / "SYSTEM.log"
    log.write_text("\n".join(lines))
    rc = audit.main([
        "--inputs", str(tmp_path), "--log", str(log), "--selective-routes",
        "--baseline-sha256", audit.digest(tmp_path / "baseline.tar.gz"),
        "--upgrade-sha256", audit.digest(tmp_path / "upgrade.tar.gz"),
        "--baseline-stamp", OLD, "--upgrade-stamp", NEW,
    ])
    output = capsys.readouterr().out.strip()
    if reason:
        assert rc == 2 and output == f"AUDIT=FAIL REASON={reason}"
    else:
        assert rc == 0
        assert "FILE_HASHES=240 PANEL_STATE=16" in output and output.endswith("ROUTE_POLICY=16")
        with pytest.raises(ValueError, match="selective_routes_required"):
            audit.verify(lines, old, new, OLD, NEW)
