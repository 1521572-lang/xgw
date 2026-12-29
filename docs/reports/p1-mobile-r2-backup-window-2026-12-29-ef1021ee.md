# ThinkCentre · P1 · Преддопуск R2 перед созданием свежей резервной копии (итог: PASS)

**Итог: PASS — все обязательные этапы пройдены, `HOST_READY=PASS`, установка разрешена
(`install_possible=true`).** Пассивное наблюдение `--wait-for-stable-roster` завершилось
`OBSERVED` (`RC=0`) за 370,02 с (03:32:57–03:39:10 UTC) без единой сборки, смены профиля,
обмена или смены состава: 14 завершённых снимков (все HEALTHY), 14 checkpoint, 10 repeat;
непрерывный покой **340,01 с**; журнал OBSERVED (46 записей, 0 событий). Строгий преддопуск
запущен в ту же секунду (`transition_s=0`) и завершился `RC=0` за 685 с: `CHECKS_PASSED`,
окно 321,147 с (наблюдённое 310,34 с, покой 310,34 с), снимок HEALTHY 5/0/0 idle, systemd
STABLE (5/5), дерево установки 636/636 = база (37 изменений, 599 совпадений с кандидатом),
10/10 units, бандл VALID/MATCH 1.0.9, ярлыки MATCH.**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=PASS` 413/413;
`PRIOR_XML=NOT_AVAILABLE`; `OBSERVATION=OBSERVED`; `READINESS=PASS`; `HOST_READY=PASS`;
`OVERALL=PASS`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`;
`HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`;
`DAY_SELECTIVE=NOT_RUN`; `install_possible=true`. Рабочая версия `b5cbbdeb`/v0.2.0 не
изменялась; установка — по отдельному ТЗ `p1-mobile-apply-r15-2026-12-29-ef1021ee`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-r2-backup-window-2026-12-29-ef1021ee` |
| SHA ТЗ / SHA-256 карточки | `6ae180d775bc12a781b2e054f657c325ceb8b1e4` / `2a73c71de49d3dd587aea21ab122743f43cd412eb81e8958c508083b51feeb55` |
| Кандидат / родитель | `ef1021ee30ed00043e88d4d327949dbb5a099212` / `49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-r2-backup-window-20261229`; `226598ff41487fdec96c5b9a48da22a4e98ef3dfc2560ca1043d0af6b3318e98` |
| `candidate.tar` / `parent.tar` | `efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc` / `c8a93fe4ff026d8cb9529278feef11588e2418884db76eeededf9ee9c5cf2037` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт R1 (R2-SWAP-EVIDENCE) / его ТЗ | `c589a367d7b559da82360bb25f6f6815fcb429a1` / `a9cf4bef95a227b491141f48887e0d06f330eacc`; MD `b69251b1…`, JSON `d0bbdca5…` |
| Отчёт R2 (apply-R14) / его ТЗ | `79551afd074db3d40d95dcfeafbc93bffbd75c40` / `92e6727f20aa39bd9627e78e54daf4c09457a0bb`; MD `6fb187f7…`, JSON `9442b2a5…` |
| TREE / identity | `identity.json` `5345730f…`; `tree.json` `03ecd35b…`; `files` `cb7cd2be…` (2 новых файла: `docs/helpers/release_backup_window.py`, `tests/test_release_backup_window.py`); `names` 38 (`3ece6640…`); `target...candidate` = `0←82`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0 |
| Входы (6) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `efc57684…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `9442b2a5…`, `names` `3ece6640…`, `previous.json` `d0bbdca5…`; `sources.sha256` `0ad0bfbe…`; `prior.xml` не передан |
| Время отчёта | `started_at_utc=2026-12-29T03:32:22Z`, `finished_at_utc=2026-12-29T03:51:16Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | Фактические данные |
| --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 03:32:22–03:32:57Z | `A.log` `905a607e…`; отчёты R1/R2, `health.json`, `previous.json`, бандл, `parent.tar`, цели сверены |
| `TREE` | **PASS** | 03:32:57Z | 2 новых файла: помощник проверки границ копирования и его тесты; дельта поставки 710/710; 38 имён; `candidate_only=82`; `tree.json` `03ecd35b…` |
| `TARGET_HEADS` | **MATCH** | — | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `ef1021ee…`; `heads` `466db97f…` |
| `INPUTS` | **PASS** | — | 6 входов; архивы 2 210 773 / 2 231 692 B; SHA сверены; `sources.sha256` `0ad0bfbe…` |
| `CONTRACTS` | **PASS** | `RC=0`; 10,14 с | **413/413**; группы 142/92/38/18/53/34/22/14; 10 mobile; CLI-регрессия; 14 новых `test_backup_window_`; JUnit `63c742e7…`; лог `abcfdd8d…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | JUnit `c589a367` локально отсутствует; все 399 прежних имён прошли в составе 413 |
| `OBSERVATION` | **OBSERVED** | `RC=0`; 03:32:57–03:39:10Z; стенд 370,02 с (стена 373 с) | 38 выборок = 14 complete + 14 checkpoint + 10 repeat; **0 сборок, 0 изменений, 0 событий, 0 обменов**; `roster_resets=0`; `start_fresh_check=true`; журнал OBSERVED (46 записей, 0 событий) |
| `READINESS` | **PASS** | `RC=0`; 03:39:10–03:50:35Z; 685 с | `CHECKS_PASSED`; `transition_s=0`; окно observed 310,34 с, span 321,147 с, покой 310,34 с; снимок HEALTHY 5/0/0 idle; `blocked_by=[]` |
| `HOST_READY` | **PASS** | — | `install_possible=true`; `transition.log` `100ce398…` |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | — | по этому ТЗ не выполнялись; установка — по отдельному ТЗ R15 |
| `OVERALL` | **PASS** | — | полный PASS, установка разрешена |

