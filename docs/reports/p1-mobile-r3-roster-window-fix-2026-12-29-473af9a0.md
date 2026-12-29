# ThinkCentre · P1 · Исправление короткой серии и преддопуск R3 (итог: BLOCKED, наблюдение прервано разрывом измерений)

**Итог: BLOCKED — исправление подтверждено (436/436, короткая серия 590 с из 600 даёт
`XGW_PROFILE_QUIET_TIMEOUT` и `start_fresh_check=false`), но 600-секундное наблюдение
заблокировано разрывом полных измерений: `XGW_HEALTH_OBSERVATION_GAP`
(`completion_gaps=1`).** В наблюдении 09:42:10–10:12:11 UTC: 74 complete, 58 checkpoint,
49 repeat; все 181 выборка — `HEALTHY`, 3 живых / 0 мёртвых / 0 неизмеренных; участник не
терялся, замен не было, профиль не менялся, сборок 6, фактический покой **610,002 с** при
пороге 600. Однако между complete-чтениями на 920 с и 1160 с прошло 240 с (в этот интервал
шли только checkpoint-чтения с фазой `checks`), и помощник признал серию неполной.
Строгая проверка не запускалась: `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`OVERALL=BLOCKED`; `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Шлюз только читался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-roster-window-fix-2026-12-29-473af9a0` |
| task_sha / task_sha256 | `06f8fb46b0079117b50c9b972b03a9a42f69da87` / `002bc9f03ff55cf63074d33fcb848faa838ab511f57839e90c610467ecb5a375` |
| candidate / parent | `473af9a025bf6ce675dc7c88438aa652ee6b12bf` / `63d5af0724a13cf497812ea4313e0fc9ff906a1c` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-roster-window-fix-20261229` / `bda8c34d819040b0e8953f58b12282f4a536565ba816d36f0d1c1e0fb8acf2f9` |
| candidate_tar / parent_tar | `3076f22eb0c6251c49362e847c56afb1e91cff57564e34bbec84c0a13e1a9e83` / `36035a13bc13890d0c9ce1d4e14845d189ad9216accce66b05929604279f0cda` |
| files / delta / names | `a9503015…` (2 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `199c1f163630fc7fca5df8cc7b12653f8c70958c` / `239b96ba698758ae8d78fdefeba8275a0738ef6b36a531e91b2d53de989c1ca4` / `0de9aaa70077e18fc305c2057ad8a13ea42934b260d90767caa7ad5a34aea4d0` |
| Время | `started_at_utc=2026-12-29T09:41:30Z`, `finished_at_utc=2026-12-29T10:13:14Z` |

## Привязка, входы и контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `473af9a0…`; от цели
  `0←89`, от R2-основы `cf36f302…` — `0←29`. Кандидат меняет только
  `docs/helpers/release_health_watch.py` и `tests/test_release_health_watch.py`; поставка
  относительно R2 не менялась (только `status.py`). Бандл, `candidate.tar`, `parent.tar`,
  карточка, оба прежних отчёта (`199c1f16…`, `f0fae306…`) сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `3076f22e…`,
  `delta`, `names`, `prior.xml` диагностики `05ecd69a…`, `failed.xml` прошлого отказа
  `ba088303…`; `sources.sha256` `0ad5a3f7…`. Архивы совпали с принятыми хешами.
- **CONTRACTS=PASS:** **436/436** за 7,29 с, без пропусков; группы: health_watch 147,
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 37, window_archives 33, backup_window 18. Все 5 случаев `roster_quiet`
  прошли; `SHORT_SERIES=PASS` (`test_roster_quiet_does_not_open_preflight_on_short_series`);
  `FAILED_XML=PASS`: прежний набор 435/436 с единственным отказом именно этого теста,
  теперь он исправлен; `PRIOR_XML=PASS`: 431/431 прежних случаев сохранены, ключи совпали
  с новыми 436 минус 5 `roster_quiet`. Проверены: 61 complete в короткой серии, покой 590 с
  из 600 с блокировкой по тайм-ауту, CLI принимает 300/600/5390 и отклоняет
  299/5391/5400, без параметра — 300 с, строгий порог — 300 с.
  `contracts.xml` `495967b5…`, журнал `ede0b662…`, `contract-check.log` `c4fa86a1…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`),
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** фактические **3/58**, в `nodes` — **5/243**, `match=false`,
  `HEALTHY`; `live-counts.json` `c76fe426…`.

## OBSERVATION = BLOCKED (RC=3; 09:42:10–10:12:11 UTC, 1801 с)

