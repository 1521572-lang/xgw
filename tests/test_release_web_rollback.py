"""Exercise the system log audit without starting the release stand."""

import hashlib
import io
import tarfile
import xml.etree.ElementTree as ET

import pytest

from docs.helpers import release_web_rollback as audit

OLD = "1" * 16
NEW = "2" * 16


def _archive(path, version, routes=False, replies=False):
    hashes = {}
    with tarfile.open(path, "w:gz") as archive:
        files = audit.WEB | audit.FILES | (audit.ROUTES if routes else {})
        if replies:
            files.update(audit.POOL)
        for label, name in files.items():
            contents = (name + version).encode()
            member = tarfile.TarInfo("xgw/" + name)
            member.size = len(contents)
            archive.addfile(member, io.BytesIO(contents))
            hashes[label] = hashlib.sha256(contents).hexdigest()
    return hashes


def _log(old, new):
    lines = [f"RELEASE_{name}" for name in audit.REQUIRED]
    for phase in audit.PHASES:
        upgrade = phase in {"FRESH", "UPGRADE"}
        stamp = NEW if upgrade else OLD
        scope = "TRUE" if upgrade else "ABSENT"
        marker = "EMPTY" if phase == "FRESH" else "PRESERVED"
        lines += [
            f"RELEASE_FILES {phase} MATCH=636 BUNDLE=MATCH DB=OK",
            f"RELEASE_GUI_STAMP {phase} {stamp}",
            f"RELEASE_YOUTUBE_SCOPE {phase} SCOPE={scope} MODE=off",
            f"RELEASE_PANEL_SNAPSHOT {phase} META={marker} PIN=EMPTY EVENTS=OK",
        ]
        for key, sha in (new if upgrade else old).items():
            lines.append(f"RELEASE_{key} {phase} SHA256={sha}")
        if "ROUTE_SELECTIVE" in old:
            lines.append(f"RELEASE_ROUTE_POLICY {phase} {'R2' if upgrade else 'V020'}")
        if "GUI_LISTING" in old:
            lines.append(f"RELEASE_POOL_REPLIES {phase} {'FRESH_ONLY' if upgrade else 'V020'}")
        if phase in audit.REJECTIONS:
            lines.append(f"RELEASE_INCOMPLETE_{audit.REJECTIONS[phase]}_REJECTED")
    return lines


@pytest.fixture
def rehearsal(tmp_path):
    return make_rehearsal(tmp_path)


def make_rehearsal(tmp_path, *, routes=False, replies=False):
    suite = ET.Element("testsuite")
    target = audit.TARGET | audit.ROUTE_TARGET if routes else audit.TARGET
    if replies:
        target = target | audit.POOL_TARGET
    for module, count in target.items():
        for i in range(count):
            ET.SubElement(suite, "testcase", classname=f"tests.{module}", name=f"test_{i}")
    ET.ElementTree(suite).write(tmp_path / "TARGET.xml")
    system = ET.Element("testsuite")
    ET.SubElement(system, "testcase", classname="tests.stand.test_machine",
                  name="test_release_archive_install_upgrade_and_restore")
    ET.ElementTree(system).write(tmp_path / "SYSTEM.xml")
    old = _archive(tmp_path / "baseline.tar.gz", OLD, routes, replies)
    new = _archive(tmp_path / "upgrade.tar.gz", NEW, routes, replies)
    return old, new, _log(old, new)


