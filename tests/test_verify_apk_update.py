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


@pytest.fixture
def release_pair(tmp_path, monkeypatch):
    previous, candidate = tmp_path / "old.apk", tmp_path / "new.apk"
    previous.touch()
    candidate.touch()
    digest = "d" * 64

    def setup(version, application, major=0):
        def read(argv, label, description):
            if argv[0] == "apksigner":
                return f"Signer #1 certificate SHA-256 digest: {digest}"
            is_new = Path(argv[-1]) == candidate
            body = application if is_new else '<application android:debuggable="true"/>'
            return (
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android" '
                f'package="{check.PACKAGE}" android:versionCode="{version if is_new else 7}" '
                f'android:versionCodeMajor="{major if is_new else 0}">{body}</manifest>'
            )

        monkeypatch.setattr(check, "_read", read)
        return [str(previous), str(candidate), "--expected-cert-sha256", digest.upper()]

    return setup


@pytest.mark.parametrize(("version", "attributes", "status", "reason"), [
    (9, "", 0, "PASS"),
    (10, 'android:debuggable="false" android:testOnly="0"', 0, "PASS"),
    (2_100_000_000, 'android:debuggable="0"', 0, "PASS"),
    (8, "", 1, "REFUSED RELEASE_VERSION_CODE"),
    (2_100_000_001, "", 1, "REFUSED RELEASE_VERSION_CODE"),
    (9, 'android:debuggable="true"', 1, "REFUSED RELEASE_FLAGS"),
    (9, 'android:debuggable="1"', 1, "REFUSED RELEASE_FLAGS"),
    (9, 'android:testOnly="true"', 1, "REFUSED RELEASE_FLAGS"),
    (9, 'android:testOnly="@bool/from_resources"', 1, "REFUSED RELEASE_FLAGS"),
    (9, 'android:isSplitRequired="1"', 1, "REFUSED RELEASE_FLAGS"),
])
def test_release_candidate_manifest(release_pair, capsys, version, attributes, status, reason):
    args = release_pair(version, f"<application {attributes}/>")
    assert check.main([*args, "--release"]) == status
    result = capsys.readouterr()
    assert f"APK_UPDATE={reason}" in result.out + result.err
    assert ("expected_cert=matched release=checked" in result.out) == (status == 0)
    assert args[-1].lower() not in (result.out + result.err).lower()
    assert check.main(args) == 0
    assert "release=checked" not in capsys.readouterr().out


def test_release_requires_pin_before_reading_files(capsys):
    assert check.main(["old.apk", "new.apk", "--release"]) == 2
    assert "APK_UPDATE=ERROR для --release нужен --expected-cert-sha256" in capsys.readouterr().err


@pytest.mark.parametrize(("major", "apps", "reason"), [
    (0, "", "RELEASE_FLAGS"),
    (0, "<application/><application/>", "RELEASE_FLAGS"),
    (1, "<application/>", "RELEASE_VERSION_CODE"),
])
def test_release_requires_unambiguous_application(release_pair, capsys, major, apps, reason):
    args = release_pair(9, apps, major)
    assert check.main([*args, "--release"]) == 1
    assert f"APK_UPDATE=REFUSED {reason}" in capsys.readouterr().err


@pytest.mark.parametrize(("old_pin", "new_pin", "expected", "reason"), [
    ("a" * 64, "b" * 64, "b" * 64, "CERTIFICATE"),
    ("a" * 64, "a" * 64, "b" * 64, "EXPECTED_CERTIFICATE"),
    (check.HISTORICAL_DEBUG_CERT, check.HISTORICAL_DEBUG_CERT,
     check.HISTORICAL_DEBUG_CERT, "DEBUG_CERTIFICATE"),
])
def test_release_signer_policy(monkeypatch, capsys, old_pin, new_pin, expected, reason):
    def inspect(path, label, apksigner, apkanalyzer):
        if path.name == "old.apk":
            return check.Apk(check.PACKAGE, 8, old_pin, True)
        return check.Apk(check.PACKAGE, 9, new_pin, True)

    monkeypatch.setattr(check, "inspect", inspect)
    args = ["old.apk", "new.apk", "--release", "--expected-cert-sha256", expected]
    assert check.main(args) == 1
    result = capsys.readouterr()
    assert not result.out
    assert f"APK_UPDATE=REFUSED {reason} " in result.err
    assert all(pin not in result.err.lower() for pin in (old_pin, new_pin, expected))
