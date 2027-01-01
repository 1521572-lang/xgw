import json
import shutil
import stat

import pytest

from docs.helpers import noble_image_cache as images
from docs.helpers import noble_qt_image as cache

pytestmark = pytest.mark.skipif(shutil.which("qemu-img") is None, reason="qemu-img is required")


@pytest.fixture
def disks(tmp_path):
    base = tmp_path / "accepted.qcow2"
    prepared = tmp_path / "prepared.qcow2"
    serial = tmp_path / "serial.log"
    environment = tmp_path / "environment.txt"
    images.qemu_image("create", "-f", "qcow2", base, "1M")
    images.qemu_image("create", "-f", "qcow2", "-F", "qcow2", "-b", base, prepared)
    serial.write_text("[  15.036022] reboot: Power down\n", encoding="utf-8")
    environment.write_text("NOBLE_QT_ENVIRONMENT=1\nQT=6.4.2\n", encoding="utf-8")
    return base, prepared, serial, environment


def test_seals_qt_environment_and_creates_distinct_pinned_trials(tmp_path, disks):
    base, prepared, serial, environment = disks
    before = images.digest(base), images.digest(prepared), images.digest(environment)
    sealed = tmp_path / "cache"
    record = cache.seal(base, before[0], prepared, sealed, environment, before[2], serial, 0)
    image = sealed / cache.CACHED_IMAGE
    assert record["profile"] == cache.PROFILE
    assert record["image_sha256"] == images.digest(image)
    assert record["environment_sha256"] == before[2]
    assert images.information(image).get("backing-filename") is None
    for path in (image, sealed / cache.RECORD, sealed / cache.ENVIRONMENT):
        assert stat.S_IMODE(path.stat().st_mode) == 0o400

    args = (sealed, before[0], record["image_sha256"], before[2])
    one = cache.overlay(*args, tmp_path / "one")
    two = cache.overlay(*args, tmp_path / "two")
    assert one["trial"] != two["trial"]
    for trial in (one, two):
        assert images.information(trial["trial"])["full-backing-filename"] == str(image)
    assert (images.digest(base), images.digest(prepared), images.digest(environment)) == before
    assert images.digest(image) == record["image_sha256"]
    with pytest.raises(FileExistsError):
        cache.overlay(*args, tmp_path / "one")


def test_seal_rejects_mismatched_environment_before_creating_cache(tmp_path, disks):
    base, prepared, serial, environment = disks
    sealed = tmp_path / "cache"
    with pytest.raises(ValueError, match="environment digest differs"):
        cache.seal(base, images.digest(base), prepared, sealed, environment, "a" * 64, serial, 0)
    assert not sealed.exists()


@pytest.mark.parametrize(
    "problem", ("base", "image-pin", "manifest-pin", "record", "image", "manifest"),
)
def test_overlay_rejects_changed_or_unpinned_qt_inputs(tmp_path, disks, problem):
    base, prepared, serial, environment = disks
    accepted_sha, environment_sha = images.digest(base), images.digest(environment)
    sealed = tmp_path / "cache"
    record = cache.seal(
        base, accepted_sha, prepared, sealed, environment, environment_sha, serial, 0,
    )
    image_sha = record["image_sha256"]
    if problem == "base":
        accepted_sha = "1" * 64
    elif problem == "image-pin":
        image_sha = "2" * 64
    elif problem == "manifest-pin":
        environment_sha = "3" * 64
    elif problem == "record":
        path = sealed / cache.RECORD
        path.chmod(0o600)
        path.write_text(json.dumps({**record, "profile": "browser"}), encoding="utf-8")
    elif problem == "image":
        image = sealed / cache.CACHED_IMAGE
        image.chmod(0o600)
        with image.open("ab") as stream:
            stream.write(b"changed")
    else:
        manifest = sealed / cache.ENVIRONMENT
        manifest.chmod(0o600)
        manifest.write_text("changed", encoding="utf-8")

    work = tmp_path / "trial"
    with pytest.raises(ValueError):
        cache.overlay(sealed, accepted_sha, image_sha, environment_sha, work)
    assert not work.exists()
