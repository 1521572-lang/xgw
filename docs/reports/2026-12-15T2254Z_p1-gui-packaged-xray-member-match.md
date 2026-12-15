# ThinkCentre · P1 · Архив GUI с сопоставлением участников Xray по стране тега

Сборка пакета Linux на базе принятого `fdc9174d` с переносом принятого сопоставления участников по коду
страны из тега (`7e350aa8`). Проверка установленного префикса: `PACKED_GENERATIONS` **94/94**, включая
три новых сценария `test_preview_and_direct_bridge_use_member_tag_country` (единственное совпадение по
стране, совпадающая страна, неизвестная страна), прежние группы — всего **166/166**; `CHECKS_RESTORE`
PASS, `HANDOVER` PASS, `PACKED` PASS с треем и точным возвратом; гость завершён штатно
(`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-xray-member-match-2026-12-16-08330aec` |
| SHA ТЗ (коммит публикации карточки) | `51bab10f3e682a7cf54887174ba380d7170cb6ab` |
| Последний отчёт очереди | `dcf6e7e66b50ed6742314087b7d3aea5da92a5e1` — предок ТЗ |
| Кандидат | `08330aecd80fcb8dd329af51f1bc7eceef9adcd3` |
| Родитель, предок бандла и прежняя поставка | `fdc9174d2483a80666155da627ce7e69f665f896` — совпал (`candidate^`) |
| Принятый исходник сопоставления | `7e350aa8534ac45151d7d4a2608a1028169c0855` — `src/xgw/engine.py` побайтно совпал |
| Исходник проверок CLI и прямого выбора | `917f1a25dacca661eabdc3871fa3edfb9c955822` — `patch-id` тестов `test_singbox_generations.py` совпал |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-xray-member-match-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `78c57b78307db0db25eb5c1c78438d758f3cf92935a13ebd279293262127852a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e61a0acfe01cd971f814664212740d49b1faf233f4d0dfc83290e970b4a5572c` — сверен в хосте и госте |
| SHA-256 прежней поставки (`fdc9174d`) | `b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045` (2 184 711 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `25ae1350b9b46410f2b74f5c8be45b072a54cbc64d5d39295fec9f24850d17c2` (2 185 082 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `d4d73a3d-1d74-4a04-b28e-a6983e6be179` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `fdc9174d`; изменены ровно `src/xgw/engine.py`, `tests/test_singbox_generations.py`; `engine.py` совпал с `7e350aa8`, `patch-id` тестов совпал с `917f1a25`; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (22:32:01–22:32:35 UTC): 2 185 082 байт, `cmp` побайтно, SHA-256 `25ae1350…17c2`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 DAEMON_DELTA=1`: изменён ровно `xgw/src/xgw/engine.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_GENERATIONS` | **PASS** | 94 passed, 0 failed, 0 errors, 0 skipped за 74,65 с; три новых сценария и сценарий секций перезапуска пройдены; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 13,23 с |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,41 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 17,90 с |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 9,73 с |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 4,03 с |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 2,25 с |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 4,11 с |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 51,05 с |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,42 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~9,2 с |

Всего из установленного префикса выполнено 166 проверок (94 + 3 + 30 + 5 + 2 + 2 + 1 + 1 + 16 + 12);
пропусков и падений нет.

## Единственный изменённый файл и три новых сценария

В поставке изменён ровно один файл — `src/xgw/engine.py`: сопоставление участников при совпадении
краткого префикса использует код страны из тега; при нескольких совпадениях страны всех вариантов
должны быть известны, а совпадение со страной тега — единственным. Перенос из принятого `7e350aa8`
точен; тест `tests/test_singbox_generations.py` в исходнике кандидата добавлен, но в поставляемый
архив не входит.

| Сценарий `test_preview_and_direct_bridge_use_member_tag_country` | Обычный `singbox preview` | Прямой выбор моста |
| --- | --- | --- |
| `unique-tag-country` (два известных кода страны, единственное совпадение по стране тега) | `reason=no_active_bridge`, `bridge_admission`: `total=1`, `unresolved=0`, `eligible_dual=1`, `prepared=1`; поля `bridge_unresolved_reasons` нет (прежний JSON) | выбран один кандидат |
| `same-country` (совпадающая страна) | `total=1`, `unresolved=1`, `eligible_dual=0`, `prepared=0`; `bridge_unresolved_reasons` отсутствует | кандидатов нет |
| `unknown-country` (страна неизвестна) | `total=1`, `unresolved=1`, `eligible_dual=0`, `prepared=0`; `bridge_unresolved_reasons` отсутствует | кандидатов нет |

Частные имена, префиксы, порты и адреса в выводе отсутствуют; вызовов Xray API нет. Выбор по имени
согласуется с принятой проверкой `7e350aa8` (в её тестах поля `endpoint_country` дают обратный
результат); при одинаковой/неизвестной стране неоднозначность сохраняется. Прежний формат обычного `singbox preview` (без нового поля) и выбор
мостов сохранены; сценарий с секциями перезапуска (`test_prepare_reports_restart_sections_before_starting_candidate`)
по-прежнему проходит.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`25ae1350b9b46410f2b74f5c8be45b072a54cbc64d5d39295fec9f24850d17c2`, 2 185 082 байт. Прежний архив
`fdc9174d` сверен по SHA-256 `b44315ab…9045` в хосте и госте. В архиве 635 файлов; относительно прежней
поставки изменён только `xgw/src/xgw/engine.py`; типы и режимы совпадают; манифест распакованного
архива совпал с манифестом закреплённого кандидата. Драйвер подтвердил импорты из установленного
префикса: `xgw.engine`, `xgw.daemon`, `xgw.apply.rotation`, `xgw.apply.singbox_generation`, `xgw.gui.*`
— из `opt/xgw/lib/xgw`; `vpn_ui.*` — из `opt/xgw/lib/xgw/_desktop/vpn_ui`;
`docs.helpers.install_code_runtime` — из закреплённого `snapshot-tools`. `IMPORTS=INSTALLED_PREFIX`
подтверждён для всех десяти запусков `PACKED_*`.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1203 → 1248, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1248 → 1266, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1286 → 1341, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1341 → 1361, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`; в логе `trayer` отмечена безвредная X-ошибка `BadWindow (invalid Window parameter)`; `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` — на итог не повлияла |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
22:52:18 UTC, `reboot: Power down` примерно через 9,2 с (метки ядра 936,77 → 945,99 с), QEMU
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

Архив GUI с сопоставлением участников Xray по стране тега собран воспроизводимо (две одинаковые
сборки), содержит ровно один изменённый файл поставки `src/xgw/engine.py` и побайтно совпадает с
закреплённым кандидатом; перенос принятого `7e350aa8` точен. Из установленного префикса подтверждены все
166 проверок, включая три новых сценария выбора по стране (единственное совпадение, совпадающая страна,
неизвестная страна), прежний JSON `singbox preview` и выбор прямого моста; временный префикс точно
возвращён; замена и возврат открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён
(безвредная X-ошибка `trayer` на итог не повлияла); гость завершён штатно (`SHUTDOWN=PASS`). Рабочий
шлюз не затронут — **`APPLY=SKIPPED`**.
