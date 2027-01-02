# ThinkCentre · P1 · A31-P1.4 · Сверка итогов JUnit по группам (итог: PASS)

**Итог: PASS.** Дефект родителя воспроизведён на **REPRO**: по фильтру `test_junit_totals`
**10/10 целевых падений** (`rc=1`) — приняты две ложные декларации `errors`/`failures` в
корневом `testsuites`, приняты две перестановки между соседями, отклонён один
корректный вложенный отчёт с двумя типами отказа, пропущены два промежуточных счётчика
`tests`/`skipped`, не отклонён повторный `skipped`; `evidence` и `summary` на
согласованных данных с ошибкой только в итогах вернули 0 вместо 2. На кандидате
**FOCUS 14/14**, **REGRESSION 126/126**, **140 уникальных случаев**, пересечение
FOCUS/REGRESSION — 0. **LINT=BLOCKED** (`ruff 0.17.5` отсутствует, не скачивался) —
единственная блокировка. Входы 4/4 (ведомость `9cf9b871…`), изменены 4 пути, 198 путей
совпали; поставка и CI-скрипты не затронуты. VM — 78 с, **SHUTDOWN=PASS**, образ
`56c6af44…` не изменён. `HOST_SUDO=SKIPPED`, `APPLY=SKIPPED`, `CI=NOT_RUN`,
`LIVE_GATEWAY=NOT_RUN`, `update_started=false`; Android отложен и не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-junit-totals-2027-01-02-7dfd16c0` |
| task_sha / task_sha256 | `3cba148c…` / `b5d30425ea8b7e187e2192d30270960bc56d304286a2ec56ae9e0b8074724736` |
| candidate / parent | `7dfd16c0…` / `411a0b19…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-junit-totals-20270102` / `8d261e69…` |
| docs_head | `9f3b7634250c04751fa1d2ee0dd6026109ffc3fa` |
| previous_report / task | `cad74d9f…` (MD `d154486e…`, JSON `bc3e6bcd…`) / `d3b46368…` (SHA `81c4ec28…`, план `a2f1c752…`, бандл `acc04798…`) |
| prior_report / task | `8091d4e0…` (MD `af96528c…`, JSON `bbf8a09d…`) / `8da05bff…` (SHA `11b444c0…`, бандл `5d497570…`) |
| Время | VM `19:34:17–19:35:35Z` (78 с); гость `19:35:00–19:35:12Z` (12 с); `finished_at_utc=2027-01-02T19:38:47Z` |

## A: привязка и входы

- **PIN=PASS:** TASK_SHA `3cba148c…` (SHA-256 `b5d30425…`), бандл `8d261e69…`,
  candidate `7dfd16c0…`, parent `411a0b19…`, ref; `docs_head` `9f3b7634…`;
  предыдущий отчёт `cad74d9f…` (MD `d154486e…`, JSON `bc3e6bcd…`), ТЗ `d3b46368…`
  (SHA `81c4ec28…`), план `a2f1c752…`, бандл `acc04798…`; prior `8091d4e0…`
  (MD `af96528c…`, JSON `bbf8a09d…`) и `8da05bff…`; 4 изменённых пути и 198 путей
  совпали; `src`, `vpn_ui`, `packaging`, `.github`, `tests/run_unit_ci.sh` не
  изменены.
- **Входы (4/4, ведомость `9cf9b871…`, 4 строки):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `parent.tar` | 4280320 | `bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a` |
| `candidate.tar` | 4290560 | `140d6900276ab2481d3aeb71217be5e03062a80fcab6a077a81f10a64cff0219` |
| `changed` | 134 | `ee8b4928dd4ed54a78be670193b8b73f96af2f4b937e9c8695a9043975e90bdc` |
| `paths` | 4936 | `6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2` |

Содержимое входной ведомости `SHA256SUMS`:

```
bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a  parent.tar
140d6900276ab2481d3aeb71217be5e03062a80fcab6a077a81f10a64cff0219  candidate.tar
ee8b4928dd4ed54a78be670193b8b73f96af2f4b937e9c8695a9043975e90bdc  changed
6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2  paths
```

- Изменены 4 пути: `docs/helpers/acceptance_test_gate.py`,
  `tests/test_acceptance_gate.py`, `tests/test_release_ci_evidence.py`,
  `tests/test_release_ci_summary.py` (один обработчик и три модуля тестов).

## B: REPRO, FOCUS, REGRESSION, LINT

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`; две чистые копии из `parent.tar`/`candidate.tar`;
в родителя скопированы только три тестовых файла кандидата; Python 3.12.3,
pytest 8.4.2.

