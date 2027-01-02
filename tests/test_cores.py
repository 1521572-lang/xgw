"""Обновление ядер из панели (cores.py, ASSUMPTIONS п. 234): выпуски на GitHub, задание службе
xgw-core, обновление с проверкой и возвратом прежней версии, принятая шлюзом версия, карточка
панели и `xgw cores`."""

import errno
import http.server
import json
import os
import shutil
import stat
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar

import pytest
from test_daemon import Harness, _started
from test_panel import Rig

from xgw import cli, config, cores, daemon, diag, install, zapret2_bundle
from xgw.fetch import FetchError, FetchResult
from xgw.generator import singbox as singbox_generator
from xgw.generator import validate as xray_validate
from xgw.net.cmd import CommandError
from xgw.paths import Paths, atomic_write_bytes, atomic_write_json
from xgw.sbcore import binary as sbbinary
from xgw.sbcore import update as sbupdate
from xgw.store import Store
from xgw.watch.states import State
from xgw.xraycore import update as xrayupdate
from xgw.xraycore.binary import BinaryError

REPO = Path(__file__).resolve().parents[1]
LINUX64 = ("linux", "x86_64")


def _xray_release(
    tag, *, prerelease=False, draft=False, dgst=True, published="2026-10-23T10:00:00Z",
):
    assets = [{"name": "Xray-linux-64.zip", "browser_download_url": f"https://x/{tag}/zip"}]
    if dgst:
        assets.append({"name": "Xray-linux-64.zip.dgst", "browser_download_url": f"https://x/{tag}/dgst"})
    return {"tag_name": tag, "prerelease": prerelease, "draft": draft, "assets": assets,
            "published_at": published}


def _singbox_release(tag, *, prerelease=False, digest=True):
    version = tag.lstrip("v")
    asset = {"name": f"sing-box-{version}-linux-amd64.tar.gz",
             "browser_download_url": f"https://s/{tag}"}
    if digest:
        asset["digest"] = "sha256:" + "a" * 64
    return {"tag_name": tag, "prerelease": prerelease, "draft": False, "assets": [asset],
            "published_at": "2026-10-20T00:00:00Z"}


def _events(paths: Paths) -> list[str]:
    store = Store(paths.db_file)
    try:
        return [f"{event['kind']}: {event['detail']}" for event in store.recent_events(50)]
    finally:
        store.close()


# --- какой выпуск предложить ---------------------------------------------------------


def test_xray_offer_includes_prereleases_and_needs_a_dgst_file():
    releases = [
        _xray_release("v26.10.21", prerelease=True),
        _xray_release("v26.11.2", draft=True),  # черновик — не выпуск
        _xray_release("v26.10.30", prerelease=True),
        _xray_release("v26.10.28", dgst=False),  # хеш сверить нечем
        _xray_release("v26.3.27"),
    ]
    malformed = _xray_release("v26.11.1")
    malformed["assets"][0]["digest"] = "sha256:invalid"
    releases.insert(0, malformed)
    offer = cores.pick_offer("xray", releases, (26, 10, 21), LINUX64)
    assert offer == cores.Offer("26.10.30", True, "2026-10-23T10:00:00Z")
    assert cores.pick_offer("xray", releases, (26, 10, 30), LINUX64) is None
    # Файла для этой машины нет — не предлагается.
    assert cores.pick_offer("xray", releases, (26, 10, 21), ("linux", "mips")) is None


def test_singbox_offer_is_stable_only_and_needs_a_hash():
    releases = [
        _singbox_release("v1.15.0-beta.2", prerelease=True),
        _singbox_release("v1.15.0", prerelease=True),
        _singbox_release("v1.14.5", digest=False),
        _singbox_release("v1.14.4"),
        _singbox_release("v1.14.3"),
    ]
    offer = cores.pick_offer("sing-box", releases, (1, 14, 3), LINUX64)
    assert offer is not None and offer.version == "1.14.4" and not offer.prerelease


def test_readme_tracks_the_base_versions_and_the_reviewed_singbox_archive():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    requirements = readme.split("## Требования", 1)[1].split("## Установка", 1)[0]
    assert f"Базовая версия Xray-core этой ревизии — **{config.XRAY_VERSION}**" in requirements
    assert f"Базовый sing-box **{config.SINGBOX_VERSION}**" in requirements
    assert "выпуска **1.14.9**" in requirements
    assert set(sbbinary.REVIEWED_SHA256["1.14.9"]) == {LINUX64, ("linux", "aarch64")}
    assert f"`sudo xgw update-xray` | Установить базовый Xray {config.XRAY_VERSION}." in readme
    singbox_command = "`sudo xgw update-singbox` | Установить базовый sing-box "
    singbox_command += f"{config.SINGBOX_VERSION}."
    assert singbox_command in readme
    assert f"Сборка Android из этого дерева использует Xray {config.XRAY_VERSION}." in readme
    assert f"nfqws2 v{zapret2_bundle.VERSION} включены в `third_party/zapret2`" in readme


def test_the_pinned_singbox_hash_belongs_to_its_own_version_only():
    """Закреплённые версии используют свой хеш, остальные — digest GitHub."""
    assert sbbinary.PINNED_VERSION == config.SINGBOX_VERSION
    name = sbbinary.asset_name("v1.14.4", *LINUX64)
    newer = sbbinary.Release("v1.14.4", {name: ("https://s/a", "b" * 64)})
    assert sbbinary.expected_sha256(newer, name, *LINUX64) == "b" * 64
    reviewed = sbbinary.release_from_api(
        _singbox_release(f"v{config.SINGBOX_VERSION}", digest=False),
    )
    name = sbbinary.asset_name(reviewed.tag, *LINUX64)
    assert sbbinary.expected_sha256(reviewed, name, *LINUX64) == sbbinary.PINNED_SHA256[LINUX64]
    for version in (config.SINGBOX_VERSION, "1.14.3"):
        name = sbbinary.asset_name(f"v{version}", *LINUX64)
        pinned = sbbinary.Release(f"v{version}", {name: ("https://s/a", "b" * 64)})
        with pytest.raises(BinaryError, match="не совпадает с проверенным"):
            sbbinary.expected_sha256(pinned, name, *LINUX64)


@pytest.mark.parametrize(("version", "machine", "digest"), [
    ("1.14.7", "x86_64", "f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a"),
    ("1.14.7", "aarch64", "281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a"),
    ("1.14.9", "x86_64", "24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33"),
    ("1.14.9", "aarch64", "4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505"),
])
def test_reviewed_singbox_digest_is_bound_to_release_and_architecture(version, machine, digest):
    platform = ("linux", machine)
    name = sbbinary.asset_name(version, *platform)
    release = sbbinary.Release(f"v{version}", {name: ("https://s/a", "")})
    assert sbbinary.expected_sha256(release, name, *platform) == digest
    assert sbbinary.PINNED_SHA256 is sbbinary.REVIEWED_SHA256[config.SINGBOX_VERSION]

    other_version = "1.14.9" if version == "1.14.7" else "1.14.7"
    other_machine = "aarch64" if machine == "x86_64" else "x86_64"
    for wrong in (
        sbbinary.REVIEWED_SHA256[other_version][platform],
        sbbinary.REVIEWED_SHA256[version][("linux", other_machine)],
    ):
        release.assets[name] = ("https://s/a", wrong)
        with pytest.raises(BinaryError, match="не совпадает с проверенным"):
            sbbinary.expected_sha256(release, name, *platform)


# --- проверка на GitHub -------------------------------------------------------------


class FakeGitHub:
    """fetch_url для GitHub: списки выпусков и теги; пути — что запрашивали."""

    def __init__(self) -> None:
        self.xray = [
            _xray_release("v26.10.30", prerelease=True),
            _xray_release("v26.10.21", prerelease=True),
        ]
        self.singbox = [_singbox_release("v1.14.3")]
        self.tags: dict[str, int] = {}
        self.direct_fails = False
        self.calls: list[tuple[str, bool]] = []

    def __call__(self, url, *, headers=None, timeout=0, retries=0, mark=None, bootstrap=None,
                 proxy=None, **_kw):
        self.calls.append((url, proxy is not None))
        if self.direct_fails and proxy is None:
            raise FetchError("GitHub недоступен напрямую")
        if "/tags/" in url:
            return FetchResult(self.tags.get(url.rsplit("/", 1)[1], 404), {}, b"{}")
        data = self.xray if "Xray" in url else self.singbox
        return FetchResult(200, {}, json.dumps(data).encode())


@pytest.fixture()
def github(monkeypatch):
    fake = FakeGitHub()
    monkeypatch.setattr(cores.binary, "RELEASES_API", "https://api.github.com/repos/XTLS/Xray-core/releases")
    monkeypatch.setattr(cores.sbbinary, "RELEASES_API", "https://api.github.com/repos/SagerNet/sing-box/releases")
    monkeypatch.setattr(cores.fetch, "fetch_url", fake)
    return fake


def _paths(tmp_path) -> Paths:
    paths = Paths(root=tmp_path)
    paths.ensure()
    return paths


def test_check_finds_a_new_release_and_tells_about_it_once(tmp_path, github):
    paths = _paths(tmp_path)
    installed = {"xray": (26, 10, 21), "sing-box": (1, 14, 3)}
    record, events = cores.check(config.Config(), paths, installed, platform=LINUX64)
    assert record["xray"]["latest"]["version"] == "26.10.30"
    assert record["sing-box"]["latest"] is None and record["error"] == ""
    assert len(events) == 1
    assert "на GitHub вышел Xray 26.10.30 (предварительный выпуск)" in events[0][0]
    assert events[0][1] is False  # предложение — без уведомления
    assert json.loads(paths.cores_check_file.read_text(encoding="utf-8"))["xray"]["latest"]
    _record, again = cores.check(config.Config(), paths, installed, platform=LINUX64)
    assert again == []  # о той же версии второй раз не сообщается


def test_core_check_ignores_damaged_assets_and_keeps_valid_releases(tmp_path, github):
    paths = _paths(tmp_path)
    no_url = _xray_release("v26.11.3")
    no_url["assets"][0]["browser_download_url"] = None
    good_xray = _xray_release("v26.11.2")
    good_xray["assets"].append({"name": ["other"], "browser_download_url": "https://example.invalid"})
    github.xray = [
        {"tag_name": "v26.11.4", "assets": 12}, no_url, good_xray, _xray_release("v26.10.21"),
    ]
    bad_sha = _singbox_release("v1.14.6")
    bad_sha["assets"][0]["digest"] = "sha256:0123"
    github.singbox = [bad_sha, _singbox_release("v1.14.4"), _singbox_release("v1.14.3")]

    record, events = cores.check(
        config.Config(), paths, {"xray": (26, 10, 21), "sing-box": (1, 14, 3)},
        platform=LINUX64,
    )
    assert record["error"] == "" and len(events) == 2
    assert record["xray"]["latest"]["version"] == "26.11.2"
    assert record["sing-box"]["latest"]["version"] == "1.14.4"
    assert cores.load_check(paths) == record


@pytest.mark.parametrize("driver", [cores.binary, sbbinary])
def test_release_by_tag_reports_unusable_file_metadata(driver, monkeypatch):
    def fake_fetch(_url, **_kwargs):
        return FetchResult(200, {}, b'{"tag_name":"v1.2.3","assets":7}')

    monkeypatch.setattr(cores.fetch, "fetch_url", fake_fetch)
    with pytest.raises(BinaryError, match="нет тега или файлов"):
        driver.get_release("1.2.3")


def test_release_list_decoder_failure_leaves_other_core_checkable(tmp_path, github, monkeypatch):
    paths = _paths(tmp_path)
    github.singbox.insert(0, _singbox_release("v1.14.4"))
    damaged = json.dumps(github.xray)
    decode = cores.json.loads

    def decode_fixture(text, *args, **kwargs):
        if text == damaged:
            raise RecursionError("decoder fixture")
        return decode(text, *args, **kwargs)

    with monkeypatch.context() as during:
        during.setattr(cores.json, "loads", decode_fixture)
        record, events = cores.check(
            config.Config(), paths, {"xray": (26, 10, 21), "sing-box": (1, 14, 3)},
            platform=LINUX64,
        )
    assert record["xray"]["latest"] is None and "не JSON" in record["xray"]["error"]
    assert record["sing-box"]["latest"]["version"] == "1.14.4"
    assert len(events) == 1 and "sing-box 1.14.4" in events[0][0]
    assert cores.load_check(paths) == record


def test_withdrawn_installed_version_is_a_warning_with_a_notification(tmp_path, github):
    """Как 26.10.10 21.10.2026: выпуска с установленной версией на GitHub больше нет."""
    paths = _paths(tmp_path)
    github.xray = [_xray_release("v26.10.30", prerelease=True)]
    record, events = cores.check(config.Config(), paths, {"xray": (26, 10, 21)}, platform=LINUX64)
    assert record["xray"]["withdrawn"] is True
    warning = [event for event in events if "убран с GitHub" in event[0]]
    assert warning and warning[0][1] is True and "Xray 26.10.21" in warning[0][0]
    # Тег на месте (просто не попал в список последних) — не отозван.
    github.tags["v26.10.21"] = 200
    record, _ = cores.check(config.Config(), paths, {"xray": (26, 10, 21)}, platform=LINUX64)
    assert record["xray"]["withdrawn"] is False


