# ThinkCentre · P1 · Состав пула при смене участника и первом измерении (итог: FAIL)

**Итог: FAIL — привязка, дерево и входы прошли, но обязательные контракты дали 371/372:
новый случай кандидата `test_roster_trace_ignores_checks_rewrites_and_order` детерминированно
падает на `assert result["checkpoints"] == result["repeated"] == 1` (`1 == 0`). Причина —
противоречивые данные самого теста: в третьем снимке (`t=20`) выставляется
`health_observed=500`, тогда как предыдущий промежуточный снимок (`t=10`, фаза `checks`) уже
имел `health_observed=510`; существующая защита монотонности наблюдения
(`XGW_HEALTH_TIME_REGRESSED`) останавливает серию после `t=10`, поэтому `checkpoints=1`,
`repeated=0`. Ошибка воспроизводима в любом окружении и относится к тестовому набору
кандидата, а не к окружению; обязательный этап `CONTRACTS` не пройден, поэтому по карточке
диагностика остановлена до D (`HISTORY`, `TRACE`, `TRACE_JOURNAL` пропущены).**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `CONTRACTS=FAIL` (371/372);
`PRIOR_XML=NOT_AVAILABLE`; `HISTORY=SKIPPED`; `TRACE=SKIPPED`; `TRACE_JOURNAL=SKIPPED`;
`OVERALL=FAIL`; `READINESS=SKIPPED`; `HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`install_possible=false`. Действия на шлюзе не выполнялись; рабочая версия `b5cbbdeb`/v0.2.0 не
изменялась; задания `e3aafffe` и `8bcfd960` не повторялись.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-roster-trace-2026-12-28-1eef06d9` |
| SHA ТЗ / SHA-256 карточки | `a29bf105cbdc93d232a1e8e13069614ff8bcc682` / `697fa4eb82929f7dbb7f480589320df8e2f060aa85c785f4a688f559d0f9de5a` |
| Кандидат / родитель | `1eef06d996e81bc9bca5e29d824e6cdf1c6f3945` / `188de37b866c4835dc6ad536f616997a04e618aa` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-roster-trace-20261228`; `4a529d9fe0e9a2abeaf5a1bc55771fbc97679a2e49d17754442d1b045da45c56` |
| `candidate.tar` / `parent.tar` | `6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5` / `5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09` |
| Отчёт R1 (apply-R12) / его ТЗ | `4d00baffc5e94696930fe5e2e09e3b487f567aeb` / `8bcfd96094c651d45c96c070184ab0d9d4c19ffd`; MD `6bff3302…`, JSON `f9745063…` |
| Отчёт преддопуска (R2-CONTINUOUS) / его ТЗ | `1482222fdb7e8f9d8f278783775884e82c90fc9e` / `e3aafffe976e4703a7043b603db140c766449fd4`; MD `aa2fa1d1…`, JSON `483d3cfd…` |
| TREE / identity | `identity.json` `dc09fbe3…`; `tree.json` `b860ce09…`; `files` `a9503015…` (2 файла: `docs/helpers/release_health_watch.py`, `tests/test_release_health_watch.py`); `names` 38 (`3ece6640…`); `target...candidate` = `0←77`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0 |
| Входы (6) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `6732a09a…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `483d3cfd…`, `names` `3ece6640…`, `previous.json` `f9745063…`; `sources.sha256` `0e04158a…`; `prior.xml` не передан (JUnit `1482222f` локально не сохранился) |
| Время отчёта | `started_at_utc=2026-12-28T19:22:40Z`, `finished_at_utc=2026-12-28T19:32:47Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | passed / failed / skipped | JUnit / лог |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 19:22:40–19:22:54Z (14 с) | — | `A.log` `96c7a6e0…` |
| `TREE` | **PASS** | 2 файла: наблюдатель и его тесты; дельта поставки 710/710 нулевая; 38 имён; `0←77`; `accepted_history` `0←1` | — | `tree.json` `b860ce09…`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `1eef06d9…` | — | `heads` `a2691411…` |
| `INPUTS` | **PASS** | 6 входов; архивы 2 210 773 / 2 231 692 B; SHA сверены | — | `sources.sha256` `0e04158a…` |
| `CONTRACTS` | **FAIL** | `RC=1`; 9,02 с | **371 / 1 / 0** из 372 | JUnit `44264715…`; лог `a766f57e…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | прежний JUnit `1482222f` локально отсутствует; 8 новых случаев проверены по именам (7 passed, 1 failed) | — |
| `HISTORY` | **SKIPPED** | — | не запускался: C требует 372/372; по карточке при ошибке B сохранить первое свидетельство и перейти к D | — |
| `TRACE` | **SKIPPED** | — | не запускался по той же причине; новое 20-минутное наблюдение не начиналось | — |
| `TRACE_JOURNAL` | **SKIPPED** | — | не запускался | — |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | — | преддопуск, установка, `sudo` и откат не запускались; `install_possible=false` | — |
| `OVERALL` | **FAIL** | — | обязательные контракты не пройдены из-за противоречивого теста кандидата | — |

## Новые случаи `test_roster_trace_` (8) — результаты

