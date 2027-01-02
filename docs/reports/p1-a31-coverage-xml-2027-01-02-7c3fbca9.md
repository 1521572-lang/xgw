# ThinkCentre · P1 · A31-P1.4 · Размер и формат счётчиков coverage.xml (итог: PASS)

**Итог: PASS.** На родителе **REPRO: 6/6 целевых падений** (`rc=1`): `summary`
принимал `8_5`, `+100`, `80 ` и Unicode-цифру как целые; корректный XML, дополненный
до `MAX_BYTES + 1`, читался целиком и давал 0; неизвестная кодировка дала
необработанный `LookupError` (`xml.etree.ElementTree`, Python 3.12.3; не `ParseError`).
На кандидате **FOCUS 9/9**, **REGRESSION 162/162**, **171 уникальный случай**,
пересечение FOCUS/REGRESSION — 0. **LINT=BLOCKED** (`ruff 0.17.5` отсутствует, не
скачивался). Входы 4/4 (ведомость `13d8bd2a…`), изменены 2 пути
(`docs/helpers/acceptance_test_gate.py`, `tests/test_release_ci_summary.py`), 199
путей совпали; `src`/остальные потребители/packaging/`.github` не затронуты. VM —
81 с, **SHUTDOWN=PASS**, образ `56c6af44…` не изменён. `HOST_SUDO=SKIPPED`,
`APPLY=SKIPPED`, `CI=NOT_RUN`, `LIVE_GATEWAY=NOT_RUN`, `update_started=false`; Android
отложен и не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-coverage-xml-2027-01-02-7c3fbca9` |
| task_sha / task_sha256 | `ccda7e36…` / `1d8a176021adc028a015bece97f24bf3cec5e4303de020d469c95821936c274c` |
| candidate / parent | `7c3fbca9…` / `bf6939b1…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-coverage-xml-20270102` / `676d2703…` |
| docs_head | `68b88b0caf289f55f0352a9e21eb2aaf82dac119` |
| previous_report / task | `6d011d7e…` (MD `b30c8591…`, JSON `9373c000…`) / `6729841a…` (SHA `7a199a79…`, план `8b2af51d…`, бандл `07ef6cee…`) |
| prior_report / task | `c0be0231…` (MD `486637e4…`, JSON `3631278d…`) / `8fb674ff…` (SHA `80e055d4…`, бандл `9563da8e…`) |
| Время | VM `21:22:03–21:23:24Z` (81 с); гость `21:22:49–21:23:07Z` (18 с); `finished_at_utc=2027-01-02T21:26:34Z` |

## A: привязка и входы

- **PIN=PASS:** TASK_SHA `ccda7e36…` (SHA-256 `1d8a1760…`), бандл `676d2703…`,
  candidate `7c3fbca9…`, parent `bf6939b1…`, ref; `docs_head` `68b88b0c…`;
  предыдущий отчёт `6d011d7e…` (MD `b30c8591…`, JSON `9373c000…`), ТЗ `6729841a…`
  (SHA `7a199a79…`), план `8b2af51d…`, бандл `07ef6cee…`; prior `c0be0231…` и
  `8fb674ff…`; 2 изменённых пути и 199 путей совпали.
- **Входы (4/4, ведомость `13d8bd2a…`, 4 строки):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `parent.tar` | 4300800 | `810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be` |
| `candidate.tar` | 4300800 | `b512931362346e854cb34416da9cdd580c98fd5fd1e34f9713c8e74ca8209ffb` |
| `changed` | 70 | `68d586b2c24cc06cb926dccbe0baa5e4bedd9fe36c5099778409e1567b4d3ee7` |
| `paths` | 4957 | `c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b` |

Содержимое входной ведомости `SHA256SUMS`:

```
810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be  parent.tar
b512931362346e854cb34416da9cdd580c98fd5fd1e34f9713c8e74ca8209ffb  candidate.tar
68d586b2c24cc06cb926dccbe0baa5e4bedd9fe36c5099778409e1567b4d3ee7  changed
c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b  paths
```

- Изменены ровно 2 пути: `docs/helpers/acceptance_test_gate.py`,
  `tests/test_release_ci_summary.py`.

## B: REPRO, FOCUS, REGRESSION, LINT

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`; две чистые копии; в родителя скопирован один
тестовый файл кандидата; Python 3.12.3, pytest 8.4.2, XML-парсер
`xml.etree.ElementTree`.