@pytest.mark.parametrize(
    ("list_through_proxy", "status"), [(False, 200), (False, 404), (True, 200)],
)
def test_core_check_tries_the_alternate_route_for_the_installed_tag(
    tmp_path, github, monkeypatch, list_through_proxy, status,
):
    paths = _paths(tmp_path)
    github.xray = [_xray_release("v26.10.30")]
    github.direct_fails = list_through_proxy
    probes = []

    def fetch_fixture(url, *, proxy=None, **kwargs):
        if "/tags/" not in url:
            return github(url, proxy=proxy, **kwargs)
        probes.append(proxy is not None)
        return FetchResult(429 if len(probes) == 1 else status, {}, b"{}")

    monkeypatch.setattr(cores.fetch, "fetch_url", fetch_fixture)
    record, events = cores.check(config.Config(), paths, {"xray": (26, 10, 21)}, platform=LINUX64)
    assert probes == [list_through_proxy, not list_through_proxy]
    assert record["error"] == "" and record["xray"]["latest"]["version"] == "26.10.30"
    assert record["xray"]["withdrawn"] is (status == 404)
    assert sum(notify for _, notify in events) == (1 if status == 404 else 0)


def test_core_check_keeps_offers_and_retries_when_tag_cannot_be_checked(
    tmp_path, github, monkeypatch,
):
    paths = _paths(tmp_path)
    github.xray = [_xray_release("v26.10.30")]
    github.singbox.insert(0, _singbox_release("v1.14.4"))
    installed = {"xray": (26, 10, 21), "sing-box": (1, 14, 3)}

    def fetch_fixture(url, *, proxy=None, **kwargs):
        if "/tags/" not in url:
            return github(url, proxy=proxy, **kwargs)
        if proxy is None:
            return FetchResult(503, {}, b"{}")
        raise FetchError("нет ответа на проверку тега")

    with monkeypatch.context() as during:
        during.setattr(cores.fetch, "fetch_url", fetch_fixture)
        record, events = cores.check(config.Config(), paths, installed, platform=LINUX64,
                                    now=lambda: 1000.0)
    assert record["xray"]["latest"]["version"] == "26.10.30"
    assert record["sing-box"]["latest"]["version"] == "1.14.4"
    assert not record["xray"]["withdrawn"] and record["warned"] == []
    assert len(events) == 2 and not any(notify for _, notify in events)
    assert "проверка тега v26.10.21" in record["xray"]["error"]
    assert "HTTP 503" in record["error"] and "нет ответа" in record["error"]
    assert not cores.check_due(paths, 1000.0 + cores.CHECK_RETRY - 1)
    assert cores.check_due(paths, 1000.0 + cores.CHECK_RETRY)

    confirmed, repeated = cores.check(config.Config(), paths, installed, platform=LINUX64)
    assert confirmed["xray"]["withdrawn"] and confirmed["error"] == ""
    assert len(repeated) == 1 and repeated[0][1] is True


def test_check_goes_through_xray_when_github_is_unreachable_directly(tmp_path, github):
    paths = _paths(tmp_path)
    github.direct_fails = True
    record, _ = cores.check(config.Config(), paths, {"xray": (26, 10, 21)}, platform=LINUX64)
    assert record["xray"]["latest"]["version"] == "26.10.30"
    assert (github.calls[0][1], github.calls[1][1]) == (False, True)


def test_check_errors_are_recorded_and_retried_sooner(tmp_path, monkeypatch):
    paths = _paths(tmp_path)

    def down(url, **kwargs):
        raise FetchError("нет сети")

    monkeypatch.setattr(cores.fetch, "fetch_url", down)
    record, events = cores.check(config.Config(), paths, {"xray": (26, 10, 21)}, now=lambda: 1000.0)
    assert "нет сети" in record["error"] and events == []
    assert not cores.check_due(paths, 1000.0 + cores.CHECK_RETRY - 1)
    assert cores.check_due(paths, 1000.0 + cores.CHECK_RETRY)


def test_cores_that_are_not_installed_are_not_checked(tmp_path, github):
    paths = _paths(tmp_path)
    installed = {"xray": None, "sing-box": None}
    record, _ = cores.check(config.Config(), paths, installed, now=lambda: 5.0)
    assert github.calls == [] and record["xray"]["latest"] is None
    assert not cores.check_due(paths, 5.0 + cores.CHECK_EVERY - 1)
    assert cores.check_due(paths, 5.0 + cores.CHECK_EVERY)


@pytest.mark.parametrize("checked", [None, "broken", {}, True, float("nan"), 10**400, 2000.0])
def test_invalid_release_check_time_is_due_and_hidden(tmp_path, checked):
    paths = _paths(tmp_path)
    atomic_write_json(paths.cores_check_file, {"at": checked, "error": ""})
    before = paths.cores_check_file.read_bytes()
    now = 1000.0
    assert cores.check_due(paths, now)
    assert cores.panel_state(paths, {}, singbox_shown=True, now=now)["checked"] is None
    assert paths.cores_check_file.read_bytes() == before


def test_release_check_keeps_valid_history_and_replaces_deformed_fields(tmp_path, github):
    paths = _paths(tmp_path)
    atomic_write_json(paths.cores_check_file, {
        "at": "1000", "error": {}, "announced": [None, "xray 26.10.30", {"bad": 1}],
        "warned": 3,
    })
    assert not cores.check_due(paths, 1000.0 + cores.CHECK_EVERY - 1)
    github.xray = [_xray_release("v26.10.30", prerelease=True)]
    installed = {"xray": (26, 10, 21)}

    record, events = cores.check(
        config.Config(), paths, installed, platform=LINUX64, now=lambda: 2000.0,
    )
    assert record["announced"] == ["xray 26.10.30"]
    assert record["warned"] == ["xray 26.10.21"]
    assert record["xray"]["latest"]["version"] == "26.10.30"
    assert len(events) == 1 and events[0][1] is True and "убран с GitHub" in events[0][0]
    assert cores.load_check(paths) == record
    _, repeated = cores.check(config.Config(), paths, installed, platform=LINUX64)
    assert repeated == []


def test_release_check_releases_lock_after_a_failed_write(tmp_path, monkeypatch, github):
    paths = _paths(tmp_path)
    atomic_write_json(paths.cores_check_file, {"at": 1000.0, "error": ""})
    before = paths.cores_check_file.read_bytes()
    installed = {"xray": (26, 10, 21)}

    def fail_write(*_args, **_kwargs):
        raise OSError("не удалось записать кеш")

    with monkeypatch.context() as during:
        during.setattr(cores, "atomic_write_json", fail_write)
        with pytest.raises(OSError, match="не удалось записать кеш"):
            cores.check(config.Config(), paths, installed, platform=LINUX64)
    assert paths.cores_check_file.read_bytes() == before
    record, events = cores.check(config.Config(), paths, installed, platform=LINUX64)
    assert record["announced"] == ["xray 26.10.30"] and len(events) == 1
    assert cores.load_check(paths) == record


# --- задание службе xgw-core ---------------------------------------------------------


def test_start_writes_the_request_and_starts_the_service(tmp_path):
    paths = _paths(tmp_path)
    calls = []
    assert cores.start(paths, "xray", "update", version="26.10.30",
                       runner=lambda argv, **kw: calls.append(argv) or "") == ""
    assert calls == [["systemctl", "start", "--no-block", "xgw-core.service"]]
    request = json.loads(paths.cores_request_file.read_text(encoding="utf-8"))
    assert request["core"] == "xray" and request["version"] == "26.10.30"
    assert paths.cores_request_file.stat().st_mode & 0o777 == 0o600
    # Пока задание не выполнено, второе не ставится.
    assert "уже идёт" in cores.start(paths, "xray", "rollback", runner=lambda argv, **kw: "")
    assert cores.take_request(paths)["action"] == "update"
    paths.cores_request_file.write_text("[1, 2]", encoding="utf-8")  # не задание
    assert cores.take_request(paths) == {} and cores.take_request(paths) is None


def test_start_refuses_bad_input_and_cleans_up_when_systemctl_fails(tmp_path):
    paths = _paths(tmp_path)
    assert "ожидается ядро" in cores.start(paths, "v2ray", "update", version="1.0.0")
    assert "три числа" in cores.start(paths, "xray", "update", version="latest")

    def broken(argv, **kw):
        raise CommandError("systemctl: Unit xgw-core.service not found")

    error = cores.start(paths, "sing-box", "rollback", runner=broken)
    assert "не запустилась" in error and not paths.cores_request_file.exists()


def test_parallel_core_requests_only_publish_the_first_one(tmp_path, monkeypatch):
    paths = _paths(tmp_path)
    writing = threading.Event()
    release = threading.Event()
    first_result = []
    starts = []
    original_write = cores.atomic_write_json

    def delay_first_write(path, data, **kwargs):
        if path == paths.cores_request_file and data["core"] == "xray":
            writing.set()
            assert release.wait(10)
        original_write(path, data, **kwargs)

    def systemctl(argv, **kwargs):
        starts.append(argv)
        return ""

    monkeypatch.setattr(cores, "atomic_write_json", delay_first_write)
    first = threading.Thread(target=lambda: first_result.append(
        cores.start(paths, "xray", "update", version="26.10.30", runner=systemctl)))
    first.start()
    try:
        assert writing.wait(5)
        conflict = cores.start(paths, "sing-box", "rollback", runner=systemctl)
        assert "уже идёт" in conflict
        assert not paths.cores_request_file.exists()
    finally:
        release.set()
        first.join(10)

    assert first_result == [""]
    assert starts == [["systemctl", "start", "--no-block", "xgw-core.service"]]
    request = cores.take_request(paths)
    assert request["core"] == "xray" and request["version"] == "26.10.30"


def test_a_stale_running_job_does_not_block_a_new_one(tmp_path):
    paths = _paths(tmp_path)
    cores.save_state(paths, {"job": {"state": "running", "started": 1000.0}})
    assert cores.job_active(paths, 1000.0 + 60)
    assert not cores.job_active(paths, 1000.0 + cores.JOB_STALE + 1)


# --- само задание: обновление и возврат -----------------------------------------------


class FakeCore(cores.Adapter):
    """Ядро-пустышка: «версия» бинарника — его содержимое."""

    def __init__(self, paths: Paths, core: str = "xray") -> None:
        super().__init__(config.Config(), paths)
        self.core = core
        self.name = cores.core_bin(paths, core).name
        self.problem = ""
        self.running = True
        self.restart_errors: list[str | None] = []
        self.restarts = 0
        self.before: object = True
        self.verify_error = ""
        self.download_errors: list[Exception] = []
        self.routes: list[dict] = []
        self.on_restart = lambda: None

    def install(self, version: str, *, where: Path | None = None) -> None:
        directory = where or cores.core_dir(self.paths, self.core)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / self.name).write_text(version, encoding="utf-8")
        (directory / "geoip.dat").write_text(f"geo {version}", encoding="utf-8")

    def version(self, path):
        try:
            return cores.parse(Path(path).read_text(encoding="utf-8"))
        except OSError:
            return None

    def installed(self) -> str:
        return (cores.core_bin(self.paths, self.core)).read_text(encoding="utf-8")

    def release(self, version, route):
        self.routes.append(route)
        return {"tag": f"v{version}"}

    def download(self, dest, version, release, route):
        if self.download_errors:
            raise self.download_errors.pop(0)
        self.install(version, where=dest)
        return release["tag"], dest / self.name

    def precheck(self, new_bin, expected):
        return self.problem

    def configured(self):
        return self.running

    def restart(self):
        self.restarts += 1
        self.on_restart()
        return self.restart_errors.pop(0) if self.restart_errors else None

    def probe(self):
        return self.before

    def verify(self, before):
        return self.verify_error


class Gateway:
    def __init__(self, tmp_path: Path) -> None:
        self.paths = _paths(tmp_path)
        self.xray = FakeCore(self.paths, "xray")
        self.singbox = FakeCore(self.paths, "sing-box")
        self.xray.install("26.10.21")
        self.singbox.install("1.14.3")
        self.out: list[str] = []
        self.t = time.time()

    def job(self) -> cores.Job:
        return cores.Job(
            config.Config(), self.paths, cores={"xray": self.xray, "sing-box": self.singbox},
            ways=[{"mark": None, "bootstrap": None}, {"proxy": ("127.0.0.1", 10809)}],
            out=self.out.append, now=lambda: self.t,
        )

    def state(self) -> dict:
        return cores.load_state(self.paths)

    def leftovers(self) -> list[str]:
        return sorted(item.name for item in self.paths.opt.iterdir())


@pytest.fixture()
def gw(tmp_path):
    return Gateway(tmp_path)


@pytest.fixture
def xray_format_upgrade(gw, monkeypatch):
    class TransitionCore(FakeCore, cores.XrayAdapter):
        def precheck(self, new_bin, expected, *, check_applied=True):
            return cores.XrayAdapter.precheck(self, new_bin, expected, check_applied=check_applied)

    gw.xray = TransitionCore(gw.paths, "xray")
    gw.xray.install("26.11.9")
    paths = (gw.paths.xray_config_file, gw.paths.last_good_file, gw.paths.pending_config_file)
    outbound = {"protocol": "socks", "settings": {"servers": [{
        "address": "127.0.0.1", "port": 18000,
        "users": [{"user": "fixture", "pass": "secret-fixture"}],
    }]}}
    for path in paths:
        atomic_write_json(path, {"outbounds": [outbound]}, mode=0o600)

    def requires_flat(path):
        return gw.xray.version(path) == (26, 12, 1)

    def validate(cfg, path):
        if requires_flat(path) and "servers" in cfg["outbounds"][0]["settings"]:
            return False, "nested settings removed"
        return True, ""

    def check_new(path, applied):
        return validate(applied, path)[1] if applied is not None else ""

    monkeypatch.setattr(cores.binary, "requires_flat_settings", requires_flat)
    monkeypatch.setattr(xrayupdate, "check_new", check_new)
    monkeypatch.setattr(xrayupdate.validate, "validate_config", validate)
    return gw, paths, [path.read_bytes() for path in paths]


