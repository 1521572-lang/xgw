# ThinkCentre · P1 · Преддопуск R2 после обмена участника с запасным (итог: BLOCKED)

**Итог: BLOCKED — привязка, дерево, входы и 383/383 контракта (11 новых случаев
`test_stable_roster_`, включая 4 параметра отказа) прошли, но пассивное наблюдение
`--wait-for-stable-roster` завершилось `RC=3` через 4930,01 с (21:23:03–22:45:15 UTC):
оно приняло **два** подтверждённых обмена «участник ↔ запасной» (`roster_resets=2`,
последний сброс на 4280,01 с), а затем очередная смена состава не прошла проверку обмена
один-к-одному и остановила наблюдение (`reason=XGW_MEMBERS_CHANGED`). Строгий преддопуск не
запускался (`READINESS=SKIPPED`, `transition_s=null`), поэтому `HOST_READY=BLOCKED`,
установка R2 запрещена (`install_possible=false`).**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=PASS` 383/383;
`PRIOR_XML=NOT_AVAILABLE`; `OBSERVATION=BLOCKED` (`RC=3`); `READINESS=SKIPPED`;
`HOST_READY=BLOCKED`; `OVERALL=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`;
`LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`; `install_possible=false`. Рабочая версия
`b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись; установка и откат не запускались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-r2-spare-swap-2026-12-28-3dbb8280` |
| SHA ТЗ / SHA-256 карточки | `68049e426378b3c7aeef33a6992b1790d51c6ff3` / `e6f57d89fc2df7fdf1ba1ce3bfd6648464312f4c9941559ba9568968b0ac6619` |
| Кандидат / родитель | `3dbb82805e4528d9b90c91a9c50a002ff25ec60e` / `d10394d78ca37abf018820b0c554399057fa9229` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-spare-swap-20261228`; `48fec2094eea0532ad77bdb50636e0511405f15687a89b6fa2fa1a7156a87f23` |
| `candidate.tar` / `parent.tar` | `28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e` / `6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт R1 (roster-replay) / его ТЗ | `f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb` / `6bab55823482f197ea49678788399532eed05b6b`; MD `04612bad…`, JSON `6421473b…` |
| Предыдущий преддопуск (R2-CONTINUOUS) / отчёт R12 | `1482222fdb7e8f9d8f278783775884e82c90fc9e`; `4d00baffc5e94696930fe5e2e09e3b487f567aeb` |
| TREE / identity | `identity.json` `97440c97…`; `tree.json` `5c9e8898…`; `files` `a9503015…` (2 файла: наблюдатель и его тесты); `names` 38 (`3ece6640…`); `target...candidate` = `0←79`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0; `archive_sha256` `2adffdd9…` |
| Входы (6) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `28d2708a…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `483d3cfd…`, `names` `3ece6640…`, `previous.json` `6421473b…`; `sources.sha256` `dc87a124…`; `prior.xml` не передан (JUnit `f5fa701d` локально не сохранился) |
| Время отчёта | `started_at_utc=2026-12-28T21:22:36Z`, `finished_at_utc=2026-12-28T22:46:23Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | passed / failed / skipped | JUnit / лог |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 21:22:36–21:22:54Z (18 с) | — | `A.log` `3ada878e…` |
| `TREE` | **PASS** | 2 файла: `docs/helpers/release_health_watch.py`, `tests/test_release_health_watch.py`; дельта поставки 710/710 нулевая; 38 имён; `0←79` | — | `tree.json` `5c9e8898…`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `3dbb8280…` | — | `heads` `e85dea4d…` |
| `INPUTS` | **PASS** | 6 входов; архивы 2 210 773 / 2 231 692 B; SHA сверены | — | `sources.sha256` `dc87a124…` |
| `CONTRACTS` | **PASS** | `RC=0`; 10,71 с | **383 / 0 / 0**; группы 126/92/38/18/53/34/22; 10 mobile; CLI-регрессия; 11 новых `test_stable_roster_` | JUnit `8b9b50b1…`; лог `9fe1788d…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | JUnit `f5fa701d` локально отсутствует; все 372 прежних имени присутствуют и прошли (383 = 372 + 11) | — |
| `OBSERVATION` | **BLOCKED** | `RC=3`; 21:23:03–22:45:15Z; стенд 4930,01 с (стена 4932 с) | `status=BLOCKED`, `reason=XGW_MEMBERS_CHANGED`, `start_fresh_check=false`; 494 выборки (123 complete + 330 checkpoint + 41 repeat); `roster_resets=2`, `last_roster_reset_s=4280,01`; `events={roster_changes:2, removed_while_dead:0}`; `checkpoint_failures={pending:0}`; журнал `SKIPPED` | `observe/result.json` `83b90aa9…` |
| `READINESS` | **SKIPPED** | — | не запускался: наблюдение `RC=3`; `ready/` и `transition.log` отсутствуют; `transition_s=null` | — |
| `HOST_READY` | **BLOCKED** | — | строгий преддопуск не проходил; `install_possible=false` | — |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | — | установка, sudo, приоритеты и systemd не запускались | — |
| `OVERALL` | **BLOCKED** | — | наблюдение BLOCKED, установка запрещена | — |

## Наблюдение (OBSERVATION, RC=3)

- **Интервал:** `21:23:03–22:45:15 UTC`; стенд `4930,01 с` (~82,2 мин); `profile_quiet_limit_s=5400`;
  `status=BLOCKED`; `reason=XGW_MEMBERS_CHANGED`; `start_fresh_check=false`.
