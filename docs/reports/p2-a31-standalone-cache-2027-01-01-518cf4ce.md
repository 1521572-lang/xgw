# ThinkCentre · P2 · Аудит 31 декабря · Волна 4 · Ссылки, режим без VPN, закрепление и кэши A31-P2.1 (итог: FAIL)

**Итог: FAIL (VM — PASS, GitHub Actions — FAIL).** В автономной VM все функциональные
проверки прошли: **FOCUS 16/16** в 5 файлах, **REGRESSION 97/97** в 13 файлах (47 случаев
A31-P1.4, 33 упаковки, 17 взаимодействия с прежними данными), **WEB_READS 46/46**,
**WEB_REFRESH 13/13**, **UNIT 5575 passed + 96 skipped** (5671, 0 failed/error),
**SUMMARY ok=true** (9/9), покрытие VM **88,79% строк** (44 920/50 591) и **83,16% ветвей**
(14 408/17 326); `LINT`/`LINT_DIFF` в VM — **BLOCKED** (`ruff` отсутствует). В GitHub
Actions ровно один запуск `unit.yml` на полном SHA кандидата (`workflow_dispatch`, run
**53138448476**) завершился **failure**: шаг **«Check Python with Ruff»** (ruff 0.17.5)
нашёл **1 новое замечание** `SIM102` в `vpn_ui/xgw/backend.py:22:9` — вложенный `if` в
`GuardedApiClient.act`; у родителя 0 (run 53123434358 success), остаток 0. Остальные шаги
CI (install/checkout, оба Node, unit+coverage, upload artifact) — success. Это
воспроизводимый дефект обязательной проверки → **OVERALL=FAIL**. Артефакт
`xgw-unit-results` (ID 18401831150, 370 619 Б, 9 файлов): unit 5575/5671, покрытие CI
44 901/50 591 = 88,75% строк и 14 400/17 326 = 83,11% ветвей. Пункт A31-P2.1.5 (изоляция
запуска ядер FreePool) — **NOT_RUN**.

| Поле | Значение |
| --- | --- |
| job_id | `p2-a31-standalone-cache-2027-01-01-518cf4ce` |
| task_sha / task_sha256 | `c3e475ffc03d71b1e2ddd4ebc39d1afb9c382ca4` / `1b2c92094084070dcc3b28f61240273217faf32b0e0ac50293f31249c4a5abf5` |
| candidate / candidate_sha | `518cf4ceb0066239d0c3421487f363e054651466` / `518cf4ceb0066239d0c3421487f363e054651466` |
| parent / ruff_base / ci_base | `88c6569f…` / `dff423ce…` / `c77d96f1…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-standalone-cache-20270101` / `64f8c6ba86d23b5640cf5dd5d132369479d895b94caae14816107946c0a5bb46` |
| docs_head | `ef5f60424799ded4d49fd0e6390a35af6478c3f2` |
| previous_report | `6793263ebc8a586f1181c4929857834afe50e459`; MD `c490a069…`, JSON `1958265d…` |
| CI run | `53138448476`, `workflow_dispatch`, `codex/a31-standalone-cache-20270101`, создан `12:28:22Z`, завершён `12:35:51Z`, **failure** |
| Время | `started_at_utc=2027-01-01T10:41:40Z`; VM `10:41:59–12:24:54Z` (6175 с = 1 ч 42 мин 55 с); гость `10:43:00–12:24:43Z`; CI dispatch `12:28:21Z`; `finished_at_utc=2027-01-01T12:39:10Z` |

## Десять коммитов (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `518cf4ceb0066239d0c3421487f363e054651466` |
| parent | `88c6569f6d673c1a05b81a88452dd84287fb481f` |
| ruff_base | `dff423ce5174162f87b7d5c1a11f3628862491a5` |
| ci_base | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| fix | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| reads | `071472cf0f94203e264b7ef0f201a4662603921c` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| first | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |

## A/B: привязка, источники, входы

