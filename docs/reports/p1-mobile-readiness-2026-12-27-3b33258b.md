# ThinkCentre · P1 · Преддопуск архива с группой «Мобильный интернет» (итог: BLOCKED)

**Итог: BLOCKED — привязка и контракты приняты, 20-минутная серия наблюдения собрана полностью
(`OBSERVED`, `start_fresh_check=true`), строгий преддопуск D выполнен один раз и штатно
заблокирован (`RC=3`, `blocked_by=[XGW_ASSEMBLY_IDLE_UNCONFIRMED]`): сборка `ready`, а не `idle`,
поэтому окно стабильности 300 с не подтверждено; `HOST_READY=BLOCKED`, установка не разрешена.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`CONTRACTS=PASS` (257/257; см. примечание о ожидаемых 243); `PRIOR_XML=PASS` (221/221);
`OBSERVATION=OBSERVED`; `WD_CYCLES=PASS`; `MEMBER_PATTERN=HEALTHY` (5/0/0 в финале);
`ROTATION_DELTA=OBSERVED`; `READINESS=BLOCKED` (RC=3); `HOST_READY=BLOCKED`;
`HOST_SUDO/PRIORITY_CHANGE/HOST_RELOAD/APPLY=SKIPPED`; `LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`;
`NATIVE_BUILD/CI=NOT_RUN` (приняты ранее по `9f2517b6`); `install_possible=false`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-readiness-2026-12-27-3b33258b` |
| SHA ТЗ / SHA-256 карточки | `453c30c6b129c8f513dd80e0dff13be4ab84a8ac` / `4c8678ee0b8e41cf12545b5dc12bb7def60028659e511f77cd714c0c683cf077` |
| Кандидат | `3b33258b71041fbe5ba92128764275b5094577ee` |
| Родитель / основа бандла | `4a2b644533651a0f0c4e22b2bdc34f15b43c5f96` / `4a2b644533651a0f0c4e22b2bdc34f15b43c5f96` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-readiness-20261227`; `5f77b08795b0f588c675f20712d7a72a654eaa12d2a71b8e64ca2f179c10c12d` |
| `candidate.tar` / `parent.tar` | `64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e` / `990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df` |
| Отчёт R1 (нативный) / его ТЗ | `9f2517b64a09726aab3f66acc645c43c4d65955e` / `0a23fa320f86496515cf05d78509e846197960bb`; MD `a71e52c5e9b40636527225284b8da2a1ebac711099e699bfcf8e654f08e1d9b1`, JSON `cc477ec18bad859572b6db7ef10cf57d082a52915a54ca3806337b26dc2aee65` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `e9aea524ee68a765d4a4aa5c54b2aca3aae5e1c6c6ccd33160522b58fb6ea818`, `identity.json` `2d9b371b2443d1792995d8ef8455a483ec15fe0439a8747fafa47aadb149fb51`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `8457be56adcd004c6b73fdcc88f852af54bff58891072e788aed161946a2e4fb`: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_window_archives.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/63` |
| Ref-строки | `3b33258b… refs/heads/codex/mobile-readiness-20261227`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261111` (`heads` `7f44e914…`); `main` = `integration/proton-ui-20261111` |
| Входы (7) | `candidate.tar` `64ca01ea…`, `names` `3ece6640…`, `previous.json` `cc477ec1…`, `health.json` `2217e169…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `79bde8f3…`; `sources.sha256` `0c12911c…`; все 7 сверены до и после |
| Время отчёта | `started_at_utc=2026-12-27T22:34:04Z`, `finished_at_utc=2026-12-27T23:00:06Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `22:34:04–22:34:11Z` (7 с); `task^=9f2517b6`, `prev^=9e85beae`, `prev^^=0a23fa32`, `prev^^^=475faa04`; карточка, бандл, нативный отчёт/ТЗ, health-watch R2 (`7def03878381cbbf53af8cbef1ee466a5a60b723`), `health.json` (`2217e169…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs кандидата и обеих целевых веток совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=4a2b6445`; дельта поставки `added=[] removed=[] changed=[]`; 2 изменённых файла (helper готовности и его тесты); `names` 38; цель `candidate_only=63`; `files` `8457be56…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261111` = `30bff0ad…`; ref кандидата = `3b33258b…`; `heads` SHA-256 `7f44e914…` |
| `CONTRACTS` | **PASS** | `22:34:12–22:34:19Z` (7,75 с), `RC=0`: **257/257 passed**, 0 failed/error/skipped. Фактические группы: `test_release_health_watch` 48, `test_release_stable_health` 58, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22. Новых относительно `prior.xml` 36: 22 окна архива (включая **10** mobile-сценариев), 13 `health_watch` и 1 `rotation_journal`; последние 14 уже входили в родителя и лишь отсутствовали в старом `prior.xml`. Исходная проверка карточки (`len==243`, группы 35/19) дала AssertionError; расхождение — устаревшее ожидание карточки, не дефект кандидата; все 257 прошли, 22/22 окна и 10/10 mobile подтверждены |
| `PRIOR_XML` | **PASS** | `prior.xml` — сохранённый `contracts.xml` отчёта `7def0387` (`79bde8f3…`, 221 тест); не изменялся; все 221 имя входят в новые 257 и все проходят; 0 потерянных; 14 «лишних» новых — ранее принятые тесты родителя |
| `OBSERVATION` | **OBSERVED (PASS)** | один запуск, `22:35:10–22:55:13Z`, `RC=0`, 1203 с; 121 чтение, последнее на 1200,01 с; `status=OBSERVED`, `reason=null`, `start_fresh_check=true`; 40 завершённых, 76 промежуточных, 5 повторов; без samples в публикации |
| `WD_CYCLES` | **PASS** | 40 complete + 76 checkpoint + 5 repeat = 121; завершённые: 39 HEALTHY / 1 DEGRADED, watchdog `complete`; промежуточные: 74 HEALTHY / 2 DEGRADED, watchdog `checks`; повторы: 5 HEALTHY, watchdog `complete`; завершённые решения: `state_not_eligible` 25, `changed_config` 14, `no_plan` 1; промежуточные — все `null` (0 не-null) |
| `MEMBER_PATTERN` | **HEALTHY** | Завершённые: 5/0/0 — 37, 4/0/1 — 2, 4/1/0 — 1 (живые/недоступные/неизмеренные); промежуточные: 5/0/0 — 69, 4/0/1 — 5, 4/1/0 — 2; повторы: 5/0/0 — 5. Последнее завершённое и последний снимок — **5/0/0**, `HEALTHY`, issues `[]`. События соседних завершённых: `alive_to_dead=1`, `dead_to_alive=1`, `failed_again_after_recovery=0`, `roster_changes=1`, `removed_while_dead=0`, `completion_gaps=0`. Возраст отказа: завершённые — 1 строка с отказом, максимум 23,4 с, неизвестный возраст 0; промежуточные — 2 строки, максимум 0,6 с, неизвестный возраст 0; повторы — 0 |
| `ROTATION_DELTA` | **OBSERVED** | Решения по завершённым: `state_not_eligible=25`, `changed_config=14`, `no_plan=1`; всего: `changed_config=19` (+5 в повторах), `state_not_eligible=25`, `no_plan=1`; промежуточные — `null` (0 решений). Сборка завершённых: `idle` 32, `ready` 6, `building` 2; `assembly_outcome=api` у всех; промежуточные: `idle` 68, `ready` 8; `replacement_unavailable=false` везде; запасные последнего снимка 77 OK/SLOW из 144; доступно 65 запасных, 57 путей (56 прочих); последняя ротация 8214,4 с назад. Журнал: `rotation_committed=0`, `build_started=15`, `build_finished=15`, `build_discarded=0`, `watchdog_error=0`, `rotation_build_error=0`, ошибок подготовки 0; применения: `profile_apply` 14 (api), `rating_rebalance_apply` 1 (api). Причинность по совпадению времени не устанавливалась |
| `READINESS` | **BLOCKED** | раздел D выполнен один раз, `22:55:42–22:58:48Z`, `RC=3` (186 с): `blocked_by=["XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`; `reload_pending_only=false`; `health_window`: `observed_s=120,102`, `measurement_span_s=115,163`, `required_s=300`, `stable=false`, `completed=5`, `checkpoints=13`, `repeated=0`, причина `XGW_ASSEMBLY_IDLE_UNCONFIRMED`; снимок `HEALTHY`, 5/0/0, `ready=false`, `snapshot_time_state=fresh`, `snapshot_age_s=11,8`, сборка `ready`/`api`, `watchdog_phase=complete`, `decision=state_not_eligible`; `daemon_snapshot=current`; ярлыки: `desktop_file=MATCH`, `launcher=MATCH`, `session_desktop_entrypoint=MATCH`; `release_bundle`: `source=VALID`, `target=MATCH`, `version=1.0.9` |
| `INSTALLED` (в D) | **PASS (данные)** | `state=BASELINE`; `expected=636`, `matched_baseline=636`, `matched_candidate=599`, `changed=37`, `drift=0`, `missing=0`, `extra=0`, `code_only=false`; 37 отличий соответствуют 38 файлам архива минус `README.md` (в `/opt` не входит); `registered_units`: `expected=10`, `matched=10`, `missing=[]`, `modified=[]` |
| `SYSTEMD` (в D) | **PASS (данные)** | Первое чтение: `checked=5`, `confirmed=5`, `reload_pending=[]`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`; повтор: `state=STABLE`, `pending_before=0`, `pending_after=0`, `second: checked=5, confirmed=5`, `changed_units=[]`; `unit_directives={}`; действий с systemd не было |
| `HOST_READY` | **BLOCKED** | строгий преддопуск не подтверждён: единственный код `XGW_ASSEMBLY_IDLE_UNCONFIRMED`; сборка в снимке `ready`, а не `idle`, поэтому `stable=false` и `ready=false`; состояние времени снимка `snapshot_time_state=fresh`, но окно 300 с не набрано (120,1 с); установка не разрешена; для следующего шага нужны отдельное решение владельца и резервная местная консоль |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | `sudo`, приоритеты, службы, сеть, правила, режим и настройки не изменялись |
| `HOST_RELOAD` / `APPLY` | **SKIPPED** | перечитывания, перезапуска, установки, отката и применения не было |
| `NATIVE_BUILD` / `CI` | **NOT_RUN** | приняты ранее по `9f2517b6`; повтор не требовался |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## C. Сводка наблюдения (без samples)

| Показатель | Значение |
| --- | --- |
| Статус / причина | `OBSERVED` / `null`; `start_fresh_check=true` |
| Окно / чтения | `22:35:10–22:55:13Z` (1203 с); 121 строка (40 complete + 76 checkpoint + 5 repeat), последняя на 1200,01 с |
| Завершённые состояния | `HEALTHY=39`, `DEGRADED=1`; промежуточные — `HEALTHY=74`, `DEGRADED=2`; повторы — `HEALTHY=5` |
| Промежуточные DEGRADED | 2 против 1 завершённого DEGRADED |
| Решения ротации (завершённые) | `state_not_eligible=25`, `changed_config=14`, `no_plan=1`; промежуточные — все `null`; повторы — `changed_config=5`; итого `changed_config=19` |
| События соседних завершённых | `alive_to_dead=1`, `dead_to_alive=1`, `failed_again_after_recovery=0`, `roster_changes=1`, `removed_while_dead=0`, `completion_gaps=0` |
| Возраст отказа | завершённые: 1 строка с отказом, максимум 23,4 с, неизвестный возраст 0; промежуточные: 2 строки, максимум 0,6 с, неизвестный возраст 0; повторы: 0 |
| Последнее завершённое (1200,01 с) | `HEALTHY`; issues `[]`; 5/0/0; возраст снимка 4,0 с, измерения 9,17 с; запасные 77/144; `replacement_unavailable=false`; доступно 65 запасных, 57 путей (56 прочих); `last_rotation_age_s=8214,4`; сборка `idle`/`api`; watchdog `complete`; решение `state_not_eligible` |
| Последний снимок (1200,01 с) | `HEALTHY`; те же значения; 5/0/0; issues `[]`; сборка `idle`/`api`; решение `state_not_eligible`; это же состояние увидел D (`assembly_state=ready` в отдельном снимке D — сборка перешла в `ready`) |
| Сборка за серию | завершённые: `idle` 32, `ready` 6, `building` 2; промежуточные: `idle` 68, `ready` 8; `assembly_outcome=api` у всех; watchdog-фазы `complete`/`checks`/`complete` |
| Блокеры (сводка помощника) | complete: `without_issues=30`, `assembly_not_idle=8`, `assembly_only=7`, `changed_config=14`, `healthy_with_issues=9`, `unavailable=1`, `unmeasured=2`; checkpoint: `without_issues=61`, `assembly_not_idle=8`, `assembly_only=8`, `healthy_with_issues=13`, `unavailable=2`, `unmeasured=5`; repeat: `without_issues=5` |
| Журнал | доступен: `status=OBSERVED`, `records=2386` (`timestamped=2386`, `without_timestamp=0`, `outside_records=0`, span 1189,8 с; окно 1200 с; последняя запись 5,28 с назад), `reads={requests:3, slices:2}`, `last_recognized_event=build_finished` (возраст 232,1 с; `build_started` — 248,7 с); события: `build_started=15`, `build_finished=15`, `build_discarded=0`, `generation_changed=0`, `generation_prepare_failed=0`, `rotation_build_error=0`, `rotation_committed=0`, `watchdog_error=0`; подготовки: все 0; `xray_restart_required` по секциям: все 0, `unclassified_records=0`; применения: `profile_apply` 14 api, `rating_rebalance_apply` 1 api (failed/rejected/restart/rollback 0); `rating_rebalance_proposals=1` |
| Вывод | Серия полная и корректная: 39/40 завершённых HEALTHY, один краткий эпизод отказа с восстановлением того же участника (`alive_to_dead=1`, `dead_to_alive=1`), финал HEALTHY 5/5; журнал доступен и полон (2386 записей, 0 ошибок); готовность не подтверждена из-за сборки `ready` и недобора 300-секундного стабильного окна в D |

## D. Строгий преддопуск

- **Запуск:** один, `22:55:42–22:58:48Z`, `RC=3` (186 с), `--strict-window --mobile-group`, оба архива и `--systemd --systemd-recheck --unit-directives --desktop-entrypoints --session-desktop-entrypoint --require-measured-health --require-stable-health`; `ARCHIVE=PASS` для обоих SHA-256 в `read.log`.
- **Причина блокировки:** `blocked_by=["XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`; `reload_pending_only=false`; `window_check.state=BLOCKED`, `missing_checks=[]`; `health_window` остановилось на 120,1 с (требуется 300 с, `stable=false`, `completed=5`, `checkpoints=13`, `repeated=0`); в снимке D сборка `ready`/`api` (`last_rotation_age_s=8422,5`), хотя снимок HEALTHY 5/0/0 и `snapshot_time_state=fresh`.
- **Данные установки и служб:** `installed.state=BASELINE`, 636/636 файлов базы, 37 отличий (38 файлов архива без `README.md`), 599 совпадений с кандидатом, `drift=0`, `missing=0`, `extra=0`; `registered_units` 10/10; systemd 5/5 и повтор 5/5 (`STABLE`), ожидающих перечитывания 0 до и 0 после; `unit_directives={}`; `release_bundle` VALID/MATCH (1.0.9); `daemon_snapshot=current`; ярлыки и сессия MATCH.
- **Оценка:** помощник корректен и штатно вернул `RC=3`; это естественная блокировка готовности (сборка `ready`, стабильное окно 300 с не набрано), не дефект кода и не ошибка целостности. `READINESS=BLOCKED`, `HOST_READY=BLOCKED`; наблюдение не повторялось ради PASS; установка не разрешена.

## Примечания и сохранение

- **Контракты:** карточка ожидала 243/243 и группы 35/19; фактически 257/257: `prior.xml` (`7def0387`) содержит 221 тест, родитель уже включал 14 принятых тестов (`health_watch` +13, `rotation_journal` +1), кандидат добавил 22 теста окна архива (10 mobile). Все 221 прежних имен сохранены и проходят, 22/22 новых окна и 10/10 mobile — тоже. Исходный вывод проверки карточки (`AssertionError` на `len==243`) сохранён; исправленная сверка — `CONTRACTS=PASS`.
- **Журнал:** доступен и полон; ограничение 2000 записей не сработало (`records=2386`, но `timestamped=2386`, `visible` не ограничен; помощник вернул счётчики). Причинность по времени не устанавливалась.
- **Первая ошибка:** нет (`first_error=null`); `OBSERVATION RC=0`, `READINESS RC=3` — штатная блокировка; тайм-аутов и противоречий нет.
- **Чистота:** рабочее состояние ThinkCentre, службы, сеть, правила, режим, настройки, пороги и копии не изменялись; `sudo`, перечитывание, перезапуск, установка и откат не выполнялись; GUI, панель, пробы и скорость не запускались. Старые отчёты, `prior.xml`, XML и свидетельства не изменялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `4e635542adf142d7be0fffb84f171b50b27ff6832144a89e679205d7595207c0` / `2d9b371b2443d1792995d8ef8455a483ec15fe0439a8747fafa47aadb149fb51` / `e9aea524ee68a765d4a4aa5c54b2aca3aae5e1c6c6ccd33160522b58fb6ea818` / `7f44e914240cc91416cb55e8adcdda80faab4f88afa7a57b499f1092d70b2d24` |
| `files` / `names` / `previous.json` / `health.json` | `8457be56adcd004c6b73fdcc88f852af54bff58891072e788aed161946a2e4fb` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `cc477ec18bad859572b6db7ef10cf57d082a52915a54ca3806337b26dc2aee65` / `2217e16995eb43ca11f77879b90def560be020277db1c885932a525a2560bce2` |
| `input/sources.sha256` / `prior.xml` / `baseline.tar.gz` / `candidate.tar.gz` | `0c12911c7f72dcbe65ddf160994c595fe5d50f46c2f60ece35ab4356a7d4a12f` / `79bde8f3786ed5689902070146229b3c1dc709a097ceb45a2fd510bbb3206352` / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` / `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `contracts.xml` / `contracts.log` / `contract-check-corrected.log` | `bab29b3d…` / `12b49201…` / `a6363d6e…` |
| `observe/result.json` / `read.log` / `rc.log` / `observe.sha256` | `4ab7499b…` / `e3b0c442…` / `f69fecd9…` / `b7ff2169…` |
| `observe/start` / `end` | `7b55056e…` / `83bfbe54…` |
| `ready/result.json` / `read.log` / `rc.log` / `ready.sha256` | `bed3f632…` / `632328bf…` / `5dfad106…` / `99a1f4c0…` |
| `ready/start` / `end` | `0291ff0c…` / `e956f393…` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`, `prior.xml`, `contracts.xml` и логи, полный `observe/result.json` (с samples) и `observe.sha256`, `ready/result.json` и `ready.sha256`, логи запусков и `sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров. Временный каталог PIN удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38, `TARGET_HEADS=MATCH`),
`CONTRACTS=PASS` (257/257; 22 новых окна архива, 10 mobile; прежние 221/221 сохранены),
`PRIOR_XML=PASS`. Наблюдение C: `RC=0`, 1203 с, 121 чтение, `OBSERVED`, `start_fresh_check=true`;
40 завершённых (39 HEALTHY / 1 DEGRADED), 76 промежуточных (74/2), 5 повторов; финал —
`HEALTHY` 5/0/0; события `alive_to_dead=1`, `dead_to_alive=1`, `roster_changes=1`, разрывов 0;
журнал доступен и полон (2386 записей, 0 ошибок). Строгий преддопуск D запущен один раз и
штатно остановлен: `RC=3`, `blocked_by=[XGW_ASSEMBLY_IDLE_UNCONFIRMED]` — сборка `ready`, окно
стабильности 120,1 с < 300 с; при этом установленное дерево 636/636, 37 отличий, 599 совпадений
с кандидатом, 10/10 юнитов, systemd 5/5 дважды, ожидающих перечитывания 0/0. Итог задания —
**BLOCKED** (естественная блокировка готовности, не дефект кода); `READINESS=BLOCKED`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO/PRIORITY_CHANGE/HOST_RELOAD=SKIPPED`,
`LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`, `install_possible=false`. Для следующего шага
нужны отдельное решение владельца, резервная местная консоль и повторная проверка готовности
непосредственно перед согласованным обновлением.
