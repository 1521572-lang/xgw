"""Replay synthetic mpv records without a player, URL, network or gateway."""

import json
import sys
from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from docs.helpers import headless_playback as playback


def _record(window=300, *, cached=6.5, offset=0.5):
    target = max(485.25, cached + 5)
    landed = target + offset
    evidence = {"from": 5.25, "cached_until": cached, "target": target, "landed": landed}
    sample = {"height": 720, "paused-for-cache": False, "seeking": False,
              "cache-speed": 150000, "demuxer-cache-duration": 2, "eligible_phase": False}
    log = [
        dict(sample, mono=10, **{"time-pos": 4.25}),
        dict(sample, mono=11, **{"time-pos": 5.25, "demuxer-cache-time": cached}),
        dict(sample, mono=12, seeking=True, **{"time-pos": 5.25}),
    ]
    log.extend(dict(sample, mono=13 + tick, eligible_phase=True, **{"time-pos": landed + tick})
               for tick in range(window + 1))
    log[3]["seek"] = evidence.copy()
    summary = {
        "ok": True, "outcome": "elapsed", "bitrate_bps": 800000, "samples": window + 1,
        "seek_target": target, "seek_observed": True, "seek": evidence,
        "cache_min_seconds": 2, "cache_read_median_Bps": 150000,
        "acceptance": {"ok": True, "required_seconds": window, "observed_seconds": window,
                       "progress_ratio": 1, "target_height_ratio": 1, "sampling_gap_seconds": 0,
                       "stall_seconds": 0, "longest_stall_seconds": 0},
    }
    return summary, log


def _write(root, summary, log):
    previous, samples = root / "summary.json", root / "player.jsonl"
    previous.write_text(json.dumps(summary))
    samples.write_text("\n".join(map(json.dumps, log)))
    for path in (previous, samples):
        path.chmod(0o600)
    return previous, samples


CASES = {
    "empty": "seek_mismatch", "wrong_from": "seek_mismatch", "wrong_cache": "seek_mismatch",
    "wrong_target": "seek_mismatch", "wrong_landing": "seek_mismatch",
    "bad_summary": "summary_mismatch", "missing_summary": "seek_mismatch",
    "no_origin": "request_missing", "unknown_cache": "cache_unknown",
    "duplicate": "invalid_phase", "early": "earlier_landing", "reordered": "invalid_timeline",
    "not_advancing": "landing_unconfirmed", "landing_limit": "landing_unconfirmed",
    "in_cache": "landing_unconfirmed", "bad_flag": "invalid_phase",
}


def _altered(case):
    summary, log = _record(offset=3 if case == "landing_limit" else 0.5)
    if case == "empty":
        log[3]["seek"] = {}
    elif case.startswith("wrong_"):
        key = {"wrong_from": "from", "wrong_cache": "cached_until",
               "wrong_target": "target", "wrong_landing": "landed"}[case]
        # Even two agreeing copies of the event cannot replace the underlying samples.
        summary["seek"][key] += 1
        log[3]["seek"][key] += 1
    elif case == "bad_summary":
        summary["seek_target"] += 1
    elif case == "missing_summary":
        del summary["seek"]
    elif case == "no_origin":
        del log[:3]
    elif case == "unknown_cache":
        log[1]["demuxer-cache-time"] = None
    elif case == "duplicate":
        log[-1]["seek"] = summary["seek"]
    elif case == "early":
        log[2].update({"seeking": False, "time-pos": 485.25})
    elif case == "reordered":
        log[1]["mono"] = log[0]["mono"]
    elif case == "not_advancing":
        log[2]["time-pos"] = log[3]["time-pos"]
    elif case == "in_cache":
        log[1]["demuxer-cache-time"] = log[3]["time-pos"]
    elif case == "bad_flag":
        log[0]["eligible_phase"] = 0
    return summary, log


