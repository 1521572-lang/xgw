# ThinkCentre · P1 · Смена состава на промежуточном снимке (итог: PASS)

**Итог: PASS — все три части C доступны и разобраны корректно: история полного интервала R13
(21:23:03–22:45:16 UTC, 4933 с) показывает 81 старт / 77 завершений / 3 отбрасывания сборок,
76 применений `profile_apply` и 1 `rating_rebalance_apply` через API, 0 подтверждённых замен;
последние 900 с (22:30:16–22:45:16) — 16 стартов / 14 завершений / 1 отбрасывание, 14
`profile_apply`, 1 предложение по рейтингу (+196,123 с), 0 `rating_rebalance_apply`, 0
подтверждённых замен, незавершённая сборка на границе; новое 90-минутное наблюдение
`--swap-trace --rotation-journal` (23:12:08–00:42:11 UTC) прошло без единой смены состава и
без попыток обмена (`READ_CHANGES=0`, `ROSTER_CHANGES=0`, `swap_attempts=[]`,
`roster_transitions=[]`), журнал OBSERVED (3363 записи, 121 старт / 113 завершений / 8
отбрасываний, 113 `profile_apply`, 0 замен и 0 перестановок), 172 завершённых снимка
(163 HEALTHY, 9 DEGRADED). Факт отсутствия обмена за время нового наблюдения зафиксирован;
источник прошлых смен состава по-прежнему не установлен.**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=PASS` 391/391;
`PRIOR_XML=NOT_AVAILABLE`; `PROFILE_HISTORY=PASS`; `HISTORY=PASS`; `TRACE=PASS`;
`TRACE_JOURNAL=PASS`; `OVERALL=PASS`; `READINESS=SKIPPED`; `HOST_READY=BLOCKED`;
`APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `install_possible=false`. Действия на шлюзе не
выполнялись; рабочая версия `b5cbbdeb`/v0.2.0 не изменялась; задания `68049e42` и `a55bfe64`
не повторялись.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-swap-trace-2026-12-28-6942e697` |
| SHA ТЗ / SHA-256 карточки | `5119431248a3b6123969776641c8b9283181f23c` / `ebc8706bde46036fa9b8b47e3951c6796a5851d33bc3ce93b6e0a0fc07368b8c` |
| Кандидат / родитель | `6942e697c6fc955dfa88f25457f445d58a675ecc` / `3dbb82805e4528d9b90c91a9c50a002ff25ec60e` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-swap-trace-20261228`; `44c32a5362133f52ccfc8bc628e57138535446a744ecb669ca9fd88eba06b095` |
| `candidate.tar` / `parent.tar` | `119b896280d2bce057d34818b9d014ead4ed50e665326ab3ad5cef081acf5f75` / `28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт R1 (R2-spare-swap) / его ТЗ | `9d299a95097ed765658841fca7f0f0f556838908` / `68049e426378b3c7aeef33a6992b1790d51c6ff3`; MD `a5876378…`, JSON `0329f2e8…` |
| Отчёт R2 (apply-R13) / его ТЗ | `3bc49d838f4e25d7054775651f7af11bcc2e3ac2` / `a55bfe641845c849bf7e26594dc583fdfc1e31e2` |
| TREE / identity | `identity.json` `4cf427a7…`; `tree.json` `b7a8d7d4…`; `files` `a9503015…` (2 файла: наблюдатель и его тесты); `names` 38 (`3ece6640…`); `target...candidate` = `0←80`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0 |
| Входы (6) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `119b8962…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `483d3cfd…`, `names` `3ece6640…`, `previous.json` `0329f2e8…`; `sources.sha256` `6341be0d…`; `prior.xml` не передан |
| Время отчёта | `started_at_utc=2026-12-28T23:10:55Z`, `finished_at_utc=2026-12-29T00:43:36Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | passed / failed / skipped | JUnit / лог |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 23:10:55–23:11:14Z (19 с) | — | `A.log` `69d53025…` |
| `TREE` | **PASS** | 2 файла: наблюдатель и его тесты; дельта поставки 710/710 нулевая; 38 имён; `0←80` | — | `tree.json` `b7a8d7d4…`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `6942e697…` | — | `heads` `28628bb9…` |
| `INPUTS` | **PASS** | 6 входов; архивы 2 210 773 / 2 231 692 B; SHA сверены | — | `sources.sha256` `6341be0d…` |
| `CONTRACTS` | **PASS** | `RC=0`; 8,86 с | **391 / 0 / 0**; группы 134/92/38/18/53/34/22; 10 mobile; CLI-регрессия; 8 новых `test_swap_trace_` | JUnit `1d1a9e67…`; лог `55c7d167…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | JUnit `9d299a95` локально отсутствует; все 383 прежних имени прошли в составе 391 | — |
| `PROFILE_HISTORY` | **PASS** | `RC=0`; 3 с | интервал 21:23:03–22:45:16 UTC (4933 с), 3 запроса/2 среза; `PROFILE_HISTORY=PASS` | `profile/result.json` `92369026…`; `profile-check.log` `0df4b98e…` |
| `HISTORY` | **PASS** | `RC=0`; 3 с | последние 900 с (22:30:16–22:45:16 UTC), 1 запрос/1 срез; `HISTORY=PASS` | `history/result.json` `f5d107ba…`; `history-check.log` `e4b40ae8…` |
| `TRACE` | **PASS** | `RC=0`; 23:12:08–00:42:11Z (5400,01 с стенда; 5403 с стены) | `OBSERVED`, 541 выборка (172 complete / 302 checkpoint / 67 repeat); 0 смен состава, 0 попыток обмена | `trace/result.json` `cbdcee72…`; `trace-check.log` `9bac12d6…` |
| `TRACE_JOURNAL` | **PASS** | — | журнал `OBSERVED`: 3363 записи, 3 запроса/2 среза, окно 5400 с, 0 внеоконных/без меток | — |
| `OVERALL` | **PASS** | — | все интервалы доступны; разбор корректен; обмена в новом наблюдении не было; источник прошлых смен не установлен | — |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | — | преддопуск, установка, `sudo`, откат не запускались; `install_possible=false` | — |

