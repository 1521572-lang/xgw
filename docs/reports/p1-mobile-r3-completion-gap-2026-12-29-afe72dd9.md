# ThinkCentre · P1 · Разрыв полных измерений и преддопуск R3 (итог: BLOCKED, строгое окно прервано отказом участника)

**Итог: BLOCKED — исправление разрыва подтверждено (442/442; разрыв >180 с обнуляет отсчёт,
первое полное измерение после разрыва закрывает его), история 09:42:10–10:12:11 UTC
объяснила 240-секундный разрыв шестью попытками сборки/подготовки Xray с отказом
`xray_restart_required` (DNS) в 09:57:29–10:00:58; новое наблюдение прошло (`OBSERVED`,
600 с покоя, 3 кратких `DEGRADED` того же участника, замен нет), но отдельное строгое окно
снова прервано недоступностью участника: `blocked_by=[XGW_GATEWAY_NOT_HEALTHY,
XGW_MEMBERS_UNAVAILABLE, XGW_WATCHDOG_INCOMPLETE]`, `reload_pending_only=false`,
`WINDOW_CHECK=BLOCKED`.** `READINESS=BLOCKED` (`RC=3`, 664 с), `HOST_READY=BLOCKED`,
`OVERALL=BLOCKED`; `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Ожидание не повторялось; шлюз только читался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-completion-gap-2026-12-29-afe72dd9` |
| task_sha / task_sha256 | `632211f1c7457f26528e9bba2529acbdc70e9721` / `7169d6db61a1404eaa49eb21cabda240a5dea5bbc10b6033ad670474ec06f63a` |
| candidate / parent | `afe72dd976323b3af7afce1d8150b27ab8b27701` / `473af9a025bf6ce675dc7c88438aa652ee6b12bf` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-completion-gap-20261229` / `5a3d55742797aafacde2b84c880d61291f5d8749d79f47bf6db151ad5b71f916` |
| candidate_tar / parent_tar | `6fca615356bd2d1685a1285f9414f172598e24251856d4178315d69ee56655b3` / `3076f22eb0c6251c49362e847c56afb1e91cff57564e34bbec84c0a13e1a9e83` |
| files / delta / names | `a9503015…` (2 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `31903b64f6581f2f5cca42ae04f4c03883a80b50` / `5242f1d9ed9ffdfc3ed8275af63d909b38cde9c83ebb017021687173493fdbfd` / `4a32e5a855a70cf9b97b985e5485ee568ca61c83e624d4875560ccae19985029` |
| Время | `started_at_utc=2026-12-29T10:21:20Z`, `finished_at_utc=2026-12-29T11:01:18Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `afe72dd9…`; от цели
  `0←90`, от R2-основы `cf36f302…` — `0←30`. Кандидат меняет только
  `docs/helpers/release_health_watch.py` и `tests/test_release_health_watch.py`; поставка
  относительно R2 не менялась (только `status.py`). Бандл, `candidate.tar`, `parent.tar`,
  карточка и прежние отчёты (`31903b64…`, `199c1f16…`) сверены.
- **INPUTS=PASS:** 6 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `6fca6153…`,
  `delta`, `names`, `prior.xml` (`495967b5…`, JUnit проверки 473af9a0); `sources.sha256`
  `3949d222…`. Архивы совпали с принятыми хешами.
