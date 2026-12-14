# ThinkCentre · P1 · Один архив GUI для клавиатурной навигации

Сборка пакета Linux из ветки поставки, переносящей оба принятых исправления клавиатурного фокуса на
архив `77877ecd`: в пакете изменены только три файла Proton GUI. Проверены две одинаковые сборки,
состав архива, шесть сценариев клавиатуры из установленного префикса в X11, точный возврат префикса,
замена открытого окна при обновлении и откате для встроенного окна и Proton, а также штатный трей.
Итог — **`PASS`** по всем фазам; рабочее окно `77877ecd` ведётся отдельно, шлюз в задании не
участвовал.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-keyboard-2026-12-15-362c25dd` |
| SHA ТЗ (коммит публикации карточки) | `e6f7bf5ae5442271fb4cb60fda96f51d648eff43` |
| Последний отчёт очереди | `8ea2ca8c6cfd574e43d63854457d46acf579829d` — предок ТЗ |
| Кандидат | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609` |
| Родитель кандидата | `ca06b0419d813130dbff0ce813dd424404e663c2` — совпал (`candidate^`) |
| Предок бандла и прежняя поставка | `77877ecde63c46392c739c0f8c4e80df4706f88a` — совпал (`candidate~3`) |
| SHA-256 прежней поставки | `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` — сверен |
| Принятый исходник клавиатурной навигации | `003edb4cc9ada425a655d3f4b31f4b6f00aee38d` — дифф `vpn_ui`/тестов с кандидатом пуст |
| Принятый стенд трея | `83242d2fccf28303aaf040f28d8c1b22f04a0759` |
| Ветка бандла | `refs/heads/codex/gui-packaged-keyboard-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `d6ce477183f46b8ef251c435e412be55ad070aad98f1f96ebce11e4da8aeacff` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 нового Linux-архива | `018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6` — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0`, `libxcb-xinerama0`, `xauth`, D-Bus; `boot_id` `f5e3513a-8f7e-4559-9922-7e41a4986f1e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель, `candidate~3` = прежняя поставка; от прежней поставки изменены ровно `vpn_ui/xgw/panels.py`, `vpn_ui/xgw/tools_window.py`, `vpn_ui/xgw/window.py`; дифф принятого исходника навигации с кандидатом по `vpn_ui`/тестам пуст; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата (на ThinkCentre, как разрешено карточкой): 2 182 639 байт, `cmp` побайтно, SHA-256 обеих `018a1a49…21a6`; контрольные файлы сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=3`: изменены ровно три файла Proton GUI, типы/режимы совпадают, распакованный архив равен закреплённому кандидату |
| `PACKED_FOCUS` | **PASS** | 6 passed, 0 skipped из установленного префикса (`IMPORTS=INSTALLED_PREFIX` — модули `xgw` и `vpn_ui` импортированы из `opt/xgw/lib` префикса) |
| `FOCUS_RESTORE` | **PASS** | после снятия временного префикса его отпечаток байтов и режимов совпал с исходным (`FOCUS_RESTORE=PASS`) |
| `HANDOVER` | **PASS** | замена и возврат открытого окна от прежнего архива к новому и обратно для BUILTIN и PROTON |
| `PACKED` | **PASS (код 0)** | установка с базы `1914cda3` (631 файл), префикс новой поставки (635), график WAN, сценарий статуса, трей, средний щелчок, Esc и возврат |

## Шесть сценариев клавиатуры (из установленного префикса, X11/xcb)

| Сценарий | Результат |
| --- | --- |
| `test_tools_keep_tab_navigation_and_restore_the_opener[720]` | PASS |
| `test_tools_keep_tab_navigation_and_restore_the_opener[1002]` | PASS |
| `test_tools_return_focus_to_settings_after_opening_from_drawer` | PASS |
| `test_settings_keep_tab_navigation_and_restore_the_opener[720]` | PASS |
| `test_settings_keep_tab_navigation_and_restore_the_opener[1002]` | PASS |
| `test_settings_return_focus_to_the_same_control_in_tools` | PASS |

Тестовые файлы (`tests/conftest.py`, `tests/test_vpn_ui_dashboard.py`, фикстура) копировались отдельно
от checkout; перед запуском проверено, что `xgw.gui.app` и модули `vpn_ui` импортируются из
установленного префикса. Обход Tab/Shift+Tab, видимость сфокусированного элемента прокрутки, возврат
фокуса на обеих ширинах и после открытия из ядра — подтверждены; префикс после проверки возвращён к
исходному состоянию.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат | `BUILTIN_UPGRADE=PASS` (OLD_PID 1065 → NEW_PID 1121, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1121 → 1147, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат | `PROTON_UPGRADE=PASS` (1170 → 1230, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1230 → 1246, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631` → `631`, `MANIFEST=MATCH FILES=635` → `PREFIX=PASS` |
| График и статус | `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_ICON=DOCKED`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она (и зависимости xcb — `libxcb-cursor0`, `libxcb-xinerama0`,
`x11-utils`; `xauth`, D-Bus и системные PyQt6/QtSvg уже были) установлена из подписанных репозиториев
Ubuntu только внутри одноразовой копии с сетью, после чего копия выключена и все проверки проведены без
сетевого адаптера. Сборка выполнялась на ThinkCentre обычным пользователем во временном каталоге (как
разрешает карточка). Рабочий шлюз, службы и `/opt/xgw` хоста не участвовали. Шлюз не менялся:
SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба `active`,
`MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). VM выключена штатно, ошибок ввода-вывода нет; одноразовые копии и временные каталоги
удалены, логи и JUnit сохранены локально.

## Вывод

Единый архив GUI с обоими исправлениями клавиатурного фокуса собран воспроизводимо (две одинаковые
сборки), содержит ровно три изменённых файла Proton GUI и побайтно совпадает с закреплённым
кандидатом; шесть сценариев клавиатуры проходят из установленного префикса в X11, временный префикс
точно возвращается, замена и возврат открытого окна работают для BUILTIN и PROTON, штатный трей
подтверждён. Рабочее окно `77877ecd` и установка на шлюз ведутся отдельно.
