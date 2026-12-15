# ThinkCentre · P1 · Архив GUI с секциями Xray в журнале ротации

Сборка пакета Linux на базе принятого `0389d54f` с переносом принятого изменения `b368cd64`: сообщение
об отказе подготовки поколения перечисляет секции Xray, требующие перезапуска. Проверка установленного
префикса: `PACKED_GENERATIONS` 91/91 (включая сценарий с `policy` и `burstObservatory`), прежние
`PACKED_DECISION` 3/3 и `PACKED_RUNTIME` 30/30, GUI/FreePool/401/вход/подсказки/опрос — всего 163/163;
`CHECKS_RESTORE` PASS, `HANDOVER` PASS, `PACKED` PASS с штатным треем и точным возвратом; гость завершён
штатно (`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-xray-restart-sections-2026-12-15-fdc9174d` |
| SHA ТЗ (коммит публикации карточки) | `672ef8ba849285cac90d5f45225bf6e119b9a6eb` |
| Последний отчёт очереди | `2ae1fc6861c395d98be88786b551030b472915aa` — предок ТЗ |
| Кандидат | `fdc9174d2483a80666155da627ce7e69f665f896` |
| Родитель, предок бандла и прежняя поставка | `0389d54fdca732c3f5643252837d2f19637c04bf` — совпал (`candidate^`) |
| Принятый исходник сообщения и теста | `b368cd647a12cbe7338d7027d688104ce2a16d9a` — дифф по `singbox_generation.py` и `test_singbox_generations.py` пуст, перенос точный |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-xray-restart-sections-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `e3553b6962ec702c4036146f301728de8229dbc20fd65a966cd21f78a07a73a3` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e9ab17d40d630067e371d3a70a3be8cb7954fe0182edcbe23c8f6c2c3f7958a1` — сверен в хосте и госте |
| SHA-256 прежней поставки (`0389d54f`) | `35470528badea2a4a3309ac469acdfee5bd9001d35b6e2daae268c0e70a6c5fe` (2 184 683 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045` (2 184 711 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `c61be8a9-a4e8-4b3c-b7c1-e29deff74c3e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `0389d54f`; изменены ровно `src/xgw/apply/singbox_generation.py`, `tests/test_singbox_generations.py`; дифф с принятым `b368cd64` пуст; SHA-256 `candidate.tar` и прежнего архива сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата на ThinkCentre (20:11:48–20:12:23 UTC): 2 184 711 байт, `cmp` побайтно, SHA-256 `b44315ab…9045`; оба `.sha256` сверены |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 DAEMON_DELTA=1`: изменён ровно `xgw/src/xgw/apply/singbox_generation.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_GENERATIONS` | **PASS** | 91 passed, 0 failed, 0 errors, 0 skipped за 82,93 с; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_DECISION` | **PASS** | 3 passed, 0 skipped за 18,25 с — ожидание адреса проб, повторный скан, пауза подготовки и срочная заявка |
| `PACKED_RUNTIME` | **PASS** | 30 passed, 0 skipped за 0,41 с — чтение снимка закреплённым помощником из `snapshot-tools` |
| `PACKED_METRIC` | **PASS** | 5 passed, 0 skipped за 14,11 с — копирование показателей |
| `PACKED_POOL_QT` | **PASS** | 2 passed, 0 skipped за 7,73 с — FreePool во встроенном окне |
| `PACKED_POOL_DASHBOARD` | **PASS** | 2 passed, 0 skipped за 2,73 с — FreePool в окне Proton |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 3,06 с — очистка отчёта после 401 |
| `PACKED_LOGIN` | **PASS** | 1 passed, 0 skipped за 4,62 с — очистка снимка при показе входа |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 29,58 с — подсказки, фокус, навигация и график WAN |
| `PACKED_POLL` | **PASS** | 12 passed, 0 skipped за 0,48 с — опрос и порядки ответов при истечении сеанса |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~7,8 с |

Всего из установленного префикса выполнено 163 проверки (91 + 3 + 30 + 5 + 2 + 2 + 1 + 1 + 16 + 12);
пропусков и падений нет.

## Единственный изменённый файл и сценарий с двумя секциями

В поставке изменён ровно один файл — `src/xgw/apply/singbox_generation.py`: при непустом
`diff.restart_reasons` сообщение `ValueError` теперь формируется как
`«смена поколения потребовала бы перезапуска Xray: <секции через запятую>»`. Перенос из принятого
`b368cd64` точный; тест `tests/test_singbox_generations.py` в исходнике кандидата добавлен, но в
поставляемый архив не входит.

Сценарий `test_prepare_reports_restart_sections_before_starting_candidate` (синтетические данные)
пройден в `PACKED_GENERATIONS`:

| Проверка сценария | Результат |
| --- | --- |
| Изменяются `policy` и `burstObservatory` (частный адрес назначения) | сообщение — полный текст `смена поколения потребовала бы перезапуска Xray: секция policy, секция burstObservatory` |
| Частные значения в сообщении | отсутствуют |
| Вызовы Xray API | отсутствуют (`not w.api.calls`) |
| Запуск кандидата | не выполнялся (`not started`) |
| Незавершённое поколение | не создано (`not p.read(w.paths)["pending"]`) |

Импорты подтверждены драйвером как установленные: `xgw.apply.singbox_generation`, `xgw.apply.rotation`,
`xgw.daemon`, `xgw.gui.*` — из `opt/xgw/lib/xgw`; `vpn_ui.*` — из
`opt/xgw/lib/xgw/_desktop/vpn_ui`; `docs.helpers.install_code_runtime` — из закреплённого
`snapshot-tools` (отдельно от префикса). `IMPORTS=INSTALLED_PREFIX` подтверждён для всех десяти
запусков `PACKED_*`.

## Сборка, состав и импорты

Две сборки выполнены одной цепочкой инструментов на ThinkCentre; архивы совпали побайтно, SHA-256
`b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045`, 2 184 711 байт. Прежний архив
`0389d54f` сверен по SHA-256 `35470528…c5fe` в хосте и госте. В архиве 635 файлов; относительно
прежней поставки изменён только `xgw/src/xgw/apply/singbox_generation.py`; типы и режимы совпадают;
манифест распакованного архива совпал с манифестом закреплённого кандидата.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат / возврат | `BUILTIN_UPGRADE=PASS` (PID 1188 → 1239, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1239 → 1258, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат / возврат | `PROTON_UPGRADE=PASS` (PID 1278 → 1327, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1327 → 1352, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
20:32:11 UTC, `reboot: Power down` примерно через 7,8 с (метки ядра 957,78 → 965,59 с), QEMU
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

Архив GUI с секциями Xray собран воспроизводимо (две одинаковые сборки), содержит ровно один
изменённый файл поставки `src/xgw/apply/singbox_generation.py` и побайтно совпадает с закреплённым
кандидатом; перенос принятого `b368cd64` точен. Из установленного префикса подтверждены все 163
проверки, включая полный текст отказа с `policy` и `burstObservatory` без частных значений, вызовов
Xray API, запуска кандидата и незавершённого поколения; временный префикс точно возвращён; замена и
возврат открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён; гость завершён штатно
(`SHUTDOWN=PASS`). Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
