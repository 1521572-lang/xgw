# ThinkCentre · P1 · A31-P1.4 · Пороги покрытия в двух отчётах о выпуске (итог: PASS)

**Итог: PASS.** Дефект родителя воспроизведён на **REPRO**: 5 случаев — 1 успех на
границе и 4 целевых падения (три случая `summary` возвращают 0 вместо 2; в четвёртом
`evidence` возвращает 2, но теряет причину `coverage_lines`, сохраняя хеши обоих XML).
На кандидате **FOCUS 5/5**, **REGRESSION 121/121**; уникальных пар 126, пересечение
FOCUS/REGRESSION — 0. **LINT=BLOCKED** (ruff 0.17.5 отсутствует, не скачивался) —
единственная блокировка, при которой PASS допустим. Входы 4/4 (ведомость
`a8d4bf21…`), изменены 5 путей, 198 путей совпали; поставка и CI-скрипты не
затронуты. VM — 79 с, **SHUTDOWN=PASS**, образ `56c6af44…` не изменён.
`HOST_SUDO=SKIPPED`, `APPLY=SKIPPED`, `CI=NOT_RUN`, `LIVE_GATEWAY=NOT_RUN`,
`update_started=false`; Android отложен и не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-coverage-reports-2027-01-02-411a0b19` |
| task_sha / task_sha256 | `d3b46368…` / `81c4ec28fd207e7aa4ef7526937146d28babf8a1def8dbf35caf578e0fa295b0` |
| candidate / parent | `411a0b19…` / `476af1e2…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-ci-coverage-reports-20270102` / `acc04798…` |
| docs_head | `a2f1c752aca65cf660ca27f3ed1bba828b5754e5` |
| previous_report / task | `8091d4e0…` (MD `af96528c…`, JSON `bbf8a09d…`) / `8da05bff…` (SHA `11b444c0…`, бандл `5d497570…`) |
| Время | VM `17:42:05–17:43:24Z` (79 с); гость `17:42:49–17:42:58Z` (9 с); `finished_at_utc=2027-01-02T17:46:18Z` |

## A: привязка и входы

- **PIN=PASS:** TASK_SHA `d3b46368…` (SHA-256 `81c4ec28…`), бандл `acc04798…`,
  candidate `411a0b19…`, parent `476af1e2…`, ref; `docs_head` `a2f1c752…`;
  предыдущий отчёт `8091d4e0…` (MD `af96528c…`, JSON `bbf8a09d…`), ТЗ `8da05bff…`
  (SHA `11b444c0…`), план `3c30bee3…`, бандл `5d497570…`; 5 изменённых путей и
  198 путей совпали с родителем; `src`, `vpn_ui`, `packaging`, `.github`,
  `tests/run_unit_ci.sh` не изменены.
- **Входы (4/4, ведомость `a8d4bf21…`, 4 строки):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `parent.tar` | 4280320 | `4249d36d15b0247166a159f05bd2eaa5830207f2cf1e81dcc9b23d85e031812b` |
| `candidate.tar` | 4280320 | `bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a` |
| `changed` | 175 | `69877c240e5ceefeb3d2686418d85cb078ba8f28c62f63214623a93433394e8f` |
| `paths` | 4936 | `6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2` |

Содержимое входной ведомости `SHA256SUMS`:

```
4249d36d15b0247166a159f05bd2eaa5830207f2cf1e81dcc9b23d85e031812b  parent.tar
bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a  candidate.tar
69877c240e5ceefeb3d2686418d85cb078ba8f28c62f63214623a93433394e8f  changed
6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2  paths
```

## B: REPRO, FOCUS, REGRESSION, LINT

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`; две чистые копии из `parent.tar` и
`candidate.tar`; в родителя скопированы только два новых модуля тестов; окружение
`PYTHONPATH`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `PYTHONDONTWRITEBYTECODE=1`,
`PIP_NO_INDEX=1`; Python 3.12.3, pytest 8.4.2.

### REPRO (родитель + новые тесты): 5 случаев, 1 успех, 4 целевых падения

| Случай REPRO | Ожидалось | Факт | Итог | Комментарий |
| --- | --- | --- | --- | --- |
| 85000/80000 (boundary) | rc=0 | rc=0 | PASS | точная граница 85% строк и 80% ветвей принята |
| 84999/100000 | rc=2 | rc=0 | FAIL | summary вернул 0 вместо 2; причина lines |
| 100000/79999 | rc=2 | rc=0 | FAIL | summary вернул 0 вместо 2; причина branches |
| 84999/79999 | rc=2 | rc=0 | FAIL | summary вернул 0 вместо 2; обе метрики |
| junit failure + low coverage (evidence) | rc=2 | rc=2 | FAIL | evidence вернул 2, но в причинах только junit_failures; coverage_lines потеряна (хеши обоих XML сохранены) |

