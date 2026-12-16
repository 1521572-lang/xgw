# ThinkCentre · P1 · Архив GUI с навигацией по Enter

Сборка пакета Linux на базе принятого `9ed45471` с переносом активации кнопок по Enter
(`2d106f86`): обычный Enter и Enter цифрового блока вызывают одно действие и переводят фокус к
открытому содержимому, Ctrl+Enter и автоповтор активации не вызывают. Проверка установленного
префикса: `PACKED_ENTER` **3/3**, `PACKED_F1_SCROLL` **2/2**, `PACKED_F1_CONTEXT` **3/3**, прежние
группы — всего **174/174**; `CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с треем и точным
возвратом; гость завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-navigation-enter-2026-12-16-7b6d8ca5` |
| SHA ТЗ (коммит публикации карточки) | `217f88a059a03011b380f2921eeaf0a9fd5c3b8d` |
| Последний отчёт очереди | `39a740d43eb5fd8f93cc9e06702d1f8bd5ce59e0` — предок ТЗ |
| Кандидат | `7b6d8ca5ab09bceaed6fae47fbf0666431772f13` |
| Родитель, предок бандла и прежняя поставка | `9ed45471681bd0eb588ace7a864bfe6101a74be1` — совпал (`candidate^`) |
| Принятый исходник исправления и сценариев Enter | `2d106f86cb1371d196bd0679c34ac8c93f6e38c3` — дифф по `tests/test_vpn_ui_dashboard.py` и `vpn_ui/xgw/window.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-navigation-enter-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `23f316e67f9cba26a92d82c2f5e53acd0d7dc63dd200ec2e0bfd484c761465bf` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `4b7cc2cc6a78295696b5d50de8e1d7986fcacf0d4e256444b39a619a610853a5` — сверен в хосте и госте |
| SHA-256 прежней поставки (`9ed45471`) | `d494d1fbe98357addcc9c166247078cab255f8e5eb2901257924db6b2a9698ce` (2 185 318 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `d70583072a151d76680d45015a4d4859339dbba99775b478c5a42e9c9ed37cef` (2 185 475 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `cc317cd3-c51b-48a2-b39c-a777b68e6d66` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `9ed45471`; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/window.py`; дифф с принятым `2d106f86` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (02:53:05–02:53:43 UTC): 2 185 475 байт, `cmp` побайтно, SHA-256 `d7058307…7cef`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=1`: изменён ровно `xgw/vpn_ui/xgw/window.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_ENTER` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 8,70 с в Xvfb/D-Bus (xcb): `home`, `settings`, `section`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_F1_SCROLL` | **PASS** | 2 passed, 0 failed, 0 errors, 0 skipped за 7,94 с: `scroll`, `clipped` |
| `PACKED_F1_CONTEXT` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 14,46 с: `window-resize`, `window-deactivate`, `tooltip-text` |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 skipped за 83,03 с |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 15,52 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,54 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 16,58 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 8,34 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 4,25 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 1,42 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 4,26 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 59,23 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,53 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~10,9 с |

Всего из установленного префикса выполнено 174 проверки (3 + 2 + 3 + 94 + 3 + 30 + 5 + 2 + 2 + 1 + 1 +
16 + 12); пропусков и падений нет.

## Единственный изменённый файл, три сценария Enter и пять прежних F1

В поставке изменён ровно один файл — `xgw/vpn_ui/xgw/window.py`: `XgwWindow.keyPressEvent` обрабатывает
`Return`/`Enter` с `NoModifier`/`KeypadModifier` для включённой видимой кнопки текущей панели; при
обычном нажатии вызывает одно `button.click()`, при автоповторе клик не выполняет, Ctrl+Enter уходит в
базовый обработчик. Перенос из принятого `2d106f86` точный; тест `tests/test_vpn_ui_dashboard.py` в
исходнике кандидата добавлен, но в поставляемый архив не входит.