**14 новых случаев `test_backup_window_` (все passed):** 8 параметров отказа
`blocks_changed_or_unconfirmed_state` (`busy`, `dead`, `hidden_build`, `missing_count`,
`regression`, `replacement`, `stale`, `unmeasured`); `blocks_daemon_restart_during_read`;
`blocks_slot_change`; `keeps_original_user_settings[config.toml]`;
`keeps_original_user_settings[panel.json]`; `pins_current_generation_after_strict_readiness`;
`refuses_generation_change_during_copy`. Покрыты неизменность настроек, счётчика сборок,
состава, процесса и поколения во время копирования.

## Наблюдение (OBSERVATION, RC=0, OBSERVED)

- **Интервал:** `03:32:57–03:39:10 UTC`; стенд `370,02 с`; `profile_quiet_limit_s=5400`;
  `start_fresh_check=true`; `status=OBSERVED`; `reason=null`.
- **Чтения:** 38 выборок = 14 `complete` + 14 `checkpoint` + 10 `repeat`;
  `checkpoint_failures={pending:0}`; `events={}`; `roster_resets=0`;
  `last_roster_reset_s=null`; `swap_attempts=[]`.
- **Завершённые снимки:** 14, все `HEALTHY`; решения `state_not_eligible=14`. Снимков с
  отказами — 0; недоступных участников — 0; пересечений со сменой профилей — 0.
- **Блокеры чтений:** `checkpoint`: 14 readings, 14 without_issues; `complete`: 14 readings,
  14 without_issues; `repeat`: 10 readings, 10 without_issues.
- **Активность профилей:** сборок **0**; изменений **0**; различных серверов 0; сбросов 0;
  текущий и максимальный покой **340,01 с**; выборок 38.
- **Последний снимок (`last == last_complete`, 370,02 с):** complete, HEALTHY, 5 живых /
  0 мёртвых / 0 неизмеренных, `issues=[]`, rotation idle, `decision=state_not_eligible`.
- **Журнал:** `OBSERVED`; 1 запрос / 1 срез; 46 записей (все с метками, 0 внеоконных);
  окно 370 с; событий нет (`build_started=0`, `build_finished=0`, `build_discarded=0`,
  `rotation_committed=0`, `generation_changed=0`); применений нет; предложений по рейтингу 0.