def test_xray_format_upgrade_sets_shared_configs_before_restart(xray_format_upgrade):
    gw, paths, before = xray_format_upgrade
    pending = cores._pending_update(gw.paths, "xray")

    def watch_restart():
        assert gw.xray.installed() == "26.12.1"
        assert pending.stat().st_mode & 0o777 == 0o600
        assert json.loads(pending.read_bytes())["xray_configs"].keys() == {
            "applied", "pending", "last_good",
        }
        for path in paths:
            assert json.loads(path.read_bytes())["outbounds"][0]["settings"] == {
                "address": "127.0.0.1", "port": 18000, "user": "fixture", "pass": "secret-fixture",
            }
            assert path.stat().st_mode & 0o777 == 0o600

    gw.xray.on_restart = watch_restart
    assert gw.job().run("xray", "update", "26.12.1") == 0
    shared = [path.read_bytes() for path in paths]
    assert shared != before and not pending.exists()
    gw.xray.on_restart = lambda: None
    assert gw.job().run("xray", "rollback") == 0
    assert gw.xray.installed() == "26.11.9"
    assert [path.read_bytes() for path in paths] == shared


def test_xray_format_upgrade_restores_bytes_when_candidate_does_not_start(xray_format_upgrade):
    gw, paths, before = xray_format_upgrade
    gw.xray.restart_errors = ["candidate did not start", None]
    seen = []
    gw.xray.on_restart = lambda: seen.append((gw.xray.installed(), [p.read_bytes() for p in paths]))
    assert gw.job().run("xray", "update", "26.12.1") == 1
    assert seen[0][0] == "26.12.1" and seen[0][1] != before
    assert seen[1] == ("26.11.9", before)
    assert not cores._pending_update(gw.paths, "xray").exists()


def test_xray_format_upgrade_restores_bytes_if_exchange_fails(xray_format_upgrade, monkeypatch):
    gw, paths, before = xray_format_upgrade

    def fail(_target, _staging):
        assert [path.read_bytes() for path in paths] != before
        raise OSError("fixture exchange failure")

    monkeypatch.setattr(cores, "_exchange_core_dirs", fail)
    assert gw.job().run("xray", "update", "26.12.1") == 1
    assert gw.xray.installed() == "26.11.9" and gw.xray.restarts == 0
    assert [path.read_bytes() for path in paths] == before
    assert not cores._pending_update(gw.paths, "xray").exists()


@pytest.mark.parametrize("stage", ["partial-config", "before-exchange", "after-exchange"])
def test_xray_format_upgrade_recovers_config_bytes_after_interruption(
    xray_format_upgrade, monkeypatch, stage,
):
    gw, paths, before = xray_format_upgrade
    exchange = cores._exchange_core_dirs
    write = xrayupdate.atomic_write_bytes

    class PowerLoss(BaseException):
        pass

    def interrupt(target, staging):
        if stage == "after-exchange":
            exchange(target, staging)
        raise PowerLoss

    def interrupt_write(path, data, **kwargs):
        write(path, data, **kwargs)
        raise PowerLoss

    job = gw.job()
    with monkeypatch.context() as patch:
        if stage == "partial-config":
            patch.setattr(xrayupdate, "atomic_write_bytes", interrupt_write)
        else:
            patch.setattr(cores, "_exchange_core_dirs", interrupt)
        with pytest.raises(PowerLoss):
            job.run("xray", "update", "26.12.1")
    assert [path.read_bytes() for path in paths] != before
    if stage == "partial-config":
        assert [path.read_bytes() for path in paths[1:]] == before[1:]
    assert job.recover("xray", before_start=True) == 0
    assert gw.xray.installed() == "26.11.9" and gw.xray.restarts == 0
    assert [path.read_bytes() for path in paths] == before
    assert not cores._pending_update(gw.paths, "xray").exists()


def test_xray_format_upgrade_preserves_concurrent_config_and_recovery_journal(xray_format_upgrade):
    gw, paths, _ = xray_format_upgrade
    concurrent = {"outbounds": [{"protocol": "freedom"}]}
    gw.xray.on_restart = lambda: atomic_write_json(paths[1], concurrent, mode=0o600)
    gw.xray.verify_error = "fixture verification failure"
    assert gw.job().run("xray", "update", "26.12.1") == 1
    assert json.loads(paths[1].read_bytes()) == concurrent
    assert cores._pending_update(gw.paths, "xray").exists()
    assert (gw.paths.opt / "xray.new" / gw.xray.name).is_file()
    assert gw.xray.restarts == 1


def test_xray_format_upgrade_stops_on_unreadable_pending_config(xray_format_upgrade):
    gw, paths, before = xray_format_upgrade
    paths[2].write_bytes(b"not a config")
    assert gw.job().run("xray", "update", "26.12.1") == 1
    assert gw.xray.installed() == "26.11.9" and gw.xray.restarts == 0
    assert [path.read_bytes() for path in paths] == [*before[:2], b"not a config"]
    assert not cores._pending_update(gw.paths, "xray").exists()
    assert not (gw.paths.opt / "xray.new").exists()


def test_update_keeps_the_previous_version_next_to_the_new_one(gw):
    assert gw.job().run("xray", "update", "26.10.30") == 0
    assert gw.xray.installed() == "26.10.30" and gw.xray.restarts == 1
    assert (cores.prev_dir(gw.paths, "xray") / "xray").read_text(encoding="utf-8") == "26.10.21"
    assert (gw.paths.xray_dir / "geoip.dat").read_text(encoding="utf-8") == "geo 26.10.30"
    entry = gw.state()["xray"]
    assert entry["accepted"] == "26.10.30" and entry["previous"] == "26.10.21"
    assert entry["watch_until"] == gw.t + cores.WATCH_SECONDS
    assert gw.state()["job"]["state"] == "ok"
    assert gw.leftovers() == ["sing-box", "xray", "xray.prev"]
    assert "Xray обновлён: 26.10.21 → 26.10.30, проверки пройдены" in gw.out[0]
    assert any(e.startswith("cores: Xray обновлён") for e in _events(gw.paths))
    assert cores.previous(gw.paths, "xray") == "26.10.21"
    assert cores.watching(gw.paths, "xray", gw.t + 60)
    assert not cores.watching(gw.paths, "xray", gw.t + cores.WATCH_SECONDS + 1)
    assert cores.allowed(gw.paths, "xray", (26, 10, 30))
    assert cores.allowed(gw.paths, "xray", cores.parse(config.XRAY_VERSION))
    # Следующее обновление: прежней становится 26.10.30, а 26.10.21 больше не хранится.
    assert gw.job().run("xray", "update", "26.11.4") == 0
    assert cores.previous(gw.paths, "xray") == "26.10.30"
    assert gw.leftovers() == ["sing-box", "xray", "xray.prev"]


@pytest.mark.parametrize(("core", "wanted"), [("xray", "26.10.30"), ("sing-box", "1.14.4")])
def test_update_keeps_active_path_and_previous_bundle_during_verification(
    gw, monkeypatch, core, wanted,
):
    current = cores.core_bin(gw.paths, core)
    previous = cores.prev_dir(gw.paths, core) / current.name
    staging = current.parent.with_name(current.parent.name + ".new") / current.name
    adapter = gw.job().cores[core]
    adapter.install("1.0.0", where=previous.parent)
    original_inode, previous_inode = current.stat().st_ino, previous.stat().st_ino
    replace = os.replace
    checks = []

    def guarded_replace(src, dst):
        assert current.parent not in (Path(src), Path(dst))
        return replace(src, dst)

    def verify(_before):
        checks.append(current.read_text(encoding="utf-8"))
        assert staging.stat().st_ino == original_inode
        assert previous.stat().st_ino == previous_inode
        return ""

    monkeypatch.setattr(os, "replace", guarded_replace)
    monkeypatch.setattr(adapter, "verify", verify)
    assert gw.job().run(core, "update", wanted) == 0
    assert checks == [wanted]
    assert previous.stat().st_ino == original_inode
    assert not staging.parent.exists()
    assert not cores._pending_update(gw.paths, core).exists()


@pytest.mark.parametrize("fail_at", ["activate", "publish_previous", "reverse"])
def test_update_exchange_failure_preserves_the_old_bundles(gw, monkeypatch, fail_at):
    current = gw.paths.xray_dir
    previous = cores.prev_dir(gw.paths, "xray")
    staging = current.with_name("xray.new")
    gw.xray.install("26.10.20", where=previous)
    cores.save_state(gw.paths, {"xray": {
        "accepted": "26.10.21", "previous": "26.10.20", "watch_until": gw.t + 600,
    }})
    exchange = cores._exchange_core_dirs
    updates = []

    def swap(first, second):
        updates.append((first, second))
        if ((fail_at == "activate" and len(updates) == 1)
                or (fail_at == "publish_previous" and first == staging and second == previous)
                or (fail_at == "reverse" and len(updates) == 2)):
            raise OSError(errno.EOPNOTSUPP, "exchange unavailable")
        exchange(first, second)

    if fail_at == "reverse":
        gw.xray.verify_error = "нет ответа"
    monkeypatch.setattr(cores, "_exchange_core_dirs", swap)
    assert gw.job().run("xray", "update", "26.10.30") == 1
    assert (previous / "xray").read_text(encoding="utf-8") == "26.10.20"
    if fail_at == "reverse":
        assert gw.xray.installed() == "26.10.30"
        assert (staging / "xray").read_text(encoding="utf-8") == "26.10.21"
        assert cores._pending_update(gw.paths, "xray").exists()
        assert not cores.watching(gw.paths, "xray", gw.t)
        assert gw.state()["xray"]["accepted"] == ""
        assert "Обратный обмен не выполнен" in gw.out[-1]
    else:
        assert gw.xray.installed() == "26.10.21"
        assert not staging.exists() and not cores._pending_update(gw.paths, "xray").exists()
        assert cores.previous(gw.paths, "xray") == "26.10.20"
        assert gw.xray.restarts == (2 if fail_at == "publish_previous" else 0)


def test_interrupted_update_blocks_retry_and_manual_rollback(gw, monkeypatch):
    previous = cores.prev_dir(gw.paths, "xray")
    gw.xray.install("26.10.20", where=previous)
    cores.save_state(gw.paths, {"xray": {"previous": "26.10.20", "watch_until": gw.t + 600}})

    def stop(_before):
        raise SystemExit("interrupted after the exchange")

    monkeypatch.setattr(gw.xray, "verify", stop)
    with pytest.raises(SystemExit):
        gw.job().run("xray", "update", "26.10.30")
    assert gw.job().run("xray", "update", "26.11.4") == 1
    assert gw.job().run("xray", "rollback") == 1
    assert all("незавершённое обновление" in message for message in gw.out[-2:])
    assert gw.xray.installed() == "26.10.30"
    assert (gw.paths.opt / "xray.new" / "xray").read_text(encoding="utf-8") == "26.10.21"
    assert (previous / "xray").read_text(encoding="utf-8") == "26.10.20"
    assert not cores.watching(gw.paths, "xray", gw.t)


@pytest.mark.parametrize(("core", "wanted"), [("xray", "26.10.30"), ("sing-box", "1.14.4")])
def test_service_recovers_interrupted_update_without_a_request(gw, monkeypatch, core, wanted):
    job = gw.job()
    adapter = job.cores[core]
    prior = adapter.installed()
    target = cores.core_dir(gw.paths, core)
    previous = cores.prev_dir(gw.paths, core)
    original_inode = target.stat().st_ino
    adapter.install("1.0.0", where=previous)
    previous_inode = previous.stat().st_ino
    cores.save_state(gw.paths, {core: {"previous": "1.0.0", "watch_until": gw.t + 60}})

    def stop(_before):
        raise SystemExit("interrupted during verification")

    monkeypatch.setattr(adapter, "verify", stop)
    with pytest.raises(SystemExit):
        job.run(core, "update", wanted)
    assert not gw.paths.cores_request_file.exists()
    assert cores.run_request(config.Config(), gw.paths, job=gw.job()) == 0
    assert target.stat().st_ino == original_inode and adapter.installed() == prior
    assert previous.stat().st_ino == previous_inode and cores.previous(gw.paths, core) == "1.0.0"
    assert sorted(item.name for item in gw.paths.opt.iterdir()) == sorted(
        [*cores.CORES, previous.name])
    assert adapter.restarts == 2
    assert gw.state()["job"]["action"] == "recover" and gw.state()["job"]["state"] == "ok"
    assert gw.state()[core]["rejected"]["version"] == wanted
    assert job.recover() == 0 and adapter.restarts == 2


