# ThinkCentre · P1 · Повтор проверки журнала подготовки sing-box перед R3 (итог: PASS по полноте диагностики)

**Итог: PASS (только полнота диагностики).** Исправление теста подтверждено: **462/462**
контрактов, `TIMELINE_OPT_IN=PASS`, `FAILED_XML=PASS` (прежний набор 461/462 с единственным
отказом исправлен), `PRIOR_XML=PASS` 453/453. Источник каждого из **10 отказов подготовки**
определён по конечной записи сборки; неопределённых нет. В окне 11:00:00–11:32:08 —
1 отказ: операция **`rating_rebalance_apply`** (11:21:25,722; `preparation_aborted`
11:21:27,167); восстановление после 11:00:19 — 11:10:57,976 (интервал **638,790 с**). В окне
11:52:13–13:22:13 — **9 отказов**, все `aborted`: **5 `rating_rebalance_apply`**,
**2 `profile_apply`**, **2 `subscription`**; успешных применений, замен и смен поколения нет.
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`; ожидание не
повторялось, шлюз только читался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6` |
| task_sha / task_sha256 | `d2a650109f807094b0b7d9822b679dcb1f45bb1a` / `7b4e06771c84ba674dd55a2de042c04f395a663df34af3050323f685654435c6` |
| candidate / parent | `353ab8c6a05b0c1e833fb213ef2e4c7ef32d1182` / `d901311f77c67f2c5f86a8f071ab9d522a1b64a4` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-prepare-history-fix-20261229` / `8dbfe201854e1968535a9310991013e4c1b12a7da40fd7aa164e4914fa52253b` |
| candidate_tar / parent_tar | `e02b57c46b0bc55f2251e8906f0390c5812182f07322bff651c93e7402b044f3` / `1e72bc1fa353ab3cd1ac51e87847fa989618dfc617f9184dfdc4f408837c9371` |
| files / delta / names | `3b43035b…` (1 файл) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `6a5727bdf77937e1e6f6f44ebe3d6831d4cb7543` / `e5f074510a95f6b6e52ee7f7cce61ab25700c99b4062b845ac3d854b5b10b7d2` / `de602f13ac731ae661340084fbbaa3f351280fb535ed6cc52160a2e97ff14a06` |
| Время | `started_at_utc=2026-12-29T14:01:25Z`, `finished_at_utc=2026-12-29T14:03:07Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `353ab8c6…`; от цели
  `0←94`, от R2-основы `cf36f302…` — `0←34`. Кандидат меняет только
  `tests/test_rotation_journal.py`; поставка относительно R2 не менялась (`status.py`);
  бандл, `candidate.tar`, `parent.tar`, карточка и прежние отчёты (`6a5727bd…`,
  `a9599fc4…`) сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `e02b57c4…`,
  `delta`, `names`, `prior.xml` (`3924c67c…`, JUnit 081d2df8), `failed.xml` (`03d3053c…`,
  JUnit d901311f); `sources.sha256` `850b45ae…`.