- **PIN=PASS:** задача `c3e475ff…` с родителем `6793263e…`; `task^^`=`9661a3cc…`,
  `task^^^`=`27997a4c…`; кандидат `518cf4ce…` от `88c6569f…`, предыдущий Ruff
  `dff423ce…`, первый CI `c77d96f1…`, исправления A31-P1.2 `06f661de…`, панель
  `071472cf…`, Android `7e48111c…`, первая волна `c0c2a53c…`, основа `8bc9b21a…`,
  цель `30bff0ad…`; бандл `64f8c6ba…` проверен; ссылки standalone/ruff-fix/ruff/CI/
  reads-fix/reads/Android/волны 1/main/integration/документации совпали; изменены
  **15 путей**: `actions.py`, `freepool/pool.py`, `freepool/store.py`, `gui/pages.py`,
  `gui/zapret2.py`, `managed.py`, `store.py`, `watch/panel.py`,
  `tests/test_cli_commands.py`, `tests/test_freepool_sources.py`, `tests/test_panel.py`,
  `tests/test_store.py`, `tests/test_vpn_ui_window.py`, `vpn_ui/backend.py`,
  `vpn_ui/tools_window.py`; `pyproject.toml`, `.github/workflows/unit.yml`,
  `tests/requirements-ci.txt` не менялись.
- **SOURCES=PASS (109 строк, SHA-256 `367d9cef…`):** сверены 15 файлов кандидата,
  15 родителя, 10 `ruff_base`, 10 `ci`, 8 `fix`, 8 `reads`, 8 `android`, 8 `first`,
  8 `base`, 8 `target`, по 5 `previous-report`/`previous-task`, документация.