- **CONTRACTS=PASS:** **442/442** за 7,34 с, без пропусков; группы: health_watch 153,
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 37, window_archives 33, backup_window 18. **COMPLETION_GAP=PASS** — 6
  новых случаев: граница разрыва и недостоверные часы; checkpoint-чтения не засчитываются
  в покой; блокировка короткого «хвоста» и устаревших checkpoint; CLI-флаг только для
  stable-roster; отбрасывание обоих прерванных интервалов; требование свежего интервала
  после восстановления. **PRIOR_XML=PASS**: 436/436 прежних случаев сохранены, ключи
  совпали с новыми 442 минус 6 `completion_gap`. `contracts.xml` `bdf8997f…`,
  журнал `67587a82…`, `contract-check.log` `66d898b6…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** фактические **3/58**, в `nodes` — **5/243**, `match=false`,
  `HEALTHY`; `live-counts.json` `c76fe426…`.

## HISTORY = PASS (RC=0; 09:42:10–10:12:11 UTC, 1801 с)

- 230 записей, `outside_records=0`, `records_without_timestamp=0`, `invalid_json=0`;
  окно 1801 с полностью покрыто.
- **Сборки и отказы:** 6 `build_started`, 6 `generation_prepare_failed` (все —
  `xray_restart_required`, раздел `dns`, `unclassified_section=false`),
  1 `build_discarded`; `generation_changed=0`, `rotation_committed=0`,
  `rotation_build_error=0`, `watchdog_error=0`.
  Хронология: 09:52:14,416 → отказ 09:52:25,835; 09:57:29,001 → отказ 09:57:31,587;
  09:58:43,198 → 09:58:45,477; 09:59:54,177 → 09:59:56,389; 10:00:26,107 → 10:00:28,184;
  10:00:47,330 → 10:00:58,126; `build_discarded` 10:00:47,146.
- **Разрыв 920–1160 с (09:57:30–10:01:30):** первая сборка в этом интервале началась в
  09:57:29,001 — за ~1 с до номинальной границы (округление начала); далее пять сборок
  09:57:29–10:00:47 и пять отказов 09:57:31–10:00:58 лежат в/на границе разрыва; шестая
  сборка (09:52:14) и её отказ — до разрыва. После последнего отказа 10:00:58 следующее
  полное измерение получено в 10:01:50 (1160 с), через 240 с после предыдущего complete
  на 920 с. Совпадение по времени полное; **доказательств причинной связи нет** —
  журнал фиксирует только временное совпадение серии подготовок и разрыва, а смена
  поколения не происходила. `history.json` `ce1ce81f…`.

## OBSERVATION = OBSERVED (RC=0; 10:22:15–10:47:17 UTC, 1502 с)

- **Чтения:** 75 complete, 20 checkpoint, 56 repeat (151). `start_fresh_check=true`;
  `roster_resets=0`, `last_roster_reset_s=null`, `swap_attempts=[]`;
  `profile_activity`: сборок 0, изменений профиля 0 (`changes={}`, `distinct=0/0`), сбросов
  окна 3, максимальный/текущий покой **609,997 с** при требуемом 600 с.
- **Участники:** `events={"alive_to_dead":3,"dead_to_alive":3,"failed_again_after_recovery":2}`;
  3 эпизода `DEGRADED` с одним и тем же участником (всего 37 DEGRADED-чтений):
  280→400 с (≈120 с), 540→720 с (≈180 с), 800→870 с (≈70 с); каждый раз восстановление
  **того же** участника, замен не было (`roster_transitions`/замены отсутствуют,
  `unavailable_distinct=1`, `checkpoint_failures={"dead":7,"pending":0}`);
  недоступных complete-чтений 17. Последний complete и последнее чтение — HEALTHY
  **3/0/0**, 58 запасных (`last_scan_ok_or_slow=41`), `elapsed_s=1500`.
- **Разрывы полных измерений:** превышающих 180 с **нет**; наибольшие интервалы между
  complete — 260→300 с и 780→820,01 с (по 40 с), они не считаются разрывом и отсчёт не
  обнуляли. Покой после последней помехи — **609,997 с** (≥600). `completion_gaps` не
  зафиксированы.
- **Журнал:** `OBSERVED`, 113 записей, окно 1500 с; `outside_records=1` (одна запись вне
  declared-окна), `records_without_timestamp=0`; событий подготовки/сборок/смен поколения/
  ротаций — 0; `failure_timeline` пуст. `observe/result.json` `14e9d00f…`.

## READINESS = BLOCKED (RC=3, 664 с; 10:47:17–10:58:21 UTC)

- **Причина:** во время строгого окна участник снова стал недоступен; снимок `DEGRADED`
  2 живых / 1 мёртвый / 0 неизмеренных, watchdog `checks`, `XGW_WATCHDOG_INCOMPLETE`.
  `window_check`: `state=BLOCKED`, `missing_checks=[]`, `reload_pending_only=false`;
  `blocked_by=["XGW_GATEWAY_NOT_HEALTHY","XGW_MEMBERS_UNAVAILABLE","XGW_WATCHDOG_INCOMPLETE"]`.
  Ожидание не повторялось.
- **`health_window`:** `required_s=300`, `observed_s=300.097`, `measurement_span_s=298.178`,
  `longest_idle_s=298.178`, `stable=false`, `reason=XGW_GATEWAY_NOT_HEALTHY`,
  `completed=16`, `checkpoints=6`, `repeated=25`, `busy_reads=2`, `idle_resets=1`,
  `measurement_resets=0`, `unmeasured_reads=0`.
- **`snapshot`:** `state=DEGRADED`, `ready=false`, `reasons` — те же три, `members`
  2/1/0, 58 запасных (`last_scan_ok_or_slow=41`), `rotation`: `assembly_state=idle`,
  `watchdog_phase=checks`, `decision=null`, возраст мёртвого 1,6 с, допустимых запасных 41,
  путей 30; `snapshot_age_s=31,0`.
- **`member_followup`:** `OBSERVED`, `measurement="new"`, 3 чтения за 20 с;
  `checkpoint_failures={"dead":1}`; ближайший complete (20 с) — `DEGRADED` 2/1/0,
  watchdog `complete`, возраст мёртвого 25,5 с, `decision=no_plan`; восстановление в
  пределах followup не наступило.
- **Установленное дерево (проверено до блокировки окна):** `installed.state=BASELINE`,
  `expected=636`, `matched_baseline=636`, `matched_candidate=635`, `changed=1`
  (`status.py`, `code_only=true`), `missing=extra=drift=0`; `registered_units` 10/10;
  `systemd` 5/5 и `systemd_recheck` `STABLE` 5/5, `pending=0`; `release_bundle`
  `VALID`/`MATCH`/`1.0.9`; `desktop_entrypoints` и `session_desktop_entrypoint` — `MATCH`;
  `daemon_snapshot=current`; архивы R2/R3 подтверждены. `ready/result.json` `281450b7…`.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `34e87fb1…` / `89fec10b…` / `19e7aa9e…` / `f12693a8…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `bdf8997f…` / `67587a82…` / `66d898b6…` |
