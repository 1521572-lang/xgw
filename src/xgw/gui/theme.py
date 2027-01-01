"""Темы окна XGW (тёмная и светлая): палитра Qt и одна таблица стилей (QSS) по токенам цвета.

Вид следует Proton VPN для Windows: глубокий графитовый фон в тёмной теме (#16141C),
чистый светлый фон (#FFFFFF / #F5F4F2) в светлой, фирменный пурпурный акцент #6D4AFF,
спокойные карточки и чёткие сигнальные цвета. Состояние окно всегда пишет и словом,
и значком — цвет только подсказка.
"""

from __future__ import annotations

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import QColor, QGuiApplication, QPalette
from PyQt6.QtWidgets import QApplication

THEMES = ("dark", "light", "system")
THEME_NAMES = {"dark": "Тёмная", "light": "Светлая", "system": "Системная"}
DESKTOP_THEME = "appearance/theme"

DARK = {
    "bg": "#16141c", "panel": "#1d1b26", "surface": "#292733", "surface2": "#343140",
    "border": "#3f3b4c", "text": "#ffffff", "muted": "#b3b0bf", "accent": "#6d4aff",
    "accent_hover": "#7c5cff", "accent_active": "#8a6eff",
    "accent_text": "#ffffff", "ok": "#4bb99d", "warn": "#ffad33", "bad": "#f7607b",
    "off": "#7b778a", "busy": "#9880ff", "focus": "#6d4aff", "nav": "#1b1924",
    "selected": "#352b59",
}
LIGHT = {
    "bg": "#ffffff", "panel": "#f5f4f2", "surface": "#ffffff", "surface2": "#f1f0ee",
    "border": "#e5e4e1", "text": "#0c0c14", "muted": "#615f6c", "accent": "#6d4aff",
    "accent_hover": "#6243e6", "accent_active": "#573bcc",
    "accent_text": "#ffffff", "ok": "#1ea885", "warn": "#c77700", "bad": "#b71432",
    "off": "#9c99aa", "busy": "#6d4aff", "focus": "#6d4aff", "nav": "#f5f4f2",
    "selected": "#ebe6ff",
}
TONES = ("ok", "warn", "bad", "off", "busy")
NL = chr(10)


