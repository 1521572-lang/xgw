# ThinkCentre · P1 · A31-P1.4 · Проверка старой ведомости Qt без фокусных XML (итог: PASS)

**Итог: PASS.** На родителе **REPRO: 7 случаев — 2 успешных контроля и 5 целевых
падений** (`rc=1`): `--legacy-qt-groups` без ведомости возвращал 0; точный старый
состав возвращал 0 без `inventory`; пропуск `unit`, лишняя новая группа FreePool и
лишний незафиксированный фокусный XML принимались с 0. Контроли — неверный SHA
ведомости и верный SHA при неверном хеше JUnit — отклонялись с rc=2 и на родителе. На
кандидате **FOCUS 7/7**, **REGRESSION 155/155**, **162 уникальных случая**, пересечение
FOCUS/REGRESSION — 0. **LINT=BLOCKED** (`ruff 0.17.5` отсутствует, не скачивался).
Входы 4/4 (ведомость `a425b1c8…`), изменены 2 пути
(`docs/helpers/release_ci_evidence.py`, `tests/test_release_ci_evidence.py`), 199 путей
совпали; остальные потребители, `src`/packaging/`.github` не затронуты. VM — 81 с,
**SHUTDOWN=PASS**, образ `56c6af44…` не изменён. `HOST_SUDO=SKIPPED`,
`APPLY=SKIPPED`, `CI=NOT_RUN`, `LIVE_GATEWAY=NOT_RUN`, `update_started=false`; Android
отложен и не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-legacy-inventory-2027-01-02-bf6939b1` |
| task_sha / task_sha256 | `6729841a…` / `7a199a79acc01989172a4de337653243a2a006d9e6921ebda62eadab6a8d7f46` |
| candidate / parent | `bf6939b1…` / `959d8ecd…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-legacy-inventory-20270102` / `07ef6cee…` |
| docs_head | `8b2af51d8a914d62923d8dd671cf834b2f21c3bd` |
| previous_report / task | `c0be0231…` (MD `486637e4…`, JSON `3631278d…`) / `8fb674ff…` (SHA `80e055d4…`, план `807d44cd…`, бандл `9563da8e…`) |
| prior_report / task | `abcec647…` (MD `1a45fe22…`, JSON `6b5cc7cf…`) / `6a4e8c4a…` (SHA `5cf2b51c…`, бандл `bc8f261b…`) |
| Время | VM `20:53:28–20:54:49Z` (81 с); гость `20:54:14–20:54:32Z` (18 с); `finished_at_utc=2027-01-02T20:57:35Z` |

## A: привязка и входы

- **PIN=PASS:** TASK_SHA `6729841a…` (SHA-256 `7a199a79…`), бандл `07ef6cee…`,
  candidate `bf6939b1…`, parent `959d8ecd…`, ref; `docs_head` `8b2af51d…`;
  предыдущий отчёт `c0be0231…` (MD `486637e4…`, JSON `3631278d…`), ТЗ `8fb674ff…`
  (SHA `80e055d4…`), план `807d44cd…`, бандл `9563da8e…`; prior `abcec647…` и
  `6a4e8c4a…`; 2 изменённых пути и 199 путей совпали.
- **Входы (4/4, ведомость `a425b1c8…`, 4 строки):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `parent.tar` | 4300800 | `b4d244772c6b7522178d41d4b3e5e2f0073643a491cc9727c5f7a760b9c187f3` |
| `candidate.tar` | 4300800 | `810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be` |
| `changed` | 70 | `cb246607269f4557ef23daba65a20c4985c21d24dc6b93b2d465d522a921c4f8` |
| `paths` | 4957 | `c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b` |

Содержимое входной ведомости `SHA256SUMS`:

```
b4d244772c6b7522178d41d4b3e5e2f0073643a491cc9727c5f7a760b9c187f3  parent.tar
810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be  candidate.tar
cb246607269f4557ef23daba65a20c4985c21d24dc6b93b2d465d522a921c4f8  changed
c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b  paths
```

- Изменены ровно 2 пути: `docs/helpers/release_ci_evidence.py`,
  `tests/test_release_ci_evidence.py`.

## B: REPRO, FOCUS, REGRESSION, LINT

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`; две чистые копии; в родителя скопирован один
тестовый файл кандидата; Python 3.12.3, pytest 8.4.2.

