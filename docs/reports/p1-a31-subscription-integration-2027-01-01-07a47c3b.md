# ThinkCentre · P1 · Совместная приёмка A31 и подписок R6 (итог: FAIL)

**Итог: FAIL (VM — PASS, GitHub Actions — FAIL).** Объединённое дерево функционально
проверено в VM: **FOCUS 121/121** в 13 файлах, **REGRESSION 205/205** в 23 файлах
(ожидалось 198; +7 в `test_subscription_access` — 55 вместо 48, все прошли),
**WEB_READS 46/46**, **WEB_REFRESH 13/13**, **UNIT 7420 passed + 100 skipped** (7520;
8 групп, включая новую `test_gui_pool_replies` 53), **SUMMARY ok=true** (9/9), покрытие
VM **89,18% строк** (45 915/51 488) и **83,66% ветвей** (14 851/17 752). `LINT`/`LINT_DIFF`
в VM — **BLOCKED** (`ruff` отсутствует). Существующий GitHub Actions run **53194457658**
(`workflow_dispatch`, полный SHA `07a47c3b…`; найден до dispatch, новый запуск не
создавался) завершился **failure**: шаг **«Check Python with Ruff»** (0.17.5) нашёл
**66 замечаний в 17 файлах** (`E501` 55, `I001` 4, `RUF005` 3, `SIM114` 1, `F402` 1,
`RUF043` 1, `B905` 1; 5 fixable, 4 unsafe). Остальные шаги CI (checkout/install, оба
Node, unit+coverage, upload) — success. Все 66 замечаний — новые относительно первого
родителя (A31, Ruff 0) и находятся в изменённых путях; объединение не выполнило
Ruff-очистку R6-стороны. Это воспроизводимый дефект обязательной проверки → **OVERALL=FAIL**
(при смешанном результате приоритет подтверждённой ошибке). Артефакт
`xgw-unit-results` (ID 18424370412, 420 992 Б, 10 файлов): unit 7420/7520, покрытие CI
45 897/51 488 = 89,14% строк и 14 844/17 752 = 83,62% ветвей.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-subscription-integration-2027-01-01-07a47c3b` |
| task_sha / task_sha256 | `5900bc05315ace97ea6dd0f574644c19e38aae54` / `619560234909acafe8fe5c829ae23e56b865d98df14e2d72246e0552aff34b54` |
| candidate / candidate_sha | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` / `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| parent (A31) / subscription (R6) | `6cd6d8fa…` / `58b32813…` |
| common base / target | `30bff0ad…`; ветка `refs/heads/codex/a31-subscription-integration-20270101` |
| bundle_sha256 | `09a859a9f7adb32dd374d43bd008521f30beb0c31b668bfed0a9ced9e4399f26` |
| docs_head | `429da883f08bdcf0e8bb7fc518874198ae6542db` |
| previous_report (A31) | `a480f43ed74248dabeadb802dff38c27b00fff73`; MD `70b1fddc…`, JSON `59d0a8e1…` |
| subscription_report / task | `86f77594067267fe4b05e19a71a322f342dd5904`; MD `b8ad87b0…`, JSON `b16a8367…`; task `ee01469d65526eb323c9ddf1cf658098be683af1` |
| CI run | `53194457658`, `workflow_dispatch`, `codex/a31-subscription-integration-20270101`, создан `20:22:37Z`, завершён `20:30:42Z`, **failure** (Ruff) |
| Время | `started_at_utc=2027-01-01T20:21:50Z`; VM `20:22:52–22:52:23Z` (8971 с = 2 ч 29 мин 31 с); гость `20:24:04–22:52:11Z`; CI `20:22:37–20:30:42Z`; `finished_at_utc=2027-01-01T22:58:46Z` |

## Пятнадцать коммитов, отчёт и ТЗ подписок (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| parent | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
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

## A/B: привязка, источники, входы

- **PIN=PASS:** merge-кандидат `07a47c3b…` имеет родителей `6cd6d8fa…` (A31-P2.2) и
  `58b32813…` (подписки R6), merge-base = `30bff0ad…`; 13 коммитов до первого родителя
  и 13 коммитов R6-стороны; задача `5900bc05…` с родителем `a480f43e…`, `task^^`=`cf7cb860…`,
  `task^^^`=`ca5ed7ab…`; бандл `09a859a9…` проверен; ссылки integration/R6/все предыдущие
  ветки/main/документации совпали. Изменены **157 путей** от первого родителя и **180** от
  R6-ветки; 7 конфликтов разрешены в кандидате.
- **SOURCES=PASS (452 строки, SHA-256 `ce944b11…`):** сверены 157 файлов кандидата и
  первого родителя, 180 файлов R6-ветки, отчёты/ТЗ/бандлы обоих родителей (по 2 файла
  previous-report/previous-task и subscription-report/subscription-task) и документация.
- **INPUTS=PASS (5 входов):** `candidate.tar` `8e36a5a3…`, `parent.tar` `0ab4af71…`,
  `subscription.tar` `fcc937e6…`, `files` `ff2a007b…`, `subscription-files` `1655af9f…`;
  `inputs.sha256` `009792e5…`, `sources.sha256` `ce944b11…`; `ancestry.txt` — 14 строк
  (`0	141`…`0	153`, `0	13`), SHA-256 `58b8a3a7…`; метки: parent, theme, isolation,
  standalone, accepted, ruff_base, ci, fix, reads, android, first, base, target, subscription.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## Критерии совместной приёмки

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **SUBSCRIPTIONS** | **PASS** | FOCUS 121/121: test_subscription_pipeline 50 на одном синтетическом состоянии; два источника, переключение второй подписки, скрытие/возврат, обновление ответа, отсутствие отдельной ссылки в шести сценариях видимости; 0/110/125 мобильных из 125, пустой/просроченный/живой второй источник; «Отвечают» с обеими подписями и группами (JUnit test_subscription_pipeline 50 PASS; в UNIT также 50 PASS) |
| **MOBILE** | **PASS** | Выборка/исключение подписок, общие узлы, старый инвентарь, цепочки, отказ ручного выбора, сохранение исключений; в обоих окнах мобильная группа отделена; без согласия мобильные узлы не попадают в VPN, прежний выбор и отложенные маршруты отзываются; полное/частичное обновление и отказ восстановления запрещённых маршрутов — FOCUS daemon_main 4, panel 8, applier 4, gui_qt 8, dashboard 4; REGRESSION subscription_access 55, gui_pool_replies 4 |
| **SNAPSHOT** | **PASS** | Общий снимок событий, pin и бюджета в GET /api/state при параллельной записи WAL и DELETE; при ошибке чтения нет повторной выборки; GET не меняет публичный вход; демон перечитывает сканы после записи/очистки, кэширует выбор и сбрасывает после pin; атомарность события — FOCUS panel 8, daemon 3, appapi 2, cli 2; REGRESSION engine 2, store 3, gui_pool_replies 4 |
| **ROUTES** | **PASS** | Отложенные dns.hosts и немедленный отзыв маршрута вместе; порядок dialer, отказ служебных адресов подписки при допустимом частном адресе ручной ссылки, телефон без висячих балансировщиков, работа при резервном хосте — FOCUS applier 4, appapi 2, pipeline 50; REGRESSION diff 1, generator 9, tspu 2, subscription_access 55, release_archive_web 7 |
| **QT** | **PASS** | Меню «Тема» и общий выбор XGW/Desktop→appearance/theme, восстановление после открытия, смена по подтверждению; ограничения standalone в трёх состояниях и возврат; 4 случая свежести FreePool и отсутствие мёртвых узлов — FOCUS gui_qt 8, vpn_ui_window 12, vpn_ui_dashboard 4; REGRESSION gui_poll 12, gui_pool_replies 4 (в UNIT группа test_gui_pool_replies 53) |
| **FREEPOOL** | **PASS** | 22 случая запуска при UID 0 (test_freepool_cancel), SSTP освобождает поколение (backend 1), остановка сохраняет учёт (candidates 1); отмена без потери оценки, единая выборка счётчиков, защита свежей записи, различение пустого и нечитаемого кэша — REGRESSION freepool_cancel 1, background 1, sources 1, candidates 1; реальный systemd вне задания |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13 (Node 18.19.1, 0 fail/skip), как у первого родителя (46/13); дополнительных случаев в C нет; CI оба Node-шага success |
| **CI** | **FAIL** | Run 53194457658 (существующий workflow_dispatch, codex/a31-subscription-integration-20270101, полный SHA 07a47c3b...) — failure: шаг Check Python with Ruff нашёл 66 замечаний в 17 файлах (E501 55, I001 4, RUF005 3, SIM114 1, F402 1, RUF043 1, B905 1; 5 fixable, 4 unsafe); остальные шаги (checkout/install, оба Node, unit+coverage, upload) — success |

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 452 источника, 5 входов, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| FOCUS | PASS | 0 | **121 passed** в 13 файлах (233,67 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **205 passed** в 23 файлах (201,72 с), 0 failed/skipped |
| UNIT | PASS | 0 | **7520**: 7420 passed, 0 failed/error, 100 skipped |
| SUMMARY | PASS | 0 | `ok=true`; required 9/9; 0 failure/error |
| CI | **FAIL** | 1 | run 53194457658: Ruff 66 замечаний; остальные шаги success |
| CONTRACT | **FAIL** | 1 | 7 функциональных строк PASS; CI FAIL |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **FAIL** | 1 | подтверждённый дефект CI (Ruff) |

**FOCUS (121 случай, 13 файлов):**
| Файл | Случаев |
| --- | --- |
| `test_appapi` | 2 |
| `test_applier` | 4 |
| `test_cli_commands` | 2 |
| `test_daemon` | 3 |
| `test_daemon_main` | 4 |
| `test_freepool_backend` | 1 |
| `test_freepool_cancel` | 22 |
| `test_freepool_candidates` | 1 |
| `test_gui_qt` | 8 |
| `test_panel` | 8 |
| `test_subscription_pipeline` | 50 |
| `test_vpn_ui_dashboard` | 4 |
| `test_vpn_ui_window` | 12 |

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

**Расхождение REGRESSION (+7):** ожидалось 198, получено **205**; все 205 прошли.
Единственное расхождение — `test_subscription_access` 55 вместо 48 (+7); остальные 22
модуля совпали с D. В `test_subscription_access` все 55 PASS: `test_exclude_provider_labels`
11, `test_mobile_list_names` 16, `test_ordinary_names_do_not_grant_or_deny_by_price_or_country`
10, `test_keep_other_names` 5 и 13 индивидуальных тестов (mobile_policy,
mobile_only_inventory, old_mobile_chains, alias_and_chained_dialer,
old_inventory_refuses_manual_selection_before_api[panel/cli], both_cached_pool_generations,
desktops_hide_dead, picker_counts_fresh, applied_only_summary, legacy_aliases,
cached_reply, partial_alias) — все PASS; точные имена в JUnit.

**UNIT (8 групп):** `unit` 7195 (7095 passed, 100 skipped); `test_gui_poll` 12;
`test_gui_pool_replies` 53 (новая группа); `test_gui_qt` 67; `test_vpn_ui_dashboard` 136;
`test_vpn_ui_map_visibility` 1; `test_vpn_ui_sidebar` 44; `test_vpn_ui_window` 12.
Итого 7520 (7420 passed, 100 skipped, 0 failed/error); unit-набор 7633,22 с (2:07:13).
Покрытие VM: строки **45 915/51 488 = 89,18%** (цель 85%), ветви
**14 851/17 752 = 83,66%** (цель 80%). `SUMMARY`: required 9/9 passed (2/2, 3/3, 1/1,
4/4, 4/4, 1/1, 2/2, 1/1, 1/1), `ok=true`.
Сопоставление с первым родителем: было 5607/96; стало 7420/100 (+1813 passed, +4 skipped).
Новые пропуски: `test_nft` 18 вместо 15 (+3, нужны root/nft) и новый
`test_subscription_browser_recovery` 1 (qemu-img); остальные причины и модули прежние.
`test_subscription_pipeline` 50 случаев входят в FOCUS и в UNIT (в SUMMARY не удваиваются).

## GitHub Actions (раздел E)

- **Запуск:** для SHA кандидата **уже существовал** запуск `53194457658` (создан
  `20:22:37Z`, `workflow_dispatch`, ветка `codex/a31-subscription-integration-20270101`).
  По карточке E новый `workflow_dispatch` не выполнялся.
- **Run:** `53194457658`, `Unit and Qt`, status `completed`, **conclusion `failure`**,
  job `Ubuntu 24.04 · Python 3.12` — `20:22:42–20:30:41Z`.
  URL: https://github.com/1521572-lang/xgw/actions/runs/53194457658
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ❌**,
  Check panel reads ✅, Check zapret2 panel refresh ✅, Run unit and GUI tests with
  coverage ✅, Upload JUnit and coverage ✅.
- **Ruff (единственная причина failure):** `ruff check src vpn_ui tests` — **66 ошибок**
  (5 fixable, 4 unsafe): `E501` 55, `I001` 4, `RUF005` 3, `SIM114` 1, `F402` 1,
  `RUF043` 1, `B905` 1. Первое замечание: `SIM114` в `src/xgw/generator/builder.py:137:9`.
  По файлам: `tests/test_release_health_watch.py` 30, `tests/test_rotation_journal.py` 8,
  `tests/test_release_archive_gui.py` 4, `tests/test_rustdesk_session_evidence.py` 4,
  `tests/test_release_backup_window.py` 3, `tests/test_release_window_archives.py` 3,
  `tests/test_xray_restart_sections.py` 3, `tests/test_release_stable_health.py` 2,
  и по 1 в `src/xgw/generator/builder.py`, `src/xgw/gui/pages.py`,
  `tests/test_dns_protection.py`, `tests/test_playback_seek_flow.py`,
  `tests/test_release_status_rollback.py`, `tests/test_release_subscription_rollback.py`,
  `tests/test_singbox_generations.py`, `tests/test_subscription_pipeline.py`,
  `tests/test_vpn_ui_dashboard.py`.
- **Сравнение с родителями:** у первого родителя (A31, run `53189983486`) Ruff был чист
  (0); все 66 — новые относительно него. Все 66 находятся в `changed_files`; 7 файлов
  замечаний входят в `subscription-files` (R6-сторона), остальные — файлы, которые A31
  ранее вычистил, а объединение вернуло версии R6-ветки, плюс новые тесты R6. Объединение
  не включало Ruff-очистку R6-стороны.
- **Unit/GUI/coverage в CI (успешно):** unit 7095 passed + 100 skipped (7195); GUI
  12/53/67/136/1/44/12; всего **7420 passed, 100 skipped, 0 failed/error (7520)**;
  `LINE_COVERAGE_COUNTS=45897/51488` (**89,14%**), `BRANCH_COVERAGE_COUNTS=14844/17752`
  (**83,62%**); оба выше порогов. Отличие от VM (45 915/51 488 и 14 851/17 752) —
  18 строк и 7 ветвей из-за платформы runner.
- **Артефакт:** `xgw-unit-results`, ID `18424370412`, 420 992 Б, **10 файлов**; скачан и
  сверен (`junit.xml`: 7420 passed/100 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `62dc71c9a57fc44ae2db666aa36d5fe9f1e27fff81fa52d90e3e470889c9370c` |
| `junit-test_gui_poll.xml` | `3254e07455c944df2a7bff3f26f1d6d988bcce46d64021ac2b55939e6c924dfe` |
| `junit-test_gui_pool_replies.xml` | `9a05e9da52c5fcf655cebc82b79f8c98e8172d2e382dfde891d9fdc58f1dad33` |
| `junit-test_gui_qt.xml` | `d30b5c2fbfb44ae1a74d30c97454b675f5e975187a7da310501b0cf168fcb7dd` |
| `junit-test_vpn_ui_dashboard.xml` | `8a114325590770417ee9f960b2c0c6a0aaa333cd7d5393fa219f5be1f7318f46` |
| `junit-test_vpn_ui_map_visibility.xml` | `67ec106fa79830165073c1840f43e8a5905df5cf62c1dba5161bf565aea97787` |
| `junit-test_vpn_ui_sidebar.xml` | `ecb043903b359b679ece159e3a45b3d8e8dc9fde193d9a88d01e4dc11d9d899f` |
| `junit-test_vpn_ui_window.xml` | `fc9336a3a05e3cf73b1101589b13f121f99da0a0cb4ae4cc12a3c188621061ca` |
| `junit-unit.xml` | `aad682236d1624ffcd251548be123d793d6dba0c6d9dad16dc2379eab51efac8` |
| `junit.xml` | `eb3c317352ee7dc0fd750a182c1ae0d71308e7935db0f95b333e57b0ac24d784` |

## Выходы и SHUTDOWN

- **22 выхода + `SHA256SUMS`** (22 строки, префикс `./`, SHA-256 `0c6086fc…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=8971`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `SUB_INNER_RC=0`,
  `SUB_END_UTC=22:52:11Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок команд и кода не было; VM-лимит 14400 с, фактически
  8971 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе. CI-лог,
  артефакт и карта Ruff сохранены приватно; сырые журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM (offscreen Qt, временные QSettings/SQLite, loopback,
`-nic none`) и существующий запуск GitHub Actions; реальные службы, ядра, установленный
шлюз, рабочий стол, сеть, Tailscale, VPN и Android не затрагивались.
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`;
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`. Установка R6 и слияние в main
согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (452), `INPUTS=PASS` (5), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`FOCUS=PASS` 121/121, `REGRESSION=PASS` 205/205 (+7 объяснены), `UNIT=PASS` 7420/7520
(100 skip, 8 групп), `SUMMARY=PASS` (`ok=true`, required 9/9), `CI=FAIL` (run 53194457658:
Ruff 66 замечаний в 17 файлах, 0 у первого родителя), `CONTRACT=FAIL` (7 функциональных
строк PASS; CI FAIL), `SHUTDOWN=PASS`, **`OVERALL=FAIL`**. Функциональная совместимость
A31 и R6 подтверждена, но обязательный Ruff в Actions не пройден; требуется очистка
66 замечаний (в основном E501) в затронутых файлах.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `8e36a5a3a7f7d5d3c416fbcc6ab86f9e100d8b7b158143c7227180b24562763c` |
| `parent.tar` | `0ab4af71e4d0ce70af7c0fcd8813f038ae94ecbd93ca7d049b201c886f11cc84` |
| `subscription.tar` | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | `ff2a007b5e19c2f4fdc5a0f21a36fb96559b2cc55b694441df8cb2c0fa3e1e9b` |
| `subscription-files` | `1655af9fe69333f3ca7ec5cf214937fce30cfeff7796b7e2a4e9e2588e19be5a` |