- **Чтения:** 494 выборки = 123 `complete` + 330 `checkpoint` + 41 `repeat`;
  `checkpoint_failures={pending:0}`; `events={roster_changes:2, removed_while_dead:0}`);
  `roster_resets=2`; `last_roster_reset_s=4280,01`.
- **Завершённые снимки:** 123, все `HEALTHY`; решения `changed_config=67`,
  `state_not_eligible=56`. Снимков с отказами — **35** (`complete.healthy_with_issues=35`, из
  них 5 `unmeasured`); разных недоступных участников — **0**; пересечение со сменой профилей
  — **0**.
- **Блокеры чтений:** `checkpoint`: readings 330, assembly_not_idle 76, assembly_only 75,
  healthy_with_issues 79, unmeasured 4, without_issues 251; `complete`: readings 123,
  assembly_not_idle 30, assembly_only 30, changed_config 67, healthy_with_issues 35,
  unmeasured 5, without_issues 88; `repeat`: readings 41, healthy_with_issues 1, unmeasured 1,
  without_issues 40.
- **Активность профилей:** сборок 80; изменений 80 (только `spares`), различных серверов:
  `spares` 21, `members` 0; сбросов 13; текущий покой 0,0 с, максимальный **160,001 с**
  (требуется 300); выборок 493; недоступных чтений 0.
- **Последний снимок (`last`, 4930,01 с):** `checkpoint`, `state=HEALTHY`, 5 живых /
  0 мёртвых / 0 неизмеренных, `issues=[XGW_ASSEMBLY_IDLE_UNCONFIRMED]`,
  `rotation.assembly_state=building`, `watchdog_phase=checks`. **Последний завершённый
  (`last_complete`, 4920,01 с):** `complete`, HEALTHY, 5/0/0, `issues=[]`, rotation idle,
  `decision=changed_config`.
- **Журнал:** `status=SKIPPED` (не читался: наблюдение остановилось на смене состава).
- **Почему остановилось:** первые два обмена «участник ↔ запасной» прошли проверку
  `is_spare_swap` (новый участник был среди запасных на предыдущем чтении, выбывший ушёл в
  запасные) и сбросили отсчёт (`roster_resets=2`, последний — на 4280,01 с). Следующая смена
  состава на 4930,01 с уже не являлась подтверждённым обменом один-к-одному (новый участник
  не из ранее наблюдавшихся запасных, либо иная кардинальность/состав) — помощник
  остановил наблюдение кодом `XGW_MEMBERS_CHANGED`. Профили запасных при этом менялись
  80 раз у 21 сервера; непрерывный покой не превысил 160,001 с < 300 с.
- **Переход:** строгий преддопуск не начинался, `transition_s=null`, `transition.log`
  отсутствует; `member_followup` не требовался (преддопуск пропущен).

**11 новых случаев `test_stable_roster_` (все passed):**
`test_stable_roster_cli_uses_only_passive_observation`,
`test_stable_roster_discards_swap_after_daemon_restart`,
`test_stable_roster_excludes_swap_and_repeated_measurement`,
`test_stable_roster_handles_checkpoint_without_double_reset`,
`test_stable_roster_never_combines_intervals_across_two_swaps`,
`test_stable_roster_rejects_unconfirmed_swaps_and_other_faults[capture]`,
`…[cardinality]`, `…[missing_spare]`, `…[new_member]`,
`test_stable_roster_requires_opt_in_even_for_confirmed_swap`,
`test_stable_roster_waits_for_two_unmeasured_completions_then_full_window`.
Четыре параметра отказа (`capture`, `cardinality`, `missing_spare`, `new_member`) покрывают
отказы, подобные остановившему наблюдение.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` | `3ada878e…` / `c701ff55…` / `02d71658…` |
| `identity.json` / `tree.json` / `heads` / `files` / `names` | `97440c97…` / `5c9e8898…` / `e85dea4d…` / `a9503015…` / `3ece6640…` |
| `previous.json` / `health.json` / `input/sources.sha256` | `6421473b…` / `483d3cfd…` / `dc87a124…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `8b9b50b1…` / `9fe1788d…` / `17e90c28…` |
| `observe/result.json` / `observe/read.log` / `observe/rc.log` / `observe/observe.sha256` | `83b90aa9…` / `e3b0c442…` / `9b852402…` / `43876371…` |
| `ready/result.json` / `transition.log` | отсутствуют (не создавались) |

Входы (6 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов, `observe/*` (без временной ленты),
`contract-check.log` и `sources.sha256` сохранены локально; в публикацию не входят. В отчёте
нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и
отдельных замеров. Каталог `pin` сохраняется до завершения установки или отчёта о
блокировке; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (наблюдатель и его тесты; дельта поставки 710/710 нулевая; 38 имён;
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` 383/383 (11 новых случаев
`test_stable_roster_`, включая 4 параметра отказа; `PRIOR_XML=NOT_AVAILABLE`). Ожидание после
подтверждённого обмена работает: два обмена один-к-одному приняты и сбросили отсчёт
(`roster_resets=2`, последний на 4280,01 с). Но затем очередная смена состава не прошла
проверку обмена один-к-одному и остановила наблюдение (`OBSERVATION=BLOCKED`, `RC=3`,
4930,01 с, `XGW_MEMBERS_CHANGED`; 80 сборок, 80 изменений профилей запасных у 21 сервера,
максимум покоя 160,001 с). Строгий преддопуск не запускался (`READINESS=SKIPPED`,
`transition_s=null`), поэтому `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`,
`install_possible=false`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`. Установка R2 не запускалась;
рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменены. Для продолжения нужен
период без непарных смен состава и 300 с непрерывного покоя; только после `HOST_READY=PASS`
допускается однократная установка R2.
