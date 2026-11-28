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
