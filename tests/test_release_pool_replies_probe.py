"""Verify the installed library probe and the extended archive audit contract."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from test_release_web_rollback import NEW, OLD, make_rehearsal

from docs.helpers import release_pool_replies_probe as probe
from docs.helpers import release_web_rollback as audit

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/xgw"


def test_replies_in_checkout():
    assert probe.observe(PACKAGE, ROOT) == "FRESH_ONLY"


@pytest.mark.parametrize("foreign", ["package", "desktop"])
def test_foreign_import(tmp_path, foreign):
    with pytest.raises(AssertionError):
        probe.observe(tmp_path if foreign == "package" else PACKAGE,
                      tmp_path if foreign == "desktop" else ROOT)


def test_different_sidebar_result_is_rejected(monkeypatch):
    from vpn_ui.xgw import catalog

    monkeypatch.setattr(catalog, "filtered", lambda *_args: [])
    with pytest.raises(AssertionError):
        probe.observe(PACKAGE, ROOT)


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("missing", "POOL_REPLIES_count"),
    ("duplicate", "POOL_REPLIES_count"),
    ("swapped", "FRESH_POOL_REPLIES"),
    ("upgrade", "UPGRADE_GUI_LISTING"),
    ("restore", "RESTORE_GUI_PAGES"),
    ("catalog", "LOCAL_RESTORE_GUI_CATALOG"),
    ("reject", "REJECTED_GUI_CATALOG_POOL_REPLIES"),
    ("local", "LOCAL_RESTORE_POOL_REPLIES"),
    ("no_routes", "ROUTE_POLICY_count"),
    ("no_option", "pool_replies_required"),
    ("target", "target_cases"),
    ("qt_skip", "ARCHIVE_QT_outcome"),
    ("qt_wrong", "archive_qt_cases"),
])
def test_pool_evidence(tmp_path, capsys, fault, reason):
    old, new, lines = make_rehearsal(tmp_path, routes=True, replies=True)
    suite = ET.Element("testsuite")
    for name, count in audit.ARCHIVE_QT.items():
        for i in range(count):
            ET.SubElement(suite, "testcase", classname="tests.test_gui_pool_replies",
                          name=f"{name}[{i}]" if count > 1 else name)
    if fault == "qt_skip":
        ET.SubElement(suite[0], "skipped")
    elif fault == "qt_wrong":
        suite[0].set("name", "test_other")
    ET.ElementTree(suite).write(tmp_path / "ARCHIVE_QT.xml")
    if fault == "target":
        tree = ET.parse(tmp_path / "TARGET.xml")
        tree.getroot().remove(tree.getroot()[-1])
        tree.write(tmp_path / "TARGET.xml")
    elif fault == "missing":
        lines.remove("RELEASE_POOL_REPLIES FRESH FRESH_ONLY")
    elif fault == "duplicate":
        lines.append("RELEASE_POOL_REPLIES UPGRADE FRESH_ONLY")
    elif fault == "swapped":
        a = lines.index("RELEASE_POOL_REPLIES FRESH FRESH_ONLY")
        b = lines.index("RELEASE_POOL_REPLIES UPGRADE FRESH_ONLY")
        lines[a], lines[b] = lines[b], lines[a]
    elif fault in ("upgrade", "restore", "catalog"):
        marker = {"upgrade": "GUI_LISTING UPGRADE", "restore": "GUI_PAGES RESTORE",
                  "catalog": "GUI_CATALOG LOCAL_RESTORE"}[fault]
        key = marker.split()[0]
        before, after = (new, old) if fault == "upgrade" else (old, new)
        index = lines.index(f"RELEASE_{marker} SHA256={before[key]}")
        lines[index] = f"RELEASE_{marker} SHA256={after[key]}"
    elif fault in ("reject", "local"):
        phase = "LOCAL_RESTORE" if fault == "local" else "REJECTED_GUI_CATALOG"
        index = lines.index(f"RELEASE_POOL_REPLIES {phase} V020")
        lines[index] = f"RELEASE_POOL_REPLIES {phase} FRESH_ONLY"
    elif fault == "no_routes":
        lines.remove("RELEASE_ROUTE_POLICY UPGRADE R2")
    elif fault == "no_option":
        with pytest.raises(ValueError, match=reason):
            audit.verify(lines, old, new, OLD, NEW, routes=True)
        return
    log = tmp_path / "SYSTEM.log"
    log.write_text("\n".join(lines))
    rc = audit.main([
        "--inputs", str(tmp_path), "--log", str(log), "--pool-replies",
        "--baseline-sha256", audit.digest(tmp_path / "baseline.tar.gz"),
        "--upgrade-sha256", audit.digest(tmp_path / "upgrade.tar.gz"),
        "--baseline-stamp", OLD, "--upgrade-stamp", NEW,
    ])
    result = capsys.readouterr().out.strip()
    if reason:
        assert rc == 2 and result == f"AUDIT=FAIL REASON={reason}"
    else:
        assert rc == 0
        assert result == (
            "AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272 PANEL_STATE=16 "
            "EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53"
        )
