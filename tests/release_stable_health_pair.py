"""Explicit pytest target for the offline release pair. Requires pinned archives and reference."""

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from test_release_stable_health import DAEMON, snapshot

from docs.helpers import install_code_readiness as files
from docs.helpers import release_archive_window_readiness as check
from xgw.install import UNIT_FILES

BASELINE = "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
UPGRADE = "efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03"
CANDIDATE = Path(__file__).resolve().parents[1]
PENDING = "SYSTEMD_RELOAD_PENDING"


@pytest.fixture(scope="module")
def payloads(tmp_path_factory):
    inputs = Path(os.environ["XGW_INPUT_DIR"])
    assert inputs.is_absolute() and os.geteuid() != 0
    work = tmp_path_factory.mktemp("accepted")
    for name, digest, size in (("baseline", BASELINE, 2210773), ("upgrade", UPGRADE, 2214124)):
        archive = inputs / f"{name}.tar.gz"
        assert archive.stat().st_size == size
        (work / name).mkdir()
        check.prepare_archive(archive, digest, work / name)
    return work / "baseline/xgw", work / "upgrade/xgw"


@pytest.fixture
def root(tmp_path, payloads):
    old, _ = payloads
    root = tmp_path / "installed"
    root.mkdir()
    for source, dest in files.LAYOUT:
        shutil.copytree(old / source, root / dest)
    shutil.copyfile(old / "config.example.toml", root / files.EXAMPLE)
    (root / files.SYSTEMD).mkdir(parents=True)
    for name in UNIT_FILES:
        shutil.copyfile(old / "packaging" / name, root / files.SYSTEMD / name)
    assert len(UNIT_FILES) == 10
    return root


def _fingerprint(root):
    return {p.relative_to(root): files.digest(p) for p in root.rglob("*") if p.is_file()}


def _sample(t):
    # Share the tested status schema. Only the deliberate negative cases alter restart state.
    row = snapshot(t)
    assert row["pending_restart"] is False
    row["members"] = [{"alive": True, "fingerprint": f"private-{i}"} for i in range(5)]
    return row


def _write(root, row):
    path = root / "run/xgw/status.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row), encoding="utf-8")


def _check_tree(result):
    assert "private-" not in json.dumps(result)
    assert result["installed"] == {
        "state": "BASELINE", "code_only": False, "expected": 636, "changed": 16,
        "missing": 0, "extra": 0, "drift": 0, "matched_baseline": 636, "matched_candidate": 620,
    }
    assert result["registered_units"]["matched"] == 10
    assert result["release_bundle"]["source"] == "VALID"


