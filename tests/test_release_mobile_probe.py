"""Verify mobile group evidence for each install, rejected update and rollback."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from test_release_web_rollback import NEW, OLD, make_rehearsal

from docs.helpers import release_mobile_probe as probe
from docs.helpers import release_web_rollback as audit

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/xgw"


def test_mobile_group_in_checkout():
    assert probe.observe(PACKAGE, ROOT) == "LOCKED"


def test_foreign_desktop_is_rejected(tmp_path):
    with pytest.raises(AssertionError):
        probe.observe(PACKAGE, tmp_path)


def test_default_consent_is_rejected(monkeypatch):
    from xgw import config

    cfg = config.Config()
    cfg.managed.mobile_lists = True
    monkeypatch.setattr(config, "Config", lambda: cfg)
    with pytest.raises(AssertionError):
        probe.observe(PACKAGE, ROOT)


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("missing", "MOBILE_GROUP_count"),
    ("duplicate", "MOBILE_GROUP_count"),
    ("upgrade", "UPGRADE_MOBILE_GROUP"),
    ("rejection", "REJECTED_PANEL_CSS_MOBILE_GROUP"),
    ("restore", "LOCAL_RESTORE_MOBILE_GROUP"),
    ("without_flag", "mobile_group_required"),
])
def test_mobile_evidence(tmp_path, fault, reason):
    old, new, lines = make_rehearsal(tmp_path, routes=True, replies=True)
    for phase in audit.PHASES:
        policy = "LOCKED" if phase in ("FRESH", "UPGRADE") else "V020"
        lines.append(f"RELEASE_MOBILE_GROUP {phase} {policy}")
    if fault == "missing":
        lines.remove("RELEASE_MOBILE_GROUP FRESH LOCKED")
    elif fault == "duplicate":
        lines.append("RELEASE_MOBILE_GROUP UPGRADE LOCKED")
    elif fault in ("upgrade", "restore", "rejection"):
        phase = {"upgrade": "UPGRADE", "restore": "LOCAL_RESTORE",
                 "rejection": "REJECTED_PANEL_CSS"}[fault]
        previous, current = ("LOCKED", "V020") if fault == "upgrade" else ("V020", "LOCKED")
        index = lines.index(f"RELEASE_MOBILE_GROUP {phase} {previous}")
        lines[index] = f"RELEASE_MOBILE_GROUP {phase} {current}"

    options = dict(routes=True, replies=True, mobile=fault != "without_flag")
    if reason:
        with pytest.raises(ValueError, match=reason):
            audit.verify(lines, old, new, OLD, NEW, **options)
        return

    assert audit.verify(lines, old, new, OLD, NEW, **options).total() == len(audit.PHASES)
    target = ET.parse(tmp_path / "TARGET.xml")
    for i in range(audit.MOBILE_TARGET["test_release_mobile_probe"]):
        ET.SubElement(target.getroot(), "testcase", classname="tests.test_release_mobile_probe",
                      name=f"test_{i}")
    target.write(tmp_path / "TARGET.xml")
    suite = ET.Element("testsuite")
    for name, count in audit.ARCHIVE_QT.items():
        for i in range(count):
            ET.SubElement(suite, "testcase", classname="tests.test_gui_pool_replies",
                          name=f"{name}[{i}]")
    ET.ElementTree(suite).write(tmp_path / "ARCHIVE_QT.xml")
    audit.verify_junit(tmp_path, **options)
    with pytest.raises(ValueError, match="target_cases"):
        audit.verify_junit(tmp_path, routes=True, replies=True)
