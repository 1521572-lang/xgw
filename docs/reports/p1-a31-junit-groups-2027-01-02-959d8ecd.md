# ThinkCentre · P1 · A31-P1.4 · Порядок и имена групп JUnit (итог: PASS)

**Итог: PASS.** Исправление вложенных групп принято. На родителе **REPRO: 6 случаев —
1 успех на плоском входе и 5 целевых падений** (`rc=1`): вложенный unit даёт `None`
вместо `unit`; в двух случаях с Qt впереди первая группа — `test_gui_poll` вместо
`unit` (во вложенном варианте лишняя `partition`); без `unit` прежний сборщик пишет
общий файл с `rc=0`; при повторе/пропуске пути — `junit_duplicate` вместо
`Unexpected JUnit input groups`. На кандидате **FOCUS 15/15**, **REGRESSION 140/140**,
**155 уникальных случаев**, пересечение FOCUS/REGRESSION — 0. **LINT=BLOCKED**
(`ruff 0.17.5` отсутствует, не скачивался). Входы 4/4 (ведомость `f6ccdc42…`),
изменены 2 пути (`tests/run_unit_ci.sh`, `tests/test_release_ci_summary.py`), 199 путей
совпали; `src`/helpers/packaging/`.github` не затронуты. VM — 74 с,
**SHUTDOWN=PASS**, образ `56c6af44…` не изменён. `HOST_SUDO=SKIPPED`,
`APPLY=SKIPPED`, `CI=NOT_RUN`, `LIVE_GATEWAY=NOT_RUN`, `update_started=false`; Android
отложен и не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-junit-groups-2027-01-02-959d8ecd` |
| task_sha / task_sha256 | `8fb674ff…` / `80e055d41ed4c83d723e7f3ff09da8874cd13c55d5377c6a4b0ced660bdd6f29` |
| candidate / parent | `959d8ecd…` / `6be7a239…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-junit-groups-20270102` / `9563da8e…` |
| docs_head | `807d44cd040d8672dbffa8b73156ae2d5561e7b5` |
| previous_report / task | `abcec647…` (MD `1a45fe22…`, JSON `6b5cc7cf…`) / `6a4e8c4a…` (SHA `5cf2b51c…`, план `287341b1…`, бандл `bc8f261b…`) |
| prior_report / task | `eead9489…` (MD `ab03d15d…`, JSON `d85acb25…`) / `3cba148c…` (SHA `b5d30425…`, бандл `8d261e69…`) |
| Время | VM `20:32:03–20:33:17Z` (74 с); гость `20:32:43–20:33:07Z` (24 с); `finished_at_utc=2027-01-02T20:36:43Z` |

## A: привязка и входы

- **PIN=PASS:** TASK_SHA `8fb674ff…` (SHA-256 `80e055d4…`), бандл `9563da8e…`,
  candidate `959d8ecd…`, parent `6be7a239…`, ref; `docs_head` `807d44cd…`;
  предыдущий отчёт `abcec647…` (MD `1a45fe22…`, JSON `6b5cc7cf…`), ТЗ `6a4e8c4a…`
  (SHA `5cf2b51c…`), план `287341b1…`, бандл `bc8f261b…`; prior `eead9489…` и
  `3cba148c…`; 2 изменённых пути и 199 путей совпали.
- **Входы (4/4, ведомость `f6ccdc42…`, 4 строки):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `parent.tar` | 4300800 | `6bd9fbcbfd8f7b5745675e40ef37b47f5f67d1c7b864f0d3b93340ca9fe84b6d` |
| `candidate.tar` | 4300800 | `b4d244772c6b7522178d41d4b3e5e2f0073643a491cc9727c5f7a760b9c187f3` |
| `changed` | 54 | `d4526f2cdbd0786c6f6434567718e9ab78d746c448fd2a42460fa1c96547288f` |
| `paths` | 4957 | `c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b` |

Содержимое входной ведомости `SHA256SUMS`:

```
6bd9fbcbfd8f7b5745675e40ef37b47f5f67d1c7b864f0d3b93340ca9fe84b6d  parent.tar
b4d244772c6b7522178d41d4b3e5e2f0073643a491cc9727c5f7a760b9c187f3  candidate.tar
d4526f2cdbd0786c6f6434567718e9ab78d746c448fd2a42460fa1c96547288f  changed
c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b  paths
```

- Изменены ровно 2 пути: `tests/run_unit_ci.sh` и `tests/test_release_ci_summary.py`.

## B: REPRO, FOCUS, REGRESSION, LINT

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`; две чистые копии; в родителя скопирован один
тестовый файл кандидата; Python 3.12.3, pytest 8.4.2.