### REPRO: 2 контроля + 5 целевых падений, rc=1 (ожидаемо)

| Случай REPRO | Итог | Причина |
| --- | --- | --- |
| `test_legacy_inventory_requires_manifest` | FAIL | assert 0 == 2: evidence.main([... '--legacy-qt-groups']) вернул 0 без ведомости |
| `test_legacy_inventory_without_focus[complete-0-0]` | FAIL | KeyError: 'inventory' при rc=0 |
| `test_legacy_inventory_without_focus[missing-unit-1-0]` | FAIL | assert 0 == 2: пропуск unit принят |
| `test_legacy_inventory_without_focus[modern-0-1]` | FAIL | assert 0 == 2: лишняя новая группа FreePool принята |
| `test_legacy_inventory_without_focus[unpinned-focus-0-1]` | FAIL | assert 0 == 2: незафиксированный фокусный XML принят |
| `test_legacy_inventory_checks_pins_before_group_names[False]` | PASS | неверный SHA-256 ведомости → rc=2, приоритет отказа сохранён |
| `test_legacy_inventory_checks_pins_before_group_names[True]` | PASS | верный SHA ведомости + другой хеш JUnit → rc=2, приоритет отказа сохранён |

- Импорт и окружение не участвовали; все пять падений — дефекты родителя.

### FOCUS (кандидат): 7/7, без пропусков

| Случай FOCUS (7/7) | Что подтверждено |
| --- | --- |
| `test_legacy_inventory_requires_manifest` | legacy без ведомости → rc=2, invalid_ci_evidence |
| `test_legacy_inventory_without_focus[complete-0-0]` | 0, ok=true, groups=7, focus=0, expected=9, missing=unexpected=changed=0 |
| `test_legacy_inventory_without_focus[missing-unit-1-0]` | rc=2, issues=['manifest_inventory'], missing=1, unexpected=changed=0 |
| `test_legacy_inventory_without_focus[modern-0-1]` | rc=2, issues=['manifest_inventory'], unexpected=1, missing=changed=0 |
| `test_legacy_inventory_without_focus[unpinned-focus-0-1]` | rc=2, issues=['manifest_inventory'], unexpected=1, missing=changed=0 |
| `test_legacy_inventory_checks_pins_before_group_names[False]` | неверный SHA ведомости → rc=2, manifest_sha256, без inventory |
| `test_legacy_inventory_checks_pins_before_group_names[True]` | верный SHA + неверный JUnit → rc=2, manifest_junit, без inventory |

- **Поведение кандидата:** явный `--legacy-qt-groups` включает проверку состава и
  требует `--manifest` + `--manifest-sha256`; без ведомости — `rc=2`,
  `issues=["invalid_ci_evidence"]`. При корректной привязке без фокусных пинов старый
  состав даёт `0`, `ok=true`: `groups=7`, `focus=0`, `expected=9`, `missing=unexpected=changed=0`.
  Пропуск `unit` → `missing=1`; лишняя новая группа FreePool или незафиксированный
  фокусный XML → `unexpected=1`; во всех трёх отказах `rc=2`,
  `issues=["manifest_inventory"]`, остальные счётчики расхождений нулевые. Та же
  ведомость без обоих флагов выбора состава → `0` без `inventory`. Неверный SHA
  ведомости → `manifest_sha256`; верный SHA при неверном хеше JUnit → `manifest_junit`;
  оба `rc=2` без `inventory`. Приватные имена файлов и пути в JSON не выводятся —
  только счётчики и категории.
- **Приоритет отказов:** наличие/форма ведомости → SHA-256 ведомости → разбор
  ведомости и сверка хешей `junit.xml`/`coverage.xml` → проверка фокусных пинов →
  имена групп. Обычная сверка двух итогов по хешам без выбора состава остаётся
  доступной.
