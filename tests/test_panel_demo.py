import json
from threading import Event, current_thread

import panel_demo


def test_demo_status_worker_stops_and_restarts(tmp_path, monkeypatch):
    panel = panel_demo.build(tmp_path, 0, "work")
    initial = json.loads(panel.paths.status_file.read_bytes())
    assert initial["state"] == "DEGRADED"
    assert panel._refresh_thread is None

    updated = Event()
    refresh = panel.refresh_status

    def observe_refresh():
        refresh()
        if current_thread() is panel._refresh_thread:
            updated.set()

    monkeypatch.setattr(panel, "refresh_status", observe_refresh)
    worker = None
    for _ in range(2):
        updated.clear()
        panel.start()
        try:
            current = panel._refresh_thread
            assert current is not None and current is not worker
            assert updated.wait(10)
        finally:
            panel.stop()
        assert not current.is_alive()
        assert panel._refresh_thread is None
        worker = current
