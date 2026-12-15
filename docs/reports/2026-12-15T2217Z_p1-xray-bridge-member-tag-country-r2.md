# ThinkCentre · P1 · Повтор проверки сопоставления участников Xray при совпадении префиксов

Повторная приёмка после исправления тестовой фикстуры: сценарий теперь оставляет только проверяемого
участника, реализация сопоставления по коду страны не менялась относительно первого прохода
(`2faf437c`). Итог — **`PASS`**: контрольная ревизия до изменения сопоставления даёт ровно 1
ожидаемый отказ из 4 (`unique-tag-country`), кандидат — `PROJECTION` 71/71, `GENERATIONS` 92/92,
`DIFF` 12/12, `RUNTIME` 44/44; свежий план ThinkCentre подтверждает 2 сопоставленных участника и 3 без
совпадений; гость завершён штатно (`SHUTDOWN=PASS`). Снимок свежий, но `ready=false` из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-bridge-member-tag-country-r2-2026-12-16-7e350aa8` |
| SHA отчёта (последний отчёт очереди) | `7db22bbc32bf7a59e1533e70209b25599086a49b` — предок ТЗ |
| SHA ТЗ (коммит публикации карточки) | `cd9bebfe219e7403457a49aac843437a41e5d475` |
| Кандидат диагностики | `7e350aa8534ac45151d7d4a2608a1028169c0855` |
| Родитель и предок бандла | `45c84559c9fab76b70656b1f28831324764f3721` — совпал (`candidate^`) |
| Контроль до исправления сопоставления | `ff7e94481b0d202290ff369721dda1d8794cbd73` |
| Реализация первого прохода | `2faf437c73c0ba8eb6b50204a3de7be418885301` — `src/xgw/engine.py` побайтно совпал с кандидатом |
| Ветка бандла | `refs/heads/codex/xray-bridge-member-tag-country-r2-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `bfe1b6e166cba3ea688339fd3135e86e7fec933844408f013359c2cf32437d37` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `ef7c2cd5d89d779080fcb14a5029a36851eb48107541f114e10a0ccaec185aac` — сверен на хосте и в госте |
| SHA-256 control.tar | `45db5d1a7da7229af734c8d7a0f4859b4d974b68735b887ea1338b191c7ada3d` — сверен в госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2; QEMU 8.2.2, `qemu-img` 2.12.0 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменён ровно `tests/test_xray_restart_sections.py`; `src/xgw/engine.py` совпал с реализацией первого прохода; SHA-256 `candidate.tar` и `control.tar` сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `CONTROL` | **PASS** | контрольная ревизия с новыми тестами: 4 теста — 1 failed (`unique-tag-country`), 3 passed, 0 errors, 68 deselected за 4,46 с; отказ — `prepared=0`/`eligible_dual=0`/`unresolved=1` вместо `1/1/0`; ровно один ожидаемый функциональный отказ, три остальных случая проходят |
| `PROJECTION` | **PASS** | 71 passed, 0 failed, 0 errors, 0 skipped за 3,78 с; 1 deselected (`test_xray_check_accepts`, предыдущая репетиция) |
| `GENERATIONS` | **PASS** | 92 passed, 0 failed, 0 errors, 0 skipped за 89,03 с; прежний формат `singbox preview` и выбор мостов сохранены |
| `DIFF` | **PASS** | 12 passed, 0 failed, 0 errors, 0 skipped за 2,35 с |
| `RUNTIME` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 3,14 с |
| `HOST_PLAN` | **PASS** | `HOST_PLAN=READ RC=0`; `INPUTS_CHANGED` не возник; прямое чтение обычным пользователем не прошло по доступу, повторено через ранее разрешённый `sudo -n`; запуск демона до и после чтений совпал |
| `SNAPSHOT` | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=2,9` |
| `INVOCATION` | **PASS** | `InvocationID` до и после чтений совпал; снимок и план сопоставимы; идентификатор сохранён локально и в отчёт не передаётся |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); конфигурация и службы не менялись |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~7,8 с |

## Исправление фикстуры и результат

В первом проходе новый тест ожидал одного участника (`total=1`), тогда как в применённой тестовой
конфигурации оставались два proxy-участника; все четыре параметра падали на `total=2 != 1`. В R2
изменён только тест: из `applied["outbounds"]` удаляются все прежние `proxy-*`, после чего добавляется
единственный проверяемый `proxy-nl-aabb`. Реализация `src/xgw/engine.py` побайтно совпадает с первым
проходом.

| Параметр теста | Контроль `ff7e9448` + новые тесты | Кандидат `7e350aa8` |
| --- | --- | --- |
| `unique-tag-country` (два известных кода страны, единственное совпадение по стране тега) | **FAIL**: `total=1`, `unresolved=1`, `eligible_dual=0`, `prepared=0` вместо `0/1/1` | **PASS**: `total=1`, `unresolved=0`, `eligible_dual=1`, `prepared=1` |
| `same-country` (одинаковая страна) | PASS: неоднозначность сохранена | PASS: `unresolved=1`, `eligible_dual=0`, `prepared=0` |
| `unknown-country` (страна неизвестна) | PASS: неоднозначность сохранена | PASS: `unresolved=1`, `eligible_dual=0`, `prepared=0` |
| `missing-name` (имя отсутствует) | PASS: неоднозначность сохранена | PASS: `unresolved=1`, `eligible_dual=0`, `prepared=0` |

На кандидате выбор идёт по коду страны из имени (поля `endpoint_country` дают обратный результат и
подтверждают выбор по имени); при совпадении стран, неизвестной стране или отсутствующем имени
неоднозначность сохраняется. Частные имена, префиксы и адреса в выводе проекции отсутствуют; прямой
выбор мостов совпадает с автоматической проекцией. Прежний формат обычного `singbox preview` и выбор
мостов подтверждены `GENERATIONS` 92/92. Ошибок импорта и фикстур нет.

## Свежий расчёт на ThinkCentre

`HOST_PLAN=READ RC=0`; `INPUTS_CHANGED` не возник. Прямое чтение применённых файлов обычным
пользователем не прошло по доступу; то же чтение повторено через ранее разрешённый `sudo -n` и
завершилось успешно — это отказ доступа, а не `INPUTS_CHANGED`. Снимок снят **21:12:18 UTC**, план —
21:12:21 UTC; частные имена, префиксы, параметры серверов и файлы инвентаря в отчёт не передавались.

| Поле плана (свежие входы) | Значение |
| --- | --- |
| `bridge_admission` | `total=5`, `unresolved=3`, `eligible_dual=2`, `prepared=2` |
| `bridge_unresolved_reasons` | `duplicate_applied_prefix=0`, `missing_inventory_match=3`, `ambiguous_inventory_prefix=0`; сумма 3 = `unresolved` |
| Инвентарь подписок | `xray=64`, `dual=29`, `disabled=9`, `singbox=0`, `pinned_xray=0`, `filtered=0`; `core_mode=auto` |
| Возможные API-замены (`automatic_rotation.api_outbound_replacements`) | 2 |
| Подготовленные прямые мосты (`bridge_admission.prepared`) | 2 |
| Автоматический план | `reason=null`; `baseline_restart_reasons` — `секция metrics`, `основные inbounds`, `основные outbounds`; `reconciled_restart_reasons=[]`; `candidate_ports_disjoint=true`; `bridge_ports=2`, `configured_bridge_ports=119` |
| Ручной план / сверка | `rotation.reason=no_active_bridge`; `reconcile.state=staged`, `capture.state=sniffing_staged`, `capture_change_required=false`, метрики `tcp` → `unix` |

Свежие счётчики совпадают с прошлым отчётом: 3 отсутствующих совпадения, 0 неоднозначных, 2
сопоставленных/подготовленных, `unresolved=3` (сумма 0 + 3 + 0 = 3), возможных API-замен 2. Прошлый
отчёт относится к другому времени (21:51:53 UTC), поэтому совпадение или разница счётчиков сама по
себе не подтверждает, какие именно записи изменились; фиксируем только свежие агрегаты на 21:12:18 UTC.

## Снимок ротации и наблюдаемое состояние

Снимок снят **21:12:18 UTC**: `rotation-snapshot` (код 1), `ready=false`, причина
`XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, свежий (`snapshot_age_s=2,9`), отвечают 2 из 5
(`alive=2`, `dead=3`, `unmeasured=0`), запасные 38 из 74. Поля ротации: `decision=null` (ожидаемо для
установленной `1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`,
`dead_member_ages_known=3`, `oldest_dead_s=388 860,8`, `newest_dead_s=388 860,8` (≈4 сут 12 ч),
`eligible_paths=28`, `other_eligible_paths=28`, `eligible_spares=36`, `watchdog_phase=complete`,
`replacement_unavailable_reported=false`.

Снимок и план сняты при неизменном `InvocationID`, поэтому сопоставимы. `DEGRADED` (2 из 5) не связан с
оставшимися причинами перезапуска: на свежих входах `reconciled_restart_reasons=[]`, сборка `idle`,
`last_rotation_age_s=null`; 2 участника сопоставлены и подготовлены, 3 — без совпадений. Применение не
выполнялось.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
22:15:28 UTC, `reboot: Power down` примерно через 7,8 с (метки ядра 182,14 → 189,97 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; кандидат и контроль передавались локальным диском. На ThinkCentre
выполнялись только чтения снимка, плана и состояния служб; конфигурация не менялась, ротация не
запускалась, службы не перезапускались. Шлюз не менялся: контрольные суммы его конфигурационных
файлов те же, что до проверки, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков
нет. Исходные конфигурации, имена и префиксы серверов, файлы инвентаря, идентификаторы запуска и
параметры шлюза сохранены локально и в отчёт не передавались. Одноразовые диски, `seed.iso` и
временные каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Исправление фикстуры устранило причину отказов первого прохода: сценарий теперь оставляет одного
проверяемого участника. Контрольная ревизия до изменения сопоставления даёт ровно 1 ожидаемый
функциональный отказ из 4 (`unique-tag-country`), три остальных случая проходят; кандидат `7e350aa8` с
неизменённой реализацией `2faf437c` проходит `PROJECTION` 71/71, `GENERATIONS` 92/92, `DIFF` 12/12,
`RUNTIME` 44/44. Свежий план ThinkCentre: 2 участника сопоставлены и подготовлены, 3 — без совпадений,
`unresolved=3` (сумма причин сходится), неоднозначных 0, возможных API-замен 2; снимок на 21:12:18 UTC
свежий, но `DEGRADED` (2 из 5). **`APPLY=SKIPPED`**.
