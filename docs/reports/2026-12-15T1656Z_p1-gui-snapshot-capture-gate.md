# ThinkCentre · P1 · Допуск GUI по состоянию перехвата и перезапуска

Проверка двух чтений готовности (`gui-snapshot` и `rotation-snapshot`): снимок со статусом `HEALTHY`
пригоден для рабочего окна только при включённом и подключённом перехвате и явном
`pending_restart=false`. Отличия от родителя проверены на синтетических снимках в одноразовой Ubuntu
24.04 VM, затем снято актуальное состояние ThinkCentre только чтениями. Итог — **`PASS`**:
`PARENT` воспроизводит 14 отказов, `SNAPSHOT` 44/44, `WINDOW` 47/47; оба чтения хоста свежие, но
`ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5). На этом проходе **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-snapshot-capture-gate-2026-12-15-8b597332` |
| SHA ТЗ (коммит публикации карточки) | `45ae78fcf4ec06c1cd55053bd99bcae9c0ece06f` |
| Последний отчёт очереди | `39d980bbee62f1343f0190caf277fcfa2a144278` — предок ТЗ |
| Кандидат | `8b597332f2c07c2ff3abafca89dba40b81c8cb0e` |
| Родитель и предок бандла | `cf96628b9c980c8ba0bec8fee519c142a638cc38` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-snapshot-capture-gate-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `7bbfbe7beeff62391ba5a30c34e35853a10f48ed84a82d1d775c0c7a68a2dafd` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 snapshot-tools.tar | `0cff8d35351da7c3ab7800c16e3a29d417b5c78077be9c39b78578da426a7956` — сверен на хосте и в госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/install_code_runtime.py`, `tests/test_install_code_runtime.py`; SHA-256 `snapshot-tools.tar` совпал; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `PARENT` | **PASS** | родительский код с тестами кандидата (`-k requires_connected_capture_and_known_restart_state`): 14 failed, 0 errors, 0 skipped, 30 deselected за 3,01 с; 12 отказов — расхождение кода выхода (`assert 0 == 1`), 2 — расхождение причины для `"false"` (`XGW_RESTART_PENDING` вместо `XGW_RESTART_STATE_UNKNOWN`); ошибок импорта и сбоев фикстур нет |
| `SNAPSHOT` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 1,96 с (`tests/test_install_code_runtime.py`) |
| `WINDOW` | **PASS** | 47 passed, 0 failed, 0 errors, 0 skipped за 5,07 с (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `HOST` | **PASS (чтения выполнены; готовность не подтверждена)** | `gui-snapshot` RC=1, `rotation-snapshot` RC=1; оба `ready=false`, `XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`, снимки свежие |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`), явного согласования владельцем нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~13,9 с |

## Допуск по перехвату и состоянию перезапуска

Новый помощник добавляет два условия к прежним:

| Условие | Причина отказа | Когда срабатывает |
| --- | --- | --- |
| Перехват подключён | `XGW_CAPTURE_NOT_CONNECTED` | `capture.mode=on`, но `capture.lifecycle` не `connected` (`blocked`, `connecting`, отсутствует) |
| Состояние перезапуска известно | `XGW_RESTART_STATE_UNKNOWN` | `pending_restart` отсутствует, `null`, число `0` или строка `"false"` — то есть не булево значение |
| Прежнее: перехват включён | `XGW_CAPTURE_NOT_ON` | `capture.mode != on` (сохранено) |
| Прежнее: перезапуск ожидается | `XGW_RESTART_PENDING` | `pending_restart is True` (сохранено) |

