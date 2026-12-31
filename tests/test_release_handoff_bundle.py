"""Verify the handoff against a local Git history with no remote or gateway."""

import hashlib
import subprocess

import pytest

from docs.helpers import release_handoff_bundle as handoff


@pytest.fixture
def packet(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git = ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
           "-c", "commit.gpgSign=false", "-c", "core.autocrlf=false"]

    def run(*args):
        return subprocess.check_output([*git, *args], text=True).strip()

    run("init", "--quiet", "-b", "codex/fixture")
    source = tmp_path / "source"
    source.write_text("before\n")
    run("add", "source")
    run("commit", "--quiet", "-m", "baseline")
    source.write_text("after\n")
    run("commit", "--quiet", "-am", "candidate")
    candidate = run("rev-parse", "HEAD")
    ref = "refs/heads/codex/fixture"
    card = "docs/handoff/fixture.md"
    bundle = "docs/handoff/artifacts/fixture.bundle"
    (tmp_path / bundle).parent.mkdir(parents=True)
    (tmp_path / card).write_text("fixture\n")
    run("bundle", "create", bundle, ref, "^HEAD^")
    data = (tmp_path / bundle).read_bytes()
    run("add", card, bundle)
    run("commit", "--quiet", "-m", "task")
    options = {
        "task": run("rev-parse", "HEAD"),
        "card": card, "card_sha256": hashlib.sha256((tmp_path / card).read_bytes()).hexdigest(),
        "bundle": bundle, "bundle_sha256": hashlib.sha256(data).hexdigest(),
        "candidate": candidate, "ref": ref, "output": tmp_path / "code.bundle",
    }
    return options, data


def test_export_reads_the_pinned_commit_even_when_checkout_differs(packet, capsys):
    options, data = packet
    options["output"].parent.joinpath(options["card"]).write_text("changed\n")
    options["output"].parent.joinpath(options["bundle"]).unlink()
    argv = [
        arg for key, value in options.items()
        for arg in ("--" + key.replace("_", "-"), str(value))
    ]
    assert handoff.main(argv) == 0
    assert options["output"].read_bytes() == data
    assert capsys.readouterr().out.startswith("HANDOFF=PASS")


@pytest.mark.parametrize("key,value,reason", [
    ("task", "HEAD", "COMMIT_PIN_INVALID"),
    ("card", "docs/handoff/../other.md", "HANDOFF_PATH_INVALID"),
    ("bundle", "/tmp/other.bundle", "HANDOFF_PATH_INVALID"),
    ("card_sha256", "0" * 64, "CARD_SHA256_MISMATCH"),
    ("bundle_sha256", "0" * 64, "BUNDLE_SHA256_MISMATCH"),
    ("bundle_sha256", "short", "DIGEST_PIN_INVALID"),
    ("candidate", "0" * 40, "BUNDLE_HEAD_MISMATCH"),
    ("ref", "refs/heads/codex/other", "BUNDLE_HEAD_MISMATCH"),
])
def test_export_rejects_bad_binding_without_publishing(packet, key, value, reason):
    options, _ = packet
    options[key] = value
    with pytest.raises(ValueError, match=reason):
        handoff.export(**options)
    assert not options["output"].exists()


def test_missing_bundle_stops_before_verification(packet):
    options, _ = packet
    options["bundle"] = "docs/handoff/artifacts/missing.bundle"
    with pytest.raises(subprocess.CalledProcessError):
        handoff.export(**options)
    assert not options["output"].exists()


def test_invalid_bundle_with_matching_digest_is_not_exported(packet, monkeypatch):
    options, _ = packet
    data = b"invalid bundle"
    options["bundle_sha256"] = hashlib.sha256(data).hexdigest()
    git = handoff._git

    def replace_bundle(*args):
        if args == ("cat-file", "blob", f"{options['task']}:{options['bundle']}"):
            return data
        return git(*args)

    monkeypatch.setattr(handoff, "_git", replace_bundle)
    with pytest.raises(subprocess.CalledProcessError):
        handoff.export(**options)
    assert not options["output"].exists()


def test_existing_export_is_never_overwritten(packet):
    options, _ = packet
    options["output"].write_bytes(b"older handoff")
    with pytest.raises(FileExistsError):
        handoff.export(**options)
    assert options["output"].read_bytes() == b"older handoff"
