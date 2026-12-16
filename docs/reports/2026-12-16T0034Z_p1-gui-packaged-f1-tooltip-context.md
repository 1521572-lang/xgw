# ThinkCentre · P1 · Архив GUI с исправленным закрытием подсказки F1

Сборка пакета Linux на базе принятого `08330aec` с переносом исправления закрытия подсказки F1
(`e0b37e88`): `XgwWindow.event()` обрабатывает `WindowDeactivate`, скрывая подсказку. Проверка
установленного префикса: `PACKED_F1_CONTEXT` **3/3** (все три сценария под X11), прежние группы — всего
**169/169**; `CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с чистым треем и точным возвратом;
гость завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-f1-tooltip-context-2026-12-16-0545dfb1` |
| SHA ТЗ (коммит публикации карточки) | `d994b14693e3c11f9c3faa846ec8da836a5152c9` |
| Последний отчёт очереди | `df317774f921c671b5ff9ae4eb2802f64636e15a` — предок ТЗ |
| Кандидат | `0545dfb10bebaa55252e958868f0169d676a4798` |
| Родитель, предок бандла и прежняя поставка | `08330aecd80fcb8dd329af51f1bc7eceef9adcd3` — совпал (`candidate^`) |
| Принятый исходник исправления и сценариев F1 | `e0b37e881c6fd5889c900ceef8589adf3b6534d5` — дифф по `tests/test_vpn_ui_dashboard.py` и `vpn_ui/xgw/window.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-f1-tooltip-context-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `4935da08d2a442bb9aef2d4f0b7a9bbd2ac2d62d2ee528f22076f222ed0c626a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `97a4e5ae5e5042576e2bd8afe0ed01ed8fda03189e7c3e21c60f4b202a7240bd` — сверен в хосте и госте |
| SHA-256 прежней поставки (`08330aec`) | `25ae1350b9b46410f2b74f5c8be45b072a54cbc64d5d39295fec9f24850d17c2` (2 185 082 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `b9115e57770d5830e47e2693fa2296cabe51060ddda2c104f9d3fc17f34635c7` (2 185 238 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `a397356a-479c-44be-9275-5574b24987dc` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `08330aec`; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/window.py`; дифф с принятым `e0b37e88` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (00:11:41–00:12:22 UTC): 2 185 238 байт, `cmp` побайтно, SHA-256 `b9115e57…35c7`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 GUI_DELTA=1`: изменён ровно `xgw/vpn_ui/xgw/window.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_F1_CONTEXT` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 12,67 с в Xvfb/D-Bus (xcb): `window-resize`, `window-deactivate`, `tooltip-text`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 skipped за 79,27 с; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 15,12 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,48 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 12,90 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 8,98 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 5,01 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 2,94 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 3,38 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 36,92 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,62 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~6,6 с |

Всего из установленного префикса выполнено 169 проверок (3 + 94 + 3 + 30 + 5 + 2 + 2 + 1 + 1 + 16 + 12);
пропусков и падений нет.

## Единственный изменённый файл и три сценария F1

В поставке изменён ровно один файл — `xgw/vpn_ui/xgw/window.py`: `XgwWindow.event()` при
`QEvent.Type.WindowDeactivate` вызывает `_hide_control_help()` и передаёт событие базовому обработчику
(`return super().event(event)`); `changeEvent` сохраняет обработку `WindowStateChange`. Перенос из
принятого `e0b37e88` точный; тест `tests/test_vpn_ui_dashboard.py` в исходнике кандидата добавлен, но в
поставляемый архив не входит.

| Сценарий `test_f1_closes_help_when_geometry_or_content_changes` (под X11, установленный префикс) | Результат |
| --- | --- |
| `window-resize` | **PASS**: подсказка закрывается при изменении размера; фокус остаётся на показателе; повторный F1 открывает актуальный текст, подсказка целиком внутри окна; Esc закрывает |
| `window-deactivate` | **PASS**: подсказка закрывается при `WindowDeactivate`; после повторной активации фокус возвращается показателю; F1 открывает подсказку с текущим текстом внутри окна; Esc закрывает |
| `tooltip-text` | **PASS**: подсказка закрывается при изменении текста; фокус остаётся на показателе; F1 открывает новый текст внутри окна; Esc закрывает |

Частные значения и имена в проверках не используются; подсказка открывается в пределах окна
(`window.rect().contains(tip.geometry())`). Импорты подтверждены драйвером как установленные:
`xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`, `xgw.apply.singbox_generation`, `xgw.gui.*` — из
`opt/xgw/lib/xgw`; `vpn_ui.*` — из `opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime`
— из закреплённого `snapshot-tools`. `IMPORTS=INSTALLED_PREFIX` подтверждён для всех одиннадцати
запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`b9115e57770d5830e47e2693fa2296cabe51060ddda2c104f9d3fc17f34635c7`, 2 185 238 байт. Прежний архив
`08330aec` сверен по SHA-256 `25ae1350…17c2` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/vpn_ui/xgw/window.py`; типы и режимы совпадают; манифест распакованного
архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1195 → 1264, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1264 → 1281, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1326 → 1381, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1381 → 1401, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0`; X-ошибок `trayer` в этом прогоне не было |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
00:32:55 UTC, `reboot: Power down` примерно через 6,6 с (метки ядра 972,24 → 978,83 с), QEMU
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

Архив GUI с исправленным закрытием подсказки F1 собран воспроизводимо (две одинаковые сборки), содержит
ровно один изменённый файл поставки `xgw/vpn_ui/xgw/window.py` и побайтно совпадает с закреплённым
кандидатом; перенос принятого `e0b37e88` точен. Из установленного префикса под X11 подтверждены все три
сценария закрытия подсказки (изменение размера, деактивация окна с повторной активацией, изменение
текста), повторное открытие внутри окна, сохранение фокуса и закрытие по Esc; всего 169/169 проверок,
временный префикс точно возвращён; замена и возврат открытого окна работают для BUILTIN и PROTON;
штатный трей подтверждён; гость завершён штатно (`SHUTDOWN=PASS`). Рабочий шлюз не затронут —
**`APPLY=SKIPPED`**.