| `history.json` / `history.log` | `ce1ce81f…` / `e3b0c442…` (пуст) |
| `observe/result.json` / `observe.sha256` | `14e9d00f…` / `b47d4d76…` |
| `ready/result.json` / `ready.sha256` | `281450b7…` / `c28e2f8b…` |
| `DELTA-R2-R3.log` / `live-counts.json` / `sources.sha256` | `848dd8d5…` / `c76fe426…` / `3949d222…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 442/442,
`COMPLETION_GAP=PASS` (6 новых), `PRIOR_XML=PASS` 436/436, `DELTA_R2=PASS` 766/1,
`LIVE_COUNTS=OBSERVED` (3/58 против 5/243). `HISTORY=PASS`: 240-секундный разрыв
09:57:30–10:01:30 совпал с серией из пяти сборок/отказов `xray_restart_required` (DNS)
09:57:29–10:00:58 (плюс одна сборка в 09:52:14), без смены поколения и ротаций; связь по
времени есть, причинная — не доказана. `OBSERVATION=OBSERVED`: 75 complete, 600 с покоя
достигнуты (609,997 с), 3 коротких `DEGRADED` одного участника, восстановление без замен,
профиль/сборки не менялись, разрывов >180 с нет. `READINESS=BLOCKED` (`RC=3`, 664 с):
`blocked_by=[XGW_GATEWAY_NOT_HEALTHY, XGW_MEMBERS_UNAVAILABLE, XGW_WATCHDOG_INCOMPLETE]`,
`reload_pending_only=false`, `longest_idle_s=298,178` из 300, снимок `DEGRADED` 2/1/0,
`member_followup` за 20 с остался `DEGRADED` 2/1/0; установленное дерево, юниты, systemd,
комплект и ярлыки при этом совпали. `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`; установка R3
не начиналась и требует отдельного согласования владельца, нового строгого преддопуска,
проверенной копии и возможности возврата к R2.
