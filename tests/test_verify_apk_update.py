"""Validate the offline XGW APK update gate with deterministic SDK tool outputs."""

import re
import subprocess
from pathlib import Path

import pytest

from android import verify_apk_update as check

ANDROID_DIR = Path(__file__).resolve().parents[1] / "android"


def test_release_defaults_advance_beyond_historical_apk():
    build = (ANDROID_DIR / "app/build.gradle.kts").read_text(encoding="utf-8")
    match = re.search(r'gradleProperty\("xgw.versionCode"\)\.getOrElse\("(\d+)"\)', build)
    assert match and int(match[1]) > 8
    assert 'versionCode = xgwVersionCode' in build
    assert 'versionName = "0.2.0"' in build


def test_wrapper_uses_reviewed_distribution():
    wrapper = ANDROID_DIR / "gradle/wrapper/gradle-wrapper.properties"
    properties = dict(
        line.split("=", 1) for line in wrapper.read_text().splitlines() if "=" in line
    )
    assert properties["distributionUrl"].replace("\\:", ":") == (
        "https://services.gradle.org/distributions/gradle-9.6.1-bin.zip"
    )
    assert properties["distributionSha256Sum"] == (
        "9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14"
    )


def test_android_panel_bridge_contract():
    assets = ANDROID_DIR / "app/src/main/assets"
    page = (assets / "index.html").read_text(encoding="utf-8")
    assert re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', page) == ["app.js"]
    assert re.findall(r'<link\b[^>]*\bhref="([^"]+)"', page) == ["app.css"]
    assert "default-src 'none'" in page and "script-src 'self'" in page
    assert "frame-src 'none'" in page
    script = (assets / "app.js").read_text(encoding="utf-8")
    calls = re.findall(r'\bcall\("([^"]+)",\s*"([^"]+)"', script)
    assert set(calls) == {("GET", "/api/state"), ("POST", "/api/act")}


@pytest.mark.parametrize(("fault", "status", "result"), [
    (None, 0, "PASS"),
    ("same_version", 1, "REFUSED VERSION_CODE"),
    ("older_version", 1, "REFUSED VERSION_CODE"),
    ("higher_major", 0, "PASS"),
    ("debug_id", 1, "REFUSED PACKAGE"),
    ("both_foreign", 1, "REFUSED PACKAGE"),
    ("new_key", 1, "REFUSED CERTIFICATE"),
    ("expected_match", 0, "PASS"),
    ("expected_wrong", 1, "REFUSED EXPECTED_CERTIFICATE"),
    ("expected_invalid", 2, "ERROR"),
    ("expected_empty", 2, "ERROR"),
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
                   or (is_new and fault == "debug_id") else "net.xgw.android")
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
    argv = [str(previous), str(candidate)]
    anchors = {"expected_match": "A" * 64, "expected_wrong": "b" * 64,
               "expected_invalid": "z" * 64, "expected_empty": ""}
    if fault in anchors:
        argv.extend(["--expected-cert-sha256", anchors[fault]])
    assert check.main(argv) == status
    output = capsys.readouterr()
    assert f"APK_UPDATE={result}" in output.out + output.err
    if status == 0:
        assert b"->" in output.out.encode("ascii")
        assert ("expected_cert=matched" in output.out) == (fault == "expected_match")
    assert "private path" not in output.err
    if fault in {"expected_invalid", "expected_empty"}:
        assert not calls
        return
    assert calls[:3] == [
        ("apksigner", previous), ("apkanalyzer", previous), ("apksigner", candidate),
    ]
    if fault in {"bad_signature", "more_signers"}:
        assert len(calls) == 3
