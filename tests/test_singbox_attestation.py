"""Validate the release preflight policy without network access or GitHub CLI."""

import subprocess

import pytest

from docs.helpers import verify_singbox_attestation as check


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