| Сценарий (установленный префикс, X11/xcb) | Результат |
| --- | --- |
| `test_navigation_buttons_activate_with_enter[home]` (обычный `Return` на главной) | **PASS**: Ctrl+Enter — 0 активаций, автоповтор — 0, обычный Enter — **1**; открыта панель настроек, фокус переведён на `drawer.close_button` |
| `test_navigation_buttons_activate_with_enter[settings]` (`Enter` цифрового блока в настройках) | **PASS**: Ctrl+keypad Enter — 0, автоповтор — 0, обычный keypad Enter — **1**; панель разделов видима (`backdrop` скрыт), `tools.key="subscriptions"`, фокус на `tools.nav_buttons["subscriptions"]` |
| `test_navigation_buttons_activate_with_enter[section]` (обычный `Return` в панели разделов) | **PASS**: Ctrl+Enter — 0, автоповтор — 0, обычный Enter — **1**; `tools.key="subscriptions"`, фокус остаётся на `tools.nav_buttons["subscriptions"]` |
| `test_f1_respects_settings_scroll_visibility[scroll]` и `[clipped]` | **PASS**: подсказка закрывается при прокрутке настроек, не показывается для полностью скрытой кнопки, вновь открывается после возврата в видимую область; Esc закрывает |
| `test_f1_closes_help_when_geometry_or_content_changes[window-resize]`, `[window-deactivate]`, `[tooltip-text]` | **PASS**: закрытие при изменении размера, деактивации окна и изменении текста; повторный F1 и Esc работают |

Импорты подтверждены драйвером как установленные: `xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`,
`xgw.apply.singbox_generation`, `xgw.gui.*` — из `opt/xgw/lib/xgw`; `vpn_ui.*` — из
`opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime` — из закреплённого
`snapshot-tools`. `IMPORTS=INSTALLED_PREFIX` подтверждён для всех тринадцати запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`d70583072a151d76680d45015a4d4859339dbba99775b478c5a42e9c9ed37cef`, 2 185 475 байт. Прежний архив
`9ed45471` сверен по SHA-256 `d494d1fb…98ce` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/vpn_ui/xgw/window.py`; типы и режимы совпадают; манифест распакованного
архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1259 → 1311, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1311 → 1330, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1356 → 1411, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1411 → 1427, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
03:17:55 UTC, `reboot: Power down` примерно через 10,9 с (метки ядра 1061,71 → 1072,58 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 3000 с не сработал.

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она и зависимости `trayer`, `xdotool`, `libxcb-cursor0`,
`libxcb-xinerama0`, `x11-utils`, `xauth`, `dbus-x11` установлены из подписанных репозиториев Ubuntu
только внутри одноразовой копии с сетевым адаптером. Первая попытка установки не завершилась из-за
кратковременной блокировки dpkg службой `unattended-upgrades` (`APT_RC=100`); копия была пересоздана,
установка повторена с ожиданием снятия блокировки — `APT_RC=0`, после чего копия выключена и измеримый
прогон выполнен без адаптера. Сборка выполнялась на ThinkCentre обычным пользователем во временном
каталоге. Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных
файлов те же, что до проверки, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков
нет. Одноразовые диски, `seed.iso`, временные каталоги и рабочий префикс удалены; логи и JUnit
сохранены локально. Для рабочего шлюза действует **`APPLY=SKIPPED`**.

## Вывод

Архив GUI с навигацией по Enter собран воспроизводимо (две одинаковые сборки), содержит ровно один
изменённый файл поставки `xgw/vpn_ui/xgw/window.py` и побайтно совпадает с закреплённым кандидатом;
перенос принятого `2d106f86` точен. Из установленного префикса под X11 подтверждены все три сценария
Enter: обычный Return на главной и в панели разделов и Enter цифрового блока в настройках дают ровно
одну активацию и переводят фокус к открытому содержимому; Ctrl+Enter и автоповтор активации не
вызывают; пять прежних проверок F1 также проходят. Всего 174/174 проверок, временный префикс точно
возвращён; замена и возврат открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён;
гость завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
