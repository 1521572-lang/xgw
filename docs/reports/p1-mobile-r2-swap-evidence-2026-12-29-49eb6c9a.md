# ThinkCentre · P1 · Преддопуск R2 с записью обменов на каждом чтении (итог: PASS)

**Итог: PASS — все обязательные этапы пройдены, `HOST_READY=PASS`, установка разрешена
(`install_possible=true`).** Пассивное наблюдение `--wait-for-stable-roster` завершилось
`OBSERVED` (`RC=0`) за 4530,01 с (01:12:59–02:28:33 UTC): один подтверждённый обмен
«участник ↔ запасной» на промежуточном checkpoint (2499,414→2521,374 с) сбросил отсчёт
(`roster_resets=1`, последний на 2530,008 с), следующий завершённый снимок (2562,904 с)
показал тот же состав (5/0/0, HEALTHY); после обмена набрано 300,932 с непрерывного покоя.
Строгий преддопуск запущен сразу же (переход **0 с**) и завершился `RC=0` за 335 с:
`CHECKS_PASSED`, окно 320,411 с (покой 311,328 с), снимок HEALTHY 5/0/0 idle, systemd
STABLE (5/5), дерево установки 636/636 соответствует базе (37 изменений, 0 дрейфа),
10/10 units, бандл VALID/MATCH, ярлыки MATCH.**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=PASS` 399/399;
`PRIOR_XML=NOT_AVAILABLE`; `OBSERVATION=OBSERVED`; `READINESS=PASS`; `HOST_READY=PASS`;
`OVERALL=PASS`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`;
`HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`;
`DAY_SELECTIVE=NOT_RUN`; `install_possible=true`. Рабочая версия `b5cbbdeb`/v0.2.0 не
изменялась; установка выполняется отдельным ТЗ `p1-mobile-apply-r14-2026-12-29-49eb6c9a`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-r2-swap-evidence-2026-12-29-49eb6c9a` |
| SHA ТЗ / SHA-256 карточки | `a9cf4bef95a227b491141f48887e0d06f330eacc` / `f4f88dc94a2c05ee90b89366563d90d2379f3212d03e2785c994aa538d911bd3` |
| Кандидат / родитель | `49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d` / `6942e697c6fc955dfa88f25457f445d58a675ecc` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-r2-swap-evidence-20261229`; `03a7df105061f74ca49a1f4563b5a9e0fb0244392786efe9b56bc235189ae519` |
| `candidate.tar` / `parent.tar` | `c8a93fe4ff026d8cb9529278feef11588e2418884db76eeededf9ee9c5cf2037` / `119b896280d2bce057d34818b9d014ead4ed50e665326ab3ad5cef081acf5f75` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт R1 (R2-spare-swap) / его ТЗ | `9d299a95097ed765658841fca7f0f0f556838908` / `68049e426378b3c7aeef33a6992b1790d51c6ff3`; MD `a5876378…`, JSON `0329f2e8…` |
| Отчёт R2 (swap-trace) / его ТЗ | `ec9cd8cfd530c4e466800921b1a718509175baef` / `5119431248a3b6123969776641c8b9283181f23c`; MD `2b064e97…`, JSON `98976356…` |
| TREE / identity | `identity.json` `fed6a571…`; `tree.json` `cf4d7f36…`; `files` `a9503015…` (2 файла: наблюдатель и его тесты); `names` 38 (`3ece6640…`); `target...candidate` = `0←81`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0 |
| Входы (6) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `c8a93fe4…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `0329f2e8…`, `names` `3ece6640…`, `previous.json` `98976356…`; `sources.sha256` `40919517…`; `prior.xml` не передан |
| Время отчёта | `started_at_utc=2026-12-29T01:12:36Z`, `finished_at_utc=2026-12-29T02:35:16Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | Фактические данные |
| --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 01:12:36–01:12:53Z (17 с) | `A.log` `61192266…`; отчёты R1/R2, `previous.json`, `health.json`, бандл, `parent.tar`, цели сверены |
| `TREE` | **PASS** | 01:12:53Z | 2 файла: `docs/helpers/release_health_watch.py`, `tests/test_release_health_watch.py`; дельта поставки 710/710; 38 имён; `candidate_only=81`; `tree.json` `cf4d7f36…` |
| `TARGET_HEADS` | **MATCH** | — | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `49eb6c9a…`; `heads` `e2279bc1…` |
| `INPUTS` | **PASS** | — | 6 входов; архивы 2 210 773 / 2 231 692 B; SHA сверены; `sources.sha256` `40919517…` |
| `CONTRACTS` | **PASS** | `RC=0`; 9,15 с | **399/399**; группы 142/92/38/18/53/34/22; 10 mobile; CLI-регрессия; 8 новых `test_wait_evidence_`; JUnit `c5da8af6…`; лог `81c49341…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | JUnit `ec9cd8cf` локально отсутствует; все 391 прежних имён прошли в составе 399 |
| `OBSERVATION` | **OBSERVED** | `RC=0`; 01:12:59–02:28:33Z; стенд 4530,01 с (стена 4534 с) | 454 выборки (125 complete + 275 checkpoint + 54 repeat); 1 подтверждённый обмен (paired), `roster_resets=1`; `start_fresh_check=true`; журнал OBSERVED |
| `READINESS` | **PASS** | `RC=0`; 02:28:33–02:34:08Z; 335 с | `CHECKS_PASSED`; окно 320,411 с, покой 311,328 с; снимок HEALTHY 5/0/0 idle; `blocked_by=[]` |
| `HOST_READY` | **PASS** | — | `install_possible=true`; `transition_s=0` (`transition.log` `100ce398…`) |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | — | по этому ТЗ не выполнялись; установка — по отдельному ТЗ R14 |
| `OVERALL` | **PASS** | — | полный PASS, установка разрешена |

**8 новых случаев `test_wait_evidence_` (все passed):**
`test_wait_evidence_discards_swap_after_journal_restart`;
`test_wait_evidence_distinguishes_accepted_and_rejected_reads`;
`test_wait_evidence_does_not_credit_swap_or_repeat`;
`test_wait_evidence_does_not_infer_roles_from_malformed_spares`;
`test_wait_evidence_is_empty_for_an_unchanged_roster`;
`test_wait_evidence_retains_rejected_checkpoint[missing_spare]`;
`…[multiple]`; `…[new_member]`. Три параметра покрывают отклонённый обмен на checkpoint.

## Наблюдение (OBSERVATION, RC=0, OBSERVED)

- **Интервал:** `01:12:59–02:28:33 UTC`; стенд `4530,01 с`; `profile_quiet_limit_s=5400`;
  `start_fresh_check=true`; `status=OBSERVED`; `reason=null`.
- **Чтения:** 454 выборки = 125 `complete` + 275 `checkpoint` + 54 `repeat`;
  `checkpoint_failures={alive:1, dead:1, pending:0}`; `events={alive_to_dead:1,
  dead_to_alive:1, removed_while_dead:0, roster_changes:1}`; `roster_resets=1`;
  `last_roster_reset_s=2530,008`.
- **Завершённые снимки:** 125: **124 HEALTHY, 1 DEGRADED**; решения `changed_config=52`,
  `state_not_eligible=72`, `no_plan=1`. Снимков с отказами — **20**
  (`complete.healthy_with_issues=20`, из них 1 `unavailable`); разных недоступных
  участников — **1**; пересечение со сменой профилей — **0**.
- **Блокеры чтений:** `checkpoint`: readings 275, assembly_not_idle 47, assembly_only 46,
  healthy_with_issues 49, unavailable 3, unmeasured 3, without_issues 223; `complete`:
  readings 125, assembly_not_idle 21, assembly_only 20, changed_config 52,
  healthy_with_issues 20, unavailable 1, without_issues 104; `repeat`: readings 54,
  assembly_not_idle 1, assembly_only 1, healthy_with_issues 1, without_issues 53.
- **Активность профилей:** сборок 58; изменений 56 (только `spares`), различных серверов:
  `spares` 18, `members` 0; сбросов 11; текущий и максимальный покой **300,932 с**
  (требуется 300); выборок 454; `unavailable_complete_reads=1`, `unavailable_distinct=1`,
  `unavailable_with_profile_changes=0`.
- **Единственная попытка обмена (`swap_attempts[0]`):** `before_kind=checkpoint`,
  `kind=checkpoint`, `from_us=2499413525` (2499,414 с), `to_us=2521374053` (2521,374 с);
  `before_count=after_count=5`; `added=1`, `removed=1`, `from_spares=1`, `to_spares=1`;
  `paired=true`; `assembly_state=idle`; `members` на момент обмена: 4 живых / 0 мёртвых /
  1 неизмеренный; `spares_before=spares_after=241`; `next_complete`: offset 2562,904 с,
  `state=HEALTHY`, 5/0/0, **`same_roster=true`**. Нарушенных условий нет; отклонённых
  попыток нет.
- **Последний снимок (`last == last_complete`, 4530,01 с):** complete, HEALTHY, 5 живых /
  0 мёртвых / 0 неизмеренных, `issues=[]`, rotation idle, `decision=state_not_eligible`.
- **Журнал наблюдения:** `OBSERVED`; 3 запроса / 2 среза; 2020 записей (все с метками, 0
  внеоконных); окно 4530 с; события `build_started=58`, `build_finished=57`,
  `build_discarded=1`, `generation_changed=2`, `rotation_committed=0`,
  `rotation_build_error=0`, `watchdog_error=0`; применения `profile_apply→api=55`,
  **`rating_rebalance_apply→api=1`**, **`subscription→api=1`**; `rating_rebalance_proposals=1`;
  отказов/отклонений/перезапусков 0; последнее распознанное событие `build_finished`.

## Строгий преддопуск (READINESS, RC=0, CHECKS_PASSED)

- **Интервал:** старт `02:28:33` (совпадает с `observe/end`; **`transition_s=0`**), конец
  `02:34:08`; `335 с`; `READINESS RC=0`; `window_check.state=CHECKS_PASSED`,
  `reload_pending_only=false`, `missing_checks=[]`, `blocked_by=[]`.
- **Окно здоровья:** `observed_s=320,411`, `measurement_span_s=311,328`,
  `longest_idle_s=311,328` (требуется 300), `completed=13`, `checkpoints=18`, `repeated=3`,
  `busy_reads=0`, `idle_resets=0`, `unmeasured_reads=0`, `measurement_resets=0`,
  `stable=true`, `reason=null`.
- **Снимок:** `state=HEALTHY`, `ready=true`, 5 живых / 0 мёртвых / 0 неизмеренных,
  `reasons=[]`, `snapshot_age_s=2,9`, `snapshot_time_state=fresh`,
  `measured_health_required=true`; rotation idle, `decision=state_not_eligible`.
- **Systemd:** первая проверка 5/5 подтверждены, `reload_pending=[]`, drop-ins и
  несоответствий фрагментов нет; повторная проверка `STABLE`, 5/5, `pending_before=0`,
  `pending_after=0`; `daemon_snapshot=current`.
- **Дерево установки:** `expected=636`, `matched_baseline=636`, `matched_candidate=599`,
  `changed=37`, `code_only=false`, `drift=0`, `missing=0`, `extra=0`, `state=BASELINE`;
  `registered_units`: 10/10, без отсутствующих и изменённых; `unit_directives={}`.
- **Комплект и ярлыки:** `release_bundle`: `source=VALID`, `target=MATCH`, `version=1.0.9`;
  `desktop_entrypoints`: launcher MATCH, desktop_file MATCH; `session_desktop_entrypoint`:
  state MATCH, source system.
- **`member_followup`:** не требовался — преддопуск пройден с первой попытки; исходный
  снимок не заменялся.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` | `61192266…` / `94c25f1a…` / `b0a80a70…` |
