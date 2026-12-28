# ThinkCentre · P1 · Состав пула при смене участника и первом измерении (итог: PASS)

**Итог: PASS — исправленный кандидат `d10394d7` прошёл 372/372 контракта (прежний отказ
`test_roster_trace_ignores_checks_rewrites_and_order` исправлен: 2 complete, 1 checkpoint,
1 repeat, ложной смены состава нет); прочитаны оба независимых интервала: история прошлого
наблюдения (673 с) и новое 20-минутное наблюдение с трассировкой состава (`HISTORY=PASS`,
`TRACE=PASS`, `TRACE_JOURNAL=PASS`). При смене состава в новом интервале у добавленного из
запасных участника не было измерения; следующий завершённый снимок также показал его
неизмеренным. Источник смены состава не установлен: подтверждённых замен и применений
перестановки в новом интервале нет; в переходном интервале из журнала — успешное
применение профиля через API и завершение сборки; предложение по рейтингу и два отбрасывания
были ранее в том же наблюдении, но приписывать им смену состава по близости времени нельзя.**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=PASS` 372/372;
`PRIOR_XML=NOT_AVAILABLE`; `FAILED_XML=NOT_AVAILABLE`; `REPLAY=PASS`; `HISTORY=PASS`;
`TRACE=PASS`; `TRACE_JOURNAL=PASS`; `OVERALL=PASS`; `READINESS=SKIPPED`;
`HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `install_possible=false`.
Действия на шлюзе не выполнялись; рабочая версия `b5cbbdeb`/v0.2.0 не изменялась; задания
`e3aafffe` и `8bcfd960` не повторялись.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-roster-replay-2026-12-28-d10394d7` |
| SHA ТЗ / SHA-256 карточки | `6bab55823482f197ea49678788399532eed05b6b` / `5d44937369cdaf8f34e2bfed7a494d3211bed38e3ecf2272f526ea4c1a3e451a` |
| Кандидат / родитель | `d10394d78ca37abf018820b0c554399057fa9229` / `1eef06d996e81bc9bca5e29d824e6cdf1c6f3945` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-roster-replay-20261228`; `cacf574eeb2e50f16b4be9228ebda379c9e7a55df2008786ebffcf09aba02eb2` |
| `candidate.tar` / `parent.tar` | `6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81` / `6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5` |
| Отчёт R1 (roster-trace, FAIL 371/372) / его ТЗ | `d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9` / `a29bf105cbdc93d232a1e8e13069614ff8bcc682`; MD `08bdaf88…`, JSON `2f7c3a7b…` |
| Отчёт R2 (apply-R12) / его ТЗ | `4d00baffc5e94696930fe5e2e09e3b487f567aeb` / `8bcfd96094c651d45c96c070184ab0d9d4c19ffd`; MD `6bff3302…`, JSON `f9745063…` |
| Отчёт R3 (R2-continuous) / его ТЗ | `1482222fdb7e8f9d8f278783775884e82c90fc9e` / `e3aafffe976e4703a7043b603db140c766449fd4`; MD `aa2fa1d1…`, JSON `483d3cfd…` |
| TREE / identity | `identity.json` `dfcb7d41…`; `tree.json` `cf789d2a…`; `files` `49a715f1…` (1 файл: `tests/test_release_health_watch.py`; `docs/helpers` не изменены); `names` 38 (`3ece6640…`); `target...candidate` = `0←78`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0 |
| Входы (7) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `6fb5518e…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `483d3cfd…`, `names` `3ece6640…`, `previous.json` `f9745063…`, `replay.json` `2f7c3a7b…`; `sources.sha256` `2a9f97ba…`; `prior.xml`/`failed.xml` не переданы (соответствующие JUnit локально не сохранились) |
| Время отчёта | `started_at_utc=2026-12-28T20:42:55Z`, `finished_at_utc=2026-12-28T21:06:04Z` |

**Замечания к карточке (не к данным):** (1) В блоке A для отчётов R2/R3 (`4d00baff`,
`1482222f`) в строке `candidate_tar_sha256` указан `6732a09a…` (это `parent.tar` текущего
задания), тогда как оба отчёта относятся к кандидату `188de37b…` и его `candidate.tar`
`5283479a…`; привязка проверена по фактическим опубликованным SHA, остальные утверждения
совпали. (2) В проверочном скрипте D строка `files["previous.json"] ==
data["prior_report_json_sha256"]` сопоставляет `previous.json` (отчёт R2 `4d00baff`, JSON
`f9745063…`, поле `apply_report_json_sha256`) с хешем `replay.json` (отчёт R1 `d66ab4f5`, JSON
`2f7c3a7b…`, поле `prior_report_json_sha256`); фактические входы и identity согласованы:
`prior_report_json_sha256=2f7c3a7b…` ↔ `replay.json`, `apply_report_json_sha256=f9745063…` ↔
`previous.json`. Отчёт содержит фактические значения; сверка выполнена по исправленному
соответствию. Обе неточности — опечатки карточки, данные и привязка согласованы.

## Результаты по этапам

| Этап | Итог | RC / длительность | passed / failed / skipped | JUnit / лог |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 20:42:55–20:43:27Z (32 с) | — | `A.log` `d6bcc91b…` |
| `TREE` | **PASS** | 1 файл: `tests/test_release_health_watch.py`; `docs/helpers` без изменений; дельта поставки 710/710 нулевая; 38 имён; `0←78`; `accepted_history` `0←1` | — | `tree.json` `cf789d2a…`; `files` `49a715f1…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `d10394d7…` | — | `heads` `8a23f4b1…` |
| `INPUTS` | **PASS** | 7 входов; архивы 2 210 773 / 2 231 692 B; SHA сверены | — | `sources.sha256` `2a9f97ba…` |
| `CONTRACTS` | **PASS** | `RC=0`; 9,25 с | **372 / 0 / 0**; группы 115/92/38/18/53/34/22; 10 mobile; CLI-регрессия | JUnit `cf5ed3af…`; лог `821684a1…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | JUnit `1482222f` локально отсутствует; 364 прежних имени прошли в составе 372 | — |
| `FAILED_XML` | **NOT_AVAILABLE** | — | JUnit `d66ab4f5` локально отсутствует; восемь случаев сверены с `replay.json`: `FAIL_TO_PASS` 1, `OTHER=7/7` | — |
| `REPLAY` | **PASS** | — | `REPLAY=PASS`: `test_roster_trace_ignores_checks_rewrites_and_order` — FAIL→PASS; остальные 7 новых — passed | — |
| `HISTORY` | **PASS** | `RC=0`; 3 с | интервал 18:52:31–19:03:44 UTC (673 с), 1 запрос/1 срез, 314 записи, 19 событий; `HISTORY=PASS` | `history/result.json` `f7ae4793…`; `history-check.log` `db651922…` |
| `TRACE` | **PASS** | `RC=0`; 20:44:41–21:04:43Z (1200,02 с) | `OBSERVED`, 121 выборка (39 complete / 66 checkpoint / 16 repeat); 1 смена состава; 20-минутный лимит | `trace/result.json` `00654992…`; `trace-check.log` `3ac0e190…` |
| `TRACE_JOURNAL` | **PASS** | — | журнал `OBSERVED`: 795 записей, 1 запрос/1 срез, окно 1200 с, без ошибок JSON и внеоконных записей | — |
| `OVERALL` | **PASS** | — | оба интервала доступны; разбор корректен; источник смены состава не установлен | — |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | — | преддопуск, установка, `sudo` и откат не запускались; `install_possible=false` | — |

**Восемь новых случаев:** изменённый `test_roster_trace_ignores_checks_rewrites_and_order`
(был FAIL, теперь passed: `completed=2`, `checkpoints=1`, `repeated=1`,
`roster_transitions=[]`, `events={}`); остальные семь (`spare_replaces_live_member_before_first_measurement`,
`separates_retained_unmeasured_from_missing_value`, `keeps_successive_changes_separate`,
`discards_changes_after_interrupted_observation`, `never_changes_the_recovery_gate`,
`journal_uses_same_origin_and_checks_identity[stable]`, `[restarted]`) — passed.

## Интервал 1: история прошлого наблюдения (18:52:31–19:03:44 UTC, 673 с)

- **Чтение:** 1 запрос / 1 срез; 314 записей; 19 событий; `invalid_json=0`,
  `outside_records=0`, `records_without_timestamp=0`; `window.duration_s=673`.
- **Счётчики:** `build_started=6`, `build_finished=6`, `build_discarded=0`,
  `rotation_committed=0`, `generation_changed=0`, `rotation_build_error=0`,
  `watchdog_error=0`; применения: `profile_apply→api=5`,
  `rating_rebalance_apply→api=1`; `rating_rebalance_proposals=1`; неизвестных 0.
- **Переходы/сборки:** `finished_by_source`: `profile_apply=5`, `rating_rebalance_apply=1`;
  `open_at_end=false`, `unpaired_boundaries=0`, `ambiguous_applies=0`, `clock_regressions=0`,
  пауз 5 (≥300 с — 0, максимум 42,252 с, минимум 26,261 с).
- **Последние 30 секунд (главное отличие от окна `43533f4a`):**
  `rating_rebalance_proposed` на **647,234 с** → `build_started` **649,285 с** →
  **успешное `rating_rebalance_apply` через API** **660,182 с** → `build_finished`
  **660,229 с**. Применения `profile_apply` были ранее: 433,577; 470,065; 514,331; 559,357;
  606,865 с. Отбрасываний и подтверждённых замен нет.
- **Сравнение с прошлым окном (`43533f4a`, 18:43:19–18:58:21):** там после
  `rating_rebalance_proposed` (+395,123 с) шли `build_discarded` (+400,714 с) и
  `profile_apply` (+411,084 с), а `rating_rebalance_apply` отсутствовал. В новом интервале
  последовательность иная: предложение → сборка → **успешное применение перестановки** →
  завершение сборки, без отбрасывания. Это отдельный интервал; переносить его события на
  новое наблюдение нельзя. История не содержит идентификаторов участников, поэтому по ней
  нельзя назвать, кто именно остался без измерения.

## Интервал 2: новое наблюдение с трассировкой состава (20:44:41–21:04:43 UTC, 1200 с)

- **Статус:** `OBSERVED`, `RC=0`; `profile_trace_limit_s=1200`, `start_fresh_check=false`
  (наблюдение никогда не даёт право на преддопуск); 121 выборка = 39 complete + 66 checkpoint
  + 16 repeat; `samples` в отчёт не переносится.
- **Снимки:** 39 завершённых, все `HEALTHY`; решения `changed_config=24`,
  `state_not_eligible=15`; снимков с отказами — 14 (`complete.healthy_with_issues=14`, из них
  3 `unmeasured` и 1 `unavailable`); `checkpoint_failures={dead:1, pending:0}`.
- **События:** `roster_changes=1`, `alive_to_dead=1`, `dead_to_alive=1`,
  `removed_while_dead=0`.
- **Смена состава (`roster_transitions[0]`):** от **396,683 с** до **404,811 с**
  (по времени записи снимка от начала чтения): **added `{unmeasured:1}`** (добавлен из
  запасных, `added_from_spares=1`), **removed `{alive:1}`** (ушёл в запасные,
  `removed_to_spares=1`), **retained `{alive:4}`**; **`next_complete = {unmeasured:1}`**.
  Иными словами, у **добавленного из запасных участника не было измерения** при смене
  состава, и **следующий завершённый снимок также показал его неизмеренным**. К концу
  наблюдения (`last_complete`, 1180,01 с) снимок — HEALTHY, 5 живых / 0 мёртвых /
  0 неизмеренных; `last` (на 1200 с) — HEALTHY, 5/0/0, issues пусты, rotation idle.
- **Журнал нового наблюдения:** `OBSERVED`; 795 записей; 1 запрос/1 срез; окно 1200 с,
  `invalid_json=0`, `outside_records=0`, `records_without_timestamp=0`;
  `build_started=28`, `build_finished=24`, `build_discarded=4`, `rotation_committed=0`,
  `generation_changed=0`, `generation_prepare_failed=0`, `rotation_build_error=0`,
  `watchdog_error=0`; применения: `profile_apply→api=24`, `rating_rebalance_apply=0`;
  `rating_rebalance_proposals=1`; отказов/отклонений/перезапусков 0.
- **События журнала в переходном интервале (396,683–404,811 с):** ровно **2** —
  `profile_apply → api` на **402,465 с** и `build_finished` на **402,895 с**.
  `rating_rebalance_proposed` был на **375,144 с** (за 21,5 с до начала перехода), после него
  два `build_discarded` (380,836 и 390,521 с) и `build_started` (392,181 с); ни
  `rotation_committed`, ни `rating_rebalance_apply`, ни изменения подписки в интервале нет.
- **Активность профилей:** сборок 28; изменений 30 (только `spares`), различных серверов:
  `spares` 8, `members` 0; сбросов 2; текущий покой 0,0 с, максимальный 43,015 с;
  `unavailable_complete_reads=1`, `unavailable_distinct=1`,
  `unavailable_with_profile_changes=0`.

## Ответ на вопрос и границы вывода

- **У кого не было измерения при смене состава:** у **добавленного из запасных участника**
  (`added={unmeasured:1}`, `added_from_spares=1`); удалённый участник был жив
  (`removed={alive:1}`), четверо остальных оставались живы (`retained={alive:4}`).
- **Что показал следующий завершённый снимок:** тот же новый участник оставался
  **неизмеренным** (`next_complete={unmeasured:1}`); позже, к концу 20-минутного наблюдения,
  все пятеро стали измеренными (5/0/0, HEALTHY).
- **Источник смены состава не установлен.** В новом интервале подтверждённых замен
  (`rotation_committed`) и применений перестановки (`rating_rebalance_apply`) нет; в
  переходном интервале журнала — успешное применение профиля через API и завершение сборки.
  Предложение по рейтингу и два отбрасывания произошли в том же наблюдении ранее, но
  приписывать смену состава им только по близости времени нельзя. История прошлого
  наблюдения показывает успешное применение перестановки на 660,182 с (через ~10 с после
  смены состава в том окне), но это другой интервал и другие данные; на новое наблюдение
  они не переносятся.
- **Результат нового наблюдения относится только к его собственному интервалу**; он не
  доказывает причину прошлой смены состава и не подтверждает 300 с покоя для преддопуска
  (наблюдение `start_fresh_check=false`).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C1.log` / `C2.log` | `d6bcc91b…` / `c0699f63…` / `a06c3ab3…` / `1eb8e51a…` |
