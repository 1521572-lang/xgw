# ThinkCentre · P1 · Преддопуск R2 сразу после наблюдения (итог: BLOCKED)

**Итог: BLOCKED — привязка, дерево, входы и 364/364 контрактов (включая сверку с прежним
JUnit 364/364) прошли, но непрерывный блок C остановился уже на естественном наблюдении:
через 670,02 с (18:52:31–19:03:43 UTC) зафиксирована смена состава
(`XGW_MEMBERS_CHANGED`, `roster_changes=1`), последний снимок — HEALTHY, 4 живых / 0 мёртвых
/ 1 неизмеренный с `XGW_MEMBERS_UNMEASURED`; `start_fresh_check=false`, `RC=3`. Строгий
преддопуск не запускался (`READINESS=SKIPPED`), перехода к нему не было (`transition_s=null`),
поэтому `HOST_READY=BLOCKED`, установка R2 запрещена (`install_possible=false`).**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=PASS` 364/364;
`PRIOR_XML=PASS` 364/364; `OBSERVATION=BLOCKED` (`RC=3`); `READINESS=SKIPPED`;
`HOST_READY=BLOCKED`; `OVERALL=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`;
`LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`; `install_possible=false`. Рабочая версия
`b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись; установка и откат не запускались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-r2-continuous-2026-12-28-188de37b` |
| SHA ТЗ / SHA-256 карточки | `e3aafffe976e4703a7043b603db140c766449fd4` / `cec165aa8740ae668661abb10ac5c982253bba5dcbbff8efa268e2eb55d8a28b` |
| Кандидат / родитель | `188de37b866c4835dc6ad536f616997a04e618aa` / `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-member-history-20261228`; `18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4` |
| `candidate.tar` / `parent.tar` | `5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09` / `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт R1 (member-history) / его ТЗ | `43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62` / `0ece08466b06e51a03a0023a275d29c17727918f`; MD `d83f8f0d…`, JSON `db46631e…`; JUnit `99d2b811…` |
| Предыдущий преддопуск (R2-WINDOW) / отчёт R11 | `b83006f86e3ab875247ba818c2c4c99d8a452a4c`; `bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1` |
| TREE / identity | `identity.json` `70d3abaa…`; `tree.json` `00f5228a…`; `files` `fd412640…` (4 файла наблюдателя/журнала); `names` 38 (`3ece6640…`); `target...candidate` = `0←76`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0 |
| Входы (7) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `5283479a…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `ced9f55e…`, `names` `3ece6640…`, `previous.json` `db46631e…`, `prior.xml` `99d2b811…`; `sources.sha256` `361449f7…` |
| Время отчёта | `started_at_utc=2026-12-28T18:52:00Z`, `finished_at_utc=2026-12-28T19:04:27Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | Фактические данные |
| --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 18:52:00–18:52:21Z (21 с) | `task^=5d61b736`, `task^^=7bfdb019`, `task^^^=81d68be4`, `prev^^^=0ece0846`, `prior^=bf5b28a4`; карточка, бандл, отчёты `43533f4a`/`5d61b736`/`0ece0846`, `previous.json`, `health.json`, `candidate.tar`, `parent.tar`, `heads` сверены; `tree.json` ok |
| `TREE` | **PASS** | `tree_rc=0` | 4 файла наблюдателя/журнала; дельта поставки 710/710 нулевая; 38 имён; `0←76` |
| `TARGET_HEADS` | **MATCH** | — | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `188de37b…` |
| `INPUTS` | **PASS** | — | 7 входов; архивы 2 210 773 / 2 231 692 B; `prior.xml` `99d2b811…` |
| `CONTRACTS` | **PASS** | `RC=0`; 9,49 с | **364/364 passed**, 0 failed/skipped; группы 107/92/38/18/53/34/22; 10 mobile; CLI-регрессия; JUnit `ed4acea7…`; лог `f2211b70…` |
| `PRIOR_XML` | **PASS** | — | прежний JUnit `43533f4a` (`99d2b811…`) сверен: 364/364, все имена и исходы совпали |
| `OBSERVATION` | **BLOCKED** | `RC=3`; 18:52:31–19:03:43Z; стенд 670,02 с (стена 672 с) | `status=BLOCKED`, `reason=XGW_MEMBERS_CHANGED`, `start_fresh_check=false`; 68 выборок (18 complete + 46 checkpoint + 4 repeat); `checkpoint_failures={pending:0}`; `events={roster_changes:1, removed_while_dead:0}`; `last=last_complete`: complete, HEALTHY, 4/0/1, `issues=[XGW_MEMBERS_UNMEASURED]`; журнал `SKIPPED` |
| `READINESS` | **SKIPPED** | — | не запускался: наблюдение завершилось `RC=3`/`start_fresh_check=false`; `ready/` отсутствует; `transition_s=null`, `transition.log` отсутствует |
| `HOST_READY` | **BLOCKED** | — | строгий преддопуск не проходил; `install_possible=false` |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | — | установка, sudo, приоритеты и systemd не запускались |
| `OVERALL` | **BLOCKED** | — | наблюдение BLOCKED, установка запрещена |

