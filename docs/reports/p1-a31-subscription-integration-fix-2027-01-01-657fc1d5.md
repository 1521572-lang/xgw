# ThinkCentre · P1 · Повторная приёмка A31 и подписок R6 после исправлений Ruff (итог: FAIL)

**Итог: FAIL (VM — частично, GitHub Actions — FAIL).** Прежние 66 замечаний Ruff
устранены (остаток 0), но в CI осталось **1 новое замечание `F841`**:
`tests/test_subscription_pipeline.py:450:9` — `visible_names` присвоена, но не используется.
При исправлении `E501` прежний `assert [parts["name"].text() ...] == names` был заменён
на `visible_names = [...]`, а само утверждение потеряно; таким образом проверка видимых
карточек ослаблена, и именно она даёт `F841`. GitHub Actions run **53234800808**
(`workflow_dispatch`, полный SHA `657fc1d5…`) — **failure** только на шаге Ruff;
остальные шаги успешны: unit+Qt **7520** (7420 passed/100 skipped), оба Node-шага,
покрытие **89,14% строк** (45 895/51 486) и **83,62% ветвей** (14 842/17 750),
артефакт `xgw-unit-results` (ID 18440173013, 420 727 Б, 10 файлов).

В VM: **QT_HINT=PASS filters=3 toggle=1**, **FOCUS 217/217** (ожидалось 158;
`release_archive_gui` параметризован 80 случаями вместо 20, +60; список модулей D даёт
157; все 217 прошли), **REGRESSION 205/205**, WEB 46/13, unit-набор **7095 passed/100
skipped**, 6 из 7 Qt-групп **258 passed**. Но **UNIT=BLOCKED (RC=124):** полный
`test_gui_qt` не уложился в 8-минутный `XGW_CI_QT_TIMEOUT` этого VM; `coverage.xml`,
`junit.xml` и `junit-test_gui_qt.xml` не созданы, **SUMMARY=BLOCKED**. В CI те же
67 случаев `gui_qt` прошли за 15,66 с. Подтверждённый дефект CI имеет приоритет →
**OVERALL=FAIL**; незавершённые VM-фазы отмечены отдельно.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-subscription-integration-fix-2027-01-01-657fc1d5` |
| task_sha / task_sha256 | `7dd11de258b62ffac2643f37719dcb6a391ef897` / `4342e9c88b50be4e7f8eab207d494538aec35b2c9064c7bbe1e024fd80ace48b` |
| candidate / candidate_sha | `657fc1d52e8decbe7e95b926881d4511ddb39444` / `657fc1d52e8decbe7e95b926881d4511ddb39444` |
| parent / orig / subscription | `07a47c3b…` / `6cd6d8fa…` / `58b32813…` |
| merge_ref / bundle_ref | `refs/heads/codex/a31-subscription-integration-20270101` / `refs/heads/codex/a31-subscription-integration-fix-20270101` |
| bundle_sha256 | `3e50b07cc38bca5da6788815f5d68719e1198b2acb4143bb22693ded2ce7a3fe` |
| docs_head | `287fc86884784b227b63dbee5145ed1e4e665d3b` |
| previous_report | `12e9fe32d68be0b79e1f7a514becdeea83979595`; MD `7aff9074…`, JSON `cab5d916…` |
| previous_task / bundle | `5900bc05…` (SHA-256 `61956023…`) / SHA-256 `09a859a9…` |
| subscription_report / task | `86f77594…`; MD `b8ad87b0…`, JSON `b16a8367…`; task `ee01469d…` |
| CI run | `53234800808`, `workflow_dispatch`, `codex/a31-subscription-integration-fix-20270101`, создан `02:18:00Z`, завершён `02:25:56Z`, **failure** (Ruff) |
| Время | `started_at_utc=2027-01-01T23:23:40Z`; VM `23:24:00Z–02:10:32Z` (9992 с = 2 ч 46 мин 32 с); гость `23:25:48Z–02:10:15Z`; CI `02:18:00–02:25:56Z`; `finished_at_utc=2027-01-02T02:29:53Z` |

## Шестнадцать коммитов, отчёты и ТЗ (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `657fc1d52e8decbe7e95b926881d4511ddb39444` |
| parent | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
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
| previous_task | `5900bc05315ace97ea6dd0f574644c19e38aae54` |

## A/B: привязка, источники, входы

- **PIN=PASS:** кандидат `657fc1d5…` от `07a47c3b…`, первый родитель `6cd6d8fa…`,
  ветка подписок `58b32813…`, общая база `30bff0ad…`; задача `7dd11de2…` с родителем
  `12e9fe32…`, `task^^`=`429da883…`, `task^^^`=`5900bc05…`; бандл `3e50b07c…`
  проверен; ссылки integration-fix/integration/R6/все предыдущие ветки/main/документации
  совпали. Изменены **17 путей** от родителя и **190** от R6-ветки; 7 конфликтов
  разрешены ранее, текущий кандидат — исправления Ruff.
- **SOURCES=PASS (382 строки, SHA-256 `19be2430…`):** сверены 17 файлов кандидата и
  родителя, 190 файлов R6-ветки, отчёты/ТЗ/бандлы обоих родителей (previous-report,
  previous-task, subscription-report, subscription-task) и документация.
- **INPUTS=PASS (5 входов):** `candidate.tar` `7e44414b…`, `parent.tar` `8e36a5a3…`,
  `subscription.tar` `fcc937e6…`, `files` `a04257bd…`, `subscription-files` `58c0632e…`;
  `inputs.sha256` `134f0690…`, `sources.sha256` `19be2430…`; `ancestry.txt` — 15 строк,
  SHA-256 `f9af5343…`; порядок: parent, orig, theme, isolation, standalone, accepted,
  ruff_base, ci_base, fix, reads, android, first, base, target, subscription.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## Исправления и новый дефект

- **Исправлено 66 из 66** прежних замечаний: `SIM114` в `builder.py` — условия отзыва
  маршрутов объединены в одно с сохранением порядка (все маршруты подписки → имя →
  ключ → короткий префикс); `F402` в `pages.py` — loop-переменная `tip` переименована в
  `hint`, а функция `tip(button, hint)` применена к кнопкам фильтров; в 15 тестовых файлах
  исправлены импорты, переносы, кортежи, regex `dns.protection`, `zip(..., strict=True)`.
- **Новое `F841`:** `tests/test_subscription_pipeline.py:450:9`. В E501-правке
  `test_same_state_subscription_visibility` строка
  `assert [parts["name"].text() for frame, parts in manage.cards if not frame.isHidden()] == names`
  превращена в `visible_names = [...]`; утверждение не восстановлено, переменная нигде
  не используется. Это одновременно замечание Ruff и ослабление проверки видимых
  карточек: тест проходит, но больше не сверяет `visible_names` с `names`.
  Исправление: вернуть `assert visible_names == names` (с переносом строки).

## Критерии совместной приёмки

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **SUBSCRIPTIONS** | **PASS** | FOCUS test_subscription_pipeline 50/50 (два источника, переключение второй подписки, скрытие/возврат, обновление порциями, отсутствие отдельной ссылки) и те же 50 в UNIT; в текущей версии теста при исправлении E501 удалена проверка visible_names == names (см. CI), но остальные утверждения прошли; CI unit+Qt: 7520/7520 без ошибок |
| **MOBILE** | **PASS** | Выборка/исключение подписок, общие узлы, старый инвентарь, цепочки, отказ ручного выбора, сохранение исключений; в обоих окнах мобильная группа отделена; без согласия мобильные узлы не попадают в VPN, прежний выбор и отложенные маршруты отзываются; полное/частичное обновление и отказ восстановления запрещённых маршрутов — FOCUS daemon_main 4, panel 8, applier 4, gui_qt 8, dashboard 12; REGRESSION subscription_access 55, gui_pool_replies 4 |
| **SNAPSHOT** | **PASS** | Общий снимок событий, pin и бюджета в GET /api/state при параллельной записи WAL и DELETE; при ошибке чтения нет повторной выборки; GET не меняет публичный вход; демон перечитывает сканы после записи/очистки, кэширует выбор и сбрасывает после pin; атомарность события — FOCUS panel 8, daemon 3, appapi 2, cli 2; REGRESSION engine 2, store 3, gui_pool_replies 4 |
| **ROUTES** | **PASS** | Объединённое условие отзыва маршрутов сохраняет порядок проверок (все маршруты подписки, заблокированное имя, ключ, короткий префикс); отложенные dns.hosts и немедленный отзыв маршрута вместе; порядок dialer, отказ служебных адресов подписки, телефон без висячих балансировщиков, работа при резервном хосте — FOCUS applier 4, appapi 2, pipeline 50; REGRESSION diff 1, generator 9, tspu 2, release_archive_web 7 |
| **QT** | **PASS** | QT_HINT=PASS (filters=3, toggle=1; 4 кнопки: «Отвечают», «Все», мобильная группа + переключатель); переименование loop-переменной tip→hint и применение tip(button,hint) к фильтрам; меню «Тема»/общий выбор, standalone и возврат — FOCUS gui_qt 8, vpn_ui_window 12, dashboard 12; в VM полный gui_qt в UNIT не уложился в 8-минутный лимит (тайм-аут стенда), но в CI все 67 случаев gui_qt прошли за 15,66 с |
| **FREEPOOL** | **PASS** | 22 случая запуска при UID 0 (test_freepool_cancel), SSTP освобождает поколение (backend 1), остановка сохраняет учёт (candidates 1); REGRESSION freepool_cancel/background/sources/candidates по 1; реальный systemd вне задания |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13 и CI оба Node-шага success; дополнительных случаев в C нет |
| **CI** | **FAIL** | Run 53234800808 (workflow_dispatch, codex/a31-subscription-integration-fix-20270101, полный SHA 657fc1d5...) — failure: шаг Check Python with Ruff нашёл 1 новое замечание F841 в tests/test_subscription_pipeline.py:450:9 (visible_names assigned but never used); прежние 66 замечаний устранены (0 остатков); остальные шаги (оба Node, unit+coverage 7520, upload artifact) — success |

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 382 источника, 5 входов, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| QT_HINT | PASS | 0 | `QT_HINT=PASS filters=3 toggle=1`; 4 кнопки (3 фильтра + переключатель) |
| FOCUS | PASS | 0 | **217 passed** в 18 файлах (405,00 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **205 passed** в 23 файлах (327,16 с), 0 failed/skipped |
| UNIT | **BLOCKED** | **124** | unit-набор 7095 passed/100 skipped; 6 Qt-групп 258 passed; `test_gui_qt` (67) превысил 8-мин лимит; coverage/SUMMARY не созданы |
| SUMMARY | **BLOCKED** | — | нет `unit/junit.xml` из-за тайм-аута `gui_qt` |
| CI | **FAIL** | 1 | run 53234800808: Ruff 1 новое F841; остальные шаги success |
| CONTRACT | **FAIL** | 1 | 7 функциональных строк PASS; CI FAIL |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **FAIL** | 1 | подтверждённый дефект CI (F841), плюс незавершённые VM UNIT/SUMMARY |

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

**Расхождение FOCUS 217 vs 158:** карточка D ожидает 158; сумма перечисленных в D
модулей — 157 (расхождение +1 в самой карточке). Фактически **217**: единственное
отличие по модулям — `test_release_archive_gui` **80** вместо 20 (+60). Тест
`test_gui_rehearsals_check_installed_modules` параметризован 16 сценариями × 5 вариантов
(`compact`, `recent`, `subscription-*`, `source-refresh`, `country-*`, `location-scroll`,
`search-*`, `freepool-reply-latency`, `youtube-selective`; `False/True`, `0/1/77`,
`0/1/77/None`) — все 80 PASS; остальные модули совпали с D. `QT_HINT` считается отдельно
и в FOCUS не входит.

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

**UNIT — почему BLOCKED:** `run_unit_ci.sh` запускает каждую Qt-группу с лимитом
`XGW_CI_QT_TIMEOUT=8m`. В этом VM `test_gui_qt` не завершился за 8 минут (в CI — 15,66 с),
был убит, `pytest_rc=124`, скрипт вышел до `coverage combine` и сводки. Доступные
результаты: unit-набор **7095 passed, 100 skipped** (0 failed/error); Qt-группы
`test_gui_poll` 12, `test_gui_pool_replies` 53, `test_vpn_ui_dashboard` 136,
`test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44, `test_vpn_ui_window` 12 —
итого 258; отсутствует `test_gui_qt` (67). Наблюдаемо 7353 passed/100 skipped из
ожидаемых 7420/100. Покрытие VM и `SUMMARY` отсутствуют (null). В CI полный UNIT прошёл:
7520 (7420/100), покрытие 89,14%/83,62%, `SUMMARY` успешен. Лимит VM 14400 с не достигнут
(9992 с); причина — внутренний 8-минутный лимит Qt-группы, не превышение лимита VM.

