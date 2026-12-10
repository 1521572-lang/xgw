# План внедрения и приёмки · Единый стиль Proton VPN для Windows (`feat/proton-windows-ui-20261210`)

Документ описывает пошаговый перенос, тестирование и внедрение обновлённого интерфейса XGW (Qt-окно `vpn_ui/`, встроенные разделы `NavigationView` и веб-панель `src/xgw/ui/`) на целевой узел **ThinkCentre с Ubuntu 24.04 LTS (amd64)**.

---

## 0. Контекст и состав ветки

* **Ветка изменений:** `feat/proton-windows-ui-20261210`
* **Базовая ревизия:** `feat/audit-wave-s-20261206` (`74fbe100`)
* **Неизменяемые ветки:** `main` (`71ba93b1`) и `feat/audit-wave-s-20261206` (`74fbe100`) остаются нетронутыми до полной приёмки.
* **Системные зависимости Ubuntu 24.04 LTS:** `python3-pyqt6`, `python3-pyqt6.qtsvg` (для веб-панели дополнительных пакетов не требуется).
* **Совместимость поставки:** новые файлы внутри `src/` и `vpn_ui/` **не добавлялись** — манифесты `packaging/release-files.txt` и `src/xgw/gui/proton-files.txt` остаются полностью валидными.

### Изменённые файлы (10 шт.)

1. `src/xgw/gui/theme.py` — тёмная и светлая палитры Proton Windows (`DARK`, `LIGHT`), WinUI 3 QSS для всех дочерних страниц и диалогов.
2. `vpn_ui/theme/qss_builder.py` — варианты `ConnectButton` (`primary` / `disconnect` / `cancel`) и карточки `GatewayMetric`.
3. `vpn_ui/xgw/tools_window.py` — перевод `ToolsWindow` во встроенный `QFrame#ToolsOverlay` в стиле WinUI 3 `NavigationView` (левая рейка с компактным режимом при ширине `< 760 px`, шапка раздела, встроенная строка состояния, синхронная тема).
4. `vpn_ui/xgw/panels.py` — варианты `Card.connect_button`, `ProtocolPill`, `ProgressRing` в `Details`, копируемые плитки `Metric`, иллюстрации Proton для плиток `WidgetBar`, обновлённая шторка `Settings`.
5. `vpn_ui/xgw/sidebar.py` — WinUI 3 стили списка подписок, вкладок фильтра (`Pivot`), прозрачного заголовка таблицы серверов, кнопок действий, иконки `Hamburger`, всплывающей карточки `ServerDetails` и модального `QMessageBox`.
6. `vpn_ui/xgw/window.py` — интеграция встроенного `ToolsOverlay`, закрытие по `Esc`, синхронизация `xgw_colors` и активных плиток `WidgetBar`.
7. `src/xgw/ui/app.css` — палитра Proton Windows Dark/Light (`#16141c`, `#1f1d29`, `#292733`, `#6d4aff`, `#2cffcc`), верхнее свечение `.hero` и `.login-card`.
8. `src/xgw/ui/zapret2.css` — синхронизированная палитра Proton Windows для `/zapret2` (`dark` / `light` / `system`).
9. `src/xgw/ui/icon.svg` — градиенты иконки XGW в цветах Proton Windows.
10. `tests/test_vpn_ui_window.py` — тесты встроенных разделов, синхронизации темы, вариантов `ConnectButton` и `ProtocolPill`.

---

## Этап 1 · Перенос ветки на Ubuntu 24.04 LTS (ThinkCentre)

### Вариант A — через GitHub

На локальной машине (Windows):
```powershell
git -c safe.directory=C:/Users/user/.gemini/antigravity/scratch/xgw -C "C:\Users\user\.gemini\antigravity\scratch\xgw" push -u origin feat/proton-windows-ui-20261210
```

На ThinkCentre (Ubuntu 24.04):
```bash
git fetch origin
git checkout feat/proton-windows-ui-20261210
```

### Вариант B — офлайн-перенос через `git bundle`

На локальной машине (Windows):
```powershell
git -c safe.directory=C:/Users/user/.gemini/antigravity/scratch/xgw -C "C:\Users\user\.gemini\antigravity\scratch\xgw" bundle create proton-windows-ui.bundle 74fbe100..feat/proton-windows-ui-20261210
```

На ThinkCentre (Ubuntu 24.04, в каталоге репозитория):
```bash
git fetch /path/to/proton-windows-ui.bundle feat/proton-windows-ui-20261210:feat/proton-windows-ui-20261210
git checkout feat/proton-windows-ui-20261210
```

---

## Этап 2 · Изолированная автоматическая проверка (без `sudo` и без изменения `/opt/xgw`)

Выполняется из корня checkout на Ubuntu 24.04:

1. Проверка линтером (`ruff`):
```bash
ruff check src/xgw/gui/theme.py vpn_ui/theme/qss_builder.py vpn_ui/xgw/ tests/test_vpn_ui_window.py
```

2. Целевой прогон автотестов Qt (offscreen), веб-панели и релизных контрактов:
```bash
QT_QPA_PLATFORM=offscreen PYTHONPATH=src:. python3 -m pytest -q \
    tests/test_vpn_ui_window.py \
    tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_map_visibility.py \
    tests/test_gui_qt.py \
    tests/test_panel.py \
    tests/test_zapret2_panel.py \
    tests/test_build_release.py
```

