"""Replay the VPN seek runner with synthetic inputs and no host operations."""

import json
import os
import signal
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

import pytest
from test_playback_seek_flow import BOOT, _trace

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "docs/helpers/selective_vpn_seek.sh"
pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux Bash runner")

# The actual run(), vpn_status(), flow(), cleanup and decision tree run in Bash.
# All external services are functions. No service binary exists on the test PATH.
STUBS = r"""
headless_tests() { return 0; }
sudo() { [[ "$*" == "-n true" ]]; }
flock() { [[ "$*" == "-n 9" ]]; }
systemctl() { [[ "$1" == is-active ]]; }
http_port() { printf '12345\n'; }
sleep() { :; }
https_control() { [[ "$SCENARIO" != "$label" ]]; }
settings() {
  if [[ "$SCENARIO" == "settings-change" && "$label" == "settings-after" ]]; then
    printf 'changed\n'
  else
    printf 'same\n'
  fi
}
stage_snapshot_tools() { TOOLS=/tmp/xgw-vpn-seek-tools.FIXTURE0; }
snapshot_tool() {
  [[ "$1" != --help ]] || return 0
  [[ "$SCENARIO" != "$label" ]] || return 2
  printf '%s' "$(<"$D/$label.input")"
}
timeout() {
  case "$label" in
    vpn-before|vpn-after)
      printf '%s' "$(<"$D/$label.input")" ;;
    resolve)
      [[ "$SCENARIO" != "$label" ]] ;;
    play-seek)
      [[ "$*" == *"play --seconds 300 --seek-forward 480 --strict --peers --samples "* ]] ||
        return 98
      printf '%s' "$(<"$D/summary.json")"
      [[ "$SCENARIO" != "$label" ]] || return 124 ;;
    flow-seek)
      [[ "$4 $5 $6" == "sudo -n journalctl" ]] || return 98
      printf '%s\n' "$@" >>"$D/journal-request"
      [[ "$SCENARIO" != journal-error ]] || return 1
      printf '%s' "$(<"$D/events")" ;;
    route-tools-cleanup)
      [[ "$4 $5 $6" == "sudo -n rm" && "$SCENARIO" != "$label" ]] ;;
    *) return 98 ;;
  esac
}
"""


def _inputs(root, case):
    tags = {
        "bridge": ["proxy-bridge"],
        "both": ["proxy-private", "proxy-bridge"],
        "direct": ["direct"],
        "selective": ["xgw-zapret2"],
        "mixed": ["proxy-private", "xgw-zapret2"],
        "partial": ["proxy-private", "proxy-bridge"],
    }.get(case, ["proxy-private"])
    summary, log, journal, before, after = _trace(tags, window=120 if case == "short" else 300)
    if case == "missing-seek":
        log[3]["seek"] = {}
    elif case == "different-summary":
        summary["samples"] -= 1
    elif case == "stopped":
        summary["outcome"] = "stopped"
    elif case == "little-data":
        log[4]["sockets"][0]["bytes_received"] -= 1
    elif case == "rotation":
        after["config_sha256"] = "b" * 64
    elif case == "new-epoch":
        after["xray_epoch"] = f"{BOOT}:43:1"
    elif case == "wide":
        after["unix"] = 281
    elif case == "rule-before":
        before["client_zapret2_rule"] = True
    elif case == "rule-after":
        after["client_zapret2_rule"] = True
    elif case == "partial":
        journal.pop()
    elif case == "duplicate":
        journal *= 2
    elif case == "empty-journal":
        journal.clear()
    elif case == "limit":
        journal += [{}] * 4999

    status = {"fresh": True, "policy_matched": True, "mode": "off",
              "engine_mode": "off", "state": "off"}
    for label in ("vpn-before", "vpn-after"):
        card = status.copy()
        if case == label:
            card["state"] = "active"
        if case == f"{label}-fresh":
            card["fresh"] = "false"
        if case == f"{label}-policy":
            card["policy_matched"] = 1
        (root / f"{label}.input").write_text(json.dumps(card))
    (root / "route-before.input").write_text(json.dumps(before))
    (root / "route-after.input").write_text(json.dumps(after))
    (root / "events").write_text("\n".join(map(json.dumps, journal)))
    saved = {"empty-summary": "", "malformed": "private text"}.get(case, json.dumps(summary))
    (root / "summary.json").write_text(saved)
    if case != "no-samples":
        path = root / "play-samples.jsonl"
        path.write_text("" if case == "empty-samples" else "\n".join(map(json.dumps, log)))
        path.chmod(0o600)
    if case == "log-error":
        (root / "steps.tsv").mkdir()


def _run(root, case):
    _inputs(root, case)
    tools = root / "bin"
    tools.mkdir()
    for name in ("env", "cmp", "tee"):
        (tools / name).symlink_to(Path("/usr/bin") / name)

    source = SCRIPT.read_text()
    # Do not evaluate the gateway entry point, configuration readers or staging.
    start = source.index("\nrun() {")
    body = source.index("\nrun play-unit headless_tests")
    program = (
        "set -uo pipefail\numask 077\n"
        + source[start:source.index("\nhttp_port() {")]
        + source[source.index("\ncleanup() {"):body]
        + STUBS + source[body:]
    )
    # A full replay starts several interpreters and logs up to 20 steps. Bound
    # the whole process group, including the background player and pipelines.
    with subprocess.Popen(
        ["/bin/bash", "--noprofile", "--norc", "-c", program],
        cwd=root, start_new_session=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env={"PATH": str(tools), "SRC": str(ROOT), "PY": sys.executable, "D": str(root),
             "SCENARIO": case, "HOME": str(root), "LANG": "C.UTF-8"},
    ) as child:
        try:
            stdout, stderr = child.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            with suppress(ProcessLookupError):
                os.killpg(child.pid, signal.SIGKILL)
            stdout, _ = child.communicate()
            completed = stdout.splitlines()
            last = completed[-1].split("\t")[0] if completed else "none"
            pytest.fail(f"VPN replay exceeded 60s after {len(completed)} steps, last={last}")
    if case == "log-error":
        return child.returncode, {}
    assert stderr == ""
    steps = (root / "steps.tsv").read_text().splitlines()
    # The player and second snapshot can log concurrently.
    assert sorted(steps) == sorted(stdout.splitlines())
    records = {name: int(rc) for name, rc in (line.split("\t") for line in steps)}
    assert len(records) == len(steps) and 98 not in records.values()
    return child.returncode, records


