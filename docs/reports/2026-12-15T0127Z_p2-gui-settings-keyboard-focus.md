# ThinkCentre · P2 · Клавиатурный фокус в настройках GUI

Проверка панели «Настройки» поверх карты и поверх открытого встроенного раздела: при открытии фокус
должен перейти к кнопке закрытия, Tab и Shift+Tab — обходить только элементы настроек, сфокусированный
элемент внутри прокрутки оставаться видимым, Esc или кнопка закрытия — возвращать фокус к исходному
элементу, а после закрытия Tab не должен входить в уезжающую панель. Повторены три принятых сценария
фокуса встроенных разделов. Итог — **`PASS`**: `BASELINE` воспроизводит дефект (после открытия панели
фокус остаётся на объекте панели `Settings`, а не на кнопке закрытия), на кандидате `FOCUS` 6/6,
`DASHBOARD` 30/30, `WINDOW` 8/8, `SIDEBAR` 18/18, и те же шесть сценариев в настоящей X11-сессии
(Qt xcb, Xvfb + D-Bus) — 6/6 без пропусков. Пакет `77877ecd` и рабочий шлюз в прогоне не участвовали.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-settings-keyboard-focus-2026-12-15-003edb4c` |
| SHA ТЗ (коммит публикации карточки) | `cab714f71b10ab89e38a5e4a85e6eb2900e44511` |
| Последний отчёт очереди | `0fc9638e799f7b65d15f316152d2e962de477daf` — предок ТЗ |
| Кандидат | `003edb4cc9ada425a655d3f4b31f4b6f00aee38d` |
| Родитель и предок бандла | `74e9bab6ad200de3224f731c0e450a62e0913b0c` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p2-gui-settings-keyboard-focus-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `3edf2ec21db8068b94535dbb6d0ec3b7e13ec6402075023a086d2d38afa18b3b` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на одноразовой копии принятого qcow2, ядро `6.8.0-155-generic`, тесты — без сетевого адаптера (только `lo`) |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2 (QtSvg доступен); `xvfb 2:21.1.12-1ubuntu1.9`, `xauth`, D-Bus; `boot_id` `022c59d6-3815-4b2b-8a48-e440a0063bd0` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/panels.py`, `vpn_ui/xgw/window.py`; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BASELINE` | **PASS (дефект воспроизведён)** | код 1: `test_settings_keep_tab_navigation_and_restore_the_opener` падает на `assert window.focusWidget() is drawer.close_button` (`tests/test_vpn_ui_dashboard.py:532`) — фактический фокус на объекте `vpn_ui.xgw.panels.Settings`, а не на кнопке закрытия |
| `FOCUS` | **PASS** | 6 passed: 3 новых сценария настроек и 3 принятых по встроенным разделам |
| `DASHBOARD` | **PASS** | 30 passed, 0 skipped |
| `WINDOW` | **PASS** | 8 passed, 0 skipped |
| `SIDEBAR` | **PASS** | 18 passed, 0 skipped |
| `X11` | **PASS** | 6 passed, 0 skipped в реальной X11-сессии (`QT_QPA_PLATFORM=xcb`, `xvfb-run` + `dbus-run-session`) |

## Результаты по сценариям

| Сценарий | FOCUS (offscreen) | X11 (xcb) |
| --- | --- | --- |
| `test_tools_keep_tab_navigation_and_restore_the_opener[720]` | PASS | PASS |
| `test_tools_keep_tab_navigation_and_restore_the_opener[1002]` | PASS | PASS |
| `test_tools_return_focus_to_settings_after_opening_from_drawer` | PASS | PASS |
| `test_settings_keep_tab_navigation_and_restore_the_opener[720]` | PASS | PASS |
| `test_settings_keep_tab_navigation_and_restore_the_opener[1002]` | PASS | PASS |
| `test_settings_return_focus_to_the_same_control_in_tools` | PASS | PASS |

Обычная (`1002`) и узкая (`720`) раскладки проверены в обоих направлениях обхода: Tab и Shift+Tab
проходят только по элементам панели настроек, сфокусированный элемент внутри прокрутки остаётся
видимым, Esc и кнопка закрытия возвращают фокус к исходному элементу, а после закрытия Tab не входит
в уезжающую панель. Возврат фокуса подтверждён как на главном экране (поверх карты), так и поверх
открытого встроенного раздела — к тому же самому элементу управления.

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она (и зависимости xcb — `libxcb-cursor0`, `libxcb-xinerama0`,
`x11-utils`; `xauth` и D-Bus уже были) установлена из подписанных репозиториев Ubuntu только внутри
одноразовой копии с сетью, после чего копия выключена и все проверки проведены без сетевого адаптера.
Первая попытка установки столкнулась с блокировкой dpkg от `unattended-upgrades`; повтор после
остановки службы и ожидания завершения процессов прошёл (`APT_RC=0`). Тесты выполнялись под обычным
пользователем; пакет `77877ecd`, рабочие службы и конфигурация шлюза не участвовали. Шлюз не менялся:
SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба `active`,
`MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). VM выключена штатно, ошибок ввода-вывода нет; одноразовые копии и временные каталоги
удалены, логи и JUnit сохранены локально.

## Вывод

Клавиатурный фокус в настройках исправлен: панель забирает фокус на кнопку закрытия, Tab/Shift+Tab
остаются внутри настроек, прокрутка удерживает сфокусированный элемент видимым, Esc и закрытие
возвращают фокус к исходному элементу на главном экране и поверх открытого раздела, а после закрытия
Tab не попадает в уезжающую панель — на обеих ширинах и в offscreen-прогоне, и в реальной X11-сессии.
Рабочая установка пакета и окно Xray ведутся отдельно.
