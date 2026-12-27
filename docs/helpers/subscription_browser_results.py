"""Verify both archive sessions in a single offline browser guest."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from uuid import UUID

from .noble_browser_image import PLAYWRIGHT
from .release_subscription_ui import ARCHIVES

VERSIONS = {"firefox": "162.0", "chromium": "160.0.8195.19"}
MARKERS = (
    "BROWSER_CACHE=", "ARCHIVE=", "MANIFEST=", "BROWSER=", "SERVED_ASSETS=",
    "VIEWPORT=", "IMPORTS=", "SUBSCRIPTION_UI=",
)


def audit(directory: Path, engine: str, boot_id: UUID) -> None:
    def lines(name: str) -> list[str]:
        return (directory / name).read_text(encoding="utf-8").splitlines()

    if lines("boot-id") != [str(boot_id)]:
        raise ValueError("Guest boot ID changed")
    if lines("delta.log") != ["ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24"]:
        raise ValueError("Missing or unexpected archive comparison")
    outcomes = lines("rc.log")
    if len(outcomes) != 3 or outcomes[0] != "DELTA RC=0":
        raise ValueError("Expected delta and two session exits before cleanup")
    for (role, sha), outcome in zip(ARCHIVES.items(), outcomes[1:], strict=True):
        label = f"{role}-{engine}"
        if not re.fullmatch(rf"{label} RC=0 seconds=[0-9]+", outcome):
            raise ValueError(f"{label}: missing successful exit")
        observed = [line for line in lines(label + ".log") if line.startswith(MARKERS)]
        expected = [
            f"BROWSER_CACHE=PASS PLAYWRIGHT={PLAYWRIGHT} BOOT_ID={boot_id}",
            f"ARCHIVE=PASS SHA256={sha}",
            "MANIFEST=MATCH FILES=636",
            f"BROWSER={engine} VERSION={VERSIONS[engine]}",
            "SERVED_ASSETS=PASS FILES=8",
            "VIEWPORT=1280 RESULT=PASS",
            "SERVED_ASSETS=PASS FILES=8",
            "VIEWPORT=390 RESULT=PASS",
            "IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS",
            f"SUBSCRIPTION_UI=PASS ROLE={role} VIEW={engine}",
        ]
        if observed != expected:
            # Only report the stage, keeping identifiers and raw logs local.
            mismatch = next((i for i, pair in enumerate(zip(observed, expected, strict=False))
                             if pair[0] != pair[1]), min(len(observed), len(expected)))
            raise ValueError(f"{label}: unexpected marker sequence at position {mismatch + 1}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--engine", required=True, choices=VERSIONS)
    args = parser.parse_args()
    try:
        boot = UUID(Path("/proc/sys/kernel/random/boot_id").read_text(encoding="ascii").strip())
        audit(args.results, args.engine, boot)
    except (OSError, ValueError) as error:
        parser.exit(1, f"BROWSER_AUDIT=FAIL {error}\n")
    print(f"BROWSER_AUDIT=PASS ENGINE={args.engine} SESSIONS=2 VIEWPORTS=4")


if __name__ == "__main__":
    main()
