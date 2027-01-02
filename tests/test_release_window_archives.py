"""Both archives must match their own pins before the readiness observer runs."""

import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path

import pytest

from docs.helpers import release_archive_window_readiness as check


def _archive(directory, content):
    directory.mkdir()
    path = directory / "xgw.tar.gz"
    with tarfile.open(path, "w:gz") as payload:
        asset = tarfile.TarInfo("xgw/src/xgw/ui/app.js")
        asset.size = len(content)
        payload.addfile(asset, io.BytesIO(content))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def options(tmp_path, monkeypatch):
    old, before = _archive(tmp_path / "old", b"before")
    new, after = _archive(tmp_path / "new", b"after")
    monkeypatch.setattr(check.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(check, "assess", lambda *_a, **_kw: pytest.fail("unexpected observation"))
    return {
        "--archive": str(new), "--sha256": after,
        "--baseline-archive": str(old), "--baseline-sha256": before,
        "--root": str(tmp_path / "root"),
    }


def _run(monkeypatch, options):
    args = [item for pair in options.items() for item in pair]
    monkeypatch.setattr(sys, "argv", ["readiness", *args])
    return check.main()


@pytest.mark.parametrize("legacy", [False, True])
def test_distinct_inputs_cleanup_and_blockers(tmp_path, monkeypatch, capsys, options, legacy):
    previous = tmp_path / "previous"
    if legacy:
        options.pop("--baseline-archive")
        options.pop("--baseline-sha256")
        options["--baseline"] = str(previous)
        previous.mkdir()
    observed = []

    def observe(baseline, source, root, **kwargs):
        assert root == tmp_path / "root"
        assert not kwargs["inspect_systemd"] and not kwargs["recheck_systemd"]
        if legacy:
            assert baseline == previous
        else:
            assert (baseline / "src/xgw/ui/app.js").read_bytes() == b"before"
        assert (source / "src/xgw/ui/app.js").read_bytes() == b"after"
        observed.extend((baseline, source))
        return {"blocked_by": ["XGW_SNAPSHOT_UNREADABLE"]}

    monkeypatch.setattr(check, "assess", observe)
    assert _run(monkeypatch, options) == 0
    result = json.loads(capsys.readouterr().out)
    assert result.pop("blocked_by") == ["XGW_SNAPSHOT_UNREADABLE"]
    if legacy:
        assert not result
    else:
        assert result == {"archives": {"baseline_sha256": options["--baseline-sha256"],
                                       "upgrade_sha256": options["--sha256"]}}
    old, new = observed
    assert old.exists() is legacy and not new.exists()
    assert not (tmp_path / "root").exists()


@pytest.mark.parametrize("fault", [
    "no_pin", "short_pin", "stray_pin", "both_sources", "no_source", "same_digest",
])
def test_rejects_ambiguous_pair(tmp_path, monkeypatch, options, fault):
    if fault == "no_pin":
        options.pop("--baseline-sha256")
    elif fault == "short_pin":
        options["--baseline-sha256"] = "abc"
    elif fault == "stray_pin":
        options.pop("--baseline-archive")
        options["--baseline"] = str(tmp_path)
    elif fault == "both_sources":
        options["--baseline"] = str(tmp_path)
    elif fault == "no_source":
        options.pop("--baseline-archive")
        options.pop("--baseline-sha256")
    else:
        options["--baseline-sha256"] = options["--sha256"]
    with pytest.raises(SystemExit) as exc:
        _run(monkeypatch, options)
    assert exc.value.code == 2


@pytest.mark.parametrize("fault", ["wrong_baseline", "wrong_upgrade", "swapped", "invalid_tar"])
def test_bad_archive_rejected_before_observation(tmp_path, monkeypatch, capsys, options, fault):
    if fault == "wrong_baseline":
        options["--baseline-sha256"] = "0" * 64
    elif fault == "wrong_upgrade":
        options["--sha256"] = "0" * 64
    elif fault == "swapped":
        options["--archive"], options["--baseline-archive"] = (
            options["--baseline-archive"], options["--archive"],
        )
    else:
        invalid = tmp_path / "invalid.tar.gz"
        invalid.write_bytes(b"invalid archive")
        options["--archive"] = str(invalid)
        options["--sha256"] = hashlib.sha256(invalid.read_bytes()).hexdigest()
    assert _run(monkeypatch, options) == 2
    out, err = capsys.readouterr()
    assert not out and "READINESS=ERROR" in err
    assert not (tmp_path / "root").exists()


@pytest.fixture
def mobile_args(options):
    args = [item for pair in options.items() for item in pair]
    args.extend(["--mobile-group", "--systemd", "--systemd-recheck", "--require-measured-health",
                 "--require-stable-health", "--unit-directives", "--desktop-entrypoints",
                 "--session-desktop-entrypoint", "--strict-window"])
    args[args.index("--root") + 1] = "/"
    return args


@pytest.mark.parametrize("fault", ["non_strict", "baseline", "upgrade"])
def test_mobile_pair_rejected_before_observation(monkeypatch, options, mobile_args, fault):
    from docs.helpers import release_native_audit as native

    if fault != "baseline":
        monkeypatch.setattr(native, "BASE_SHA256", options["--baseline-sha256"])
    if fault != "upgrade":
        monkeypatch.setattr(native, "MOBILE_REHEARSAL", options["--sha256"])
    if fault == "non_strict":
        mobile_args.remove("--strict-window")
    monkeypatch.setattr(sys, "argv", ["readiness", *mobile_args])
    with pytest.raises(SystemExit) as exc:
        check.main()
    assert exc.value.code == 2


@pytest.mark.parametrize(("fault", "reason"), [
    ("none", ""),
    ("count", "MOBILE_INSTALL_LAYOUT_MISMATCH"),
    ("delta", "MOBILE_INSTALL_LAYOUT_MISMATCH"),
    ("units", "MOBILE_REGISTERED_UNITS_MISMATCH"),
    ("bundle", "MOBILE_RELEASE_BUNDLE_NOT_MATCHED"),
    ("pending", "SYSTEMD_RELOAD_PENDING"),
    ("pending_bundle", "MOBILE_RELEASE_BUNDLE_NOT_MATCHED"),
])
def test_mobile_window_requires_exact_installed_layout(
    monkeypatch, options, mobile_args, capsys, fault, reason,
):
    from docs.helpers import release_native_audit as native

    monkeypatch.setattr(native, "BASE_SHA256", options["--baseline-sha256"])
    monkeypatch.setattr(native, "MOBILE_REHEARSAL", options["--sha256"])
    monkeypatch.setattr(check, "session_data_dirs", lambda: ())
    monkeypatch.setattr(sys, "argv", ["readiness", *mobile_args])
    pending = fault in ("pending", "pending_bundle")
    result = {
        "installed": {"expected": 635 if fault == "count" else 636,
                      "changed": 36 if fault == "delta" else 37},
        "registered_units": {"expected": 10, "matched": 9 if fault == "units" else 10},
        "release_bundle": {"target": "ABSENT" if "bundle" in fault else "MATCH"},
        "blocked_by": ["SYSTEMD_RELOAD_PENDING"] if pending else [],
        "window_check": {"state": "BLOCKED" if pending else "CHECKS_PASSED",
                         "missing_checks": [], "reload_pending_only": pending},
    }
    monkeypatch.setattr(check, "assess", lambda *_a, **_kw: result)
    assert check.main() == (3 if reason else 0)
    evidence = json.loads(capsys.readouterr().out)
    assert evidence["window_check"]["reload_pending_only"] is (fault == "pending")
    assert evidence["window_check"]["state"] == ("BLOCKED" if reason else "CHECKS_PASSED")
    expected = ["SYSTEMD_RELOAD_PENDING"] if pending else []
    if reason and fault != "pending":
        expected.append(reason)
    assert evidence["blocked_by"] == expected


@pytest.mark.parametrize("fault", [
    "none", "wrong_base", "wrong_candidate", "non_strict", "mixed_modes",
    "wrong_path", "extra_change", "wrong_layout", "incomplete_install", "wrong_units", "bundle",
])
def test_mobile_status_requires_exact_r2_to_r3_transition(
    monkeypatch, options, mobile_args, capsys, fault,
):
    from docs.helpers import release_native_audit as native

    mobile_args[mobile_args.index("--mobile-group")] = "--mobile-status"
    if fault != "wrong_base":
        monkeypatch.setattr(native, "MOBILE_REHEARSAL", options["--baseline-sha256"])
    if fault != "wrong_candidate":
        monkeypatch.setattr(check, "MOBILE_STATUS_SHA256", options["--sha256"])
    if fault == "non_strict":
        mobile_args.remove("--strict-window")
    if fault == "mixed_modes":
        mobile_args.append("--mobile-group")
    monkeypatch.setattr(sys, "argv", ["readiness", *mobile_args])
    if fault in ("wrong_base", "wrong_candidate", "non_strict", "mixed_modes"):
        with pytest.raises(SystemExit) as exc:
            check.main()
        assert exc.value.code == 2
        return

    status = check.files.PACKAGE / "watch/status.py"
    other = check.files.PACKAGE / "watch/panel.py"
    before = {check.files.PACKAGE / f"part-{i}": "old" for i in range(634)}
    before.update({status: "old", other: "old"})
    after = {**before, status: "new"}
    if fault == "wrong_path":
        after = {**before, other: "new"}
    if fault == "extra_change":
        after[other] = "new"
    if fault == "wrong_layout":
        del after[other]

    def manifest(tree):
        return before if tree.parent.name == "baseline" else after

    monkeypatch.setattr(check.files, "manifest", manifest)
    if fault in ("wrong_path", "extra_change", "wrong_layout"):
        assert check.main() == 2
        assert "READINESS=ERROR" in capsys.readouterr().err
        return

    result = {
        "installed": {"state": "BASELINE", "code_only": True, "expected": 636, "changed": 1,
                      "matched_baseline": 636, "matched_candidate": 635},
        "registered_units": {"expected": 10, "matched": 10},
        "release_bundle": {"target": "MATCH"},
        "blocked_by": [],
        "window_check": {"state": "CHECKS_PASSED", "missing_checks": [],
                         "reload_pending_only": False},
    }
    if fault == "incomplete_install":
        result["installed"]["matched_baseline"] = 635
    if fault == "wrong_units":
        result["registered_units"]["matched"] = 9
    if fault == "bundle":
        result["release_bundle"]["target"] = "ABSENT"
    monkeypatch.setattr(check, "session_data_dirs", lambda: ())
    monkeypatch.setattr(check, "assess", lambda *_a, **_kw: result)
    assert check.main() == (0 if fault == "none" else 3)
    evidence = json.loads(capsys.readouterr().out)
    assert evidence["window_check"]["state"] == ("CHECKS_PASSED" if fault == "none" else "BLOCKED")
    assert evidence["archives"] == {"baseline_sha256": options["--baseline-sha256"],
                                    "upgrade_sha256": options["--sha256"]}


PICKER_FAULTS = (
    "none", "wrong_base", "wrong_candidate", "non_strict", "mixed_modes",
    "wrong_path", "status_only", "extra_change", "wrong_layout", "renamed",
    "incomplete_install", "wrong_units", "bundle", "mixed_install", "code_only",
    "incorrect_overlap", "wrong_delta", "prior_block",
)


@pytest.mark.parametrize("fault", PICKER_FAULTS)
def test_subscription_picker_requires_exact_r2_to_r4_transition(
    monkeypatch, options, mobile_args, capsys, fault,
):
    _check_picker(monkeypatch, options, mobile_args, capsys, fault, version=4)


@pytest.mark.parametrize("fault", (*PICKER_FAULTS, "r4_for_r5", "r5_for_r4", "both_pickers",
                                   "base_sidebar", "r4_sidebar", "foreign_sidebar"))
def test_subscription_picker_requires_exact_r2_to_r5_transition(
    monkeypatch, options, mobile_args, capsys, fault,
):
    _check_picker(monkeypatch, options, mobile_args, capsys, fault, version=5)


@pytest.mark.parametrize("fault", (*PICKER_FAULTS, "r5_for_r6", "r6_for_r5", "both_pickers",
                                   "base_sidebar", "r4_sidebar", "foreign_sidebar",
                                   "base_panel", "foreign_panel", "foreign_status"))
def test_subscription_picker_requires_exact_r2_to_r6_transition(
    monkeypatch, options, mobile_args, capsys, fault,
):
    _check_picker(monkeypatch, options, mobile_args, capsys, fault, version=6)


A31_FAULTS = (*PICKER_FAULTS, "r6_for_a31", "a31_for_r6", "missing_sidecar",
              "wrong_sidecar", "linked_sidecar", "wrong_name", "invalid_bundle")


@pytest.mark.parametrize("fault", A31_FAULTS)
def test_a31_requires_exact_r2_transition(monkeypatch, options, mobile_args, capsys, fault):
    _check_a31_transition(monkeypatch, options, mobile_args, capsys, fault, deferred_hosts=False)


@pytest.mark.parametrize("fault", (*A31_FAULTS, "old_archive", "old_sidecar", "old_applier", "mixed_a31"))
def test_a31_deferred_hosts_requires_exact_r2_transition(monkeypatch, options, mobile_args, capsys, fault):
    _check_a31_transition(monkeypatch, options, mobile_args, capsys, fault, deferred_hosts=True)


def test_a31_deferred_hosts_cannot_use_previous_mode(monkeypatch, mobile_args):
    from docs.helpers import release_native_audit as native

    mobile_args[mobile_args.index("--mobile-group")] = "--a31-subscription"
    mobile_args[mobile_args.index("--baseline-sha256") + 1] = native.MOBILE_REHEARSAL
    mobile_args[mobile_args.index("--sha256") + 1] = check.A31_DEFERRED_HOSTS_SHA256
    monkeypatch.setattr(sys, "argv", ["readiness", *mobile_args])
    with pytest.raises(SystemExit) as exc:
        check.main()
    assert exc.value.code == 2


def _check_a31_transition(monkeypatch, options, mobile_args, capsys, fault, *, deferred_hosts):
    from docs.helpers import release_native_audit as native

    mode = "--a31-deferred-hosts" if deferred_hosts else "--a31-subscription"
    archive_pin = "A31_DEFERRED_HOSTS_SHA256" if deferred_hosts else "A31_ARCHIVE_SHA256"
    sidecar_pin = "A31_DEFERRED_HOSTS_SIDECAR_SHA256" if deferred_hosts else "A31_SIDECAR_SHA256"
    mobile_args[mobile_args.index("--mobile-group")] = mode
    if fault != "wrong_base":
        monkeypatch.setattr(native, "MOBILE_REHEARSAL", options["--baseline-sha256"])
    if fault != "wrong_candidate":
        monkeypatch.setattr(check, archive_pin, options["--sha256"])
    if fault == "old_archive":
        mobile_args[mobile_args.index("--sha256") + 1] = check.A31_ARCHIVE_SHA256
    elif fault == "mixed_a31":
        mobile_args.append("--a31-subscription")
    elif fault == "r6_for_a31":
        mobile_args[mobile_args.index("--sha256") + 1] = check.SUBSCRIPTION_PICKER_R6_SHA256
    elif fault == "a31_for_r6":
        mobile_args[mobile_args.index(mode)] = "--subscription-picker-r6"
    elif fault == "non_strict":
        mobile_args.remove("--strict-window")
    elif fault == "mixed_modes":
        mobile_args.append("--subscription-picker-r6")
    monkeypatch.setattr(sys, "argv", ["readiness", *mobile_args])
    if fault in ("wrong_base", "wrong_candidate", "non_strict", "mixed_modes", "r6_for_a31", "a31_for_r6",
                 "old_archive", "mixed_a31"):
        with pytest.raises(SystemExit) as exc:
            check.main()
        assert exc.value.code == 2
        return

    archive = Path(options["--archive"])
    sidecar = archive.with_name(archive.name + ".sha256")
    content = f"{options['--sha256']}  {archive.name}\n".encode()
    if fault == "old_sidecar":
        monkeypatch.setattr(check, "A31_SIDECAR_SHA256", hashlib.sha256(content).hexdigest())
    else:
        monkeypatch.setattr(check, sidecar_pin, hashlib.sha256(content).hexdigest())
    if fault != "wrong_name":
        monkeypatch.setattr(check, "A31_ARCHIVE_NAME", archive.name)
    if fault == "linked_sidecar":
        target = sidecar.with_suffix(".copy")
        target.write_bytes(content)
        sidecar.symlink_to(target)
    elif fault != "missing_sidecar":
        sidecar.write_bytes(content if fault != "wrong_sidecar" else b"wrong")
    if fault in ("missing_sidecar", "wrong_sidecar", "linked_sidecar", "wrong_name", "old_sidecar"):
        assert check.main() == 2
        return

    package = check.files.PACKAGE
    assert len(check.A31_CHANGES) == 71
    before = {package / f"part-{i}": "old" for i in range(565)}
    before.update(dict.fromkeys(check.A31_CHANGES, "old"))
    after = {**before, **dict.fromkeys(check.A31_CHANGES, "new")}
    if deferred_hosts:
        after[check.A31_APPLIER] = check.A31_DEFERRED_HOSTS_APPLIER_SHA256
    if fault == "old_applier":
        after[check.A31_APPLIER] = "e4fa31c94202e5dbd759e549324a3fd8dbddc19a9ea830ad8f1dda5939ea5b35"
    elif fault == "wrong_path":
        after[check.PANEL] = "old"
        after[package / "part-0"] = "new"
    elif fault == "extra_change":
        after[package / "part-0"] = "new"
    elif fault == "status_only":
        after = {**before, check.STATUS: "new"}
    elif fault == "wrong_layout":
        del before[check.PANEL], after[check.PANEL]
    elif fault == "renamed":
        after[package / "renamed.py"] = after.pop(check.PANEL)
    monkeypatch.setattr(check.files, "manifest", lambda tree: before if tree.parent.name == "baseline" else after)
    if fault in ("wrong_path", "status_only", "extra_change", "wrong_layout", "renamed", "old_applier"):
        assert check.main() == 2
        return
    evidence = _assert_picker_result(monkeypatch, capsys, fault, changed=71)
    assert evidence["archives"] == {
        "baseline_sha256": options["--baseline-sha256"],
        "upgrade_sha256": options["--sha256"],
        "sidecar_sha256": getattr(check, sidecar_pin),
    }


def _check_picker(monkeypatch, options, mobile_args, capsys, fault, *, version):
    from docs.helpers import release_native_audit as native

    mode = "--subscription-picker" if version == 4 else f"--subscription-picker-r{version}"
    mobile_args[mobile_args.index("--mobile-group")] = mode
    if fault != "wrong_base":
        monkeypatch.setattr(native, "MOBILE_REHEARSAL", options["--baseline-sha256"])
    if fault != "wrong_candidate":
        pin = (
            "SUBSCRIPTION_PICKER_SHA256" if version == 4
            else f"SUBSCRIPTION_PICKER_R{version}_SHA256"
        )
        monkeypatch.setattr(check, pin, options["--sha256"])
    if fault == "r4_for_r5":
        mobile_args[mobile_args.index("--sha256") + 1] = check.SUBSCRIPTION_PICKER_SHA256
    elif fault == "r5_for_r4":
        mobile_args[mobile_args.index(mode)] = "--subscription-picker"
    elif fault == "r5_for_r6":
        mobile_args[mobile_args.index("--sha256") + 1] = check.SUBSCRIPTION_PICKER_R5_SHA256
    elif fault == "r6_for_r5":
        mobile_args[mobile_args.index(mode)] = "--subscription-picker-r5"
    elif fault == "both_pickers":
        mobile_args.append("--subscription-picker")
    if fault == "non_strict":
        mobile_args.remove("--strict-window")
    if fault == "mixed_modes":
        mobile_args.append("--mobile-status")
    monkeypatch.setattr(sys, "argv", ["readiness", *mobile_args])
    if fault in ("wrong_base", "wrong_candidate", "non_strict", "mixed_modes",
                 "r4_for_r5", "r5_for_r4", "r5_for_r6", "r6_for_r5", "both_pickers"):
        with pytest.raises(SystemExit) as exc:
            check.main()
        assert exc.value.code == 2
        return

    package = check.files.PACKAGE
    paths = [package / name for name in (
        "gui/listing.py",
        "gui/pages.py",
        "watch/status.py",
        "_desktop/vpn_ui/xgw/backend.py",
        "_desktop/vpn_ui/xgw/catalog.py",
        "_desktop/vpn_ui/xgw/overview.py",
        "_desktop/vpn_ui/xgw/sidebar.py",
    )]
    other = package / "watch/panel.py"
    before = {package / f"part-{i}": "old" for i in range(628)}
    before.update(dict.fromkeys([*paths, other], "old"))
    after = {**before, **dict.fromkeys(paths, "new")}
    if version >= 5:
        before[paths[-1]], after[paths[-1]] = check.R5_SIDEBARS
    if version == 6:
        before[other], after[other] = check.R6_PANELS
        before[package / "watch/status.py"], after[package / "watch/status.py"] = check.R6_STATUS
        if fault == "base_panel":
            before[other] = "a" * 64
        elif fault == "foreign_panel":
            after[other] = "b" * 64
        elif fault == "foreign_status":
            after[package / "watch/status.py"] = "c" * 64
    if fault == "base_sidebar":
        before[paths[-1]] = "a" * 64
    elif fault == "r4_sidebar":
        after[paths[-1]] = "9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16"
    elif fault == "foreign_sidebar":
        after[paths[-1]] = "b" * 64
    extra = package / "part-0" if version == 6 else other
    if fault == "wrong_path":
        after[paths[-1]] = before[paths[-1]]
        after[extra] = "new"
    elif fault == "extra_change":
        after[extra] = "new"
    elif fault == "status_only":
        after = {**before, package / "watch/status.py": "new"}
    elif fault == "wrong_layout":
        del before[other], after[other]
    elif fault == "renamed":
        after[package / "renamed.py"] = after.pop(other)

    def manifest(tree):
        return before if tree.parent.name == "baseline" else after

    monkeypatch.setattr(check.files, "manifest", manifest)
    if fault in ("wrong_path", "status_only", "extra_change", "wrong_layout", "renamed",
                 "base_sidebar", "r4_sidebar", "foreign_sidebar",
                 "base_panel", "foreign_panel", "foreign_status"):
        assert check.main() == 2
        err = capsys.readouterr().err
        assert "READINESS=ERROR" in err
        if fault in ("base_sidebar", "r4_sidebar", "foreign_sidebar"):
            assert "unexpected subscription sidebar" in err
        if fault in ("base_panel", "foreign_panel"):
            assert "unexpected subscription panel" in err
        if fault == "foreign_status":
            assert "unexpected subscription status" in err
        return

    _assert_picker_result(monkeypatch, capsys, fault, changed=8 if version == 6 else 7)


def _assert_picker_result(monkeypatch, capsys, fault, *, changed):
    result = {
        "installed": {"state": "BASELINE", "code_only": False, "expected": 636, "changed": changed,
                      "matched_baseline": 636, "matched_candidate": 636 - changed,
                      "missing": 0, "extra": 0, "drift": 0},
        "registered_units": {"expected": 10, "matched": 10},
        "release_bundle": {"source": "VALID", "target": "MATCH"},
        "blocked_by": [],
        "window_check": {"state": "CHECKS_PASSED", "missing_checks": [],
                         "reload_pending_only": False},
    }
    if fault == "incomplete_install":
        result["installed"]["matched_baseline"] = 635
    elif fault == "mixed_install":
        result["installed"]["state"] = "MIXED"
    elif fault == "code_only":
        result["installed"]["code_only"] = True
    elif fault == "incorrect_overlap":
        result["installed"]["matched_candidate"] = 637 - changed
    elif fault == "wrong_delta":
        result["installed"]["changed"] = 1
    elif fault == "wrong_units":
        result["registered_units"]["matched"] = 9
    elif fault == "bundle":
        result["release_bundle"]["target"] = "ABSENT"
    elif fault == "invalid_bundle":
        result["release_bundle"]["source"] = "INVALID"
    elif fault == "prior_block":
        result["blocked_by"].append("XGW_MEMBERS_UNAVAILABLE")
        result["window_check"]["state"] = "BLOCKED"

    monkeypatch.setattr(check, "session_data_dirs", lambda: ())
    monkeypatch.setattr(check, "assess", lambda *_a, **_kw: result)
    assert check.main() == (0 if fault == "none" else 3)
    evidence = json.loads(capsys.readouterr().out)
    assert evidence["window_check"]["state"] == ("CHECKS_PASSED" if fault == "none" else "BLOCKED")
    assert evidence["window_check"]["reload_pending_only"] is False
    if fault == "prior_block":
        assert evidence["blocked_by"] == ["XGW_MEMBERS_UNAVAILABLE"]
    else:
        assert bool(evidence["blocked_by"]) == (fault != "none")
    return evidence
