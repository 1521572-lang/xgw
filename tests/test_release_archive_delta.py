import hashlib
import io
import sys
import tarfile

import pytest

from docs.helpers import release_archive_delta as delta

APP = "src/xgw/ui/app.js"
HTML = "src/xgw/ui/index.html"
OTHER = "src/xgw/watch/panel.py"
BEFORE = [(APP, b"old"), (HTML, b"before"), (OTHER, b"unchanged")]
AFTER = [(APP, b"new script"), (HTML, b"after"), (OTHER, b"unchanged")]


def archive(path, rows, *, fault=None):
    with tarfile.open(path, "w:gz") as payload:
        root = tarfile.TarInfo("xgw")
        root.type = tarfile.DIRTYPE
        payload.addfile(root)
        for name, body in rows:
            member = tarfile.TarInfo(f"xgw/{name}")
            if name == APP and fault == "link":
                member.type = tarfile.SYMTYPE
                member.linkname = "index.html"
                payload.addfile(member)
                continue
            if name == APP and fault == "mode":
                member.mode = 0o755
            if name == OTHER and fault == "owner":
                member.uname = "other"
            if name == HTML and fault == "pax":
                member.pax_headers = {"comment": "unexpected"}
            member.size = len(body)
            payload.addfile(member, io.BytesIO(body))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def release(tmp_path):
    source = tmp_path / "source"
    for name, body in AFTER:
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    previous = archive(tmp_path / "previous.tar.gz", BEFORE)
    return previous, source, tmp_path / "candidate.tar.gz"


def test_changed_files_match_source_and_may_differ_in_length(release):
    previous, source, path = release
    assert delta.compare(*previous, *archive(path, AFTER), source, [HTML, APP]) == 4
    assert not (path.parent / "xgw").exists()


@pytest.mark.parametrize("repeat", [False, True])
def test_cli_requires_exact_list_of_changes(release, monkeypatch, capsys, repeat):
    (previous, previous_sha), source, path = release
    _, sha = archive(path, AFTER)
    argv = ["release_archive_delta", "--previous", str(previous), "--previous-sha256",
            previous_sha, "--archive", str(path), "--sha256", sha, "--source", str(source),
            APP, HTML]
    monkeypatch.setattr(sys, "argv", argv)
    if repeat:
        argv.append(APP)
        with pytest.raises(SystemExit) as exc:
            delta.main()
        assert exc.value.code == 1
        assert "ARCHIVE_DELTA=FAIL" in capsys.readouterr().err
    else:
        delta.main()
        assert capsys.readouterr().out.strip() == "ARCHIVE_DELTA=PASS MEMBERS=4 CHANGED=2"


@pytest.mark.parametrize("index", [1, 3])
def test_requires_both_archive_digests(release, index):
    previous, source, path = release
    inputs = [*previous, *archive(path, AFTER)]
    inputs[index] = "0" * 64
    with pytest.raises(ValueError, match="SHA-256"):
        delta.compare(*inputs, source, [APP, HTML])


@pytest.mark.parametrize(("fault", "message"), [
    ("mode", "metadata"), ("owner", "metadata"), ("pax", "metadata"), ("link", "type"),
])
def test_rejects_non_content_changes(release, fault, message):
    previous, source, path = release
    with pytest.raises(ValueError, match=message):
        delta.compare(*previous, *archive(path, AFTER, fault=fault), source, [APP, HTML])


@pytest.mark.parametrize(("rows", "message"), [
    (AFTER[:-1], "names"),
    (AFTER[::-1], "order"),
    ([*AFTER, ("extra", b"unexpected")], "names"),
    ([*AFTER, AFTER[0]], "repeated"),
    ([*AFTER, ("../outside", b"unexpected")], "invalid"),
    ([*AFTER[:2], (OTHER, b"drift")], "changed files"),
    ([BEFORE[0], *AFTER[1:]], "changed files"),
    ([(APP, b"wrong bytes"), *AFTER[1:]], "pinned source"),
])
def test_rejects_unexpected_payload(release, rows, message):
    previous, source, path = release
    with pytest.raises(ValueError, match=message):
        delta.compare(*previous, *archive(path, rows), source, [APP, HTML])