Снимок `ready=true` только при свежести, `daemon=true`, `state=HEALTHY`, `xray.ok=true`,
`capture.mode=on` и `capture.lifecycle=connected`, а также `pending_restart` строго булевом и не
`True`. При любом ином сочетании возвращается `ready=false` и код 1, а в `reasons` перечисляются
соответствующие причины. Родитель на тех же данных возвращал `ready=true` и код 0 для `blocked`,
`connecting`, отсутствующего `lifecycle`, отсутствующего/`null`/числового `pending_restart` (12
случаев по двум командам), а для строки `"false"` сообщал `XGW_RESTART_PENDING` вместо
`XGW_RESTART_STATE_UNKNOWN` — всего 14 расхождений, без ошибок импорта и фикстур. Прежние причины
`XGW_CAPTURE_NOT_ON` и `XGW_RESTART_PENDING` в соответствующих случаях сохранены.

## Два чтения ThinkCentre

`snapshot-tools.tar` сверен по SHA-256 и распакован в отдельный пользовательский каталог; обе команды
запущены с импортами из него. Сырой статус, приватные пути и параметры шлюза в отчёт не передаются —
только поля помощника. Состояние между вызовами не менялось: оба чтения дали `DEGRADED`.

| Чтение | Код | `ready` | `state` | Причина | Возраст | Свежесть | Участники / запасные |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `gui-snapshot` | 1 | `false` | `DEGRADED` | `XGW_GATEWAY_NOT_HEALTHY` | 1,6 с | `fresh` | `alive=2`, `dead=3`, `unmeasured=0`; запасные 42 из 74 |
| `rotation-snapshot` | 1 | `false` | `DEGRADED` | `XGW_GATEWAY_NOT_HEALTHY` | 2,5 с | `fresh` | `alive=2`, `dead=3`, `unmeasured=0`; запасные 42 из 74 |

Оба чтения свежие, но не готовы по единственной причине — `XGW_GATEWAY_NOT_HEALTHY`
(`state=DEGRADED`). Условия по перехвату и состоянию перезапуска на текущем снимке не сработали: в
`reasons` нет ни `XGW_CAPTURE_NOT_ON`/`XGW_CAPTURE_NOT_CONNECTED`, ни `XGW_RESTART_PENDING`/
`XGW_RESTART_STATE_UNKNOWN`. Дополнительно `rotation-snapshot` показал: `decision=null` (ожидаемо для
действующей ревизии `1914cda3`, присылающей свежий завершённый снимок без
`selection.rotation_decision`), `assembly_state=idle`, `assembly_outcome=null`,
`last_rotation_age_s=null`, `dead_member_ages_known=3`, `oldest_dead_s=369648,1`,
`newest_dead_s=369648,1`, `eligible_paths=32`, `other_eligible_paths=32`, `eligible_spares=40`,
`watchdog_phase=complete`, `replacement_unavailable_reported=false`. Допуск будущего окна сверяется по
одному снимку; на этом проходе зафиксировано **`APPLY=SKIPPED`** при любом состоянии шлюза.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
16:53:02 UTC, `reboot: Power down` примерно через 13,9 с (метки ядра 51,75 → 65,63 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; архивы передавались локальным диском. На ThinkCentre выполнялись
только чтения снимков и состояния служб; установка, остановка демона и перезапуск Xray не
выполнялись. Шлюз не менялся: контрольные суммы его конфигурационных файлов те же, что до проверки,
службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Одноразовые диски,
`seed.iso` и временные каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `8b597332` ужесточает допуск GUI: `HEALTHY`-снимок готов только при включённом и подключённом
перехвате и явном булевом `pending_restart=false`; новые причины `XGW_CAPTURE_NOT_CONNECTED` и
`XGW_RESTART_STATE_UNKNOWN` работают в обеих командах, прежние причины сохранены. Родитель
воспроизводит 14 расхождений (12 по коду выхода и 2 по причине), кандидат проходит `SNAPSHOT` 44/44 и
`WINDOW` 47/47. Актуальные чтения ThinkCentre свежие, но не готовы из-за `XGW_GATEWAY_NOT_HEALTHY`
(`DEGRADED`, 2 из 5); `rotation.decision=null` ожидаемо для ревизии `1914cda3`; `APPLY=SKIPPED` —
для окна нужны свежий `HEALTHY`, согласование владельцем и сверка по одному снимку перед ним.
