# ThinkCentre · P1 · Сопоставление участников Xray при совпадении префиксов

Проверка сопоставления участников по коду страны из тега при совпадении краткого префикса и свежая
автоматическая проекция ThinkCentre. Итог — **`FAIL`: кандидат `2faf437c` не принят.** В одноразовой
Ubuntu 24.04 VM новые сценарии не проходят: `PARENT` — 4 отказа вместо ожидаемого 1, `PROJECTION` — 67
passed и **4 failed** вместо 71/71. Остальные группы проходят (`GENERATIONS` 92/92, `DIFF` 12/12,
`RUNTIME` 44/44), гость завершён штатно (`SHUTDOWN=PASS`), свежий план ThinkCentre снят и показывает
изменение счётчиков, но формальная приёмка кандидата не состоялась. Причина отказов — ожидание
`total=1` в новом тесте при двух proxy-участниках в фикстуре; ошибок импорта и фикстур нет.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-bridge-member-tag-country-2026-12-16-2faf437c` |
| SHA отчёта (последний отчёт очереди) | `686ff248ae5cef08a15df32b707ec803b7a28aa9` — предок ТЗ |
| SHA ТЗ (коммит публикации карточки) | `c67904d3c571cdd7315dcba69751410d839dc9fd` |
| Кандидат диагностики | `2faf437c73c0ba8eb6b50204a3de7be418885301` |
| Родитель и предок бандла | `ff7e94481b0d202290ff369721dda1d8794cbd73` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-bridge-member-tag-country-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `381ce3a35ee149e2de470f27b7017d9d19914a637e7a78a2bdc134652d02daa0` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `b12437f8f135ac772c0ea333f54eeabd37434c43751bf8f5b042162751538e69` — сверен на хосте и в госте |
| SHA-256 parent.tar | `45db5d1a7da7229af734c8d7a0f4859b4d974b68735b887ea1338b191c7ada3d` — сверен в госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2; QEMU 8.2.2, `qemu-img` 2.12.0 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `src/xgw/engine.py`, `tests/test_xray_restart_sections.py`; SHA-256 `candidate.tar` и `parent.tar` сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `PARENT` | **FAIL** | 4 failed, 0 errors, 0 skipped, 68 deselected за 5,43 с; все четыре параметра `test_automatic_rotation_preflight_uses_tag_country_for_prefix_collisions` падают на `total=2 != 1` (ожидался 1 отказ из 4); ошибок импорта и фикстур нет |
| `PROJECTION` | **FAIL** | 67 passed, **4 failed**, 0 errors, 0 skipped, 1 deselected за 5,97 с; ожидалось 71/71; падают все четыре параметра того же теста |
| `GENERATIONS` | **PASS** | 92 passed, 0 failed, 0 errors, 0 skipped за 87,08 с; прежний формат `singbox preview` и выбор мостов сохранены |
| `DIFF` | **PASS** | 12 passed, 0 failed, 0 errors, 0 skipped за 5,69 с |
| `RUNTIME` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 5,19 с |
| `HOST_PLAN` | **PASS** | `HOST_PLAN=READ RC=0`; `INPUTS_CHANGED` не возник; прямое чтение обычным пользователем не прошло по доступу, повторено через ранее разрешённый `sudo -n`; запуск демона до и после чтений совпал |
| `SNAPSHOT` | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=14,0` |
| `INVOCATION` | **PASS** | `InvocationID` до и после чтений совпал; снимок и план сопоставимы; идентификатор сохранён локально и в отчёт не передаётся |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); конфигурация и службы не менялись |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~8,1 с |

## Разбор отказов

Новый тест `test_automatic_rotation_preflight_uses_tag_country_for_prefix_collisions` ожидает ровно
одного участника (`total=1`) и варьирует имя конкурирующей записи. Фактически в фикстуре два
proxy-участника: базовый из проекции и добавленный/переименованный; поэтому все четыре параметра
падают на `total=2 != 1` ещё до проверки выбора по стране. На кандидате логика страны при этом
срабатывает для целевого участника, но ожидания теста не выполняются; на родителе дополнительно не
срабатывает разрешение по стране.

| Параметр теста | Родитель (факт) | Кандидат (факт) | Ожидание теста |
| --- | --- | --- | --- |
| `unique-tag-country` (два известных кода страны, единственное совпадение по стране тега) | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=2`, `unresolved=1`, `eligible_dual=1`, `prepared=1` | `total=1`, `unresolved=0`, `eligible_dual=1`, `prepared=1` |
| `same-country` | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=1`, `unresolved=1`, `eligible_dual=0`, `prepared=0` |
| `unknown-country` | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=1`, `unresolved=1`, `eligible_dual=0`, `prepared=0` |
| `missing-name` | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=2`, `unresolved=2`, `eligible_dual=0`, `prepared=0` | `total=1`, `unresolved=1`, `eligible_dual=0`, `prepared=0` |