- **Вывод наблюдения:** естественное окно покоя найдено быстро; никаких смен состава,
  профилей или сборок за 370 с не было; это наиболее спокойный из наблюдавшихся интервалов.

## Строгий преддопуск (READINESS, RC=0, CHECKS_PASSED)

- **Интервал:** старт `03:39:10` (совпадает с `observe/end`; **`transition_s=0`**), конец
  `03:50:35`; `685 с`; `READINESS RC=0`; `window_check.state=CHECKS_PASSED`,
  `reload_pending_only=false`, `missing_checks=[]`, `blocked_by=[]`.
- **Окно здоровья:** `observed_s=310,34`, `measurement_span_s=321,147`,
  `longest_idle_s=310,34` (требуется 300), `completed=16`, `checkpoints=19`, `repeated=21`,
  `busy_reads=2`, `idle_resets=1`, `unmeasured_reads=0`, `measurement_resets=0`,
  `stable=true`, `reason=null`.
- **Снимок:** `HEALTHY`, `ready=true`, 5/0/0, `reasons=[]`, `snapshot_age_s=3,8`, свежий,
  `measured_health_required=true`; rotation idle, `decision=state_not_eligible`.
- **Systemd:** 5/5 подтверждены, повторная проверка `STABLE` 5/5, `pending_before=0`,
  `pending_after=0`; `daemon_snapshot=current`.
- **Дерево и комплект:** `installed.state=BASELINE`, 636/636, 37 изменений, 599 совпадений
  с кандидатом, дрейф/пропуски/лишние 0; `registered_units` 10/10; `release_bundle`
  VALID/MATCH 1.0.9; ярлыки и сессионный entrypoint MATCH; `unit_directives={}`.
- **`member_followup`:** не требовался — преддопуск пройден с первой попытки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` | `905a607e…` / `78d4bd37…` / `ee5c0a92…` |
| `identity.json` / `tree.json` / `heads` / `files` / `names` | `5345730f…` / `03ecd35b…` / `466db97f…` / `cb7cd2be…` / `3ece6640…` |
| `previous.json` / `health.json` / `input/sources.sha256` | `d0bbdca5…` / `9442b2a5…` / `0ad0bfbe…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `63c742e7…` / `abcfdd8d…` / `f607c1db…` |
| `observe/result.json` / `observe/observe.sha256` | `33fd58f2…` / `b8c6a9f8…` |
| `ready/result.json` / `ready/ready.sha256` | `b53b2ee8…` / `2c43609f…` |
| `transition.log` | `100ce398…` |
| `candidate.tar` / `baseline.tar.gz` / `candidate.tar.gz` | `efc57684…` / `ae5c6b30…` / `2adffdd9…` |

Входы (6 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов, `observe/*`, `ready/*` (без
временной ленты), `transition.log` и `sources.sha256` сохранены локально; каталог `pin`
сохранён для установки R15. В публикацию входят только счётчики, обезличенные метки,
относительные времена и контрольные суммы.

## Вывод

`PIN=PASS`, `TREE=PASS` (2 новых файла помощника и тестов; дельта поставки 710/710; 38 имён;
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` **413/413** (14 новых
`test_backup_window_`, включая 8 параметров отказа; `PRIOR_XML=NOT_AVAILABLE`).
`OBSERVATION=OBSERVED` (`RC=0`, 370,02 с): 0 сборок, 0 изменений, 0 обменов, 0 событий,
HEALTHY 14/14, покой 340,01 с; `swap_attempts=[]`. `READINESS=PASS` (`RC=0`, 685 с,
`transition_s=0`): `CHECKS_PASSED`, окно span 321,147 с, покой 310,34 с, снимок HEALTHY
5/0/0 idle, systemd STABLE, дерево 636/636 база, 10/10 units, бандл VALID/MATCH, ярлыки
MATCH, `blocked_by=[]`. `HOST_READY=PASS`, `OVERALL=PASS`, `install_possible=true`.
Установка в этом ТЗ не выполнялась (`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`); сразу после
публикации отчёта выполняется `p1-mobile-apply-r15-2026-12-29-ef1021ee` с резервной копией
непосредственно после повторной строгой проверки.
