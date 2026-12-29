# ThinkCentre · P1 · Преддопуск R3 на установленном R2 (итог: BLOCKED, HOST_READY=BLOCKED)

**Итог: BLOCKED — контракты, дельта, счётчики и наблюдение прошли, но отдельное строгое
окно преддопуска прервано недоступностью участника: `XGW_GATEWAY_NOT_HEALTHY` и
`XGW_MEMBERS_UNAVAILABLE`, состав в конце — 2 живых / 1 мёртвый / 0 неизмеренных.**
Окно набрало 240,083 с из требуемых 300 с; `WINDOW_CHECK=BLOCKED`,
`reload_pending_only=false`; повтор ожидания не выполнялся. Установленная проверка при этом
успела подтвердить: R2 636/636 файлов, 635/636 совпадений с R3, одна замена `status.py`,
10/10 юнитов, systemd 5/5 дважды, комплект 1.0.9 и ярлыки. `HOST_READY=BLOCKED`;
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-readiness-2026-12-29-58dd987f` |
| task_sha / task_sha256 | `23d0cb88cb9e8b7019a4bc05e7cca822e83dec0e` / `b7bfe0a9962b032c013f5cf6032ca78a8eb719bd469ccf8e973770b023657d76` |
| candidate / parent | `58dd987f128c10b22d4bed8d336724ab2349d412` / `b327a27104b40ab50faac62314daa622adbece75` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-readiness-20261229` / `7fc7b26290b62266e25d2ba3f8015a661d4c8c2a0a4237bf6bd0dfa830f11209` |
| candidate_tar / parent_tar | `5bb7f7cf034dc32af2ef46348b093254f2ce86a2eafa8e9f629ab57e295f7afe` / `2d566299582f35f29f48bc4dc1bafc9ca0050e9b8974e678aeb75ff49428ac56` |
| prior_report_sha / MD / JSON | `0f44e7c6309ffb70f2e41d6353583dce3488a8f9` / `9d73c86d7ceacb824a63e3318455726995c4ca63699ce4b6ab6c3c9280c46bbe` / `9d024567966514a72cadf6e6d7617f342e2f7909d75de70ec58e0d7e8e709e36` |
| Время | `started_at_utc=2026-12-29T08:02:30Z`, `finished_at_utc=2026-12-29T08:34:26Z` |

## Привязка, входы и контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки (`main`, `integration/proton-ui-20261211`) —
  `30bff0ad…`; кандидат `58dd987f…`; от цели `0←86`, от R2-основы `cf36f302…` — `0←26`.
  Кандидат меняет только две проверки и два файла тестов
  (`docs/helpers/release_archive_window_readiness.py`, `docs/helpers/release_backup_window.py`,
  `tests/test_release_backup_window.py`, `tests/test_release_window_archives.py`,
  `files` `16656033…`); поставка относительно R2 не изменилась (`delta` `b5961d74…`,
  только `src/xgw/watch/status.py`; 38 имён `3ece6640…`). Бандл, архивы, карточка и
  предыдущие отчёты сверены; отчёт стенда подтвердил возврат к R2; стенд не перезапускался.
- **INPUTS=PASS:** `baseline.tar.gz` = R2 `2adffdd9…` (2 231 692 B), `candidate.tar.gz` =
  R3 `9a4f7fac…` (2 231 833 B), `candidate.tar` `5bb7f7cf…`, `delta`, `names`;
  `sources.sha256` `ec73c1c3…`. `PRIOR_XML=NOT_AVAILABLE`: JUnit преддопуска R15
  (известный по прошлому отчёту хеш `63c742e7…`) не сохранён; сравнение с 413 прежними
  случаями не выполнялось, это отмечено явно.
- **CONTRACTS=PASS:** **428/428** за 7,01 с, без пропусков; группы: health_watch 142,
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 34, window_archives 33, backup_window 18. Подтверждены 15 новых случаев
  (11 случаев выбора пары R2/R3 и 4 случая привязки размера состава при копировании),
  регрессия CLI и сохранение требования пяти участников в старом режиме R2.
  `contracts.xml` `5ed4089e…`, журнал `dcf14130…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; единственное отличие R2→R3 —
  `src/xgw/watch/status.py`; `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** фактически **3 участника / 58 запасных**; в `nodes` того же
  снимка — **5 / 243**, `match=false`, состояние `HEALTHY`. Это ожидаемое устаревшее
  представление R2; публикуются только счётчики. `live-counts.json` `c76fe426…`.

## OBSERVATION = OBSERVED (RC=0)

Наблюдение 08:05:45–08:23:27 UTC (1062 с), журнал ротации включён. Итог: **35 complete,
52 checkpoint, 20 repeat; 0 событий смены состава, 0 обменов, 0 сбросов состава**;
`swap_attempts=[]`, `roster_resets=0`, `last_roster_reset_s=null`; профиль — 107 выборок,
8 сборок, 3 сброса окна покоя, максимальный/текущий покой **309,998 с** при требуемых 300;
недоступных чтений 0. Последний complete и последнее чтение: **HEALTHY, 3 живых / 0 мёртвых /
0 неизмеренных, 58 запасных**, `elapsed_s=1060`, `start_fresh_check=true`.
В журнале: 215 записей, 8 попыток сборки, 8 отказов подготовки поколения
(`xray_restart_required`, раздел `dns`), 3 отброшенных сборки, 0 смен поколения и
0 применённых ротаций; события связанных изменений профиля/рейтинга — 0. Промежуточные
checkpoint-чтения (52) частью имели `assembly_not_idle` (19), но последний complete чист.
`observe/result.json` `21035505…`.