### REPRO: 6/6 целевых падений, rc=1 (ожидаемо)

| Случай REPRO | Вход | Причина на родителе |
| --- | --- | --- |
| `separator` | lines-covered="8_5" | summary rc=0 вместо 2: int('8_5') в Python принят как 85 |
| `sign` | lines-valid="+100" | summary rc=0 вместо 2: int('+100') принят |
| `space` | branches-covered="80 " | summary rc=0 вместо 2: int('80 ') принят |
| `unicode` | branches-valid="&#xFF11;00" (Unicode-цифра) | summary rc=0 вместо 2: int('１00') принят |
| `oversize` | корректный XML + пробелы до MAX_BYTES+1 (16 777 217 Б) | summary rc=0 вместо 2: read_coverage читал файл до конца без лимита |
| `encoding` | <?xml version="1.0" encoding="x-unknown-coverage"?> | необработанный LookupError: unknown encoding: x-unknown-coverage из read_coverage/ElementTree, CLI не вернул JSON |

- Все шесть — дефекты родителя; импорт, ресурсы и тайм-ауты не участвовали.
- **Контроль парсера:** на Python 3.12.3 `xml.etree.ElementTree` при неизвестной
  объявленной кодировке бросает `LookupError`, а не `ParseError`; поэтому в родителе
  это необработанное исключение, а не штатный JSON. Кандидат переводит его в
  `coverage_encoding` и отдаёт rc=2.

### FOCUS (кандидат): 9/9, без пропусков

| Случай FOCUS (9/9) | Наблюдение |
| --- | --- |
| `test_coverage_xml_contract_rejects_invalid_input[separator]` | summary rc2 error=invalid_or_inconsistent_release_reports; evidence rc2 issues=[invalid_ci_evidence]; один JSON без трассировки |
| `test_coverage_xml_contract_rejects_invalid_input[sign]` | то же: 2/2, ok=false, корректный JSON |
| `test_coverage_xml_contract_rejects_invalid_input[space]` | то же: 2/2, ok=false, корректный JSON |
| `test_coverage_xml_contract_rejects_invalid_input[unicode]` | то же: 2/2, ok=false, корректный JSON |
| `test_coverage_xml_contract_rejects_invalid_input[oversize]` | то же: 2/2, ok=false, корректный JSON; лимит MAX_BYTES до разбора |
| `test_coverage_xml_contract_rejects_invalid_input[encoding]` | то же: 2/2, ok=false, корректный JSON; LookupError преобразован в coverage_encoding |
| `test_coverage_xml_contract_keeps_exact_limits[085-False-0]` | XML с 085/0100 и 080/0100 (ведущие нули): rc0 у обеих команд, coverage [85,100] и [80,100] |
| `test_coverage_xml_contract_keeps_exact_limits[085-True-0]` | тот же XML, дополненный пробелами ровно до 16 777 216 Б: rc0 у обеих команд, coverage [85,100] и [80,100] |
| `test_coverage_xml_contract_keeps_exact_limits[084-False-2]` | 084/0100 и 080/0100: rc2 у обеих, coverage [84,100] и [80,100]; summary coverage_shortfalls=['lines'], evidence issues=['coverage_lines'] |

- **Контракт `read_coverage`:** читает сырые байты, `MAX_BYTES + 1` (лимит
  **16 777 216** байт), при превышении — `coverage_size`; разбирает байты;
  `LookupError` → `coverage_encoding`; все четыре счётчика обязаны быть ASCII-
  десятичными (`isascii()` и `isdecimal()`), затем `int()` и проверка
  `0 <= covered <= total`, `total > 0`. Ведущие нули допустимы (`085` = 85).
