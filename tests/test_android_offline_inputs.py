"""The Android input inventory must distinguish missing tools from damaged inputs."""

import hashlib
import json
import sys

import pytest

from docs.helpers import android_offline_inputs as check


def test_pins_match_android_build():
    build = (check.ANDROID / "app/build.gradle.kts").read_text(encoding="utf-8")
    for name in ("Xray-android-arm64-v8a.zip", "Xray-android-amd64.zip"):
        assert f'"{name.removesuffix(".zip")}" to "{check.PINS[name]}"' in build
    wrapper = (check.ANDROID / "gradle/wrapper/gradle-wrapper.properties").read_text()
    distribution = "gradle-9.6.1-bin.zip"
    assert f"/distributions/{distribution}" in wrapper
    assert f"distributionSha256Sum={check.PINS[distribution]}" in wrapper
    assert check.inspect_file(check.ANDROID / check.WRAPPER, check.WRAPPER_SHA256).status == "MATCH"


def _file(path, *, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"fixture")
    path.chmod(0o700 if executable else 0o600)
    return path


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    for key in ("JAVA_HOME", "ANDROID_HOME", "GRADLE_USER_HOME", "KOTLINC",
                "JUNIT4", "HAMCREST", "XGW_TEST_APKANALYZER"):
        monkeypatch.delenv(key, raising=False)
    directory = tmp_path / "input"
    directory.mkdir()
    return directory


def _local_jvm(inputs, monkeypatch):
    root = inputs.parent
    monkeypatch.setenv("JAVA_HOME", str(root / "jdk"))
    _file(root / "jdk/bin/java", executable=True)
    for name in ("KOTLINC", "JUNIT4", "HAMCREST"):
        path = _file(root / name, executable=name == "KOTLINC")
        monkeypatch.setenv(name, str(path))


def _sdk(inputs, monkeypatch):
    root = inputs.parent
    sdk = root / "sdk"
    monkeypatch.setenv("ANDROID_HOME", str(sdk))
    monkeypatch.setenv("GRADLE_USER_HOME", str(root / "cache"))
    _file(root / "cache/caches/modules-2/files-2.1/module")
    _file(root / "jdk/bin/keytool", executable=True)
    _file(sdk / "platforms/android-36/android.jar")
    _file(sdk / "ndk/28.2.13676358/source.properties")
    _file(sdk / "cmake/3.22.1/bin/cmake", executable=True)
    for name in ("aapt2", "apksigner"):
        _file(sdk / "build-tools/36.0.0" / name, executable=True)
    analyzer = _file(sdk / "cmdline-tools/latest/bin/apkanalyzer", executable=True)
    monkeypatch.setenv("XGW_TEST_APKANALYZER", str(analyzer))


def _provide(inputs, monkeypatch, names):
    digest = hashlib.sha256(b"fixture").hexdigest()
    for name in names:
        _file(inputs / name)
        monkeypatch.setitem(check.PINS, name, digest)


def _run(inputs, monkeypatch, capsys, status):
    monkeypatch.setattr(sys, "argv", ["android_offline_inputs", str(inputs)])
    assert check.main() == status
    text = capsys.readouterr().out
    assert str(inputs.parent) not in text
    return json.loads(text)


def test_empty_directory_lists_missing_inputs_without_changing_files(inputs, monkeypatch, capsys):
    report = _run(inputs, monkeypatch, capsys, 1)
    assert report["integrity"] == "OK"
    assert not any(phase["ready"] for phase in report["phases"].values())
    assert all(report["files"][name]["status"] == "MISSING" for name in check.PINS)
    assert not list(inputs.iterdir())


def test_jvm_and_linux_xray_are_independent_of_android_sdk(inputs, monkeypatch, capsys):
    _local_jvm(inputs, monkeypatch)
    _provide(inputs, monkeypatch, ("xray", "geoip.dat", "geosite.dat"))
    phases = _run(inputs, monkeypatch, capsys, 1)["phases"]
    assert phases["JVM_LOCAL"]["ready"] and phases["XRAY"]["ready"]
    assert not phases["GRADLE"]["ready"] and not phases["APK"]["ready"]


