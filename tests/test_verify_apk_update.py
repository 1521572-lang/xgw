"""Validate the offline XGW APK update gate with deterministic SDK tool outputs."""

import subprocess
from pathlib import Path

import pytest

from android import verify_apk_update as check


@pytest.mark.parametrize(("fault", "status", "result"), [
    (None, 0, "PASS"),
    ("same_version", 1, "REFUSED VERSION_CODE"),
    ("older_version", 1, "REFUSED VERSION_CODE"),
    ("higher_major", 0, "PASS"),
    ("debug_id", 1, "REFUSED PACKAGE"),
    ("both_foreign", 1, "REFUSED PACKAGE"),
    ("new_key", 1, "REFUSED CERTIFICATE"),
    ("more_signers", 2, "ERROR"),
    ("bad_signature", 2, "ERROR"),
    ("bad_manifest", 2, "ERROR"),
    ("split", 2, "ERROR"),
])
def test_apk_update_decision(tmp_path, monkeypatch, capsys, fault, status, result):
    previous, candidate = (tmp_path / name for name in ("old.apk", "new.apk"))
    previous.touch()
    candidate.touch()
    calls = []

    def sdk(argv, *, check, capture_output, text, encoding, timeout):
        assert check and capture_output and text and encoding == "utf-8" and timeout == 45
        name = Path(argv[-1])
        is_new = name == candidate
        calls.append((argv[0], name))
        if argv[0] == "apksigner":
            assert argv[1:3] == ["verify", "--print-certs"]
            if is_new and fault == "bad_signature":
                raise subprocess.CalledProcessError(1, argv, stderr="private path")
            digest = "B" * 64 if is_new and fault == "new_key" else "a" * 64
            output = f"Signer #1 certificate SHA-256 digest: {digest}\n"
            if is_new and fault == "more_signers":
                output += f"Signer #2 certificate SHA-256 digest: {'c' * 64}\n"
        else:
            assert argv[:3] == ["apkanalyzer", "manifest", "print"]
            app = ("net.xgw.android.dev" if fault == "both_foreign"
                   or is_new and fault == "debug_id" else "net.xgw.android")
            version = ({"same_version": 8, "older_version": 7, "higher_major": 1}
                       .get(fault, 9)) if is_new else 8
            extra = ''
            if is_new and fault == "higher_major":
                extra = 'android:versionCodeMajor="1"'
            if is_new and fault == "split":
                extra = 'split="config.arm64_v8a"'
            output = ('<manifest xmlns:android="http://schemas.android.com/apk/res/android" '
                      f'package="{app}" android:versionCode="{version}" {extra}>'
                      '<application /></manifest>')
            if is_new and fault == "bad_manifest":
                output = "<unreadable"
        return subprocess.CompletedProcess(argv, 0, output, "")

    monkeypatch.setattr(check.subprocess, "run", sdk)
    assert check.main([str(previous), str(candidate)]) == status
    output = capsys.readouterr()
    assert f"APK_UPDATE={result}" in output.out + output.err
    if status == 0:
        assert b"->" in output.out.encode("ascii")
    assert "private path" not in output.err
    assert calls[:3] == [("apksigner", previous), ("apkanalyzer", previous), ("apksigner", candidate)]
    if fault in {"bad_signature", "more_signers"}:
        assert len(calls) == 3