- **Общее использование:** `read_coverage` применяется при объединении XML в
  `run_unit_ci.sh` и в `release_ci_summary`; `release_ci_evidence` читает байты под
  тем же лимитом, хеширует их и применяет `coverage_counts` к разобранному корню.
- **Границы:** XML с `085/0100` и `080/0100` и такой же, дополненный пробелами ровно
  до 16 777 216 Б, дают 0 у обеих команд и `coverage` `[85,100]`/`[80,100]`. При
  `084/0100` и `080/0100` обе команды возвращают 2, `coverage` `[84,100]`/`[80,100]`,
  `summary` — `coverage_shortfalls=["lines"]`, `evidence` — `issues=["coverage_lines"]`.
  Корректный отчёт ниже порога отделён от непригодного файла.

### REGRESSION: 162/162

- `test_acceptance_gate` 32, `test_release_ci_summary` 63,
  `test_release_ci_evidence` 46, `test_release_ci_provenance` 21 — **162/162 passed**,
  0 skip/fail; пересечение FOCUS с REGRESSION — 0; на кандидате **171 уникальный**
  случай (9 + 162). Покрыты точные границы 85/80 без округления, старая ведомость Qt,
  последовательность проверки хешей, порядок публикации общего XML и прежние
  контракты. Полные Unit, Qt, Node и Actions не повторялись по условиям задачи.

### LINT — BLOCKED

