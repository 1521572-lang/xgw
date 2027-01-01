# ThinkCentre · P2 · Аудит 31 декабря · Волна 4 · Сохранение темы встроенного Qt и сверка версий по A31-P2.2 (итог: PASS)

**Итог: PASS (VM — PASS, GitHub Actions — PASS).** A31-P2.2 подтверждён по трём
направлениям: **версии** (README «Требования»: Xray 26.11.9, sing-box 1.14.7, проверенные
SHA-256 для 1.14.9 amd64/arm64, nfqws2 v1.0.9; команды обновления, Android, историческая
таблица сохранены), **очистка** (удалены `paths.InstanceLock`, `logs.TAIL_BYTES`,
`parsers.convert.copy_spec`, `cost.MANUAL`; метка `manual` осталась только как подпись
источника отдельных ссылок), **встроенная тема** (меню «Тема», ровно одна отметка,
`XGW/Desktop` → `appearance/theme`, сохранение dark/light/system и восстановление после
переоткрытия, светлый fallback при отсутствии/неверном значении, системная тема через
`styleHints().colorScheme()` или исходную палитру; общий ключ с Proton и треем, приоритет
`--theme`, `--set-default builtin`). VM: **FOCUS 6/6** в 2 файлах, **REGRESSION 141/141**
в 17 файлах, **WEB_READS 46/46**, **WEB_REFRESH 13/13**, **UNIT 5607 passed + 96 skipped**
(5703; +6 к родителю 5601/96), **SUMMARY ok=true** (9/9), покрытие VM **88,91% строк**
(44 989/50 601) и **83,21% ветвей** (14 422/17 332). `LINT`/`LINT_DIFF` в VM — **BLOCKED**
(`ruff` отсутствует), что допускается при чистом Ruff в Actions. GitHub Actions run
**53189983486** (`workflow_dispatch`, полный SHA `6cd6d8fa…`) — **success**: Ruff 0.17.5
«All checks passed!» (**0** замечаний), оба Node-шага, unit+coverage (5607+96;
44 978/50 601 = **88,89%** строк, 14 418/17 332 = **83,19%** ветвей), артефакт
`xgw-unit-results` (ID 18422715342, 369 700 Б, 9 файлов). Шесть критериев пройдены;
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p2-a31-builtin-theme-2027-01-01-6cd6d8fa` |
| task_sha / task_sha256 | `ca5ed7abe41d941d3cfbd4f691980483967972a8` / `9cb6cebdec7c54454530f41a922c3c0a341365b26e940df483efcbdd77e7ffca` |
| candidate / candidate_sha | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| parent / isolation / standalone | `d315735e…` / `87912b60…` / `518cf4ce…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-builtin-theme-20270101` / `66c53253f9fea017d69ea6094945dcd9a1ea98fd3751d430413fa0ae515e2690` |
| docs_head | `cf7cb860e40aad0c8aaf2cf4647b079eb539490c` |
| previous_report | `0fc4b219cd4a896b0fc527b508b32f0299922edf`; MD `bd2d8fb1…`, JSON `e1009a8e…` |
| CI run | `53189983486`, `workflow_dispatch`, `codex/a31-builtin-theme-20270101`, создан `19:45:28Z`, завершён `19:51:48Z`, **success** |
| Время | `started_at_utc=2027-01-01T17:52:40Z`; VM `17:53:44–19:44:53Z` (6669 с = 1 ч 51 мин 09 с); гость `17:54:57–19:44:41Z`; CI dispatch `19:45:27Z`; `finished_at_utc=2027-01-01T19:57:45Z` |

## Тринадцать коммитов (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| parent | `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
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

## A/B: привязка, источники, входы

