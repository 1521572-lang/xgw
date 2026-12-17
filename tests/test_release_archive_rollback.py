"""Check the real installer entry points used by the rollback rehearsal."""

import os
import subprocess
import sys
from pathlib import Path

from docs.helpers.release_archive_rollback import REPLACE
from xgw.install import UNIT_FILES
from xgw.paths import Paths

ROOT = Path(__file__).resolve().parents[1]


def test_rehearsal_compiles_staged_code_before_simulated_systemd(tmp_path):
    prefix = tmp_path / "prefix"
    prefix.mkdir()
    paths = Paths(root=prefix)
    paths.journal_file.parent.mkdir(parents=True)

    driver = subprocess.run(
        [sys.executable, "-B", "-P", "-c", REPLACE, str(ROOT), str(prefix)],
        cwd=tmp_path, env={"PATH": os.defpath, "LANG": "C.UTF-8",
                           "PYTHONPATH": str(ROOT / "src"), "XGW_ROOT": str(prefix)},
        capture_output=True, text=True, timeout=240, check=True,
    )

    output = driver.stdout.splitlines()
    assert output.index("CODE_COMPILE=PASS") < output.index("SYSTEMD_SEQUENCE=PASS (simulated)")
    assert any((paths.lib_dir / "xgw/__pycache__").glob("cli.*.pyc"))
    assert {file.name for file in paths.systemd_dir.iterdir()} == set(UNIT_FILES)