@pytest.mark.parametrize("case", CASES)
def test_legacy_consistency_is_not_a_seek_verdict(tmp_path, case):
    result = playback.replay(*_write(tmp_path, *_altered(case)))
    assert result["ok"] and result["seek_observed"] and not result["differing_fields"]
    assert "seek_evidence" not in result and "playback_verified" not in result


@pytest.mark.parametrize(("case", "reason"), CASES.items())
def test_seek_needs_evidence_beyond_the_marker(tmp_path, case, reason):
    result = playback.replay(*_write(tmp_path, *_altered(case)), require_seek_window=300)
    assert result["ok"] is False and result["seek_evidence"] == reason
    assert result["playback_verified"] is True


@pytest.mark.parametrize(("window", "cached", "offset"), [
    (120, 6.5, -2.75), (300, 6.5, 0.5), (900, 600, 2.75),
])
def test_verified_seek_with_short_buffer_and_full_window(tmp_path, window, cached, offset):
    result = playback.replay(*_write(tmp_path, *_record(window, cached=cached, offset=offset)),
                             require_seek_window=window)
    assert result["ok"] and result["playback_verified"] and result["seek_evidence"] == "verified"
    assert result["cache_buffer_below_5s"] is True


@pytest.mark.parametrize("case", ["stalled", "failed", "stopped", "changed"])
def test_seek_does_not_override_playback_or_summary_failure(tmp_path, case):
    summary, log = _record()
    if case == "stalled":
        for row in log[24:31]:
            row["paused-for-cache"] = True
        summary["acceptance"] = playback.playback_acceptance(log[3:], 300)
        assert not summary["acceptance"]["ok"]
        summary["ok"] = False
    elif case == "failed":
        summary["ok"] = False
    elif case == "stopped":
        summary["outcome"] = "mpv_or_seek_error"
    else:
        summary["samples"] -= 1
    result = playback.replay(*_write(tmp_path, summary, log), require_seek_window=300)
    assert result["seek_evidence"] == "verified"
    assert result["ok"] is False and result["playback_verified"] is False


@pytest.mark.parametrize(("case", "rc"), [
    ("pass", 0), ("window", 2), ("missing", 2), ("private", 2), ("marker", 2),
])
def test_replay_cli_is_offline_and_does_not_echo_private_data(
        tmp_path, monkeypatch, capsys, case, rc):
    summary, log = _record(120 if case == "window" else 300)
    summary["secret"] = "private-fixture"
    log[0]["secret"] = "private-fixture"
    if case == "missing":
        del log[3]["seek"]
        summary.update(seek_observed=False, seek_target=None, seek=None)
    if case == "marker":
        log[3]["seek"] = "private-fixture"
    previous, samples = _write(tmp_path, summary, log)
    if case == "private":
        samples.chmod(0o644)
    before = previous.read_bytes(), samples.read_bytes()

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected process, network or media access")

    monkeypatch.setattr(playback.shutil, "which", forbidden)
    monkeypatch.setattr(playback.subprocess, "Popen", forbidden)
    monkeypatch.setattr(playback.socket, "socket", forbidden)
    monkeypatch.setattr(playback, "read_format", forbidden)
    monkeypatch.setattr(sys, "argv", ["playback", str(previous), "replay", "--samples",
                                      str(samples), "--require-seek-window", "300"])
    assert playback.main() == rc
    output = capsys.readouterr()
    assert "private-fixture" not in output.out + output.err
    assert str(tmp_path) not in output.out + output.err
    assert json.loads(output.out)["ok"] is (rc == 0)
    assert before == (previous.read_bytes(), samples.read_bytes())