- **CONTRACTS=PASS:** **462/462** за 7,86 с, без пропусков; группы: health_watch 167,
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 43, window_archives 33, backup_window 18. Все 9 новых случаев
  `preparation_history` прошли; **TIMELINE_OPT_IN=PASS**
  (`test_preparation_history_is_opt_in_and_requires_a_window`); **FAILED_XML=PASS**:
  прежний набор 461/462 с единственным отказом именно этого теста, теперь 462/462;
  **PRIOR_XML=PASS**: 453/453 прежних случаев сохранены, ключи совпали с новыми 462 минус 9
  `preparation_history`. `contracts.xml` `e3c9967a…`, журнал `e1aed950…`,
  `contract-check.log` `890eb56c…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** фактические **3/58**, в `nodes` — **5/243**, `match=false`,
  `HEALTHY`; `live-counts.json` `c76fe426…`.

## EARLIER = PASS (11:00:00–11:32:08 UTC; 1928 с; 151 запись)

- Журнал покрывает окно (`outside_records=0`, `records_without_timestamp=0`); 1
  `build_started` (1 278 272 471 мкс), 1 `generation_prepare_failed` (1 285 721 665 мкс,
  `xray_restart_required`, `dns`), `rotation_build_error=0`, `generation_changed=0`,
  `rotation_committed=0`, `build_discarded=0`.
- **Источник отказа:** `preparation_history.attempts`:
  `start_us=1278272471`, `failed_us=1285721665`, `terminal_us=1287166975`,
  `outcome=aborted`, `source=rating_rebalance_apply`; `by_source={"rating_rebalance_apply":1}`,
  неопределённых **0**. Конечное сообщение — `preparation_aborted` в 1 287 166 975 мкс;
  `rating_rebalance_proposed` — 1 278 041 576 мкс (1 предложение); `apply_sources={}`,
  все `related_changes` и `rotation_apply` — нули (успешных применений не было).
- **Предшествующее состояние:** последний видимый переход до отказа — `HEALTHY` в
  657 976 376 мкс; состояние перед отказом — **HEALTHY**.
- **Восстановление:** `DEGRADED` 19 186 292 мкс → `HEALTHY` 657 976 376 мкс; разность
  **638 790 084 мкс (638,790 с)**. Значение 657,976 с в прошлом отчёте — смещение от начала
  окна, а не длительность.
- `assembly_intervals`: `open_at_end=true`, `unpaired_boundaries=0`, `gaps=0`,
  `clock_regressions=0`; `earlier.json` `e1c5dff1…`, `.rc` `fcc85543…`.

## OBSERVED_WINDOW = PASS (11:52:13–13:22:13 UTC; 5400 с; 582 записи)

- **Агрегаты:** 582 записи; 9 `build_started`, 9 `generation_prepare_failed` — все
  `xray_restart_required`, раздел `dns`; 5 `rating_rebalance_proposed`;
  `rotation_build_error=0`, `generation_changed=0`, `rotation_committed=0`,
  `build_discarded=0`; 14 переходов состояния (7 `DEGRADED`, 7 восстановлений);
  `apply_sources={}`; все `related_changes` и `rotation_apply` — нули; замен нет.
- **Источник каждого отказа (9/9 определены, неопределённых 0):**

| № | start_us | failed_us | terminal_us | source | outcome |
| --- | --- | --- | --- | --- | --- |
| 1 | 396 502 934 | 404 767 345 | 406 848 804 | `rating_rebalance_apply` | aborted |
| 2 | 557 253 393 | 559 507 729 | 561 073 667 | `subscription` | aborted |
| 3 | 1 146 764 176 | 1 150 415 642 | 1 171 226 349 | `profile_apply` | aborted |
| 4 | 1 321 693 336 | 1 342 518 327 | 1 359 995 280 | `rating_rebalance_apply` | aborted |
| 5 | 2 858 289 927 | 2 873 579 563 | 2 875 163 174 | `rating_rebalance_apply` | aborted |
| 6 | 3 803 937 273 | 3 812 571 954 | 3 814 945 735 | `rating_rebalance_apply` | aborted |
| 7 | 4 331 935 301 | 4 334 356 392 | 4 336 830 309 | `subscription` | aborted |
| 8 | 4 728 602 225 | 4 743 071 498 | 4 746 781 639 | `rating_rebalance_apply` | aborted |
| 9 | 5 080 947 746 | 5 084 047 775 | 5 096 678 760 | `profile_apply` | aborted |

  `by_source={"profile_apply":2,"rating_rebalance_apply":5,"subscription":2}`; у каждого
  `aborted` есть начало, ровно один отказ (совпадает с `failure_timeline`) и одно конечное
  сообщение `preparation_aborted`; `discarded`/`finished` отсутствуют.
- **Предшествующее состояние по последнему видимому переходу:** для отказов №1–4 переходов
  до них в окне нет — **unknown** (внешняя история до 11:52:13 даёт HEALTHY); №5 —
  HEALTHY (2 857 170 181); №6 — HEALTHY (3 802 369 039); №7 — **DEGRADED** (3 929 455 597;
  восстановление в 4 358 289 836, уже после отказа); №8 — HEALTHY (4 511 812 930);
  №9 — HEALTHY (4 511 812 930).
- **Сравнение с прежним JSON (081d2df8):** счётчики совпали (582 записи, 9 сборок,
  9 отказов DNS, 14 переходов, 5 предложений рейтинга, 0 замен). Смещения в мкс в новом
  окне **больше на 1 326 083 мкс** для всех событий: например, отказы
  404 767 345 против 403 441 262, 559 507 729 против 558 181 646, 5 084 047 775 против
  5 082 721 692; переходы 2 466 546 703 против 2 465 220 620. Причина — привязка нового
  окна к 11:52:13,000000, тогда как journal предыдущего наблюдения начинался примерно на
  1,326 с раньше (округление начала до секунды). UTC-время событий одно и то же; границы:
  новое окно [11:52:13, 13:22:13), прежний journal — [≈11:52:11,674, ≈13:22:11,674).
- **Сопоставление с операциями:** 5 отказов `rating_rebalance_apply` соответствуют 5
  предложениям перестановки по рейтингу; 2 `profile_apply` и 2 `subscription` — профильным
  операциям/подписке; `apply_sources` пуст, `related_changes` и `rotation_apply` нулевые:
  ни одна из 9 операций не завершилась применением, все прерваны подготовкой.
  `assembly_intervals`: `open_at_end=true`, `unpaired_boundaries=8`, `gaps=0` — прежняя
  сводка считает только `finished`/`discarded`, поэтому 9 `preparation_aborted` в неё не
  входят и сверяются отдельно по конечным сообщениям (9 = 9).
- `observed.json` `579d6bf9…`, `.rc` `9429ba0b…`.

## Выводы

1. **Источник каждого отказа определён (10/10):** в EARLIER — 1 `rating_rebalance_apply`;
   в OBSERVED — 5 `rating_rebalance_apply`, 2 `profile_apply`, 2 `subscription`; все
   `aborted`, неопределённых 0. Подготовка останавливала именно эти операции; ни одна не
   была применена, замены и смена поколения не выполнялись.
2. **Восстановление после 11:00:19** — 11:10:57,976 UTC; длительность отказа
   **638,790 с** (638 790 084 мкс), а не 657,976 с (это смещение от начала окна).
3. **Совпадение отказов подготовки с эпизодами недоступности участников по времени**
   наблюдалось (например, отказ №7 произошёл при `DEGRADED`), но часть отказов пришлась на
   `HEALTHY`; причинная связь по журналу не доказывается — это только временное совпадение.
4. **Ограничения:** предсостояние для первых четырёх отказов OBSERVED в окне не видно
   (`unknown`); источник определяется по конечной записи `preparation_aborted`, а не по
   предположениям; `OBSERVATION`/`READINESS` не выполнялись, ожидание не повторялось.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `d3d2044a…` / `bcbe2904…` / `c7dc2de6…` / `f5c3b4b0…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `e3c9967a…` / `e1aed950…` / `890eb56c…` |
