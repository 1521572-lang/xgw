# ThinkCentre · P1 · Причины несопоставленных участников Xray

Проверка новой сводки `bridge_unresolved_reasons` в автоматической проекции: почему участники Xray не
сопоставились с локальным инвентарём. В одноразовой Ubuntu 24.04 VM подтверждены `PROJECTION` 67/67,
`GENERATIONS` 92/92, `DIFF` 12/12, `RUNTIME` 44/44; на родителе — 2 ожидаемых расхождения из-за
отсутствующего поля. Свежий расчёт на ThinkCentre: `bridge_admission` — 5 участников, 5 несопоставлено,
причины — 3 отсутствующих совпадения и 2 неоднозначных совпадения (сумма 5), возможных API-замен — 2,
подготовленных прямых мостов — 0. Снимок свежий, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY`
(`DEGRADED`, 2 из 5). **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-bridge-member-resolution-2026-12-16-fb8cedb0` |
| SHA отчёта (последний отчёт очереди) | `5ef5a3e71e92c9d22ab46ba6fe1ef0ea665c755c` — предок ТЗ |
| SHA ТЗ (коммит публикации карточки) | `c37bcb6b4eb495713662927262f38e1c0c9cb485` |
| Кандидат диагностики | `fb8cedb0457931951162caedc6a1dd7712399de5` |
| Родитель и предок бандла | `a758579e471bb84eb6dc890c263bb73e039b8280` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-bridge-member-resolution-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `9c25a04ee9997e2d3f1016e7b92d803c6e9767861d26180fd448cbf7ce72b5c3` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e12b078949e3167f4fbb3eb60b740521ff267ccaff65c4ec572278992236cf1e` — сверен на хосте и в госте |
| SHA-256 parent.tar | `7019a78f91b599eed189e7c3604c1396275fb0b89a94704ad7972509e8de8b65` — сверен в госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2; QEMU 8.2.2, `qemu-img` 2.12.0 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/xray_restart_sections.py`, `src/xgw/engine.py`, `tests/test_xray_restart_sections.py`; SHA-256 `candidate.tar` и `parent.tar` сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `PARENT` | **PASS** | родительский код с тестами кандидата (`-k 'reports_unresolved_member_counts or rejects_spare_port_missing_from_singbox'`): 2 failed, 0 errors, 0 skipped, 66 deselected за 4,28 с; оба — `KeyError: 'bridge_unresolved_reasons'`, ожидаемое отсутствие нового поля; ошибок импорта и фикстур нет |
| `PROJECTION` | **PASS** | 67 passed, 0 failed, 0 errors, 0 skipped за 4,55 с; 1 deselected (`test_xray_check_accepts`, предыдущая репетиция) |
| `GENERATIONS` | **PASS** | 92 passed, 0 failed, 0 errors, 0 skipped за 85,12 с; прежний формат `singbox preview` и выбор мостов сохранены |
| `DIFF` | **PASS** | 12 passed, 0 failed, 0 errors, 0 skipped за 2,89 с (`tests/test_diff.py`) |
| `RUNTIME` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 3,12 с (`tests/test_install_code_runtime.py`) |
| `HOST_PLAN` | **PASS** | `HOST_PLAN=READ RC=0`; `INPUTS_CHANGED` не возник; прямое чтение обычным пользователем не прошло по доступу, повторено через ранее разрешённый `sudo -n`; запуск демона до и после чтений совпал |
| `SNAPSHOT` | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=13,2` |
| `INVOCATION` | **PASS** | `InvocationID` до и после чтений совпал; снимок и план относятся к одному запуску; идентификатор сохранён локально и в отчёт не передаётся |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); конфигурация, ротация и службы не менялись |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~7,7 с |

## Новая сводка причин

В автоматической проекции (`--automatic-rotation-preflight`) в блок `admission` добавлено поле
`bridge_unresolved_reasons` с тремя фиксированными счётчиками:

- `duplicate_applied_prefix` — каждый участник с повторяющимся префиксом учитывается один раз;
- `missing_inventory_match` — участник без совпадений в инвентаре;
- `ambiguous_inventory_prefix` — участник с несколькими совпадениями в инвентаре.

Сумма трёх счётчиков равна `bridge_admission.unresolved`. Запись запасного сервера в счётчик
участников не входит. При недоступном/нечитаемом инвентаре поле равно `null` (и `bridge_admission`
тоже `null`); если сводка запрошена без нового режима, поле не выводится и прежний формат ответа
сохраняется. Имена, префиксы, параметры серверов и порты в JSON не попадают.

| Сценарий в VM | Результат |
| --- | --- |
| Пять участников: два с повторяющимся префиксом, два без совпадений, один с неоднозначным совпадением | `duplicate_applied_prefix=2`, `missing_inventory_match=2`, `ambiguous_inventory_prefix=1`; сумма 5 = `unresolved`; `total=5`, `eligible_dual=0`, `prepared=0` |
| Запись запасного сервера | в счётчик участников не входит; частные имена/префиксы/порты в выводе отсутствуют |
| Инвентарь недоступен | `bridge_unresolved_reasons=null`, `bridge_admission=null` |
| Обычный `singbox preview` / выбор мостов | прежний формат без нового поля; `GENERATIONS` 92/92 |

## Свежий расчёт на ThinkCentre

`HOST_PLAN=READ RC=0`; код `INPUTS_CHANGED` не наблюдался. Прямое чтение применённых файлов обычным
пользователем не прошло по доступу; то же чтение повторено через ранее разрешённый `sudo -n` и
завершилось успешно — это отказ доступа, а не `INPUTS_CHANGED`. Частные имена, префиксы, параметры
серверов и файлы инвентаря в отчёт не передавались.

| Поле плана (свежие входы) | Значение |
| --- | --- |
| `bridge_admission` | `total=5`, `unresolved=5`, `eligible_dual=0`, `prepared=0` |
| `bridge_unresolved_reasons` | `duplicate_applied_prefix=0`, `missing_inventory_match=3`, `ambiguous_inventory_prefix=2`; сумма 3 + 2 + 0 = 5 = `unresolved` |
| Инвентарь подписок | `xray=64`, `dual=29`, `disabled=9`, `singbox=0`, `pinned_xray=0`, `filtered=0`; `core_mode=auto` (инвентарь доступен, данные есть) |
| Возможные API-замены после согласования (`automatic_rotation.api_outbound_replacements`) | 2 |
| Подготовленные прямые мосты (`bridge_admission.prepared`) | 0 |
| Автоматический план | `reason=null`; `baseline_restart_reasons` — `секция metrics`, `основные inbounds`, `основные outbounds`; `reconciled_restart_reasons=[]`; `candidate_ports_disjoint=true`; `bridge_ports=2`, `configured_bridge_ports=119` |
| Ручной план / сверка | `rotation.reason=no_active_bridge`; `reconcile.state=staged`, `capture.state=sniffing_staged`, `capture_change_required=false`, метрики `tcp` → `unix` |

Сумма причин сходится с общим `unresolved=5`: все пять применённых участников не сопоставлены —
3 без совпадения в инвентаре и 2 с неоднозначным совпадением; повторов префикса нет. Это согласуется с
прежним значением **5 из 5**; при этом возможных API-замен — 2, а подготовленных прямых мостов — 0.
Инвентарь доступен, поэтому поле причин заполнено, а не `null`. Причины касаются сопоставления
участников с инвентарём, а не секций перезапуска: `baseline_restart_reasons` прежние,
`reconciled_restart_reasons` пуст, ручной план — `no_active_bridge`.

## Снимок ротации и наблюдаемое состояние

`rotation-snapshot` (код 1): `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`,
снимок свежий (`snapshot_age_s=13,2`), отвечают 2 из 5 участников (`alive=2`, `dead=3`,
`unmeasured=0`), запасные 45 из 74. Поля ротации: `decision=null` (ожидаемо для установленной
`1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`,
`dead_member_ages_known=3`, `oldest_dead_s=386 423,4`, `newest_dead_s=386 423,4` (≈4 сут 11 ч 20 мин),
`eligible_paths=34`, `other_eligible_paths=34`, `eligible_spares=43`, `watchdog_phase=complete`,
`replacement_unavailable_reported=false`.

Снимок и план сняты при неизменном `InvocationID`, поэтому сопоставимы. Наблюдаемый `DEGRADED`
(2 из 5) согласуется с прежним снимком и не связан с оставшимися причинами перезапуска: сборка
`idle`, `last_rotation_age_s=null`; несопоставленные участники объясняют, почему при 2 возможных
API-заменах подготовленных прямых мостов нет (`prepared=0`). Применение не выполнялось.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
21:34:52 UTC, `reboot: Power down` примерно через 7,7 с (метки ядра 177,69 → 185,39 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; кандидат и родитель передавались локальным диском. На ThinkCentre
выполнялись только чтения снимка, плана и состояния служб; конфигурация не менялась, ротация не
запускалась, службы не перезапускались. Шлюз не менялся: контрольные суммы его конфигурационных
файлов те же, что до проверки, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков
нет. Исходные конфигурации, имена и префиксы серверов, файлы инвентаря, идентификаторы запуска и
параметры шлюза сохранены локально и в отчёт не передавались. Одноразовые диски, `seed.iso` и
временные каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `fb8cedb0` добавляет в автоматическую проекцию сводку причин несопоставленных участников:
`duplicate_applied_prefix`, `missing_inventory_match`, `ambiguous_inventory_prefix`; их сумма равна
`bridge_admission.unresolved`, запасной сервер в участники не входит, при недоступном инвентаре поле
равно `null`, прежний формат без нового режима сохранён. Синтетический сценарий с пятью участниками
даёт 2 повтора, 2 отсутствующих совпадения и 1 неоднозначное совпадение; родитель падает на двух
сценариях из-за отсутствующего поля (`KeyError`). Полные группы `PROJECTION` 67/67, `GENERATIONS` 92/92,
`DIFF` 12/12, `RUNTIME` 44/44 проходят. Свежий расчёт ThinkCentre: 5 из 5 несопоставлены — 3 без
совпадения и 2 неоднозначных, сумма совпадает с `unresolved`; возможных API-замен 2, подготовленных
прямых мостов 0; снимок свежий, но `DEGRADED` (2 из 5). **`APPLY=SKIPPED`**.
