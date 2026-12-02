"""Тесты загрузчика Xray: версии, выбор файла релиза, SHA-256 (без сети)."""

import hashlib
import io
import json
import stat
import subprocess
import zipfile

import pytest

from xgw import config, fetch
from xgw.xraycore import binary
from xgw.xraycore.binary import (
    MIN_VERSION,
    Release,
    parse_version,
    pick_asset,
    verify_sha256,
    version_ok,
)


def test_parse_version():
    assert parse_version("v25.7.23") == (25, 7, 23)
    assert parse_version("25.10.1") == (25, 10, 1)
    assert parse_version("v26.1") == (26, 1, 0)


def test_version_ok():
    assert not version_ok("v25.6.8")
    assert version_ok("v25.7.23")
    assert version_ok("v26.4.13")
    assert MIN_VERSION == (25, 7, 23)


def test_pick_asset_case_insensitive():
    release = Release(
        tag="v25.7.23",
        assets={
            "Xray-Linux-64.zip": "u1",
            "Xray-linux-arm64-v8a.zip": "u2",
            "Xray-macos-64.zip": "u3",
        },
    )
    assert pick_asset(release, "linux", "x86_64") == "Xray-Linux-64.zip"
    assert pick_asset(release, "linux", "aarch64") == "Xray-linux-arm64-v8a.zip"
    assert pick_asset(release, "darwin", "x86_64") is None  # XGW — только для Linux


def test_verify_sha256():
    data = b"xray-payload"
    good = hashlib.sha256(data).hexdigest()
    assert verify_sha256(data, f"SHA256 = {good}\n")
    assert not verify_sha256(data, "0" * 64)


def test_verify_sha256_reads_only_the_sha256_line():
    """Формат .dgst релиза Xray; половина SHA2-512 за SHA-256 не принимается."""
    data = b"xray-payload"
    good = hashlib.sha256(data).hexdigest()
    dgst = f"MD5= {'0' * 32}\nSHA1= {'0' * 40}\nSHA2-256= {good}\nSHA2-512= {'0' * 128}\n"
    assert verify_sha256(data, dgst)
    assert verify_sha256(data, f"SHA256= {good.upper()}\n")
    fake = f"SHA2-256= {'1' * 64}\nSHA2-512= {good}{'0' * 64}\n"
    assert not verify_sha256(data, fake)
    assert not verify_sha256(data, f"SHA2-256= {good}\nSHA256= {'0' * 64}\n")


def test_installed_version(monkeypatch):
    def fake_run(stdout):
        def run(argv, **_kwargs):
            assert argv[1:] == ["version"]
            return subprocess.CompletedProcess(argv, 0, stdout=stdout, stderr="")
        return run

    banner = "Xray 26.3.27 (Xray, Penetrates Everything.) abcdef0 (go1.26 linux/amd64)\nA unified"
    monkeypatch.setattr(binary.subprocess, "run", fake_run(banner))
    assert binary.installed_version("xray") == (26, 3, 27)
    monkeypatch.setattr(binary.subprocess, "run", fake_run("something else"))
    assert binary.installed_version("xray") is None

    def missing(argv, **_kwargs):
        raise FileNotFoundError(argv[0])

    monkeypatch.setattr(binary.subprocess, "run", missing)
    assert binary.installed_version("xray") is None


