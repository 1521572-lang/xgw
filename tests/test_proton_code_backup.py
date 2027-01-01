"""Capture only the verified installed code and unit into a private rollback archive."""

import hashlib
import stat
import tarfile

import pytest

from docs.helpers import install_code_readiness as readiness
from docs.helpers import proton_code_backup as backup
from docs.helpers.proton_code_rehearsal import LAUNCHER, PACKAGING, UNIT

HISTORICAL_UNIT = "ca7bc7a9a5953c78b915b66702b4dbd0d111ca13"


@pytest.fixture()
def installed(tmp_path):
    baseline, root, output = (tmp_path / name for name in ("baseline", "root", "output"))
    output.mkdir(mode=0o700)
    sources = [(source / "example.txt", target / "example.txt", b"code\n")
               for source, target in readiness.LAYOUT]
    sources += [(readiness.EXAMPLE.name, readiness.EXAMPLE, b"[panel]\n"),
                ("packaging/xgw.service", PACKAGING / UNIT.name, b"[Service]\n"),
                ("packaging/xgw.service", UNIT, b"[Service]\n")]
    for source, target, content in sources:
        for path in (baseline / source, root / target):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    launcher = root / LAUNCHER
    launcher.parent.mkdir(parents=True)
    launcher.write_bytes(b"launcher\n")
    launcher.chmod(0o755)
    return baseline, root, output


def test_capture_writes_a_private_archive_and_recorded_checksum(installed):
    baseline, root, output = installed
    settings = root / "etc/xgw/config.toml"
    settings.parent.mkdir(parents=True)
    settings.write_text("private\n", encoding="utf-8")
    cache = root / readiness.PACKAGE / "__pycache__"
    cache.mkdir()
    (cache / "example.pyc").write_bytes(b"cache")

    result = backup.capture(baseline, root, output)
    archive = result / "current-payload.tar"
    checksum = result / "current-payload.tar.sha256"
    assert stat.S_IMODE(result.stat().st_mode) == 0o700
    assert all(stat.S_IMODE(path.stat().st_mode) == 0o600 for path in (archive, checksum))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert checksum.read_text() == f"{digest}  {archive.name}\n"
    with tarfile.open(archive, "r:") as content:
        assert all("__pycache__" not in name for name in content.getnames())
        assert settings.relative_to(root).as_posix() not in content.getnames()
        assert content.getmember(LAUNCHER.as_posix()).mode == 0o755
    backup.compare_backup(root, archive)


@pytest.mark.parametrize("drift", ["code", "unit"])
def test_capture_refuses_an_unexpected_installed_baseline(installed, drift):
    baseline, root, output = installed
    changed = readiness.PACKAGE / "example.txt" if drift == "code" else UNIT
    (root / changed).write_bytes(b"different\n")
    with pytest.raises(backup.live.WindowError, match=r"BASELINE.*MISMATCH"):
        backup.capture(baseline, root, output)
    assert not list(output.iterdir())


def test_capture_discards_archive_if_code_changes_during_verification(installed, monkeypatch):
    baseline, root, output = installed
    compare = backup.compare_backup

    def compare_then_change(prefix, archive):
        compare(prefix, archive)
        (prefix / readiness.PACKAGE / "example.txt").write_bytes(b"different\n")

    monkeypatch.setattr(backup, "compare_backup", compare_then_change)
    with pytest.raises(backup.live.WindowError, match="INSTALLED_BASELINE_CHANGED_DURING_BACKUP"):
        backup.capture(baseline, root, output)
    assert not list(output.iterdir())


def test_capture_separately_pins_an_installed_historical_unit(installed, monkeypatch):
    baseline, root, output = installed
    unit = root / UNIT
    historical = b"[Service]\nType=simple\n"
    unit.write_bytes(historical)
    monkeypatch.setitem(backup.UNIT_REVISIONS, HISTORICAL_UNIT,
                        hashlib.sha256(historical).hexdigest())

    with pytest.raises(backup.live.WindowError, match="BASELINE_UNIT_MISMATCH"):
        backup.capture(baseline, root, output)
    assert not list(output.iterdir())

    result = backup.capture(baseline, root, output, unit_revision=HISTORICAL_UNIT)
    with tarfile.open(result / "current-payload.tar", "r:") as content:
        assert content.extractfile(UNIT.as_posix()).read() == historical
    assert unit.read_bytes() == historical

    unit.write_bytes(historical + b"# changed\n")
    with pytest.raises(backup.live.WindowError, match="BASELINE_UNIT_MISMATCH"):
        backup.capture(baseline, root, output, unit_revision=HISTORICAL_UNIT)
    assert list(output.iterdir()) == [result]


def test_capture_rejects_archive_bytes_that_differ_from_the_original_snapshot(
    installed, monkeypatch,
):
    baseline, root, output = installed
    unit = root / UNIT
    original = unit.read_bytes()
    run = backup.live.run

    def run_with_transient_unit(argv, *, timeout):
        if "--create" not in argv:
            return run(argv, timeout=timeout)
        unit.write_bytes(original + b"# changed during capture\n")
        try:
            return run(argv, timeout=timeout)
        finally:
            unit.write_bytes(original)

    monkeypatch.setattr(backup.live, "run", run_with_transient_unit)
    with pytest.raises(backup.live.WindowError, match="CAPTURED_PAYLOAD_MISMATCH"):
        backup.capture(baseline, root, output)
    assert not list(output.iterdir())