**8 новых случаев `test_swap_trace_` (все passed):**
`test_swap_trace_cli_is_diagnostic_only`;
`test_swap_trace_drops_evidence_on_daemon_restart`;
`test_swap_trace_explains_rejected_exchange[missing_spare]`;
`test_swap_trace_explains_rejected_exchange[multiple]`;
`test_swap_trace_explains_rejected_exchange[new_member]`;
`test_swap_trace_keeps_checkpoint_change_even_if_composition_returns`;
`test_swap_trace_separates_paired_changes_from_unconfirmed_roles`;
`test_swap_trace_uses_all_reads_without_granting_a_quiet_window`.
Три параметра `rejected_exchange` соответствуют причинам, по которым обмен может быть
отклонён (нет запасного, множественная смена, новый участник).

## C1. История полного интервала R13 (21:23:03–22:45:16 UTC, 4933 с)

- **Чтение:** 3 запроса / 2 среза; `status=OBSERVED`; `invalid_json=0`, `outside_records=0`,
  `records_without_timestamp=0`; окно 4933 с.
- **Сборки:** `build_started=81`, `build_finished=77`, `build_discarded=3`;
  `generation_changed=0`, `generation_prepare_failed=0`, `rotation_build_error=0`,
  `watchdog_error=0`; **подтверждённых замен `rotation_committed=0`**.
- **Применения:** `profile_apply→api=76`; **`rating_rebalance_apply→api=1`**; неизвестных 0.
- **Профильная история:** уведомления `exhausted=18`, `fragment_return=8`, `next_trial=39`;
  паузы: ≥300 с — 0, 60–300 с — 14, <60 с — 66; длительности завершённых сборок
  7,236–56,472 с, отброшенных — 12,044–32,033 с; после отбрасывания 3 случая, максимум
  5,269 с до следующего шага.
- **Вывод по интервалу:** единственное применение перестановки по рейтингу произошло
  **не** в последние 900 с (в них `rating_rebalance_apply=0`); подтверждённых замен нет;
  первая и вторая смены состава в R13 были обменами с запасными (приняты), третья — нет.