`ruff 0.17.5` отсутствует в VM и на хосте; не скачивался; LINT не запускался.
Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA ccda7e36 (sha256 1d8a1760…), бандл 676d2703…, candidate 7c3fbca9, parent bf6939b1, ref; docs_head 68b88b0c…; предыдущий отчёт 6d011d7e (MD b30c8591…/JSON 9373c000…), ТЗ 6729841a (SHA 7a199a79…), план 8b2af51d, бандл 07ef6cee…; prior c0be0231/8fb674ff; 2 изменённых пути; 199 путей; 4 входа (ведомость 13d8bd2a…) |
| **REPRO** | **PASS** | Родитель bf6939b1 с файлом tests/test_release_ci_summary.py кандидата и исходным acceptance_test_gate.py: 6/6 целевых падений, rc=1. Summary принял 8_5 (85), +100, '80 ' и Unicode-цифру как целые; корректный XML, дополненный до MAX_BYTES+1, прочитал целиком и вернул 0; неизвестная кодировка дала необработанный LookupError (ElementTree Python 3.12.3, не ParseError). Импорт/ресурсы/тайм-ауты не участвовали. |
| **FOCUS** | **PASS** | Кандидат: 9/9 passed, 0 skip/fail, rc=0. Все 6 идентификаторов REPRO входят в FOCUS. На шести некорректных входах обе команды возвращают 2, ok=false и по одному корректному JSON без трассировки: summary error=invalid_or_inconsistent_release_reports, evidence issues=['invalid_ci_evidence']. XML с ведущими нулями 085/0100 и 080/0100 даёт 0 у обеих команд и coverage [85,100]/[80,100]; тот же XML, дополненный пробелами ровно до 16 777 216 Б, также 0. При 084/0100 и 080/0100 обе команды возвращают 2, coverage [84,100]/[80,100]; summary coverage_shortfalls=['lines'], evidence issues=['coverage_lines']; корректный отчёт ниже порога отделён от непригодного файла. |
| **REGRESSION** | **PASS** | 162/162 passed, 0 skip/fail: test_acceptance_gate 32, test_release_ci_summary 63, test_release_ci_evidence 46, test_release_ci_provenance 21. Пересечение FOCUS с REGRESSION — 0; на кандидате 171 уникальный случай. Покрыты точные границы 85/80 без округления, старая ведомость Qt, приоритет проверки хешей, порядок публикации общего XML и прежние контракты. |
| **CONSISTENCY** | **PASS** | read_coverage теперь применяет MAX_BYTES (16 МиБ) до разбора, требует ASCII-десятичные цифры во всех четырёх счётчиках (ведущие нули допустимы), переводит LookupError в coverage_encoding. read_coverage используется при объединении XML и в summary; evidence применяет coverage_counts к уже прочитанным и хешированным байтам с тем же лимитом. |
| **UNIQUE** | **PASS** | 9 FOCUS + 162 REGRESSION = 171 уникальный случай; пересечение пусто; 6 идентификаторов REPRO совпали с FOCUS. |
| **LINT** | **BLOCKED** | ruff 0.17.5 отсутствует в VM и на хосте; не скачивался; LINT не запускался. Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT. |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (81 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; phases/logs.sha256/summary и обе ведомости проверены на хосте |

## Результаты, ведомости и SHUTDOWN

- 5 файлов результата: `phases` (`17b78836…`), `logs.sha256` (`3766a285…`),
  `summary` (`dab713a1…`), `SHA256SUMS` (`952cb57f…`), `SHA256SUMS.sha256`
  (`b77a9e63…`). Содержимое `SHA256SUMS`:

```
17b78836db3833c7299d971b68060a87f5c26d617dcff27449369c8d775cc774  phases
3766a285be31d0e4a493fa41b76a5302d0dd17634d9b1369d06482d371902fa5  logs.sha256
dab713a17af2b3b422f1a2a6da8dc904dcceac335b6a4aa83599190e9d44b7a8  summary
```

  `SHA256SUMS.sha256`:

```
952cb57f987b10bd1227814b8f622ead18391a2de3e85d6eb0732c7ef44720ef  SHA256SUMS
```

- `logs.sha256` (SHA-256 `3766a285…`): 6 файлов; сырые логи и XML оставлены в VM.

```
93983fb8b8c70ace3a4720095bc8c93dcaab4df54ace244807cd94a862774424  FOCUS.log
98c053740f6cacf376a47a9ee21e060760e3e4dbd070cc58da5b0bbc307de057  REGRESSION.log
fbd551748d54b4963bad37a1d989ed0723898e519059d63372853cb304c71153  REPRO.log
bf0eb6ee68f951d13e3c61fb6202c095ce6efb7b3fd9bf8f7f405519e5e44977  FOCUS.xml
524709deb806fd18a499699a0b69bfdc549e883b8d1a059d35b7c72aacb7476d  REGRESSION.xml
55f72ed2bd1ba2e0160322ba24db71e719ccd2f5e46e24187e0a89ad6f139710  REPRO.xml
```

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=81`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `CX_INNER_RC=0`, `CX_END_UTC=21:23:07Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

## Первая причина и остаток

- **Первая причина (REPRO, ожидаемо):** на родителе `bf6939b1` `read_coverage` читал
  XML без лимита через `ET.parse` и принимал любые `int()`-совместимые записи
  счётчиков; неизвестная кодировка не обрабатывалась. Кандидат это исправляет:
  FOCUS 9/9. Продуктовых дефектов кандидата и неожиданных сбоев нет.
- **Остаток:** `LINT=BLOCKED` до появления `ruff 0.17.5`; полные Unit, Qt, Node и
  Actions не повторялись; Android отложен, сборка APK и телефонное испытание — вне
  этого прохода.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`), синтетические
`coverage.xml` и подмена `gh`; реальные CI/Actions, файлы реальных прогонов, шлюз,
службы, подписки, GUI, Android и сборки не затрагивались. На хосте — только Git,
чтение свойств Data, сверка SHA, подготовка входов, управление VM и публикация. Сырые
логи, XML, архивы и приватные пути не публикуются. Собственный временный каталог
`coverage-…` удалён после проверки и переноса результатов; рабочие данные и копии
пользователя сохранены.

## Вывод

`PIN=PASS`, `REPRO=PASS` (6/6 целевых падений), `FOCUS=PASS` 9/9, `REGRESSION=PASS`
162/162 (171 уникальный, пересечение 0), `CONSISTENCY=PASS`, `LINT=BLOCKED`,
`SHUTDOWN=PASS`, **`OVERALL=PASS`**; `CI=NOT_RUN`. Лимит 16 МиБ, ASCII-десятичный
формат счётчиков, обработка неизвестной кодировки и точные пороги 85/80 приняты для
обоих потребителей coverage.xml.