@pytest.mark.parametrize("exchange_done", [False, True])
def test_recovery_accepts_legacy_activation_marker(gw, exchange_done):
    target, staging = gw.paths.xray_dir, gw.paths.opt / "xray.new"
    original_inode = target.stat().st_ino
    gw.xray.install("26.10.30", where=staging)
    pending = cores._pending_update(gw.paths, "xray")
    atomic_write_json(pending, {"from": "26.10.21", "to": "26.10.30"})
    if exchange_done:
        cores._exchange_core_dirs(target, staging)
    assert gw.job().recover() == 0
    assert target.stat().st_ino == original_inode
    assert not pending.exists() and not staging.exists()


@pytest.mark.parametrize("core", cores.CORES)
def test_boot_recovers_only_its_core_without_restarting_a_service(gw, core):
    job = gw.job()
    original_version = job.cores[core].installed()
    original_inodes = {}
    for name, candidate in (("xray", "26.10.30"), ("sing-box", "1.14.4")):
        adapter = job.cores[name]
        target = cores.core_dir(gw.paths, name)
        staging = target.with_name(target.name + ".new")
        original_inodes[name] = target.stat().st_ino
        adapter.install(candidate, where=staging)
        atomic_write_json(cores._pending_update(gw.paths, name), {
            "phase": "activating", "from": adapter.installed(), "to": candidate,
            "old_inode": target.stat().st_ino, "new_inode": staging.stat().st_ino,
        })
        cores._exchange_core_dirs(target, staging)

    other_core = next(name for name in cores.CORES if name != core)
    request = gw.paths.cores_request_file
    atomic_write_json(request, {"core": other_core, "action": "update",
                                "version": cores.baseline(other_core)}, mode=0o600)
    queued = request.read_bytes()
    assert job.recover(core, before_start=True) == 0
    assert cores.core_dir(gw.paths, core).stat().st_ino == original_inodes[core]
    assert job.cores[core].installed() == original_version
    assert cores.pending_updates(gw.paths) == (other_core,)
    assert request.read_bytes() == queued
    assert gw.state()["job"]["reason"] == "boot"
    assert gw.xray.restarts == gw.singbox.restarts == 0


def test_boot_recovery_does_not_wait_while_configuration_starts_a_core(gw):
    atomic_write_json(cores._pending_update(gw.paths, "xray"), {"phase": "activating"})
    with cores.file_lock(gw.paths.lock_file):
        assert gw.job().recover("xray", before_start=True) == 1
    assert gw.state()["job"]["state"] == "failed"
    assert cores.pending_updates(gw.paths) == ("xray",)
    assert gw.xray.restarts == 0


def _assert_boot_sandbox():
    status_text = Path("/proc/self/status").read_text(encoding="ascii")
    fields = dict(line.split(":", 1) for line in status_text.splitlines())
    assert fields["Umask"].strip() == "0077"
    assert fields["NoNewPrivs"].strip() == "1"
    for field in ("CapEff", "CapPrm", "CapBnd"):
        assert int(fields[field], 16) == 1 << 12  # CAP_NET_ADMIN
    assert Path("/proc/self/ns/net").stat().st_ino != int(os.environ["XGW_R05_HOST_NETNS"])


@pytest.mark.skipif(not os.environ.get("XGW_R05_HOST_NETNS"),
                    reason="requires the isolated systemd recovery acceptance")
@pytest.mark.parametrize("core", cores.CORES)
@pytest.mark.parametrize("phase", ["activating", "verified"])
def test_boot_recovery_with_restricted_systemd_unit(tmp_path, monkeypatch, core, phase):
    _assert_boot_sandbox()
    paths = _paths(tmp_path / "gateway")
    monkeypatch.setenv("XGW_ROOT", str(paths.root))
    job = cores.Job(config.Config(), paths)
    adapter = job.cores[core]
    monkeypatch.setattr(adapter, "restart", lambda: pytest.fail("boot recovery restarted a core"))
    name = cores.core_bin(paths, core).name
    source_var = "XGW_R05_XRAY_BIN" if core == "xray" else "XGW_R05_SINGBOX_BIN"
    source = Path(os.environ[source_var])
    real_version = adapter.version(source)
    assert real_version is not None
    real = cores.version_text(real_version)
    fixture = "99.0.0"
    assert real != fixture
    old, new = (real, fixture) if phase == "activating" else (fixture, real)
    target = cores.core_dir(paths, core)
    staging = target.with_name(target.name + ".new")
    target.mkdir(parents=True)
    staging.mkdir()
    real_dir, fixture_dir = (staging, target) if phase == "activating" else (target, staging)
    shutil.copyfile(source, real_dir / name)
    (real_dir / name).chmod(0o755)
    fixture_label = "Xray" if core == "xray" else "sing-box version"
    test_bin = fixture_dir / name
    test_bin.write_text(f"#!/bin/sh\nprintf '%s\\n' '{fixture_label} {fixture}'\n",
                        encoding="ascii")
    test_bin.chmod(0o755)

    if core == "xray":
        applied = {
            "inbounds": [{"tag": "tun-in", "protocol": "tun",
                          "settings": {"name": "xgw-r05-tun", "mtu": 1500}}],
            "outbounds": [{"tag": "direct", "protocol": "freedom"}],
        }
        config_path, validator = paths.xray_config_file, xray_validate
    else:
        applied = {"outbounds": [{"type": "direct", "tag": "direct"}]}
        config_path, validator = paths.singbox_config_file, singbox_generator
    atomic_write_json(config_path, applied, mode=0o640)
    before = config_path.read_bytes()
    real_inode = real_dir.stat().st_ino
    pending = cores._pending_update(paths, core)
    atomic_write_json(pending, {
        "phase": phase, "from": old, "to": new, "old_inode": staging.stat().st_ino,
        "new_inode": target.stat().st_ino, "watch": False,
    }, mode=0o600)
    request = paths.cores_request_file
    queued = None
    if phase == "verified":
        other_core = next(name for name in cores.CORES if name != core)
        atomic_write_json(request, {"core": other_core, "action": "update",
                                    "version": cores.baseline(other_core)}, mode=0o600)
        queued = request.read_bytes()
    check = validator.validate_config
    verdicts = []

    def observe_validation(*args, **kwargs):
        result = check(*args, **kwargs)
        verdicts.append(result[0])
        return result

    monkeypatch.setattr(validator, "validate_config", observe_validation)
    assert job.recover(core, before_start=True) == 0
    assert verdicts == [True]
    assert target.stat().st_ino == real_inode
    assert not pending.exists() and not staging.exists()
    assert config_path.read_bytes() == before
    assert cores._job_lock(paths).stat().st_mode & 0o777 == 0o600
    state = cores.load_state(paths)
    assert state["job"]["state"] == "ok" and state[core]["accepted"] == real
    assert any(event.startswith("cores: ") for event in _events(paths))
    if phase == "verified":
        assert adapter.version(cores.prev_dir(paths, core) / name) == cores.parse(old)
        assert request.read_bytes() == queued
    else:
        assert not request.exists()


@pytest.mark.skipif(not os.environ.get("XGW_R05_TRANSITION_ROOT"),
                    reason="requires the isolated Xray transition recovery acceptance")
@pytest.mark.parametrize("stage", ["partial-config", "after-exchange", "conflict", "verified"])
def test_boot_recovers_xray_transition_with_restricted_systemd_unit(monkeypatch, stage):
    _assert_boot_sandbox()
    paths = Paths(Path(os.environ["XGW_R05_TRANSITION_ROOT"]) / stage)
    monkeypatch.setenv("XGW_ROOT", str(paths.root))
    with pytest.raises(OSError) as exc:
        (paths.etc / "outside-policy").touch()
    assert exc.value.errno == errno.EROFS

    target = paths.xray_dir
    active = paths.xray_bin
    stable = Path(os.environ["XGW_R05_XRAY_BIN"])
    flat = Path(os.environ["XGW_R05_FLAT_XRAY_BIN"])
    target.mkdir()
    shutil.copyfile(stable, active)
    active.chmod(0o755)
    backup_inode = target.stat().st_ino
    stable_version = cores.read_version("xray", active)
    assert stable_version is not None
    assert cores.read_version("xray", flat) == stable_version
    assert not cores.binary.requires_flat_settings(active)
    assert cores.binary.requires_flat_settings(flat)

    configs = (paths.xray_config_file, paths.last_good_file, paths.pending_config_file)
    modes = (0o640, 0o600, 0o640)
    outbound = {"protocol": "socks", "settings": {
        "servers": [{"address": "127.0.0.1", "port": 18000}],
    }}
    original = json.dumps({"outbounds": [outbound]}).encode()
    for path, mode in zip(configs, modes, strict=True):
        atomic_write_bytes(path, original, mode=mode)
    group = paths.xray_config_dir.stat().st_gid
    assert group != 0
    assert [path.stat().st_gid for path in configs] == [group, 0, group]

    class PowerLoss(BaseException):
        pass

    read_version = cores.read_version
    exchange = cores._exchange_core_dirs
    write = xrayupdate.atomic_write_bytes
    fixture_version = (99, 0, 0)
    candidate_inode = None

    def download(_adapter, directory, version, _release, _route):
        nonlocal candidate_inode
        directory.mkdir()
        downloaded = directory / active.name
        shutil.copyfile(flat, downloaded)
        downloaded.chmod(0o755)
        candidate_inode = downloaded.stat().st_ino
        return version, downloaded

    def version(core, path):
        # Both pinned ELFs print the same release. Only the job's identity check uses this alias.
        if core == "xray" and path.is_file() and path.stat().st_ino == candidate_inode:
            return fixture_version
        return read_version(core, path)

    def cut_during_write(path, data, **kwargs):
        write(path, data, **kwargs)
        raise PowerLoss

    def cut_after_exchange(first, second):
        exchange(first, second)
        raise PowerLoss

    def cut_after_verified(_first, _second):
        raise PowerLoss

    monkeypatch.setattr(cores, "read_version", version)
    monkeypatch.setattr(cores.XrayAdapter, "release", lambda *_args: None)
    monkeypatch.setattr(cores.XrayAdapter, "download", download)
    monkeypatch.setattr(cores.XrayAdapter, "probe", lambda _self: None)
    monkeypatch.setattr(cores.XrayAdapter, "restart", lambda _self: None)
    job = cores.Job(config.Config(), paths, ways=[{}])
    with monkeypatch.context() as patch:
        if stage == "partial-config":
            patch.setattr(xrayupdate, "atomic_write_bytes", cut_during_write)
        elif stage == "verified":
            patch.setattr(cores.Job, "_publish_previous", staticmethod(cut_after_verified))
        else:
            patch.setattr(cores, "_exchange_core_dirs", cut_after_exchange)
        with pytest.raises(PowerLoss):
            job.run("xray", "update", cores.version_text(fixture_version))

    pending = cores._pending_update(paths, "xray")
    staging = target.with_name("xray.new")
    journal = pending.read_bytes()
    assert stat.S_IMODE(pending.stat().st_mode) == 0o600
    assert set(json.loads(journal)["xray_configs"]) == {"applied", "pending", "last_good"}
    staged = [path.read_bytes() for path in configs]
    assert [data != original for data in staged] == (
        [True, False, False] if stage == "partial-config" else [True, True, True]
    )
    if stage == "conflict":
        configs[1].write_bytes(original + b"\n")

    monkeypatch.setattr(cores.XrayAdapter, "restart",
                        lambda _self: pytest.fail("boot recovery restarted Xray"))
    result = cli.main(["cores", "recover", "xray", "--before-start"])
    assert result == (1 if stage == "conflict" else 0)
    state = cores.load_state(paths)
    assert state["job"]["reason"] == "boot"
    assert stat.S_IMODE(cores._job_lock(paths).stat().st_mode) == 0o600
    if stage == "conflict":
        assert "Журнал сохранён" in state["job"]["text"]
        assert pending.read_bytes() == journal
        assert target.stat().st_ino == backup_inode
        assert (staging / active.name).stat().st_ino == candidate_inode
        assert [path.read_bytes() for path in configs] == [staged[0], original + b"\n", staged[2]]
        return

    assert not pending.exists() and not staging.exists()
    assert state["job"]["state"] == "ok"
    assert [stat.S_IMODE(path.stat().st_mode) for path in configs] == list(modes)
    assert [(path.stat().st_uid, path.stat().st_gid) for path in configs] == [
        (0, group), (0, 0), (0, group),
    ]
    if stage == "verified":
        assert active.stat().st_ino == candidate_inode
        assert cores.prev_dir(paths, "xray").stat().st_ino == backup_inode
        assert [path.read_bytes() for path in configs] == staged
    else:
        assert target.stat().st_ino == backup_inode
        assert [path.read_bytes() for path in configs] == [original] * len(configs)
    assert xray_validate.validate_config(json.loads(configs[0].read_bytes()), active)[0] is True


@pytest.mark.parametrize("previous_published", [False, True])
def test_recovery_completes_verified_update(gw, monkeypatch, previous_published):
    job = gw.job()
    target = gw.paths.xray_dir
    original_inode = target.stat().st_ino
    previous = cores.prev_dir(gw.paths, "xray")
    # A prior rollback bundle can have the same version as the downloaded candidate.
    gw.xray.install("26.10.30", where=previous)
    publish = job._publish_previous

    def stop(staging, prev):
        if previous_published:
            publish(staging, prev)
        raise SystemExit("interrupted while publishing previous")

    monkeypatch.setattr(job, "_publish_previous", stop)
    with pytest.raises(SystemExit):
        job.run("xray", "update", "26.10.30")
    assert gw.job().recover() == 0
    assert not (gw.paths.opt / "xray.new").exists()
    assert not cores._pending_update(gw.paths, "xray").exists()
    assert previous.stat().st_ino == original_inode
    assert gw.xray.installed() == "26.10.30" and gw.xray.restarts == 1
    assert cores.previous(gw.paths, "xray") == "26.10.21"
    assert cores.watching(gw.paths, "xray", gw.t)