def mix(one: str, two: str, share: float) -> str:
    """Цвет между one и two: share — доля one (0…1)."""
    a = [int(one[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(two[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02x}"
                         for x, y in zip(a, b, strict=True))


def desktop_choice(settings: QSettings, default: str) -> str:
    """Общий выбор для обоих окон XGW. Повреждённую настройку пропускаем."""
    saved = settings.value(DESKTOP_THEME)
    return saved if saved in THEMES else default


def system_theme() -> str:
    """В Qt до 6.5 берём исходную палитру рабочего стола до применения темы XGW."""
    hints = QGuiApplication.styleHints()
    if hasattr(hints, "colorScheme") and hints.colorScheme() != Qt.ColorScheme.Unknown:
        dark = hints.colorScheme() == Qt.ColorScheme.Dark
    else:
        dark = QGuiApplication.palette().window().color().lightness() < 128
    return "dark" if dark else "light"


def tokens(app: QApplication, choice: str) -> dict[str, str]:
    """Токены темы: `dark` даёт тёмную палитру Proton Windows, иначе светлую."""
    return DARK if choice == "dark" else LIGHT


def current(app: QApplication | None = None) -> dict[str, str]:
    """Токены темы, применённой последней, — для виджетов, которые рисуют сами."""
    app = app or QApplication.instance()
    found = app.property("xgw_colors") if app is not None else None
    return dict(found) if isinstance(found, dict) else dict(LIGHT)


def palette(colors: dict[str, str]) -> QPalette:
    result = QPalette()
    role = QPalette.ColorRole
    for name, key in (
        (role.Window, "bg"), (role.WindowText, "text"), (role.Base, "surface"),
        (role.AlternateBase, "surface2"), (role.Text, "text"), (role.Button, "surface2"),
        (role.ButtonText, "text"), (role.Highlight, "accent"),
        (role.HighlightedText, "accent_text"), (role.ToolTipBase, "surface"),
        (role.ToolTipText, "text"), (role.PlaceholderText, "muted"), (role.Link, "accent"),
    ):
        result.setColor(name, QColor(colors[key]))
    disabled = QPalette.ColorGroup.Disabled
    for name in (role.WindowText, role.Text, role.ButtonText):
        result.setColor(disabled, name, QColor(colors["muted"]))
    return result


def _tones(c: dict[str, str]) -> str:
    rules = []
    for tone in TONES:
        color = c[tone]
        top = mix(color, c["panel"], 0.16)
        rules += [
            f'QLabel[tone="{tone}"] {{ color: {color}; }}',
            f'QFrame#conn[tone="{tone}"] {{ background: qlineargradient(x1:0, y1:0, x2:0, '
            f'y2:1, stop:0 {top}, stop:0.42 {c["panel"]}, stop:1 {c["panel"]}); }}',
            f'QFrame#alert[tone="{tone}"] {{ border-left: 4px solid {color}; '
            f'background: {mix(color, c["surface"], 0.08)}; }}',
            f'QLabel#dot[tone="{tone}"] {{ background: {color}; }}',
            f'QLabel#pill[tone="{tone}"] {{ color: {color}; '
            f'background: {mix(color, c["surface"], 0.14)}; }}',
        ]
    return NL.join(rules)


def stylesheet(c: dict[str, str]) -> str:
    """Таблица стилей WinUI 3 / Proton Windows. Шрифты — в pt для системного DPI."""
    accent_hover = c.get("accent_hover", c["accent"])
    accent_active = c.get("accent_active", c["accent"])
    hover_surface = mix(c["surface2"], c["text"], 0.92)
    return f"""
QMainWindow, QWidget#page, QScrollArea {{ background: {c['bg']}; }}
QScrollArea > QWidget > QWidget {{ background: {c['bg']}; }}
QWidget {{ color: {c['text']}; }}
QWidget#rail {{ background: {c['nav']}; border-right: 1px solid {c['border']}; }}
QLabel#brand {{ color: {c['accent']}; font-size: 18pt; font-weight: 700; }}
QToolButton#navButton {{
    color: {c['muted']}; background: transparent; border: none; border-radius: 6px;
    padding: 8px 12px; font-size: 10.5pt; text-align: left;
}}
QToolButton#navButton:hover {{ background: {c['surface2']}; color: {c['text']}; }}
QToolButton#navButton:checked {{ background: {c['selected']}; color: {c['text']};
    font-weight: 600; }}
QToolButton#navButton:focus {{ border: 2px solid {c['focus']}; }}
QToolButton#navButton::menu-indicator {{ image: none; width: 0; }}
QFrame#conn {{ background: {c['panel']}; border-left: 1px solid {c['border']};
    border-right: 1px solid {c['border']}; }}
QFrame#quick {{ background: {c['panel']}; }}
QLabel#quickTitle {{ color: {c['muted']}; font-size: 7.5pt; font-weight: 700;
    qproperty-alignment: AlignCenter; }}
QToolButton#quickButton {{ color: {c['muted']}; background: transparent;
    border: 1px solid transparent; border-radius: 8px; padding: 10px 2px; font-size: 9pt; }}
QToolButton#quickButton:hover {{ background: {c['surface2']}; color: {c['text']};
    border-color: {c['border']}; }}
QToolButton#quickButton:focus {{ border: 2px solid {c['focus']}; }}
QFrame#card, QFrame#alert {{
    background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 8px;
}}
QFrame#alert {{ border-radius: 8px; }}
QFrame#metric {{
    background: {mix(c['surface2'], c['panel'], 0.7)};
    border: 1px solid {c['border']}; border-radius: 8px;
}}
QFrame#row {{ background: transparent; border: 1px solid transparent; border-radius: 6px; }}
QFrame#row:hover {{ background: {c['surface2']}; border-color: transparent; }}
QFrame#row[main="true"] {{ border: 1px solid {c['accent']}; background: {c['selected']}; }}
QLabel#shieldWord {{ font-size: 10pt; font-weight: 700; }}
QLabel#heroTitle {{ font-size: 22pt; font-weight: 700; }}
QLabel#pageTitle {{ font-size: 16pt; font-weight: 700; }}
QLabel#serverName {{ font-size: 12pt; font-weight: 600; }}
QLabel#rowName, QLabel#rowSpeed {{ font-size: 11.5pt; font-weight: 600; }}
QLabel#metricValue {{ font-size: 16pt; font-weight: 700; }}
QLabel#metricTitle, QLabel#section {{ color: {c['muted']}; font-size: 9pt; font-weight: 700; }}
QLabel#cardTitle {{ font-weight: 600; font-size: 11pt; }}
QLabel#small {{ color: {c['muted']}; font-size: 10pt; }}
QLabel#muted, QLabel[role="muted"] {{ color: {c['muted']}; }}
QLabel#badge {{
    background: {c['surface2']}; border: 1px solid {c['border']}; border-radius: 18px;
    color: {c['text']}; font-weight: 700; font-size: 9.5pt;
}}
QLabel#dot {{ border-radius: 5px; min-width: 10px; max-width: 10px; min-height: 10px;
    max-height: 10px; }}
QLabel#pill {{ border-radius: 9px; padding: 2px 9px; font-size: 9pt; font-weight: 700; }}
QLabel#chip {{
    border: 1px solid {c['border']}; border-radius: 13px; padding: 3px 12px;
    background: {c['surface']}; font-weight: 600;
}}
{_tones(c)}
QPushButton {{
    background: {c['surface2']}; color: {c['text']}; border: 1px solid {c['border']};
    border-radius: 6px; padding: 7px 16px;
}}
QPushButton:hover {{ background: {hover_surface}; border-color: {c['accent']}; }}
QPushButton:pressed {{ background: {c['selected']}; }}
QPushButton:focus {{ border: 2px solid {c['focus']}; }}
QPushButton:disabled {{
    background: {c['panel']}; color: {c['muted']}; border-color: {c['border']};
}}
QPushButton#primary, QPushButton#connect[tone="off"] {{
    background: {c['accent']}; color: {c['accent_text']}; border: 1px solid {c['accent']};
    font-weight: 700;
}}
QPushButton#primary:hover, QPushButton#connect[tone="off"]:hover {{
    background: {accent_hover}; border-color: {accent_hover};
}}
QPushButton#primary:pressed, QPushButton#connect[tone="off"]:pressed {{
    background: {accent_active}; border-color: {accent_active};
}}
QPushButton#connect {{
    font-size: 12pt; font-weight: 700; padding: 12px 22px; border-radius: 6px;
    min-height: 24px;
}}
QPushButton#connect[tone="on"] {{
    background: transparent; color: {c['text']}; border: 2px solid {c['border']};
}}
QPushButton#connect[tone="on"]:hover {{ border-color: {c['bad']}; color: {c['bad']}; }}
QPushButton#connect:disabled, QPushButton#connect[tone="off"]:disabled,
QPushButton#connect[tone="on"]:disabled {{
    background: transparent; color: {c['muted']}; border: 2px dashed {c['border']}; }}
QPushButton#connect:focus {{ border: 3px solid {c['focus']}; }}
QPushButton#seg {{ border-radius: 6px; padding: 6px 14px; background: transparent; }}
QPushButton#seg:checked {{ background: {c['selected']}; border-color: {c['accent']};
    font-weight: 600; }}
QToolButton#iconButton {{ background: transparent; border: 1px solid transparent;
    border-radius: 6px; padding: 4px; }}
QToolButton#iconButton:hover {{ border-color: {c['border']}; background: {c['surface2']}; }}
QToolButton#iconButton:disabled {{ background: {c['surface2']}; }}
QToolButton#iconButton::menu-indicator {{ image: none; width: 0; }}
QLineEdit, QPlainTextEdit {{ background: {c['surface2']}; color: {c['text']};
    border: 1px solid {c['border']}; border-radius: 6px; padding: 6px 10px;
    selection-background-color: {c['accent']}; selection-color: {c['accent_text']}; }}
QLineEdit:focus, QPlainTextEdit:focus {{ border: 2px solid {c['focus']}; }}
QComboBox {{
    background: {c['surface2']}; color: {c['text']};
    border: 1px solid {c['border']}; border-radius: 6px; padding: 5px 10px; min-height: 20px;
}}
QComboBox:hover {{ background: {hover_surface}; border-color: {c['accent']}; }}
QComboBox:focus {{ border: 2px solid {c['focus']}; }}
QComboBox:disabled {{ color: {c['muted']}; background: {c['panel']}; }}
QComboBox QAbstractItemView {{
    background: {c['surface']}; color: {c['text']}; border: 1px solid {c['border']};
    selection-background-color: {c['selected']}; selection-color: {c['text']}; padding: 4px;
}}
QCheckBox {{ color: {c['text']}; spacing: 8px; background: transparent; }}
QCheckBox::indicator {{
    width: 16px; height: 16px; border-radius: 4px;
    border: 1px solid {c['muted']}; background: {c['surface2']};
}}
QCheckBox::indicator:hover {{ border-color: {c['accent']}; }}
QCheckBox::indicator:checked {{
    border-color: {c['accent']}; background: {c['accent']};
}}
QTreeWidget {{
    background: {c['surface']}; alternate-background-color: {c['panel']};
    color: {c['text']}; border: 1px solid {c['border']}; border-radius: 8px;
}}
QTreeWidget::item {{ padding: 6px 8px; border: none; }}
QTreeWidget::item:hover {{ background: {c['surface2']}; }}
QTreeWidget::item:selected {{ background: {c['selected']}; color: {c['text']}; }}
QHeaderView::section {{
    background: {c['panel']}; color: {c['muted']};
    border: none; border-bottom: 1px solid {c['border']};
    padding: 6px 8px; font-weight: 600;
}}
QGroupBox {{
    background: {c['surface']}; color: {c['text']};
    border: 1px solid {c['border']}; border-radius: 8px;
    margin-top: 12px; padding-top: 14px; font-weight: 600;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; }}
QTabWidget::pane {{
    border: 1px solid {c['border']}; border-radius: 8px; background: {c['surface']};
}}
QTabBar::tab {{
    background: transparent; color: {c['muted']};
    padding: 7px 14px; border-bottom: 2px solid transparent;
}}
QTabBar::tab:selected {{
    color: {c['text']}; border-bottom-color: {c['accent']}; font-weight: 600;
}}
QTabBar::tab:hover {{ background: {c['surface2']}; color: {c['text']}; }}
QProgressBar {{ background: {c['surface2']}; border: none; border-radius: 3px; }}
QProgressBar::chunk {{ background: {c['ok']}; border-radius: 3px; }}
QProgressBar[tone="warn"]::chunk {{ background: {c['warn']}; }}
QProgressBar[tone="bad"]::chunk {{ background: {c['bad']}; }}
QDialog, QMessageBox {{ background: {c['bg']}; color: {c['text']}; }}
QDialog QLabel, QMessageBox QLabel {{ color: {c['text']}; background: transparent; }}
QMenu {{ background: {c['surface']}; color: {c['text']}; border: 1px solid {c['border']};
    padding: 6px; border-radius: 8px; }}
QMenu::item {{ padding: 6px 18px; border-radius: 6px; }}
QMenu::item:selected {{ background: {c['selected']}; }}
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {c['border']}; border-radius: 3px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {c['muted']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; border: none; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QStatusBar {{ background: {c['bg']}; color: {c['muted']}; border-top: 1px solid {c['border']}; }}
QToolTip {{ background: {c['surface']}; color: {c['text']}; border: 1px solid {c['border']};
    border-radius: 8px; padding: 8px 12px; font-size: 10pt; }}
"""


def apply(app: QApplication, choice: str) -> dict[str, str]:
    """Применить тему ко всему приложению; вернуть её токены (для значков)."""
    colors = tokens(app, choice)
    app.setStyle("Fusion")  # одинаковые элементы в GNOME и KDE; цвета — из палитры
    app.setPalette(palette(colors))
    app.setProperty("xgw_colors", dict(colors))
    app.setStyleSheet(stylesheet(colors))
    return colors
