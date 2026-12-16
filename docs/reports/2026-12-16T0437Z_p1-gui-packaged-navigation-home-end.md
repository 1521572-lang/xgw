# ThinkCentre · P1 · Архив GUI с навигацией по Home и End

Сборка пакета Linux на базе принятого `7b6d8ca5` с переносом обработки Home/End в списке разделов
(`8fecdc04`): фокус переходит к первому и последнему доступному разделу, пропускает скрытые и
отключённые кнопки, активный раздел до Enter сохраняется, Enter открывает раздел в фокусе.
Проверка установленного префикса: `PACKED_HOME_END` **4/4**, `PACKED_ENTER` **3/3**,
`PACKED_F1_SCROLL` **2/2**, `PACKED_F1_CONTEXT` **3/3**, прежние группы — всего **178/178**;
`CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с треем и точным возвратом; гость завершён
штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-navigation-home-end-2026-12-16-8b231684` |
| SHA ТЗ (коммит публикации карточки) | `6820906d4af8e4e25fbfc3ba6abf6ef205dab6d2` |
| Последний отчёт очереди | `7f77010efbe776024a67ca9d5ec4d642558e1696` — предок ТЗ |
| Кандидат | `8b231684724531d10be054bee231b6e574147a8b` |
| Родитель, предок бандла и прежняя поставка | `7b6d8ca5ab09bceaed6fae47fbf0666431772f13` — совпал (`candidate^`) |
| Принятый исходник и сценарии Home и End | `8fecdc042e7fbb9aebff0127f76441ea1bb40a97` — дифф по `tests/test_vpn_ui_dashboard.py` и `vpn_ui/xgw/tools_window.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-navigation-home-end-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `c1a2347f6c765646be97c8b7c415af42869a087b7339de8a398da4d006da69e4` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `bbccff61bc059af7a7a892a03bd1de6fae9833bc201b058f75f763d79df439e8` — сверен в хосте и госте |
| SHA-256 прежней поставки (`7b6d8ca5`) | `d70583072a151d76680d45015a4d4859339dbba99775b478c5a42e9c9ed37cef` (2 185 475 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a` (2 185 552 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `8319e3c0-6f4b-4fd5-9b98-9ab26e945812` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `7b6d8ca5`; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/tools_window.py`; дифф с принятым `8fecdc04` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (04:21:29–04:22:03 UTC): 2 185 552 байт, `cmp` побайтно, SHA-256 `6370be73…1c4a`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=1`: изменён ровно `xgw/vpn_ui/xgw/tools_window.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_HOME_END` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 3,19 с в Xvfb/D-Bus (xcb): `home`, `end`, `home-disabled`, `end-hidden`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_ENTER` | **PASS** | 3 passed, 0 failed, 0 errors за 2,04 с: `home`, `settings`, `section` |
| `PACKED_F1_SCROLL` | **PASS** | 2 passed, 0 failed, 0 errors за 1,41 с: `scroll`, `clipped` |
| `PACKED_F1_CONTEXT` | **PASS** | 3 passed, 0 failed, 0 errors за 2,47 с: `window-resize`, `window-deactivate`, `tooltip-text` |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 skipped за 63,20 с |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 10,73 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,31 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 2,74 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 4,38 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 1,51 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 0,65 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 2,33 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 9,96 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,29 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~4,1 с |

Всего из установленного префикса выполнено 178 проверок (4 + 3 + 2 + 3 + 5 + 2 + 2 + 94 + 3 + 30 + 1 +
1 + 16 + 12); пропусков и падений нет.

## Единственный изменённый файл, Home/End и прежние проверки

В поставке изменён ровно один файл — `xgw/vpn_ui/xgw/tools_window.py`: `ToolsWindow.keyPressEvent`
обрабатывает `Home`/`End` без модификаторов, когда фокус на кнопке раздела, и переносит фокус на первую
(или последнюю) включённую кнопку с непустой видимой областью; раздел при этом не открывается. Перенос
из принятого `8fecdc04` точный; тест `tests/test_vpn_ui_dashboard.py` в исходнике кандидата добавлен, но
в поставляемый архив не входит.

| Сценарий (установленный префикс, X11/xcb) | Результат |
| --- | --- |
| `test_tools_home_and_end_move_focus_without_opening_a_section[home]` (широкая рейка, Home) | **PASS**: Ctrl+Home не меняет фокус; Home ставит фокус на `zapret2`; активный раздел остаётся `diagnostics`, целевая кнопка не отмечена; Enter открывает `zapret2` и отмечает его |
| `... [end]` (узкая рейка, End) | **PASS**: Ctrl+End не меняет фокус; End ставит фокус на `extra`; активный раздел `diagnostics`; Enter открывает `extra` |
| `... [home-disabled]` (`zapret2` отключена) | **PASS**: Home пропускает отключённую кнопку и ставит фокус на `devices`; активный раздел `diagnostics`; Enter открывает `devices` |
| `... [end-hidden]` (`extra` скрыта) | **PASS**: End пропускает скрытую кнопку и ставит фокус на `servers`; активный раздел `diagnostics`; Enter открывает `servers` |
| `test_navigation_buttons_activate_with_enter` (home/settings/section) | **PASS** 3/3: обычный Enter/Enter цифрового блока даёт одну активацию и переводит фокус; Ctrl+Enter и автоповтор — 0 активаций |
| `test_f1_respects_settings_scroll_visibility` (scroll/clipped) и `test_f1_closes_help_when_geometry_or_content_changes` (resize/deactivate/tooltip-text) | **PASS** 2/2 и 3/3: прежние проверки F1 сохранены |

Импорты подтверждены драйвером как установленные: `xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`,
`xgw.apply.singbox_generation`, `xgw.gui.*` — из `opt/xgw/lib/xgw`; `vpn_ui.*` — из
`opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime` — из закреплённого
`snapshot-tools`. `IMPORTS=INSTALLED_PREFIX` подтверждён для всех четырнадцати запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a`, 2 185 552 байт. Прежний архив
`7b6d8ca5` сверен по SHA-256 `d7058307…7cef` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/vpn_ui/xgw/tools_window.py`; типы и режимы совпадают; манифест
распакованного архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1200 → 1235, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1235 → 1251, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1269 → 1303, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1303 → 1318, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, единичная безвредная X-ошибка `trayer : X error: BadWindow` при создании окна, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
04:35:33 UTC, `reboot: Power down` примерно через 4,1 с (метки ядра 649,28 → 653,41 с), QEMU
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

Архив GUI с навигацией по Home и End собран воспроизводимо (две одинаковые сборки), содержит ровно
один изменённый файл поставки `xgw/vpn_ui/xgw/tools_window.py` и побайтно совпадает с закреплённым
кандидатом; перенос принятого `8fecdc04` точен. Из установленного префикса под X11 подтверждены все
четыре сценария Home/End: фокус переходит к `zapret2`/`extra` и к `devices`/`servers` при пропуске
отключённой/скрытой кнопки, активный раздел до Enter остаётся `diagnostics`, Enter открывает раздел в
фокусе; Ctrl+Home/Ctrl+End фокус не меняют; прежние Enter (3/3), F1 (5/5) и остальные группы проходят.
Всего 178/178 проверок, временный префикс точно возвращён; замена и возврат открытого окна работают для
BUILTIN и PROTON; штатный трей подтверждён; гость завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз не
затронут — **`APPLY=SKIPPED`**.