| # | Случай | Итог |
| --- | --- | --- |
| 1 | `test_roster_trace_spare_replaces_live_member_before_first_measurement` | passed |
| 2 | `test_roster_trace_separates_retained_unmeasured_from_missing_value` | passed |
| 3 | `test_roster_trace_keeps_successive_changes_separate` | passed |
| 4 | `test_roster_trace_ignores_checks_rewrites_and_order` | **FAILED** (`test_release_health_watch.py:160`) |
| 5 | `test_roster_trace_discards_changes_after_interrupted_observation` | passed |
| 6 | `test_roster_trace_never_changes_the_recovery_gate` | passed |
| 7 | `test_roster_trace_journal_uses_same_origin_and_checks_identity[stable]` | passed |
| 8 | `test_roster_trace_journal_uses_same_origin_and_checks_identity[restarted]` | passed |

Группы контрактов: `test_release_health_watch` 115 (107 прежних + 8 новых), `test_release_stable_health`
92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53,
`test_rotation_journal` 34, `test_release_window_archives` 22; 10 mobile; CLI-регрессия
пройдена. Прежние 364 случая `1482222f` по локальному JUnit не сверялись (файл недоступен),
но все 364 имени присутствуют и прошли в новом прогоне (372 = 364 + 8).

## Первая ошибка и разбор

- **Первое свидетельство:** `tests/test_release_health_watch.py::test_roster_trace_ignores_checks_rewrites_and_order`,
  строка 160: `assert result["checkpoints"] == result["repeated"] == 1` → `assert 1 == 0`.
  Фактически: `checkpoints=1`, `repeated=0`; `roster_transitions=[]`; наблюдение остановилось
  после второго снимка.
- **Данные теста:** четыре снимка `t=0,10,20,30` из `_profile_snapshot`; у второго (`t=10`)
  фаза `checks` и `health_observed=510`; у третьего (`t=20`) принудительно задано
  `health_observed=500`; у второго и третьего подменены метки участников, у последнего перевёрнут
  порядок участников.
- **Почему падает:** при чтении `t=10` (checkpoint) обновляется `last_seen=510`; при чтении
  `t=20` проверка монотонности `observed < last_seen` (500 < 510) возвращает
  `XGW_HEALTH_TIME_REGRESSED`, серия завершается. `t=20` не классифицируется как `repeat`
  (для этого нужно `last_complete == observed`, но до классификации не доходит), поэтому
  `repeated=0`, а `checkpoint` остаётся один. Тест ожидает, что «перезапись» `health_observed`
  будет проигнорирована как повтор, не учитывая уже прочитанный checkpoint с `510`.
- **Характер ошибки:** детерминированное противоречие в тестовых данных кандидата (не
  окружение, не случайность, не сеть/время); исправление требует либо иного значения
  `health_observed`/порядка строк в тесте, либо явного правила для перезаписи после
  checkpoint. Повтор проверки ради PASS не выполнялся.
- **Следствие для C:** карточка требует для C 372/372 и при ошибке B сохранить первое
  свидетельство и перейти к D; поэтому журнальный интервал `18:52:31–19:03:44 UTC` и новое
  20-минутное наблюдение `--profile-trace` не запускались. Диагностические выводы о смене
  состава в этом задании не формировались; они остаются на уровне предыдущих отчётов
  (`1482222f` — смена состава в наблюдении; `43533f4a` — источник не установлен).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `identity.json` / `tree.json` | `96c7a6e0…` / `2d169d83…` / `dc09fbe3…` / `b860ce09…` |
| `heads` / `files` / `names` / `previous.json` / `health.json` | `a2691411…` / `a9503015…` / `3ece6640…` / `f9745063…` / `483d3cfd…` |
| `input/sources.sha256` / `candidate.tar` / архивы | `0e04158a…` / `6732a09a…` / `ae5c6b30…`, `2adffdd9…` |
| `contracts.xml` / `contracts.log` | `44264715…` / `a766f57e…` |
| `history/*` / `trace/*` | отсутствуют (не создавались) |

Входы (6 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов и `sources.sha256` сохранены локально;
в публикацию не входят. В отчёте нет адресов, имён, идентификаторов путей, настроек,
ключей, XML, логов, снимков и отдельных замеров. Каталог `pin` удаляется после публикации;
код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (наблюдатель и его тесты; дельта поставки 710/710 нулевая; 38 имён;
`TARGET_HEADS=MATCH`), `INPUTS=PASS`. `CONTRACTS=FAIL`: 371/372, единственный отказ —
`test_roster_trace_ignores_checks_rewrites_and_order` (`checkpoints=1`, `repeated=0` вместо
`1/1`) из-за противоречивого `health_observed` в тесте после checkpoint с `510`; защита
монотонности останавливает серию (`XGW_HEALTH_TIME_REGRESSED`). Ошибка детерминированная и
относится к тестовому набору кандидата. Поэтому `PRIOR_XML=NOT_AVAILABLE`, `HISTORY=SKIPPED`,
`TRACE=SKIPPED`, `TRACE_JOURNAL=SKIPPED`, `OVERALL=FAIL`, `READINESS=SKIPPED`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `install_possible=false`.
Установка R2 не выполнялась; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не
изменены. Для продолжения нужен исправленный кандидат (согласованные данные нового теста) и
повторная проверка; после зелёных 372/372 можно выполнять два интервала и диагностику
состава.
