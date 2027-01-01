# ThinkCentre · P2 · Аудит 31 декабря · Волна 4 · Режим без VPN и проверка Ruff для A31-P2.1 (итог: PASS)

**Итог: PASS (VM — PASS, GitHub Actions — PASS).** Замечание `SIM102` в
`vpn_ui/xgw/backend.py:22:9` устранено: `GuardedApiClient.act` использует одно условие
`bridge is not None and (bridge.stale or (bridge.vpn_paused and not self._can_restore(...)))`;
порядок сохранён — без bridge вызов уходит базовому клиенту, stale блокирует до проверки
возврата, при паузе разрешены только предусмотренный возврат или отмена текущего задания.
VM: **FOCUS 16/16** в 5 файлах, **REGRESSION 108/108** в 13 файлах (47 A31-P1.4, 33
упаковки, 16 взаимодействия, весь `test_vpn_ui_window.py` — 12 случаев), **WEB_READS
46/46**, **WEB_REFRESH 13/13**, **UNIT 5575 passed + 96 skipped** (5671, 0 failed/error),
**SUMMARY ok=true** (9/9), покрытие VM **88,79% строк** (44 919/50 591) и **83,16% ветвей**
(14 406/17 324); `LINT`/`LINT_DIFF` в VM — **BLOCKED** (`ruff` отсутствует), что карточка
допускает при чистом Ruff в Actions. GitHub Actions run **53155627467** (`unit.yml`,
`workflow_dispatch`, полный SHA `87912b60…`) — **success**: Ruff 0.17.5 «All checks
passed!» (**0** замечаний; прежний `SIM102` устранён), оба Node-шага, unit+coverage
(5575 passed + 96 skipped; 44 905/50 591 = **88,76%** строк, 14 400/17 324 = **83,12%**
ветвей), артефакт `xgw-unit-results` (ID 18407658919, 370 596 Б, 9 файлов). Шесть
критериев пройдены; A31-P2.1.5 (изоляция запуска ядер FreePool) — **NOT_RUN** по объёму
карточки.

| Поле | Значение |
| --- | --- |
| job_id | `p2-a31-standalone-cache-fix-2027-01-01-87912b60` |
| task_sha / task_sha256 | `ad0c6e8f0186f3f151763e3ff97ba1ca92342dd6` / `e7c945677c92663de1cc63fd16c84cbb574850e0d16b8d58ee1d258dacfd04c8` |
| candidate / candidate_sha | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` / `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
| parent / accepted / ruff_base | `518cf4ce…` / `88c6569f…` / `dff423ce…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-standalone-cache-fix-20270101` / `3254acaf78ab91f02edd1b450ca1de5bbe7fc95a5c98ebc196eda19a5b5b3cc2` |
| docs_head | `13a0eaa1105eff1fcf7183495e8230a78cdd862e` |
| previous_report | `ee6f78ed8d17da8b7312ad2cad71d2d6613b5758`; MD `c56f4eee…`, JSON `630f4e45…` |
| CI run | `53155627467`, `workflow_dispatch`, `codex/a31-standalone-cache-fix-20270101`, создан `15:01:26Z`, завершён `15:08:21Z`, **success** |
| Время | `started_at_utc=2027-01-01T12:52:40Z`; VM `12:53:01–14:57:32Z` (7471 с = 2 ч 04 мин 31 с); гость `12:55:06–14:57:19Z`; CI dispatch `15:01:25Z`; `finished_at_utc=2027-01-01T15:14:13Z` |

## Одиннадцать коммитов (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
| parent | `518cf4ceb0066239d0c3421487f363e054651466` |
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

- **PIN=PASS:** задача `ad0c6e8f…` с родителем `ee6f78ed…`; `task^^`=`ef5f6042…`,
  `task^^^`=`c3e475ff…`; кандидат `87912b60…` от `518cf4ce…`, принятый A31-P1.4
  `88c6569f…`, предыдущий Ruff `dff423ce…`, первый CI `c77d96f1…`, исправления A31-P1.2
  `06f661de…`, панель `071472cf…`, Android `7e48111c…`, первая волна `c0c2a53c…`,
  основа `8bc9b21a…`, цель `30bff0ad…`; бандл `3254acaf…` проверен; ссылки
  standalone-fix/standalone/ruff-fix/ruff/CI/reads-fix/reads/Android/волны 1/main/
  integration/документации совпали; изменён **1 путь** — `vpn_ui/xgw/backend.py`;
  `pyproject.toml`, `unit.yml`, `tests/requirements-ci.txt`, тесты и прочие файлы не
  менялись.
