"""Render the public phase table from a ThinkCentre queue JSON report."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

PHASE_NAME = re.compile(r"(?:[A-Z][A-Z0-9_]{0,63}|[0-9]{2}-[a-z0-9][a-z0-9-]{0,59})")


def render_table(phases: dict) -> str:
    rows = ["| Фаза | Код | Секунды | Поля служб |", "| --- | --- | --- | --- |"]
    for name, phase in phases.items():
        if not PHASE_NAME.fullmatch(name) or not isinstance(phase, dict):
            continue
        code = phase.get("rc")
        seconds = phase.get("seconds")
        match = phase.get("match")
        rc = str(code) if type(code) is int and -255 <= code <= 255 else "—"
        duration = "—"
        if type(seconds) in (int, float) and 0 <= seconds <= 86400:
            duration = f"{seconds:.3f}"
        fields = {True: "MATCH", False: "CHANGED"}[match] if type(match) is bool else "—"
        rows.append(f"| `{name}` | {rc} | {duration} | {fields} |")
    return "\n".join(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    data = json.loads(args.report.read_bytes())
    if not isinstance(data, dict) or type(data.get("schema")) is not int or data["schema"] != 1:
        parser.error("expected a schema 1 queue report")
    if not isinstance(data.get("phases"), dict):
        parser.error("expected a phase mapping")
    print(render_table(data["phases"]))


if __name__ == "__main__":
    main()
