# ThinkCentre · P1 · Архив GUI с навигацией стрелками

Сборка пакета Linux на базе принятого `8b231684` с переносом навигации стрелками вверх/вниз в списке
разделов (`a0351353`): фокус перемещается между доступными разделами, пропускает скрытые и отключённые
кнопки, переходит через край списка, активный раздел до Enter сохраняется, Enter открывает раздел в
фокусе. Проверка установленного префикса: `PACKED_ARROWS` **4/4**, `PACKED_HOME_END` **4/4**,
`PACKED_ENTER` **3/3**, `PACKED_F1_SCROLL` **2/2**, `PACKED_F1_CONTEXT` **3/3**, прежние группы — всего
**182/182**; `CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с треем и точным возвратом; гость
завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-navigation-arrows-2026-12-16-722fa3f7` |
| SHA ТЗ (коммит публикации карточки) | `cbadb058f81ced2a2a6c66eb90e1a2dfc0d7b2c5` |
| Последний отчёт очереди | `242e5fe239780d24279f2b8a2e082b3d0444853b` — предок ТЗ |
| Кандидат | `722fa3f7cc7d1fde95d3c6525157e86e0b495dcb` |
| Родитель, предок бандла и прежняя поставка | `8b231684724531d10be054bee231b6e574147a8b` — совпал (`candidate^`) |
| Принятый исходник и сценарии навигации стрелками | `a0351353c42c6b6fc0980f97922ac747ae6d4a28` — дифф по `tests/test_vpn_ui_dashboard.py` и `vpn_ui/xgw/tools_window.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-navigation-arrows-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `32f8caed80b471758fd11b76523a922b241f6c3a71938f5778f19258d4cb088b` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `02d7066907b955205ca49f5a88547c3441294f76d0efba7ff2ea59eac08a96c7` — сверен в хосте и госте |
| SHA-256 прежней поставки (`8b231684`) | `6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a` (2 185 552 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `d7579e73f08d088ad26fbb2aeb7f992e4c6108707ccd2c2bf15db7fad3af92a5` (2 185 640 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `d6749824-19d6-4da8-a00f-13c5e539c593` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `8b231684`; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/tools_window.py`; дифф с принятым `a0351353` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (05:21:34–05:22:06 UTC): 2 185 640 байт, `cmp` побайтно, SHA-256 `d7579e73…92a5`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=1`: изменён ровно `xgw/vpn_ui/xgw/tools_window.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_ARROWS` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 3,36 с в Xvfb/D-Bus (xcb): `up-hidden`, `down-disabled`, `up-wrap`, `down-wrap`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_HOME_END` | **PASS** | 4 passed, 0 failed, 0 errors за 3,42 с: `home`, `end`, `home-disabled`, `end-hidden` |
| `PACKED_ENTER` | **PASS** | 3 passed, 0 failed, 0 errors за 2,00 с: `home`, `settings`, `section` |
| `PACKED_F1_SCROLL` | **PASS** | 2 passed, 0 failed, 0 errors за 1,48 с: `scroll`, `clipped` |
| `PACKED_F1_CONTEXT` | **PASS** | 3 passed, 0 failed, 0 errors за 7,42 с: `window-resize`, `window-deactivate`, `tooltip-text` |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 skipped за 52,14 с |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 13,63 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,41 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 7,71 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 4,54 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 1,41 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 0,84 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 3,53 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 9,05 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,31 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~3,9 с |

Всего из установленного префикса выполнено 182 проверки (4 + 4 + 3 + 2 + 3 + 5 + 2 + 2 + 94 + 3 + 30 + 1 +
1 + 16 + 12); пропусков и падений нет.

## Единственный изменённый файл, стрелки и прежние проверки

В поставке изменён ровно один файл — `xgw/vpn_ui/xgw/tools_window.py`: на кнопки разделов установлен
`eventFilter`, перехватывающий `Home`/`End`/`Up`/`Down` без модификаторов; доступные кнопки — только
включённые и видимые; `Up`/`Down` сдвигают фокус по модулю длины списка, раздел не открывается.
Перенос из принятого `a0351353` точный; тест `tests/test_vpn_ui_dashboard.py` в исходнике кандидата
добавлен, но в поставляемый архив не входит.

| Сценарий (установленный префикс, X11/xcb) | Результат |
| --- | --- |
| `test_tools_arrows_move_focus_without_opening_a_section[up-hidden]` (широкая рейка, скрыта `traffic`, Up из `diagnostics`) | **PASS**: фокус на `devices`; активный раздел остаётся `diagnostics`, целевая кнопка не отмечена; Enter открывает `devices` |
| `... [down-disabled]` (узкая рейка, отключена `subscriptions`, Down из `diagnostics`) | **PASS**: фокус на `servers` (отключённая кнопка пропущена); активный раздел `diagnostics`; Enter открывает `servers` |
| `... [up-wrap]` (узкая рейка, Up из `zapret2`) | **PASS**: фокус перешёл на последний доступный раздел `extra`; активный раздел `zapret2`; Enter открывает `extra` |
| `... [down-wrap]` (широкая рейка, Down из `extra`) | **PASS**: фокус перешёл на первый доступный раздел `zapret2`; активный раздел `extra`; Enter открывает `zapret2` |
| `test_tools_home_and_end_move_focus_without_opening_a_section` (4 сценария) | **PASS** 4/4: Home/End и пропуск скрытых/отключённых кнопок сохранены |
| `test_navigation_buttons_activate_with_enter` (3) и F1 (`scroll`/`clipped`, `window-resize`/`window-deactivate`/`tooltip-text`) | **PASS** 3/3, 2/2 и 3/3: прежние проверки Enter и F1 сохранены |

Импорты подтверждены драйвером как установленные: `xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`,
`xgw.apply.singbox_generation`, `xgw.gui.*` — из `opt/xgw/lib/xgw`; `vpn_ui.*` — из
`opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime` — из закреплённого
`snapshot-tools`. `IMPORTS=INSTALLED_PREFIX` подтверждён для всех пятнадцати запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`d7579e73f08d088ad26fbb2aeb7f992e4c6108707ccd2c2bf15db7fad3af92a5`, 2 185 640 байт. Прежний архив
`8b231684` сверен по SHA-256 `6370be73…1c4a` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/vpn_ui/xgw/tools_window.py`; типы и режимы совпадают; манифест
распакованного архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1212 → 1268, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1268 → 1283, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1299 → 1335, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1335 → 1349, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
05:35:42 UTC, `reboot: Power down` примерно через 3,9 с (метки ядра 677,37 → 681,26 с), QEMU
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

Архив GUI с навигацией стрелками собран воспроизводимо (две одинаковые сборки), содержит ровно один
изменённый файл поставки `xgw/vpn_ui/xgw/tools_window.py` и побайтно совпадает с закреплённым
кандидатом; перенос принятого `a0351353` точен. Из установленного префикса под X11 подтверждены все
четыре сценария стрелок: фокус переходит на `devices`/`servers` при пропуске скрытой/отключённой
кнопки, переходит через край (`zapret2` ↔ `extra`), активный раздел до Enter остаётся исходным, Enter
открывает раздел в фокусе; Home/End (4/4), Enter (3/3), F1 (5/5) и остальные группы проходят. Всего
182/182 проверок, временный префикс точно возвращён; замена и возврат открытого окна работают для
BUILTIN и PROTON; штатный трей подтверждён; гость завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз не
затронут — **`APPLY=SKIPPED`**.
