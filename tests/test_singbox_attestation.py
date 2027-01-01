"""Validate the release preflight policy without network access or GitHub CLI."""

import hashlib
import subprocess
from pathlib import Path

import pytest

from docs.helpers import verify_singbox_attestation as check
from xgw.config import SINGBOX_VERSION
from xgw.sbcore.binary import PINNED_VERSION, REVIEWED_SHA256


@pytest.mark.parametrize("failure", [None, "release", "attestation"])
def test_both_signed_proofs_are_required(tmp_path, monkeypatch, capsys, failure):
    archive = tmp_path / "sing-box-1.14.5-linux-amd64.tar.gz"
    archive.touch()
    calls = []

    def run(argv, *, env, check, timeout):
        assert check and timeout == 90
        assert env["GH_HOST"] == "github.com" and env["GH_PROMPT_DISABLED"] == "1"
        assert "GH_DEBUG" not in env
        calls.append(argv)
        if failure == argv[1]:
            raise subprocess.CalledProcessError(1, argv)

    monkeypatch.setenv("GH_HOST", "example.invalid")
    monkeypatch.setenv("GH_DEBUG", "api")
    monkeypatch.setattr(check.shutil, "which", lambda _: "/usr/bin/gh")
    monkeypatch.setattr(check.subprocess, "run", run)
    if failure is None:
        check.verify("1.14.5", archive)
        assert capsys.readouterr().out.splitlines() == ["RELEASE_TAG=PASS", "BUILD_PROVENANCE=PASS"]
    else:
        phase = "RELEASE_TAG" if failure == "release" else "BUILD_PROVENANCE"
        with pytest.raises(RuntimeError, match=f"{phase}=FAIL"):
            check.verify("1.14.5", archive)
        assert "BUILD_PROVENANCE=PASS" not in capsys.readouterr().out

    assert calls[0] == [
        "/usr/bin/gh", "release", "verify-asset", "v1.14.5", str(archive.resolve()),
        "--repo", "SagerNet/sing-box",
    ]
    if failure == "release":
        assert len(calls) == 1
    else:
        assert calls[1] == [
            "/usr/bin/gh", "attestation", "verify", str(archive.resolve()),
            "--repo", "SagerNet/sing-box",
            "--signer-workflow", "SagerNet/sing-box/.github/workflows/build.yml",
            "--source-ref", "refs/heads/stable",
            "--source-digest", "a6844a780ba173e189a018d0ac62df67cd50b8e9",
            "--deny-self-hosted-runners", "--predicate-type", "https://slsa.dev/provenance/v1",
        ]


def test_wrong_archive_or_missing_cli_cannot_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(check.shutil, "which", lambda _: None)
    wrong = tmp_path / "sing-box-1.14.5-linux-amd64.tar.gz"
    wrong.touch()
    with pytest.raises(ValueError, match="официального Linux-архива"):
        check.verify("1.14.3", wrong)
    valid = tmp_path / "sing-box-1.14.3-linux-arm64.tar.gz"
    valid.touch()
    with pytest.raises(RuntimeError, match="GitHub CLI"):
        check.verify("1.14.3", valid)


def test_pinned_singbox_is_in_the_preflight():
    assert {SINGBOX_VERSION, PINNED_VERSION} <= check.SOURCE_COMMITS.keys()