@pytest.mark.parametrize(("cached", "target", "flags"), [
    (6.5, 485.25, []), (600, 605, []), (6.5, 485.25, ["--peers"]),
    (6.5, 485.25, ["--peers", "--fast-peers"]),
])
def test_capture_to_replay_without_player(tmp_path, monkeypatch, capsys, cached, target, flags):
    # Supply only properties mpv would return. Let capture() issue the seek and write the log.
    frames = iter(_record(cached=cached)[1])
    commands = []
    now = 0.0

    def advance(seconds):
        nonlocal now
        now += seconds

    def command(*args):
        commands.append(args)
        return {"error": "success"}

    def sample():
        frame = next(frames)
        return {key: frame.get(key) for key in playback.PROPERTIES}

    clock = SimpleNamespace(monotonic=lambda: now, time=lambda: 1000 + now, sleep=advance)
    proc = SimpleNamespace(pid=42, terminate=lambda: None, wait=lambda timeout: 0)
    sock = SimpleNamespace(settimeout=lambda timeout: None, connect=lambda address: None)
    reads = []
    monkeypatch.setattr(playback, "player_sockets", lambda pid: reads.append(pid) or [])
    monkeypatch.setattr(playback, "time", clock)
    monkeypatch.setattr(playback, "read_format", lambda source: ("fixture", 2000, 800000))
    monkeypatch.setattr(playback.shutil, "which", lambda name: name)
    monkeypatch.setattr(playback.subprocess, "Popen", lambda *a, **kw: nullcontext(proc))
    monkeypatch.setattr(playback.socket, "socket", lambda *a: nullcontext(sock))
    monkeypatch.setattr(playback.Path, "is_socket", lambda path: True)
    monkeypatch.setattr(playback, "Player", lambda sock: SimpleNamespace(command=command,
                                                                        sample=sample))
    previous, samples = tmp_path / "summary.json", tmp_path / "samples.jsonl"
    monkeypatch.setattr(sys, "argv", ["playback", "fixture", "play", "--strict", "--seconds",
                                      "120", "--seek-forward", "480", "--samples", str(samples),
                                      *flags])
    assert playback.main() == 0
    assert commands == [("loadfile", "fixture"), ("seek", target, "absolute+exact")]
    previous.write_text(capsys.readouterr().out)
    previous.chmod(0o600)
    result = playback.replay(previous, samples, require_seek_window=120)
    assert result["ok"] and result["seek_evidence"] == "verified"
    assert result["samples"] == 136 and result["acceptance"]["observed_seconds"] == 120
    log = playback.read_log(samples)
    assert len(log) == 139
    assert len(reads) == (len(log) if flags else 0) + (180 if "--fast-peers" in flags else 0)
    assert all(pid == 42 for pid in reads)
    extra = [row for row in log if "socket_reads" in row]
    assert extra == (log[3:23] if "--fast-peers" in flags else [])
    for row in extra:
        assert len(row["socket_reads"]) == 9
        assert [read["socket_unix"] for read in row["socket_reads"]] == pytest.approx(
            [row["unix"] + slot / 10 for slot in range(1, 10)]
        )


@pytest.mark.parametrize("flags", [["--fast-peers"], ["--peers", "--fast-peers"],
                                   ["--seek-forward", "480", "--fast-peers"]])
def test_fast_peers_requires_both_options(tmp_path, monkeypatch, flags):
    output = tmp_path / "samples.jsonl"
    monkeypatch.setattr(sys, "argv", ["playback", "fixture", "play", "--seconds", "120",
                                      "--samples", str(output), *flags])
    with pytest.raises(SystemExit) as exc:
        playback.main()
    assert exc.value.code == 2 and not output.exists()


def test_fast_peers_skips_late_reads(monkeypatch):
    now = 0.35

    def advance(seconds):
        nonlocal now
        now += seconds

    def slow_read(pid):
        advance(0.35)
        return []

    monkeypatch.setattr(playback, "time", SimpleNamespace(
        monotonic=lambda: now, time=lambda: 1000 + now, sleep=advance,
    ))
    monkeypatch.setattr(playback, "player_sockets", slow_read)
    reads = playback._extra_reads(42, 0, 0.85)
    assert [row["socket_start_unix"] for row in reads] == pytest.approx([1000.4, 1000.8])
    assert playback._extra_reads(42, 0, 1) == []