### REPRO (родитель + три тестовых файла кандидата): 10/10 целевых падений, rc=1

| # | Тест | Причина на родителе |
| --- | --- | --- |
| 1 | `test_junit_totals_reject_unrecorded_root_outcome[errors]` | DID NOT RAISE junit_unrepresented_error — ложная декларация errors в корневом testsuites принята |
| 2 | `test_junit_totals_reject_unrecorded_root_outcome[failures]` | DID NOT RAISE junit_unrepresented_error — ложная декларация failures в корневом testsuites принята |
| 3 | `test_junit_totals_reject_shift_between_siblings[errors-error]` | DID NOT RAISE junit_unrepresented_error — перестановка errors между соседями принята при той же общей сумме |
| 4 | `test_junit_totals_reject_shift_between_siblings[failures-failure]` | DID NOT RAISE junit_unrepresented_error — перестановка failures между соседями принята при той же общей сумме |
| 5 | `test_junit_totals_accept_nested_faults_once` | ValueError junit_unrepresented_error — корректный вложенный отчёт с error и failure отклонён и/или учтён повторно |
| 6 | `test_junit_totals_check_nested_containers[tests="2"]` | DID NOT RAISE junit_unrepresented_case — ошибочный промежуточный счётчик tests пропущен |
| 7 | `test_junit_totals_check_nested_containers[skipped="1"]` | DID NOT RAISE junit_unrepresented_skip — ошибочный промежуточный счётчик skipped пропущен |
| 8 | `test_junit_totals_reject_duplicate_skip` | DID NOT RAISE junit_outcome — повторный skipped в одном случае не отклонён |
| 9 | `test_junit_totals_reject_hidden_collection_error` | assert 0 == 2 (evidence.main вернул 0) — скрытая ошибка сбора только в итогах принята |
| 10 | `test_junit_totals_reject_inconsistent_combined_report` | assert 0 == 2 (summary.main вернул 0) — несогласованный общий JUnit принят |

- Импорт, отсутствие XML, пустая коллекция и посторонние падения в эти 10 случаев не
  входили; все причины — дефекты родителя, а не кандидата.

### FOCUS (кандидат): 14/14, без пропусков

- 10 идентификаторов REPRO входят в FOCUS (**10/10**); ещё 4 проверки:

| Тест | Что подтверждает |
| --- | --- |
| `test_junit_leaf_requires_its_own_fault_counter[errors-error]` | прямой сбой без собственного errors отклонён |
| `test_junit_leaf_requires_its_own_fault_counter[failures-failure]` | прямой сбой без собственного failures отклонён |
| `test_junit_declared_counts_are_unsigned_decimal[-1]` | отрицательный счётчик отклонён |
| `test_junit_declared_counts_are_unsigned_decimal[0_0]` | недесятичная запись 0_0 отклонена |

- Три идентификатора вложенных итогов (error/skipped/failure); перестановка между
  соседями отклоняется при правильной общей сумме; для противоречивого JUnit обе
  команды возвращают **rc=2, ok=false**: `evidence` — `issues=["invalid_ci_evidence"]`,
  `summary` — `error="invalid_or_inconsistent_release_reports"`.
- Контракт общего обработчика: фактические случаи пересчитываются в каждой группе
  снизу вверх, раздельно сверяются `tests`, `skipped`, `errors`, `failures`, неоднозначный
  исход одного случая отклоняется; итоговые ошибки `testsuites` учитываются.

