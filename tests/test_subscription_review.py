"""The offline review exporter must never publish an incomplete set as ready."""

import stat
import struct
import zlib

import pytest

from docs.helpers.release_subscription_ui import export_review


def _png(width, value):
    def chunk(name, data):
        crc = zlib.crc32(name + data)
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", crc)

    header = struct.pack(">IIBBBBB", width, 850, 8, 0, 0, 0, 0)
    pixels = (b"\x00" + bytes([value]) * width) * 850
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def _frames(root, sizes):
    root.mkdir()
    for size in sizes:
        for i, state in enumerate(("responding", "tip", "all", "empty")):
            data = _png(450 if size == "qt" else int(size), i)
            (root / f"{size}-{state}.png").write_bytes(data)
    return root


@pytest.mark.parametrize("view", ["builtin", "proton", "firefox", "chromium"])
def test_frame_set_is_complete_private_and_never_merged(tmp_path, view):
    sizes = ["qt"] if view in ("builtin", "proton") else ["1280", "390"]
    source = _frames(tmp_path / "source", sizes)
    dest = tmp_path / "frames"
    export_review(source, dest, view)
    assert stat.S_IMODE(dest.stat().st_mode) == 0o700
    assert len(list(dest.iterdir())) == len(sizes) * 4
    for frame in source.iterdir():
        assert (dest / frame.name).read_bytes() == frame.read_bytes()
    with pytest.raises(FileExistsError):
        export_review(source, dest, view)


@pytest.mark.parametrize("problem", [
    "missing", "extra", "link", "duplicate", "truncated", "wrong-size", "too-large",
])
def test_incomplete_or_unexpected_output_stays_private(tmp_path, problem):
    source = _frames(tmp_path / "source", ["1280", "390"])
    dest = tmp_path / "frames"
    frame = source / "390-tip.png"
    if problem == "missing":
        frame.unlink()
    elif problem == "extra":
        (source / "session.txt").touch()
    elif problem == "link":
        frame.symlink_to(frame.rename(tmp_path / "other.png"))
    elif problem == "duplicate":
        frame.write_bytes((source / "390-all.png").read_bytes())
    elif problem == "truncated":
        frame.write_bytes(frame.read_bytes()[:-1])
    elif problem == "wrong-size":
        frame.write_bytes(_png(1280, 42))
    else:
        with frame.open("ab") as stream:
            stream.truncate(8 * 1024**2 + 1)
    with pytest.raises(ValueError):
        export_review(source, dest, "firefox")
    assert not dest.exists()
