# ThinkCentre · P1 · Преддопуск R3 с учётом повторных отказов (итог: BLOCKED, наблюдение не набрало 1200 с покоя)

**Итог: BLOCKED — контракты 453/453 и история пройдены (восстановление после 11:00:19
найдено: **11:10:57,976 UTC**, через 657,976 с), но 90-минутное наблюдение не набрало
требуемые 1200 с непрерывного покоя: `OBSERVATION=BLOCKED` (`XGW_PROFILE_QUIET_TIMEOUT`),
7 эпизодов `DEGRADED` у 3 различных участников (6 восстановлений, 1 открытый), все решения
`no_plan`, замен не было; максимальный покой 1050,0 с < 1200, последний сброс — на 5390 с.
Строгая проверка не запускалась: `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`OVERALL=BLOCKED`; `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Ожидание не повторялось; шлюз только читался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-episode-window-2026-12-29-081d2df8` |
| task_sha / task_sha256 | `e1f5ab2befee40c02f73e3eb4fb27b28a781e526` / `31636b718a7ea1107659e396d30b00aabcd12d58fddae270633643665279d8af` |
| candidate / parent | `081d2df8fc30bcad86b6605ff1bc62eba05eaf85` / `df2d0f22a50cc564a2edce350458ba51b3e897af` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-episode-window-20261229` / `9a1ed1902f4d1b2a70c26bb73e0390b1ce561cc6f7432557b3a63a14d00ee2c7` |
| candidate_tar / parent_tar | `529c30a34c3869a735df6f0e9cca97b24b4117b07771d7952708d4cfae865d64` / `f2e7654a88e30a986aeca2d5115cebca0de3e42b4e26a51ad26c168bcc78df67` |
| files / delta / names | `a9503015…` (2 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `2c5b22ea6cac70c325992233b0ed6dc0634f631d` / `17b75730b746b8fdb2e5af9913dd952cb53248efbc571edde776c90513fab1f8` / `f436077cc99faaabc1984b9292c8fdc5667093d5918be3c7f7ad9159cb0739ec` |
| Время | `started_at_utc=2026-12-29T11:51:30Z`, `finished_at_utc=2026-12-29T13:25:29Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `081d2df8…`; от цели
  `0←92`, от R2-основы `cf36f302…` — `0←32`. Кандидат меняет только
  `docs/helpers/release_health_watch.py` и `tests/test_release_health_watch.py`; поставка
  относительно R2 не менялась (только `status.py`). Бандл, `candidate.tar`, `parent.tar`,
  карточка и прежние отчёты (`2c5b22ea…`, `354213b2…`) сверены.
- **INPUTS=PASS:** 6 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `529c30a3…`,
  `delta`, `names`, `prior.xml` (`f46987d7…`, JUnit проверки df2d0f22);
  `sources.sha256` `cd853fcf…`. Архивы совпали с принятыми хешами.
- **CONTRACTS=PASS:** **453/453** за 7,13 с, без пропусков; группы: health_watch 164,
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 37, window_archives 33, backup_window 18. **ROSTER_EPISODES=PASS** —
  5 новых случаев: отбрасывание неподтверждённой смены процесса/состава; различение замены
  и восстановления; запрет пересечения разрывов измерений; сохранение открытого отказа при
  тайм-ауте; учёт повторных отказов до периода покоя. 6 прежних `member_episodes` сохранены.
  **PRIOR_XML=PASS**: 448/448 прежних случаев, ключи совпали с новыми 453 минус 5.
  `contracts.xml` `3924c67c…`, журнал `e34c7a23…`, `contract-check.log` `a22cdd2c…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** фактические **3/58**, в `nodes` — **5/243**, `match=false`,
  `HEALTHY`; `live-counts.json` `c76fe426…`.

## HISTORY = PASS (RC=0; 11:00:00–11:32:08 UTC, 1928 с)

- 151 запись; `outside_records=0`, `records_without_timestamp=0`; журнал покрывает окно
  (oldest 1915,65 с / newest 11,64 с на момент чтения).
- **Восстановление после 11:00:19:** `DEGRADED` 11:00:19,186 → `HEALTHY` **11:10:57,976
  UTC**; длительность **657,976 с**. Это закрывает открытый эпизод из предыдущей истории
  (конец прошлого окна 11:01:18).
- **Последующие события:** `rating_rebalance_proposed` 11:21:18,042; `build_started`
  11:21:18,272; `generation_prepare_failed` **11:21:25,722** (`xray_restart_required`,
  раздел `dns`, `unclassified_section=false`). Новых переходов состояния до конца окна
  11:32:08 нет; смены поколения/ротации нет (`generation_changed=0`, `rotation_committed=0`,
  `build_discarded=0`). Событие DNS в истории — 11:21:25,722; в прошлом отчёте по trace оно
  же указано как 11:21:23,652 (разница ≈2,1 с из-за округления начала окна). Причинная
  связь с отказами участника не доказана.
- `history.json` `9bf9550c…` (`history.log` пуст, `e3b0c442…`).

## OBSERVATION = BLOCKED (RC=3; 11:52:13–13:22:14 UTC, 5401 с)

- **Статус:** `BLOCKED`, `reason=XGW_PROFILE_QUIET_TIMEOUT`, `start_fresh_check=false`;
  наблюдение остановлено на 90-минутном пределе, не набрав 1200 с покоя.
- **Чтения:** 250 complete, 115 checkpoint, 176 repeat (541 выборка);
  `checkpoint_failures={"dead":15,"pending":0}`; `roster_resets=0`,
  `last_roster_reset_s=null`, `swap_attempts=[]`; профиль не менялся
  (`changes={}`, `distinct=0/0`); `profile_activity`: сборок **9**, сбросов окна **12**,
  максимальный покой **1050,0 с**, текущий 0,0 с при требуемых **1200 с**; недоступных
  complete-чтений 49, различных недоступных участников **3**.
- **Эпизоды (member_episodes, обезличенные группы):**
  - **Группа 1** — 5 эпизодов, все `recovered`, решения только `no_plan`, допустимых
    запасных 44 на 32 путях: 2480→2860 с (**380 с**, 20 dead-чтений), 3000→3030 с
    (**30 с**), 3740→3810 с (**70 с**), 3950→4370 с (**420 с**), 4500→4520 с (**20 с**).
  - **Группа 2** — 1 эпизод: 3030→3050 с (**20 с**), `recovered`, `no_plan`, 44 запасных
    на 32 путях.
  - **Группа 3** — 1 эпизод: с 5390 с, **`open`** на конце наблюдения, `no_plan`, 42
    запасных на 31 пути; длительность не определена (`end_s=null`).
  Итого **7 эпизодов, 6 восстановлений, 1 открытый**; событий замены нет, решений о замене
  нет (все `no_plan`).
- **События:** `alive_to_dead=7`, `dead_to_alive=6`, `failed_again_after_recovery=4`;
  `roster_resets=0`, замены участников не выполнялись; все восстановления — прежние
  участники. Последнее чтение (5400 с) — `checkpoint`, HEALTHY, 3 живых / 0 мёртвых /
  0 неизмеренных, 58 запасных (`last_scan_ok_or_slow=44`).
- **Журнал:** `OBSERVED`, 582 записи, окно 5400 с, `outside_records=0`; 9 `build_started`
  и 9 `generation_prepare_failed` — все `xray_restart_required` (DNS), 0 `generation_changed`,
  0 `rotation_committed`, 0 `build_discarded`. В `failure_timeline` 23 записи: 9 отказов
  подготовки в 403,441 / 558,182 / 1149,090 / 1341,192 / 2872,253 / 3811,246 / 4333,030 /
  4741,745 / 5082,722 с и 14 переходов состояния (7 `HEALTHY→DEGRADED`, 7
  `DEGRADED→HEALTHY`; один переход 5389,830 с — восстановление перед самым концом).
  **Разрывов полных измерений >180 с нет**; однако серия отказов/смен состояния не дала
  набрать 1200 с покоя, поэтому наблюдение завершилось тайм-аутом.
- `observe/result.json` `b5a0e98b…`, `observe.sha256` `4f97f2f6…`.

## READINESS = NOT_RUN, HOST_READY = BLOCKED

Наблюдение не дало `OBSERVED`/`start_fresh_check=true`, поэтому строгая проверка с нуля не
открывалась (`ready` отсутствует, `READINESS=NOT_RUN`); ожидание не повторялось.
`HOST_READY=BLOCKED`, `OVERALL=BLOCKED`; установка R3 не начиналась (`APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`). Установленное дерево,
юниты, systemd, комплект и ярлыки в этом прогоне не проверялись (остановка на наблюдении).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `54ed68e9…` / `a8be86cc…` / `ed1f4242…` / `eb68be7b…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `3924c67c…` / `e34c7a23…` / `a22cdd2c…` |
| `history.json` / `history.log` | `9bf9550c…` / `e3b0c442…` (пуст) |
| `observe/result.json` / `observe.sha256` | `b5a0e98b…` / `4f97f2f6…` |
| `DELTA-R2-R3.log` / `live-counts.json` / `sources.sha256` | `848dd8d5…` / `c76fe426…` / `cd853fcf…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 453/453,
`ROSTER_EPISODES=PASS` (5 новых), `PRIOR_XML=PASS` 448/448, `DELTA_R2=PASS` 766/1,
`LIVE_COUNTS=OBSERVED` (3/58 против 5/243), `HISTORY=PASS` (восстановление после 11:00:19 —
11:10:57,976 UTC, 657,976 с; DNS-отказ 11:21:25,722 без нового DEGRADED).
`OBSERVATION=BLOCKED` (`RC=3`, `XGW_PROFILE_QUIET_TIMEOUT`): за 90 минут 7 эпизодов
`DEGRADED` у 3 участников, 6 восстановлений, 1 открытый; все решения `no_plan`, замен и
смен поколения нет; 9 сборок/отказов `xray_restart_required` (DNS); максимальный покой
1050,0 с < 1200, разрывов >180 с нет, но 1200 с непрерывного покоя не набраны.
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`; `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Требуется отдельное
решение владельца по продолжающимся отказам участников; для установки R3 — новое
согласование, свежий строгий преддопуск, проверенная копия и возврат к R2 при отказе.