## Наблюдение (OBSERVATION, RC=3)

- **Интервал:** `18:52:31–19:03:43 UTC`; стенд `670,02 с`; `profile_quiet_limit_s=5400`;
  `status=BLOCKED`; `reason=XGW_MEMBERS_CHANGED`; `start_fresh_check=false`.
- **Чтения:** 68 выборок = 18 `complete` + 46 `checkpoint` + 4 `repeat`;
  `checkpoint_failures={pending:0}`; `events={roster_changes:1, removed_while_dead:0}`.
- **Завершённые снимки:** 18, все `HEALTHY`; решения: `changed_config` 5,
  `state_not_eligible` 13. Снимков с отказом — **5** (`complete.healthy_with_issues=5`, из них
  1 с `unmeasured`); разных недоступных участников — **0** (`unavailable_distinct=0`);
  пересечение со сменой профилей — **0** (`unavailable_with_profile_changes=0`).
- **Блокеры чтений:** `checkpoint`: readings 46, assembly_not_idle 7, assembly_only 7,
  healthy_with_issues 7, without_issues 39; `complete`: readings 18, assembly_not_idle 4,
  assembly_only 4, changed_config 5, healthy_with_issues 5, unmeasured 1, without_issues 13;
  `repeat`: readings 4, without_issues 4.
- **Активность профилей:** сборок **6**; изменений **5** (только `spares`), различных
  серверов: `spares` 1, `members` 0; сбросов 1; текущий покой **0,0 с**, максимальный
  **190,021 с** (требуется 300); выборок 67; `unavailable_complete_reads=0`.
- **Последний снимок (`last == last_complete`):** `complete`, `elapsed_s=670,02`, возраст
  9,3 с, измерение 16,41 с; `members` 4 живых / 0 мёртвых / 1 неизмеренный;
  `issues=[XGW_MEMBERS_UNMEASURED]`; `state=HEALTHY`; `rotation`: idle,
  `decision=changed_config`, `assembly_outcome=api`, `eligible_paths=49`, `eligible_spares=71`,
  `watchdog_phase=complete`, `last_rotation_age_s=11515,3`; запасные
  `last_scan_ok_or_slow=72`, всего 373.
- **Журнал:** `status=SKIPPED`, счётчики `null` — журнал не читался, так как наблюдение
  остановилось на смене состава до его запроса.
- **Переход:** строгий преддопуск не начинался, `transition_s=null`, `transition.log`
  отсутствует; `member_followup` не требовался (преддопуск пропущен).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` | `8a1181ff…` / `ab0c27a0…` / `54fd3f06…` |
| `identity.json` / `tree.json` / `heads` / `files` / `names` | `70d3abaa…` / `00f5228a…` / `69a93a58…` / `fd412640…` / `3ece6640…` |
| `previous.json` / `health.json` / `input/sources.sha256` | `db46631e…` / `ced9f55e…` / `361449f7…` |
| `prior.xml` / `baseline.tar.gz` / `candidate.tar.gz` | `99d2b811…` / `ae5c6b30…` / `2adffdd9…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `ed4acea7…` / `f2211b70…` / `a9842a7e…` |
| `observe/result.json` / `observe/read.log` / `observe/rc.log` / `observe/observe.sha256` | `d5da193c…` / `e3b0c442…` / `9b852402…` / `efe297bb…` |
| `ready/result.json` / `transition.log` | отсутствуют (не создавались) |

Входы (7 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов, `prior.xml`, оба архива, `observe/*`
(без временной ленты), `contract-check.log` и `sources.sha256` сохранены локально; в
публикацию не входят. В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей,
XML, логов, снимков и отдельных замеров. Каталог `pin` сохраняется до завершения установки
или отчёта о блокировке; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (4 файла наблюдателя/журнала; дельта поставки 710/710 нулевая;
38 имён; `TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` 364/364, `PRIOR_XML=PASS`
364/364. Непрерывный блок C остановился на наблюдении: `OBSERVATION=BLOCKED` (`RC=3`,
670,02 с, `XGW_MEMBERS_CHANGED`, `roster_changes=1`, `start_fresh_check=false`; 18
завершённых снимков, максимум покоя 190,021 с, 6 сборок, 5 изменений профилей запасных;
последний снимок HEALTHY 4/0/1 с `XGW_MEMBERS_UNMEASURED`). Строгий преддопуск не
запускался (`READINESS=SKIPPED`, `transition_s=null`), поэтому `HOST_READY=BLOCKED`,
`OVERALL=BLOCKED`, `install_possible=false`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`. Установка
R2 не запускалась; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменены.
Смена состава в наблюдении повторилась и без паузы между этапами; для продолжения нужно
устранить причину смены состава/неизмеренного участника и повторить непрерывный преддопуск.
