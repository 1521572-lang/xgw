"""Рабочее окно из checkout: python3 vpn_ui/main_xgw.py [--theme light]."""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
from pathlib import Path


def _instance_stamp(native_titlebar: bool) -> str:
    """Include the packaged assets cached by a running Proton window."""
    from xgw.gui.app import code_stamp
    from xgw.gui.bundle import MANIFEST

    root = Path(__file__).resolve().parent
    paths = {path.relative_to(root) for path in root.rglob("*.py")}
    for name in MANIFEST.read_text(encoding="utf-8").splitlines():
        path = Path(name)
        if (path.parts[:1] == ("assets",) and ".." not in path.parts
                and path.suffix in {".svg", ".png", ".json"}):
            paths.add(path)

    digest = hashlib.sha256(code_stamp().encode())
    if native_titlebar:
        digest.update(b"native-titlebar")
    for path in sorted(paths):
        try:
            data = (root / path).read_bytes()
        except FileNotFoundError:
            if path.suffix == ".py":
                raise
            # Optional assets can be absent, for example when the UI uses a fallback flag.
            continue
        digest.update(os.fsencode(path.as_posix()) + b"\0")
        digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest()[:16]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Новое окно XGW с настоящим API панели")
    parser.add_argument("--theme", choices=("light", "dark", "system"))
    parser.add_argument("--native-titlebar", action="store_true")
    args = parser.parse_args(argv)
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        parser.error("окно запускается от пользователя графической сессии, не от root")
    # Существующие функциональные страницы XGW и ApiClient написаны на PyQt6.
    # Смешивать PySide6 и PyQt6 в одном QApplication нельзя.
    os.environ["XGW_UI_QT"] = "PyQt6"
    from vpn_ui.qt import QtCore, QtGui, QtWidgets
    from vpn_ui.views.main_window import prepare_application
    from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge
    from vpn_ui.xgw.window import XgwWindow
    from xgw import trayapp
    from xgw.gui import login, model
    from xgw.gui.app import SingleInstance, _watch_exit, server_name

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([sys.argv[0]])
    app.setApplicationName("XGW")
    app.setApplicationDisplayName("XGW")
    app.setDesktopFileName("xgw-panel")
    app.setWindowIcon(trayapp.icon(QtGui, QtCore, "ok"))
    prepare_application(app)
    single = SingleInstance(server_name(), _instance_stamp(args.native_titlebar))
    if single.notify_desktop():
        return 0
    session_path = model.session_file()
    api = GuardedApiClient(model.load_session(session_path))
    flow = login.LoginFlow(api.exchange)
    bridge = XgwBridge(api)
    preferences = QtCore.QSettings("XGW", "Desktop")
    saved = preferences.value("appearance/theme")
    initial = args.theme or (saved if saved in ("light", "dark", "system") else "dark")
    window = XgwWindow(bridge, flow, session_path, use_custom_titlebar=not args.native_titlebar,
                       theme_name=initial)
    bridge.settings_changed.connect(lambda settings: preferences.setValue(
        "appearance/theme", settings.theme))
    result = single.claim(window.bring_to_front, window.close)
    if result is not None:
        window.close()
        return result
    _watch_exit(window, app)
    window.show()
    api.start()
    return int(app.exec())


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    if (root / "src" / "xgw").is_dir():
        sys.path[:0] = [str(root / "src"), str(root)]
    elif not __package__:
        sys.path.insert(0, str(root))
    raise SystemExit(main())
