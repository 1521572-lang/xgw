# ThinkCentre · P1 · Архив GUI с переходом между подсказками

Сборка пакета Linux на базе принятого `722fa3f7` с переносом перехода от подсказки F1 к подсказке мыши
(`9fc1d80e`): при показе подсказки мыши подсказка F1 закрывается, фокус остаётся на прежней кнопке; при
пустой подсказке под мышью справка F1 остаётся открытой. Проверка установленного префикса:
`PACKED_MOUSE_HANDOFF` **3/3**, `PACKED_ARROWS` **4/4**, `PACKED_HOME_END` **4/4**, `PACKED_ENTER`
**3/3**, `PACKED_F1_SCROLL` **2/2**, `PACKED_F1_CONTEXT` **3/3**, прежние группы — всего **185/185**;
`CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с треем и точным возвратом; гость завершён
штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-tooltip-mouse-handoff-2026-12-16-2a1c0f0d` |
| SHA ТЗ (коммит публикации карточки) | `6ff56d32d1bcf63e56ef24af6b48d6349f1e8889` |
| Последний отчёт очереди | `c95e9b332c21935feae3cd7358e9178c9b573f0c` — предок ТЗ |
| Кандидат | `2a1c0f0d03d1d7c3959cc193214c6089155a9e7c` |
| Родитель, предок бандла и прежняя поставка | `722fa3f7cc7d1fde95d3c6525157e86e0b495dcb` — совпал (`candidate^`) |
| Принятый исходник и сценарии перехода между подсказками | `9fc1d80ef8885facc8dbd8b6b478aac65bc136ea` — дифф по `tests/test_vpn_ui_dashboard.py` и `vpn_ui/xgw/window.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-tooltip-mouse-handoff-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `098dfc1b7dfb3332f5e4b35c0f99c40019732f8592cf49e267b41ebf3e84b744` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `55516d02849cd67d087b23c1f8aa7697ab735db51c892dfdb8aa8545a625e2f6` — сверен в хосте и госте |
| SHA-256 прежней поставки (`722fa3f7`) | `d7579e73f08d088ad26fbb2aeb7f992e4c6108707ccd2c2bf15db7fad3af92a5` (2 185 640 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `d07884d4fa78696cc5e8c4504bd0de05c04cd49ef13b1fd27b1a3c45c7292f19` (2 185 668 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `efec56fb-3964-4da2-b45e-67c9e02cd8bd` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `722fa3f7`; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/window.py`; дифф с принятым `9fc1d80e` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (06:21:42–06:22:10 UTC): 2 185 668 байт, `cmp` побайтно, SHA-256 `d07884d4…2f19`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=1`: изменён ровно `xgw/vpn_ui/xgw/window.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_MOUSE_HANDOFF` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 8,44 с в Xvfb/D-Bus (xcb): `same`, `other`, `empty`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_ARROWS` | **PASS** | 4 passed, 0 failed, 0 errors за 3,04 с: `up-hidden`, `down-disabled`, `up-wrap`, `down-wrap` |
| `PACKED_HOME_END` | **PASS** | 4 passed, 0 failed, 0 errors за 3,91 с: `home`, `end`, `home-disabled`, `end-hidden` |
| `PACKED_ENTER` | **PASS** | 3 passed, 0 failed, 0 errors за 2,74 с: `home`, `settings`, `section` |
| `PACKED_F1_SCROLL` | **PASS** | 2 passed, 0 failed, 0 errors за 1,38 с: `scroll`, `clipped` |
| `PACKED_F1_CONTEXT` | **PASS** | 3 passed, 0 failed, 0 errors за 2,00 с: `window-resize`, `window-deactivate`, `tooltip-text` |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 skipped за 61,42 с |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 10,20 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,34 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 3,20 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 4,64 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 1,51 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 0,61 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 2,30 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 11,26 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,26 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~4,0 с |

Всего из установленного префикса выполнено 185 проверок (3 + 4 + 4 + 3 + 2 + 3 + 5 + 2 + 2 + 94 + 3 + 30 +
1 + 1 + 16 + 12); пропусков и падений нет.

## Единственный изменённый файл, три сценария и прежние проверки

