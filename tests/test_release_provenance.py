"""Exercise the release verifier's policy without contacting GitHub."""

import hashlib
import importlib.util
from pathlib import Path
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "verify_release", ROOT / "packaging/verify_release.py",
)
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)
COMMIT = "a" * 40
REF = "refs/tags/v0.2.0"


def make_archive(path):
    data = b"release archive"
    path.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    path.with_name(path.name + ".sha256").write_text(f"{digest}  {path.name}\n", encoding="ascii")
    return path


@pytest.mark.parametrize("offline", [False, True])
def test_pins_workflow_source_and_offline_material(tmp_path, monkeypatch, offline):
    archive = make_archive(tmp_path / "archive with spaces.tar.gz")
    options = {}
    if offline:
        for argument in ("bundle", "trusted_root"):
            path = tmp_path / f"{argument}.jsonl"
            path.touch()
            options[argument] = path

    def run(command, **kwargs):
        assert command[:4] == ["gh", "attestation", "verify", str(archive)]
        assert kwargs["check"]
        assert kwargs["env"]["GH_HOST"] == "github.com"
        assert "GH_DEBUG" not in kwargs["env"]
        assert "--deny-self-hosted-runners" in command
        assert command[command.index("--format") + 1] == "json"
        pairs = {
            "--repo": "1521572-lang/xgw",
            "--signer-workflow": "1521572-lang/xgw/.github/workflows/linux-release-provenance.yml",
            "--signer-digest": COMMIT,
            "--source-digest": COMMIT,
            "--source-ref": REF,
            "--predicate-type": "https://slsa.dev/provenance/v1",
            "--jq": ".[].verificationResult.signature.certificate.sourceRepositoryIdentifier",
        }
        if offline:
            pairs.update({"--bundle": str(options["bundle"]),
                          "--custom-trusted-root": str(options["trusted_root"])})
        else:
            assert "--bundle" not in command
            assert "--custom-trusted-root" not in command
        for flag, value in pairs.items():
            assert command[command.index(flag) + 1] == value
        return subprocess.CompletedProcess(command, 0, stdout="1412608423\n")

    monkeypatch.setenv("GH_HOST", "example.invalid")
    monkeypatch.setenv("GH_DEBUG", "api")
    monkeypatch.setattr(release.subprocess, "run", run)
    release.verify(archive, commit=COMMIT, ref=REF, **options)


@pytest.mark.parametrize("output", ["", "null\n", "42\n", "1412608423\n42\n"])
def test_rejects_missing_or_different_repository_identifier(tmp_path, monkeypatch, output):
    archive = make_archive(tmp_path / "xgw.tar.gz")
    monkeypatch.setattr(release.subprocess, "run",
                        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, stdout=output))
    with pytest.raises(ValueError, match="ID"):
        release.verify(archive, commit=COMMIT, ref=REF)


@pytest.mark.parametrize(("commit", "ref", "offline"), [
    ("a" * 12, REF, {}),
    (COMMIT, "v0.2.0", {}),
    (COMMIT, "refs/heads/main", {}),
    (COMMIT, REF, {"bundle": Path("one.jsonl")}),
    (COMMIT, REF, {"trusted_root": Path("one.jsonl")}),
    (COMMIT, REF, {"bundle": Path("one.jsonl"), "trusted_root": Path("two.jsonl")}),
])
def test_invalid_inputs_fail_before_calling_gh(tmp_path, monkeypatch, commit, ref, offline):
    archive = make_archive(tmp_path / "xgw.tar.gz")

    def fail(*args, **kwargs):
        pytest.fail("invalid inputs reached GitHub CLI")

    monkeypatch.setattr(release.subprocess, "run", fail)
    with pytest.raises(ValueError):
        release.verify(archive, commit=commit, ref=ref, **offline)


def test_binary_checksum_record_with_spaces(tmp_path):
    archive = make_archive(tmp_path / "archive with spaces.tar.gz")
    checksum = tmp_path / "archive with spaces.tar.gz.sha256"
    record = checksum.read_bytes()
    checksum.write_bytes(record[:64].upper() + b" *" + record[66:])
    release.verify_checksum(archive)


@pytest.mark.parametrize("scenario", [
    "missing", "empty", "wrong-digest", "wrong-name", "extra-line",
    "invalid-hex", "changed-archive",
])
def test_bad_checksum_stops_before_gh(tmp_path, monkeypatch, capsys, scenario):
    archive = make_archive(tmp_path / "xgw.tar.gz")
    checksum = tmp_path / "xgw.tar.gz.sha256"
    record = checksum.read_bytes()
    if scenario == "missing":
        checksum.unlink()
    elif scenario == "empty":
        checksum.write_bytes(b"")
    elif scenario == "wrong-digest":
        checksum.write_bytes(b"0" * 64 + record[64:])
    elif scenario == "wrong-name":
        checksum.write_bytes(record.replace(b"xgw.tar.gz", b"other.tar.gz"))
    elif scenario == "extra-line":
        checksum.write_bytes(record + record)
    elif scenario == "invalid-hex":
        checksum.write_bytes(b"z" + record[1:])
    else:
        archive.write_bytes(b"changed")

    def fail(*args, **kwargs):
        pytest.fail("invalid checksum reached GitHub CLI")

    monkeypatch.setattr(release.subprocess, "run", fail)
    with pytest.raises(SystemExit) as result:
        release.main([str(archive), "--commit", COMMIT, "--ref", REF])
    assert result.value.code == 1
    output = capsys.readouterr()
    assert "SHA-256" in output.err
    assert not output.out


def test_cli_returns_failure_when_the_attestation_is_rejected(tmp_path, monkeypatch, capsys):
    archive = make_archive(tmp_path / "xgw.tar.gz")

    def reject(command, **kwargs):
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(release.subprocess, "run", reject)
    with pytest.raises(SystemExit) as result:
        release.main([str(archive), "--commit", COMMIT, "--ref", REF])
    assert result.value.code == 1
    assert not capsys.readouterr().out