def test_download_release_verifies_and_installs(tmp_path, monkeypatch):
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("xray", b"#!new-binary")
        bundle.writestr("geoip.dat", b"geo")
        bundle.writestr("geosite.dat", b"sites")
        bundle.writestr("LICENSE", b"license")
    payload = archive.getvalue()
    release = {
        "tag_name": "v26.10.21",
        "assets": [
            {"name": name, "browser_download_url": f"https://github.example/{name}"}
            for name in ("Xray-linux-64.zip", "Xray-linux-64.zip.dgst")
        ],
    }
    digest = {"value": hashlib.sha256(payload).hexdigest()}
    assert config.XRAY_VERSION == binary.PINNED_VERSION
    monkeypatch.setitem(binary.PINNED_SHA256, ("linux", "x86_64"), digest["value"])

    def fake_fetch(url, **_kwargs):
        if url.endswith("/tags/v26.10.21"):  # RELEASES_API в тестах подменён (conftest)
            body = json.dumps(release).encode()
        elif url.endswith(".dgst"):
            body = f"SHA2-256= {digest['value']}\n".encode()
        else:
            body = payload
        return fetch.FetchResult(status=200, headers={}, body=body, url=url)

    monkeypatch.setattr(binary.fetch, "fetch_url", fake_fetch)
    monkeypatch.setattr(binary, "platform_pair", lambda: ("linux", "x86_64"))
    dest = tmp_path / "xray"
    dest.mkdir()
    (dest / "xray").write_bytes(b"old-binary")
    tag, path = binary.download_release(dest, "26.10.21")
    assert tag == "v26.10.21" and path == dest / "xray"
    assert path.read_bytes() == b"#!new-binary"
    # временных каталогов и архива после установки не остаётся
    assert sorted(item.name for item in dest.iterdir()) == [
        "LICENSE", "geoip.dat", "geosite.dat", "xray",
    ]

    digest["value"] = "0" * 64  # .dgst не сходится — рабочий бинарник остаётся на месте
    path.write_bytes(b"current")
    with pytest.raises(binary.BinaryError, match="SHA-256"):
        binary.download_release(dest, "26.10.21")
    assert path.read_bytes() == b"current"

    release["tag_name"] = "v25.6.8"  # в этой версии ещё нет httpMethod
    with pytest.raises(binary.BinaryError, match="ниже требуемой"):
        binary.download_release(dest, "26.10.21")


@pytest.mark.parametrize(("problem", "match"), [
    ("missing", "отсутствуют: geosite.dat"),
    ("duplicate", "повтор файла xray"),
    ("symlink", "недопустимый тип файла xray"),
    ("malformed", "не удалось распаковать"),
    ("foreign", "неожиданная запись"),
    ("nested", "неожиданная запись"),
    ("ambiguous", "неожиданная запись"),
    ("directory", "недопустимый тип файла xray"),
    ("size", "превышен допустимый размер"),
])
def test_archive_refusal_preserves_installed_files(tmp_path, monkeypatch, problem, match):
    asset = "Xray-linux-64.zip"
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as bundle:
        info = zipfile.ZipInfo("xray")
        if problem == "symlink":
            info.create_system = 3
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
        if problem == "directory":
            info.create_system = 0
            info.external_attr = 0x10
        bundle.writestr(info, b"new binary")
        bundle.writestr("geoip.dat", b"new geo")
        if problem != "missing":
            bundle.writestr("geosite.dat", b"new sites")
        if problem == "foreign":
            bundle.writestr("custom.dat", b"foreign")
        if problem == "nested":
            bundle.writestr("nested/xray", b"nested")
        if problem == "ambiguous":
            bundle.writestr("Xray", b"case variant")
        if problem == "duplicate":
            with pytest.warns(UserWarning, match="Duplicate name"):
                bundle.writestr("xray", b"duplicate")
    if problem == "size":
        # Каждый файл помещается, сумма трёх уже превышает лимит.
        monkeypatch.setattr(binary, "_MAX_EXTRACTED_BYTES", 20)
    payload = b"invalid zip" if problem == "malformed" else archive.getvalue()
    digest = hashlib.sha256(payload).hexdigest()

    def fake_fetch(url, **_kwargs):
        body = f"SHA2-256= {digest}\n".encode() if url.endswith(".dgst") else payload
        return fetch.FetchResult(status=200, headers={}, body=body, url=url)

    monkeypatch.setattr(binary.fetch, "fetch_url", fake_fetch)
    monkeypatch.setattr(binary, "platform_pair", lambda: ("linux", "x86_64"))
    monkeypatch.setitem(binary.PINNED_SHA256, ("linux", "x86_64"), digest)
    release = Release(f"v{binary.PINNED_VERSION}", {asset: "https://example.invalid/asset"})
    installed = {"xray": b"old binary", "geoip.dat": b"old geo", "geosite.dat": b"old sites"}
    for name, content in installed.items():
        (tmp_path / name).write_bytes(content)
    with pytest.raises(binary.BinaryError, match=match):
        binary.download_release(tmp_path, binary.PINNED_VERSION, release=release)
    assert {file.name: file.read_bytes() for file in tmp_path.iterdir()} == installed