| `identity.json` / `tree.json` / `heads` / `files` / `names` | `dfcb7d41…` / `cf789d2a…` / `8a23f4b1…` / `49a715f1…` / `3ece6640…` |
| `previous.json` / `health.json` / `replay.json` / `input/sources.sha256` | `f9745063…` / `483d3cfd…` / `2f7c3a7b…` / `2a9f97ba…` |
| `candidate.tar` / `baseline.tar.gz` / `candidate.tar.gz` | `6fb5518e…` / `ae5c6b30…` / `2adffdd9…` |
| `contracts.xml` / `contracts.log` | `cf5ed3af…` / `821684a1…` |
| `history/result.json` / `history-check.log` | `f7ae4793…` / `db651922…` |
| `trace/result.json` / `trace-check.log` | `00654992…` / `3ac0e190…` |

Входы (7 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, `replay.json`, JUnit/логи контрактов, `history/*`, `trace/*`
(без временной ленты) и `sources.sha256` сохранены локально; в публикацию не входят. В
отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и
отдельных замеров; опубликованы счётчики, обезличенные метки событий, относительные времена
и проверочные данные. Каталог `pin` удаляется после публикации; код, планы и старые отчёты не
менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (исправлен только тест; `docs/helpers` без изменений; дельта
поставки 710/710; 38 имён; `TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` **372/372**
(прежний отказ исправлен: 2 complete, 1 checkpoint, 1 repeat, ложной смены состава нет;
`REPLAY=PASS`; 8/8 новых случаев). `HISTORY=PASS`: 18:52:31–19:03:44 UTC, 673 с, 314
записей, 6 сборок, 5 `profile_apply` + 1 `rating_rebalance_apply` через API, предложение
по рейтингу на 647,234 с и успешное применение на 660,182 с; отбрасываний и замен нет.
`TRACE=PASS`: 20:44:41–21:04:43 UTC, 1200 с, 121 выборка, 39 complete (все HEALTHY),
1 смена состава на 396,683–404,811 с: добавлен из запасных **неизмеренный** участник,
удалён живой, четверо сохранены; следующий complete — снова **неизмеренный**; к концу
5/0/0; журнал OBSERVED (795 записей, 24 `profile_apply` через API, 4 отбрасывания,
1 предложение по рейтингу, 0 подтверждённых замен и 0 `rating_rebalance_apply`).
`TRACE_JOURNAL=PASS`, `OVERALL=PASS`. **Источник смены состава не установлен**; вывод
относится только к новому интервалу; 300 с покоя не подтверждаются. `READINESS=SKIPPED`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `install_possible=false`;
рабочая версия и состояние ThinkCentre не изменены.