- **PIN=PASS:** задача `ca5ed7ab…` с родителем `0fc4b219…`; `task^^`=`b435e1ed…`,
  `task^^^`=`f029486a…`; кандидат `6cd6d8fa…` от `d315735e…`, изоляция FreePool
  `87912b60…`, первые изменения панели/Qt/кэшей `518cf4ce…`, принятый A31-P1.4
  `88c6569f…`, предыдущий Ruff `dff423ce…`, первый CI `c77d96f1…`, исправления A31-P1.2
  `06f661de…`, панель `071472cf…`, Android `7e48111c…`, первая волна `c0c2a53c…`,
  основа `8bc9b21a…`, цель `30bff0ad…`; бандл `66c53253…` проверен; ссылки
  builtin-theme/freepool-isolation/standalone-fix/standalone/ruff-fix/ruff/CI/reads-fix/
  reads/Android/волны 1/main/integration/документации совпали; изменены **12 путей**:
  `README.md`, `src/xgw/cost.py`, `src/xgw/gui/app.py`, `src/xgw/gui/theme.py`,
  `src/xgw/gui/window.py`, `src/xgw/logs.py`, `src/xgw/parsers/convert.py`,
  `src/xgw/paths.py`, `tests/test_cores.py`, `tests/test_gui_qt.py`,
  `vpn_ui/main_xgw.py`, `vpn_ui/xgw/window.py`; `pyproject.toml`, `unit.yml`,
  `tests/requirements-ci.txt` не менялись.
- **SOURCES=PASS (159 строк, SHA-256 `6c5b4dda…`):** сверены 12 файлов кандидата,
  12 родителя, по 10 `isolation`/`standalone`/`accepted`/`ruff_base`/`ci`, по 8 `fix`/
  `reads`/`android`/`first`/`base`/`target`, по 5 `previous-report`/`previous-task`,
  документация.