- Три случая `summary` возвращают **0 вместо 2**; четвёртый `evidence` возвращает 2,
  но сохраняет только `junit_failures` и теряет `coverage_lines`; хеши обоих XML
  сохранены. Контрольная граница 85000/80000 принята (`rc=0`).
- Это воспроизведение исходного дефекта, а не FAIL кандидата; `REPRO rc=1` ожидаем.

### FOCUS (кандидат): 5/5, без пропусков

| Случай FOCUS | rc | ok | Недостатки |
| --- | --- | --- | --- |
| 85000/80000 | 0 | True | — |
| 84999/100000 | 2 | False | lines |
| 100000/79999 | 2 | False | branches |
| 84999/79999 | 2 | False | lines, branches |
| junit failure + low coverage | 2 | False | junit_failures, coverage_lines |

- Идентификаторы FOCUS совпадают с REPRO (5/5). Матрица — 100000 строк и 100000
  ветвей; при 85000/80000 ожидается `rc=0`, `ok=true`; при 84999/100000,
  100000/79999 и 84999/79999 — `rc=2`, `ok=false` и соответственно `lines`,
  `branches` или обе метрики. Указанные в XML коэффициенты `1,0` результата не
  меняют: решение принимается по абсолютным счётчикам до округления. В пятом случае
  сохранены обе причины `junit_failures` и `coverage_lines`, а также хеши обоих XML.
- Общий код проверяет обе метрики для `release_ci_summary` и `release_ci_evidence`;
  порог применяется к общему отчёту проекта.

### REGRESSION: 121/121

- `test_acceptance_gate` 20, `test_release_ci_evidence` 37,
  `test_release_ci_summary` 43, `test_release_provenance` 21 — **121/121 passed**,
  0 skip/fail. Уникальных пар `classname+name` — **126** (FOCUS 5 + REGRESSION 121);
  пересечение FOCUS и REGRESSION — **0**. Покрыты неполный/некорректный XML, старые
  группы Qt, манифест, хеши отчёта, время, baseline/focus и отказы `.sha256` до
  вызова `gh` на подменах. Число случаев не потеряно и не удвоено.
- Покрытие этой узкой выборки не является покрытием всего XGW; полный Unit, Node и
  Actions не повторялись.

### LINT — BLOCKED