@pytest.mark.parametrize("fault", ["none", "digest", "midnight", "skip", "wrong_case", "missing"])
def test_log_and_archives(tmp_path, rehearsal, fault, capsys):
    _, _, lines = rehearsal
    log = tmp_path / "SYSTEM.log"
    text = "\n".join(lines)
    if fault == "midnight":
        text = text.replace("LOCAL_RESTORE META=PRESERVED", "LOCAL_RESTORE META=NEXT_DAY")
    if fault in ("skip", "wrong_case"):
        system = ET.parse(tmp_path / "SYSTEM.xml")
        case = system.getroot()[0]
        if fault == "skip":
            ET.SubElement(case, "skipped")
        else:
            case.set("name", "test_other")
        system.write(tmp_path / "SYSTEM.xml")
    elif fault == "missing":
        target = ET.parse(tmp_path / "TARGET.xml")
        target.getroot().remove(target.getroot()[0])
        target.write(tmp_path / "TARGET.xml")
    log.write_text(text)
    sha = audit.digest(tmp_path / "upgrade.tar.gz")
    rc = audit.main([
        "--inputs", str(tmp_path), "--log", str(log),
        "--baseline-sha256", audit.digest(tmp_path / "baseline.tar.gz"),
        "--upgrade-sha256", "0" * 64 if fault == "digest" else sha,
        "--baseline-stamp", OLD, "--upgrade-stamp", NEW,
    ])
    output = capsys.readouterr().out.strip()
    reasons = {"digest": "archive_digest", "skip": "SYSTEM_outcome",
               "wrong_case": "system_case", "missing": "target_cases"}
    if fault in reasons:
        assert rc == 2 and output == f"AUDIT=FAIL REASON={reasons[fault]}"
    else:
        assert rc == 0
        rollover = int(fault == "midnight")
        assert output == (
            "AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=208 PANEL_STATE=16 "
            f"EMPTY=1 PRESERVED={15 - rollover} NEXT_DAY={rollover}"
        )


@pytest.mark.parametrize("fault", [
    "stale_css", "stale_js", "stale_html", "missing", "extra", "reordered",
    "missing_rejection", "missing_removal", "stamp", "snapshot", "scope", "files",
    "unchanged_css", "same_stamp",
])
def test_invalid_rollback_evidence(rehearsal, fault):
    old, new, lines = rehearsal

    def find(prefix):
        return next(i for i, line in enumerate(lines) if line.startswith("RELEASE_" + prefix))

    if fault == "stale_css":
        lines[find("PANEL_CSS UPGRADE ")] = "RELEASE_PANEL_CSS UPGRADE SHA256=" + old["PANEL_CSS"]
    elif fault == "stale_js":
        lines[find("PANEL_JS RESTORE ")] = "RELEASE_PANEL_JS RESTORE SHA256=" + new["PANEL_JS"]
    elif fault == "stale_html":
        lines[find("PANEL_HTML REJECTED_PANEL_JS ")] = (
            "RELEASE_PANEL_HTML REJECTED_PANEL_JS SHA256=" + new["PANEL_HTML"]
        )
    elif fault == "missing":
        lines.pop(find("PANEL_CSS REJECTED_PANEL_CSS "))
    elif fault == "extra":
        lines.append("RELEASE_PANEL_JS LOCAL_RESTORE SHA256=unexpected")
    elif fault == "reordered":
        i, j = find("FILES FRESH "), find("FILES PREVIOUS ")
        lines[i], lines[j] = lines[j], lines[i]
    elif fault == "missing_rejection":
        lines.remove("RELEASE_INCOMPLETE_PANEL_JS_REJECTED")
    elif fault == "missing_removal":
        lines.remove("RELEASE_REMOVAL_OK")
    elif fault == "stamp":
        lines[find("GUI_STAMP LOCAL_RESTORE ")] = "RELEASE_GUI_STAMP LOCAL_RESTORE " + NEW
    elif fault == "snapshot":
        lines[find("PANEL_SNAPSHOT RESTORE ")] = (
            "RELEASE_PANEL_SNAPSHOT RESTORE META=EMPTY PIN=EMPTY EVENTS=OK"
        )
    elif fault == "scope":
        lines[find("YOUTUBE_SCOPE PREVIOUS ")] = (
            "RELEASE_YOUTUBE_SCOPE PREVIOUS SCOPE=TRUE MODE=off"
        )
    elif fault == "files":
        lines[find("FILES REJECTED ")] = "RELEASE_FILES REJECTED MATCH=635 BUNDLE=MATCH DB=OK"
    elif fault == "unchanged_css":
        new["PANEL_CSS"] = old["PANEL_CSS"]
        lines = _log(old, new)
    with pytest.raises(ValueError):
        audit.verify(lines, old, new, OLD, OLD if fault == "same_stamp" else NEW)