- **INPUTS=PASS (3 входа):** `candidate.tar` `0ab4af71…`, `parent.tar` `a94720a5…`,
  `files` `d2224dd6…`; `inputs.sha256` `de26c028…`, `sources.sha256` `6c5b4dda…`;
  `ancestry.txt` — `0	1`…`0	12`, SHA-256 `08596966…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## Критерии A31-P2.2

### VERSIONS — PASS

- README «Требования»: Xray **26.11.9**, базовый sing-box **1.14.7**, закреплённые
  SHA-256 архивов **1.14.9** для Linux amd64 и arm64, nfqws2 **v1.0.9**; историческая
  таблица сохраняет 26.10.21/1.14.3; команды `update-xray`/`update-singbox`, шаг установки
  и Android-сборка (Xray 26.11.9) согласованы с `config.py`, `install.py`,
  `sbcore/binary.py`, `xraycore/binary.py`, `android/app/build.gradle.kts`.
- FOCUS-тест `test_readme_tracks_the_base_versions_and_the_reviewed_singbox_archive`
  прошёл: сверяет README с `config.XRAY_VERSION`, `config.SINGBOX_VERSION`,
  `sbbinary.REVIEWED_SHA256["1.14.9"]` (linux64 + linux-aarch64), `zapret2_bundle.VERSION`
  и строками команд/Android. `test_the_pinned_singbox_hash_belongs_to_its_own_version_only`
  и `test_managed_lua_pins_match_the_build_inputs` прошли в REGRESSION.
- `[xray] version` сохранён для чтения старых конфигураций и не выбирает произвольный
  выпуск (код + README); переход на 1.14.9 — отдельное окно.

### CLEANUP — PASS

- В дереве кандидата `git grep` по `src`, `vpn_ui`, `tests`, `packaging`, `docs/helpers`,
  `README.md` не находит `InstanceLock`, `TAIL_BYTES`, `copy_spec` (0 вхождений);
  `cost.MANUAL` удалён (в `cost.py` его нет).
- Метка `manual` осталась только как подпись источника отдельных ссылок в
  `watch/panel.py`, `gui/listing.py`, `ui/app.js` — это не `cost.MANUAL`.
- Связанные регрессии прошли: `file_lock` 4, журналы 3, стоимость 2, преобразования 8,
  опрос Qt 12.

### BUILTIN — PASS

- Путь `xgw gui --builtin` → `gui_app.main(builtin=True)` → `MainWindow`; в меню «Тема»
  `QActionGroup` с ровно одной отмеченной темой; выбор применяет палитру и перерисовывает
  значки, сохраняя текущую страницу.
- Ключ `QSettings("XGW", "Desktop")` → `appearance/theme`; значения `dark`, `light`,
  `system`; после закрытия и нового открытия выбор и палитра восстанавливаются; `None` и
  неверное значение открывают светлую тему (2 случая).
- Системная тема: `QGuiApplication.styleHints().colorScheme()` при наличии (Qt ≥ 6.5),
  иначе исходная палитра окна (`window().color().lightness() < 128`); в VM Qt **6.4.2**
  атрибута `colorScheme` нет — используется запасной путь; в тестах `system_theme`
  подменяется на dark/light для проверки смены палитры между запусками.
- FOCUS: `test_builtin_theme_survives_reopen[dark|light|system]` (3),
  `test_builtin_theme_uses_light_without_a_valid_preference[None|invalid]` (2),
  README (1) — **6/6**.

### SHARED — PASS

- Общий ключ `XGW/Desktop` → `appearance/theme` читают/пишут: встроенное окно
  (`gui/window.py`), Proton-окно (`vpn_ui/main_xgw.py` через `theme.desktop_choice`,
  по умолчанию `dark`), трей (`trayapp.show_quick` читает ключ; `system` → палитра).
- Явный `--theme` имеет приоритет над сохранённым; `--set-default builtin` записывает
  `gui-backend` и выбирает встроенное окно; `proton`/`proton-native` сохранены.
- Совместимость подтверждена кодом и регрессиями: `test_tray_quick_primary_matches_disabled_controls`,
  `test_launcher_default_and_persistent_builtin_rollback`,
  `test_builtin_window_clears_the_previous_snapshot_at_login` и др.

### WEB — PASS

VM WEB_READS 46/46 и WEB_REFRESH 13/13 (Node 18.19.1, 0 fail/skip); CI-шаги
Check panel reads и Check zapret2 panel refresh — success.

### CI — PASS

Run 53189983486 — success; Ruff 0.17.5 — 0 замечаний; unit 5607+96; покрытие
88,89%/83,19%; артефакт 18422715342 (369 700 Б, 9 файлов). У родителя (53172088431)
Ruff также был чист.

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **VERSIONS** | **PASS** | README «Требования»: Xray 26.11.9, sing-box 1.14.7, закреплённые SHA-256 для 1.14.9 (amd64+arm64), nfqws2 v1.0.9, команды update-xray/update-singbox, Android Xray 26.11.9; README-тест (FOCUS) сверяет config.XRAY_VERSION/SINGBOX_VERSION, REVIEWED_SHA256["1.14.9"]={linux64,linux-aarch64}, zapret2_bundle.VERSION=1.0.9 и строки README; исторические версии 26.10.21/1.14.3 сохранены в таблице; [xray] version не выбирает произвольный выпуск (код + тест пина хеша) |
| **CLEANUP** | **PASS** | В дереве кандидата отсутствуют paths.InstanceLock, logs.TAIL_BYTES, parsers.convert.copy_spec и cost.MANUAL (git grep по src/vpn_ui/tests/packaging/docs/helpers/README — 0); метка manual осталась только как источник отдельных ссылок (panel.py, listing.py, ui/app.js) и в тестах; регрессии file_lock (4), журналов (3), стоимости (2), преобразований (8) и опроса Qt (12) прошли |
| **BUILTIN** | **PASS** | xgw gui --builtin → gui_app.main → MainWindow; меню «Тема» с QActionGroup (ровно одна отметка), выбор применяет палитру и перерисовывает значки, сохраняя страницу; XGW/Desktop appearance/theme хранит dark/light/system и восстанавливается после закрытия; None/invalid → светлая; системная тема: QGuiApplication.styleHints().colorScheme() при наличии (Qt ≥6.5), иначе исходная палитра окна (lightness < 128); в VM Qt 6.4.2 — запасной путь. FOCUS: dark/light/system + None/invalid (5 в test_gui_qt) + README (1) |
| **SHARED** | **PASS** | Общий ключ QSettings("XGW","Desktop") appearance/theme: встроенное окно, vpn_ui/main_xgw.py (desktop_choice, по умолчанию dark) и трей (show_quick читает ключ, system → палитра); явный --theme имеет приоритет над сохранённым; --set-default builtin записывает gui-backend и выбирает встроенное окно (proton/proton-native сохранены); совместимость Proton/трея/повторного запуска подтверждена кодом и тестами трея/запуска/встроенного окна |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13 (Node 18.19.1, 0 fail/skip); CI шаги Check panel reads и Check zapret2 panel refresh — success |
| **CI** | **PASS** | Run 53189983486 (workflow_dispatch, codex/a31-builtin-theme-20270101, полный SHA 6cd6d8fa...) — success: все шаги success, Ruff 0.17.5 «All checks passed!» (0 замечаний; у родителя в run 53172088431 также 0), два Node-шага, unit+coverage (5607+96, 88.89%/83.19%) и artifact xgw-unit-results (ID 18422715342, 369700 Б) |

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 159 источников, 3 входа, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| FOCUS | PASS | 0 | **6 passed** в 2 файлах (15,85 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **141 passed** в 17 файлах (179,40 с), 0 failed/skipped |
| UNIT | PASS | 0 | **5703**: 5607 passed, 0 failed/error, 96 skipped |
| SUMMARY | PASS | 0 | `ok=true`; required 9/9; 0 failure/error |
| CI | **PASS** | 0 | run 53189983486 success; Ruff 0 замечаний |
| CONTRACT | **PASS** | 0 | 6/6 критериев |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **PASS** | 0 | все обязательные фазы и критерии |

**FOCUS (6 случаев, 2 файла):** `test_cores` — 1 (README/версии), `test_gui_qt` — 5
(dark/light/system + None/invalid).

**REGRESSION (141 случай, 17 файлов; 108 прежних + 33 новых):**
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
| `test_vpn_ui_window` | 12 |
| `test_gui_poll` | 12 |
| `test_gui_qt` | 6 |
| `test_paths` | 4 |
| `test_ops` | 3 |
| `test_cost` | 2 |
| `test_convert` | 8 |
| `test_cores` | 1 |
| `test_zapret2_bundle` | 1 |

**Расхождение 141 vs 145:** карточка D ожидает 145 = 108 прежних + 37 новых. Команда
раздела C выбирает ровно **141** случай в 17 файлах: в ней нет четырёх одиночных
FreePool-проверок из прежнего блока 108 (`test_cancelled_check_preserves_health_and_counts_bytes`,
`test_summary_uses_one_candidate_snapshot_for_all_counters`,
`test_concurrent_catalog_commit_rejects_an_older_poll_after_the_writer`,
`test_candidates_distinguishes_empty_and_unreadable_cache`). Все четыре прошли в **UNIT**
(проверено по `junit-unit.xml`). Это расхождение ожидания и списка проверок в карточке,
а не дефект кандидата; повторы в UNIT не прибавлялись.

**UNIT (7 групп):** `unit` 5478 (5382 passed, 96 skipped); `test_gui_poll` 12;
`test_gui_qt` 63; `test_vpn_ui_dashboard` 93; `test_vpn_ui_map_visibility` 1;
`test_vpn_ui_sidebar` 44; `test_vpn_ui_window` 12. Итого 5703 (5607 passed, 96 skipped,
0 failed/error); unit-набор 5659,52 с (1:34:19). Покрытие VM: строки
**44 989/50 601 = 88,91%** (цель 85%), ветви **14 422/17 332 = 83,21%** (цель 80%).
`SUMMARY`: required 9/9 passed (2/2, 3/3, 1/1, 4/4, 4/4, 1/1, 2/2, 1/1, 1/1), `ok=true`.
Пропуски (96): 46 — нет `XGW_XRAY_BIN`, 27 — root/nft/dnsmasq/systemd-изоляция,
10 — Xray/Sing-box/root, 13 — `qemu-img`.
Сопоставление с родителем: было 5601/96; добавлено **6** случаев (тема/README), получено
**5607/96** — совпадает с ожиданием; отказов и ошибок нет.

## GitHub Actions (раздел E)

- **Запуск:** готового запуска для SHA кандидата не было; после остановки VM выполнен
  **один** `workflow_dispatch` workflow `unit.yml` на ветке
  `codex/a31-builtin-theme-20270101` (tip = `6cd6d8fa…`).
- **Run:** `53189983486`, `Unit and Qt`, event `workflow_dispatch`, status `completed`,
  **conclusion `success`**, создан `2027-01-01T19:45:28Z`, job
  `Ubuntu 24.04 · Python 3.12` — `19:45:32–19:51:47Z`.
  URL: https://github.com/1521572-lang/xgw/actions/runs/53189983486
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ✅**
  («All checks passed!»), Check panel reads ✅, Check zapret2 panel refresh ✅,
  Run unit and GUI tests with coverage ✅, Upload JUnit and coverage ✅.
- **Ruff:** `ruff check src vpn_ui tests` — **0 ошибок**, 0 fixable; у родителя
  (run 53172088431) также 0; остаток и новые — 0.
- **Unit/GUI/coverage в CI:** unit 5382 passed + 96 skipped (5478); GUI
  12/63/93/1/44/12; всего **5607 passed, 96 skipped, 0 failed/error (5703)**;
  `LINE_COVERAGE_COUNTS=44978/50601` (**88,89%**), `BRANCH_COVERAGE_COUNTS=14418/17332`
  (**83,19%**); оба выше порогов. Отличие от VM (44 989/50 601 и 14 422/17 332) —
  11 строк и 4 ветви из-за платформы runner; на вывод о порогах не влияет.
- **Артефакт:** `xgw-unit-results`, ID `18422715342`, 369 700 Б, 9 файлов; скачан и
  сверен (`junit.xml`: 5607 passed/96 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `b5e96259c01fd90195978fe44191f767882ca68ff091f752be0ae786f46f5386` |
| `junit-test_gui_poll.xml` | `3abb9f5594f39f93c52e02c3edf1328a9fe449d70bac725779915501e08e55f9` |
| `junit-test_gui_qt.xml` | `cc011a44e0cd961717127f85b646f6ce218f0b3e3c31964738d13eeea9905bf3` |
| `junit-test_vpn_ui_dashboard.xml` | `31f94404bc3943bc44cf1b58167b8270c9ec5342e505f265780403becb8ab63d` |
| `junit-test_vpn_ui_map_visibility.xml` | `1ad982827d053b167bda47223aa85fc95322363dc4d2838bbf97378b1044e103` |
| `junit-test_vpn_ui_sidebar.xml` | `89608876958d02e353212aa6d05218fbd57f5f74fb46180dbd7f146ca213d1ff` |
| `junit-test_vpn_ui_window.xml` | `f75b40665b56d8c3f7ddbedc605780d792c0cdeb59607ef6b91660ba96804c3e` |
| `junit-unit.xml` | `521fa04841466e54020bc5d2199792461a23c82797ee83e2d50f5dd7dc0daa00` |
| `junit.xml` | `ef26f9e2731e950edb79073d3f6d851697e0262cde8970a1f1845a1761f82326` |

## Выходы и SHUTDOWN

- **21 выход + `SHA256SUMS`** (21 строка, префикс `./`, SHA-256 `8747f435…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=6669`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `THM_INNER_RC=0`,
  `THM_END_UTC=19:44:41Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок команд и кода не было; VM-лимит 10800 с, фактически
  6669 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе, что карточка
  допускает при чистом Ruff в Actions. CI-лог и артефакт сохранены приватно; сырые
  журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM (offscreen Qt, временный QSettings INI, `-nic none`) и
