# ThinkCentre · P1 · Согласованность исходных файлов при расчёте плана ротации Xray

Проверка, что ручная и автоматическая проекции отклоняют результат, если один из исходных файлов
изменился после построения модели; затем свежий расчёт на ThinkCentre только чтениями. Итог — **`PASS`**:
на родителе 8 расхождений по коду выхода (оба режима публикуют план после позднего изменения каждого из
четырёх файлов), на кандидате — `INPUTS_CHANGED`, код 2 и пустой stdout; полные группы `PROJECTION`
66/66, `DIFF` 12/12, `RUNTIME` 44/44. Свежий план на ThinkCentre: `reconcile.state=staged`,
`baseline_restart_reasons` = `секция metrics`, `основные inbounds`, `основные outbounds`,
`reconciled_restart_reasons=[]`, автоматический план с 2 заменами через API и непересекающимися
портами. Снимок свежий, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5).
Конфигурация не менялась; **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-rotation-input-stability-2026-12-16-68a687e4` |
| SHA отчёта (последний отчёт очереди) | `ad50b5acec57e8536ee4c1f72b0c4de3d7b38949` — предок ТЗ |
| SHA ТЗ (коммит публикации карточки) | `06dc7a4e7650cffe0f986f3fa99438fc1f78fffc` |
| Кандидат диагностики | `68a687e484b3c45e9cfcbb4bd99644ab6ad38d66` |
| Родитель и предок бандла | `1c26a8ea173f0ad845d64d1c9ac52439fdd8d5e8` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-rotation-input-stability-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `2caab9f182c17fa202d796055f16dca95b7dabbf4a20e2815494902d68e1218f` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `6e1ae12526b75f171580ef4d59ad996493826d5ade7b4490d36fa040ff28d4e6` — сверен на хосте и в госте |
| SHA-256 parent.tar | `3756d489a6796bf49d16ee6e746449318547358891b473a8d7f9e855a011afc8` — сверен в госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2; QEMU 8.2.2, `qemu-img` 2.12.0 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/xray_restart_sections.py`, `tests/test_xray_restart_sections.py`; SHA-256 `candidate.tar` и `parent.tar` сверены |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `PARENT` | **PASS** | родительский код с тестами кандидата (`-k rejects_late_projection_input_changes`): 8 failed, 0 errors, 0 skipped, 59 deselected за 7,28 с; все восемь — `assert 0 == 2`, оба режима публикуют план после изменения каждого из четырёх файлов (xray, settings, panel, probe-fallback); ошибок импорта и фикстур нет |
| `PROJECTION` | **PASS** | 66 passed, 0 failed, 0 errors, 0 skipped за 4,67 с; 1 deselected (`test_xray_check_accepts`, относится к предыдущей репетиции) |
| `DIFF` | **PASS** | 12 passed, 0 failed, 0 errors, 0 skipped за 2,62 с (`tests/test_diff.py`) |
| `RUNTIME` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 5,59 с (`tests/test_install_code_runtime.py`) |
| `HOST_PLAN` | **PASS** | `HOST_PLAN=READ RC=0`; `INPUTS_CHANGED` не возник; прямое чтение обычным пользователем не прошло по доступу, повторено через ранее разрешённый `sudo -n`; запуск демона до и после чтений совпал |
| `SNAPSHOT` | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=0,7` |
| `INVOCATION` | **PASS** | `InvocationID` до и после чтений совпал; запуск стабилен, снимок и план сопоставимы; идентификатор сохранён локально и в отчёт не передаётся |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); конфигурация, ротация и службы не менялись |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~10,5 с |

## Согласованность входов

`rotation_preflight` теперь запоминает отпечатки **всех** исходных файлов до чтения и построения плана:
конфигурации Xray, применённых настроек, файла панели (managed) и fallback проб, а также конфигурации
sing-box и инвентаря в автоматическом режиме. После расчёта отпечатки сверяются повторно; изменение
любого из них даёт `INPUTS_CHANGED` (код 2, пустой stdout, фиксированная причина в stderr). Раньше
проверялись только конфигурация sing-box и инвентарь, поэтому позднее изменение Xray/настроек/панели/
fallback не замечалось.

| Сценарий | Родитель | Кандидат |
| --- | --- | --- |
| Позднее изменение `xray`, `settings`, `panel`, `probe-fallback` в ручном режиме (`--rotation-preflight`) | план опубликован, код 0 — 4 отказа | `INPUTS_CHANGED`, код 2, пустой stdout — 4/4 |
| То же в автоматическом режиме (`--automatic-rotation-preflight`) | план опубликован, код 0 — 4 отказа | `INPUTS_CHANGED`, код 2, пустой stdout — 4/4 |
| Прочие сценарии проекции, сверки и репетиции | — | `PROJECTION` 66/66, `DIFF` 12/12, `RUNTIME` 44/44 |

## Свежий расчёт на ThinkCentre

`HOST_PLAN=READ RC=0`; код `INPUTS_CHANGED` не наблюдался. Прямое чтение применённых файлов обычным
пользователем не прошло по доступу; то же чтение повторено через ранее разрешённый `sudo -n` и
завершилось успешно. Это отказ доступа, а не `INPUTS_CHANGED`; частные файлы и произвольный stderr в
отчёт не передавались. Признак стабильности запуска демона до и после чтений совпал — снимок и план
относятся к одному запуску.

| Поле плана (свежие входы) | Значение |
| --- | --- |
| `reconcile.state` | `staged` (`capture.state=sniffing_staged`, `capture_change_required=false`) |
| `reconcile.restart_reasons` (`baseline_restart_reasons`) | `секция metrics`, `основные inbounds`, `основные outbounds` |
| `reconcile.remaining_restart_reasons` (`reconciled_restart_reasons`) | `[]` |
| Метрики | `tcp` → `unix` |
| Причина ручного плана (`rotation.reason`) | `no_active_bridge` |
| Причина автоматического плана (`automatic_rotation.reason`) | `null` |
| Замены через API (`api_outbound_replacements`) | 2 |
| Порты | `bridge_ports=2`, `configured_bridge_ports=119`, `candidate_bridge_ports=2`, `candidate_ports_disjoint=true` |
| Допуск моста | `core_mode=auto`; `bridge_admission`: всего 5, `eligible_dual=0`, `prepared=0`, `unresolved=5` |
| Инвентарь подписок | `disabled=9`, `dual=29`, `xray=64`, `singbox=0`, `pinned_xray=0`, `filtered=0` |

`baseline_restart_reasons` совпали с последней принятой моделью согласования (`секция metrics`,
`основные inbounds`, `основные outbounds`), а `reconciled_restart_reasons` пуст — как и в принятой
модели после согласования. На свежих входах модель не видит оставшихся причин перезапуска, предлагает
2 замены через API и подтверждает непересечение портов; состояние `reconcile` — `staged`. Ручной план
при этом сообщает `no_active_bridge`, автоматический — готовый план с `reason=null`. Это результат
расчёта на свежих входах; исторический журнал относится к другим моментам наблюдения и здесь не
смешивается с планом.

## Снимок ротации и наблюдаемое состояние

`rotation-snapshot` (код 1): `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`,
снимок свежий (`snapshot_age_s=0,7`), отвечают 2 из 5 участников (`alive=2`, `dead=3`,
`unmeasured=0`), запасные 45 из 74. Поля ротации: `decision=null` (ожидаемо для установленной
`1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`,
`dead_member_ages_known=3`, `oldest_dead_s=385 245,9`, `newest_dead_s=385 245,9` (≈4 сут 11 ч),
`eligible_paths=34`, `other_eligible_paths=34`, `eligible_spares=43`, `watchdog_phase=complete`,
`replacement_unavailable_reported=false`.

Наблюдаемый `DEGRADED` соответствует доступности участников (2 из 5) и отсутствию готового снимка;
при этом свежий план не содержит оставшихся причин перезапуска, автоматический план готов с 2
заменами через API, а сборка в снимке — `idle`, без зафиксированных замен (`last_rotation_age_s=null`).
Причина расхождения между готовым планом и `DEGRADED` — не неперезапущенные секции, а состояние
участников; применение не выполнялось.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
21:14:18 UTC, `reboot: Power down` примерно через 10,5 с (метки ядра 129,33 → 139,84 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; кандидат и родитель передавались локальным диском. На ThinkCentre
выполнялись только чтения снимка, плана и состояния служб; конфигурация не менялась, ротация не
запускалась, службы не перезапускались. Шлюз не менялся: контрольные суммы его конфигурационных
файлов те же, что до проверки, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков
нет. Исходные конфигурации, идентификаторы запуска и параметры шлюза сохранены локально и в отчёт не
передавались. Одноразовые диски, `seed.iso` и временные каталоги удалены; логи и JUnit сохранены
локально.

## Вывод

Кандидат `68a687e4` закрывает окно позднего изменения входов: `rotation_preflight` сверяет отпечатки
всех исходных файлов до и после расчёта и при любом изменении возвращает `INPUTS_CHANGED` (код 2,
пустой stdout); родитель на том же наборе публикует план и возвращает код 0 — 8 расхождений по коду
выхода. Полные группы `PROJECTION` 66/66, `DIFF` 12/12, `RUNTIME` 44/44 проходят. Свежий расчёт на
ThinkCentre (стабильный запуск демона, чтение через разрешённый `sudo -n` после отказа доступа)
показывает `reconcile.state=staged`, базовые причины `metrics`/`inbounds`/`outbounds`, пустой список
после согласования, 2 замены через API и непересекающиеся порты — согласно с принятой моделью;
наблюдаемый `DEGRADED` (2 из 5) связан с доступностью участников и неготовым снимком. **`APPLY=SKIPPED`**.