### REPRO: 1 успех + 5 целевых падений, rc=1 (ожидаемо)

| Случай REPRO | Итог | Причина |
| --- | --- | --- |
| `test_ci_junit_merge_keeps_order_and_supports_consumers[False]` | PASS | плоский вход: порядок/имена верны, потребители ok |
| `test_ci_junit_merge_keeps_order_and_supports_consumers[True]` | FAIL | assert [None, 'test_…sidebar', …] == ['unit', 'test_…sidebar', …]; index 0 None != unit |
| `test_ci_junit_merge_uses_inventory_order_for_qt_first_inputs[False]` | FAIL | first group 'test_gui_poll' != 'unit' |
| `test_ci_junit_merge_uses_inventory_order_for_qt_first_inputs[True]` | FAIL | first group 'test_gui_poll' != 'unit'; лишняя группа 'partition' |
| `test_ci_junit_merge_requires_exact_inputs[False]` | FAIL | rc=0 вместо отказа при отсутствии unit |
| `test_ci_junit_merge_requires_exact_inputs[True]` | FAIL | junit_duplicate вместо 'Unexpected JUnit input groups' |

- Импорт и тайм-ауты не участвовали; все пять — дефекты родителя.

### FOCUS (кандидат): 15/15, без пропусков

- 6 идентификаторов REPRO входят в FOCUS (**6/6**); остальные 9 проверок:
  `rejects_duplicate_between_inputs`, `rejects_malformed_input`,
  `retains_valid_xml_on_coverage_shortfall`, `requires_exact_inputs[False/True]`
  (в REPRO они падали, в FOCUS входят как 2 из 6), `uses_inventory_order_for_qt_first_inputs`
  (2) и `keeps_order_and_supports_consumers` (2), а также 6 repro-случаев.
  Полный список FOCUS:

| Случай FOCUS (15/15) |
| --- |
| `test_ci_junit_merge_repro_wrapper_counters[errors="1"-junit_unrepresented_error]` |
| `test_ci_junit_merge_repro_wrapper_counters[failures="1"-junit_unrepresented_error]` |
| `test_ci_junit_merge_repro_wrapper_counters[tests="0"-junit_unrepresented_case]` |
| `test_ci_junit_merge_repro_wrapper_counters[skipped="1"-junit_unrepresented_skip]` |
| `test_ci_junit_merge_repro_incomplete_input[empty-suite]` |
| `test_ci_junit_merge_repro_incomplete_input[oversize-group]` |
| `test_ci_junit_merge_keeps_order_and_supports_consumers[False]` |
| `test_ci_junit_merge_keeps_order_and_supports_consumers[True]` |
| `test_ci_junit_merge_uses_inventory_order_for_qt_first_inputs[False]` |
| `test_ci_junit_merge_uses_inventory_order_for_qt_first_inputs[True]` |
| `test_ci_junit_merge_requires_exact_inputs[False]` |
| `test_ci_junit_merge_requires_exact_inputs[True]` |
| `test_ci_junit_merge_rejects_duplicate_between_inputs` |
| `test_ci_junit_merge_rejects_malformed_input` |
| `test_ci_junit_merge_retains_valid_xml_on_coverage_shortfall` |

- **Сборщик:** входы берутся в порядке `SUITES` (`unit`, затем `QT_SUITES`); точный
  состав/пути проверяются до записи (`Unexpected JUnit input groups`). Каждый файл
  читается с ограничением размера и проверкой счётчиков; одиночная обёртка
  `<testsuites><testsuite>` разворачивается; корень приводится к
  `<testsuite name="…">` из `SUITES`; вложенные секции, прямые случаи и вывод
  `partition` сохраняются. Запись идёт в `.junit.xml.tmp`, затем общий файл
  проверяется на размер и уникальность случаев и атомарно заменяется; tmp убирается в
  `finally`; старый `junit.xml` сохраняется побайтно при отказе; при 84/80 корректный
  XML сохраняется, проверка покрытия завершается ошибкой.
