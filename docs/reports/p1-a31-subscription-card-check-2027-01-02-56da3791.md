# ThinkCentre · P1 · Повторная проверка видимости двух подписок в Qt (итог: PASS)

**Итог: PASS (VM — PASS, GitHub Actions — PASS).** В `test_same_state_subscription_visibility`
восстановлено `assert visible_names == names` (строка 453), `F841` устранён; проверка
порядка двух видимых карточек (`main`, `backup`) и отсутствия скрытой подписки снова
работает. Все шесть сочетаний `[0|110 × live|stale|waiting]` прошли: `managed=2`,
`list_sources=2`, `popup_sources=2`, `hidden=1`, `all_groups=2`, `responding_groups=2`,
`selected_second=true`, `search_groups=1`; `catalog=[125,1]` при mobile=0 и `[15,1]` при
mobile=110; `replies=[15,1]` для `live` и `[15,0]` для `stale`/`waiting`.

VM: **QT_HINT=PASS** (`filters=3 toggle=1`), **FOCUS 217/217** (18 файлов, 402,31 с),
**REGRESSION 205/205** (23 файла, 327,73 с), **WEB_READS 46/46**, **WEB_REFRESH 13/13**,
**UNIT 7520** (7420 passed, 100 skipped, 0 failed/error; 8 групп), **SUMMARY ok=true**
(9/9), покрытие VM **89,17% строк** (45 912/51 486) и **83,66% ветвей** (14 849/17 750);
`LINT`/`LINT_DIFF` в VM — **BLOCKED** (`ruff` отсутствует). Задержка прошлого прогона не
повторилась: при лимите 15 минут на Qt-группу `test_gui_qt` завершился за **678,48 с
(11:18)** — больше прежних 8 минут, но меньше 15; зависания не было. GitHub Actions
(существующий run **53238490080**, `workflow_dispatch`, полный SHA `56da3791…`) —
**success**: Ruff 0.17.5 «All checks passed!» (**0** замечаний), оба Node-шага,
unit+coverage 7420+100 (463,09 с), покрытие **89,14%** строк (45 895/51 486) и **83,62%**
ветвей (14 842/17 750), артефакт `xgw-unit-results` (ID 18441273393, 423 767 Б,
10 файлов). Восемь критериев пройдены.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-subscription-card-check-2027-01-02-56da3791` |
| task_sha / task_sha256 | `75758ee3548961fe22bdd7368a5e9325ffd96845` / `3c7c913adcbb158057898859bca1b85e1fa3fee476c8812d9b1a3b93dec223e6` |
| candidate / candidate_sha | `56da379129dd8dde4d06e4d45dde92e804486a1e` / `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| parent / merge / orig / subscription | `657fc1d5…` / `07a47c3b…` / `6cd6d8fa…` / `58b32813…` |
| parent_ref / merge_ref / bundle_ref | `refs/heads/codex/a31-subscription-integration-fix-20270101` / `refs/heads/codex/a31-subscription-integration-20270101` / `refs/heads/codex/a31-subscription-card-check-20270102` |
| bundle_sha256 | `43d6633190082328654bf4b118eca6dc64d4aaf6906aa44f2218e69279a7bca5` |
| docs_head | `5e6e86a660a338ad88b72c5058b8e2eecdbced72` |
| previous_report | `f60d41c454435532a60a532f21d4f6708927a3e0`; MD `e33732fc…`, JSON `d13c74ed…` |
| previous_task / bundle | `7dd11de2…` (SHA-256 `4342e9c8…`) / SHA-256 `3e50b07c…` |
| subscription_report / task | `86f77594…`; MD `b8ad87b0…`, JSON `b16a8367…`; task `ee01469d…` |
| CI run | `53238490080`, `workflow_dispatch`, `codex/a31-subscription-card-check-20270102`, создан `02:53:39Z`, завершён `03:03:54Z`, **success**; артефакт `18441273393` |
| Время | `started_at_utc=2027-01-02T02:52:40Z`; VM `02:53:09–05:41:17Z` (10088 с = 2 ч 48 мин 08 с); гость `02:54:55–05:41:04Z`; `finished_at_utc=2027-01-02T05:51:01Z` |