## Порядок строк SHA256SUMS (22 выхода, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `676d95bb4a4382fd0d14615af6a1e749f14d1e213e0321c1f5b45d09c3fd1b3f` |
| 2 | `./LINT.log` | `2290ad887e8eaf4df1dad3f9417cb1baa3c3f97557737c0f2290a56476882e95` |
| 3 | `./LINT_DIFF.log` | `2290ad887e8eaf4df1dad3f9417cb1baa3c3f97557737c0f2290a56476882e95` |
| 4 | `./REGRESSION.log` | `32a36b4a70780da7c8c89ee6b13d2d8ce7264ce4739a93bf12b9ffcd9f285572` |
| 5 | `./SUMMARY.log` | `255d9b9a8af567b9f48d6c1c1d071b35d1f7ef9bd315c975b5b74af0bfd62b7c` |
| 6 | `./UNIT.log` | `e2b1269bc53121471708dfd768821dfa6e37fc846614b6dab312a5025c522af5` |
| 7 | `./WEB_READS.log` | `b75e7f8c47fcde6d1780a6e6d2bc39231e93b982c5982c4cac3345d4d0c1ba41` |
| 8 | `./WEB_REFRESH.log` | `26a27d20e3c0d1274a3956678e28fcac1ca2f8b51a45ff6461839e9cb8070cc5` |
| 9 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 10 | `./focus.xml` | `0e1ada3ef428b5214fbc8abd5b1b59d6c3718284a9478acde1f66283fef74745` |
| 11 | `./phases` | `b02a37f08590ce0f353d6e795374279b81ec259fbc5be114d31f05ee8f19ec43` |
| 12 | `./regression.xml` | `42a5321ef604cc15413305ba13e49af46deb86c9b10f04552a6f2a19cf401a43` |
| 13 | `./unit/coverage.xml` | `5a88abca9305dfec6cde0c9dd22ba7ef762dff6c042948797df0b88f32e1c6fb` |
| 14 | `./unit/junit-test_gui_poll.xml` | `cd27055b8b5687704f66c5564963cf6222d87103b06d06b41c49e306a0ba5c11` |
| 15 | `./unit/junit-test_gui_pool_replies.xml` | `f85bbc33586db32b21b1b9a9ef10e78958663f417442913491c7e8eb0d416f27` |
| 16 | `./unit/junit-test_gui_qt.xml` | `fcd8f33c9051ba12f51b98f72c7c73c85e4a48cbad7b278e573fb06f8b215889` |
| 17 | `./unit/junit-test_vpn_ui_dashboard.xml` | `142254a19ea54e3f308cf6af79fbd660012e2886dcf4e3bd7dc8fea8bb36b5e6` |
| 18 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `315cd571166cf2e730e41d1ed91c8f4d711c3b3c32da42161758e8ac0b00f7dc` |
| 19 | `./unit/junit-test_vpn_ui_sidebar.xml` | `34fb54ee2058e9af9454229573c1654efddcc419d27cca4533165483178595e6` |
| 20 | `./unit/junit-test_vpn_ui_window.xml` | `afa6c2a1b3a597d74b4a9d60c6cc34633fbb54831eff5a6b050ad49e01d3e709` |
| 21 | `./unit/junit-unit.xml` | `b4b15347455e419e24013bc46e280c5dd3a6267873759b9746b2b0c7a0ab8f90` |
| 22 | `./unit/junit.xml` | `c01c21b789e576c13cc3f7efedd6e121219171c1e94e7b680d86f1edb4548c18` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `0c6086fc5db00a6b26f110fc56570e7b37d82742d2f009eb025207479c5f280b` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `ce944b11f6b623b22f101670ffdd73ffe247f895d05e786cc68258b9f935f010` / `009792e5ae30426f3eefe095eb6e600b932bcb08624bd85e9bf9b816aef456ea` / `58b8a3a78f6ec065cc5afaf00a0cdc219f27808b4cdb7f17e3c579b9cf685093` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `9931329f7203c421c3a03691b9d7046e42bbc5e582cc1866cf1867d08b82daf5` / `6db43eaaec911c2391098e82d226f1beff0a90e0c5edcd958b690cc6ee611d55` / `83f6395b71f63acd2195430741b7c401ada8106b53e7867f2340438d3130c5cd` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` / `ci-ruff.json` | `96340809dcb6eb1f58746a31662442d1eca1996b043c072cd91477558daa0ab4` / `cce751c2c4e7f645957da9764141a43909452e497f4684c64a22cf63ebe9363f` / `5d9308a240d1308333dc6bc2b467335daf8c21404c99e91597d2049bb4971dd4` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт A31 MD / JSON | `70b1fddcf04f4ff6b9ea28de34618074bf580c57015622aff709f0bac0dac218` / `59d0a8e10b4ad2d3b34832e7a10137e9fc73b70d0fd1564fb20737e64672c6db` |
| Отчёт подписок MD / JSON | `b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4` / `b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997` |

## changed_files (157 путей от первого родителя)

```
README.md
config.example.toml
docs/helpers/acceptance_test_gate.py
docs/helpers/headless_playback.py
docs/helpers/noble_browser_recovery.py
docs/helpers/panel_sqlite_profile.py
docs/helpers/panel_state_profile.py
docs/helpers/release_archive_delta.py
docs/helpers/release_archive_gui.py
docs/helpers/release_archive_panel.py
docs/helpers/release_archive_web.py
docs/helpers/release_archive_window_readiness.py
docs/helpers/release_backup_window.py
docs/helpers/release_ci_evidence.py
docs/helpers/release_ci_summary.py
docs/helpers/release_handoff_bundle.py
docs/helpers/release_health_watch.py
docs/helpers/release_mobile_probe.py
docs/helpers/release_mobile_regression.py
docs/helpers/release_native_audit.py
docs/helpers/release_panel_snapshot.py
docs/helpers/release_pool_replies_probe.py
docs/helpers/release_repack.py
docs/helpers/release_selective_probe.py
docs/helpers/release_subscription_prefix.py
docs/helpers/release_subscription_probe.py
docs/helpers/release_subscription_ui.py
docs/helpers/release_web_rollback.py
docs/helpers/rotation_journal.py
docs/helpers/rustdesk_session_evidence.py
docs/helpers/selective_admission.py
docs/helpers/selective_day_evidence.py
docs/helpers/selective_fallback_evidence.py
docs/helpers/selective_flow_evidence.py
docs/helpers/selective_media_evidence.py
docs/helpers/selective_split_evidence.py
docs/helpers/selective_vpn_range.py
docs/helpers/selective_vpn_seek.sh
docs/helpers/standalone_cdn_compare.py
docs/helpers/standalone_return_live.sh
docs/helpers/subscription_browser_results.py
docs/helpers/subscription_choices.py
docs/helpers/subscription_ui_session.py
docs/helpers/xray_restart_sections.py
src/xgw/actions.py
src/xgw/apply/applier.py
src/xgw/config.py
src/xgw/daemon.py
src/xgw/diag.py
src/xgw/engine.py
src/xgw/fetch.py
src/xgw/freepool/store.py
src/xgw/generator/builder.py
src/xgw/generator/phone.py
src/xgw/gui/listing.py
src/xgw/gui/model.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/zapret2.py
src/xgw/managed.py
src/xgw/model.py
src/xgw/net/capture.py
src/xgw/net/nft.py
src/xgw/reality.py
src/xgw/ui/app.css
src/xgw/ui/app.js
src/xgw/ui/index.html
src/xgw/ui/zapret2.css
src/xgw/ui/zapret2.html
src/xgw/ui/zapret2.js
src/xgw/watch/panel.py
src/xgw/watch/panel_netcheck.py
src/xgw/watch/resolvers.py
src/xgw/watch/status.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/zapret2.py
tests/fixtures/golden/full_config.json
tests/panel_server_tabs_browser.py
tests/release_selective_loopback.py
tests/release_selective_tls.py
tests/release_stable_health_pair.py
tests/stand/doh_h2.cjs
tests/stand/test_machine.py
tests/stand/test_stand_dns_protection.py
tests/stand/test_stand_rustdesk.py
tests/test_applier.py
tests/test_build_release.py
tests/test_daemon.py
tests/test_daemon_main.py
tests/test_dns_protection.py
tests/test_fetch.py
tests/test_freepool_traffic.py
tests/test_generator.py
tests/test_gui_listing.py
tests/test_gui_pool_replies.py
tests/test_gui_qt.py
tests/test_managed.py
tests/test_media_range_proof.py
tests/test_net.py
tests/test_nft.py
tests/test_panel.py
tests/test_panel_reads_web.cjs
tests/test_panel_state_profile.py
tests/test_playback_seek_flow.py
tests/test_playback_seek_replay.py
tests/test_reality.py
tests/test_release_archive_delta.py
tests/test_release_archive_gui.py
tests/test_release_archive_panel.py
tests/test_release_archive_web.py
tests/test_release_backup_window.py
tests/test_release_ci_evidence.py
tests/test_release_ci_summary.py
tests/test_release_handoff_bundle.py
tests/test_release_health_watch.py
tests/test_release_measured_health.py
tests/test_release_mobile_probe.py
tests/test_release_mobile_regression.py
tests/test_release_native_audit.py
tests/test_release_panel_snapshot.py
tests/test_release_pool_replies_probe.py
tests/test_release_selective_probe.py
tests/test_release_stable_health.py
tests/test_release_status_rollback.py
tests/test_release_subscription_rollback.py
tests/test_release_systemd_recheck.py
tests/test_release_web_rollback.py
tests/test_release_window_archives.py
tests/test_rotation.py
tests/test_rotation_journal.py
tests/test_runtime.py
tests/test_rustdesk_session_evidence.py
tests/test_selective_admission.py
tests/test_selective_day_evidence.py
tests/test_selective_fallback_evidence.py
tests/test_selective_split_evidence.py
tests/test_selective_vpn_return.py
tests/test_selective_vpn_seek.py
tests/test_singbox_generations.py
tests/test_standalone_cdn_compare.py
tests/test_subscription_access.py
tests/test_subscription_browser_recovery.py
tests/test_subscription_pipeline.py
tests/test_subscription_review.py
tests/test_vpn_ui_dashboard.py
tests/test_vpn_ui_sidebar.py
tests/test_xray_restart_sections.py
tests/test_zapret2.py
tests/test_zapret2_management.py
tests/test_zapret2_management_linux.py
tests/test_zapret2_panel.py
tests/test_zapret2_web_refresh.cjs
vpn_ui/xgw/backend.py
vpn_ui/xgw/catalog.py
vpn_ui/xgw/overview.py
vpn_ui/xgw/sidebar.py
```

## subscription_files (180 путей от R6-ветки)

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
tests/test_proton_code_backup.py
tests/test_proton_code_live.py
tests/test_release_archive_gui.py
tests/test_release_archive_window_readiness.py
tests/test_release_provenance.py
tests/test_rotation_journal.py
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