`ruff 0.17.5` отсутствует в VM и на хосте; инструмент не скачивался. LINT не
запускался; это единственная блокировка, остальные обязательные фазы прошли.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA d3b46368 (sha256 81c4ec28…), бандл acc04798…, candidate 411a0b19, parent 476af1e2, ref; docs_head a2f1c752…; предыдущий отчёт 8091d4e0 (MD af96528c…/JSON bbf8a09d…), ТЗ 8da05bff (SHA 11b444c0…), план 3c30bee3, бандл 5d497570…; 5 изменённых путей; 198 путей; 4 входа (ведомость a8d4bf21…) |
| **REPRO** | **PASS** | Родительские три помощника + два новых модуля тестов: 5 случаев, 1 успех на границе и 4 целевых падения ровно как ожидалось. Три случая summary возвращает 0 вместо 2 (84999/100000, 100000/79999, 84999/79999); четвёртый — evidence возвращает 2, но сохраняет только junit_failures и теряет coverage_lines; хеши обоих XML сохранены. Импорт/отсутствие XML/пропуски не причины. Контрольный успех 85000/80000 принят. |
| **FOCUS** | **PASS** | Кандидат: 5/5 passed, 0 skip/fail; идентификаторы FOCUS совпадают с REPRO (5/5). Граница 85000/80000 → rc=0, ok=true; 84999/100000 → rc=2 (lines); 100000/79999 → rc=2 (branches); 84999/79999 → rc=2 (lines+branches); пятый случай сохраняет обе причины junit_failures и coverage_lines и хеши обоих XML. Коэффициенты 1,0 в XML не меняют результат: решение по абсолютным счётчикам до округления. |
| **REGRESSION** | **PASS** | 121/121 passed, 0 skip/fail: test_acceptance_gate 20, test_release_ci_evidence 37, test_release_ci_summary 43, test_release_provenance 21. Уникальных пар classname+name: 126 (FOCUS 5 + REGRESSION 121), пересечение FOCUS и REGRESSION = 0. Покрыты неполный/некорректный XML, старые группы Qt, манифест, хеши отчёта, время, baseline/focus, отказы .sha256 до gh. |
| **LINT** | **BLOCKED** | ruff 0.17.5 отсутствует в VM (и на хосте); инструмент не скачивался; LINT не запускался. Остальные обязательные фазы прошли, поэтому итог PASS возможен при BLOCKED только в LINT. |
| **SCOPE** | **PASS** | Порог применяется к общему отчёту проекта; проверка узкой выборки не является покрытием всего XGW. Полный Unit, Node и Actions не повторялись; изменены 3 вспомогательных модуля и 2 файла тестов; src/vpn_ui/packaging/.github/tests/run_unit_ci.sh не менялись. |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (79 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; phases/logs.sha256/summary и обе ведомости проверены на хосте |

## Результаты, ведомости и SHUTDOWN

- 5 файлов результата: `phases` (`17b78836…`), `logs.sha256` (`2e4b5c01…`),
  `summary` (`7356a77b…`), `SHA256SUMS` (`cd550764…`), `SHA256SUMS.sha256`
  (`73b4a2a5…`). Содержимое `SHA256SUMS`:

```
17b78836db3833c7299d971b68060a87f5c26d617dcff27449369c8d775cc774  phases
2e4b5c01bb8e8758f8a8860455f18aa00e545faf1db1bb504909d96d91119a54  logs.sha256
7356a77b3a2b574afb84a2f59308d66fcbb65c058d2929bb5e928a7fc06cd5f4  summary
```

  `SHA256SUMS.sha256`:

```
cd550764ef2eb60f44ef30283251da763b6a87ec4c8484c1f78a2587f8f5237d  SHA256SUMS
```

- `logs.sha256` (SHA-256 `2e4b5c01…`): 6 файлов — `REPRO/FOCUS/REGRESSION` логи и XML;
  сырые логи и XML оставлены в VM.

```
7b47516496ea86bf2778913c8bff3d5a2d39ed069703db401a5995e692021856  FOCUS.log
785aa38b5e480e32fde5a6e56dcc212e582039768071bb300823ac17645fc93d  REGRESSION.log
13c41b3ea9be7bc746e448c7b173175d7807c774e52c860a18e2166dfc3027c2  REPRO.log
7a9ea7aac632eb2c5c38bff3f5526624adfda6949cbfb99dbc223f2bc43d8414  FOCUS.xml
937dbb67324c59ee0327e86dafd3c451316ef9d8ee16739e1b9be7a74bf297a0  REGRESSION.xml
86c852d8f3ef00e761f3d2cc8ad4b238f13972b3c3780f75050b1f059f45e31e  REPRO.xml
```

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=79`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `CV_INNER_RC=0`, `CV_END_UTC=17:42:58Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

## Первая причина и остаток

- **Первая причина (REPRO, ожидаемо):** в родителе `summary` возвращал 0 при
  84999/100000, 100000/79999 и 84999/79999, а `evidence` терял причину
  `coverage_lines`; кандидат это исправляет (FOCUS 5/5). Продуктовых дефектов
  кандидата и неожиданных сбоев нет.
- **Остаток:** `LINT=BLOCKED` до появления ruff 0.17.5; полный Unit, Node и Actions
  не повторялись по условиям задачи; Android отложен, сборка APK и телефонное
  испытание — вне этого прохода.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`), синтетические
`coverage.xml` и подмена `gh`; реальные CI/Actions, шлюз, службы, подписки, GUI,
Android и сборки не затрагивались. На хосте — только Git, чтение свойств Data,
сверка SHA, подготовка входов, управление VM и публикация. Сырые логи, XML, архивы
и приватные пути не публикуются. Собственный временный каталог `coverage-…` удалён
после проверки и переноса результатов; рабочие данные и копии пользователя
сохранены.

## Вывод

`PIN=PASS`, `REPRO=PASS` (5 случаев: 1 успех + 4 целевых падения), `FOCUS=PASS`
5/5, `REGRESSION=PASS` 121/121 (уникальных 126, пересечение 0), `LINT=BLOCKED`,
`SHUTDOWN=PASS`, **`OVERALL=PASS`**; `CI=NOT_RUN`. Пороги 85% строк и 80% ветвей
проверены по абсолютным счётчикам в обоих путях приёмки; узкая выборка не является
покрытием всего XGW.