## GitHub Actions (раздел E)

- **Запуск:** готового запуска не было; после остановки VM выполнен один
  `workflow_dispatch` workflow `unit.yml` на ветке
  `codex/a31-subscription-integration-fix-20270101` (tip = `657fc1d5…`).
- **Run:** `53234800808`, `Unit and Qt`, event `workflow_dispatch`, status `completed`,
  **conclusion `failure`**, создан `2027-01-02T02:18:00Z`, job
  `Ubuntu 24.04 · Python 3.12` — `02:18:05–02:25:56Z`.
  URL: https://github.com/1521572-lang/xgw/actions/runs/53234800808
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ❌**,
  Check panel reads ✅, Check zapret2 panel refresh ✅, Run unit and GUI tests with
  coverage ✅, Upload JUnit and coverage ✅.
- **Ruff (единственная причина failure):** `ruff check src vpn_ui tests` — **1 ошибка**:
  `F841 Local variable visible_names is assigned to but never used` —
  `tests/test_subscription_pipeline.py:450:9`; не fixable. **Остаток прежних 66 — 0**;
  **новое — 1**. У родителя (`07a47c3b`, run 53194457658) было 66 (`E501` 55, `I001` 4,
  `RUF005` 3, `SIM114` 1, `F402` 1, `RUF043` 1, `B905` 1); все 66 устранены. Новое
  замечание — в изменённом файле; остальных новых позиций нет.