### REGRESSION: 126/126

- `test_acceptance_gate` 20, `test_release_ci_evidence` 38,
  `test_release_ci_summary` 47, `test_release_ci_provenance` 21 — **126/126 passed**,
  0 skip/fail; пересечение FOCUS с REGRESSION — 0; на кандидате **140 уникальных**
  случаев (14 + 126), ни один не потерян и не удвоен.
- Покрыты нормализация сообщения и подписи сбоя, дубликаты, непредставленные исходы,
  контроль исходного JUnit и фокусных XML, хеши входов, прежние группы Qt, точные
  пороги 85/80 (0 на границе, 2 ниже любого порога), случай Junit-сбоя с низким
  покрытием (обе причины) и отказы `.sha256` до вызова `gh` на подменах. Общий
  контракт XML изменён, поэтому прежние случаи включены в регрессию; полные Unit, Qt,
  Node и Actions не повторялись.

### LINT — BLOCKED

`ruff 0.17.5` отсутствует в VM и на хосте; инструмент не скачивался. LINT не
запускался; остальные обязательные фазы прошли, поэтому PASS допустим при BLOCKED
только в LINT.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA 3cba148c (sha256 b5d30425…), бандл 8d261e69…, candidate 7dfd16c0, parent 411a0b19, ref; docs_head 9f3b7634…; предыдущий отчёт cad74d9f (MD d154486e…/JSON bc3e6bcd…), ТЗ d3b46368 (SHA 81c4ec28…), план a2f1c752, бандл acc04798…; prior 8091d4e0/8da05bff; 4 изменённых пути; 198 путей; 4 входа (ведомость 9cf9b871…) |
| **REPRO** | **PASS** | Родитель 411a0b19 с тремя тестовыми файлами кандидата, фильтр test_junit_totals: 10/10 целевых падений, rc=1. Приняты 2 ложные декларации errors/failures в корне и 2 перестановки между соседями; отклонён 1 корректный вложенный отчёт с двумя типами отказа; пропущены 2 промежуточных счётчика tests/skipped; не отклонён повторный skipped; evidence и summary на согласованных данных с ошибкой только в итогах вернули 0 вместо 2. Все 10 причин — дефекты родителя; импорт/отсутствие XML/пустая коллекция/посторонние падения не участвовали. |
| **FOCUS** | **PASS** | Кандидат: 14/14 passed, 0 skip/fail. 10 идентификаторов REPRO входят в FOCUS (10/10); ещё 4: leaf без собственного errors/failures (2), отрицательный -1 и 0_0 (2). Три идентификатора вложенных итогов (error/skipped/failure); перестановка между соседями отклоняется при правильной общей сумме; противоречивый JUnit: обе команды rc=2, ok=false — evidence возвращает invalid_ci_evidence, summary — invalid_or_inconsistent_release_reports. |
| **REGRESSION** | **PASS** | 126/126 passed, 0 skip/fail: test_acceptance_gate 20, test_release_ci_evidence 38, test_release_ci_summary 47, test_release_ci_provenance 21. Пересечение FOCUS с REGRESSION — 0; на кандидате 140 уникальных случаев. Покрыты нормализация сообщений и подписи сбоя, дубликаты, непредставленные исходы, контроль исходного JUnit и фокусных XML, хеши входов, прежние группы Qt, пороги 85/80 (0 на границе, 2 ниже любого порога), обе причины junit_failures+coverage_lines и отказы .sha256 до gh на подменах. |
| **UNIQUE** | **PASS** | 14 FOCUS + 126 REGRESSION = 140 уникальных случаев; пересечение пусто; 10 идентификаторов REPRO совпали с FOCUS; ни один случай не потерян и не учтён дважды. |
| **LINT** | **BLOCKED** | ruff 0.17.5 отсутствует в VM и на хосте; не скачивался; LINT не запускался. Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT. |
| **SCOPE** | **PASS** | Общий контракт XML изменён, поэтому прежние случаи включены в регрессию; полные Unit, Qt, Node и Actions не повторялись. Изменены 1 обработчик и 3 модуля тестов; src/vpn_ui/packaging/.github/tests/run_unit_ci.sh не затронуты. |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (78 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; phases/logs.sha256/summary и обе ведомости проверены на хосте |

## Результаты, ведомости и SHUTDOWN

- 5 файлов результата: `phases` (`17b78836…`), `logs.sha256` (`334a6748…`),
  `summary` (`792a8c3e…`), `SHA256SUMS` (`4cc1a26b…`), `SHA256SUMS.sha256`
  (`88d8a7f0…`). Содержимое `SHA256SUMS`:

```
17b78836db3833c7299d971b68060a87f5c26d617dcff27449369c8d775cc774  phases
334a6748ae8c9c868eeb30bc31d251e396b382d6a20256f4abe1fb338a95f24c  logs.sha256
792a8c3e5b0c22f91f17d0876d506bd7fc00173a0bc86b9b4e2ce9ebf8521862  summary
```

  `SHA256SUMS.sha256`:

```
4cc1a26b727ee6f1143d310eb20646e0f52d54258e7376653c913038bc1fb29b  SHA256SUMS
```

- `logs.sha256` (SHA-256 `334a6748…`): 6 файлов — `REPRO/FOCUS/REGRESSION` логи и XML;
  сырые логи и XML оставлены в VM.

```
e8e2d734b7b5f9bd140626e07f050b64232985fcaf78504d9b278e3ee32fb6a8  FOCUS.log
4b5a9a918a01c8018845a55f873b19bfbb8f6a783671ae602fff96d775258688  REGRESSION.log
af6f4820a8cbb626a2c4828b0bd182dbf9dfc1b3cb8efa28c64312c0201e5678  REPRO.log
e1ba17141cb8cfa0dbb9052ce9a7648698064d41f192f9620e5bc915c4bdb208  FOCUS.xml
37fb24598257d61bd7e1a59e93b503ba84a20e6fd21bbcaa390d3f845f3cdc1b  REGRESSION.xml
174e610b9791dd80c4228ea9c6cbc72d3a2efdafbda3f096f25feec1da0878b5  REPRO.xml
```

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=78`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `JT_INNER_RC=0`, `JT_END_UTC=19:35:12Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

## Первая причина и остаток

- **Первая причина (REPRO, ожидаемо):** общий обработчик родителя суммировал
  `errors`/`failures` групп `testsuite`, пропускал итоговые ошибки `testsuites` и
  повторно учитывал вложенные отказы; два противоположных расхождения в соседних
  группах могли взаимно погаситься. Кандидат это исправляет (FOCUS 14/14). Продуктовых
  дефектов кандидата и неожиданных сбоев нет.
- **Остаток:** `LINT=BLOCKED` до появления `ruff 0.17.5`; полные Unit, Qt, Node и
  Actions не повторялись по условиям задачи; Android отложен, сборка APK и телефонное
  испытание — вне этого прохода.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`), синтетические JUnit
XML и подмена `gh`; реальные CI/Actions, шлюз, службы, подписки, GUI, Android и
сборки не затрагивались. На хосте — только Git, чтение свойств Data, сверка SHA,
подготовка входов, управление VM и публикация. Сырые логи, XML, архивы и приватные
пути не публикуются. Собственный временный каталог `junit-…` удалён после проверки и
переноса результатов; рабочие данные и копии пользователя сохранены.

## Вывод

`PIN=PASS`, `REPRO=PASS` (10/10 целевых падений), `FOCUS=PASS` 14/14, `REGRESSION=PASS`
126/126 (140 уникальных, пересечение 0), `LINT=BLOCKED`, `SHUTDOWN=PASS`,
**`OVERALL=PASS`**; `CI=NOT_RUN`. Сверка итогов JUnit по группам принята.