## Семнадцать коммитов, отчёты и ТЗ (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| parent | `657fc1d52e8decbe7e95b926881d4511ddb39444` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| subscription | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| theme | `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
| isolation | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
| standalone | `518cf4ceb0066239d0c3421487f363e054651466` |
| accepted | `88c6569f6d673c1a05b81a88452dd84287fb481f` |
| ruff_base | `dff423ce5174162f87b7d5c1a11f3628862491a5` |
| ci_base | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| fix | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| reads | `071472cf0f94203e264b7ef0f201a4662603921c` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| first | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| sub_report | `86f77594067267fe4b05e19a71a322f342dd5904` |
| sub_task | `ee01469d65526eb323c9ddf1cf658098be683af1` |
| previous_task | `7dd11de258b62ffac2643f37719dcb6a391ef897` |

## A/B: привязка, источники, входы

- **PIN=PASS:** кандидат `56da3791…` от `657fc1d5…`, merge `07a47c3b…`, A31-родитель
  `6cd6d8fa…`, R6-ветка `58b32813…`, общая база `30bff0ad…`; задача `75758ee3…` с
  родителем `f60d41c4…`, `task^^`=`287fc868…`, `task^^^`=`7dd11de2…`; бандл `43d66331…`
  проверен; ссылки card-check/integration-fix/integration/R6/все предыдущие ветки/main/
  документации совпали. Изменён **1 путь** — `tests/test_subscription_pipeline.py`;
  190 путей R6-стороны не менялись.
- **SOURCES=PASS (366 строк, SHA-256 `d71a34a0…`):** сверены 1 файл кандидата и родителя,
  190 файлов R6-ветки, отчёты/ТЗ/бандлы previous-report/previous-task/subscription-report/
  subscription-task и документация.
- **INPUTS=PASS (5 входов):** `candidate.tar` `e063523b…`, `parent.tar` `7e44414b…`,
  `subscription.tar` `fcc937e6…`, `files` `c52e6480…`, `subscription-files` `58c0632e…`;
  `inputs.sha256` `e43d69d1…`, `sources.sha256` `d71a34a0…`; `ancestry.txt` — 16 строк,
  SHA-256 `88fb5206…`; порядок: parent, merge, orig, theme, isolation, standalone, accepted,
  ruff_base, ci_base, fix, reads, android, first, base, target, subscription.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## Исправление и шесть сочетаний видимости

- **Изменение:** в `tests/test_subscription_pipeline.py` после `visible_names = [...]`
  восстановлена строка `assert visible_names == names` (453). `F841` исчез; проверка
  снова сверяет порядок видимых карточек с `["main", "backup"]` и отсутствие скрытой
  подписки. Производственный код не менялся.
- **Шесть сочетаний** `test_same_state_subscription_visibility[{0|110}-{live|stale|waiting}]`
  — все PASS; свойства из JUnit:
| Вариант | catalog | replies | mobile | all/responding groups | hidden | selected_second |
| --- | --- | --- | --- | --- | --- | --- |
| `0-live` | [125, 1] | [15, 1] | 0 | 2/2 | 1 | True |
| `0-stale` | [125, 1] | [15, 0] | 0 | 2/2 | 1 | True |
| `0-waiting` | [125, 1] | [15, 0] | 0 | 2/2 | 1 | True |
| `110-live` | [15, 1] | [15, 1] | 110 | 2/2 | 1 | True |
| `110-stale` | [15, 1] | [15, 0] | 110 | 2/2 | 1 | True |
| `110-waiting` | [15, 1] | [15, 0] | 110 | 2/2 | 1 | True |