- **SOURCES=PASS (97 строк, SHA-256 `3d430b1f…`):** сверены 1 файл кандидата, 1 родителя,
  10 `accepted`, 10 `ruff_base`, 10 `ci`, 8 `fix`, 8 `reads`, 8 `android`, 8 `first`,
  8 `base`, 8 `target`, по 5 `previous-report`/`previous-task`, документация.
- **INPUTS=PASS (3 входа):** `candidate.tar` `8e45328c…`, `parent.tar` `87ca4e64…`,
  `files` `b4caaaf1…`; `inputs.sha256` `dcc38884…`, `sources.sha256` `3d430b1f…`;
  `ancestry.txt` — `0	1`…`0	10`, SHA-256 `d691c7a5…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## Исправление

`vpn_ui/xgw/backend.py`: `GuardedApiClient.act` вместо вложенного `if` использует
`bridge = self.bridge` и одно условие
`if bridge is not None and (bridge.stale or (bridge.vpn_paused and not self._can_restore(name, body or {}))):`;
при срабатывании — сообщение, `gateway_changed.emit()` и `False`, иначе `super().act(...)`.
Без bridge вызов проходит в базовый клиент; stale блокирует до проверки возврата; при
паузе `_can_restore` разрешает только возврат с актуальной ревизией и `can_off` (кроме
`vpn_restoring` и активной проверки) либо отмену текущего задания. `SIM102` исчез,
поведение подтверждено 3 случаями FOCUS и всем файлом `test_vpn_ui_window.py` (12 случаев;
в CI — success).

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 97 источников, 3 входа, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| FOCUS | PASS | 0 | **16 passed** в 5 файлах (30,50 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **108 passed** в 13 файлах (226,20 с), 0 failed/skipped |
| UNIT | PASS | 0 | **5671**: 5575 passed, 0 failed/error, 96 skipped |
| SUMMARY | PASS | 0 | `ok=true`; required 9/9; 0 failure/error |
| CI | **PASS** | 0 | run 53155627467 success; Ruff 0 замечаний |
| CONTRACT | **PASS** | 0 | 6/6 критериев |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **PASS** | 0 | все обязательные фазы и критерии |

**FOCUS (16 случаев, 5 файлов):** `test_panel` — 6 (5 схем ссылок + отказ при ошибке
второй строки), `test_vpn_ui_window` — 3 (standalone, standalone_pending,
vpn_restoring), `test_cli_commands` — 2 (pin/unpin при отказе события), `test_store` — 4
(DNS-писатели под блокировкой, сериализация кэша подписки, восстановление пары при отказе
метаданных, чтение `saved_at` без записи), `test_freepool_sources` — 1 (параллельное
рукопожатие и журнал байтов).

**REGRESSION (108 случаев, 13 файлов; 47 A31-P1.4 + 33 упаковки + 16 взаимодействия +
12 полного файла окна):**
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
| `test_freepool_cancel` | 1 |
| `test_freepool_background` | 1 |
| `test_freepool_sources` | 1 |
| `test_freepool_candidates` | 1 |

**UNIT (7 групп):** `unit` 5451 (5355 passed, 96 skipped); `test_gui_poll` 12;
`test_gui_qt` 58; `test_vpn_ui_dashboard` 93; `test_vpn_ui_map_visibility` 1;
`test_vpn_ui_sidebar` 44; `test_vpn_ui_window` 12. Итого 5671 (5575 passed, 96 skipped,
0 failed/error); unit-набор 6498,34 с (1:48:18). Покрытие VM: строки
**44 919/50 591 = 88,79%** (цель 85%), ветви **14 406/17 324 = 83,16%** (цель 80%).
`SUMMARY`: required 9/9 passed (2/2, 3/3, 1/1, 4/4, 4/4, 1/1, 2/2, 1/1, 1/1), `ok=true`.
Пропуски (96): 46 — нет `XGW_XRAY_BIN`, 27 — root/nft/dnsmasq/systemd-изоляция,
10 — Xray/Sing-box/root, 13 — `qemu-img`.
Сопоставление с предыдущим прогоном: те же 5575 прошедших и 96 пропусков; добавлены
11 регрессионных случаев (`test_vpn_ui_window.py` — 12 вместо 1), все прошли.

## GitHub Actions (раздел E)

- **Запуск:** готового запуска для SHA кандидата не было; после остановки VM выполнен
  **один** `workflow_dispatch` workflow `unit.yml` на ветке
  `codex/a31-standalone-cache-fix-20270101` (tip = `87912b60…`).
- **Run:** `53155627467`, `Unit and Qt`, event `workflow_dispatch`, status `completed`,
  **conclusion `success`**, создан `2027-01-01T15:01:26Z`, job
  `Ubuntu 24.04 · Python 3.12` — `15:01:31–15:08:21Z`.
  URL: https://github.com/1521572-lang/xgw/actions/runs/53155627467
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ✅**
  («All checks passed!»), Check panel reads ✅, Check zapret2 panel refresh ✅,
  Run unit and GUI tests with coverage ✅, Upload JUnit and coverage ✅.
- **Ruff:** `ruff check src vpn_ui tests` — **0 ошибок**, 0 fixable. Прежний `SIM102`
  в `vpn_ui/xgw/backend.py:22:9` (run 53138448476) устранён; новых и остаточных нет;
  у принятого A31-P1.4 (`53123434358`) также 0.
- **Unit/GUI/coverage в CI:** unit 5355 passed + 96 skipped (5451); GUI
  12/58/93/1/44/12; всего **5575 passed, 96 skipped, 0 failed/error (5671)**;
  `LINE_COVERAGE_COUNTS=44905/50591` (**88,76%**), `BRANCH_COVERAGE_COUNTS=14400/17324`
  (**83,12%**); оба выше порогов. Отличие от VM (44 919/50 591 и 14 406/17 324) —
  14 строк и 6 ветвей из-за платформы runner; на вывод о порогах не влияет.
- **Артефакт:** `xgw-unit-results`, ID `18407658919`, 370 596 Б, 9 файлов; скачан и
  сверен (`junit.xml`: 5575 passed/96 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `8c0270dcfd803f86fb64177f87c1a07b09afdc70d3be4f48744f058c8e28e0ee` |
| `junit-test_gui_poll.xml` | `d0178df6bf9fcfa2d9ac8802740063b713985acd3985722d9afef0e3d7a3f4ce` |
| `junit-test_gui_qt.xml` | `afe8671c9cb55757e9e6ecb05aa48a3d88cec41b5af6230d31e036b2f63e3314` |
| `junit-test_vpn_ui_dashboard.xml` | `20d47781e73401b47af0625a0cbb0ae3c1e8966bae53f5a6df1c8169bf7f8be3` |
| `junit-test_vpn_ui_map_visibility.xml` | `a6ad747833afff61f50ef2fcb23b380a27c391078a62e17abf9f28134b5f831c` |
| `junit-test_vpn_ui_sidebar.xml` | `1165e3eae6f7abbe11df5ed2c42c6ef1704310c0c40c1b99d2f4a087cbe6f42b` |
| `junit-test_vpn_ui_window.xml` | `a2cf55de108f8af7bfea09924e66f882860d52971bfd75b37d6900d6f939ad9a` |
| `junit-unit.xml` | `7aceb355b76620385333df45d97dd6e9cc0399e1c49d36f4c5802c641d9b2144` |
| `junit.xml` | `a178fa687ef4d43e2bdff5e5e2868f5cb22ffc664c5d5cc56ac6d3f6afb03e14` |

## Критерии A31-P2.1 (пункты 1–4)

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **LINKS** | **PASS** | FOCUS: panel принимает tuic, anytls, wireguard, wg и socks по отдельности (5 схем + отказ при ошибке второй строки = 6 случаев); дубликат и отсутствие исходной ссылки в состоянии проверены; REGRESSION: 5 случаев test_panel, включая добавление/удаление ссылок, подписку и конкурентную правку |
| **STANDALONE** | **PASS** | FOCUS: 3 случая standalone/standalone_pending/vpn_restoring; REGRESSION: весь файл test_vpn_ui_window.py — 12 случаев. Выбор сервера и пять разделов заблокированы, статистика доступна, старый диалог не обходит запрет POST. В GuardedApiClient.act порядок сохранён: без bridge — базовый клиент; stale блокирует до проверки возврата; при паузе разрешены только предусмотренный возврат (актуальная ревизия + can_off, кроме vpn_restoring и активной проверки) или отмена текущего задания; после подтверждения VPN управление возвращается |
| **PIN** | **PASS** | FOCUS: 2 случая pin/unpin с намеренным отказом вставки события в SQLite — метаданные и журнал откатываются; штатная запись и событие сохраняются вместе; вызовы ядра подменены; REGRESSION: test_pin_and_unpin и test_pin_api_error |
| **CACHE** | **PASS** | FOCUS: 4 случая test_store (DNS-писатели читают состояние под блокировкой; подписка сохраняется/читается/удаляется под одной блокировкой; пара восстанавливается при отказе записи метаданных; saved_at читается без записи) и 1 freepool_sources (параллельное рукопожатие и журнал байтов); REGRESSION: 3 test_store, 2 test_engine, 4 freepool-случая (отмена с трафиком, пустой каталог без создания файлов, снимок кандидатов, конкурентный каталог) |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13 (Node 18.19.1, 0 fail/skip); CI шаги Check panel reads и Check zapret2 panel refresh — success |
| **CI** | **PASS** | Run 53155627467 (workflow_dispatch, codex/a31-standalone-cache-fix-20270101, полный SHA 87912b60...) — success: все шаги success, Ruff 0.17.5 «All checks passed!» (0 замечаний; SIM102 в backend.py:22:9 устранён, было 1 у родителя в run 53138448476), два Node-шага, unit+coverage (5575+96, 88.76%/83.12%) и artifact xgw-unit-results (ID 18407658919, 370596 Б) |

**A31-P2.1.5 (изоляция запуска ядер FreePool): NOT_RUN** — отдельная проверка по
карточке; в этот проход не входит.

## Выходы и SHUTDOWN

- **21 выход + `SHA256SUMS`** (21 строка, префикс `./`, SHA-256 `a635454b…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=7471`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `SFC_INNER_RC=0`,
  `SFC_END_UTC=14:57:19Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок команд и кода не было; VM-лимит 10800 с, фактически
  7471 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе, что карточка
  допускает при чистом Ruff в Actions. CI-лог и артефакт сохранены приватно; сырые
  журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM и один запуск GitHub Actions; рабочий шлюз, Tailscale,