- **Unit/GUI/coverage в CI (успешно):** unit 7095 passed + 100 skipped (7195); GUI
  `gui_poll` 12, `gui_pool_replies` 53, `gui_qt` 67 (15,66 с), `dashboard` 136,
  `map_visibility` 1, `sidebar` 44, `window` 12 — 325; всего **7420 passed, 100 skipped,
  0 failed/error (7520)**; `LINE_COVERAGE_COUNTS=45895/51486` (**89,14%**),
  `BRANCH_COVERAGE_COUNTS=14842/17750` (**83,62%**); оба выше порогов.
- **Артефакт:** `xgw-unit-results`, ID `18440173013`, 420 727 Б, **10 файлов**; скачан и
  сверен (`junit.xml`: 7420 passed/100 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `d77269ae154d8f568c5ac82e227f986c39b8adf984fb92fad70e79260be784dc` |
| `junit-test_gui_poll.xml` | `7ace50a78a042e8912b452d70d7150073ecf9df2996470eaec293960878de3ae` |
| `junit-test_gui_pool_replies.xml` | `1a33a1422677b280b6632678e272800f98e829ff955862bd8150bec013397e49` |
| `junit-test_gui_qt.xml` | `a9a080a8d7c36172acdc1e4a94f5010d8b967a05b5a916f9ecaffbfa2680ffb7` |
| `junit-test_vpn_ui_dashboard.xml` | `dddfa28e422a4e68e4716d9e26280a4d8ea81e1e0de9ecfa538b5bccc9879215` |
| `junit-test_vpn_ui_map_visibility.xml` | `b3dd564fee14af2e8c57bbdba6bf61b32fb3f812c79d4887958e4258c775f342` |
| `junit-test_vpn_ui_sidebar.xml` | `f68752131ecd7636cd1ca89c796481818bb1da2b7c170c444ecf7336feaffc79` |
| `junit-test_vpn_ui_window.xml` | `f4201f8110618149e4124bb8f6b70f2d22e6126e0bc198c4deb100cb018df0b3` |
| `junit-unit.xml` | `5ac4813e11f5f49354182b21f6daee42f4f8a00e63a76c440a116932c975f36f` |
| `junit.xml` | `7551cac8acd79d265600d557548b88d412a77258aa49602698a8f8b7a8c56155` |

## Выходы и SHUTDOWN

- **19 выходов + `SHA256SUMS`** (19 строк, префикс `./`, SHA-256 `2bb03525…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте. Из-за тайм-аута
  `gui_qt` отсутствуют `unit/junit-test_gui_qt.xml`, `unit/coverage.xml`, `unit/junit.xml`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=9992`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `SIF_INNER_RC=0`,
  `SIF_END_UTC=02:10:15Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок кода и тестов не было. При извлечении A-скрипта
  случайно попала закрывающая строка `~~~`; она удалена после первого запуска (все
  проверки A уже прошли), использован пин `Bsjhsl0v`. VM-лимит 14400 с, фактически
  9992 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе.
  CI-лог, артефакт и карта Ruff сохранены приватно; сырые журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM (offscreen Qt, временные QSettings/SQLite, loopback,
`-nic none`) и один запуск GitHub Actions; реальные службы, ядра, установленный шлюз,
рабочий стол, сеть, Tailscale, VPN и Android не затрагивались.
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`;
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`. Установка R6 и слияние в main
согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (382), `INPUTS=PASS` (5), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`QT_HINT=PASS` (filters=3, toggle=1), `FOCUS=PASS` 217/217, `REGRESSION=PASS` 205/205,
`UNIT=BLOCKED` (RC=124; gui_qt 8m timeout; unit 7095/100), `SUMMARY=BLOCKED`,
`CI=FAIL` (run 53234800808: Ruff 1 новое F841; 66 прежних устранены, 0 осталось),
`CONTRACT=FAIL` (7 функциональных строк PASS; CI FAIL), `SHUTDOWN=PASS`,
**`OVERALL=FAIL`**. Дефект: E501-правка удалила проверку `visible_names == names` в
`test_same_state_subscription_visibility`; вернуть утверждение — и Ruff, и тест снова
будут полными. VM UNIT/SUMMARY не завершены из-за 8-минутного лимита `gui_qt` в этом
стенде; в CI полный UNIT и покрытие прошли.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `7e44414b71638091b2fa8f861ac5aa899aafb49023c3642b9fcd728954e29c80` |
| `parent.tar` | `8e36a5a3a7f7d5d3c416fbcc6ab86f9e100d8b7b158143c7227180b24562763c` |
| `subscription.tar` | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | `a04257bdbd7c8332881231d117c4907f683f122e89801e1572b133478cafffc5` |
| `subscription-files` | `58c0632e423846868c562c7c39ad743a561006c8a5a965bdd687afcb7319c7df` |

## Порядок строк SHA256SUMS (19 выходов, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `6bb266b3e6dc6c6060e3184ad9dd7be1c1a24f29a0075fde7dde5f7e38f2d02e` |
| 2 | `./LINT.log` | `2290ad887e8eaf4df1dad3f9417cb1baa3c3f97557737c0f2290a56476882e95` |
| 3 | `./LINT_DIFF.log` | `2290ad887e8eaf4df1dad3f9417cb1baa3c3f97557737c0f2290a56476882e95` |
| 4 | `./QT_HINT.log` | `e8ec902df2ffe03936b1a6d4f276e7a090d03b612658d6c1eb9fddfd55e76e75` |
| 5 | `./REGRESSION.log` | `10be3f188b5532106fd079091bd3bd27e3580e7cccaf1b17b2e5f8e2fa864fb8` |
| 6 | `./UNIT.log` | `5b301bfe7daf491f74706ef217ee3636004f93e2956f32a0a13c5fcc2bd9936b` |
| 7 | `./WEB_READS.log` | `ad3d23be9b270d61d1c2289040c4ca0349a564cc4f2b6b098e763fb5e344bc76` |
| 8 | `./WEB_REFRESH.log` | `3fa1b98071c60ead65b1fc5ea7c819ca54993334a620e9d5bb540b35daf22fcb` |
| 9 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 10 | `./focus.xml` | `c05a1cebe375b8aa178495910310756ed997cb19f74754212a06cc14eb9626c8` |
| 11 | `./phases` | `a1aba20f791556d87713856736d3cfc8fab6c72eb39e47b332d633fdb3472495` |
| 12 | `./regression.xml` | `8ff0404dc50a85a4a60369808036999050592faaa86b05fab6e5856767936f43` |
| 13 | `./unit/junit-test_gui_poll.xml` | `4ec02033c11930e1e97c1003a4bb9293e962162d624f8c95d7a2f9346aab238d` |
| 14 | `./unit/junit-test_gui_pool_replies.xml` | `3049bbae1f92d89d264997073188235398e28dc0d86dc00d64a7606fc2629beb` |
| 15 | `./unit/junit-test_vpn_ui_dashboard.xml` | `e7aa43321bae37901ef33d4b0723fc39d8c29cdf7577842a5915a2f9d5d018fa` |
| 16 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `d1476eb1399b006c2e56e7659640bdcac7c4757c1493da380ad5b6aa2d61650c` |
| 17 | `./unit/junit-test_vpn_ui_sidebar.xml` | `c1043ae21511bfb831551ddd41a282e4138f8060218d9e10a08a91040010e66a` |
| 18 | `./unit/junit-test_vpn_ui_window.xml` | `0f85eec53a345c65ab11529cd4f3738108482d75a6c986dde5458a5b212cbcd4` |
| 19 | `./unit/junit-unit.xml` | `54594f4e4c8574de4158cc6565b3047ce56506376ed5fe20a6fbd10a6ef72838` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `2bb03525c8668a01996ef1c39fd7fe94c9f57b4105e8b363c07db461b8acbf62` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `19be24302b2dc461885c94116efc451c2bf24ee25d1cf4d795533dad60d4b833` / `134f069061b168766abe36576ba69da704a42a21e54a125364c1d5b088013e14` / `f9af5343f3c8fd739e43f9a250c16c4e5a7ae10fc046067143c0943a8eb28fd1` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `71022129a562cdcfe7231bc2f229e048258fc71e82ae889cf95348be87799e06` / `a51d52a4dc6f66fd3eb0a902800e291d16651f800c5a3bcae8b89af1a8bd1dbb` / `d3c1892c362bb4c6d02dcd6216d6c047e8e0fcbca717d8bf63e3c0b3613b5b8c` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` / `ci-ruff.json` | `60ca9ff5c0d0fbf1a3f97e56c422ea6310364187cad9d5b1a4e592069984dbcf` / `846d56c53d165013be08b141e276e0cdf3ae61e48afcaacd301d9e4e998cb61e` / `8a1ec675822b26b164f15b1b5c143f1e8e79b38fa78e6005d3d748c578d6db36` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт MD / JSON | `7aff90745b1222ed4b59f7c348c96522487b7fe77445be7fa98ec46f2fe362a3` / `cab5d9167f2f4e1fde8e3cb92cf03c58aa21b96a8986b80b96f9fe901b6da8b2` |
| Отчёт подписок MD / JSON | `b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4` / `b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997` |

## changed_files (17 путей от родителя)

```
src/xgw/generator/builder.py
src/xgw/gui/pages.py
tests/test_dns_protection.py
tests/test_playback_seek_flow.py
tests/test_release_archive_gui.py
tests/test_release_backup_window.py
tests/test_release_health_watch.py
tests/test_release_stable_health.py
tests/test_release_status_rollback.py
tests/test_release_subscription_rollback.py
tests/test_release_window_archives.py
tests/test_rotation_journal.py
tests/test_rustdesk_session_evidence.py
tests/test_singbox_generations.py
tests/test_subscription_pipeline.py
tests/test_vpn_ui_dashboard.py
tests/test_xray_restart_sections.py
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