@pytest.mark.parametrize("blocker", ["journal", "inode", "config", "restart"])
def test_recovery_preserves_the_journal_and_bundles_on_failure(gw, blocker):
    target, staging = gw.paths.xray_dir, gw.paths.opt / "xray.new"
    pending = cores._pending_update(gw.paths, "xray")
    gw.xray.install("26.10.30", where=staging)
    journal = {
        "from": "26.10.21", "to": "26.10.30", "phase": "activating",
        "old_inode": target.stat().st_ino, "new_inode": staging.stat().st_ino,
    }
    cores._exchange_core_dirs(target, staging)
    if blocker == "inode":
        staging.rename(staging.with_name("original-saved"))
        gw.xray.install("26.10.21", where=staging)
    if blocker == "config":
        gw.xray.problem = "конфиг не подходит"
    if blocker == "restart":
        gw.xray.restart_errors = ["служба не отвечает"]
    atomic_write_json(pending, journal if blocker != "journal" else {"phase": "verified"})
    before = sorted([target.stat().st_ino, staging.stat().st_ino])
    assert gw.job().recover() == 1
    assert pending.exists()
    assert sorted([target.stat().st_ino, staging.stat().st_ino]) == before
    if blocker == "restart":
        assert gw.xray.installed() == "26.10.21"  # second attempt should only retry the restart
        assert gw.job().recover() == 0
        assert not pending.exists() and not staging.exists()
    else:
        assert gw.xray.installed() == "26.10.30" and gw.xray.restarts == 0


def test_update_syncs_files_layout_and_state_before_retiring_the_journal(gw, monkeypatch):
    target = gw.paths.xray_dir
    staging = target.with_name("xray.new")
    previous = cores.prev_dir(gw.paths, "xray")
    pending = cores._pending_update(gw.paths, "xray")
    gw.xray.install("26.10.20", where=previous)
    history = []
    sync = cores.sync_directory
    save = cores.save_state
    exchange = cores._exchange_core_dirs

    def synced(directory):
        sync(directory)
        history.append(("sync", directory.name, pending.exists()))

    def swapped(first, second):
        history.append(("exchange", first.name, second.name))
        exchange(first, second)

    def saved(paths, state):
        save(paths, state)
        if state.get("xray", {}).get("accepted") == "26.10.30" and pending.exists():
            history.append(("accepted",))

    monkeypatch.setattr(cores, "sync_directory", synced)
    monkeypatch.setattr(cores, "_exchange_core_dirs", swapped)
    monkeypatch.setattr(cores, "save_state", saved)
    gw.xray.on_restart = lambda: history.append(("restart",))
    assert gw.job().run("xray", "update", "26.10.30") == 0
    assert history == [
        ("sync", staging.name, False),
        ("sync", target.name, False),
        ("exchange", target.name, staging.name),
        ("sync", target.parent.name, True),
        ("restart",),
        ("exchange", staging.name, previous.name),
        ("sync", target.parent.name, True),
        ("accepted",),
        ("sync", target.parent.name, False),
    ]
    assert not staging.exists() and not pending.exists()


def test_update_cannot_activate_when_syncing_a_staged_asset_fails(gw, monkeypatch):
    target = gw.paths.xray_dir
    staging = target.with_name("xray.new")
    original = gw.xray.installed()
    sync = os.fsync
    touched = []

    def failing(fd):
        path = os.readlink(f"/proc/self/fd/{fd}")
        if path == str(staging / "geoip.dat"):
            touched.append(path)
            raise OSError(errno.EIO, "staged geoip.dat not synced")
        sync(fd)

    monkeypatch.setattr(os, "fsync", failing)
    assert gw.job().run("xray", "update", "26.10.30") == 1
    assert len(touched) == 1
    assert gw.xray.installed() == original and gw.xray.restarts == 0
    assert not cores._pending_update(gw.paths, "xray").exists()


@pytest.mark.parametrize(("barrier", "phase", "restart_count"), [
    ("input", None, 0),
    ("activate", "activating", 0),
    ("publish", "verified", 1),
    ("retire", None, 1),
])
def test_update_keeps_a_recoverable_layout_when_directory_sync_fails(
    gw, monkeypatch, barrier, phase, restart_count,
):
    target = gw.paths.xray_dir
    staging = target.with_name("xray.new")
    previous = cores.prev_dir(gw.paths, "xray")
    pending = cores._pending_update(gw.paths, "xray")
    gw.xray.install("26.10.20", where=previous)
    original = target.stat().st_ino
    sync = cores.sync_directory
    syncs = []

    def failing(directory):
        if directory == staging and barrier == "input":
            raise OSError(errno.EIO, "cannot sync staged files")
        if directory == target.parent:
            syncs.append(directory)
            if len(syncs) == {"activate": 1, "publish": 2, "retire": 3}.get(barrier):
                raise OSError(errno.EIO, "cannot sync layout")
        sync(directory)

    with monkeypatch.context() as m:
        m.setattr(cores, "sync_directory", failing)
        assert gw.job().run("xray", "update", "26.10.30") == 1
    assert gw.state()["job"]["state"] == "failed"
    assert gw.xray.restarts == restart_count
    assert (cores._read(pending).get("phase") if pending.exists() else None) == phase
    if barrier == "input":
        assert target.stat().st_ino == original
    elif barrier == "activate":
        assert staging.stat().st_ino == original
        assert gw.job().recover("xray", before_start=True) == 0
        assert target.stat().st_ino == original
    else:
        assert previous.stat().st_ino == original
        assert (staging / "xray").read_text(encoding="utf-8") == "26.10.20"
        assert gw.job().recover("xray", before_start=True) == 0
        assert gw.xray.installed() == "26.10.30"
        assert gw.state()["xray"]["accepted"] == "26.10.30"


@pytest.mark.parametrize("failure", ["journal", "state"])
def test_update_requires_durable_journal_and_accepted_state(gw, monkeypatch, failure):
    from xgw import paths as path_io

    target = gw.paths.xray_dir
    previous = cores.prev_dir(gw.paths, "xray")
    pending = cores._pending_update(gw.paths, "xray")
    original = target.stat().st_ino
    sync = path_io.sync_directory

    def failing(directory):
        if failure == "journal" and directory == target.parent and pending.exists():
            raise OSError(errno.EIO, "cannot sync journal")
        if (failure == "state" and directory == gw.paths.var
                and gw.state().get("xray", {}).get("accepted") == "26.10.30"):
            raise OSError(errno.EIO, "cannot sync accepted state")
        sync(directory)

    with monkeypatch.context() as m:
        m.setattr(path_io, "sync_directory", failing)
        assert gw.job().run("xray", "update", "26.10.30") == 1
    assert pending.exists()
    if failure == "journal":
        assert target.stat().st_ino == original and not previous.exists()
        assert gw.xray.restarts == 0
    else:
        assert previous.stat().st_ino == original and gw.xray.restarts == 1
        assert gw.job().recover("xray", before_start=True) == 0
        assert gw.state()["xray"]["accepted"] == "26.10.30"


def test_update_state_write_failure_keeps_recovery_marker(gw, monkeypatch):
    save = cores.save_state

    def save_or_fail(paths, state):
        if state.get("xray", {}).get("accepted") == "26.10.30":
            raise OSError("state write failed")
        save(paths, state)

    monkeypatch.setattr(cores, "save_state", save_or_fail)
    assert gw.job().run("xray", "update", "26.10.30") == 1
    assert gw.state()["job"]["state"] == "failed"
    assert gw.xray.installed() == "26.10.30"
    assert (cores.prev_dir(gw.paths, "xray") / "xray").read_text(encoding="utf-8") == "26.10.21"
    assert cores._pending_update(gw.paths, "xray").exists()
    assert gw.job().run("xray", "rollback") == 1
    assert "незавершённое обновление" in gw.out[-1]


def test_core_jobs_cannot_overlap(gw):
    lock = gw.paths.cores_state_file.with_suffix(".lock")
    with cores.file_lock(lock):
        assert gw.job().run("xray", "update", "26.10.30") == 1
    assert gw.state() == {}
    assert gw.xray.installed() == "26.10.21"
    assert not gw.xray.routes


def test_unsuitable_release_is_rejected_before_anything_is_replaced(gw):
    gw.xray.problem = "рабочий конфиг не проходит xray run -test: unknown field"
    assert gw.job().run("xray", "update", "26.10.30") == 1
    assert gw.xray.installed() == "26.10.21" and gw.xray.restarts == 0
    assert gw.leftovers() == ["sing-box", "xray"]
    assert "не подходит" in gw.out[0] and "Стоит прежний 26.10.21" in gw.out[0]
    assert gw.state()["xray"]["rejected"]["version"] == "26.10.30"
    assert gw.state()["job"]["state"] == "failed"
    assert not cores.allowed(gw.paths, "xray", (26, 10, 30))


@pytest.mark.parametrize("failure", ["restart", "e2e", "restart_exception", "e2e_exception"])
def test_new_core_that_fails_its_checks_is_replaced_by_the_old_one(gw, monkeypatch, failure):
    # Было и прежнее обновление: его «прежняя версия» должна остаться на месте.
    gw.xray.install("26.10.20", where=cores.prev_dir(gw.paths, "xray"))
    cores.save_state(gw.paths, {"xray": {"accepted": "26.10.21", "previous": "26.10.20"}})
    if failure == "restart":
        gw.xray.restart_errors = ["API не отвечает 15 с (нет связи с ядром)"]
    elif failure == "e2e":
        gw.xray.verify_error = "запрос в интернет через серверы не проходит 45 с"
    elif failure == "restart_exception":
        def after_restart():
            if gw.xray.restarts == 1:
                raise OSError("не запустился")

        gw.xray.on_restart = after_restart
    else:
        def verify(_before):
            raise OSError("нет ответа во время проверки")

        monkeypatch.setattr(gw.xray, "verify", verify)
    assert gw.job().run("xray", "update", "26.10.30") == 1
    assert gw.xray.installed() == "26.10.21"
    assert (gw.paths.xray_dir / "geoip.dat").read_text(encoding="utf-8") == "geo 26.10.21"
    assert gw.xray.restarts == 2  # новая версия и снова прежняя
    assert cores.previous(gw.paths, "xray") == "26.10.20"
    assert gw.leftovers() == ["sing-box", "xray", "xray.prev"]
    assert "не прошёл проверку" in gw.out[0] and "возвращён прежний 26.10.21" in gw.out[0]
    assert gw.state()["xray"]["rejected"]["version"] == "26.10.30"
    assert gw.state()["xray"]["accepted"] == "26.10.21"


def test_e2e_is_skipped_when_it_did_not_work_before_the_update(gw):
    gw.xray.before = None
    gw.xray.verify_error = "не должна вызываться"
    assert gw.job().run("xray", "update", "26.10.30") == 0
    assert "не проверялся: он не проходил и до обновления" in gw.out[0]


def test_core_that_is_not_running_is_replaced_without_restart_or_watch(gw):
    gw.singbox.running = False
    assert gw.job().run("sing-box", "update", "1.14.4") == 0
    assert gw.singbox.restarts == 0 and gw.singbox.installed() == "1.14.4"
    assert gw.state()["sing-box"]["watch_until"] == 0
    assert "сейчас не запущен" in gw.out[0]


def test_download_tries_xray_after_the_direct_way_and_reports_both(gw):
    gw.xray.download_errors = [FetchError("напрямую: таймаут")]
    assert gw.job().run("xray", "update", "26.10.30") == 0
    assert [("proxy" in route) for route in gw.xray.routes] == [False, True]
    gw.xray.download_errors = [FetchError("напрямую: таймаут"), BinaryError("SHA-256 не совпал")]
    assert gw.job().run("xray", "update", "26.11.4") == 1
    assert "не загружен" in gw.out[-1] and "SHA-256" in gw.out[-1]
    assert gw.xray.installed() == "26.10.30" and not (gw.paths.opt / "xray.new").exists()


def test_rollback_returns_the_previous_version_and_forgets_the_rejected_one(gw):
    assert gw.job().run("xray", "update", "26.10.30") == 0
    gw.t += 3600
    assert gw.job().run("xray", "rollback", reason="panel") == 0
    assert gw.xray.installed() == "26.10.21" and gw.leftovers() == ["sing-box", "xray"]
    entry = gw.state()["xray"]
    assert entry["accepted"] == "26.10.21" and entry["previous"] == "" and entry["watch_until"] == 0
    assert entry["rejected"]["version"] == "26.10.30"
    assert "Xray 26.10.30 убран, возвращён прежний 26.10.21" in gw.out[-1]
    assert cores.previous(gw.paths, "xray") == ""
    assert not cores.allowed(gw.paths, "xray", (26, 10, 30))
    assert gw.job().run("xray", "rollback") == 1
    assert "возвращаться не к чему" in gw.out[-1]


def test_rollback_from_the_watch_says_why(gw):
    assert gw.job().run("sing-box", "update", "1.14.4") == 0
    assert gw.job().run("sing-box", "rollback", reason="watch") == 0
    assert "перестал отвечать — шлюз вернул прежний 1.14.3" in gw.out[-1]


