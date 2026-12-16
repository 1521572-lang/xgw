# ThinkCentre · P1 · Архив GUI с подсказкой F1 при прокрутке настроек

Сборка пакета Linux на базе принятого `0545dfb1` с переносом исправления подсказки F1 при прокрутке
(`2e4124fd`): подсказка закрывается при смещении содержимого настроек, не показывается для полностью
скрытой кнопки и вновь открывается после возврата кнопки в видимую область. Проверка установленного
префикса: `PACKED_F1_SCROLL` **2/2**, `PACKED_F1_CONTEXT` **3/3**, прежние группы — всего **171/171**;
`CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с треем и точным возвратом; гость завершён
штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-f1-tooltip-scroll-2026-12-16-9ed45471` |
| SHA ТЗ (коммит публикации карточки) | `1eb9d1b4498fab98b2bb831b2e1fa6e104d6e33f` |
| Последний отчёт очереди | `641aa8e826737e46f40d7cd5717ad13f86322ee4` — предок ТЗ |
| Кандидат | `9ed45471681bd0eb588ace7a864bfe6101a74be1` |
| Родитель, предок бандла и прежняя поставка | `0545dfb10bebaa55252e958868f0169d676a4798` — совпал (`candidate^`) |
| Принятый исходник исправления и сценариев F1 | `2e4124fdf4182beb1ec0498c17c8308880228339` — дифф по `tests/test_vpn_ui_dashboard.py` и `vpn_ui/xgw/window.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-f1-tooltip-scroll-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `41f663cbbf6b110d307fdc134fff5783506b3c8ec95a27402f04a236f30d1641` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `f4ab92ec0bb2dc97bb73611279e440276aaca975b5cad0b5470852b47584dc0d` — сверен в хосте и госте |
| SHA-256 прежней поставки (`0545dfb1`) | `b9115e57770d5830e47e2693fa2296cabe51060ddda2c104f9d3fc17f34635c7` (2 185 238 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `d494d1fbe98357addcc9c166247078cab255f8e5eb2901257924db6b2a9698ce` (2 185 318 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `98461e6b-c469-4cd7-a7e1-0ed71a90448e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `0545dfb1`; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/window.py`; дифф с принятым `2e4124fd` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (01:31:40–01:32:17 UTC): 2 185 318 байт, `cmp` побайтно, SHA-256 `d494d1fb…98ce`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=1`: изменён ровно `xgw/vpn_ui/xgw/window.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_F1_SCROLL` | **PASS** | 2 passed, 0 failed, 0 errors, 0 skipped за 5,85 с в Xvfb/D-Bus (xcb): `scroll`, `clipped`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_F1_CONTEXT` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 12,69 с: `window-resize`, `window-deactivate`, `tooltip-text`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 skipped за 82,74 с |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 13,98 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,57 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 16,14 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 8,02 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 4,31 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 1,83 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 4,48 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 54,78 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,51 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~7,0 с |

Всего из установленного префикса выполнено 171 проверка (2 + 3 + 94 + 3 + 30 + 5 + 2 + 2 + 1 + 1 + 16 +
12); пропусков и падений нет.

## Единственный изменённый файл, два сценария прокрутки и три прежних F1

В поставке изменён ровно один файл — `xgw/vpn_ui/xgw/window.py`: подсказка отслеживает кнопку и всех её
предков (`_keyboard_tooltip_widgets`), скрывается при `Hide`/`Move`/`Resize`/`ParentChange`, а показ
проверяет `visibleRegion().isEmpty()`. Перенос из принятого `2e4124fd` точный; тест
`tests/test_vpn_ui_dashboard.py` в исходнике кандидата добавлен, но в поставляемый архив не входит.

| Сценарий (установленный префикс, X11/xcb) | Результат |
| --- | --- |
| `test_f1_respects_settings_scroll_visibility[scroll]` | **PASS**: при прокрутке настроек подсказка закрывается; фокус остаётся на кнопке; после возврата прокрутки вверх F1 открывает подсказку с текстом кнопки, подсказка целиком внутри окна, фокус на кнопке; Esc закрывает подсказку, панель настроек остаётся открытой |
| `test_f1_respects_settings_scroll_visibility[clipped]` | **PASS**: для кнопки целиком за пределами видимой области F1 подсказку не показывает; после возврата прокрутки вверх F1 открывает подсказку, подсказка внутри окна, фокус на кнопке; Esc закрывает |
| `test_f1_closes_help_when_geometry_or_content_changes[window-resize]` | **PASS**: закрытие при изменении размера, фокус сохраняется, F1 открывает актуальный текст, Esc закрывает |
| `test_f1_closes_help_when_geometry_or_content_changes[window-deactivate]` | **PASS**: закрытие при `WindowDeactivate`, после повторной активации фокус возвращается, F1 открывает подсказку, Esc закрывает |
| `test_f1_closes_help_when_geometry_or_content_changes[tooltip-text]` | **PASS**: закрытие при изменении текста, фокус сохраняется, F1 открывает новый текст, Esc закрывает |

Импорты подтверждены драйвером как установленные: `xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`,
`xgw.apply.singbox_generation`, `xgw.gui.*` — из `opt/xgw/lib/xgw`; `vpn_ui.*` — из
`opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime` — из закреплённого
`snapshot-tools`. `IMPORTS=INSTALLED_PREFIX` подтверждён для всех двенадцати запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`d494d1fbe98357addcc9c166247078cab255f8e5eb2901257924db6b2a9698ce`, 2 185 318 байт. Прежний архив
`0545dfb1` сверен по SHA-256 `b9115e57…35c7` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/vpn_ui/xgw/window.py`; типы и режимы совпадают; манифест распакованного
архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1205 → 1259, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1259 → 1278, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1298 → 1360, WINDOW `2097158`), `PROTON_ROLLBACK=PASS` (1360 → 1381, WINDOW `4194310`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1` и `TRAY_CLICK_ATTEMPT=2` (потребовались две попытки), `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
01:53:06 UTC, `reboot: Power down` примерно через 7,0 с (метки ядра 972,84 → 979,84 с), QEMU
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

Архив GUI с исправлением подсказки F1 при прокрутке собран воспроизводимо (две одинаковые сборки),
содержит ровно один изменённый файл поставки `xgw/vpn_ui/xgw/window.py` и побайтно совпадает с
закреплённым кандидатом; перенос принятого `2e4124fd` точен. Из установленного префикса под X11
подтверждены оба новых сценария прокрутки (`scroll`, `clipped`) и три прежних (`window-resize`,
`window-deactivate`, `tooltip-text`): подсказка закрывается при смещении содержимого и смене контекста,
не показывается для полностью скрытой кнопки, вновь открывается внутри окна с сохранением фокуса и
закрывается по Esc; всего 171/171 проверок, временный префикс точно возвращён; замена и возврат
открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён (две попытки щелчка); гость
завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
