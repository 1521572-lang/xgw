from pathlib import Path

from docs.helpers import install_code_readiness as check


def _write(root: Path, name: str | Path, body: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def test_readiness_distinguishes_complete_mixed_and_interrupted_prefixes(tmp_path):
    old, new, root = (tmp_path / name for name in ("old", "new", "installed"))
    fixtures = {
        "src/xgw/daemon.py": "first",
        "src/xgw/cli.py": "first",
        "vpn_ui/qt.py": "same",
        "packaging/xgw.service": "same",
        "config.example.toml": "same",
    }
    for key, value in fixtures.items():
        _write(old, key, value)
        _write(new, key, "second" if key.startswith("src/") else value)
    for src, dest in (
        ("src/xgw/daemon.py", check.PACKAGE / "daemon.py"),
        ("src/xgw/cli.py", check.PACKAGE / "cli.py"),
        ("vpn_ui/qt.py", check.PACKAGE / "_desktop/vpn_ui/qt.py"),
        ("packaging/xgw.service", Path("opt/xgw/packaging/xgw.service")),
        ("config.example.toml", check.EXAMPLE),
    ):
        _write(root, dest, fixtures[src])
    _write(root, check.PACKAGE / "__pycache__/cli.pyc", "ignored")
    assert check.readiness(old, new, root) == {
        "state": "BASELINE", "code_only": True, "expected": 5, "changed": 2,
        "missing": 0, "extra": 0, "drift": 0, "matched_baseline": 5, "matched_candidate": 3,
    }
    _write(root, check.PACKAGE / "cli.py", "second")
    assert check.readiness(old, new, root)["state"] == "MIXED"
    _write(root, check.PACKAGE / "daemon.py", "second")
    assert check.readiness(old, new, root)["state"] == "CANDIDATE"

    marker = check.PENDING[0]
    _write(root, marker, "{}")
    assert check.readiness(old, new, root)["state"] == "INTERRUPTED"
    (root / marker).unlink()
    _write(root, check.PACKAGE / "unknown.py", "custom")
    (root / check.EXAMPLE).unlink()
    (root / check.EXAMPLE).symlink_to(old / "config.example.toml")
    drift = check.readiness(old, new, root)
    assert (drift["state"], drift["drift"], drift["extra"]) == ("DRIFT", 1, 1)

    _write(new, "packaging/xgw.service", "changed")
    assert check.readiness(old, new, root)["code_only"] is False


def test_readiness_accepts_exact_layouts_with_added_and_removed_files(tmp_path):
    old, new, root = (tmp_path / name for name in ("old", "new", "installed"))
    common = {
        "src/xgw/daemon.py": "same",
        "vpn_ui/qt.py": "same",
        "packaging/xgw.service": "same",
        "config.example.toml": "same",
    }
    for tree in (old, new):
        for key, value in common.items():
            _write(tree, key, value)
    _write(old, "src/xgw/obsolete.py", "obsolete")
    _write(new, "src/xgw/reader.py", "new")
    _write(new, "packaging/xgw-core-recover@.service", "new")
    for key, value in common.items():
        installed = key
        for source, dest in check.LAYOUT:
            if Path(key).is_relative_to(source):
                installed = dest / Path(key).relative_to(source)
                break
        if key == "config.example.toml":
            installed = check.EXAMPLE
        _write(root, installed, value)

    obsolete = check.PACKAGE / "obsolete.py"
    _write(root, obsolete, "obsolete")
    exact_old = check.readiness(old, new, root)
    assert (exact_old["state"], exact_old["expected"], exact_old["missing"]) == ("BASELINE", 5, 0)
    assert exact_old["extra"] == 0 and not exact_old["code_only"]

    (root / obsolete).unlink()
    _write(root, check.PACKAGE / "reader.py", "new")
    assert check.readiness(old, new, root)["state"] == "DRIFT"
    _write(root, "opt/xgw/packaging/xgw-core-recover@.service", "new")
    exact_new = check.readiness(old, new, root)
    assert (exact_new["state"], exact_new["expected"], exact_new["missing"]) == ("CANDIDATE", 6, 0)
    assert exact_new["extra"] == 0 and not exact_new["code_only"]

    _write(root, obsolete, "obsolete")
    assert check.readiness(old, new, root)["state"] == "MIXED"