@pytest.mark.parametrize(("core", "current_version"), [
    ("xray", config.XRAY_VERSION), ("sing-box", config.SINGBOX_VERSION),
])
def test_rollback_exchanges_two_existing_core_directories(gw, monkeypatch, core, current_version):
    original_version = gw.job().cores[core].installed()
    assert gw.job().run(core, "update", current_version) == 0
    current = cores.core_bin(gw.paths, core)
    previous = cores.prev_dir(gw.paths, core) / current.name
    original_inode, previous_inode = current.stat().st_ino, previous.stat().st_ino
    adapter = gw.job().cores[core]
    replace = os.replace

    def guarded_replace(src, dst):
        assert current.parent not in (Path(src), Path(dst))
        return replace(src, dst)

    def restart():
        assert current.stat().st_ino == previous_inode
        assert previous.stat().st_ino == original_inode

    monkeypatch.setattr(os, "replace", guarded_replace)
    monkeypatch.setattr(adapter, "restart", restart)
    assert gw.job().run(core, "rollback") == 0
    assert current.stat().st_ino == previous_inode
    assert not previous.exists()
    assert gw.state()[core]["accepted"] == original_version
    assert cores.allowed(gw.paths, core, cores.parse(original_version))


@pytest.mark.parametrize("failure", ["return", "exception"])
def test_rollback_keeps_the_current_core_when_the_old_one_does_not_start(gw, monkeypatch, failure):
    assert gw.job().run("xray", "update", "26.10.30") == 0
    attempts = []

    def restart():
        attempts.append(gw.xray.installed())
        if len(attempts) == 1:
            if failure == "exception":
                raise OSError("не запустился")
            return "не запустился"
        return None

    monkeypatch.setattr(gw.xray, "restart", restart)
    assert gw.job().run("xray", "rollback") == 1
    assert attempts == ["26.10.21", "26.10.30"]
    assert gw.xray.installed() == "26.10.30" and cores.previous(gw.paths, "xray") == "26.10.21"
    assert "прежний Xray 26.10.21 не поднялся" in gw.out[-1]


@pytest.mark.parametrize("fail_reverse", [False, True])
def test_rollback_exchange_failure_preserves_both_versions(gw, monkeypatch, fail_reverse):
    assert gw.job().run("xray", "update", "26.10.30") == 0
    assert gw.xray.restarts == 1
    exchange = cores._exchange_core_dirs
    calls = []

    def fail(current, previous):
        calls.append((current, previous))
        if fail_reverse and len(calls) == 1:
            return exchange(current, previous)
        raise OSError(errno.EOPNOTSUPP, "exchange unavailable")

    if fail_reverse:
        gw.xray.restart_errors = ["не запустился"]
    monkeypatch.setattr(cores, "_exchange_core_dirs", fail)
    assert gw.job().run("xray", "rollback") == 1
    assert gw.leftovers() == ["sing-box", "xray", "xray.prev"]
    if fail_reverse:
        assert gw.xray.restarts == 2 and len(calls) == 2
        assert gw.xray.installed() == "26.10.21"
        assert (cores.prev_dir(gw.paths, "xray") / "xray").read_text(encoding="utf-8") == "26.10.30"
        assert gw.state()["xray"]["accepted"] == ""
        assert not cores.previous(gw.paths, "xray")
        assert not cores.watching(gw.paths, "xray", gw.t)
        assert "Оба комплекта сохранены" in gw.out[-1]
    else:
        assert gw.xray.restarts == 1 and len(calls) == 1
        assert gw.xray.installed() == "26.10.30" and cores.previous(gw.paths, "xray") == "26.10.21"
        assert "обмен каталогов Xray не выполнен" in gw.out[-1]


def test_rollback_records_returned_version_if_rejected_directory_cannot_be_retired(gw, monkeypatch):
    assert gw.job().run("xray", "update", "26.10.30") == 0
    previous = cores.prev_dir(gw.paths, "xray")
    replace = os.replace

    def fail_retirement(src, dst):
        if Path(src) == previous:
            raise OSError(errno.EACCES, "cannot retire directory")
        return replace(src, dst)

    monkeypatch.setattr(os, "replace", fail_retirement)
    assert gw.job().run("xray", "rollback") == 1
    assert gw.xray.installed() == "26.10.21"
    assert (previous / "xray").read_text(encoding="utf-8") == "26.10.30"
    assert gw.state()["xray"]["accepted"] == "26.10.21"
    assert not cores.previous(gw.paths, "xray")
    assert "остался в каталоге .prev" in gw.out[-1]


def test_rollback_refuses_an_old_core_that_does_not_accept_the_config(gw):
    assert gw.job().run("xray", "update", "26.10.30") == 0
    gw.xray.problem = "рабочий конфиг не проходит xray run -test"
    assert gw.job().run("xray", "rollback") == 1
    assert gw.xray.installed() == "26.10.30" and gw.xray.restarts == 1


def test_update_needs_an_installed_core_and_a_version(gw):
    (gw.paths.singbox_bin).unlink()
    assert gw.job().run("sing-box", "update", "1.14.4") == 1
    assert "не установлен" in gw.out[-1]
    assert gw.job().run("xray", "update", "26.10.21") == 0
    assert "уже установлен" in gw.out[-1]
    assert gw.job().run("v2ray", "update", "1.0.0") == 2


def test_a_crash_inside_the_job_still_ends_up_in_the_panel(gw):
    def boom():
        raise RuntimeError("диск переполнен")

    gw.xray.on_restart = boom
    assert gw.job().run("xray", "update", "26.10.30") == 1
    job = gw.state()["job"]
    assert job["state"] == "failed" and "диск переполнен" in job["text"]


def test_run_request_takes_the_job_from_the_request_file(gw):
    assert cores.run_request(config.Config(), gw.paths, out=gw.out.append, job=gw.job()) == 0
    assert gw.out == ["заданий нет"]
    atomic_write_json(gw.paths.cores_request_file, {
        "core": "xray", "action": "update", "version": "26.10.30", "reason": "panel"})
    # Панель ни на миг не видит «задания нет»: файл задания убирается, когда уже записано «идёт».
    seen = []
    gw.xray.on_restart = lambda: seen.append(cores.job_active(gw.paths, time.time()))
    assert cores.job_active(gw.paths, time.time())
    assert cores.run_request(config.Config(), gw.paths, job=gw.job()) == 0
    assert seen == [True] and not gw.paths.cores_request_file.exists()
    assert gw.xray.installed() == "26.10.30" and not cores.job_active(gw.paths, time.time())
    # Неудача — обычный итог: записан, а служба в systemd не «failed» (код 0).
    gw.xray.problem = "рабочий конфиг не проходит xray run -test"
    atomic_write_json(gw.paths.cores_request_file, {
        "core": "xray", "action": "update", "version": "26.11.4"})
    assert cores.run_request(config.Config(), gw.paths, job=gw.job()) == 0
    assert gw.state()["job"]["state"] == "failed"
    atomic_write_json(gw.paths.cores_request_file, {"core": "v2ray", "action": "update"})
    assert cores.run_request(config.Config(), gw.paths, job=gw.job()) == 2
    assert not cores.job_active(gw.paths, time.time())  # неверное задание не держит очередь


@pytest.mark.parametrize(("payload", "error"), [
    (b"\xff", "не удалось прочитать задание"),
    (b"{", "не удалось прочитать задание"),
    (b"[]", "не удалось прочитать задание"),
    (b'{"core": {}, "action": "rollback"}', "ожидается ядро"),
    (b'{"core": "xray", "action": "update"}', "версия ядра в задании"),
    (b'{"core": "xray", "action": "rollback", "version": false}', "версия ядра в задании"),
    (b'{"core": "xray", "action": "update", "version": "broken"}', "версия ядра в задании"),
    (b'{"core": "xray", "action": "update", "version": "26.10.30", "reason": []}',
     "причина запуска в задании"),
])
def test_core_service_discards_invalid_requests_without_replacing_the_last_result(
    gw, payload, error,
):
    paths = gw.paths
    cores.save_state(paths, {"job": {"state": "ok", "text": "Прежний итог"}})
    before = paths.cores_state_file.read_bytes()
    paths.cores_request_file.write_bytes(payload)
    assert cores.run_request(config.Config(), paths, job=gw.job()) == 2
    assert error in gw.out[-1] and not paths.cores_request_file.exists()
    assert paths.cores_state_file.read_bytes() == before
    assert gw.xray.installed() == "26.10.21" and gw.xray.restarts == 0


def test_core_service_can_take_a_new_request_after_decoder_failure(gw, monkeypatch):
    paths = gw.paths
    broken = '{"decoder": "fixture"}'
    paths.cores_request_file.write_text(broken, encoding="utf-8")
    decode = cores.json.loads

    def fail_on_request(text, *args, **kwargs):
        if text == broken:
            raise RecursionError("decoder fixture")
        return decode(text, *args, **kwargs)

    with monkeypatch.context() as during:
        during.setattr(cores.json, "loads", fail_on_request)
        assert cores.run_request(config.Config(), paths, job=gw.job()) == 2
    assert "не удалось прочитать" in gw.out[-1]
    assert not cores.job_active(paths, time.time())
    assert cores.start(paths, "xray", "update", version="26.10.30",
                       runner=lambda *_args, **_kwargs: "") == ""
    assert cores.run_request(config.Config(), paths, job=gw.job()) == 0
    assert gw.state()["job"]["state"] == "ok" and gw.xray.installed() == "26.10.30"


def test_direct_core_job_preserves_the_request_accepted_by_the_panel(gw):
    assert cores.start(gw.paths, "xray", "update", version="26.10.30",
                       runner=lambda *_args, **_kwargs: "") == ""
    queued = gw.paths.cores_request_file.read_bytes()
    assert gw.job().run("xray", "update", "26.11.4", reason="cli") == 1
    assert gw.paths.cores_request_file.read_bytes() == queued
    assert cores.run_request(config.Config(), gw.paths, job=gw.job()) == 0
    assert gw.xray.installed() == "26.10.30"
    assert not gw.paths.cores_request_file.exists()


@pytest.mark.parametrize("command", ["update-xray", "update-singbox"])
def test_pinned_core_update_preserves_the_request_accepted_by_the_panel(tmp_path, monkeypatch,
                                                                      capsys, command):
    paths = _paths(tmp_path)
    paths.config_file.write_text("", encoding="utf-8")
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))

    def unexpected_release(*_args, **_kwargs):
        pytest.fail("a queued panel job must be processed before checking the pinned version")

    monkeypatch.setattr(cores.binary, "get_release", unexpected_release)
    monkeypatch.setattr(sbbinary, "get_release", unexpected_release)
    assert cores.start(paths, "xray", "update", version="26.10.30",
                       runner=lambda *_args, **_kwargs: "") == ""
    queued = paths.cores_request_file.read_bytes()
    assert cli.main([command]) == 1
    assert "уже идёт" in capsys.readouterr().out
    assert paths.cores_request_file.read_bytes() == queued


@pytest.mark.parametrize("update", [xrayupdate.update_xray, sbupdate.update_singbox])
def test_panel_waits_for_pinned_core_update_to_release_its_lock(tmp_path, monkeypatch, update):
    paths = _paths(tmp_path)
    monkeypatch.setattr(cores.engine, "bypass_mark", lambda *_args: None)
    downloading = threading.Event()
    release = threading.Event()
    results = []

    def download(*_args, **_kwargs):
        downloading.set()
        assert release.wait(10)
        raise FetchError("имитация отказа загрузки")

    def run():
        results.append(update(
            config.Config(), paths, download=download,
            get_release=lambda version, **_kwargs: SimpleNamespace(tag=f"v{version}"),
        ))

    worker = threading.Thread(target=run)
    starts = []

    def systemctl(argv, **_kwargs):
        starts.append(argv)
        return ""

    worker.start()
    try:
        assert downloading.wait(5)
        error = cores.start(paths, "xray", "update", version="26.10.30", runner=systemctl)
        assert "уже идёт" in error
        assert not starts and not paths.cores_request_file.exists()
    finally:
        release.set()
        worker.join(10)

    assert results == [1]
    assert cores.start(paths, "xray", "update", version="26.10.30", runner=systemctl) == ""
    assert len(starts) == 1 and paths.cores_request_file.exists()


@pytest.mark.parametrize("seconds_left", [1, 0, -1])
def test_core_service_uses_the_same_request_deadline_as_the_card(gw, seconds_left):
    paths = gw.paths
    gw.t = 1_800_000_000.0
    cores.save_state(paths, {"job": {"state": "ok", "text": "Прежний итог"}})
    before = paths.cores_state_file.read_bytes()
    request = paths.cores_request_file
    atomic_write_json(request, {"core": "xray", "action": "update", "version": "26.10.30"})
    mtime = gw.t - cores.JOB_STALE + seconds_left
    os.utime(request, (mtime, mtime))
    fresh = seconds_left > 0
    card = cores.panel_state(paths, {}, singbox_shown=True, now=gw.t)
    assert card["active"] is fresh and card["queued"] is fresh

    assert cores.run_request(config.Config(), paths, job=gw.job(), out=gw.out.append) == 0
    assert not request.exists()
    if fresh:
        assert gw.xray.installed() == "26.10.30" and gw.xray.restarts == 1
    else:
        assert gw.xray.installed() == "26.10.21" and gw.xray.restarts == 0
        assert paths.cores_state_file.read_bytes() == before
        assert "срок ожидания" in gw.out[-1] and "истёк" in gw.out[-1]