| `earlier.json` / `earlier.rc` / `earlier.log` | `e1c5dff1…` / `fcc85543…` / `e3b0c442…` (пуст) |
| `observed.json` / `observed.rc` / `observed.log` | `579d6bf9…` / `9429ba0b…` / `e3b0c442…` (пуст) |
| `DELTA-R2-R3.log` / `live-counts.json` / `sources.sha256` | `848dd8d5…` / `c76fe426…` / `850b45ae…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 462/462,
`PREPARATION_HISTORY=PASS` (9 новых случаев), `TIMELINE_OPT_IN=PASS`,
`FAILED_XML=PASS` (461/462 → 462/462), `PRIOR_XML=PASS` 453/453, `DELTA_R2=PASS` 766/1,
`LIVE_COUNTS=OBSERVED` (3/58 против 5/243), `EARLIER=PASS` (1 отказ —
`rating_rebalance_apply`; восстановление 638,790 с), `OBSERVED_WINDOW=PASS` (9 отказов:
5 `rating_rebalance_apply`, 2 `profile_apply`, 2 `subscription`; все `aborted`, 0
неопределённых; смещения +1 326 083 мкс из-за границы окна), `OVERALL=PASS` — диагностика
полная. `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Для установки R3 нужны отдельное согласование владельца, свежий строгий преддопуск,
проверенная копия и возврат к R2 при отказе.