def _one_shot(root, checkout):
    inputs = Path(os.environ["XGW_INPUT_DIR"])
    args = [
        sys.executable, "-B", "-P", "-m", "docs.helpers.release_archive_window_readiness",
        "--root", str(root), "--archive", str(inputs / "upgrade.tar.gz"), "--sha256", UPGRADE,
        "--baseline-archive", str(inputs / "baseline.tar.gz"), "--baseline-sha256", BASELINE,
        "--require-measured-health",
    ]
    env = dict(os.environ, XGW_ROOT=str(root), PYTHONPATH=os.pathsep.join(
        (str(checkout), str(checkout / "src")),
    ))
    prior = _fingerprint(root)
    proc = subprocess.run(args, cwd=checkout, env=env, capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0 and prior == _fingerprint(root)
    assert "private-" not in proc.stdout + proc.stderr
    result = json.loads(proc.stdout)
    assert result["archives"] == {"baseline_sha256": BASELINE, "upgrade_sha256": UPGRADE}
    assert result["snapshot"]["measured_health_required"] and "health_window" not in result
    assert "systemd" not in result and "window_check" not in result
    result["snapshot"].pop("snapshot_age_s")
    _check_tree(result)
    return result


@pytest.mark.parametrize(("case", "expected"), [
    ("MISSING", ["XGW_RESTART_STATE_UNKNOWN"]),
    ("REQUESTED", ["XGW_RESTART_PENDING"]),
    ("CLEAR", []),
])
def test_one_shot(root, case, expected):
    reference = Path(os.environ["XGW_REFERENCE"]).resolve(strict=True)
    assert reference != CANDIDATE
    row = _sample(0)
    row["updated"] = time.time()
    row["watchdog"]["health_observed"] = time.monotonic()
    if case == "MISSING":
        del row["pending_restart"]
    elif case == "REQUESTED":
        row["pending_restart"] = True
    _write(root, row)
    results = {}
    for label, checkout in (("reference", reference), ("candidate", CANDIDATE)):
        result = results[label] = _one_shot(root, checkout)
        print("ONE_SHOT", case, label, json.dumps({
            "blocked_by": result["blocked_by"], "ready": result["snapshot"]["ready"],
            "reasons": result["snapshot"]["reasons"],
        }), flush=True)
    assert results["reference"] == results["candidate"]
    for result in results.values():
        assert result["blocked_by"] == result["snapshot"]["reasons"] == expected
        assert result["snapshot"]["ready"] is (not expected)
    assert not list(Path(os.environ["TMPDIR"]).glob("xgw-release-window-*"))


@pytest.mark.parametrize(("label", "expected", "stop", "count", "repeats"), [
    ("STABLE", [], 300, 16, 15),
    ("PENDING", [PENDING], 300, 16, 15),
    ("FROZEN", ["XGW_HEALTH_OBSERVATION_NOT_FRESH"], 190, 1, 18),
    ("FLAP", ["XGW_HEALTH_STATE_CHANGED"], 120, 6, 6),
    ("REPLACED", ["XGW_MEMBERS_CHANGED"], 120, 6, 6),
    ("RESTART", ["SYSTEMD_DAEMON_CHANGED_DURING_READ"], 300, 16, 15),
])
def test_series(root, tmp_path, payloads, label, expected, stop, count, repeats):
    clock = SimpleNamespace(t=0)
    clock.time = lambda: 2000 + clock.t
    clock.monotonic = lambda: 500 + clock.t

    def advance(seconds):
        assert seconds == 10 and clock.t < stop
        clock.t += seconds

    clock.sleep = advance
    fixture = tmp_path / "samples"
    for t in range(0, stop + 1, 10):
        row = _sample(t)
        row["watchdog"]["health_observed"] -= t % 20
        if t % 20:
            row["members"].reverse()
        if label == "FROZEN":
            row["watchdog"]["health_observed"] = 500
        if label == "FLAP" and t == 120:
            row["since"] = 2115
        if label == "REPLACED" and t == 120:
            row["members"][0]["fingerprint"] = "private-replacement"
        _write(fixture / str(t), row)
    read = check.runtime.read_snapshot

    def get_snapshot(request):
        assert request == root
        return read(fixture / str(clock.t))

    def registration():
        result = {k: [] for k in check.SYSTEMD_BLOCKERS}
        if label == "PENDING":
            result["reload_pending"] = list(check.SYSTEMD_FRAGMENTS)
        return result

    final = DAEMON._replace(invocation="private-new") if label == "RESTART" else DAEMON
    prior, original = _fingerprint(root), _fingerprint(fixture)
    with (
        patch.object(check, "time", clock),
        patch.object(check, "_unit_properties", side_effect=AssertionError("unexpected systemd")),
        patch.object(check, "daemon_identity", side_effect=[DAEMON, final]) as identities,
        patch.object(check, "systemd_registration", side_effect=registration) as registrations,
        patch.object(check.runtime, "read_snapshot", side_effect=get_snapshot) as reads,
    ):
        result = check.assess(
            *payloads, root, inspect_systemd=True, recheck_systemd=True,
            require_measured_health=True, require_stable_health=True,
        )
    _check_tree(result)
    window = result["health_window"]
    print("SERIES", label, json.dumps({
        "stop": clock.t, "health_window": window, "blocked_by": result["blocked_by"],
        "ready": result["snapshot"]["ready"], "state": result["window_check"]["state"],
    }), flush=True)
    assert prior == _fingerprint(root) and original == _fingerprint(fixture)
    assert identities.call_count == registrations.call_count == 2
    assert reads.call_count == stop // 10 + 1 and clock.t == stop
    assert window["completed"] == count and window["required_s"] == 300
    assert window["repeated"] == repeats and window["checkpoints"] == 0
    assert window["stable"] is (label in ("STABLE", "PENDING"))
    assert window["reason"] == (None if window["stable"] else expected[0])
    assert result["blocked_by"] == expected
    assert result["window_check"]["state"] == ("BLOCKED" if expected else "INCOMPLETE")
    assert result["snapshot"]["ready"] is (label != "FROZEN")
    assert window["observed_s"] == window["measurement_span_s"] == (count - 1) * 20