- **Потребители:** `release_ci_summary` читает `junit-<suite>.xml` всех 8 групп,
  общий `junit.xml` и `coverage.xml`, сверяет принадлежность/уникальность случаев и
  совпадение групп с общим файлом; focus передаётся как `--require-passed` XML и
  сверяется по `classname::name` в обоих прогонах. `release_ci_evidence` читает
  `junit.xml` и `coverage.xml`; при `--manifest`/`--manifest-sha256` сначала сверяет
  SHA-256 ведомости, затем инвентаризует `unit-qt/junit-<suite>.xml` (8 групп),
  `unit-qt/junit.xml`, `unit-qt/coverage.xml` и пины `--focus-sha256 LABEL=SHA`
  (`unit-qt/LABEL.xml`), считая missing/unexpected/changed. Прежний режим
  `--legacy-qt-groups` исключает `test_gui_pool_replies` из обязательных групп для
  старых ведомостей и проходит в регрессии. Обе команды на корректном вложенном и
  плоском XML возвращают 0/`ok=true`; на несогласованных итогах — 2.

### REGRESSION: 140/140

- `test_acceptance_gate` 32, `test_release_ci_evidence` 39,
  `test_release_ci_summary` 48, `test_release_ci_provenance` 21 — **140/140 passed**,
  0 skip/fail; пересечение FOCUS с REGRESSION — 0; на кандидате **155 уникальных**
  случаев (15 + 140). Полные Unit, Qt, Node и Actions не повторялись по условиям
  задачи.

### LINT — BLOCKED