- **Разделение механизмов:** `evidence` проверяет имена групп только по закреплённой
  ведомости (хеш-метки), не читая содержимое групповых XML; `summary` читает реальные
  `junit-<suite>.xml`, проверяет принадлежность/уникальность случаев и согласие с общим
  `junit.xml`. В прежнем режиме `--legacy-qt-groups` ожидается набор без
  `test_gui_pool_replies`; в обычном — все 8 групп.

### REGRESSION: 155/155

- `test_acceptance_gate` 32, `test_release_ci_summary` 63,
  `test_release_ci_evidence` 39, `test_release_ci_provenance` 21 — **155/155 passed**,
  0 skip/fail; пересечение FOCUS с REGRESSION — 0; на кандидате **162 уникальных**
  случая (7 + 155). Покрыты современная полная ведомость с фокусными хешами,
  перестановка/замена хешей, пропуск/добавление записи, прежний режим с фокусным XML
  до FreePool, пороги 85/80 и блок объединения JUnit. Полные Unit, Qt, Node и Actions
  не повторялись по условиям задачи.

### LINT — BLOCKED

`ruff 0.17.5` отсутствует в VM и на хосте; не скачивался; LINT не запускался.
Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA 6729841a (sha256 7a199a79…), бандл 07ef6cee…, candidate bf6939b1, parent 959d8ecd, ref; docs_head 8b2af51d…; предыдущий отчёт c0be0231 (MD 486637e4…/JSON 3631278d…), ТЗ 8fb674ff (SHA 80e055d4…), план 807d44cd, бандл 9563da8e…; prior abcec647/6a4e8c4a; 2 изменённых пути; 199 путей; 4 входа (ведомость a425b1c8…) |
| **REPRO** | **PASS** | Родитель 959d8ecd с одним тестовым файлом кандидата, фильтр test_legacy_inventory: 7 случаев, 2 успешных контроля и 5 целевых падений, rc=1. Родитель без ведомости (legacy) → 0 вместо 2; точный старый состав → 0, но inventory отсутствует; пропуск unit → 0 вместо 2; лишняя новая группа FreePool → 0 вместо 2; лишний незафиксированный фокусный XML → 0 вместо 2. Контроли: неверный SHA ведомости и верный SHA + неверный JUnit-хеш отклоняются с rc=2 и на родителе. Импорт/окружение не участвовали. |
| **FOCUS** | **PASS** | Кандидат: 7/7 passed, 0 skip/fail, rc=0; все 7 идентификаторов REPRO входят в FOCUS. legacy без ведомости → 2/invalid_ci_evidence; точный старый состав без фокусных пинов → 0/ok=true, groups=7, focus=0, expected=9, missing=unexpected=changed=0; missing-unit → 2/manifest_inventory с missing=1; modern и unpinned-focus → 2/manifest_inventory с unexpected=1; остальные счётчики нулевые. Та же ведомость без обоих флагов выбора состава → 0 без inventory. Неверный SHA ведомости → manifest_sha256; верный SHA + неверный JUnit → manifest_junit; оба rc=2 без inventory. Приватных имён/путей в выводе нет. |
| **REGRESSION** | **PASS** | 155/155 passed, 0 skip/fail: test_acceptance_gate 32, test_release_ci_summary 63, test_release_ci_evidence 39, test_release_ci_provenance 21. Пересечение FOCUS с REGRESSION — 0; на кандидате 162 уникальных случая. Покрыты современная полная ведомость с фокусными хешами, перестановка/замена хешей, пропуск/добавление записи, прежний режим с фокусным XML до FreePool, пороги 85/80 и блок объединения JUnit. |
| **UNIQUE** | **PASS** | 7 FOCUS + 155 REGRESSION = 162 уникальных случая; пересечение пусто; все 7 идентификаторов REPRO совпали с FOCUS. |
| **SOURCE** | **PASS** | Изменены только docs/helpers/release_ci_evidence.py и tests/test_release_ci_evidence.py; src, packaging, .github, summary, acceptance_gate, run_unit_ci и остальные тесты не затронуты. Проверка имён групп по ведомости (evidence) отделена от чтения групповых XML и сверки случаев (summary). |
| **LINT** | **BLOCKED** | ruff 0.17.5 отсутствует в VM и на хосте; не скачивался; LINT не запускался. Остальные обязательные фазы прошли — PASS допустим при BLOCKED только в LINT. |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (81 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; phases/logs.sha256/summary и обе ведомости проверены на хосте |

## Результаты, ведомости и SHUTDOWN

- 5 файлов результата: `phases` (`17b78836…`), `logs.sha256` (`ca60f5db…`),
  `summary` (`c9c3af3a…`), `SHA256SUMS` (`f81c4031…`), `SHA256SUMS.sha256`
  (`93c8ef03…`). Содержимое `SHA256SUMS`:

```
17b78836db3833c7299d971b68060a87f5c26d617dcff27449369c8d775cc774  phases
ca60f5dba184e352ddb66a4ab97d898ee4da46b60e672da8393445fe433bcbdc  logs.sha256
c9c3af3aad4a587783030a5a1ab14b72fdf22bc09c10fbf4744f1709cd7c06ff  summary
```

  `SHA256SUMS.sha256`:

```
f81c4031a6e576dbec06ff2ac57a26578191176d8b731a6d0de3e0a8212f380b  SHA256SUMS
```

- `logs.sha256` (SHA-256 `ca60f5db…`): 6 файлов; сырые логи и XML оставлены в VM.

```
83b105f2d6a9b3788c2f9af1f6e707d9bca7e22f16179207340734c3c9df88af  FOCUS.log
a73835b3d98d3f390cc05eee47ea2e8546d191a7770f9759463daaa7e7c9dee6  REGRESSION.log
7fa91c10fe47786144b77f162a9703432e02e4f8979bf53503a715bb6292b8f1  REPRO.log
9f8fadfe685ef0a26cd366dfd8758f5c9ecf317f0a235faafe36b5f76739b5bd  FOCUS.xml
13c965c2de291633d981e191d473ed542765a441d96f6a8f6ea29b3e641c77ab  REGRESSION.xml
f97bc23398c2ed30f085b94148f7c313449fca12e7ebfc48220158260ca8b873  REPRO.xml
```

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=81`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `LI_INNER_RC=0`, `LI_END_UTC=20:54:32Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

## Первая причина и остаток

- **Первая причина (REPRO, ожидаемо):** в родителе `959d8ecd` проверка состава
  запускалась только при наличии `--focus-sha256`, поэтому `--legacy-qt-groups` без
  фокусных хешей принимал отсутствие ведомости, пропуск/лишнюю группу и не возвращал
  `inventory` для точного старого состава. Кандидат это исправляет: FOCUS 7/7.
  Продуктовых дефектов кандидата и неожиданных сбоев нет.
- **Остаток:** `LINT=BLOCKED` до появления `ruff 0.17.5`; полные Unit, Qt, Node и
  Actions не повторялись; Android отложен, сборка APK и телефонное испытание — вне
  этого прохода.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`), синтетические
ведомости/XML и подмена `gh`; реальные CI/Actions, файлы реальных прогонов, шлюз,
службы, подписки, GUI, Android и сборки не затрагивались. На хосте — только Git,
чтение свойств Data, сверка SHA, подготовка входов, управление VM и публикация. Сырые
логи, XML, архивы и приватные пути не публикуются. Собственный временный каталог
`legacy-…` удалён после проверки и переноса результатов; рабочие данные и копии
пользователя сохранены.

## Вывод

`PIN=PASS`, `REPRO=PASS` (2 контроля + 5 целевых падений), `FOCUS=PASS` 7/7,
`REGRESSION=PASS` 155/155 (162 уникальных, пересечение 0), `SOURCE=PASS`,
`LINT=BLOCKED`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**; `CI=NOT_RUN`. Проверка старой
ведомости Qt без фокусных XML и приоритет отказов по хешам приняты.