- **Итог:** `status=BLOCKED`, `reason=XGW_HEALTH_OBSERVATION_GAP`, `start_fresh_check=false`;
  `C_EXIT=1` — при блокировке наблюдения строгая проверка не запускается.
- **Чтения:** 74 complete, 58 checkpoint, 49 repeat (181 выборка). Все 181 — `HEALTHY`,
  3 живых / 0 мёртвых / 0 неизмеренных; переходов в `DEGRADED`, потерь и восстановлений
  участника нет; `roster_resets=0`, `last_roster_reset_s=null`, `swap_attempts=[]`;
  профиль не менялся (`changes={}`, `distinct=0/0`); `unavailable_complete_reads=0`.
- **Покой и сборки:** `profile_activity`: сборок 6, сбросов окна 2, максимальный и текущий
  покой **610,002 с** при требуемом 600 с; последний complete и последнее чтение — HEALTHY
  3/0/0, 58 запасных (`last_scan_ok_or_slow=41`), `elapsed_s=1800`.
- **Причина блокировки — разрыв полных измерений:** complete на 920 с, затем следующий
  complete только на 1160 с (интервал 240 с); между ними 23 checkpoint-чтения (930–1150 с)
  с фазой watchdog `checks` и работающей сборкой/менеджером (`assembly_state` менялся
  ready/idle/queued), `measurement_age_s` каждого чтения 3,5–19,3 с (свежесть отдельного
  чтения не нарушалась), но полного измерения не было 240 с. Помощник зафиксировал
  `events={"completion_gaps":1}` и по своей инвариантной проверке отклонил серию.
  `checkpoint_failures={"gap":0,"pending":0}`.
- **Журнал:** `journal.status=SKIPPED` — при причине `XGW_HEALTH_OBSERVATION_GAP` помощник
  не собирает журнал; поэтому события DNS/подготовки Xray, переходы состояния и попытки
  замены по журналу в этом прогоне **недоступны**. По выборкам переходов состояния не было
  (все HEALTHY), попыток замены нет (`swap_attempts=[]`); вывод о причинах разрыва
  ограничен наблюдением: разрыв совпал с длительной фазой `checks`/сборки, но причинная
  связь с DNS/подготовкой по журналу не проверяема в этом прогоне.
- `observe/result.json` `ac7f3941…`, `observe.sha256` `7632dcca…`.

## READINESS = NOT_RUN, HOST_READY = BLOCKED

Наблюдение не дало `OBSERVED`/`start_fresh_check=true`, поэтому отдельная строгая проверка
с нуля не открывалась (`ready` не создавалась, `READINESS=NOT_RUN`); ожидание не
повторялось. `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`; установка R3 не начиналась
(`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`).
Для допуска по-прежнему нужны 636/636 файлов R2, 635 совпадений с R3, 10/10 юнитов,
systemd 5/5 дважды, комплект и ярлыки — они не проверялись в этом прогоне из-за остановки
на наблюдении.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `87f4478f…` / `3dae06ec…` / `268b1fbb…` / `fffd4e99…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `495967b5…` / `ede0b662…` / `c4fa86a1…` |
| `DELTA-R2-R3.log` / `live-counts.json` / `sources.sha256` | `848dd8d5…` / `c76fe426…` / `0ad5a3f7…` |
| `observe/result.json` / `observe.sha256` | `ac7f3941…` / `7632dcca…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`; `CONTRACTS=PASS` 436/436;
`SHORT_SERIES=PASS` (короткая серия: 61 complete, 590 с покоя из 600 — тайм-аут и
`start_fresh_check=false`); `FAILED_XML=PASS` (435/436 → исправленный случай проходит);
`PRIOR_XML=PASS` 431/431; `DELTA_R2=PASS` 766/1; `LIVE_COUNTS=OBSERVED` 3/58 против 5/243.
`OBSERVATION=BLOCKED` (`RC=3`, `XGW_HEALTH_OBSERVATION_GAP`, `completion_gaps=1`): все
181 выборка HEALTHY 3/0/0, 0 потерь/замен, покой 610,002 с, но между complete на 920 с и
1160 с прошло 240 с checkpoint-чтений; журнал из-за причины не собирался.
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`; `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Ожидание не
повторялось; для продолжения нужен новый проход наблюдения без разрыва полных измерений
(либо разбор причины 240-секундной серии `checks` на стороне шлюза) и затем строгая
проверка. Установка R3 по-прежнему требует отдельного согласования владельца, нового
строгого преддопуска, проверенной копии и возможности возврата к R2.