В поставке изменён ровно один файл — `xgw/vpn_ui/xgw/window.py`: пока открыта клавиатурная подсказка,
устанавливается фильтр событий приложения; событие `ToolTip` у виджета этого окна с непустой подсказкой
скрывает подсказку F1 и снимает фильтр, не меняя фокус. Перенос из принятого `9fc1d80e` точный; тест
`tests/test_vpn_ui_dashboard.py` в исходнике кандидата добавлен, но в поставляемый архив не входит.

| Сценарий (установленный префикс, X11/xcb) | Результат |
| --- | --- |
| `test_f1_tooltip_yields_to_mouse_help[same]` (мышь над той же кнопкой, что в фокусе) | **PASS**: `QToolTip.text()` равен подсказке наведённой кнопки; подсказка F1 скрыта; фокус остаётся на кнопке настроек; повторный F1 открывает подсказку с текстом кнопки в фокусе; Esc закрывает |
| `test_f1_tooltip_yields_to_mouse_help[other]` (мышь над другой кнопкой `diagnostics`) | **PASS**: `QToolTip.text()` равен подсказке `diagnostics`; подсказка F1 скрыта; фокус остаётся на кнопке настроек; повторный F1 открывает подсказку для кнопки в фокусе; Esc закрывает |
| `test_f1_tooltip_yields_to_mouse_help[empty]` (у элемента под мышью пустая подсказка) | **PASS**: справка F1 остаётся видимой, фокус не меняется; Esc закрывает |
| `test_tools_arrows_move_focus_without_opening_a_section` (4) и `test_tools_home_and_end_move_focus_without_opening_a_section` (4) | **PASS** 4/4 и 4/4: навигация стрелками и Home/End сохранена |
| `test_navigation_buttons_activate_with_enter` (3), `test_f1_respects_settings_scroll_visibility` (2), `test_f1_closes_help_when_geometry_or_content_changes` (3) | **PASS** 3/3, 2/2 и 3/3: прежние Enter и F1 сохранены |

Импорты подтверждены драйвером как установленные: `xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`,
`xgw.apply.singbox_generation`, `xgw.gui.*` — из `opt/xgw/lib/xgw`; `vpn_ui.*` — из
`opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime` — из закреплённого
`snapshot-tools`. `IMPORTS=INSTALLED_PREFIX` подтверждён для всех шестнадцати запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`d07884d4fa78696cc5e8c4504bd0de05c04cd49ef13b1fd27b1a3c45c7292f19`, 2 185 668 байт. Прежний архив
`722fa3f7` сверен по SHA-256 `d7579e73…92a5` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/vpn_ui/xgw/window.py`; типы и режимы совпадают; манифест распакованного
архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1219 → 1251, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1251 → 1268, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1284 → 1317, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1317 → 1331, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
06:36:00 UTC, `reboot: Power down` примерно через 4,0 с (метки ядра 673,57 → 677,54 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 3000 с не сработал.

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она и зависимости `trayer`, `xdotool`, `libxcb-cursor0`,
`libxcb-xinerama0`, `x11-utils`, `xauth`, `dbus-x11` установлены из подписанных репозиториев Ubuntu
только внутри одноразовой копии с сетевым адаптером (`APT_RC=0`), после чего копия выключена и
измеримый прогон выполнен без адаптера. Сборка выполнялась на ThinkCentre обычным пользователем во
временном каталоге. Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его
конфигурационных файлов те же, что до проверки, службы `xgw`, `xgw-xray`, `xgw-singbox` остались
`active`, перезапусков нет. Одноразовые диски, `seed.iso`, временные каталоги и рабочий префикс
удалены; логи и JUnit сохранены локально. Для рабочего шлюза действует **`APPLY=SKIPPED`**.

## Вывод

Архив GUI с переходом между подсказками собран воспроизводимо (две одинаковые сборки), содержит ровно
один изменённый файл поставки `xgw/vpn_ui/xgw/window.py` и побайтно совпадает с закреплённым
кандидатом; перенос принятого `9fc1d80e` точен. Из установленного префикса под X11 подтверждены все три
сценария: подсказка F1 закрывается при показе подсказки мыши над той же или другой кнопкой, фокус
остаётся на прежней кнопке, повторный F1 открывает подсказку для неё, Esc закрывает; при пустой
подсказке под мышью справка F1 остаётся открытой. Стрелки (4/4), Home/End (4/4), Enter (3/3), F1 (5/5) и
остальные группы проходят; всего 185/185 проверок, временный префикс точно возвращён; замена и возврат
открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён; гость завершён штатно
(`SHUTDOWN=PASS`). Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
