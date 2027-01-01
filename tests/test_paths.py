"""Атомарная запись и файловая блокировка."""

import errno
import os
import stat
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

from xgw import paths
from xgw.paths import (
    LockTimeout,
    Paths,
    atomic_write_bytes,
    atomic_write_json,
    atomic_write_text,
    file_lock,
)


def test_atomic_write_replaces_and_leaves_no_temp(tmp_path):
    target = tmp_path / "dir" / "config.json"
    atomic_write_json(target, {"a": 1})
    atomic_write_json(target, {"a": 2})
    assert target.read_text(encoding="utf-8") == '{\n  "a": 2\n}\n'
    assert [item.name for item in target.parent.iterdir()] == ["config.json"]


@pytest.mark.parametrize("mask", [0o002, 0o077], ids=["umask-002", "umask-077"])
def test_atomic_write_sets_mode(tmp_path, mask):
    target = tmp_path / "config.json"
    previous_mask = os.umask(mask)
    try:
        atomic_write_text(target, "before", mode=0o640)
        assert stat.S_IMODE(target.stat().st_mode) == 0o640
        atomic_write_text(target, "after", mode=0o600)
        assert stat.S_IMODE(target.stat().st_mode) == 0o600
    finally:
        os.umask(previous_mask)
    assert target.read_text(encoding="utf-8") == "after"


def test_atomic_write_fsyncs_the_directory(tmp_path, monkeypatch):
    """После os.replace — fsync каталога: иначе после сбоя питания мог вернуться прежний файл."""
    target = tmp_path / "a.txt"
    unrelated = tmp_path / "background.txt"
    writer = threading.get_ident()
    synced = []
    real_fsync = os.fsync

    def identity(info):
        return info.st_dev, info.st_ino

    with ThreadPoolExecutor(max_workers=1) as background:
        def fsync(fd):
            if threading.get_ident() == writer:
                if not synced:
                    # A second writer also syncs this directory before the first one resumes.
                    background.submit(atomic_write_text, unrelated, "другое").result(timeout=5)
                synced.append(identity(os.fstat(fd)))
            real_fsync(fd)

        monkeypatch.setattr(paths.os, "fsync", fsync)
        atomic_write_text(target, "текст")
    assert unrelated.read_text(encoding="utf-8") == "другое"
    assert synced == [identity(target.stat()), identity(tmp_path.stat())]


def test_threads_writing_one_file_do_not_share_a_temp_file(tmp_path):
    """Два потока демона пишут один файл: каждый целиком, без смеси и без сбоев."""
    target = tmp_path / "panel.json"
    payloads = [letter * 300_000 for letter in (b"a", b"b")]
    barrier, errors = threading.Barrier(len(payloads)), []

    def writer(data: bytes) -> None:
        barrier.wait()
        try:
            for _ in range(30):
                atomic_write_bytes(target, data)
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=writer, args=(data,)) for data in payloads]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    assert target.read_bytes() in payloads
    assert [item.name for item in tmp_path.iterdir()] == ["panel.json"]


def test_file_lock_creates_the_file_with_the_given_mode(tmp_path):
    lock = tmp_path / ".panel.json.lock"
    with file_lock(lock, mode=0o600):
        pass
    assert stat.S_IMODE(lock.stat().st_mode) == 0o600


def test_file_lock_is_exclusive(tmp_path):
    lock = tmp_path / "run" / "apply.lock"
    with file_lock(lock), pytest.raises(LockTimeout), file_lock(lock, timeout=0.2, poll=0.05):
        pass
    with file_lock(lock, timeout=0.2):  # после выхода блокировка свободна
        pass


def test_file_lock_caps_the_last_poll_at_the_remaining_budget(tmp_path, monkeypatch):
    now = [1000.0]
    sleeps = []

    def lock(_handle):
        raise BlockingIOError(errno.EAGAIN, "уже занято")

    def sleep(delay):
        sleeps.append(delay)
        now[0] += delay

    monkeypatch.setattr(paths, "_try_lock", lock)
    monkeypatch.setattr(paths, "time", SimpleNamespace(monotonic=lambda: now[0], sleep=sleep))
    with pytest.raises(LockTimeout, match=r"0\.25 с"), file_lock(
        tmp_path / "apply.lock", timeout=0.25, poll=0.1,
    ):
        pytest.fail("занятая блокировка не должна быть получена")
    assert sleeps == pytest.approx([0.1, 0.1, 0.05])


def test_file_lock_reports_io_errors_without_retrying(tmp_path, monkeypatch):
    attempts = []

    def fail(_handle):
        attempts.append(1)
        raise OSError(errno.EIO, "ошибка файловой системы")

    monkeypatch.setattr(paths, "_try_lock", fail)
    with pytest.raises(OSError, match="файловой системы"), file_lock(tmp_path / "apply.lock"):
        pytest.fail("ошибка файловой системы должна выйти сразу")
    assert attempts == [1]


def test_paths_layout():
    paths = Paths.from_env({"XGW_ROOT": "/tmp/x"})
    assert paths.generated_config_file.parent == paths.xray_config_file.parent
    assert paths.generated_config_file != paths.xray_config_file
    assert paths.lock_file.parent == paths.run and paths.api_dirty_file.parent == paths.run


def test_system_resolver_calls_are_confined_to_the_fetch_compatibility_path():
    """DNS с меткой обходит блокировку системного resolved в режиме blocked."""
    import ast

    src = Path(__file__).resolve().parents[1] / "src" / "xgw"
    resolver_calls = {"getaddrinfo", "gethostbyname", "gethostbyname_ex", "gethostbyaddr"}
    found = []
    for path in sorted(src.rglob("*.py")):
        for statement in ast.parse(path.read_text(encoding="utf-8")).body:
            for call in ast.walk(statement):
                if not isinstance(call, ast.Call):
                    continue
                name = call.func.attr if isinstance(call.func, ast.Attribute) else (
                    call.func.id if isinstance(call.func, ast.Name) else None)
                if name in resolver_calls:
                    found.append((path.relative_to(src).as_posix(),
                                  getattr(statement, "name", None), name))
    assert found == [("fetch.py", "_system_addresses", "getaddrinfo")]
