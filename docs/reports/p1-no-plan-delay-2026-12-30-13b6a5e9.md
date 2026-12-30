# ThinkCentre · P1 · Сопоставление no_plan с обычным сроком замены (итог: PASS)

**Итог: PASS.** Контракты **534/534** (498 прежних + 15 новых сравнений + 8 новых
планировщика при 13 прежних), `PRIOR_XML` 498/498, `SOURCE_DEFAULT=PASS
INTERVAL_S=900` (штатный `rotate_after_min=15` из R2). **Все 16 завершений `no_plan` из
сохранённой серии имеют возраст недоступности ниже 900 с** (полностью измеренный максимум
— **287,0 с**; `RECORDED_DELAY@900 = {"below": 16}`), поэтому при обычном сроке 900 с ни одно
из них не достигло порога замены: наличие другого пути в снимке само по себе не значит, что
планировщик уже мог предложить замену. Синтетика подтверждает включительную границу **900 с**
(`899,9` — нет, `900` — замена, `900,1` — замена), два эталона 287 с (при 240 с — замена,
при 300 с — нет), срочную замену при 6,9 с и отказ непригодного запасного (`FROZEN`).
Фактическая настройка шлюза неизвестна: **`actual_delay=UNKNOWN`**; сравнения с 240 и 300 с
модельные. Рабочий шлюз не опрашивался: `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-no-plan-delay-2026-12-30-13b6a5e9` |
| task_sha / task_sha256 | `9aa1557c4faca9337a63209169dfd4aeb85b7856` / `a9534232b2e62f00a3570f2d90093fcb5bc01bd38f07bdefb3dda53d73b57c07` |
| candidate / parent | `13b6a5e90b50823d39b3284970c9270735dec92f` / `f41ca174342a0e533ef09ec7cc06c4d6ee4fb2e9` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/no-plan-delay-20261230` / `7deccf2c2113871f5058be5dca313b5413a39189c43a1bc0bc516d1b2f27f3c5` |
| candidate_tar / parent_tar | `c79345815883c9e1b5e0610e1ddc7c645620883671e13fc821423b76832b0047` / `11d67191c108a38c54a8d12df7c328eb78311cb9f1b71174b0f66975c559a075` |
| prior_report_sha / MD / JSON | `719c5c170f9464e17b5e807c8c63b9261ae9a5c5` / `a71b964dfecffbb976554b3105af9cd49b6722720985d2182288033a083b394b` / `784bb25dfa0addb6de8649f03b07f279ec15a3ad718e72c519cb9978abda33a5` |
| Время | `started_at_utc=2026-12-30T02:42:30Z`, VM `02:44:11–02:47:42Z`, `finished_at_utc=2026-12-30T02:49:38Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `13b6a5e9…`; от цели
  `0←109`, от R2-основы `cf36f302…` — `0←49`. Кандидат меняет только
  `docs/helpers/release_health_watch.py`, `tests/test_release_health_watch.py`,
  `tests/test_rotation.py`; поставка R4 не менялась (`delta` — 7 файлов R2→R4, `names` —
  39); бандл, архивы, карточка и прежние отчёты (`719c5c17…`, `384df918…`) сверены.
- **INPUTS=PASS:** 5 входов — `candidate.tar` `c7934581…`, `delta` `eee1e64b…`, `names`
  `5c363e68…`, `observation.json` `58a09aa1…`, `prior.xml` `f264a47e…`;
  `sources.sha256` `10ad83d3…`. `ready/result.json` не использовался; оригиналы не
  изменялись.
- **CONTRACTS=PASS 534/534:** группы health_watch 200, stable_health 92,
  measured_health 38, systemd_recheck 18, archive_window_readiness 53, rotation_journal 43,
  window_archives 51, backup_window 18, **rotation 21**. **REFERENCE=PASS**: 15 новых
  случаев сравнения с эталонным интервалом (округление на границе, частичный возраст двух
  участников, нулевой/ошибочный интервал, исключение повторов, запасной на том же
  чтении); **ORIGINAL=18** прежних `no_plan_evidence` сохранены. **PLANNER=PASS**:
  13 прежних тестов планировщика + **8 новых**.
  **PRIOR_XML=PASS** 498/498; `SUBSCRIPTION_PICKER=PASS PREVIOUS=18/18`;
  `CLI_REGRESSION=PASS`. `contracts.xml` `b8e20111…`, `contracts.log` `25596a3d…`,
  `contract-check.log` `5cf00842…`.

## SOURCE_DEFAULT и сравнение сохранённой серии

- **SOURCE_DEFAULT=PASS:** `Config().filters.rotate_after_min * 60 = 900` с (значение по
  умолчанию 15 мин из исходников R2); проверена настоящая функция
  `xgw.apply.rotation.plan_rotation` из кандидата.
- **RECORDED (серия `58a09aa1…`, 16 завершений `no_plan`, 17 показаний, 1 завершение с
  двумя недоступными, резерв `different_path=16`, возраст полностью известен для всех 16,
  максимум 287,0 с):**

| Эталон | `below` | `boundary` | `reached` | `different_path` |
| --- | --- | --- | --- | --- |
| **900 с (умолчание R2)** | **16** | **0** | **0** | `below:16` |
| 300 с (модель) | 16 | 0 | 0 | `below:16` |
| 240 с (модель) | 14 | 0 | 2 | `below:14, reached:2` |

  При штатном интервале 900 с **все 16 завершений `no_plan` ниже порога**; ни одно не
  достигло `boundary`/`reached`. Это согласуется с максимальным возрастом 287,0 с:
  обычный планировщик при умолчании ещё не дошёл бы до порога замены. Возраст 6,9 с из
  отдельного контрольного чтения готовности R4 в серию не включён; длительность эпизода
  320,01 с включает промежуток до чтения после восстановления и для сравнения не
  используется (берётся возраст из завершений).
