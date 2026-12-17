"""Exercise the offline metadata reader without vendor binaries or a Go installation."""

import hashlib
import io
import json
import stat
import subprocess
import tarfile
from pathlib import Path

import pytest

from docs.helpers import singbox_go_inventory as reader


@pytest.mark.parametrize(("version", "expected"), [
    ("go1.26.9", "below_bulletin_floor"),
    ("go1.26.11", "below_bulletin_floor"),
    ("go1.26.12", "meets_bulletin_floor"),
    ("go1.26.13", "meets_bulletin_floor"),
    ("go1.27.4", "below_bulletin_floor"),
    ("go1.27.5", "meets_bulletin_floor"),
    ("go1.28.0", "unknown"),
    ("go1.27rc1", "unknown"),
    ("go1.26", "unknown"),
    ("devel go1.27.5", "unknown"),
])
def test_december_bulletin_status(version, expected):
    assert reader.december_bulletin_status(version) == expected


@pytest.fixture
def reviewed_archive(tmp_path, monkeypatch):
    version = "1.14.9"
    arch = "arm64"
    archive = tmp_path / f"sing-box-{version}-linux-{arch}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        member = tarfile.TarInfo(f"sing-box-{version}-linux-{arch}/sing-box")
        member.mode = 0o755
        member.size = len(b"fixture")
        tar.addfile(member, io.BytesIO(b"fixture"))
    commit = reader.SOURCE_COMMITS[version]
    sha256 = hashlib.sha256(archive.read_bytes()).hexdigest()
    monkeypatch.setitem(reader.binary.REVIEWED_SHA256[version], ("linux", "aarch64"), sha256)
    return version, arch, archive, commit, sha256


def test_reader_checks_archive_and_invokes_only_go(reviewed_archive, monkeypatch):
    version, arch, archive, commit, sha256 = reviewed_archive
    observed = []

    def run(argv, *, check, capture_output, timeout, cwd, env):
        assert check and capture_output and timeout == 30
        assert env["GOTOOLCHAIN"] == "local" and env["GOFLAGS"] == ""
        assert argv[:4] == ["/test/go", "version", "-m", "-json"]
        target = Path(argv[4])
        observed.append(target)
        assert target.parent == Path(cwd)
        assert target.read_bytes() == b"fixture"
        assert not target.stat().st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        payload = {
            "Path": "github.com/sagernet/sing-box/cmd/sing-box",
            "GoVersion": "go1.26.11",
            "Settings": [
                {"Key": key, "Value": value}
                for key, value in {"GOOS": "linux", "GOARCH": arch, "vcs.revision": commit}.items()
            ],
        }
        return subprocess.CompletedProcess(argv, 0, stdout=json.dumps(payload).encode())

    monkeypatch.setenv("GOFLAGS", "-v")
    monkeypatch.setattr(reader.subprocess, "run", run)
    assert reader.inventory(Path("/test/go"), version, arch, archive) == {
        "sing_box_version": version,
        "architecture": arch,
        "archive_sha256": sha256,
        "source_commit": commit,
        "go_version": "go1.26.11",
        "december_bulletin_status": "below_bulletin_floor",
    }
    assert len(observed) == 1
    assert not observed[0].exists()


def test_reader_rejects_changed_archive_before_starting_go(reviewed_archive, monkeypatch):
    version, arch, archive, _, _ = reviewed_archive
    archive.write_bytes(b"changed")
    monkeypatch.setattr(reader.subprocess, "run", lambda *_, **__: pytest.fail("started Go"))
    with pytest.raises(ValueError, match="SHA-256"):
        reader.inventory(Path("/test/go"), version, arch, archive)


@pytest.mark.parametrize(("field", "value"), [
    ("GOOS", "darwin"),
    ("GOARCH", "amd64"),
    ("vcs.revision", "0" * 40),
])
def test_reader_rejects_inconsistent_metadata(reviewed_archive, monkeypatch, field, value):
    version, arch, archive, commit, _ = reviewed_archive
    settings = {"GOOS": "linux", "GOARCH": arch, "vcs.revision": commit}
    settings[field] = value
    payload = {
        "Path": "github.com/sagernet/sing-box/cmd/sing-box",
        "GoVersion": "go1.26.11",
        "Settings": [{"Key": key, "Value": setting} for key, setting in settings.items()],
    }
    monkeypatch.setattr(reader.subprocess, "run", lambda *_, **__: subprocess.CompletedProcess(
        [], 0, stdout=json.dumps(payload).encode(),
    ))
    with pytest.raises(ValueError, match=field):
        reader.inventory(Path("/test/go"), version, arch, archive)