def _finish(steps):
    assert list(steps)[-5:] == [
        "vpn-after", "https-after", "settings-after", "settings-unchanged", "route-tools-cleanup",
    ]


@pytest.mark.parametrize("case", [
    "direct", "selective", "mixed", "partial", "duplicate", "limit", "empty-journal",
    "rotation", "rule-after", "little-data", "missing-seek", "different-summary", "short",
    "stopped", "malformed", "no-samples", "empty-samples", "empty-summary",
])
def test_reject_false_success(tmp_path, case):
    code, steps = _run(tmp_path, case)
    assert code == 2
    _finish(steps)
    assert {name: rc for name, rc in steps.items() if rc} == {"flow-seek": 2}
    payload = (tmp_path / "flow-seek.out").read_text()
    assert all(value not in payload for value in ("192.0.", "198.51.", "cookie-", "proxy-",
                                                  "private", "43120", BOOT, str(tmp_path)))
    result = json.loads(payload)
    assert result.get("ok", False) is False
    if case in ("no-samples", "empty-samples", "empty-summary"):
        assert not (tmp_path / "journal-request").exists()
        assert result["reason"] == "missing_playback_evidence"
    elif case in ("direct", "mixed", "selective"):
        assert result["flow_seek"] == "UNEXPECTED_ROUTE"
    elif case == "partial":
        assert result["flow_seek"] == "PARTIAL"
    elif case == "stopped":
        assert result["flow_seek"] == "VPN_CONFIRMED" and not result["playback_verified"]


@pytest.mark.parametrize(("case", "groups"), [
    ("xray", {"xray": 1}), ("bridge", {"sing-box": 1}), ("both", {"xray": 1, "sing-box": 1}),
])
def test_only_confirmed_vpn_passes(tmp_path, case, groups):
    code, steps = _run(tmp_path, case)
    assert code == 0 and len(steps) == 20 and not any(steps.values())
    _finish(steps)
    result = json.loads((tmp_path / "flow-seek.out").read_bytes())
    assert result["ok"] and result["flow_seek"] == "VPN_CONFIRMED"
    assert result["seek_evidence"] == "verified" and result["playback_verified"]
    assert result["groups"] == groups and not result["unmatched"]
    assert (tmp_path / "journal-request").read_text().splitlines() == [
        "-k", "2", "12", "sudo", "-n", "journalctl", "-q", "--no-pager",
        "-b", BOOT.replace("-", ""), "-u", "xgw-xray.service", "_PID=42",
        "--since", "@100", "--until", "@251", "-n", "5000", "-o", "json",
        "--output-fields=MESSAGE,_PID,_BOOT_ID,_SYSTEMD_UNIT",
    ]
    for name in ("play-seek.out", "play-samples.jsonl", "route-journal.jsonl", "flow-seek.out"):
        assert (tmp_path / name).stat().st_mode & 0o077 == 0


@pytest.mark.parametrize(("case", "failure"), [
    ("vpn-before-fresh", "vpn-before"), ("vpn-before-policy", "vpn-before"),
    ("vpn-before", "vpn-before"), ("https-before", "https-before"),
    ("resolve", "resolve"), ("route-before", "route-before"), ("rule-before", "route-off"),
])
def test_failed_precondition_blocks_player(tmp_path, case, failure):
    code, steps = _run(tmp_path, case)
    assert code == 2 and steps[failure] != 0 and "play-seek" not in steps
    assert not (tmp_path / "journal-request").exists()
    if "route-tools" in steps:
        _finish(steps)


@pytest.mark.parametrize(("case", "failure"), [
    ("play-seek", "play-seek"), ("route-after", "route-after"), ("journal-error", "flow-seek"),
    ("wide", "flow-seek"), ("new-epoch", "flow-seek"), ("vpn-after", "vpn-after"),
    ("vpn-after-fresh", "vpn-after"), ("vpn-after-policy", "vpn-after"),
    ("https-after", "https-after"), ("settings-change", "settings-unchanged"),
    ("route-tools-cleanup", "route-tools-cleanup"),
])
def test_late_failure_preserves_controls(tmp_path, case, failure):
    code, steps = _run(tmp_path, case)
    assert code == 2 and steps[failure] != 0
    _finish(steps)
    if case in ("wide", "new-epoch", "route-after"):
        assert not (tmp_path / "journal-request").exists()
    if case == "play-seek":
        assert steps["play-seek"] == 124 and steps["flow-seek"] == 0


def test_step_log_failure_stops_run(tmp_path):
    code, _ = _run(tmp_path, "log-error")
    assert code == 2 and not (tmp_path / "vpn-before.out").exists()