- **INPUTS=PASS (3 входа):** `candidate.tar` `87ca4e64…`, `parent.tar` `08dcd40a…`,
  `files` `560601b0…`; `inputs.sha256` `4feb4114…`, `sources.sha256` `367d9cef…`;
  `ancestry.txt` — `0	1`…`0	9`, SHA-256 `c8925ae4…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 109 источников, 3 входа, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| FOCUS | PASS | 0 | **16 passed** в 5 файлах (21,04 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **97 passed** в 13 файлах (128,07 с), 0 failed/skipped |
| UNIT | PASS | 0 | **5671**: 5575 passed, 0 failed/error, 96 skipped |
| SUMMARY | PASS | 0 | `ok=true`; required 9/9; 0 failure/error |
| CI | **FAIL** | 1 | run 53138448476: Ruff 1 новое SIM102; остальные шаги success |
| CONTRACT | **FAIL** | 1 | LINKS/STANDALONE/PIN/CACHE/WEB PASS; CI FAIL |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **FAIL** | 1 | подтверждённый дефект CI (Ruff) |

**FOCUS (16 случаев, 5 файлов):** `test_panel` — 6 (5 схем ссылок + отказ при ошибке
второй строки), `test_vpn_ui_window` — 3 (standalone, standalone_pending,
vpn_restoring), `test_cli_commands` — 2 (pin/unpin при отказе события), `test_store` — 4
(DNS-писатели под блокировкой, сериализация кэша подписки, восстановление пары при отказе
метаданных, чтение `saved_at` без записи), `test_freepool_sources` — 1 (параллельное
рукопожатие и журнал байтов).

**REGRESSION (97 случаев, 13 файлов; 47 A31-P1.4 + 33 упаковки + 17 взаимодействия):**
| Файл | Случаев |
| --- | --- |
| `test_acceptance_gate` | 20 |
| `test_release_provenance` | 21 |
| `test_release_ci_summary` | 6 |
| `test_build_release` | 33 |
| `test_panel` | 5 |
| `test_cli_commands` | 2 |
| `test_engine` | 2 |
| `test_store` | 3 |
| `test_vpn_ui_window` | 1 |
| `test_freepool_cancel` | 1 |
| `test_freepool_background` | 1 |
| `test_freepool_sources` | 1 |
| `test_freepool_candidates` | 1 |

**UNIT (7 групп):** `unit` 5451 (5355 passed, 96 skipped); `test_gui_poll` 12;
`test_gui_qt` 58; `test_vpn_ui_dashboard` 93; `test_vpn_ui_map_visibility` 1;
`test_vpn_ui_sidebar` 44; `test_vpn_ui_window` 12. Итого 5671 (5575 passed, 96 skipped,
0 failed/error); unit-набор 5592,24 с (1:33:12). Покрытие VM: строки
**44 920/50 591 = 88,79%** (цель 85%), ветви **14 408/17 326 = 83,16%** (цель 80%).
`SUMMARY`: required 9/9 passed (2/2, 3/3, 1/1, 4/4, 4/4, 1/1, 2/2, 1/1, 1/1), `ok=true`.
Пропуски (96): 46 — нет `XGW_XRAY_BIN`, 27 — root/nft/dnsmasq/systemd-изоляция,
10 — Xray/Sing-box/root, 13 — `qemu-img`.

## GitHub Actions (раздел E)

- **Запуск:** готового запуска для SHA кандидата не было; после остановки VM выполнен
  **один** `workflow_dispatch` workflow `unit.yml` на ветке
  `codex/a31-standalone-cache-20270101` (tip = `518cf4ce…`).
- **Run:** `53138448476`, `Unit and Qt`, event `workflow_dispatch`, status `completed`,
  **conclusion `failure`**, создан `2027-01-01T12:28:22Z`, job
  `Ubuntu 24.04 · Python 3.12` — `12:28:27–12:35:50Z`.
  URL: https://github.com/1521572-lang/xgw/actions/runs/53138448476
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ❌**,
  Check panel reads ✅, Check zapret2 panel refresh ✅, Run unit and GUI tests with
  coverage ✅, Upload JUnit and coverage ✅.
- **Ruff (единственная причина failure):** `ruff check src vpn_ui tests` — **1 ошибка**:
  `SIM102 Use a single if statement instead of nested if statements` —
  `vpn_ui/xgw/backend.py:22:9`, «Use a single `if` statement instead of nested `if`
  statements»; не fixable. Замечание **новое**: у родителя (`dff423ce…`, run 53123434358)
  Ruff был чист (0); остаток от трёх прежних замечаний — 0. В `GuardedApiClient.act`
  появился вложенный `if self.bridge is not None: if self.bridge.stale or (...)` вместо
  одного условия; именно он даёт `SIM102`.
- **Unit/GUI/coverage в CI (успешно):** unit 5355 passed + 96 skipped (5451); GUI
  12/58/93/1/44/12; всего **5575 passed, 96 skipped, 0 failed/error (5671)**;
  `LINE_COVERAGE_COUNTS=44901/50591` (**88,75%**), `BRANCH_COVERAGE_COUNTS=14400/17326`
  (**83,11%**); оба выше порогов. Отличие от VM (44 920/50 591 и 14 408/17 326) —
  19 строк и 8 ветвей из-за платформы runner; на вывод о порогах не влияет.
- **Артефакт:** `xgw-unit-results`, ID `18401831150`, 370 619 Б, 9 файлов; скачан и
  сверен (`junit.xml`: 5575 passed/96 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `58650fe7448e7321bd74c3fc2a7c6e200677d8ea046f90079980e31e408df6c3` |
| `junit-test_gui_poll.xml` | `b1acef8ff2a5806cdd64589a7731747d7d32de8cbb37285f980f3853abaae8b2` |
| `junit-test_gui_qt.xml` | `117f29e422397e7cc5fd6a0e27027e5657b6f10a1a953f4833f2f1f1b178778c` |
| `junit-test_vpn_ui_dashboard.xml` | `d577a9069c3f8e20ffbbfcf9b47a390893174506c6b586261ab6ac129a721809` |
| `junit-test_vpn_ui_map_visibility.xml` | `429213d2c25bc89b330b3cb548188e30e64c4ebe84d4d81e269d65780b747cd1` |
| `junit-test_vpn_ui_sidebar.xml` | `1159e8955528124c40d14d8e1f7fa899e5d4bbc1f74821a1bfd01ee815e24189` |
| `junit-test_vpn_ui_window.xml` | `7e19a5572a546326d641d97a19fb4029e1ac995895d8b1649b9682ea9d7f8807` |
| `junit-unit.xml` | `60d9146baef52c6091b3b15fca5ec591cb99cf39119853ddf8c6e5355243a64e` |
| `junit.xml` | `8d65ddb9f5555664b42c30a6dca2329c6edbc3a9b48968f9ed5ad8abf2f8fc58` |

## Критерии A31-P2.1 (пункты 1–4)

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **LINKS** | **PASS** | FOCUS: panel принимает tuic, anytls, wireguard, wg и socks по отдельности (5 схем + отказ при ошибке второй строки = 6 случаев); дубликат и отсутствие исходной ссылки в состоянии проверены; REGRESSION: 5 случаев test_panel, включая добавление/удаление ссылок и конкурентную правку |
| **STANDALONE** | **PASS** | FOCUS: 3 случая standalone/standalone_pending/vpn_restoring; выбор сервера и пять разделов заблокированы, статистика доступна, старый диалог не обходит запрет POST (GuardedApiClient), возврат только с актуальной ревизией/can_off кроме restoring и активной проверки, отмена только текущего задания; REGRESSION: test_standalone_status_tracks_the_confirmed_route; в UNIT группа test_vpn_ui_window — 12 случаев |
| **PIN** | **PASS** | FOCUS: 2 случая pin/unpin с намеренным отказом вставки события в SQLite — метаданные и журнал откатываются; штатная запись и событие сохраняются вместе; вызовы ядра подменены; REGRESSION: test_pin_and_unpin и test_pin_api_error |
| **CACHE** | **PASS** | FOCUS: 4 случая test_store (DNS-писатели читают состояние под блокировкой; подписка сохраняется/читается/удаляется под одной блокировкой; пара восстанавливается при отказе записи метаданных; saved_at читается без записи) и 1 freepool_sources (параллельное рукопожатие и журнал байтов); REGRESSION: 3 test_store, 2 test_engine, 4 freepool-случая, включая отмену с трафиком и пустой каталог без создания файлов |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13 (Node 18.19.1, 0 fail/skip); CI шаги Check panel reads и Check zapret2 panel refresh — success |
| **CI** | **FAIL** | Run 53138448476 (workflow_dispatch, codex/a31-standalone-cache-20270101, полный SHA 518cf4ce...) — failure: Ruff 0.17.5 нашёл 1 новое замечание SIM102 в vpn_ui/xgw/backend.py:22:9 (вложенный if в GuardedApiClient.act); остальные шаги (install/checkout, оба Node, unit+coverage, upload artifact) — success; у родителя 0 (run 53123434358). Остаток: 0; новых: 1 |

**A31-P2.1.5 (изоляция запуска ядер FreePool): NOT_RUN** — отдельная проверка по
карточке; в этот проход не входит.

## Выходы и SHUTDOWN

- **21 выход + `SHA256SUMS`** (21 строка, префикс `./`, SHA-256 `4560ba6e…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=6175`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `STC_INNER_RC=0`,
  `STC_END_UTC=12:24:43Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок команд и кода не было; VM-лимит 10800 с, фактически
  6175 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе. CI-лог и
  артефакт сохранены приватно; сырые журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM и один запуск GitHub Actions; рабочий шлюз, Tailscale,