def test_core_service_recovers_the_journal_even_with_an_expired_request(gw, monkeypatch):
    paths = gw.paths

    def interrupt(_before):
        raise SystemExit("interrupted after exchange")

    monkeypatch.setattr(gw.xray, "verify", interrupt)
    with pytest.raises(SystemExit):
        gw.job().run("xray", "update", "26.10.30")

    request = paths.cores_request_file
    atomic_write_json(request, {"core": "sing-box", "action": "update", "version": "1.14.4"})
    stale = gw.t - cores.JOB_STALE - 5
    os.utime(request, (stale, stale))
    assert cores.run_request(config.Config(), paths, job=gw.job()) == 0
    assert gw.xray.installed() == "26.10.21" and not cores.pending_updates(paths)
    assert gw.singbox.installed() == "1.14.3" and gw.singbox.restarts == 0
    assert gw.state()["job"]["action"] == "recover" and not request.exists()


def test_core_service_rolls_back_only_to_the_confirmed_version(gw):
    paths = gw.paths
    previous = cores.prev_dir(paths, "xray")
    gw.xray.install("26.10.20", where=previous)
    cores.save_state(paths, {"xray": {"previous": "26.10.20"}})
    assert cores.start(paths, "xray", "rollback", version="26.10.20",
                       runner=lambda *_args, **_kwargs: "") == ""
    gw.xray.install("26.10.19", where=previous)

    assert cores.run_request(config.Config(), paths, job=gw.job()) == 0
    job = gw.state()["job"]
    assert job["state"] == "failed" and job["text"] == cores.ROLLBACK_CHANGED
    assert gw.xray.installed() == "26.10.21" and gw.xray.restarts == 0
    assert (previous / "xray").read_text(encoding="utf-8") == "26.10.19"
    assert not paths.cores_request_file.exists()

    cores.save_state(paths, {"xray": {"previous": "26.10.19"}})
    assert cores.start(paths, "xray", "rollback", version="26.10.19",
                       runner=lambda *_args, **_kwargs: "") == ""
    assert cores.run_request(config.Config(), paths, job=gw.job()) == 0
    assert gw.state()["job"]["state"] == "ok"
    assert gw.xray.installed() == "26.10.19" and gw.xray.restarts == 1


def test_core_service_waits_for_the_request_to_be_published(gw, monkeypatch):
    entered_lock = threading.Event()
    results = []
    original_lock = cores.file_lock

    def observe_lock(path, **kwargs):
        if path == cores._job_lock(gw.paths) and threading.current_thread() is worker:
            entered_lock.set()
        return original_lock(path, **kwargs)

    worker = threading.Thread(target=lambda: results.append(
        cores.run_request(config.Config(), gw.paths, job=gw.job())))
    monkeypatch.setattr(cores, "file_lock", observe_lock)

    def systemctl(_argv, **_kwargs):
        worker.start()
        assert entered_lock.wait(5)
        assert gw.paths.cores_request_file.exists()
        return ""

    try:
        assert cores.start(gw.paths, "xray", "update", version="26.10.30", runner=systemctl) == ""
    finally:
        if worker.ident is not None:
            worker.join(10)
    assert results == [0] and gw.xray.installed() == "26.10.30"
    assert not gw.paths.cores_request_file.exists()


# --- принятая версия: установка, diag, update-xray ----------------------------------


def test_install_keeps_an_accepted_newer_core_but_not_an_older_one(tmp_path):
    paths = _paths(tmp_path)
    assert cores.keeps(paths, "xray", cores.parse(config.XRAY_VERSION))
    assert not cores.keeps(paths, "xray", (27, 1, 1))
    cores.save_state(paths, {"xray": {"accepted": "27.1.1"}, "sing-box": {"accepted": "1.14.2"}})
    assert cores.keeps(paths, "xray", (27, 1, 1))
    # Принятая старше проверенной (вышел XGW с более свежей проверенной) — ставится проверенная.
    assert not cores.keeps(paths, "sing-box", (1, 14, 2))
    prev = cores.prev_dir(paths, "xray")
    prev.mkdir(parents=True)
    (prev / "xray").write_text("26.10.21", encoding="utf-8")
    cores.forget(paths, "xray")
    assert not prev.exists() and "xray" not in cores.load_state(paths)
    assert "sing-box" in cores.load_state(paths)


def test_diag_accepts_the_version_accepted_by_the_gateway(tmp_path, monkeypatch):
    paths = _paths(tmp_path)
    paths.xray_dir.mkdir(parents=True)
    paths.xray_bin.write_bytes(b"...httpMethod...")
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: (26, 10, 30))
    check = diag.Diag(config.Config(), paths, net=False)._xray()[0]
    assert check.level == diag.FAIL and "принятой шлюзом" in check.text
    cores.save_state(paths, {"xray": {"accepted": "26.10.30"}})
    check = diag.Diag(config.Config(), paths, net=False)._xray()[0]
    assert check.level == diag.OK and "обновлена из панели и проверена шлюзом" in check.text


def test_service_file_runs_the_job_with_write_access_to_the_cores(tmp_path):
    text = (REPO / "packaging" / "xgw-core.service").read_text(encoding="utf-8")
    assert "ExecStart=/usr/local/bin/xgw cores run-job" in text
    assert "Type=oneshot" in text and "ProtectSystem=strict" in text
    assert "ReadWritePaths=/opt/xgw /var/lib/xgw -/run/xgw" in text
    assert "ConditionPathExists=|/run/xgw/core-request.json" in text
    for core in cores.CORES:
        assert f"ConditionPathExists=|/opt/xgw/{core}.pending.json" in text
    assert "Restart=on-abnormal" in text
    assert "[Install]" not in text  # запуск по заданию, затем возможен повтор после аварии
    assert cores.UNIT in install.UNIT_FILES and cores.UNIT not in install.UNITS
    # У демона /opt/xgw только для чтения — поэтому и нужна отдельная служба.
    daemon_unit = (REPO / "packaging" / "xgw.service").read_text(encoding="utf-8")
    assert "ReadWritePaths=/etc/xgw /var/lib/xgw /run/xgw" in daemon_unit


# --- демон: проверка раз в сутки ------------------------------------------------------