один запуск GitHub Actions; реальные systemd-службы, ядра, установленный шлюз, рабочий
стол, сеть, Tailscale, VPN и Android не затрагивались. `LIVE_SYSTEMD=NOT_RUN`,
`LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`. `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Установка R6 и переход на другой кандидат согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (159), `INPUTS=PASS` (3), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`FOCUS=PASS` 6/6, `REGRESSION=PASS` 141/141 (17 файлов; расхождение с ожидаемыми 145
объяснено выше), `UNIT=PASS` 5607/5703 (96 skip), `SUMMARY=PASS` (`ok=true`, required
9/9), `CI=PASS` (run 53189983486: Ruff 0, все шаги success, артефакт загружен),
`CONTRACT=PASS` (6/6), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Версии, очистка и встроенная
тема подтверждены; `LIVE_SYSTEMD/LIVE_FREEPOOL/LIVE_SINGBOX` — NOT_RUN.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `0ab4af71e4d0ce70af7c0fcd8813f038ae94ecbd93ca7d049b201c886f11cc84` |
| `parent.tar` | `a94720a5832dafd248a3a12d7dbe266dc0c7cc933860f4cc39de86dcc6849714` |
| `files` | `d2224dd60cd2285e18bed2608f469e740017971b3ffacbf7a2a2ae0a521e4623` |

## Порядок строк SHA256SUMS (21 выход, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `e9448b531473925ce9b6f35b169c245a7a407bb422aab7f29a919b8831763f23` |
| 2 | `./LINT.log` | `5e236ee6fa1f4c81f8178bb7c7ee8f77d3c1f7b1e724cc004c81549183c8aae9` |
| 3 | `./LINT_DIFF.log` | `5e236ee6fa1f4c81f8178bb7c7ee8f77d3c1f7b1e724cc004c81549183c8aae9` |
| 4 | `./REGRESSION.log` | `98155e2fa3c0421c4c9efff439597222661b3dd22dd3da7197c957e7de96b074` |
| 5 | `./SUMMARY.log` | `8f30b781118e9e4a2110aaa4c7934b89837c279aeb2b088935806cad8630b659` |
| 6 | `./UNIT.log` | `e64ca22769cb2e77efaa8776a68b3d60a4b4c545d367ed5315f34162c2d9f401` |
| 7 | `./WEB_READS.log` | `4643b728cab8afdf068e3881d251935f1c916fad87f9ebcf906211750bb9c0e5` |
| 8 | `./WEB_REFRESH.log` | `a100e917413782c3c56ca330deee6e63c960399dc7e8fd71693cc327e9bb92b7` |
| 9 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 10 | `./focus.xml` | `8894645ff06e101116b131351af7b109fee5188a5809c6fcc1582a3b9802d1ba` |
| 11 | `./phases` | `b02a37f08590ce0f353d6e795374279b81ec259fbc5be114d31f05ee8f19ec43` |
| 12 | `./regression.xml` | `90365b50a79c99bdef61d1acd1241b69dd72e0c004963777626630ed59d67e8c` |
| 13 | `./unit/coverage.xml` | `7f19704c8a0478520cf2d243addf6ff0f3a99c1fe0a574de82fc1e7a6ce6ef20` |
| 14 | `./unit/junit-test_gui_poll.xml` | `688ea8546c4f653011036fdb9bcb50bda7a14fe954652d41fc0062ab91a11e4c` |
| 15 | `./unit/junit-test_gui_qt.xml` | `fd0e6f4006892d9e026cf1aebf9d961f9b42c11f40bed07a9d6e93fde6406de8` |
| 16 | `./unit/junit-test_vpn_ui_dashboard.xml` | `76f6495534ce54375069c01d28eea161a2cca027281006d92cc338b0c0d79d74` |
| 17 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `da4360ae2ef0697d18c2c5a864c3f74aa6667c514e33304bdfd3b6b117dc9d8d` |
| 18 | `./unit/junit-test_vpn_ui_sidebar.xml` | `f1fbcebb626d5c1ea35213302e4b04f0b8867562b5ee692e50b660366ea86a1f` |
| 19 | `./unit/junit-test_vpn_ui_window.xml` | `734dc8dc11accd3ae02815a80480bdd0c95dc95fc65a54b81a805623c7acce56` |
| 20 | `./unit/junit-unit.xml` | `8476eaef67a18856f50b1896111a399b1dd7c5a05a80ddae7e82c5ef93e8ade2` |
| 21 | `./unit/junit.xml` | `3e812603512bc4b5b2ec9ac7a437638272a243afce96c453c6b32ed332ccf2d9` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `8747f43564cd48cee752d5fd0f10f9586c8581a10d5afb5f1af2cd64c772836a` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `6c5b4ddac805a810398ba00ac8a675bb551c46c01fe414c652ae9917eaad154b` / `de26c02878f74f5bf4ba4b0c3eb3f5c47de488162d0671641dd2db2823942e9e` / `0859696669b8fc6294c3e1503dea734d523c2ea809120fc584e5bbbc8c65d2b1` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `62e29504c76431f5820706443a0765dc5bc1eeb2927a5ede002c05a7323b13c8` / `4ab721f21475853e7835ff6868479887c534f2cd88f52d377db0d6e03b6b585d` / `0322da173ea317e9efd3c4e64e01e625b2bac62db87cc1e67897107fda1c5cbe` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` | `9678d7451932e949bf01b5c87dc3da86675797fb8ff6b10619cba99120fb43a0` / `6b396af0b48a05bdbde6cfbb2eb529423913670913d1b64536d93bce2345e0f5` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт MD / JSON | `bd2d8fb1aa7bb844acbb9c3e0156e4030e21e1f4e7fd7e13edc2fd715f132b76` / `e1009a8e2934b0be362afd6bd63377da3a0197dde2488e9c1c52cd19109709d0` |

## Изменённые файлы (12)

```
README.md
src/xgw/cost.py
src/xgw/gui/app.py
src/xgw/gui/theme.py
src/xgw/gui/window.py
src/xgw/logs.py
src/xgw/parsers/convert.py
src/xgw/paths.py
tests/test_cores.py
tests/test_gui_qt.py
vpn_ui/main_xgw.py
vpn_ui/xgw/window.py
```