def test_gradle_can_check_version_without_xray_archives(inputs, monkeypatch, capsys):
    _local_jvm(inputs, monkeypatch)
    _sdk(inputs, monkeypatch)
    _provide(inputs, monkeypatch, ("gradle-9.6.1-bin.zip",))
    phases = _run(inputs, monkeypatch, capsys, 1)["phases"]
    assert phases["GRADLE"]["ready"]
    assert phases["APK"]["missing"] == ["Xray-android-arm64-v8a.zip", "Xray-android-amd64.zip"]


def test_complete_inputs_need_no_standalone_kotlin(inputs, monkeypatch, capsys):
    _local_jvm(inputs, monkeypatch)
    _sdk(inputs, monkeypatch)
    _provide(inputs, monkeypatch, check.PINS)
    monkeypatch.delenv("KOTLINC")
    report = _run(inputs, monkeypatch, capsys, 0)
    assert not report["phases"]["JVM_LOCAL"]["ready"]
    assert all(report["phases"][key]["ready"] for key in ("XRAY", "GRADLE", "APK"))
    assert all(item["status"] == "MATCH" for item in report["files"].values())


@pytest.mark.parametrize("name", list(check.PINS))
def test_changed_input_stops_all_phases(inputs, monkeypatch, capsys, name):
    _local_jvm(inputs, monkeypatch)
    _file(inputs / name)
    report = _run(inputs, monkeypatch, capsys, 2)
    assert report["files"][name]["status"] == "INVALID"
    assert not any(phase["ready"] for phase in report["phases"].values())


@pytest.mark.parametrize("kind", ["link", "broken", "directory"])
def test_non_regular_input_is_invalid(inputs, monkeypatch, capsys, kind):
    path = inputs / "xray"
    if kind == "directory":
        path.mkdir()
    else:
        target = inputs.parent / "target"
        if kind == "link":
            _file(target)
        path.symlink_to(target)
    assert _run(inputs, monkeypatch, capsys, 2)["files"]["xray"]["sha256"] is None


def test_wrong_wrapper_stops_even_local_jvm(inputs, monkeypatch, capsys):
    _local_jvm(inputs, monkeypatch)
    monkeypatch.setattr(check, "ANDROID", inputs.parent)
    _file(check.ANDROID / check.WRAPPER)
    report = _run(inputs, monkeypatch, capsys, 2)
    assert report["files"][check.WRAPPER]["status"] == "INVALID"
    assert not report["phases"]["JVM_LOCAL"]["ready"]


@pytest.mark.parametrize("name", ["JAVA_HOME", "KOTLINC", "JUNIT4", "HAMCREST"])
def test_relative_tool_paths_are_not_used(inputs, monkeypatch, name):
    _local_jvm(inputs, monkeypatch)
    monkeypatch.chdir(inputs.parent)
    monkeypatch.setenv(name, "jdk" if name == "JAVA_HOME" else name)
    assert not check.prerequisites(inputs)["phases"]["JVM_LOCAL"]["ready"]


def test_empty_cache_and_non_executable_sdk_tool(inputs, monkeypatch):
    _local_jvm(inputs, monkeypatch)
    _sdk(inputs, monkeypatch)
    _provide(inputs, monkeypatch, check.PINS)
    (inputs.parent / "cache/caches/modules-2/files-2.1/module").unlink()
    (inputs.parent / "sdk/build-tools/36.0.0/apksigner").chmod(0o600)
    phases = check.prerequisites(inputs)["phases"]
    assert phases["GRADLE"]["missing"] == ["gradle_cache"]
    assert phases["APK"]["missing"] == ["gradle_cache", "apksigner"]
    assert phases["JVM_LOCAL"]["ready"] and phases["XRAY"]["ready"]