## C2. Последние 900 с интервала (22:30:16–22:45:16 UTC)

- **Чтение:** 1 запрос / 1 срез; 46 событий; `invalid_json=0`, `outside_records=0`,
  `records_without_timestamp=0`.
- **Счётчики:** `build_started=16`, `build_finished=14`, `build_discarded=1`,
  `rotation_committed=0`, `generation_changed=0`; применения `profile_apply→api=14`,
  `rating_rebalance_apply=0`; `rating_rebalance_proposals=1`; неизвестных 0.
  `finished_by_source`: `profile_apply=14`; `open_at_end=true` (сборка шла на границе
  22:45:16 — совпадает с последним checkpoint R13, `assembly_state=building`);
  `unpaired_boundaries=0`, `ambiguous_applies=0`, `clock_regressions=0`, пауз 15
  (≥300 с — 0, максимум 132,477 с, минимум 5,269 с).
- **События:** предложение по рейтингу на **196,123 с** (22:33:32), отбрасывание сборки на
  **210,293 с** (22:33:46), далее 14 применений `profile_apply` (118,581; 161,856; 238,309;
  380,866; 411,994; 446,468; 483,003; 547,346; 647,327; 681,668; 724,787; 772,737;
  843,893; 876,050 с). Применения перестановки в этих 900 с нет; подтверждённых замен нет;
  последняя сборка осталась открытой.

## C3. Новое наблюдение `--swap-trace --rotation-journal` (23:12:08–00:42:11 UTC, 5400 с)

- **Статус:** `OBSERVED`, `RC=0`; `profile_trace_limit_s=5400`, `start_fresh_check=false`;
  541 выборка = 172 complete + 302 checkpoint + 67 repeat; `samples` в отчёт не переносится.
- **Снимки:** 172 завершённых: **163 HEALTHY, 9 DEGRADED**; решения: `changed_config=105`,
  `state_not_eligible=62`, `no_plan=5`; `checkpoint_failures={dead:7, pending:0}`;
  `events`: `alive_to_dead=5`, `dead_to_alive=5`, `failed_again_after_recovery=2`,
  **`roster_changes` отсутствует (0)**, `removed_while_dead` отсутствует (0).
- **Обмены и состав:** **`swap_attempts=[]`**, **`roster_transitions=[]`** — за 90 минут не
  было ни одной смены состава и ни одной попытки обмена; факт отсутствия обмена
  зафиксирован. Последний завершённый снимок (`last_complete`, 5370,01 с): complete,
  HEALTHY, 5 живых / 0 мёртвых / 0 неизмеренных, `issues=[]`, rotation idle,
  `decision=changed_config`. Последний снимок (`last`, 5400,01 с): checkpoint, HEALTHY,
  5/0/0, `issues=[XGW_ASSEMBLY_IDLE_UNCONFIRMED]`, `rotation.assembly_state=ready`.
- **Блокеры чтений:** `checkpoint`: readings 302, assembly_not_idle 85, assembly_only 82,
  healthy_with_issues 82, unavailable 23, without_issues 197; `complete`: readings 172,
  assembly_not_idle 42, assembly_only 38, changed_config 105, degraded_changed_config 4,
  healthy_with_issues 38, unavailable 9, without_issues 125; `repeat`: readings 67,
  assembly_not_idle 2, assembly_only 2, healthy_with_issues 2, unavailable 2,
  without_issues 63.
- **Активность профилей:** сборок 121; изменений 182 (только `spares`), различных серверов:
  `spares` 45, `members` 0; сбросов 6; текущий покой 0,0 с, максимальный **260,0 с**
  (требуется 300); `unavailable_complete_reads=9`, `unavailable_distinct=3`,
  `unavailable_with_profile_changes=0`.
- **Журнал:** `OBSERVED`; 3 запроса / 2 среза; 3363 записи; окно 5400 с, `invalid_json=0`,
  `outside_records=0`, `records_without_timestamp=0`; события: `build_started=121`,
  `build_finished=113`, `build_discarded=8`, **`rotation_committed=0`**,
  `generation_changed=1`, `generation_prepare_failed=0`, `rotation_build_error=0`,
  `watchdog_error=0`; применения: `profile_apply→api=113`, `rating_rebalance_apply=0`,
  `rating_rebalance_proposals=0`; неизвестных 0; последнее распознанное событие —
  `build_finished`.

