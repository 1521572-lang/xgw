import shutil
import stat

import pytest

from docs.helpers import noble_browser_image as cache

pytestmark = pytest.mark.skipif(shutil.which("qemu-img") is None, reason="qemu-img is required")


@pytest.fixture
def disks(tmp_path):
    base = tmp_path / "accepted.qcow2"
    prepared = tmp_path / "prepared.qcow2"
    serial = tmp_path / "serial.log"
    cache.qemu_image("create", "-f", "qcow2", base, "1M")
    cache.qemu_image("create", "-f", "qcow2", "-F", "qcow2", "-b", base, prepared)
    serial.write_text("[  15.036022] reboot: Power down\n", encoding="utf-8")
    return base, prepared, serial


def test_seals_independent_image_and_creates_distinct_trials(tmp_path, disks):
    base, prepared, serial = disks
    before = cache.digest(base), cache.digest(prepared)
    sealed = tmp_path / "cache"
    record = cache.seal(base, before[0], prepared, sealed, "/var/tmp/xgw-browser.abc", serial, 0)
    image = sealed / cache.CACHED_IMAGE
    assert stat.S_IMODE(image.stat().st_mode) == 0o400
    assert cache.information(image).get("backing-filename") is None
    assert record["image_sha256"] == cache.digest(image)

    one = cache.overlay(sealed, before[0], tmp_path / "trial-1")
    two = cache.overlay(sealed, before[0], tmp_path / "trial-2")
    assert one["trial"] != two["trial"]
    for trial in (one, two):
        assert cache.information(trial["trial"])["full-backing-filename"] == str(image)
        assert trial["browser_root"] == "/var/tmp/xgw-browser.abc"
    assert cache.digest(image) == record["image_sha256"]
    assert (cache.digest(base), cache.digest(prepared)) == before

    with pytest.raises(FileExistsError):
        cache.overlay(sealed, before[0], tmp_path / "trial-1")


@pytest.mark.parametrize("problem", ("base_digest", "wrong_backing", "shutdown"))
def test_rejects_unaccepted_preparation_before_creating_cache(tmp_path, disks, problem):
    base, prepared, serial = disks
    sha = cache.digest(base)
    if problem == "base_digest":
        sha = "a" * 64
    elif problem == "wrong_backing":
        prepared = base
    else:
        serial.write_text("guest exited without a power-down line\n", encoding="utf-8")
    sealed = tmp_path / "cache"
    with pytest.raises(ValueError):
        cache.seal(base, sha, prepared, sealed, "/var/tmp/xgw-browser.abc", serial, 0)
    assert not sealed.exists()


def test_rejects_tampered_cache_before_creating_trial(tmp_path, disks):
    base, prepared, serial = disks
    sha = cache.digest(base)
    sealed = tmp_path / "cache"
    cache.seal(base, sha, prepared, sealed, "/var/tmp/xgw-browser.abc", serial, 0)
    image = sealed / cache.CACHED_IMAGE
    image.chmod(0o600)
    with image.open("ab") as stream:
        stream.write(b"changed")
    work = tmp_path / "trial"
    with pytest.raises(ValueError, match="digest differs"):
        cache.overlay(sealed, sha, work)
    assert not work.exists()
