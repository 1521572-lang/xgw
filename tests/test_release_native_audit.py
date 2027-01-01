import gzip
import io
import json
import os
import tarfile
from types import SimpleNamespace

import pytest

from docs.helpers import release_native_audit as native


def build(path, *, code=b"new", binary=b"program", libc=native.GLIBC, stamp=0):
    data = {"packages": {"libc6": libc}, "compiler": "test cc", "machine": "x86_64",
            "build_system": {"PRETTY_NAME": "test OS"}}
    path.parent.mkdir(exist_ok=True)
    with (
        gzip.GzipFile(path, "wb", mtime=stamp) as stream,
        tarfile.open(fileobj=stream, mode="w") as tar,
    ):
        for name, raw in (("xgw/sample", code), (native.BINARY, binary),
                          (native.MANIFEST, json.dumps(data).encode())):
            member = tarfile.TarInfo(name)
            member.size = len(raw)
            tar.addfile(member, io.BytesIO(raw))
    path.with_name(path.name + ".sha256").write_text(f"{native.digest(path)}  {path.name}\n")
    return path


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    def output(label):
        return tmp_path / label / "package.tar.gz"

    files = SimpleNamespace(
        baseline=build(output("accepted"), code=b"old"),
        rehearsal=build(output("repack")),
        control=build(output("control"), code=b"old"),
        first=build(output("first")), second=build(output("second")),
        source=tmp_path, changes=tmp_path / "paths",
    )
    (tmp_path / "sample").write_bytes(b"new")
    files.changes.write_text("sample\n")
    monkeypatch.setattr(native, "BASE_SHA256", native.digest(files.baseline))
    monkeypatch.setattr(native, "REHEARSAL", native.digest(files.rehearsal))
    monkeypatch.setattr(native, "CHANGES", native.digest(files.changes))
    return files


def test_independent_native_archives_match_both_references(prepared):
    result = native.audit(**vars(prepared))
    assert result["ok"] and result["reproducible"]
    assert result["reference_changes"] == 1 and result["reference_members"] == 3
    for label in ("control", "first", "second"):
        assert result[label]["ok"] and result[label]["changed_members"] == 0


def test_mobile_archive_requires_its_own_reference_and_change_list(prepared, monkeypatch):
    with pytest.raises(ValueError, match="Unexpected release input list"):
        native.audit(**vars(prepared), mobile_group=True)
    monkeypatch.setattr(native, "MOBILE_CHANGES", native.CHANGES)
    with pytest.raises(ValueError, match="archive SHA-256 mismatch"):
        native.audit(**vars(prepared), mobile_group=True)
    monkeypatch.setattr(native, "MOBILE_REHEARSAL", native.REHEARSAL)
    assert native.audit(**vars(prepared), mobile_group=True)["ok"]


def test_repeated_builds_can_be_identical_but_wrong(prepared):
    for archive in prepared.first, prepared.second:
        build(archive, binary=b"different", libc="newer")
    result = native.audit(**vars(prepared))
    assert result["reproducible"] and not result["ok"]
    assert result["first"]["changed_members"] == 2
    assert result["first"]["changed_outside_bundle"] == 0
    assert result["first"]["binary_changed"] and result["first"]["manifest_changed"]
    assert result["first"]["package_differences"] == ["libc6"]


@pytest.mark.parametrize("problem", ["control", "code", "gzip", "checksum", "absent"])
def test_any_output_drift_fails_acceptance(prepared, problem):
    if problem == "control":
        build(prepared.control)
    elif problem == "code":
        build(prepared.second, code=b"other")
    elif problem == "gzip":
        build(prepared.second, stamp=1)
    else:
        sidecar = prepared.second.with_name(prepared.second.name + ".sha256")
        if problem == "absent":
            sidecar.unlink()
        else:
            sidecar.write_text("wrong\n")
    result = native.audit(**vars(prepared))
    assert not result["ok"]
    if problem == "code":
        assert result["second"]["changed_outside_bundle"] == 1
    if problem == "gzip":
        assert not result["reproducible"] and result["second"]["changed_members"] == 0


@pytest.mark.parametrize("problem", ["baseline", "rehearsal", "list", "source", "hardlink"])
def test_do_not_accept_invalid_inputs_or_reused_outputs(prepared, problem):
    if problem == "hardlink":
        prepared.second.unlink()
        os.link(prepared.first, prepared.second)
    elif problem == "list":
        prepared.changes.write_text("other\n")
    elif problem == "source":
        (prepared.source / "sample").write_bytes(b"other")
    else:
        getattr(prepared, problem).write_bytes(b"wrong")
    with pytest.raises(ValueError):
        native.audit(**vars(prepared))


@pytest.mark.parametrize("drift", ["none", "libc6-dev", "cc", "release"])
def test_toolchain_requires_actual_compiler_and_system(prepared, monkeypatch, drift):
    def read(args, **kwargs):
        if args[0] == "cc":
            return "other cc" if drift == "cc" else "test cc"
        if args[-1] == drift:
            return "other"
        return native.GCC if args[-1] == "gcc-13" else native.GLIBC

    system = {"PRETTY_NAME": "other" if drift == "release" else "test OS"}
    monkeypatch.setattr(native.subprocess, "check_output", read)
    monkeypatch.setattr(native.platform, "freedesktop_os_release", lambda: system)
    monkeypatch.setattr(native.platform, "machine", lambda: "x86_64")
    result = native.environment(prepared.baseline)
    assert result["ok"] == (drift == "none")