@pytest.mark.parametrize(("machine", "asset"), [
    ("x86_64", "Xray-linux-64.zip"), ("aarch64", "Xray-linux-arm64-v8a.zip"),
])
@pytest.mark.parametrize("with_api_digest", [False, True])
def test_reviewed_release_uses_pinned_sha_before_installing(
    tmp_path, monkeypatch, machine, asset, with_api_digest,
):
    version = "26.11.9"
    mocked = b"unexpected archive"
    digest = hashlib.sha256(mocked).hexdigest()
    calls = []

    def fake_fetch(url, **_kwargs):
        calls.append(url)
        body = f"SHA2-256= {digest}\n".encode() if url.endswith(".dgst") else mocked
        return fetch.FetchResult(status=200, headers={}, body=body, url=url)

    monkeypatch.setattr(binary, "platform_pair", lambda: ("linux", machine))
    monkeypatch.setattr(binary.fetch, "fetch_url", fake_fetch)
    release = binary.Release(f"v{version}", {asset: "https://example.invalid/asset"})
    if with_api_digest:
        release.digests[asset] = f"sha256:{digest}"
    with pytest.raises(binary.BinaryError, match="SHA-256"):
        binary.download_release(tmp_path / "stage", version, release=release)
    assert len(calls) == (0 if with_api_digest else 2)
    assert not (tmp_path / "stage").exists()


@pytest.mark.parametrize("case", ["pin", "api", "malformed_api", "tag"])
def test_download_refuses_unverified_release_before_writing(tmp_path, monkeypatch, case):
    asset = "Xray-linux-64.zip"
    payload = b"inert fixture bytes"
    sha = hashlib.sha256(payload).hexdigest()
    calls = []

    def fake_fetch(url, **_kwargs):
        calls.append(url)
        body = f"SHA2-256= {sha}\n".encode() if url.endswith(".dgst") else payload
        return fetch.FetchResult(status=200, headers={}, body=body, url=url)

    monkeypatch.setattr(binary.fetch, "fetch_url", fake_fetch)
    monkeypatch.setattr(binary, "platform_pair", lambda: ("linux", "x86_64"))
    version = binary.PINNED_VERSION if case == "pin" else "26.11.1"
    release = binary.release_from_api({
        "tag_name": "v26.11.9" if case == "tag" else f"v{version}",
        "assets": [
            {"name": asset, "browser_download_url": "https://example.invalid/asset",
             "digest": {"api": "sha256:" + "f" * 64, "malformed_api": "sha256:bad"}.get(case)},
        ],
    })
    existing = tmp_path / "xray"
    existing.write_bytes(b"existing")
    with pytest.raises(binary.BinaryError, match="тег GitHub" if case == "tag" else "SHA-256"):
        binary.download_release(tmp_path, version, release=release)
    assert existing.read_bytes() == b"existing"
    assert list(tmp_path.iterdir()) == [existing]
    assert len(calls) == (2 if case in {"pin", "api"} else 0)


def test_release_is_asked_by_its_version_never_as_latest(monkeypatch):
    """«Последний» релиз на GitHub — старый стабильный 26.3.27, а XGW работает только с
    26.10.21: запрос — всегда по тегу версии, «latest» не принимается."""
    asked: list[str] = []

    def fake_fetch(url, **_kwargs):
        asked.append(url)
        body = json.dumps({"tag_name": "v26.10.21", "assets": [
            {"name": "Xray-linux-64.zip", "browser_download_url": "https://github.example/x"},
        ]}).encode()
        return fetch.FetchResult(status=200, headers={}, body=body, url=url)

    monkeypatch.setattr(binary.fetch, "fetch_url", fake_fetch)
    assert binary.get_release("26.10.21").tag == "v26.10.21"
    assert asked == [f"{binary.RELEASES_API}/tags/v26.10.21"]
    for wrong in ("latest", "", "новая"):
        with pytest.raises(binary.BinaryError, match="цифрами"):
            binary.get_release(wrong)
    assert len(asked) == 1
