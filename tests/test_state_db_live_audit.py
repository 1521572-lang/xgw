"""Portable SQLite backups from an open source, with bounded output."""

import io
import sqlite3
from contextlib import closing

import pytest

from docs.helpers import state_db_live_audit as audit
from xgw.store import Store


@pytest.mark.parametrize(("journal", "page_size"), [("delete", 4096), ("wal", 8192)])
def test_backup_keeps_committed_data_and_has_no_journal_sidecars(
    tmp_path, capsys, journal, page_size,
):
    source = tmp_path / "source.db"
    with closing(sqlite3.connect(source)) as conn:
        conn.execute(f"PRAGMA page_size={page_size}")
        conn.execute("VACUUM")

    with closing(Store(source)) as writer:
        assert writer.conn.execute(f"PRAGMA journal_mode={journal}").fetchone()[0] == journal
        if journal == "wal":
            writer.conn.execute("PRAGMA wal_autocheckpoint=0")
        writer.set_meta("snapshot_fixture", "committed")
        if journal == "wal":
            assert source.with_name("source.db-wal").stat().st_size > 32

        buffer = io.BytesIO()
        audit.export_snapshot(source, buffer, report_journal=True)
        assert capsys.readouterr().err == f"SOURCE_JOURNAL_MODE={journal}\n"
        assert writer.conn.execute("PRAGMA journal_mode").fetchone()[0] == journal
        writer.set_meta("snapshot_fixture", "after_snapshot")
        assert writer.get_meta("snapshot_fixture") == "after_snapshot"

    dest = tmp_path / "restore"
    dest.mkdir()
    restored = dest / "snapshot.db"
    restored.write_bytes(buffer.getvalue())
    with closing(Store(restored, read_only=True)) as store:
        assert store.conn.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
        assert store.conn.execute("PRAGMA page_size").fetchone()[0] == page_size
        assert store.get_meta("snapshot_fixture") == "committed"
    audit.inspect_snapshot(restored)
    assert list(dest.iterdir()) == [restored]


@pytest.mark.parametrize(("limit", "reason"), [
    ("MAX_SNAPSHOT_BYTES", "SNAPSHOT_SIZE_LIMIT"),
    ("SNAPSHOT_TIMEOUT_SECONDS", "SNAPSHOT_TIMEOUT"),
])
def test_aborted_backup_emits_no_partial_database(tmp_path, monkeypatch, limit, reason):
    source = tmp_path / "source.db"
    with closing(Store(source)) as writer:
        writer.set_meta("snapshot_fixture", "committed")
        monkeypatch.setattr(audit, limit, 0)
        buffer = io.BytesIO()
        with pytest.raises(audit.AuditError, match=reason):
            audit.export_snapshot(source, buffer)
        assert buffer.getvalue() == b""
        assert writer.get_meta("snapshot_fixture") == "committed"
