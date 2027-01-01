import argparse
import json
import shutil
from uuid import uuid4

import pytest

from docs.helpers import noble_browser_recovery as recovery
from docs.helpers import subscription_browser_results as results


@pytest.fixture
def pinned(tmp_path, monkeypatch):
    root = tmp_path / "xgw-noble-browser-image.Abc12345"
    root.mkdir(mode=0o700)
    cache = root / "cache"
    cache.mkdir(mode=0o700)
    image = cache / "browser-base.qcow2"
    image.write_bytes(b"fixture")
    image.chmod(0o400)
    record = cache / "browser-base.json"
    record.write_text(json.dumps({"image_sha256": recovery.browser.digest(image)}))
    record.chmod(0o400)
    monkeypatch.setattr(recovery, "IMAGE", recovery.browser.digest(image))
    monkeypatch.setattr(recovery, "RECORD", recovery.browser.digest(record))
    return cache


def test_legacy_location_and_explicit_cache(tmp_path, pinned):
    assert recovery.locate(tmp_path) == pinned
    explicit = pinned.rename(tmp_path / "moved")
    assert recovery.locate(tmp_path) is None
    assert recovery.locate(tmp_path, explicit) == explicit


def test_missing_is_distinct_from_rejected(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(recovery.os, "geteuid", lambda: 1000)
    assert recovery.main(["locate", "--cache", str(tmp_path / "absent")]) == 77
    assert json.loads(capsys.readouterr().out) == {"origin": "MISSING"}
    with pytest.raises(SystemExit) as exc:
        recovery.main(["locate", "--cache", str(tmp_path)])
    assert exc.value.code == 1


@pytest.mark.parametrize("problem", ["record", "image", "link", "missing", "writable"])
def test_reject_partial_or_untrusted_pair(tmp_path, pinned, problem):
    image = pinned / "browser-base.qcow2"
    if problem in {"record", "image"}:
        path = pinned / "browser-base.json" if problem == "record" else image
        path.chmod(0o600)
        path.write_bytes(b"wrong")
        path.chmod(0o400)
    elif problem == "link":
        image.symlink_to(image.rename(tmp_path / "outside"))
    elif problem == "missing":
        image.unlink()
    else:
        image.chmod(0o600)
    with pytest.raises(ValueError, match="none matched"):
        recovery.locate(tmp_path)


def test_skip_partial_copy_but_never_override_explicit_choice(tmp_path, pinned):
    first = tmp_path / "xgw-noble-browser-image.00000000"
    first.mkdir(mode=0o700)
    bad = first / "cache"
    bad.mkdir(mode=0o700)
    assert recovery.locate(tmp_path) == pinned
    with pytest.raises(FileNotFoundError):
        recovery.locate(tmp_path, bad)


@pytest.mark.skipif(shutil.which("qemu-img") is None, reason="qemu-img is required")
def test_rebuild_uses_accepted_base_in_new_directory(tmp_path, monkeypatch):
    base = tmp_path / "base.qcow2"
    prepared = tmp_path / "prepared.qcow2"
    serial = tmp_path / "serial"
    cache = tmp_path / "sealed"
    browser = recovery.browser
    browser.qemu_image("create", "-f", "qcow2", base, "1M")
    browser.qemu_image("create", "-f", "qcow2", "-F", "qcow2", "-b", base, prepared)
    monkeypatch.setattr(recovery, "NOBLE", browser.digest(base))
    args = argparse.Namespace(
        action="seal", cache=cache, accepted=base, prepared=prepared, qemu_exit=0,
        serial_log=serial, browser_root="/var/tmp/xgw-browser.abc",
    )
    serial.write_text("not shut down\n")
    with pytest.raises(ValueError, match="shut down"):
        recovery.recover(args)
    assert not cache.exists()
    serial.write_text("reboot: Power down\n")
    record = recovery.recover(args)
    assert record["origin"] == "REBUILT"
    assert record["record_sha256"] == browser.digest(cache / browser.RECORD)
    assert record["image_sha256"] == browser.digest(cache / browser.CACHED_IMAGE)
    assert browser.digest(base) == recovery.NOBLE
    with pytest.raises(ValueError, match="new absolute"):
        recovery.recover(args)


def write_logs(directory, engine):
    boot = uuid4()
    (directory / "boot-id").write_text(f"{boot}\n")
    (directory / "delta.log").write_text("ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24\n")
    exits = ["DELTA RC=0"]
    for role, sha in results.ARCHIVES.items():
        exits.append(f"{role}-{engine} RC=0 seconds=73")
        (directory / f"{role}-{engine}.log").write_text(
            f"BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0 BOOT_ID={boot}\n"
            f"ARCHIVE=PASS SHA256={sha}\nMANIFEST=MATCH FILES=636\n"
            f"BROWSER={engine} VERSION={results.VERSIONS[engine]}\n"
            "SERVED_ASSETS=PASS FILES=8\nVIEWPORT=1280 RESULT=PASS\n"
            "SERVED_ASSETS=PASS FILES=8\nVIEWPORT=390 RESULT=PASS\n"
            "IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS\n"
            f"SUBSCRIPTION_UI=PASS ROLE={role} VIEW={engine}\n"
        )
    (directory / "rc.log").write_text("\n".join(exits) + "\n")
    return boot


@pytest.mark.parametrize("engine", ["firefox", "chromium"])
def test_verify_each_browser_pair(tmp_path, engine):
    boot = write_logs(tmp_path, engine)
    results.audit(tmp_path, engine, boot)
    with pytest.raises(ValueError, match="boot ID"):
        results.audit(tmp_path, engine, uuid4())


@pytest.mark.parametrize(("file", "before", "after"), [
    ("delta", "CHANGED=24", "CHANGED=25"),
    ("rc", "candidate-firefox RC=0", "candidate-firefox RC=1"),
    ("control-firefox", results.ARCHIVES["control"], results.ARCHIVES["candidate"]),
    ("control-firefox", "VERSION=162.0", "VERSION=161.0"),
    ("candidate-firefox", "FILES=636", "FILES=635"),
    ("candidate-firefox", "VIEWPORT=390", "VIEWPORT=1280"),
    ("candidate-firefox", "SERVED_ASSETS=PASS FILES=8\n", ""),
    ("candidate-firefox", "ROLE=candidate", "ROLE=control"),
    ("candidate-firefox", "NO_WRITES=PASS", "NO_WRITES=FAIL"),
])
def test_reject_incomplete_or_mixed_sessions(tmp_path, file, before, after):
    boot = write_logs(tmp_path, "firefox")
    path = tmp_path / (file + ".log")
    path.write_text(path.read_text().replace(before, after, 1))
    with pytest.raises(ValueError):
        results.audit(tmp_path, "firefox", boot)