3. Проверка сборки Linux-дистрибутива и манифестов:
```bash
python3 packaging/build_release.py --output /tmp/xgw-ui-dist
```
Убедиться, что сборка завершилась успешно и создала `.tar.gz` + `.sha256` без ошибок отсутствующих или неучтённых файлов.

---

## Этап 3 · Живая визуальная и функциональная приёмка из checkout (без переустановки)

Запуск выполняется от обычного пользователя графической сессии (не от `root`), используя работающую панель:

```bash
python3 vpn_ui/main_xgw.py --theme dark
python3 vpn_ui/main_xgw.py --theme light
python3 vpn_ui/main_xgw.py --theme dark --native-titlebar
```

### Чек-лист Desktop UI (`vpn_ui`)

1. **Карточка подключения:**
   - при отключении кнопка «Подключить» фиолетовая (`variant="primary"`), при активном VPN «Отключить» приглушённая с красным hover (`variant="disconnect"`), при переходе — «Ожидание…» (`variant="cancel"`);
   - при подтверждённом маршруте отображается плашка `ProtocolPill` (`Xray` / `sing-box` / `zapret2`).
2. **Нижняя полоса сведений (`Details`):**
   - во время подключения крутится `ProgressRing`, в активном режиме отображается зелёный замок или глобус;
   - клик по любой карточке `Metric` копирует значение в буфер и показывает подсказку «Скопировано».
3. **Встроенный `NavigationView` (`ToolsOverlay`):**
   - все 7 разделов (`zapret2`, `Устройства`, `Трафик`, `Диагностика`, `Подписки`, `Серверы`, `Ещё`) открываются **внутри** главного окна (отдельное белое окно не появляется);
   - переключение темы «Тёмная ↔ Светлая» в настройках синхронно перекрашивает главное окно, открытый раздел, таблицы и вложенные диалоги (`SettingsDialog` в `zapret2`, редактирование подписок);
   - кнопка «К карте», кнопка закрытия (`×`) и `Esc` возвращают к главному экрану с картой;
   - при сжатии окна уже `760 px` левая рейка навигации сворачивается в значки.
4. **Левая панель (`Sidebar`) и правая панель (`WidgetBar`):**
   - сортировка колонок дерева серверов, hover-карточка `ServerDetails` и диалог выбора сервера (`QMessageBox`) читаемы в обеих темах;
   - плитки справа отображают иллюстрации Proton и подсвечивают активный открытый раздел.

### Чек-лист веб-панели (`src/xgw/ui/`)

Для предварительной проверки без установки можно использовать локальный стенд `tests/panel_demo.py`:
1. Открыть `/` в чистой сессии, чтобы проверить экран входа. Затем войти по одноразовой ссылке демостенда и открыть `/` и `/zapret2`. Повторить в тёмной и светлой системной теме браузера.
2. На `/zapret2` переключить выпадающий список темы (`Системная` / `Светлая` / `Тёмная`).
3. Проверить читаемость текста, контраст кнопок и переключателей, видимость рамки `:focus-visible` и отсутствие ошибок в консоли браузера.

---

## Этап 4 · Внедрение на рабочий шлюз (`/opt/xgw`)

### 4.1 Предпроверка перед установкой
Зафиксировать исходное состояние шлюза и контрольные хеши:
```bash
git rev-parse HEAD
sudo sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
sudo systemctl is-active xgw xgw-xray xgw-singbox
sudo sqlite3 /var/lib/xgw/state.db "PRAGMA quick_check;"
```

### 4.2 Установка
Из каталога checkout на ветке `feat/proton-windows-ui-20261210` (либо из распакованного архива этапа 2):
```bash
sudo sh packaging/install.sh
```

### 4.3 Перезапуск пользовательских клиентов и постпроверка
1. Перезапустить окно от пользователя графической сессии:
   ```bash
   xgw gui
   ```
   *(новый `code_stamp` автоматически заменит ранее открытое окно через `SingleInstance`).*
2. Проверить иконку трея (`xgw tray`) и открыть веб-панель в браузере со сбросом кэша (`Ctrl+F5` / `Ctrl+Shift+R`), чтобы подтянулись обновлённые `app.css`, `zapret2.css` и `icon.svg`.
3. Повторно сверить целостность рабочего контура:
   ```bash
   sudo sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
   sudo systemctl is-active xgw xgw-xray xgw-singbox
   sudo sqlite3 /var/lib/xgw/state.db "PRAGMA quick_check;"
   sudo journalctl -u xgw -n 50 --no-pager
   ```

---

## Этап 5 · План отката (Rollback)

* **Быстрый откат интерфейса без root-прав (на запасное окно):**
  ```bash
  xgw gui --set-default builtin
  xgw gui
  ```
  *(либо разовый запуск `xgw gui --builtin`; для возврата системной рамки окна — `xgw gui --set-default proton-native`).*

* **Полный откат файлов установки `/opt/xgw`:**
  Переключить checkout на предыдущую принятую ревизию (например, `62036bec` или `74fbe100`) и выполнить:
  ```bash
  git checkout <принятый-SHA>
  sudo sh packaging/install.sh
  ```

---

## Этап 6 · Интеграция после приёмки

1. После успешного прохождения этапов 2–4 оформить отчёт приёмки в `docs/reports/`.
2. При необходимости синхронизировать ветку `feat/proton-windows-ui-20261210` (`rebase` или `merge`) поверх актуального `feat/audit-wave-s-20261206` и выполнить финальное слияние в `main` по решению владельца.