VPN, Android и внешняя сеть не затрагивались. `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Установка R6 и переход на другой кандидат согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (97), `INPUTS=PASS` (3), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`FOCUS=PASS` 16/16, `REGRESSION=PASS` 108/108, `UNIT=PASS` 5575/5671 (96 skip),
`SUMMARY=PASS` (`ok=true`, required 9/9), `CI=PASS` (run 53155627467: Ruff 0, все шаги
success, артефакт загружен), `CONTRACT=PASS` (6/6), `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
`SIM102` в `backend.py` устранён, поведение блокировки POST подтверждено; A31-P2.1.5 —
NOT_RUN.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `8e45328c89ec2d94e26a7ec21b7eb1dcd4d3910480d117f4f8fc129a1357ac72` |
| `parent.tar` | `87ca4e648a258d6f00a4a6584f52672600ab304bb71bb8d4cdb9440f7b47c1b2` |
| `files` | `b4caaaf1480654e9d61248a8d5a690a9070974b44f86d1dec8423c75a7e6c442` |

## Порядок строк SHA256SUMS (21 выход, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `ad5c83f464a4a74f6e2de268764e3a56ca7869a23e70ce8fa94c1c23125b3520` |
| 2 | `./LINT.log` | `855c3ea14507594d72719d537a7d4ed3f7b0e9bc50b6b29db2701b839ef9cb7d` |
| 3 | `./LINT_DIFF.log` | `855c3ea14507594d72719d537a7d4ed3f7b0e9bc50b6b29db2701b839ef9cb7d` |
| 4 | `./REGRESSION.log` | `a7ddbe8f86edfbedbed479caefb42a8c898d1ca92d7d42892be1921df2fc8263` |
| 5 | `./SUMMARY.log` | `76da9f9895521cc80560623ab601cf967811870e82610328b9ac5c2364908be6` |
| 6 | `./UNIT.log` | `3fa3b7dc13a1fba6eb8003b0fd790ae8ffbef75b69feb6b25ac4892a09e9ea4b` |
| 7 | `./WEB_READS.log` | `e9d2776efaadb5ce1dc7a1fa7d4d8cd4b00389792a3f56d6da2c51058545faea` |
| 8 | `./WEB_REFRESH.log` | `f23af279321851eea19f48779013ccc7c4ddff458bf4220a87e6c7f8e26fc16f` |
| 9 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 10 | `./focus.xml` | `45ff8ca35ff3232e49be8befddf9f518053a85e46f2e3ab3fb87872f3d6a3256` |
| 11 | `./phases` | `b02a37f08590ce0f353d6e795374279b81ec259fbc5be114d31f05ee8f19ec43` |
| 12 | `./regression.xml` | `4e89c81c3fff0fb527ef6630bf3dd39281c36f07e71e28d31315e29b26d1bb9c` |
| 13 | `./unit/coverage.xml` | `03399d2bad21bec2381817cd59b1f2782df9cb75c55878ee7edc386dcecc0957` |
| 14 | `./unit/junit-test_gui_poll.xml` | `3c79e20642411e933919c71de7fb20a0fda765d5fe422eb370e68cb6444d4b25` |
| 15 | `./unit/junit-test_gui_qt.xml` | `5a185be042539b1c69a7cc88307648758dd431a34f0ce559b4036ae897a8b628` |
| 16 | `./unit/junit-test_vpn_ui_dashboard.xml` | `1d5a37ba453cb08afa1f106311ed2447667d57737d3a1aaa71a1a2f9047259bf` |
| 17 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `c101e9078c9d6aa34820c5248ab70acd0ea1a5ce1abdaaa083603a9f07598d71` |
| 18 | `./unit/junit-test_vpn_ui_sidebar.xml` | `b9cad696dcbfb6676257483dd64e309b0c58de6cb9cf6b4102f059c94076a573` |
| 19 | `./unit/junit-test_vpn_ui_window.xml` | `7c9c857ac26f8db35bc1b7546e79110ae389aa36f79d18f207fdefefc6f86454` |
| 20 | `./unit/junit-unit.xml` | `42d11729e8cd0ed76bc1ab1dc86792522ca4447ea15b214387fdaa31ba084ce3` |
| 21 | `./unit/junit.xml` | `babcce4488a9d6840599bf856d661e07e435bb1f8e598db1f215076e225f60b6` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `a635454bf50cf1d46b916d4873e26eaec65b884a46b3ca7684feaab874d7330c` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `3d430b1fc4ac5a9f04e556538e2e05531e3e9d06e1b8fa03a72fce32171b80d7` / `dcc38884ab524519efc430a6db4193a2d1074635281dcb26103d86e4aea47ea4` / `d691c7a59d0214b160984e381d7917f26112ec14e5141058899fd54941c4dbb8` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `edaeb1bf5fa05a05731d18f7d101f1f3b498ec6814e5e5e11213560f3d8af48b` / `533a353d29ae41e5589b3c6b2c7beceba4acf5b969d851a74ef7336d43f65b7f` / `952930dc19dd54f4f600c68cda55d3936ef9802d6274884304fd98ffef38a8d9` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` | `10d32898893b512c3fc4475a803dcbc1b5153b3b8e3706b8d1885c1a0b7a8dc4` / `4e3f578de933df2d14dd62004383facba2d5115731398bac770cf6986f828082` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт MD / JSON | `c56f4eeeb00aa9e243957841c6bb2b6226ebd6a127db75e91efbcd514fdcafe8` / `630f4e459ebcaaf5c9f3a036b8d14406b4cf33ff940459d134c6a407f92580e0` |