Отказы функциональные (`AssertionError`), без ошибок импорта и фикстур. На родителе ожидался 1 отказ
(`unique-tag-country`), фактически 4 — из-за того же несоответствия `total`; на кандидате ожидались
71/71, фактически 67 passed / 4 failed. Вывод: кандидат в текущем виде не проходит собственный новый
тест; требуется исправить ожидания теста (или изолировать одного участника в фикстуре) и повторить
приёмку. Реализация сопоставления по стране на свежих данных ThinkCentre выглядит рабочей (см. ниже),
но это не отменяет провала регрессии.

## Свежий расчёт на ThinkCentre

`HOST_PLAN=READ RC=0`; `INPUTS_CHANGED` не возник. Прямое чтение применённых файлов обычным
пользователем не прошло по доступу; то же чтение повторено через ранее разрешённый `sudo -n` и
завершилось успешно — это отказ доступа, а не `INPUTS_CHANGED`. Снимок снят **~21:51:53 UTC**, план —
~21:51:56 UTC; частные имена, префиксы, параметры серверов и файлы инвентаря в отчёт не передавались.

| Поле плана (свежие входы) | Значение |
| --- | --- |
| `bridge_admission` | `total=5`, `unresolved=3`, `eligible_dual=2`, `prepared=2` |
| `bridge_unresolved_reasons` | `duplicate_applied_prefix=0`, `missing_inventory_match=3`, `ambiguous_inventory_prefix=0`; сумма 3 = `unresolved` |
| Инвентарь подписок | `xray=64`, `dual=29`, `disabled=9`, `singbox=0`, `pinned_xray=0`, `filtered=0`; `core_mode=auto` |
| Возможные API-замены (`automatic_rotation.api_outbound_replacements`) | 2 |
| Подготовленные прямые мосты (`bridge_admission.prepared`) | 2 |
| Автоматический план | `reason=null`; `baseline_restart_reasons` — `секция metrics`, `основные inbounds`, `основные outbounds`; `reconciled_restart_reasons=[]`; `candidate_ports_disjoint=true`; `bridge_ports=2`, `configured_bridge_ports=119` |
| Ручной план / сверка | `rotation.reason=no_active_bridge`; `reconcile.state=staged`, `capture.state=sniffing_staged`, `capture_change_required=false`, метрики `tcp` → `unix` |

По сравнению с прошлым отчётом (другой момент времени): было `unresolved=5` — 3 отсутствующих
совпадения и 2 неоднозначных, `eligible_dual=0`, `prepared=0`; сейчас `unresolved=3` — 3 отсутствующих
совпадения и 0 неоднозначных, `eligible_dual=2`, `prepared=2`. Сумма причин (0 + 3 + 0 = 3) сходится с
`unresolved`. Поскольку отчёты относятся к разному времени, разница в счётчиках сама по себе не
подтверждает, какие именно записи изменились; фиксируем только свежие агрегаты: два участника теперь
сопоставлены и подготовлены, неоднозначных нет, три остаются без совпадения. Возможных API-замен
по-прежнему 2.

## Снимок ротации и наблюдаемое состояние

Снимок снят **~21:51:53 UTC**: `rotation-snapshot` (код 1), `ready=false`, причина
`XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, свежий (`snapshot_age_s=14,0`), отвечают 2 из 5
(`alive=2`, `dead=3`, `unmeasured=0`), запасные 45 из 74. Поля ротации: `decision=null` (ожидаемо для
установленной `1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`,
`dead_member_ages_known=3`, `oldest_dead_s=387 624,5`, `newest_dead_s=387 624,5` (≈4 сут 11 ч 40 мин),
`eligible_paths=34`, `other_eligible_paths=34`, `eligible_spares=43`, `watchdog_phase=complete`,
`replacement_unavailable_reported=false`.

Снимок и план сняты при неизменном `InvocationID`, поэтому сопоставимы. Наблюдаемый `DEGRADED`
(2 из 5) и свежий снимок не мешают расчёту: план на свежих входах показывает 2 подготовленных прямых
моста и 2 возможные API-замены, без оставшихся причин перезапуска; сборка `idle`, замен не
зафиксировано. Применение не выполнялось.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
21:55:12 UTC, `reboot: Power down` примерно через 8,1 с (метки ядра 193,66 → 201,78 с), QEMU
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

Кандидат `2faf437c` реализует сопоставление по коду страны из тега, и на свежих данных ThinkCentre
счётчики изменились ожидаемо: `ambiguous_inventory_prefix` 2 → 0, `eligible_dual` 0 → 2, `prepared`
0 → 2, `unresolved` 5 → 3 (3 отсутствующих совпадения, сумма сходится), возможных API-замен 2.
Однако **приёмка FAIL**: новый тест ожидает `total=1`, тогда как в фикстуре два proxy-участника;
`PROJECTION` даёт 67 passed / 4 failed вместо 71/71, `PARENT` — 4 отказа вместо 1. Требуется
исправление теста (или изоляция участника) и повторный прогон; до этого кандидат не принят.
Снимок свежий, но `DEGRADED` (2 из 5); **`APPLY=SKIPPED`**.
