# ThinkCentre · P1 · Архив GUI с решением планировщика ротации

Сборка пакета Linux на базе принятого `b66c9e45` с публикацией решения ротации и его выводом в снимке,
проверка установленного префикса: сценарии демона, чтение снимка закреплённым помощником, копирование
показателей, FreePool в обоих окнах, 401, вход, подсказки/фокус/график, опрос, обновление при открытых
окнах, штатный трей и точный возврат. Итог — **`PASS`**: `BUILD` воспроизводим, `PAYLOAD` — ровно два
изменённых файла поставки, 72 проверки из префикса, `CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED`
PASS, гость завершён штатно (`SHUTDOWN=PASS`).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-rotation-decision-2026-12-15-0389d54f` |
| SHA ТЗ (коммит публикации карточки) | `f2c2b2ceee896068fc050fb40580aa69df22ac7b` |
| Последний отчёт очереди | `fbb884d52193132ada4d3efc8a580b65b9be21c1` — предок ТЗ |
| Кандидат | `0389d54fdca732c3f5643252837d2f19637c04bf` |
| Родитель, предок бандла и прежняя поставка | `b66c9e45b91d83d9fef7f67a8f7b3ac91715b1b3` — совпал (`candidate^`) |
| Принятый исходник решения ротации и помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` — дифф по `rotation.py`/`daemon.py` пуст; `patch-id` тестов `test_daemon.py` совпал |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-rotation-decision-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `202bc7abd1044c55c035b7f0aaf72d0f688c63c598b5d561dd02d0d740cdb8fb` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 прежней поставки | `a213d861ba410809688aa0c6297c138e10da2cd52482c80a6405bc51b41ff622` (2 183 980 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `35470528badea2a4a3309ac469acdfee5bd9001d35b6e2daae268c0e70a6c5fe` (2 184 683 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `4340fc8d-60e7-42c1-99a2-e1f06c556ab5` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = прежняя поставка; изменены ровно `src/xgw/apply/rotation.py`, `src/xgw/daemon.py`, `tests/test_daemon.py`; исходник решения совпал с принятым `a0706645`, `patch-id` тестов совпал; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (15:51:40–15:52:07 UTC): 2 184 683 байт, `cmp` побайтно, SHA-256 `35470528…c5fe`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 DAEMON_DELTA=2`: изменены ровно `xgw/src/xgw/apply/rotation.py` и `xgw/src/xgw/daemon.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 10,58 с — ожидание восстановления адреса проб, повторный скан, пауза подготовки и срочная заявка; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,29 с — чтение снимка закреплённым помощником из `snapshot-tools`, включая шесть случаев нового поля `decision`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 2,70 с — копирование показателей с клавиатуры и мышью |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 4,59 с — FreePool во встроенном окне |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 1,26 с — FreePool в окне Proton |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 0,65 с — очистка отчёта после 401 |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 2,04 с — очистка снимка при показе входа |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 9,50 с — подсказки, фокус, навигация и график WAN |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,31 с — опрос и шесть порядков ответов при истечении сеанса |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~3,6 с |

## Решение ротации в установленном коде

`PACKED_DECISION` (3 сценария) подтвердил поведение установленного демона и планировщика:

| Ситуация | Наблюдение |
| --- | --- |
| Ожидание восстановления адреса проб | при недоступном пробном адресе ручной скан не теряется: `scan_wait` = «Проверка запасных ждёт восстановления адреса проб.», решение `probe_target_unavailable`; после восстановления адреса скан продолжается |
| Повторный скан | устаревшие плановые сканы дают `rescan_requested`; на этом шаге замена не применяется, после повторного скана замена выполняется |
| Пауза после ошибки подготовки и срочная заявка | на 59-й секунде `DEGRADED` — `prepare_retry_wait`, сборка не заказана; при `ALL_DEAD` на 59-й секунде — `request_submitted` и срочная заявка (`urgent=True`); на 60-й секунде `DEGRADED` — `request_submitted` и обычная заявка |

Перечень кодов `RotationDecision`: `not_evaluated`, `changed_config`, `probe_target_unavailable`,
`probe_diagnostics_pending`, `xray_unavailable`, `provider_unavailable`, `state_not_eligible`,
`prepare_retry_wait`, `inventory_missing`, `no_targets`, `members_unmapped`, `reserve_grace`, `no_plan`,
`rescan_requested`, `request_submitted`.

`PACKED_RUNTIME` (30 сценариев) подтвердил чтение снимка закреплённым помощником
(`docs/helpers/install_code_runtime.py` из `snapshot-tools`) с импортами `xgw`/`vpn_ui` из
установленного префикса: поле `rotation.decision` публикуется только для свежего снимка с
`watchdog.phase=complete` и только для допустимого кода из перечня `RotationDecision` (15 значений);
старый снимок без поля, промежуточный снимок (`checks`), несвежие данные и произвольная строка/список
дают `decision=null`. Прежний `gui-snapshot` без `--include-rotation` поле `rotation` не содержит.
Остальные 39 проверок охватывают копирование показателей, FreePool (оба окна), 401, вход,
подсказки/фокус/график WAN и опрос.

## Сборка, состав и импорты

Две сборки из распакованного `candidate.tar` выполнены одной цепочкой инструментов на ThinkCentre;
архивы совпали побайтно, SHA-256 `35470528badea2a4a3309ac469acdfee5bd9001d35b6e2daae268c0e70a6c5fe`,
2 184 683 байт. Прежний архив `b66c9e45` сверен по SHA-256 `a213d861…ff622` в хосте и госте; тот же
SHA-256 проверен на прежнем архиве в госте и в `sources.sha256`.

В архиве 635 файлов; относительно прежней поставки изменены ровно два файла исполнения
`xgw/src/xgw/apply/rotation.py` и `xgw/src/xgw/daemon.py`; типы и режимы файлов совпадают. Манифест
распакованного архива совпал с манифестом закреплённого кандидата. Тесты копировались отдельно от
checkout; драйвер подтвердил импорты из установленного префикса:

- `xgw.daemon`, `xgw.apply.rotation`, `xgw.gui.app`, `xgw.gui.client`, `xgw.gui.listing`, `xgw.gui.pages`,
  `xgw.gui.traffic`, `xgw.gui.window` — из `opt/xgw/lib/xgw`;
- `vpn_ui.theme.qss_builder`, `vpn_ui.xgw.backend`, `vpn_ui.xgw.panels`, `vpn_ui.xgw.sidebar`,
  `vpn_ui.xgw.window` — из `opt/xgw/lib/xgw/_desktop/vpn_ui`;
- `docs.helpers.install_code_runtime` — из закреплённого `snapshot-tools` (отдельно от установленного
  префикса; проверено утверждением драйвера).

`IMPORTS=INSTALLED_PREFIX` подтверждён для всех девяти запусков `PACKED_*`.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат | `BUILTIN_UPGRADE=PASS` (PID 1169 → 1201, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1201 → 1222, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат | `PROTON_UPGRADE=PASS` (PID 1239 → 1284, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1284 → 1298, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0`; средний щелчок активировал окно с первой попытки |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
16:05:28 UTC, `reboot: Power down` примерно через 3,6 с (метки ядра 590,01 → 593,65 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 3000 с не сработал.

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она и зависимости `trayer`, `xdotool`, `libxcb-cursor0`,
`libxcb-xinerama0`, `x11-utils`, `xauth`, `dbus-x11` установлены из подписанных репозиториев Ubuntu
только внутри одноразовой копии с сетевым адаптером (`APT_RC=0`), после чего копия выключена и
измеримый прогон выполнен без адаптера. Измеримый гость завершён штатно одним `systemctl poweroff`.
Сборка выполнялась на ThinkCentre обычным пользователем во временном каталоге. Рабочий шлюз в
проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов те же, что до
проверки, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Одноразовые
диски, `seed.iso`, временные каталоги и рабочий префикс удалены; логи и JUnit сохранены локально.

## Вывод

Архив GUI с решением планировщика ротации собран воспроизводимо (две одинаковые сборки), содержит
ровно два изменённых файла исполнения и побайтно совпадает с закреплённым кандидатом. Из установленного
префикса подтверждены коды решения ротации (ожидание адреса проб, повторный скан, пауза подготовки,
срочная и обычная заявка на сборку), чтение снимка закреплённым помощником (включая `decision=null`
для старого/промежуточного/несвежего снимка) и все 72 проверки; временный префикс точно возвращён;
замена и возврат открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён; гость
завершён штатно (`SHUTDOWN=PASS`). Кандидат `0389d54f` готов к дальнейшей приёмке.