`ruff 0.17.5` отсутствует в VM и на хосте; не скачивался; LINT не запускался.
Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA 8fb674ff (sha256 80e055d4…), бандл 9563da8e…, candidate 959d8ecd, parent 6be7a239, ref; docs_head 807d44cd…; предыдущий отчёт abcec647 (MD 1a45fe22…/JSON 6b5cc7cf…), ТЗ 6a4e8c4a (SHA 5cf2b51c…), план 287341b1, бандл bc8f261b…; prior eead9489/3cba148c; 2 изменённых пути; 199 путей; 4 входа (ведомость f6ccdc42…) |
| **REPRO** | **PASS** | Родитель 6be7a239 с одним тестовым файлом кандидата, фильтр из шести случаев: 1 успех (плоский вход) и 5 целевых падений, rc=1. Вложенный вход: [None, …] вместо ['unit', …]; два случая с Qt впереди: первая группа 'test_gui_poll' вместо 'unit' (в вложенном варианте лишняя группа 'partition'); без unit — rc=0 и записан общий файл; при повторе/пропуске — junit_duplicate вместо 'Unexpected JUnit input groups'. Импорт/тайм-ауты не участвовали. |
| **FOCUS** | **PASS** | Кандидат: 15/15 passed, 0 skip/fail, rc=0. Все 6 идентификаторов REPRO входят в FOCUS (6/6). Для любого порядка входов каждый элемент SUITES — ровно одна именованная testsuite верхнего уровня: сначала unit, затем Qt в порядке QT_SUITES; вложенные секции, прямые случаи и вывод partition сохранены. Пропуск/повтор пути → 'Unexpected JUnit input groups' до публикации XML. errors/failures → junit_unrepresented_error, tests/skipped → junit_unrepresented_case/junit_unrepresented_skip. Старый junit.xml сохраняется побайтно при отказах. Пустой/слишком большой вход → junit_empty/junit_size без итогового файла. Плоский и вложенный корректные входы: порядок групп, GUI_PASS, summary и evidence rc0/ok=true, total и coverage совпадают. Дубликат между Qt-группами и оборванный XML отклоняются с сохранением прежнего файла; при 84/80 корректный XML сохраняется, проверка покрытия — ошибка. .junit.xml.tmp убирается и при дубликате, и на успехе. |
| **REGRESSION** | **PASS** | 140/140 passed, 0 skip/fail: test_acceptance_gate 32, test_release_ci_evidence 39, test_release_ci_summary 48, test_release_ci_provenance 21. Пересечение FOCUS с REGRESSION — 0; на кандидате 155 уникальных случаев. Покрыты прежние отказы на несогласованных итогах (rc=2 у обеих команд), границы 85/80, сохранность исходного JUnit, проверка фокусных XML и ведомостей. |
| **CONSUMERS** | **PASS** | summary читает junit-<suite>.xml для всех 8 SUITES, общий junit.xml и coverage.xml; валидирует принадлежность и уникальность случаев по группам и совпадение групп с общим файлом; focus передаётся как --require-passed XML и сверяется по classname::name в обоих прогонах. evidence читает junit.xml и coverage.xml; с --manifest/--manifest-sha256 сначала сверяет SHA-256 ведомости, затем инвентаризует unit-qt/junit-<suite>.xml, unit-qt/junit.xml, unit-qt/coverage.xml и пины --focus-sha256 LABEL=SHA (unit-qt/LABEL.xml), считая missing/unexpected/changed. --legacy-qt-groups исключает test_gui_pool_replies из обязательных групп для старых ведомостей; прежний режим legacy-qt-groups проходит. |
| **UNIQUE** | **PASS** | 15 FOCUS + 140 REGRESSION = 155 уникальных случаев; пересечение пусто; 6 идентификаторов REPRO совпали с FOCUS; ни один случай не потерян и не удвоен. |
| **LINT** | **BLOCKED** | ruff 0.17.5 отсутствует в VM и на хосте; не скачивался; LINT не запускался. Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT. |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (74 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; phases/logs.sha256/summary и обе ведомости проверены на хосте |

## Результаты, ведомости и SHUTDOWN

- 5 файлов результата: `phases` (`17b78836…`), `logs.sha256` (`5d8c1e3f…`),
  `summary` (`751689c3…`), `SHA256SUMS` (`8429498e…`), `SHA256SUMS.sha256`
  (`d2c8a90d…`). Содержимое `SHA256SUMS`:

```
17b78836db3833c7299d971b68060a87f5c26d617dcff27449369c8d775cc774  phases
5d8c1e3f01f6c9760c795162320705cd4542ad6b6d78ef9d2a368d4105325f60  logs.sha256
751689c355a17b1e5258e5b7fda1a6c67c9154f9472667f0791642852ce0269a  summary
```

  `SHA256SUMS.sha256`:

```
8429498ed2f343a36f62b5b7d72f3bc2720fe8bb9419feb44a0eff33879fd1d6  SHA256SUMS
```

- `logs.sha256` (SHA-256 `5d8c1e3f…`): 6 файлов; сырые логи и XML оставлены в VM.

```
4fe11e345a647e84cf4f6b8fcd6b1cdbf167c4c68aa9aa7d36a823318c50d311  FOCUS.log
7be739c671687c52d9972d0cda79e2572bcb5635d47dbb7f05efe8814696d13d  REGRESSION.log
96f62e265eac2b4ad3da742f51593af72f28a7563da1ab02c2a9e192de27a7ed  REPRO.log
a13af4f92a33012ca1bcd1a8c2bc83ea5a4fe924cdafae498fa29c1f847ddaeb  FOCUS.xml
fa79ffb952a758de5f6a754008790c9418089845e673af2d809d7de75a6411d6  REGRESSION.xml
fb27da0eb9d4951184d4f1135aa16c415a2d2b0fcd73fd9768cfb6ed83566d3c  REPRO.xml
```

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=74`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `JG_INNER_RC=0`, `JG_END_UTC=20:33:07Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

## Первая причина и остаток

- **Первая причина (REPRO, ожидаемо):** на родителе `6be7a239` вложенный unit давал
  безымянную обёртку (`None` вместо `unit`), Qt-входы не переставлялись в порядок
  `SUITES` (первая группа `test_gui_poll`), отсутствие unit принималось, а повтор/
  пропуск пути обнаруживался как `junit_duplicate` уже после чтения. Кандидат это
  исправляет: FOCUS 15/15. Продуктовых дефектов кандидата и неожиданных сбоев нет.
- **Остаток:** `LINT=BLOCKED` до появления `ruff 0.17.5`; полные Unit, Qt, Node и
  Actions не повторялись; Android отложен, сборка APK и телефонное испытание — вне
  этого прохода. Замечание к предыдущему отчёту `abcec647`: его вводная фраза о
  неизменности CI-скриптов была неточной — `tests/run_unit_ci.sh` входил в изменённые
  файлы; в настоящем отчёте состав изменений указан точно.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`), синтетические JUnit
XML и подмена `gh`; реальные CI/Actions, шлюз, службы, подписки, GUI, Android и
сборки не затрагивались. На хосте — только Git, чтение свойств Data, сверка SHA,
подготовка входов, управление VM и публикация. Сырые логи, XML, архивы и приватные
пути не публикуются. Собственный временный каталог `groups-…` удалён после проверки и
переноса результатов; рабочие данные и копии пользователя сохранены.

## Вывод

`PIN=PASS`, `REPRO=PASS` (1 успех + 5 целевых падений), `FOCUS=PASS` 15/15,
`REGRESSION=PASS` 140/140 (155 уникальных, пересечение 0), `CONSUMERS=PASS`,
`LINT=BLOCKED`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**; `CI=NOT_RUN`. Порядок и имена
групп JUnit, вложенные секции и проверка состава входов приняты.