## READINESS = BLOCKED (RC=3, 254 с)

Строгое окно открыто с нуля в ту же секунду после наблюдения (`transition_s=0`),
08:23:27–08:27:41 UTC. **Первый и единственный сбой:** во время окна один участник стал
недоступен, снимок перешёл в `DEGRADED`; окно прервано на **240,083 с** из 300.
Повтор ожидания не выполнялся.

- `window_check`: `state=BLOCKED`, `missing_checks=[]`, `reload_pending_only=false`.
- `blocked_by`: `["XGW_GATEWAY_NOT_HEALTHY", "XGW_MEMBERS_UNAVAILABLE"]`.
- `health_window`: `required_s=300`, `observed_s=240.083`, `measurement_span_s=243.381`,
  `longest_idle_s=240.083`, `stable=false`, `reason=XGW_GATEWAY_NOT_HEALTHY`,
  `completed=13`, `checkpoints=1`, `repeated=11`, `busy_reads=0`, `idle_resets=0`,
  `measurement_resets=0`, `unmeasured_reads=0`.
- Снимок на момент остановки: `state=DEGRADED`, `ready=false`, `reasons` те же два,
  **2 живых / 1 мёртвый / 0 неизмеренных**, 58 запасных; ротация `assembly_state=idle`,
  `watchdog_phase=complete`, `decision=no_plan`, возраст мёртвого 2,1 с, допустимых
  запасных 40, путей 29; `measured_health_required=true`, `snapshot_age_s=4,6`.
- `systemd`: checked 5, confirmed 5, `drop_ins=[]`, `fragment_mismatch=[]`,
  `reload_pending=[]`; `systemd_recheck`: `state=STABLE`, `changed_units=[]`,
  `pending_before=0`, `pending_after=0`, второе чтение 5/5.
- **Сравнение установленного дерева (пройдено до блокировки окна):**
  `installed.state=BASELINE`, `expected=636`, `matched_baseline=636`,
  `matched_candidate=635`, `changed=1` (`src/xgw/watch/status.py`, `code_only=true`),
  `missing=extra=drift=0`; `registered_units` 10/10, различий и отсутствующих нет;
  `release_bundle`: `source=VALID`, `target=MATCH`, `version=1.0.9`;
  `desktop_entrypoints` и `session_desktop_entrypoint` — `MATCH`; `daemon_snapshot=current`;
  архивы R2/R3 подтверждены (`ARCHIVE=PASS`). `ready/result.json` `2cdcbdba…`,
  `transition.log` `100ce398…`.

## Отличие подготовленной VM (из предыдущего отчёта)

Стенд не перезапускался; отличие зафиксировано по отчёту `p1-mobile-status-rollback`:
запечатанный Qt-образ не содержал `systemd-nspawn` и 16 пакетов стенда, поэтому в
одноразовом prep-сеансе они были установлены, и манифест окружения отличается от
запечатанного (`cac36309…`): 30 добавленных/18 строк с обновлёнными версиями, фактическое
окружение `b24d6f10…`; строгое `cmp` из того ТЗ не проходило и было отмечено как ожидаемое
отличие подготовленного стенда. В текущем задании VM не использовалась, рабочее окружение
не менялось.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `2d7395a7…` / `7d71c2f6…` / `67fef1b9…` / `3b6e5876…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `5ed4089e…` / `dcf14130…` / `de929343…` |
| `DELTA-R2-R3.log` / `live-counts.json` | `848dd8d5…` / `c76fe426…` |
| `observe/result.json` / `ready/result.json` | `21035505…` / `2cdcbdba…` |
| `observe/observe.sha256` / `ready/ready.sha256` | `852aec49…` / `86e770b2…` |
| `transition.log` / `sources.sha256` | `100ce398…` / `ec73c1c3…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 428/428 (15 новых, CLI и
старый режим R2 подтверждены), `PRIOR_XML=NOT_AVAILABLE`, `DELTA_R2=PASS` (766/1),
`LIVE_COUNTS=OBSERVED` (3/58 против 5/243 в `nodes`, `match=false`, `HEALTHY`),
`OBSERVATION=OBSERVED` (35 complete, 0 обменов/сбросов состава, покой 309,998 с, последний
снимок HEALTHY 3/0/0). `READINESS=BLOCKED` (`RC=3`, 254 с): `WINDOW_CHECK=BLOCKED`,
`blocked_by=[XGW_GATEWAY_NOT_HEALTHY, XGW_MEMBERS_UNAVAILABLE]`,
`reload_pending_only=false`, окно 240,083 с из 300, снимок DEGRADED 2 живых / 1 мёртвый;
установленное дерево, юниты, systemd, комплект и ярлыки при этом совпали. `HOST_READY=BLOCKED`,
`OVERALL=BLOCKED`; `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Рабочий шлюз только читался; установка R3 не начиналась и требует
отдельного согласования владельца, новой проверки непосредственно перед применением,
проверенной копии и возможности возврата к R2.