## Ответ и границы вывода

- **За время нового наблюдения обмена не было:** `READ_CHANGES=0`, `ROSTER_CHANGES=0`,
  `swap_attempts=[]`, `roster_transitions=[]`; 90 минут без смены состава. Это факт,
  зафиксированный для данного интервала; он не переносится на прошлые интервалы.
- **Прошлый интервал R13:** полная история подтверждает 2 принятых обмена и 1 отклонённую
  смену состава; в последних 900 с перед остановкой были только предложение по рейтингу
  (+196,123 с), одно отбрасывание (+210,293 с) и применения профилей, без применения
  перестановки и без подтверждённых замен; сборка на границе была открыта. Единственное
  `rating_rebalance_apply` полного интервала произошло ранее последних 900 с.
- **Источник смены состава не установлен.** Новое наблюдение не содержит обмена, поэтому
  объяснить прошлые смены не может; связь с применением перестановки или профилей по
  близости времени не устанавливается. Разбор корректен; выводы ограничены наблюдаемыми
  интервалами. 300 с покоя не подтверждаются (максимум 260,0 с в новом наблюдении).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C1.log` / `C2.log` / `C3.log` | `69d53025…` / `2235bb54…` / `98ec789a…` / `2b71c670…` / `29e70a09…` |
| `identity.json` / `tree.json` / `heads` / `files` / `names` | `4cf427a7…` / `b7a8d7d4…` / `28628bb9…` / `a9503015…` / `3ece6640…` |
| `previous.json` / `health.json` / `input/sources.sha256` | `0329f2e8…` / `483d3cfd…` / `6341be0d…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `1d1a9e67…` / `55c7d167…` / `fe855560…` |
| `profile/result.json` / `profile-check.log` | `92369026…` / `0df4b98e…` |
| `history/result.json` / `history-check.log` | `f5d107ba…` / `e4b40ae8…` |
| `trace/result.json` / `trace-check.log` | `cbdcee72…` / `9bac12d6…` |
| `candidate.tar` / `baseline.tar.gz` / `candidate.tar.gz` | `119b8962…` / `ae5c6b30…` / `2adffdd9…` |

Входы (6 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов, `profile/*`, `history/*`, `trace/*`
(без временной ленты) и `sources.sha256` сохранены локально; в публикацию не входят. В
отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и
отдельных замеров. Каталог `pin` удаляется после публикации; код, планы и старые отчёты не
менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (наблюдатель и его тесты; дельта поставки 710/710; 38 имён;
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` **391/391** (8 новых `test_swap_trace_`,
включая 3 параметра отклонённого обмена; `PRIOR_XML=NOT_AVAILABLE`),
`PROFILE_HISTORY=PASS` (3 запроса/2 среза, 4933 с, 81 старт/77 завершений/3 отбрасывания,
76 `profile_apply` + 1 `rating_rebalance_apply`, 0 замен), `HISTORY=PASS` (последние 900 с:
16/14/1, 14 `profile_apply`, предложение на 196,123 с, отбрасывание на 210,293 с, 0
`rating_rebalance_apply`, сборка открыта на границе), `TRACE=PASS` (90 минут, 541 выборка,
172 complete: 163 HEALTHY/9 DEGRADED; **0 смен состава и 0 попыток обмена**; журнал OBSERVED
3363 записи: 121 старт/113 завершений/8 отбрасываний, 113 `profile_apply`, 0 замен, 0
перестановок, `generation_changed=1`; максимум покоя 260,0 с < 300), `TRACE_JOURNAL=PASS`,
`OVERALL=PASS`. **Обмена за время нового наблюдения не было; источник прошлых смен состава
не установлен.** `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `install_possible=false`; задания `68049e42` и `a55bfe64` не
повторялись. Установка R2 не выполнялась; рабочая версия и состояние ThinkCentre не изменены.
