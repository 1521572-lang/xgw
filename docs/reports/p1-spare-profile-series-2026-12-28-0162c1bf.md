# ThinkCentre · P1 · Пять ступеней проверки профилей при параллельных сканах (итог: PASS)

**Итог: PASS — привязка и парное сравнение старого и исправленного демона на одинаковых
входах выполнены: при 3, 12 и 36 запасных оба варианта делают 8 сборок и одинаковое число
проб (11, 44, 132); старый код (75272266) делает 3 отбрасывания и 5 применений, исправленный
(239b938e) — 0 отбрасываний и 8 применений; 13/13 прежних случаев фокуса и 358/358 контрактов
наблюдения пройдены.**
`PIN=PASS`; `TREE=PASS` (добавлен только `tests/test_spare_profile_series.py`, дельта
поставки нулевая, 38 имён от v0.2.0); `TARGET_HEADS=MATCH`; `INPUTS=PASS`;
`REFERENCE=PASS` (ожидаемые отказы старого кода); `SERIES=PASS` (3/3); `FOCUS=PASS` (13/13);
`COMPARE=PASS` (SERIES=3/3, FOCUS=13/13); `CONTRACTS=PASS` **358/358**; `READINESS=SKIPPED`;
`HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `install_possible=false`;
`OVERALL=PASS`. Кандидат наследует исправление демона из `239b938e`, меняет только тест и для
установки R2 не предназначен; рабочая система не затрагивалась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-spare-profile-series-2026-12-28-0162c1bf` |
| SHA ТЗ / SHA-256 карточки | `46bdc42ad47150e750b6dbee326d6b522ea6b3b1` / `f3bcad0d4dc759154e02bd3fd04a1cdd66a4c40c2e1f79886a03795f09a5843f` |
| Кандидат | `0162c1bf70270ad741cd74df5cd51c6ad77979b9` |
| Родитель / основа бандла | `239b938e736e768b6b52371dcbb7e35f39f37a6f` / `239b938e736e768b6b52371dcbb7e35f39f37a6f` |
| Старая версия для сравнения | `75272266c322da657b2b4d0071f8a2691d01f4b0`; `reference.tar` `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Ветка и SHA-256 бандла | `refs/heads/codex/spare-profile-series-20261228`; `b9093a43b5b88263db4383fbc38ed268341f92cb9f2abcb8453c3da66f89e8c8` |
| `candidate.tar` / `parent.tar` | `a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862` / `536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7` |
| Отчёт R1 (batching, apply-R11) / его ТЗ | `e22ea99f2d445f363597cd28f3d10fe77d0a60bd` / `33e199ed20faa1c0c0f50cfc3bb888d25f87a548`; MD `3c7c0501cae5b3f79d767cabd8a1877e109bf3a055387c6de4baff884c6b9734`, JSON `2d74b37fb7fbe36a91dad22547d69c6fc3a8052076d53d6a62cd5c1149266c8c` |
| Отчёт преддопуска R1 (recovered-quiet) | `787b6c57094b18847d844641aab5a76cd46a8ed2`; MD `09ca3d0a…`, JSON `5fa30e66…` |
| TREE / identity | `identity.json` `599227f1f235ece1762c8e7261db2e866d565c57b39f4f0a14a6c1738dccfe51`; `files` `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` (1 файл: `tests/test_spare_profile_series.py`); `release-files` пуст (SHA-256 пустого `e3b0c442…`); `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`); `target...candidate` = `0←77`; `reference_r2` `2adffdd9…` (справочно) |
| Входы (8) | `candidate.tar` `a272cd5f…`, `parent.tar` `536e4c11…`, `reference.tar` `d3a4c070…`, `names` `3ece6640…`, `files` `9ec63088…`, `release-files` (пуст), `previous.json` `2d74b37f…`, `health.json` `5fa30e66…`; `sources.sha256` `e90d090f…` |
| Время отчёта | `started_at_utc=2026-12-28T09:27:20Z`, `finished_at_utc=2026-12-28T09:30:19Z` |

## Результаты по этапам

| Этап | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `09:27:20–09:27:28Z`; `task^=e22ea99f`, `prev^=00773809`, `prev^^=33e199ed`, `base^=75272266`, `prev^^^=0d0805a1`, `prev^^^^=d4c869f3`; карточка, бандл, batching-отчёт (`e22ea99f`), recovered-quiet-отчёт (`787b6c57`), `previous.json` (`2d74b37f…`), `health.json` (`5fa30e66…`), `candidate.tar`, `parent.tar`, `reference.tar`, `files` (1), `names`, `heads` сверены; refs совпали; `cmp` подтвердил: `src/src/xgw/daemon.py` = `parent`, `reference` = коммит `75272266`, тест в `reference` = кандидатский |
| `TREE` | **PASS** | 1 изменённый файл — только `tests/test_spare_profile_series.py`; дельта поставки нулевая (`release-files` пуст); от v0.2.0 — 38 имён; `target...candidate` = `0←77` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `0162c1bf…` |
| `INPUTS` | **PASS** | 8 входов; `sources.sha256` `e90d090f…`; размеры/хеши `candidate.tar`, `parent.tar`, `reference.tar` совпали; `reference` = старая версия `75272266` + тест |
| `REFERENCE` | **PASS (ожидаемый отказ)** | `09:27:28–09:28:17Z`, `RC=1`, 49 с; 3 случая серии (3/12/36 запасных) — **failure** у всех трёх на `metrics["discards"] == 0`; старый код: 8 сборок, **3 отбрасывания**, **5 применений**; пробы 11/44/132, обучено 2/8/24, возвращено на базу 1/4/12, раунды `[2,2,2,1,1]` |
| `SERIES` | **PASS** | `09:28:17–09:29:07Z`, `RC=0`, 50 с; **3/3 passed**; исправленный демон: 8 сборок, **0 отбрасываний**, **8 применений**; пробы те же — **11/44/132**, обучено 2/8/24, возвращено 1/4/12, раунды `[2,2,2,1,1]` |
| `FOCUS` | **PASS** | `09:29:07–09:29:37Z`, `RC=0`, 30 с; **13/13 passed** |
| `COMPARE` | **PASS** | `COMPARE=PASS SERIES=3/3 FOCUS=13/13`: число проб у старого и нового демона одинаково (11/44/132); сборок одинаково (8); отбрасывания 3→0; применения 5→8; сохранение двух участников и возврат запасных на базу подтверждены; раунды совпали |
| `CONTRACTS` | **PASS** | `RC=0`, 8,30 с: **358/358 passed**, 0 failed/skipped; группы: `test_release_health_watch` 103, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 32, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `50691bb0…` |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; рабочая система не затрагивалась |

## Парное сравнение по ступеням (одинаковый порядок сканов)

| Запасных | Пробы (old = new) | Обучено | Возвращено на базу | Сборки (old = new) | Отбрасывания old → new | Применения old → new | Раунды (old = new) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 11 | 2 | 1 | 8 | 3 → 0 | 5 → 8 | `[2,2,2,1,1]` |
| 12 | 44 | 8 | 4 | 8 | 3 → 0 | 5 → 8 | `[2,2,2,1,1]` |
| 36 | 132 | 24 | 12 | 8 | 3 → 0 | 5 → 8 | `[2,2,2,1,1]` |

- **Подтверждённые факты:** 11, 44 и 132 пробы; два участника сохраняют свои профили; все
  пробы завершены; на базу возвращаются 1, 4 и 12 запасных; старый код отбрасывает 3 сборки
  и применяет 5 профилей; исправленный — 0 отбрасываний и 8 применений; число сборок в обоих
  вариантах равно 8; число проб и порядок раундов не изменились.
- **Ограничение вывода:** в этом стендовом сценарии исправление увеличивает число применений
  профиля (5 → 8) при том же числе сборок и проб; это требует отдельной оценки перед любыми
  выводами о частоте сборок на рабочем шлюзе. Результаты относятся к изолированному стенду с
  подменёнными ядрами/часами/сетью и не подтверждают готовность шлюза.
- **Границы:** только чтение Git и локальные тесты в изолированных каталогах от обычного
  пользователя; рабочие файлы, журнал, службы и сеть не затрагивались; установка R2 не
  выполнялась; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `heads` / `files` / `release-files` / `names` | `4ad96ca767b43f7046f848e80e822e44cc6ab05e20a36a0ef2ac177b84cc3aab` / `599227f1f235ece1762c8e7261db2e866d565c57b39f4f0a14a6c1738dccfe51` / `2cc014757763f9051625a481d0e49998b2d3a9393a0070e5d02521de955e21fe` / `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` |
| `previous.json` / `input/sources.sha256` | `2d74b37fb7fbe36a91dad22547d69c6fc3a8052076d53d6a62cd5c1149266c8c` / `e90d090f3836bdd03cd8be700943066bae1a19238b24de9342ad46c534fd3c8a` |
| `reference.xml` / `reference.log` | `5cccd65a194e5b34ed984fd56359022e9057e8ffc339e9600b9965b81a8e5999` / `381a63cfe34f07897e1ceb6118d05ea19d5364e75ee985d138cae800ff07e372` |
| `series.xml` / `series.log` | `e278e9d25bcb74846ecfa243b72dad470670c11521b8ff36242b4d48c470193f` / `7c0692edc1a67d8804bc339cba011d49ecf727f19f7fdfd3c67327f077a0677f` |
| `focus.xml` / `focus.log` | `2c6a26cff60b8e356197e50d53fe2f63f62b3bda3d46b902fdb482674f5e009b` / `96da3892967e9b82a50f5d9501f958483d0322b731901a6de2a4cc2e28f2a2e3` |
| `compare.log` / `contracts.xml` / `contracts.log` | `f6edff789b2c6e47e619f61ca7f9be0d602b0e11ff82c4d65ffdbbb286e6e958` / `50691bb019be85708d8c6ed57285badf90eafb5ceb3952fc0389f33b618f5aee` / `bed41fd38780c735a1ef542c7cd2ed9d7d9d3a2d55e61cc87b89db2d1f50148d` |

Входы, `identity.json`, `heads`, `files`, `release-files`, `names`, `previous.json`,
JUnit/логи `reference`/`series`/`focus`, `compare.log`, `contracts.xml`/логи и
`sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (добавлен только `tests/test_spare_profile_series.py`, дельта
поставки нулевая, 38 имён, `TARGET_HEADS=MATCH`), `INPUTS=PASS`. Парное сравнение на
одинаковых входах: `REFERENCE=PASS` (старый код, 3 ожидаемых отказа на `discards == 0`,
8 сборок, 3 отбрасывания, 5 применений), `SERIES=PASS` (3/3; 8 сборок, 0 отбрасываний,
8 применений), `FOCUS=PASS` (13/13), `COMPARE=PASS` (SERIES=3/3, FOCUS=13/13). Пробы старого
и нового демона совпали — 11/44/132; сохранены два участника, все пробы завершены, на базу
вернулись 1/4/12 запасных; раунды `[2,2,2,1,1]` совпали. Увеличение применений 5 → 8 при
том же числе сборок требует отдельной оценки перед выводами о частоте сборок на шлюзе.
`CONTRACTS=PASS` **358/358**. `READINESS`, `HOST_READY`, `APPLY`, `HOST_SUDO` — пропущены;
`install_possible=false`; итог задания — **PASS**. Установка R2 не выполнялась; рабочая
версия и состояние ThinkCentre не изменены.