## Критерии совместной приёмки

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **SUBSCRIPTIONS** | **PASS** | FOCUS 217/217: test_subscription_pipeline 50; восстановлено `assert visible_names == names` (строка 453) — порядок карточек main, backup и отсутствие hidden проверены; 6 сочетаний test_same_state_subscription_visibility[0|110 × live|stale|waiting] прошли. Свойства JUnit: managed=2, list_sources=2, popup_sources=2, hidden=1, all_groups=2, responding_groups=2, selected_second=true, search_groups=1; catalog [125,1] или [15,1] в зависимости от mobile; replies [15,1] для live и [15,0] для stale/waiting. Второй источник обновляется, скрытая подписка не показывается, «Отвечают» отражает обе подписки |
| **MOBILE** | **PASS** | Выборка/исключение подписок, общие узлы, старый инвентарь, цепочки, отказ ручного выбора, сохранение исключений; в обоих окнах мобильная группа отделена; без согласия мобильные узлы не попадают в VPN, прежний выбор и отложенные маршруты отзываются; полное/частичное обновление и отказ восстановления запрещённых маршрутов — FOCUS daemon_main 4, panel 8, applier 4, gui_qt 8, dashboard 12; REGRESSION subscription_access 55, gui_pool_replies 4 |
| **SNAPSHOT** | **PASS** | Общий снимок событий, pin и бюджета в GET /api/state при параллельной записи WAL и DELETE; при ошибке чтения нет повторной выборки; GET не меняет публичный вход; демон перечитывает сканы после записи/очистки, кэширует выбор и сбрасывает после pin; атомарность события — FOCUS panel 8, daemon 3, appapi 2, cli 2; REGRESSION engine 2, store 3, gui_pool_replies 4 |
| **ROUTES** | **PASS** | Объединённое условие отзыва маршрутов сохраняет порядок проверок (все маршруты подписки, заблокированное имя, ключ, короткий префикс); отложенные dns.hosts и немедленный отзыв маршрута вместе; порядок dialer, отказ служебных адресов подписки, телефон без висячих балансировщиков, работа при резервном хосте — FOCUS applier 4, appapi 2, pipeline 50; REGRESSION diff 1, generator 9, tspu 2, release_archive_web 7 |
| **QT** | **PASS** | QT_HINT=PASS filters=3 toggle=1 (4 кнопки: «Отвечают», «Все», мобильная группа, переключатель); меню «Тема»/общий выбор, standalone и возврат — FOCUS gui_qt 8, vpn_ui_window 12, dashboard 12; полные Qt-группы: poll 12, gui_qt 67 (678,48 с = 11:18), pool_replies 53, map 1, sidebar 44, window 12, dashboard 136 (325,90 с); задержка прошлого прогона не повторилась: gui_qt уложился в 15 мин (прежний лимит 8 мин был меньше фактических 11:18), зависания нет |
| **FREEPOOL** | **PASS** | 22 случая запуска при UID 0 (test_freepool_cancel), SSTP освобождает поколение (backend 1), остановка сохраняет учёт (candidates 1); REGRESSION freepool_cancel/background/sources/candidates по 1; реальный systemd вне задания |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13; CI оба Node-шага success; дополнительных случаев в C нет |
| **CI** | **PASS** | Существующий run 53238490080 (workflow_dispatch, codex/a31-subscription-card-check-20270102, полный SHA 56da3791...) — success: все шаги success, Ruff 0.17.5 «All checks passed!» (0 замечаний; F841 устранён, прежние 66 — 0), оба Node-шага, unit+coverage 7520 (7420 passed/100 skipped, 463,09 с), покрытие 45 895/51 486 = 89,14% строк и 14 842/17 750 = 83,62% ветвей; артефакт xgw-unit-results (ID 18441273393, 423 767 Б, 10 файлов) |

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 366 источников, 5 входов, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| QT_HINT | PASS | 0 | `QT_HINT=PASS filters=3 toggle=1`; 4 кнопки (3 фильтра + переключатель) |
| FOCUS | PASS | 0 | **217 passed** в 18 файлах (402,31 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **205 passed** в 23 файлах (327,73 с), 0 failed/skipped |
| UNIT | PASS | 0 | **7520**: 7420 passed, 0 failed/error, 100 skipped; 8 групп |
| SUMMARY | PASS | 0 | `ok=true`; required 9/9; 0 failure/error |
| CI | **PASS** | 0 | run 53238490080 success; Ruff 0 замечаний |
| CONTRACT | **PASS** | 0 | 8/8 критериев |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **PASS** | 0 | все обязательные фазы и критерии |

**FOCUS (217 случаев, 18 файлов):**
| Файл | Случаев |
| --- | --- |
| `test_appapi` | 2 |
| `test_applier` | 4 |
| `test_cli_commands` | 2 |
| `test_daemon` | 3 |
| `test_daemon_main` | 4 |
| `test_dns_protection` | 3 |
| `test_freepool_backend` | 1 |
| `test_freepool_cancel` | 22 |
| `test_freepool_candidates` | 1 |
| `test_gui_qt` | 8 |
| `test_panel` | 8 |
| `test_release_archive_gui` | 80 |
| `test_release_health_watch` | 1 |
| `test_singbox_generations` | 1 |
| `test_subscription_pipeline` | 50 |
| `test_vpn_ui_dashboard` | 12 |
| `test_vpn_ui_window` | 12 |
| `test_xray_restart_sections` | 3 |

**REGRESSION (205 случаев, 23 файла):**
| Файл | Случаев |
| --- | --- |
| `test_subscription_access` | 55 |
| `test_gui_poll` | 12 |
| `test_release_ci_summary` | 6 |
| `test_gui_pool_replies` | 4 |
| `test_tspu` | 2 |
| `test_generator` | 9 |
| `test_diff` | 1 |
| `test_engine` | 2 |
| `test_store` | 3 |
| `test_freepool_cancel` | 1 |
| `test_freepool_background` | 1 |
| `test_freepool_sources` | 1 |
| `test_freepool_candidates` | 1 |
| `test_build_release` | 39 |
| `test_acceptance_gate` | 20 |
| `test_release_provenance` | 21 |
| `test_cores` | 2 |
| `test_zapret2_bundle` | 1 |
| `test_ops` | 3 |
| `test_convert` | 8 |
| `test_paths` | 4 |
| `test_cost` | 2 |
| `test_release_archive_web` | 7 |

**UNIT (8 групп, время каждой):** `unit` 7942,29 с (7195: 7095 passed, 100 skipped);
`test_gui_poll` 12,81 с (12); `test_gui_qt` **678,48 с = 11:18** (67);
`test_gui_pool_replies` 10,32 с (53); `test_vpn_ui_dashboard` 325,90 с (136);
`test_vpn_ui_map_visibility` 6,81 с (1); `test_vpn_ui_sidebar` 30,67 с (44);
`test_vpn_ui_window` 45,22 с (12). Итого 7520 (7420 passed, 100 skipped, 0 failed/error).
Покрытие VM: строки **45 912/51 486 = 89,17%** (цель 85%), ветви
**14 849/17 750 = 83,66%** (цель 80%). `SUMMARY`: required 9/9 passed (2/2, 3/3, 1/1,
4/4, 4/4, 1/1, 2/2, 1/1, 1/1), `ok=true`. Пропуски (100) — те же причины и модули, что
у родителя. Задержка прошлого прогона объяснена: `test_gui_qt` идёт 11:18, что больше
прежнего лимита 8 минут и меньше нынешних 15; последний тест при зависании не
потребовался — группа завершилась.

## GitHub Actions (раздел E)

- **Основной запуск:** существующий `53238490080` (`workflow_dispatch`, ветка
  `codex/a31-subscription-card-check-20270102`, SHA `56da3791…`), создан `02:53:39Z`,
  завершён `03:03:54Z`, **success**; job `Ubuntu 24.04 · Python 3.12` —
  `02:53:44–03:03:53Z`. URL:
  https://github.com/1521572-lang/xgw/actions/runs/53238490080
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ✅**
  («All checks passed!»), Check panel reads ✅, Check zapret2 panel refresh ✅,
  Run unit and GUI tests with coverage ✅, Upload JUnit and coverage ✅.
- **Ruff:** `ruff check src vpn_ui tests` — **0 ошибок**, 0 fixable. `F841`
  (`visible_names`) устранён; прежние 66 замечаний — 0; новых нет.
- **Unit/GUI/coverage в CI:** unit 7095 passed + 100 skipped (7195, 463,09 с); GUI
  `gui_poll` 12, `gui_pool_replies` 53, `gui_qt` 67, `dashboard` 136 (21,98 с),
  `map_visibility` 1, `sidebar` 44, `window` 12 — 325; всего **7420 passed, 100 skipped,
  0 failed/error (7520)**; `LINE_COVERAGE_COUNTS=45895/51486` (**89,14%**),
  `BRANCH_COVERAGE_COUNTS=14842/17750` (**83,62%**); оба выше порогов. Отличие от VM
  (45 912/51 486 и 14 849/17 750) — 17 строк и 7 ветвей из-за платформы runner.
- **Артефакт:** `xgw-unit-results`, ID `18441273393`, 423 767 Б, **10 файлов**; скачан и
  сверен (`junit.xml`: 7420 passed/100 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `2c17745136a1709b45bf62885175c1654bea397b30f7be3df8d6dfaa1958a69a` |
| `junit-test_gui_poll.xml` | `9faa7bcc5a2ad9898cf41ec867757240454511aa514ddd0e178f8eea59c6f447` |
| `junit-test_gui_pool_replies.xml` | `4911976de09f91b7cc466e52079d92d84f0c2cb0e49869e020db0c79bcd41710` |
| `junit-test_gui_qt.xml` | `05adfcbfec6dbf62702ce773bd36b4e29cfe31aaafa97ce25af2eba55a935d40` |
| `junit-test_vpn_ui_dashboard.xml` | `d4c06fa1728c40553debe6f0ac447c009d3696fa3fa18db8abbf0b54fa00b174` |
| `junit-test_vpn_ui_map_visibility.xml` | `d25ee214b4a24f93ed2a4f66b4d9e19da4766c8e9ca97b145e216a3f42d84685` |
| `junit-test_vpn_ui_sidebar.xml` | `7493bb3f79cafa90ebc7857da066366cdb7c0a2742b875a00adc93466625b2ef` |
| `junit-test_vpn_ui_window.xml` | `a49d2ddd4fecd7674ccce93a657c05a9def6849eb5f8b71978ee295216932467` |
| `junit-unit.xml` | `810ea9970ce3bb7de6aa1d173ea65fd1ff1e4f53290f35940596447f4962c0b0` |
| `junit.xml` | `0ac87ddad7477fc8a865858ca583667347486564ec2c4022a9f04119e23cbec1` |

**Локальное замечание о запусках:** при первой проверке в `02:53:13Z` список запусков
для SHA был пуст; существующий run `53238490080` создан в `02:53:39Z`. Перед
`workflow_dispatch` в `05:43:09Z` список не был перепроверен, поэтому создан дублирующий
run `53255695682` на тот же SHA; дубль отменён (`cancelled`, `05:50:32Z`) и не использовался. Основным
доказательством выбран существующий успешный `53238490080`. Это отклонение от «одного
запуска», не влияющее на результат; прежний артефакт родителя — `18440173013` (в `meaning` прошлого JSON была
опечатка `18420173013`), текущий — `18441273393`.

## Выходы и SHUTDOWN

- **23 выхода + `SHA256SUMS`** (23 строки, префикс `./`, SHA-256 `06bfee8a…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=10088`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `CRC_INNER_RC=0`,
  `CRC_END_UTC=05:41:04Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок кода и тестов не было; VM-лимит 14400 с, фактически
  10088 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе, что карточка
  допускает при чистом Ruff в Actions. CI-лог и артефакт сохранены приватно; сырые
  журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM (offscreen Qt, временные QSettings/SQLite, loopback,
`-nic none`) и запуск GitHub Actions; реальные службы, ядра, установленный шлюз, рабочий
стол, сеть, Tailscale, VPN и Android не затрагивались. `LIVE_SYSTEMD=NOT_RUN`,
`LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`; `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Установка R6 и слияние в main согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (366), `INPUTS=PASS` (5), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`QT_HINT=PASS` (filters=3, toggle=1), `FOCUS=PASS` 217/217, `REGRESSION=PASS` 205/205,
`UNIT=PASS` 7420/7520 (100 skip), `SUMMARY=PASS` (`ok=true`, required 9/9),
`CI=PASS` (run 53238490080: Ruff 0, все шаги success, артефакт загружен),
`CONTRACT=PASS` (8/8), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. `visible_names == names`
восстановлено, F841 устранён, шесть сочетаний видимости проходят; задержка прошлого
прогона объяснена 8-минутным лимитом при фактических 11:18 и снята лимитом 15 минут.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `e063523b712081a332fbdad53ac5ffaf3f2fa7b6860536292e195675ca71d583` |
| `parent.tar` | `7e44414b71638091b2fa8f861ac5aa899aafb49023c3642b9fcd728954e29c80` |
| `subscription.tar` | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | `c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38` |
| `subscription-files` | `58c0632e423846868c562c7c39ad743a561006c8a5a965bdd687afcb7319c7df` |

## Порядок строк SHA256SUMS (23 выхода, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `a43eaec9237a375690dc9f120f24e1a005e70f4520a366eba065f2bc8d36db92` |
| 2 | `./LINT.log` | `2290ad887e8eaf4df1dad3f9417cb1baa3c3f97557737c0f2290a56476882e95` |
| 3 | `./LINT_DIFF.log` | `2290ad887e8eaf4df1dad3f9417cb1baa3c3f97557737c0f2290a56476882e95` |
| 4 | `./QT_HINT.log` | `e8ec902df2ffe03936b1a6d4f276e7a090d03b612658d6c1eb9fddfd55e76e75` |
| 5 | `./REGRESSION.log` | `0d008869885b1041905bcb54d58497800a292f29864b64cdb6827f74ee0f2b92` |
| 6 | `./SUMMARY.log` | `818cd8b58927b0aef26a7cab26f8a6f8687b88a7c19f84d43fe21b0335da8d7c` |
| 7 | `./UNIT.log` | `84b59c2455cefb22d4b303d972825aefb582582ae70cba86f99e539f156078aa` |
| 8 | `./WEB_READS.log` | `5855380bb9897a95871b3f612e5b0eb05c6e30b3b346a9bff6227c70001405bc` |
| 9 | `./WEB_REFRESH.log` | `ab2d077ac73639c369a11521124b72a0033bd4ea12a82b81d5c43ee997b9b4ea` |
| 10 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 11 | `./focus.xml` | `ae1d1f326c68fb446429a739bafa5cd02ef457e7d8505a04fb58e439ad9b0ef4` |
| 12 | `./phases` | `6d534fb1ae8af147a56bd3e218aaa2795958583bb03cec5c8a836ece748b10e1` |
| 13 | `./regression.xml` | `2629ba9cd98a7cf2831deaf154d8e07456a119b9f83fa583ca63743f5bb04a6f` |
| 14 | `./unit/coverage.xml` | `4acb1bd9d75540a76b685ac61bc8e45e20143d0d5c19858dcb641e51bcc79eaf` |
| 15 | `./unit/junit-test_gui_poll.xml` | `d50288725bbbb082d914d3749d54ec0158f132c0583454f85c2e8e170928be90` |
| 16 | `./unit/junit-test_gui_pool_replies.xml` | `2af89577a5c321883d2916840a5e2abee79d50e35d50030f5265188c84471931` |
| 17 | `./unit/junit-test_gui_qt.xml` | `5f420dd52da9e25513b9ad1130a51edfef0e9de509dfdbed1c29d037b8c8ce27` |
| 18 | `./unit/junit-test_vpn_ui_dashboard.xml` | `4c2e569c91db4493045b1724f276cf4a2371e1aa365b4d079e2aaa50b3309df2` |
| 19 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `1417506217edcfa6f09f15fb36810ce8736b00f7eab227b065a6f3a2db46c126` |
| 20 | `./unit/junit-test_vpn_ui_sidebar.xml` | `dab0174a431321cfd7d79ba8a642de18965c091cea53e4192bccbc4cc6dc353f` |
| 21 | `./unit/junit-test_vpn_ui_window.xml` | `c08176aaa396a6c138ba167f1090efae4d8978bb9c75df19ed1c8698168813cc` |
| 22 | `./unit/junit-unit.xml` | `ecac8c96d0fa082ddff19ade0bf977c7c3597297a0f6b1470d315294f14648ae` |
| 23 | `./unit/junit.xml` | `033369a94d024a0bd7e19c6030c0b81d3dc9959597a8704e03bda0c7d8613d8a` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `06bfee8afb0c09d76f0d51c2e4a5e63db56e0dfa04d4671729499deeba54de61` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `d71a34a0f005199716ed9ea448c53eb4f531d45ae2078f76de6e106ccc795b1c` / `e43d69d1bb7cf14c0f3792b004553307a6f4fcd79735dd0564b3d45e5e2520cf` / `88fb52060976a4b57ac1581dbc22494befcc65f5a5ba3958f50a84c4aa87b766` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `db847b91601ffe0095b52b8d86ab94ac36e187322f974ebe84a18b2faf4e262f` / `d46c840ef49249a27bd47e62274e2d27e4a6a5c238c2f97c9d0cbee2536f0cf0` / `16e0b54456670fef904f117e06ed0f86e267aa15d907e13b27d65150a634933b` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` | `8b6803bb51e900ede848c13f96bfe853367a35f392e86a3df6526f3be3f3241f` / `0db0bfeea854d314eb3cb788fb18fd438651098215121a3db4f62f5a68fb4323` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт MD / JSON | `e33732fcc719f2815d956b06c3033cd73f385e2c54bf15bc9fe835887be5d282` / `d13c74edde32ab62d37b4140667be3f5f3336f3e00d8f702d8d792a0941b035a` |
| Отчёт подписок MD / JSON | `b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4` / `b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997` |

## changed_files (1 путь от родителя)

```
tests/test_subscription_pipeline.py
```

## subscription_files (190 путей от R6-ветки)

```
.github/workflows/unit.yml
README.md
REPO_DIGEST.md
VPN_IMPROVEMENT_PLAN.md
android/RELEASE-SIGNING.md
android/app/build.gradle.kts
android/app/src/main/assets/index.html
android/app/src/main/java/net/xgw/android/ConfigCheck.kt
android/app/src/main/java/net/xgw/android/MainActivity.kt
android/app/src/main/java/net/xgw/android/PanelPolicy.kt
android/app/src/main/java/net/xgw/android/PhoneXray.kt
android/app/src/main/java/net/xgw/android/VpnSession.kt
android/app/src/main/java/net/xgw/android/XgwVpn.kt
android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
android/gradle.properties
android/gradle/wrapper/gradle-wrapper.properties
docs/handoff/NEXT_STEP.md
docs/helpers/acceptance_test_gate.py
docs/plans/MECHANISMS-2026-12-31.md
docs/plans/ROADMAP.md
docs/plans/STATUS-INDEX.md
packaging/README.md
packaging/verify_release.py
src/xgw/actions.py
src/xgw/apply/applier.py
src/xgw/apply/singbox_generation.py
src/xgw/apply/singbox_process.py
src/xgw/cli.py
src/xgw/config.py
src/xgw/cores.py
src/xgw/cost.py
src/xgw/daemon.py
src/xgw/desync/cache.py
src/xgw/desync/client.py
src/xgw/desync/experiment.py
src/xgw/desync/flowseal.py
src/xgw/desync/monitor_recovery.py
src/xgw/desync/schema.py
src/xgw/desync/vpn_control.py
src/xgw/desync/worker.py
src/xgw/diag.py
src/xgw/engine.py
src/xgw/freepool/pool.py
src/xgw/freepool/probe.py
src/xgw/freepool/stats.py
src/xgw/freepool/store.py
src/xgw/freepool/traffic.py
src/xgw/generator/builder.py
src/xgw/generator/diff.py
src/xgw/generator/phone.py
src/xgw/generator/profiles.py
src/xgw/gui/app.py
src/xgw/gui/listing.py
src/xgw/gui/model.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/theme.py
src/xgw/gui/traffic.py
src/xgw/gui/window.py
src/xgw/gui/zapret2.py
src/xgw/install.py
src/xgw/logs.py
src/xgw/managed.py
src/xgw/net/lan.py
src/xgw/nfqws2.py
src/xgw/parsers/common.py
src/xgw/parsers/convert.py
src/xgw/parsers/sbjson.py
src/xgw/parsers/xray_json.py
src/xgw/paths.py
src/xgw/store.py
src/xgw/uninstall.py
src/xgw/watch/panel.py
src/xgw/watch/panel_status_runtime.py
src/xgw/watch/shadow.py
src/xgw/watch/standalone.py
src/xgw/watch/status.py
src/xgw/watch/status_page.py
src/xgw/watch/status_snapshot.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/xraycore/binary.py
src/xgw/xraycore/service.py
src/xgw/zapret2.py
tests/requirements-ci.txt
tests/run_unit_ci.sh
tests/stand/lan_client.py
tests/stand/test_machine.py
tests/stand/test_stand_parts.py
tests/stand/test_stand_tailscale.py
tests/test_acceptance_gate.py
tests/test_api_integration.py
tests/test_appapi.py
tests/test_applier.py
tests/test_apply_live.py
tests/test_cli_commands.py
tests/test_convert.py
tests/test_cores.py
tests/test_daemon.py
tests/test_daemon_main.py
tests/test_desync_cache.py
tests/test_desync_event_socket.py
tests/test_desync_flowseal.py
tests/test_desync_monitor_policy.py
tests/test_desync_vpn_control.py
tests/test_desync_worker.py
tests/test_diag.py
tests/test_diff.py
tests/test_dns_protection.py
tests/test_dualcore.py
tests/test_engine.py
tests/test_events.py
tests/test_fq_codel_guarded_rollback.py
tests/test_fragment.py
tests/test_freepool.py
tests/test_freepool_backend.py
tests/test_freepool_cancel.py
tests/test_freepool_candidates.py
tests/test_freepool_diary_window.py
tests/test_freepool_sources.py
tests/test_freepool_traffic.py
tests/test_generator.py
tests/test_gui_map_https.py
tests/test_gui_poll.py
tests/test_gui_qt.py
tests/test_install.py
tests/test_install_code_readiness.py
tests/test_leak_incident.py
tests/test_masking.py
tests/test_nfqws2.py
tests/test_noble_qt_image.py
tests/test_noble_stand_cleanup.py
tests/test_noble_xray_inventory.py
tests/test_notify_page.py
tests/test_ops.py
tests/test_panel.py
tests/test_panel_installed_trial.py
tests/test_parsers.py
tests/test_paths.py
tests/test_playback_seek_flow.py
tests/test_proton_code_backup.py
tests/test_proton_code_live.py
tests/test_release_archive_gui.py
tests/test_release_archive_window_readiness.py
tests/test_release_backup_window.py
tests/test_release_health_watch.py
tests/test_release_provenance.py
tests/test_release_stable_health.py
tests/test_release_status_rollback.py
tests/test_release_subscription_rollback.py
tests/test_release_window_archives.py
tests/test_rotation_journal.py
tests/test_rustdesk_session_evidence.py
tests/test_selective_admission.py
tests/test_selective_vpn_range.py
tests/test_shutdown_invocation_acceptance.py
tests/test_singbox_attestation.py
tests/test_singbox_generations.py
tests/test_singbox_live.py
tests/test_standalone_cdn_compare.py
tests/test_standalone_exit_evidence.py
tests/test_state_db_live_audit.py
tests/test_store.py
tests/test_subscription_pipeline.py
tests/test_t11_panel_login_check.py
tests/test_tailscale_t2.py
tests/test_thinkcentre_acceptance_plan.py
tests/test_usage.py
tests/test_verify_apk_update.py
tests/test_vpn_ui_dashboard.py
tests/test_vpn_ui_map_visibility.py
tests/test_vpn_ui_sidebar.py
tests/test_vpn_ui_window.py
tests/test_watchdog_progress_gate.py
tests/test_xray_outbound_layout.py
tests/test_xray_restart_sections.py
tests/test_xray_traffic_rpc.py
tests/test_xray_transition.py
tests/test_zapret2.py
tests/test_zapret2_panel.py
tests/test_zapret2_redirect.py
tests/test_zapret2_status_reader.py
vpn_ui/main_xgw.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/panels.py
vpn_ui/xgw/sidebar.py
vpn_ui/xgw/tools_window.py
vpn_ui/xgw/window.py
```
