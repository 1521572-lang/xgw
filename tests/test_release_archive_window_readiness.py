import json
import time
from pathlib import Path

import pytest
from test_zapret2_bundle import make_bundle

from docs.helpers import install_code_readiness as files
from docs.helpers import release_archive_window_readiness as check
from xgw import zapret2_bundle
from xgw.install import UNIT_FILES


@pytest.mark.parametrize(("state", "changes", "blocked_by"), [
    ("HEALTHY", False, []),
    ("DEGRADED", False, ["XGW_GATEWAY_NOT_HEALTHY"]),
    ("MISSING", True, ["BASELINE_FILES_NOT_MATCHED", "RELEASE_BUNDLE_BLOCKED",
                       "REGISTERED_UNITS_INCOMPLETE", "XGW_SNAPSHOT_UNREADABLE"]),
])
def test_release_window_observations_are_read_only(tmp_path, state, changes, blocked_by):
    baseline, candidate, root = (tmp_path / name for name in ("baseline", "candidate", "root"))
    example = "config.example.toml"
    payload = {"src/xgw/daemon.py": "old code", "vpn_ui/qt.py": "old GUI", example: "example"}
    payload.update({f"packaging/{name}": name for name in UNIT_FILES})

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    for name, content in payload.items():
        write(baseline / name, content)
        replacement = "new code" if name == "src/xgw/daemon.py" else content
        write(candidate / name, replacement)
        path = Path(name)
        if name == example:
            write(root / files.EXAMPLE, content)
        else:
            for source, dest in files.LAYOUT:
                if path.is_relative_to(source):
                    write(root / dest / path.relative_to(source), content)
                    break
    for name in UNIT_FILES:
        write(root / files.SYSTEMD / name, name)
    make_bundle(candidate / zapret2_bundle.RELATIVE)
    if state != "MISSING":
        write(root / "run/xgw/status.json", json.dumps({
            "updated": time.time() - 1, "state": state, "daemon": True, "pending_restart": False,
            "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
            "members": [{"alive": True, "name": "private-server"}],
        }))
    if changes:
        write(root / files.PACKAGE / "daemon.py", "local drift")
        (root / files.SYSTEMD / UNIT_FILES[0]).unlink()
        write(root / "opt/xgw" / zapret2_bundle.RELATIVE / "unexpected", "conflict")
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}

    result = check.assess(baseline, candidate, root)

    assert result["blocked_by"] == blocked_by
    assert result["release_bundle"]["target"] == ("BLOCKED" if changes else "ABSENT")
    assert "private-server" not in json.dumps(result)
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == before