@pytest.fixture()
def harness(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = config.Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    cfg.speed.sticky = False
    # Плановые замеры без основного идут (ASSUMPTIONS п. 325): здесь их нет, как прежде.
    cfg.speed.unlimited_hours = cfg.speed.limited_hours = 0
    monkeypatch.setattr(daemon, "CORES_FIRST_CHECK", 300.0)
    instance = Harness(cfg, paths)
    instance.xray_version = "26.10.21"
    instance._xray_version = lambda: None
    yield instance
    instance.store.close()


def _wait(instance) -> None:
    thread = instance._cores_thread
    if thread is not None:
        thread.join(5)


def test_cli_and_daemon_do_not_check_core_releases_concurrently(
    harness, github, monkeypatch, capsys,
):
    paths = harness.paths
    paths.config_file.write_text("", encoding="utf-8")
    atomic_write_json(paths.cores_check_file, {"at": 1000.0, "error": ""})
    before = paths.cores_check_file.read_bytes()
    monkeypatch.setattr(cores.binary, "platform_pair", lambda: LINUX64)
    monkeypatch.setattr(
        cores, "read_version", lambda core, _path: (26, 10, 21) if core == "xray" else None,
    )
    monkeypatch.setattr(cli.engine, "bypass_mark", lambda _cfg, _logger: None)
    entered = threading.Event()
    release = threading.Event()
    installed = {"xray": (26, 10, 21), "sing-box": None}
    original_fetch = cores.fetch_releases

    def pause_background(core, route):
        if threading.current_thread() is background:
            entered.set()
            assert release.wait(15)
        return original_fetch(core, route)

    background = threading.Thread(target=harness._check_cores, args=(installed,))
    monkeypatch.setattr(cores, "fetch_releases", pause_background)
    background.start()
    try:
        assert entered.wait(5)
        for args in (["cores", "check"], ["cores", "update", "xray"]):
            assert cli.main(args) == 1
            assert "проверка выпусков ядер уже идёт" in capsys.readouterr().err
        assert github.calls == [] and paths.cores_check_file.read_bytes() == before
    finally:
        release.set()
        background.join(10)

    assert len(github.calls) == 1
    assert cores.load_check(paths)["announced"] == ["xray 26.10.30"]
    assert cli.main(["cores", "check"]) == 0
    assert len(github.calls) == 2
    assert sum("вышел Xray 26.10.30" in event for event in harness.events()) == 1


def test_daemon_checks_releases_in_the_background_once_a_day(harness, monkeypatch):
    seen = []

    def fake_check(cfg, paths, installed, *, mark=None, **kw):
        seen.append(installed)
        atomic_write_json(paths.cores_check_file, {"at": harness.t, "error": ""})
        return {}, [("на GitHub вышел Xray 26.10.30 — обновить можно в панели", False)]

    monkeypatch.setattr(daemon.cores, "check", fake_check)
    atomic_write_json(harness.paths.cores_check_file, {"at": ["broken"], "error": ""})
    _started(harness)
    assert seen == []  # первые 5 минут после запуска — не сразу
    harness.t += 301
    harness.tick()
    _wait(harness)
    assert seen == [{"xray": (26, 10, 21), "sing-box": None}]
    assert any("вышел Xray 26.10.30" in event for event in harness.events())
    harness.t += 3600
    harness.tick()
    _wait(harness)
    assert len(seen) == 1  # до суток не повторяется
    harness.request_core_check()
    assert harness.cores_pending
    harness.tick()
    _wait(harness)
    assert len(seen) == 2 and not harness.cores_pending
    harness.t += cores.CHECK_EVERY + daemon.CORES_RECHECK
    harness.tick()
    _wait(harness)
    assert len(seen) == 3


@pytest.mark.parametrize("first_check_fails", [False, True])
@pytest.mark.parametrize("manual", [False, True])
def test_core_check_requests_during_an_active_check_do_not_start_a_second_poll(
    harness, monkeypatch, first_check_fails, manual,
):
    entered = threading.Event()
    release = threading.Event()
    checks = []

    def controlled_check(_cfg, paths, installed, **_kwargs):
        checks.append(installed)
        if len(checks) == 1:
            entered.set()
            assert release.wait(10)
            if first_check_fails:
                raise FetchError("имитация отказа опроса")
        atomic_write_json(paths.cores_check_file, {"at": harness.t, "error": ""})
        return {}, []

    monkeypatch.setattr(cores, "check", controlled_check)
    if manual:
        harness.request_core_check()
    else:
        harness.t += daemon.CORES_FIRST_CHECK + 1
    harness._cores_step()
    first_thread = harness._cores_thread
    try:
        assert entered.wait(5)
        assert harness.cores_pending
        for _ in range(3):
            harness.request_core_check()
            harness._cores_step()
        assert harness.cores_pending and len(checks) == 1
    finally:
        release.set()
        _wait(harness)

    assert not harness.cores_pending
    harness._cores_step()
    assert harness._cores_thread is first_thread and len(checks) == 1
    harness.request_core_check()
    harness._cores_step()
    _wait(harness)
    assert len(checks) == 2 and not harness.cores_pending


def test_daemon_leaves_xray_alone_while_the_core_job_runs(harness):
    _started(harness)
    harness.observatory = None
    harness.api.down = True
    cores.save_state(harness.paths, {"job": {"state": "running", "started": time.time()}})
    for _ in range(4):
        assert harness.tick() is State.XRAY_DOWN
    assert harness.applier.rollbacks == [] and harness.down_ticks == 0
    assert harness.service.starts == 0


def _watched(paths: Paths, core: str, previous: str, until: float) -> None:
    prev = cores.prev_dir(paths, core)
    prev.mkdir(parents=True, exist_ok=True)
    (prev / cores.core_bin(paths, core).name).write_text(previous, encoding="utf-8")
    cores.save_state(paths, {core: {"accepted": "26.10.30", "previous": previous,
                                    "watch_until": until}})


@pytest.mark.parametrize("watched", [True, False])
def test_xray_dead_after_the_config_rollback_brings_the_old_core_back(harness, watched):
    asked = []
    harness._start_core_job = (
        lambda core, action, *, reason: asked.append((core, action, reason)) or ""
    )
    if watched:
        _watched(harness.paths, "xray", "26.10.21", harness.t + 3600)
    _started(harness)
    harness.observatory = None
    harness.api.down = True
    harness.service.active = False
    harness.tick()
    harness.tick()
    assert len(harness.applier.rollbacks) == 1 and asked == []  # сначала — откат конфига
    harness.tick()
    assert asked == []
    harness.tick()
    if not watched:
        assert asked == []
        return
    assert asked == [("xray", "rollback", "watch")]
    assert any("шлюз возвращает прежнюю версию 26.10.21" in event for event in harness.events())
    harness.tick()
    harness.tick()
    assert len(asked) == 1  # один раз


def test_failed_watch_rollback_is_reported(harness):
    harness._start_core_job = (
        lambda core, action, *, reason: "служба xgw-core.service не запустилась"
    )
    _watched(harness.paths, "xray", "26.10.21", harness.t + 3600)
    assert harness._core_back("xray", "Xray не отвечает") is False
    assert any("вернуть прежний Xray 26.10.21 не удалось" in event for event in harness.events())


# --- панель ---------------------------------------------------------------------------


@pytest.fixture()
def panel_rig(tmp_path, monkeypatch):
    rig = Rig(tmp_path, monkeypatch)
    rig.client.login()
    yield rig
    rig.panel.stop()


def _offer(paths: Paths, version="26.10.30") -> None:
    atomic_write_json(paths.cores_check_file, {
        "at": time.time(), "error": "",
        "xray": {"installed": "26.3.27", "latest": {"version": version, "prerelease": True,
                                                    "published": "2026-10-23T10:00:00Z"},
                 "withdrawn": False, "error": ""},
    })


def test_panel_card_shows_the_offer_and_the_previous_version(panel_rig):
    card = panel_rig.client.state()["cores"]
    assert [row["core"] for row in card["rows"]] == ["xray"]  # sing-box не установлен
    row = card["rows"][0]
    assert row["installed"] == "26.3.27" and row["latest"] is None and row["previous"] == ""
    assert card["checked"] is None and card["active"] is False
    _offer(panel_rig.paths)
    _watched(panel_rig.paths, "xray", "26.3.20", time.time() + 3600)
    row = panel_rig.client.state()["cores"]["rows"][0]
    assert row["latest"]["version"] == "26.10.30" and row["previous"] == "26.3.20"
    assert row["watch_until"] > time.time()


def test_core_card_uses_the_same_state_for_the_version_watch_and_job(tmp_path, monkeypatch):
    paths = _paths(tmp_path)
    now = time.time()
    _watched(paths, "xray", "26.3.20", now + 60)
    saved = cores.load_state(paths)
    saved["job"] = {"state": "running", "started": now}
    reads = []

    def read_state(path):
        reads.append(path)
        return saved if len(reads) == 1 else {}

    monkeypatch.setattr(cores, "load_state", read_state)
    card = cores.panel_state(paths, {"xray": "26.10.30"}, singbox_shown=False, now=now)
    assert reads == [paths]
    assert card["active"] is True and card["job"]["state"] == "running"
    assert card["rows"][0]["previous"] == "26.3.20"
    assert card["rows"][0]["watch_until"] == now + 60


def test_core_card_stays_active_when_the_service_takes_the_request(tmp_path, monkeypatch):
    paths = _paths(tmp_path)
    now = time.time()
    cores.save_state(paths, {"job": {"state": "ok", "text": "Прежний итог"}})
    atomic_write_json(paths.cores_request_file, {"core": "xray", "action": "rollback"})
    read_state = cores.load_state

    def read_during_handoff(paths):
        state = read_state(paths)
        cores.save_state(paths, {"job": {"state": "running", "started": now, "stage": "Проверяю"}})
        paths.cores_request_file.unlink()
        return state

    with monkeypatch.context() as during:
        during.setattr(cores, "load_state", read_during_handoff)
        waiting = cores.panel_state(paths, {}, singbox_shown=False, now=now)
    assert waiting["active"] is True and waiting["queued"] is True
    assert waiting["job"]["text"] == "Прежний итог"

    working = cores.panel_state(paths, {}, singbox_shown=False, now=now)
    assert working["active"] is True and working["queued"] is False
    assert working["job"]["stage"] == "Проверяю"


def test_panel_core_card_keeps_valid_rows_when_saved_fields_are_damaged(panel_rig):
    paths = panel_rig.paths
    now = time.time()
    _watched(paths, "xray", "26.3.20", now + 60)
    saved = cores.load_state(paths)
    saved["xray"].update(watch_until=["broken"], updated=float("nan"))
    saved["job"] = {"state": "running", "started": "broken", "stage": {"bad": True}}
    cores.save_state(paths, saved)
    atomic_write_json(paths.cores_check_file, {
        "at": 10**400, "error": ["broken"], "xray": {"latest": {"version": "26.10.30"}},
    })
    state_bytes = paths.cores_state_file.read_bytes()
    check_bytes = paths.cores_check_file.read_bytes()

    card = panel_rig.client.state()["cores"]
    row = card["rows"][0]
    assert row["installed"] == "26.3.27" and row["previous"] == "26.3.20"
    assert row["watch_until"] == 0 and row["updated"] is None
    assert row["latest"]["version"] == "26.10.30"
    assert card["checked"] is None and card["error"] == ""
    assert card["job"] == {"state": "running", "started": None}
    assert card["active"] is True and cores.job_active(paths, now)
    assert not cores.watching(paths, "xray", now)

    stale = now - cores.JOB_STALE - 5
    os.utime(paths.cores_state_file, (stale, stale))
    assert panel_rig.client.state()["cores"]["active"] is False
    assert not cores.job_active(paths, now)
    assert paths.cores_state_file.read_bytes() == state_bytes
    assert paths.cores_check_file.read_bytes() == check_bytes


def test_panel_update_starts_the_job_only_for_the_offered_release(panel_rig):
    user = panel_rig.client
    result = user.act("cores/update", {"core": "xray", "version": "26.10.30"})
    assert not result["ok"] and "Проверить сейчас" in result["text"]
    _offer(panel_rig.paths)
    result = user.act("cores/update", {"core": "xray", "version": "26.10.30"})
    assert result["ok"], result
    assert ("systemctl", "start", "--no-block", "xgw-core.service") in panel_rig.system_calls
    request = json.loads(panel_rig.paths.cores_request_file.read_text(encoding="utf-8"))
    assert request == {**request, "core": "xray", "action": "update", "version": "26.10.30"}
    card = user.state()["cores"]
    assert card["active"] is True and card["queued"] is True
    again = user.act("cores/update", {"core": "xray", "version": "26.10.30"})
    assert not again["ok"] and "уже идёт" in again["text"]
    events = _events(panel_rig.paths)
    assert any("обновление Xray до 26.10.30 запущено из панели" in e for e in events)
    stale = time.time() - cores.JOB_STALE - 5
    os.utime(panel_rig.paths.cores_request_file, (stale, stale))
    card = user.state()["cores"]
    assert card["active"] is False and card["queued"] is False


def test_panel_refuses_broken_release_cache_and_accepts_a_fresh_offer(panel_rig):
    paths = panel_rig.paths
    user = panel_rig.client
    for latest, requested in ((["26.10.30"], "26.10.30"), ({"version": "broken"}, "broken")):
        atomic_write_json(paths.cores_check_file, {"xray": {"latest": latest}})
        before = paths.cores_check_file.read_bytes()
        assert user.state()["cores"]["rows"][0]["latest"] is None
        result = user.act("cores/update", {"core": "xray", "version": requested})
        assert not result["ok"] and "Проверить сейчас" in result["text"]
        assert not paths.cores_request_file.exists()
        assert paths.cores_check_file.read_bytes() == before
    assert ("systemctl", "start", "--no-block", "xgw-core.service") not in panel_rig.system_calls

    _offer(paths)
    assert user.state()["cores"]["rows"][0]["latest"]["version"] == "26.10.30"
    assert user.act("cores/update", {"core": "xray", "version": "26.10.30"})["ok"]
    assert ("systemctl", "start", "--no-block", "xgw-core.service") in panel_rig.system_calls


def test_panel_rollback_needs_a_previous_version_and_root(panel_rig):
    user = panel_rig.client
    result = user.act("cores/rollback", {"core": "xray"})
    assert not result["ok"] and "возвращаться не к чему" in result["text"]
    _watched(panel_rig.paths, "xray", "26.3.20", time.time() + 3600)
    panel_rig.root_problem = "нужны права root: sudo xgw …"
    assert not user.act("cores/rollback", {"core": "xray"})["ok"]
    panel_rig.root_problem = None
    result = user.act("cores/rollback", {"core": "xray"})
    assert result["ok"] and "Возвращаю Xray 26.3.20" in result["text"]
    assert cores.take_request(panel_rig.paths)["version"] == "26.3.20"
    assert not user.act("cores/rollback", {"core": "v2ray"})["ok"]


def test_panel_rollback_refuses_a_version_from_an_old_confirmation(panel_rig):
    paths = panel_rig.paths
    user = panel_rig.client
    _watched(paths, "xray", "26.3.20", time.time() + 3600)
    offered = user.state()["cores"]["rows"][0]["previous"]
    _watched(paths, "xray", "26.3.24", time.time() + 3600)

    result = user.act("cores/rollback", {"core": "xray", "version": offered})
    assert not result["ok"] and cores.ROLLBACK_CHANGED in result["text"]
    invalid = user.act("cores/rollback", {"core": "xray", "version": ""})
    assert not invalid["ok"] and "подтверждённая версия" in invalid["text"]
    assert not paths.cores_request_file.exists()
    assert ("systemctl", "start", "--no-block", "xgw-core.service") not in panel_rig.system_calls

    result = user.act("cores/rollback", {"core": "xray", "version": "26.3.24"})
    assert result["ok"] and "Возвращаю Xray 26.3.24" in result["text"]
    assert cores.take_request(paths)["version"] == "26.3.24"


def test_panel_check_button_asks_the_daemon(panel_rig):
    assert panel_rig.client.act("cores/check", {})["ok"]
    assert panel_rig.daemon.asked == ["cores"]


# --- xgw cores -------------------------------------------------------------------------


def test_cores_command_prints_the_card_and_runs_the_job(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    paths.config_file.write_text("", encoding="utf-8")
    assert cli.main(["cores"]) == 0
    out = capsys.readouterr().out
    assert "Xray: не установлен" in out and "ещё не проверялись" in out
    calls = []

    def run(self, core, action, version="", reason=""):
        calls.append((core, action, version, reason))
        return 0

    with monkeypatch.context() as direct:
        direct.setattr(cores.Job, "run", run)
        assert cli.main(["cores", "rollback", "sing-box"]) == 0
        assert cli.main(["cores", "update", "xray", "--version", "26.10.30"]) == 0
    assert calls == [("sing-box", "rollback", "", "cli"), ("xray", "update", "26.10.30", "cli")]

    xray = FakeCore(paths)
    xray.install("26.10.30")
    xray.install("26.10.21", where=cores.prev_dir(paths, "xray"))
    monkeypatch.setattr(cores, "adapters", lambda _cfg, _paths: {"xray": xray})
    cores.save_state(paths, {"job": {"state": "ok", "text": "Прежний итог"}})
    atomic_write_json(paths.cores_request_file, {"core": "xray", "action": "rollback"})
    assert cli.main(["cores"]) == 0
    waiting = capsys.readouterr().out
    assert "Задание ждёт запуска службы" in waiting and "Прежний итог" not in waiting
    assert cli.main(["cores", "run-job"]) == 0
    job = cores.load_state(paths)["job"]
    assert (job["core"], job["action"], job["version"], job["reason"], job["state"]) == (
        "xray", "rollback", "", "panel", "ok",
    )
    assert xray.installed() == "26.10.21" and not paths.cores_request_file.exists()
    assert cli.main(["cores", "run-job"]) == 0
    assert xray.restarts == 1 and cores.load_state(paths)["job"] == job
    capsys.readouterr()
    assert cli.main(["cores"]) == 0
    done = capsys.readouterr().out
    assert job["text"] in done and "Задание ждёт запуска службы" not in done

    def recover(self, core, *, before_start):
        calls.append((core, before_start))
        return 1

    monkeypatch.setattr(cores.Job, "recover", recover)
    assert cli.main(["cores", "recover"]) == 1
    assert cli.main(["cores", "recover", "sing-box", "--before-start"]) == 1
    assert calls[-2:] == [(None, False), ("sing-box", True)]


# --- живые проверки (настоящие бинарники) ---------------------------------------------


@pytest.mark.skipif(not os.environ.get("XGW_XRAY_BIN"),
                    reason="нет XGW_XRAY_BIN — проверка живым Xray пропущена")
def test_xray_precheck_with_the_real_binary(tmp_path):
    paths = _paths(tmp_path)
    adapter = cores.XrayAdapter(config.Config(), paths)
    real = Path(os.environ["XGW_XRAY_BIN"])
    version = adapter.version(real)
    assert version == cores.parse(config.XRAY_VERSION)
    assert adapter.precheck(real, version) == ""
    assert "а не 26.10.30" in adapter.precheck(real, (26, 10, 30))


class _ClashApi(http.server.BaseHTTPRequestHandler):
    seen: ClassVar[list[tuple[str, str]]] = []
    alive: ClassVar[set[str]] = set()

    def do_GET(self):
        type(self).seen.append((self.path, self.headers.get("Authorization", "")))
        tag = self.path.split("/")[2]
        if tag in type(self).alive:
            body, code = b'{"delay": 120}', 200
        else:
            body, code = b'{"message": "timeout"}', 504
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def test_singbox_e2e_asks_its_clash_api_about_the_servers_it_carries(tmp_path):
    paths = _paths(tmp_path)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _ClashApi)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        cfg = config.Config()
        cfg.core.api_port = server.server_address[1]
        atomic_write_json(paths.singbox_config_file, {
            "route": {"rules": [
                {"inbound": ["in-a"], "action": "route", "outbound": "out-a"},
                {"inbound": ["in-b"], "action": "route", "outbound": "out-b"},
                {"action": "reject"},
            ]},
            "experimental": {"clash_api": {"secret": "s3cr3t"}},
        })
        adapter = cores.SingboxAdapter(cfg, paths)
        _ClashApi.alive = {"out-b"}
        assert adapter.probe() == ["out-b"]
        path, auth = _ClashApi.seen[0]
        assert path.startswith("/proxies/out-a/delay?url=") and auth == "Bearer s3cr3t"
        assert adapter.verify(["out-b"]) == ""
        _ClashApi.alive = set()
        assert adapter.probe() is None
    finally:
        server.shutdown()