- **FIXTURE=PASS** (синтетическая серия с возрастами 239,9 / 240 / 240,1 / 287 / 300 /
  300,1 / 899,9 с; максимум 899,9): при 240 с — `below:10, boundary:1, reached:5`; при
  300 с — `below:13, boundary:1, reached:2`; при 900 с — `below:16`. Ровно пороговое
  значение отнесено к `boundary`; `different_path` совпадает с `completions`.
- `evidence.log` `ed611a7d…`, `sources.sha256` `10ad83d3…`, `rc.log` `247172c1…`
  (`B_RC=0 C_RC=0`), `B.log` `ff9a352c…`.

## Восемь синтетических исходов настоящего `plan_rotation`

Один участник, один запасной; `rotate_after_min` по умолчанию 15 (900 с), если не указано
иное; все 8 случаев прошли (`PLANNER=PASS BASE=13 NEW=8`):

| № | Возраст, с | Интервал | Срочно | Вердикт запаса | Результат `plan_rotation` |
| --- | --- | --- | --- | --- | --- |
| 1 | 287 | 900 с (умолч.) | нет | OK | замены нет (`below`) |
| 2 | 899,9 | 900 с (умолч.) | нет | OK | замены нет (`below`) |
| 3 | **900** | 900 с (умолч.) | нет | OK | **замена есть** (граница включительна) |
| 4 | 900,1 | 900 с (умолч.) | нет | SLOW | замена есть |
| 5 | 287 | 240 с (4 мин) | нет | OK | замена есть |
| 6 | 287 | 300 с (5 мин) | нет | OK | замены нет |
| 7 | 6,9 | 900 с (умолч.) | **да** | OK | замена есть (срочная) |
| 8 | 900 | 900 с (умолч.) | нет | **FROZEN** | замены нет (непригодный запасной) |

- **Интерпретация:** при обычной замене одного участника с известным началом
  недоступности и подходящим запасным штатный планировщик допускает замену начиная с
  **900 с** при значении по умолчанию; порог включительный (900 — да, 899,9 — нет).
  Снимки округлены до десятых. Строгое сравнение на синтетических метках времени
  остаётся включительным. Сравнения с 240 и 300 с исключительно модельные; вывод не
  переносится на фактическую настройку, срочную замену, удержание на проверке, резервный
  режим или полную потерю состава. Наличие другого пути в опубликованном снимке не
  гарантирует разрешение замены. Фактическая настройка шлюза неизвестна:
  `actual_delay=UNKNOWN`. Первая блокировка R4 сохраняется: строгое окно `BLOCKED`
  (40,033/300 с, `blocked_by` включает `XGW_GATEWAY_NOT_HEALTHY`,
  `XGW_MEMBERS_UNAVAILABLE`, `XGW_WATCHDOG_INCOMPLETE`, `reload_pending_only=false`),
  `followup=OBSERVED`, `measurement=same`; два окна не объединялись.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`
  (сеть только `lo`), входной носитель только для чтения, отдельный носитель результатов;
  Python 3.12.3, pytest 8.4.2; `B_RC=0`, `C_RC=0`, `GUEST_INNER_RC=0`. Демон не
  запускался, сетевых обращений и изменений таймеров не было.
- Гость штатно выключен: `QEMU_RC=0`, `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` —
  без ошибок; принятый образ не изменён.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 534/534,
`CLI_REGRESSION=PASS`, `NO_PLAN_EVIDENCE=PASS`, `REFERENCE=PASS` (15 новых, 18 прежних),
`PLANNER=PASS` (13 прежних + 8 новых), `PRIOR_XML=PASS` 498/498,
`SOURCE_DEFAULT=PASS` (900 с), `FIXTURE=PASS`, `RECORDED=PASS`, `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. По сохранённой серии все 16 завершений `no_plan` имели возраст ниже
900 с (максимум 287,0 с), поэтому при штатном интервале замены ни одно не достигло порога;
`different_path=16` относится к наличию пути, но не к разрешению замены.
`actual_delay=UNKNOWN`; `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`. Рабочий шлюз не опрашивался и не менялся; после публикации
работа остановлена.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `10ad83d38123d174437db0e4ee137b6500286025cdd2f509d78fc3d95e508455` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `b8e20111350af17607ce4f4d9cd582aa3aa7653a0ec9af154aa625b435535330` / `25596a3d1888a25cc303c6c0984e1bf40de4fb04a547ce4fdddcfeafc6a6fc7e` / `5cf00842f2f512e06ba984496b6560ddab9f0287a2983fc282f6e67893efa53c` |
| `evidence.log` / `rc.log` / `B.log` | `ed611a7da69e9be3c1f59cdd30bb014c34d44d5b2a4826415258a9c83a2e0486` / `247172c14d449c4c0450990b1ac794f02ca683d577250cf27b700d01538bc761` / `ff9a352cae6fedf697ee1cf51259379c6c7c3a89e7589a3e1993b91e02714046` |
| `A.log` / `vm-serial.log` | `41c924d0bfb4aef7a7cb6271214eb65da2f8a217a29f6e12b52ff53a4411e9b5` / `70f0e2b6c5477578a6a167aaa7a8b01db631c4271bcb702cd82741937e883927` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `cbe99a30be733ee6652a3bacd25846033bf7f30762702097f503668016c18e80` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