@pytest.mark.parametrize("arch", ["amd64", "arm64"])
def test_reviewed_release_checks_its_archive_before_both_attestations(
    tmp_path, monkeypatch, capsys, arch,
):
    version = "1.14.9"
    archive = tmp_path / f"sing-box-{version}-linux-{arch}.tar.gz"
    other_arch = "arm64" if arch == "amd64" else "amd64"
    commit = "45705f2fd5aaece9b64ee55802b5ec04e658c6a0"
    assert check.SOURCE_COMMITS[version] == commit
    pins = check.ARCHIVE_SHA256[version]
    assert pins[arch] != pins[other_arch]
    machine = "x86_64" if arch == "amd64" else "aarch64"
    assert pins[arch] == REVIEWED_SHA256[version][("linux", machine)]
    data = b"candidate fixture " + arch.encode()
    monkeypatch.setitem(pins, arch, hashlib.sha256(data).hexdigest())
    calls = []
    monkeypatch.setattr(check.shutil, "which", lambda _: "/usr/bin/gh")
    monkeypatch.setattr(check.subprocess, "run", lambda argv, **_: calls.append(argv))

    archive.write_bytes(b"candidate fixture " + other_arch.encode())
    with pytest.raises(ValueError, match="ARCHIVE_SHA256=FAIL"):
        check.verify(version, archive)
    assert not calls and not capsys.readouterr().out

    archive.write_bytes(data)
    monkeypatch.setattr(check.sys, "argv", ["verify_singbox_attestation.py", version, str(archive)])
    assert check.main() == 0
    assert capsys.readouterr().out.splitlines() == [
        "ARCHIVE_SHA256=PASS", "RELEASE_TAG=PASS", "BUILD_PROVENANCE=PASS",
    ]
    assert [argv[1] for argv in calls] == ["release", "attestation"]
    assert calls[0][3:5] == ["v1.14.9", str(archive.resolve())]
    assert calls[1][calls[1].index("--source-digest") + 1] == commit
    assert calls[1][calls[1].index("--source-ref") + 1] == "refs/heads/stable"


@pytest.mark.parametrize(("arch", "failed_phase"), [
    (None, None), (None, "download"), (None, "signature"), ("amd64", None), ("arm64", "download"),
])
def test_reviewed_archives_require_every_download_and_signature(
    monkeypatch, capsys, arch, failed_phase,
):
    downloads = []
    verified = []
    monkeypatch.setattr(check.shutil, "which", lambda _: "/usr/bin/gh")

    def download(argv, *, check, timeout):
        assert check and timeout == 370
        assert argv[:3] == ["curl", "-q", "--fail"]
        for flag, value in (("--proto", "=https"), ("--proto-redir", "=https"),
                            ("--max-time", "180"), ("--retry", "1"), ("--retry-max-time", "365")):
            assert argv[argv.index(flag) + 1] == value
        assert "--retry-all-errors" not in argv
        archive = Path(argv[argv.index("--output") + 1])
        downloads.append(archive)
        tag = "v" + archive.name.split("-")[2]
        assert argv[-1] == f"https://github.com/SagerNet/sing-box/releases/download/{tag}/{archive.name}"
        archive.write_bytes(b"fixture archive")
        if len(downloads) == 1 and failed_phase == "download":
            raise subprocess.CalledProcessError(22, argv)

    def verify(version, archive):
        assert archive.read_bytes() == b"fixture archive"
        assert archive.name.startswith(f"sing-box-{version}-")
        verified.append(archive)
        if archive == downloads[0] and failed_phase == "signature":
            raise RuntimeError("BUILD_PROVENANCE=FAIL (fixture)")

    monkeypatch.setattr(check.subprocess, "run", download)
    monkeypatch.setattr(check, "verify", verify)
    argv = ["verify_singbox_attestation.py", "--reviewed"]
    if arch is not None:
        argv += ["--arch", arch]
    monkeypatch.setattr(check.sys, "argv", argv)
    assert check.main() == int(failed_phase is not None)
    expected_arches = (arch,) if arch else ("amd64", "arm64")
    expected_versions = ("1.14.3", "1.14.5", "1.14.7", "1.14.9")
    assert [path.name for path in downloads] == [
        f"sing-box-{version}-linux-{architecture}.tar.gz"
        for version in expected_versions for architecture in expected_arches
    ]
    assert verified == (downloads[1:] if failed_phase == "download" else downloads)
    assert not any(archive.parent.exists() for archive in downloads)
    captured = capsys.readouterr()
    expected = "ATTESTATIONS=FAIL" if failed_phase else "ATTESTATIONS=PASS"
    assert captured.out.splitlines()[-1] == expected
    assert captured.err.count("ARCHIVE_FAIL") == int(failed_phase is not None)