| `identity.json` / `tree.json` / `heads` / `files` / `names` | `fed6a571…` / `cf4d7f36…` / `e2279bc1…` / `a9503015…` / `3ece6640…` |
| `previous.json` / `health.json` / `input/sources.sha256` | `98976356…` / `0329f2e8…` / `40919517…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `c5da8af6…` / `81c49341…` / `c5b9c87f…` |
| `observe/result.json` / `observe/observe.sha256` | `4a7f1bba…` / `054f15b3…` |
| `ready/result.json` / `ready/ready.sha256` | `e4116aa6…` / `57a4e4eb…` |
| `transition.log` | `100ce398…` |
| `candidate.tar` / `baseline.tar.gz` / `candidate.tar.gz` | `c8a93fe4…` / `ae5c6b30…` / `2adffdd9…` |

Входы (6 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов, `observe/*`, `ready/*` (без
временной ленты), `transition.log` и `sources.sha256` сохранены локально; каталог `pin`
сохранён для установки R14. В отчёте нет адресов, имён, идентификаторов, путей, настроек,
ключей, XML, логов, снимков и отдельных замеров. Публикуются только счётчики, обезличенные
метки событий, относительные времена и проверочные данные.

## Вывод

`PIN=PASS`, `TREE=PASS` (наблюдатель и его тесты; дельта поставки 710/710; 38 имён;
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` **399/399** (8 новых
`test_wait_evidence_`, включая 3 параметра отклонённого обмена; `PRIOR_XML=NOT_AVAILABLE`).
`OBSERVATION=OBSERVED` (`RC=0`, 4530,01 с): один подтверждённый обмен на checkpoint
(`paired=true`, `from_spares=1`, `to_spares=1`, 5→5), сброс отсчёта на 2530,008 с,
следующий complete (2562,904 с) — тот же состав, HEALTHY 5/0/0; максимум покоя 300,932 с.
`READINESS=PASS` (`RC=0`, 335 с, `transition_s=0`): `CHECKS_PASSED`, окно 320,411 с,
покой 311,328 с, снимок HEALTHY 5/0/0 idle, systemd STABLE, дерево 636/636 база,
10/10 units, бандл VALID/MATCH, ярлыки MATCH. `HOST_READY=PASS`, `OVERALL=PASS`,
`install_possible=true`. Установка в этом ТЗ не выполнялась (`APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`); сразу после публикации отчёта выполняется
`p1-mobile-apply-r14-2026-12-29-49eb6c9a` (`APPLY_TASK_SHA=92e6727f20aa39bd9627e78e54daf4c09457a0bb`).