VPN, Android и внешняя сеть не затрагивались. `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Установка R6 и переход на другой кандидат согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (109), `INPUTS=PASS` (3), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`FOCUS=PASS` 16/16, `REGRESSION=PASS` 97/97, `UNIT=PASS` 5575/5671 (96 skip),
`SUMMARY=PASS` (`ok=true`, required 9/9), `CI=FAIL` (run 53138448476: Ruff 1 новое
`SIM102` в `vpn_ui/xgw/backend.py:22:9`, 0 остатков), `CONTRACT=FAIL`
(LINKS/STANDALONE/PIN/CACHE/WEB PASS; CI FAIL), `SHUTDOWN=PASS`, **`OVERALL=FAIL`**.
Функциональные пункты 1–4 A31-P2.1 и покрытие подтверждены, но обязательный Ruff 0.17.5
в Actions нашёл новое замечание `SIM102` в новом коде `GuardedApiClient.act`; требуется 0
замечаний. A31-P2.1.5 — NOT_RUN.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `87ca4e648a258d6f00a4a6584f52672600ab304bb71bb8d4cdb9440f7b47c1b2` |
| `parent.tar` | `08dcd40ac652f93c0a0f3640e371ccce03c8c7ec9ebca5e2410cb6eb626e1df4` |
| `files` | `560601b09763a3d27036a4543a11c4495efc853f8d7f81caec0a20e0e6808e63` |

## Порядок строк SHA256SUMS (21 выход, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `efc5ccda8599cf9142328d04e887e40f1398d13841d8aa1dd0c8469df855b5d3` |
| 2 | `./LINT.log` | `855c3ea14507594d72719d537a7d4ed3f7b0e9bc50b6b29db2701b839ef9cb7d` |
| 3 | `./LINT_DIFF.log` | `855c3ea14507594d72719d537a7d4ed3f7b0e9bc50b6b29db2701b839ef9cb7d` |
| 4 | `./REGRESSION.log` | `3cdfe6eae52ce8bb3b67e9948f57e4968a540da148608d311499eee8a30f301f` |
| 5 | `./SUMMARY.log` | `0da8fae0778c2cc60732786ff4668cc184064163cbd54291f9e206af8c14e485` |
| 6 | `./UNIT.log` | `c643788972711ca50d0b82341cdd9eecec84714c8500b8ee1fa2616a9a2d6b6e` |
| 7 | `./WEB_READS.log` | `6c1b126f18b3998a8cfb8d605fd46c9efd831539f72a65edc9e0d61750017690` |
| 8 | `./WEB_REFRESH.log` | `356691b7b0dff20b40843fbf2f00eb9a4dbf51b04b0321aec0df5732a333232c` |
| 9 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 10 | `./focus.xml` | `0639af4fa67321a2e808e0066f0a10be63b4c5fc4fc63b95a456ca1505a9ef2f` |
| 11 | `./phases` | `b02a37f08590ce0f353d6e795374279b81ec259fbc5be114d31f05ee8f19ec43` |
| 12 | `./regression.xml` | `7c1e274ec24db799eea916c19085050be90764c88f4b2e8dd7f25fb14c66c9d6` |
| 13 | `./unit/coverage.xml` | `038b344fd30fdf6108fe541954d97db0404ec34d99a8e93aa77b1049c10491f8` |
| 14 | `./unit/junit-test_gui_poll.xml` | `c6d9699b665435ace75c8aa0f18b3544c4f6617acacc376a13682f78b95dfdae` |
| 15 | `./unit/junit-test_gui_qt.xml` | `77c4feef4de904d9d50769c261eb4d8cbff6fb8018e1a6175936ccc6f78dca24` |
| 16 | `./unit/junit-test_vpn_ui_dashboard.xml` | `cdb63c430bf4b8e8f3f5e4fdcf71ebbab47122d3da1f0c3ac61c28c92addd47f` |
| 17 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `903abfdf76fca1d8ffd76807e1d86bbccd73f9e6c2549a7c178676cdae6e8287` |
| 18 | `./unit/junit-test_vpn_ui_sidebar.xml` | `4b4896fe9fbfa256144281cebd629c9681c78e226daaa5bc3fc7076ea2ffb6ca` |
| 19 | `./unit/junit-test_vpn_ui_window.xml` | `28117a743e8aacfab71ddc24c3297237aa50f47ed7172e0f273a5456af372d5a` |
| 20 | `./unit/junit-unit.xml` | `2040d7cb422bce3c0984cfdf2047d5c0c0446473473d062219b2fdb7412d24b6` |
| 21 | `./unit/junit.xml` | `379cb93bf61f7ae65a041769bf4c2861ade16305f945702e6d7110c48e71602e` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `4560ba6e26df1ffa2eb7b9359c4b9879abdf533e6998547e484c30c8bb9d654b` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `367d9cef18002dc33e7726a6033028254b70888982f3a0a54b32cc4bcc90ba2b` / `4feb4114afafea623be507630c7fbaca165eea6113262cf86f7bd69c67a163fd` / `c8925ae4bd430d7799fd7d1686f4c44a07e56701f18a70ad108d836c9f7c244f` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `5a5d6e94b22dc6cd34938d8069d043afdbf7f37f0d7dff8374888542c62eac34` / `0cb25558ed2248f9752557709401197d62a421f3b98d89c249b0b0e187a9093d` / `93c5e8ca8056ca857f9083bfa5ba621d71b5627318bd2390e3e283dc9044de78` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` / `ci-ruff.json` | `1a995dfc6d27352542d6ec3327f9dc474c96052f216e53f1f04efd5f35dc0985` / `9c52487ecd4c86306d0d05d60919e2df21461a0f874fb907c674eb639ab15366` / `82915f161849cc959b45ff574d4609321fc0d559577f74ae40df384b173a751e` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт MD / JSON | `c490a06999260b5fbf4b71e1ccb07135a4356db527787d3fe874a6369688918c` / `1958265dfd5b7a1886d307be824e0febb4d1c22288dd5bbf875635dd64e081bd` |

## Изменённые файлы (15)

```
src/xgw/actions.py
src/xgw/freepool/pool.py
src/xgw/freepool/store.py
src/xgw/gui/pages.py
src/xgw/gui/zapret2.py
src/xgw/managed.py
src/xgw/store.py
src/xgw/watch/panel.py
tests/test_cli_commands.py
tests/test_freepool_sources.py
tests/test_panel.py
tests/test_store.py
tests/test_vpn_ui_window.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/tools_window.py
```
