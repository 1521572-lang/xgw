"""Take a bounded SQLite backup or check its schema using the candidate Store."""

from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path
from typing import BinaryIO

LIVE_DB = Path("/var/lib/xgw/state.db")
MAX_SNAPSHOT_BYTES = 128 * 1024 * 1024
SNAPSHOT_TIMEOUT_SECONDS = 30.0
TABLES = ("meta", "nodes", "events", "scans", "scan_bodies", "usage")


class AuditError(ValueError):
    """A database check did not meet its acceptance criteria."""


def export_snapshot(source: Path, output: BinaryIO, *, report_journal: bool = False) -> None:
    deadline = time.monotonic() + SNAPSHOT_TIMEOUT_SECONDS
    with tempfile.TemporaryDirectory(prefix="xgw-db-snapshot-") as work:
        target = Path(work) / "snapshot.db"
        uri = f"{source.resolve().as_uri()}?mode=ro"
        with (
            closing(sqlite3.connect(uri, uri=True, timeout=2)) as db,
            closing(sqlite3.connect(target, timeout=2)) as snapshot,
        ):
            if report_journal:
                mode = db.execute("PRAGMA journal_mode").fetchone()[0]
                print(f"SOURCE_JOURNAL_MODE={mode}", file=sys.stderr)
            page_size = db.execute("PRAGMA page_size").fetchone()[0]

            def check_size(pages: int) -> None:
                if pages * page_size > MAX_SNAPSHOT_BYTES:
                    raise AuditError("SNAPSHOT_SIZE_LIMIT")

            def progress(_status: int, _remaining: int, total: int) -> None:
                if time.monotonic() >= deadline:
                    raise AuditError("SNAPSHOT_TIMEOUT")
                check_size(total)

            check_size(db.execute("PRAGMA page_count").fetchone()[0])
            db.backup(snapshot, pages=128, progress=progress, sleep=0.05)
            check_size(snapshot.execute("PRAGMA page_count").fetchone()[0])
            mode = snapshot.execute("PRAGMA journal_mode=DELETE").fetchone()[0]
            if mode != "delete":
                raise AuditError("SNAPSHOT_JOURNAL_MODE")
        if target.stat().st_size > MAX_SNAPSHOT_BYTES:
            raise AuditError("SNAPSHOT_SIZE_LIMIT")
        with target.open("rb") as stream:
            shutil.copyfileobj(stream, output)


def inspect_snapshot(path: Path) -> tuple[int, int]:
    from xgw.store import SCHEMA_VERSION, Store

    with closing(Store(path, read_only=True)) as store:
        db = store.conn
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version != SCHEMA_VERSION:
            raise AuditError(f"SCHEMA_VERSION_MISMATCH actual={version} expected={SCHEMA_VERSION}")
        if [row[0] for row in db.execute("PRAGMA quick_check")] != ["ok"]:
            raise AuditError("SQLITE_QUICK_CHECK_FAILED")
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
        if not set(TABLES) <= tables:
            raise AuditError("XGW_TABLE_MISSING")
        columns = {row[1] for row in db.execute("PRAGMA table_info(scan_bodies)")}
        if "purpose" not in columns or "by_purpose" not in store.scan_bodies_24h(0):
            raise AuditError("SCAN_PURPOSE_UNAVAILABLE")
        return version, len(TABLES)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    snapshot = commands.add_parser("snapshot")
    snapshot.add_argument("--report-journal", action="store_true",
                          help="record the read-only source journal mode on stderr")
    commands.add_parser("inspect").add_argument("path", type=Path)
    args = parser.parse_args()

    try:
        if args.action == "snapshot":
            export_snapshot(LIVE_DB, sys.stdout.buffer, report_journal=args.report_journal)
        else:
            version, tables = inspect_snapshot(args.path)
            print(f"SCHEMA=PASS VERSION={version} TABLES={tables} QUICK_CHECK=OK SCAN_PURPOSE=OK")
    except PermissionError:
        print("DB_ACCESS_DENIED", file=sys.stderr)
        return 2
    except AuditError as exc:
        print(exc, file=sys.stderr)
        return 2 if str(exc) == "SNAPSHOT_SIZE_LIMIT" else 1
    except (OSError, sqlite3.Error) as exc:
        # SQLite errors can include names from the database.
        print(f"DB_ERROR {getattr(exc, 'sqlite_errorname', type(exc).__name__)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
