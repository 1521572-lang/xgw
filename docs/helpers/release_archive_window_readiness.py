"""Compare an accepted release archive, installed files, and the latest gateway snapshot."""

import argparse
import json
import os
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from xgw.install import UNIT_FILES

from . import install_code_readiness as files
from . import install_code_runtime as runtime
from .release_archive_gui import prepare_archive


def assess(baseline: Path, source: Path, root: Path) -> dict:
    installed = files.readiness(baseline, source, root)
    units = files.registered_units(source, root, list(UNIT_FILES), baseline=baseline)
    bundle = files.release_bundle_status(source, root)
    try:
        snapshot = runtime.gui_snapshot(root, include_rotation=True)
    except runtime.StateError:
        snapshot = {"ready": False, "reasons": ["XGW_SNAPSHOT_UNREADABLE"]}
    reasons = []
    if installed["state"] != "BASELINE":
        reasons.append("BASELINE_FILES_NOT_MATCHED")
    if bundle["source"] != "VALID" or bundle["target"] not in ("ABSENT", "MATCH"):
        reasons.append("RELEASE_BUNDLE_BLOCKED")
    if units["missing"] or units["differences"]["installed_unreadable"]:
        reasons.append("REGISTERED_UNITS_INCOMPLETE")
    reasons.extend(snapshot["reasons"])
    return {
        "installed": installed,
        "registered_units": units,
        "release_bundle": bundle,
        "snapshot": snapshot,
        "blocked_by": reasons,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="digest from the accepted report")
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for this read-only check")
    if not re.fullmatch(r"[a-f0-9]{64}", args.sha256):
        parser.error("Use the full SHA-256 from the accepted report")
    try:
        with TemporaryDirectory(prefix="xgw-release-window-") as work:
            dest = Path(work)
            with redirect_stdout(sys.stderr):
                prepare_archive(args.archive, args.sha256, dest)
            result = assess(args.baseline, dest / "xgw", args.root)
    except (OSError, ValueError) as error:
        print(f"READINESS=ERROR {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
