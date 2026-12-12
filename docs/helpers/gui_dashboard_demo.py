"""Preview the real Qt window with local example data and no XGW session."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]


def preview_state() -> dict:
    """Build the offline preview with the same status card as the panel."""
    from xgw.config import Config
    from xgw.desync import schema
    from xgw.watch.zapret2_control import card

    now = time.time()
    data = json.loads((ROOT / "tests/fixtures/gui/state-work.json").read_text())
    data["subscriptions"][0]["quota"]["expire"] = int(now) + 30 * 86400
    codes = ("NL", "DE", "FI", "", "SE", "PL", "LV", "US", "TR", "KZ", "", "SG")
    for row, country in zip(data["servers"], codes, strict=False):
        row["endpoint_country"] = country
    data["pin"] = {"tag": data["servers"][0]["tag"], "until": None}
    data.update(now=now, updated=now)
    cfg = Config()
    cfg.zapret2.mode = cfg.zapret2.engine = "off"
    cfg.desync = schema.migrate(vars(cfg.zapret2))
    snapshot = {"updated": now, "daemon": True,
                "zapret2_policy_key": schema.fingerprint(cfg.desync)}
    data["zapret2"] = card(cfg, snapshot, data["capture"], True, now=now)
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", choices=("system", "dark", "light"), default="dark")
    parser.add_argument("--native-titlebar", action="store_true")
    parser.add_argument("--quota", action="store_true", help="Simulate an older panel without WAN")
    args = parser.parse_args()
    os.environ["XGW_UI_QT"] = "PyQt6"
    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
    from vpn_ui.qt import QtCore, QtWidgets
    from vpn_ui.views.main_window import prepare_application
    from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge
    from vpn_ui.xgw.window import XgwWindow
    from xgw.gui import client, login

    class PreviewClient(GuardedApiClient):
        def act(self, name, body=None, key=None):
            self.bridge.show_message("Предпросмотр. Команды отключены.")
            return False

        def fetch(self, kind, path, done):
            done({}, "")
            return True

    app = QtWidgets.QApplication([])
    prepare_application(app)
    api = PreviewClient(None)
    bridge = XgwBridge(api)
    bridge.link = client.LINK_OK
    flow = login.LoginFlow(api.exchange, command=lambda: "Вход в предпросмотре отключён")
    data = preview_state()

    with TemporaryDirectory(prefix="xgw-preview-") as work:
        window = XgwWindow(bridge, flow, Path(work) / "session", theme_name=args.theme,
                           use_custom_titlebar=not args.native_titlebar)
        window.setWindowTitle("XGW · Предпросмотр")
        window.titlebar.title.setText(window.windowTitle())
        window.tools.browser_button.setEnabled(False)
        index = rx = tx = 0

        def advance():
            nonlocal index, rx, tx
            now = time.time()
            data.update(now=now, updated=now)
            if not args.quota:
                index += 1
                rx += 120000 * (1 + (index % 7) ** 2)
                tx += 35000 * (1 + index % 5)
                data["wan_sample"] = {"device": "demo0", "ifindex": 2, "rx": rx,
                                      "tx": tx, "time_ns": index * 3_000_000_000}
            bridge.on_state(data)

        window.show()
        for _ in range(1 if args.quota else 21):
            advance()
        timer = QtCore.QTimer(window)
        timer.timeout.connect(advance)
        timer.start(3000)
        return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
