# ThinkCentre · P2 · Аудит 31 декабря · Волна 4 · Изоляция проверок FreePool по A31-P2.1.5 (итог: PASS)

**Итог: PASS (VM — PASS, GitHub Actions — PASS).** A31-P2.1.5 подтверждён на подменах:
оба ядра и SSTP идут через общий `probe_core`; при UID 0 используется изолированный
`xgw-pool-*.service` (DynamicUser, NoNewPrivileges, ProtectSystem/Home, PrivateTmp/Devices,
ограничение семейств сокетов, CAP_NET_RAW, RuntimeMaxSec=45, LimitCORE=0), при отказе или
тайм-ауте запуска прямой вызов исключён; конфигурация передаётся через `LoadCredential`
(0600 в каталоге 0700), вывод — 0600 append/stderr inherit с лимитом 1 МиБ, секреты не
попадают в argv и ошибки, файлы удаляются; отмена, тайм-аут, ошибка остановки → UNTESTED
со стадией `core_stop` и сохранением 17 байт, код 5, остановка того же unit и освобождение
поколения SSTP подтверждены. VM: **FOCUS 40/40** в 6 файлах, **REGRESSION 136/136** в 19
файлах (108 повторных + 28 новых), **WEB_READS 46/46**, **WEB_REFRESH 13/13**, **UNIT 5601
passed + 96 skipped** (5697; +26 случаев к родителю 5575/96), **SUMMARY ok=true** (9/9),
покрытие VM **88,84% строк** (44 946/50 594) и **83,19% ветвей** (14 417/17 330).
`LINT`/`LINT_DIFF` в VM — **BLOCKED** (`ruff` отсутствует), что допускается при чистом
Ruff в Actions. GitHub Actions run **53172088431** (`workflow_dispatch`, полный SHA
`d315735e…`) — **success**: Ruff 0.17.5 «All checks passed!» (**0** замечаний), оба
Node-шага, unit+coverage (5601+96; 44 934/50 594 = **88,81%** строк, 14 411/17 330 =
**83,16%** ветвей), артефакт `xgw-unit-results` (ID 18415335941, 370 813 Б, 9 файлов).
Шесть критериев пройдены на подменах. **LIVE_SYSTEMD=NOT_RUN, LIVE_FREEPOOL=NOT_RUN,
LIVE_SINGBOX=NOT_RUN**: фактическая смена UID и применение ограничений PID 1 требуют
отдельного разрешённого окна.

| Поле | Значение |
| --- | --- |
| job_id | `p2-a31-freepool-isolation-2027-01-01-d315735e` |
| task_sha / task_sha256 | `f029486ace0cdc9633f1168e93bbcef516d01a4c` / `0fe7301ef1baca74e9ccb5c89480d814882bcb57a94d406898c76e9aa716b65b` |
| candidate / candidate_sha | `d315735e9d6dacbf149bf4795a318ef42c2848e4` / `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
| parent / standalone / accepted | `87912b60…` / `518cf4ce…` / `88c6569f…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-freepool-isolation-20270101` / `a71458c4750b087017839912142cee75f533801762c17eef9ad9c8ba6865e62d` |
| docs_head | `b435e1ed7bdd4e0d13595ebc44caf5d29bfad35c` |
| previous_report | `d66680cbafdcdb01a12a5a93776cf327d970c385`; MD `c1c8628f…`, JSON `0778f8f2…` |
| CI run | `53172088431`, `workflow_dispatch`, `codex/a31-freepool-isolation-20270101`, создан `17:18:28Z`, завершён `17:25:33Z`, **success** |
| Время | `started_at_utc=2027-01-01T15:32:40Z`; VM `15:33:24–17:11:50Z` (5906 с = 1 ч 38 мин 26 с); гость `15:35:00–17:11:42Z`; CI dispatch `17:18:26Z`; `finished_at_utc=2027-01-01T17:31:58Z` |

## Двенадцать коммитов (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
| parent | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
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

- **PIN=PASS:** задача `f029486a…` с родителем `d66680cb…`; `task^^`=`13a0eaa1…`,
  `task^^^`=`ad0c6e8f…`; кандидат `d315735e…` от `87912b60…`, первая версия A31-P2.1
  `518cf4ce…`, принятый A31-P1.4 `88c6569f…`, предыдущий Ruff `dff423ce…`, первый CI
  `c77d96f1…`, исправления A31-P1.2 `06f661de…`, панель `071472cf…`, Android `7e48111c…`,
  первая волна `c0c2a53c…`, основа `8bc9b21a…`, цель `30bff0ad…`; бандл `a71458c4…`
  проверен; ссылки freepool-isolation/standalone-fix/standalone/ruff-fix/ruff/CI/
  reads-fix/reads/Android/волны 1/main/integration/документации совпали; изменены
  **7 путей**: `src/xgw/freepool/probe.py`, `src/xgw/freepool/traffic.py`,
  `src/xgw/watch/shadow.py`, `tests/test_freepool.py`, `tests/test_freepool_backend.py`,
  `tests/test_freepool_cancel.py`, `tests/test_freepool_candidates.py`; `pyproject.toml`,
  `.github/workflows/unit.yml`, `tests/requirements-ci.txt`, прочие файлы не менялись.
- **SOURCES=PASS (129 строк, SHA-256 `52304b49…`):** сверены 7 файлов кандидата, 7
  родителя, по 10 `standalone`/`accepted`/`ruff_base`/`ci`, по 8 `fix`/`reads`/`android`/
  `first`/`base`/`target`, по 5 `previous-report`/`previous-task`, документация.
- **INPUTS=PASS (3 входа):** `candidate.tar` `a94720a5…`, `parent.tar` `8e45328c…`,
  `files` `585d27b9…`; `inputs.sha256` `4935e3e1…`, `sources.sha256` `52304b49…`;
  `ancestry.txt` — `0	1`…`0	11`, SHA-256 `8575ecc8…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` не изменён; манифест `cac36309…`; `-nic none`,
  только `lo`, вход только для чтения; Python 3.12.3, pytest 8.4.2, coverage 7.10.7,
  PyQt6 6.6.1/Qt 6.4.2, Node 18.19.1; `ruff` в образе отсутствует; сеть с подготовки
  выключена (кроме GitHub Actions по разделу E).

## A31-P2.1.5: изоляция на подменах

- **ISOLATION:** оба ядра (`check_xray`, `check_singbox`) и проба SSTP передают управление
  общему `probe_core`. При UID 0 — `systemd-run --unit=xgw-pool-*.service` с
  `DynamicUser=yes`, `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ProtectHome=yes`,
  `PrivateTmp=yes`, `PrivateDevices=yes`,
  `RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6 AF_NETLINK`,
  `CapabilityBoundingSet=CAP_NET_RAW`, `AmbientCapabilities=CAP_NET_RAW`,
  `TimeoutStartSec=5`, `TimeoutStopSec=3`, `RuntimeMaxSec=45`, `LimitCORE=0`.
  При отказе/тайм-ауте запуска прямой запуск не выполняется; остановка того же unit
  запрашивается и при отказе запуска.
- **CREDENTIALS:** `LoadCredential=config.json:<path>` и аргумент
  `-c ${CREDENTIALS_DIRECTORY}/config.json` для обоих ядер; конфиг 0600 во временном
  каталоге 0700; пароль входа и метка обхода не попадают в argv и сообщения об ошибке.
  Файл вывода создаётся 0600 и открывается PID 1 (`append`), `LimitFSIZE=1M`,
  `StandardError=inherit`; после пробы файлы удаляются. Теневая проба по коду выводит
  в `null` (`log_path=None`).
- **LIFECYCLE:** отмена до запуска, в ожидании и при загрузке; отказ открытия порта,
  тайм-аут, ошибка остановки → `UNTESTED` со стадией `core_stop` и сохранением 17 байт
  учёта; код 5 уже выгруженного unit допустим; при отмене сохраняется прежняя оценка;
  в SSTP поколение освобождается при отказе ядра, счётчики сохраняются.
- **DIRECT:** при UID 1000 — прямой запуск каждого ядра из временного каталога без
  systemd; последовательность `terminate→wait→kill→wait` для зависшего процесса; прежнее
  маскирование ошибки, распознавание просроченного сертификата только при доказательствах,
  плоский формат Xray и сохранение метки sing-box подтверждены.

**FOCUS (40 случаев, 6 файлов):** `test_freepool_cancel` — 31 (включая 11 случаев на
ядро при имитации UID 0, отмену, остановку и SSTP), `test_freepool_backend` — 1
(освобождение поколения SSTP при отказе ядра), `test_freepool_candidates` — 1 (ошибка
остановки сохраняет трафик и объясняет отказ), `test_freepool` — 2 (ошибка ядра без
секретов; конфиг sing-box повторяет мост), `test_shadow` — 4 (изолированный unit и
очистка credential-файлов), `test_xray_outbound_layout` — 1 (плоский формат Xray).

## VM: фазы

| Фаза | Итог | RC | Результат |
| --- | --- | --- | --- |
| PIN / SOURCES / INPUTS / ENVIRONMENT | PASS | 0 | привязка, 129 источников, 3 входа, манифест |
| LINT | BLOCKED | 127 | `ruff: command not found` |
| LINT_DIFF | BLOCKED | 127 | `ruff: command not found` |
| WEB_READS | PASS | 0 | **46 passed**, 0 fail/skip |
| WEB_REFRESH | PASS | 0 | **13 passed**, 0 fail/skip |
| FOCUS | PASS | 0 | **40 passed** в 6 файлах (10,09 с), 0 failed/skipped |
| REGRESSION | PASS | 0 | **136 passed** в 19 файлах (273,06 с), 0 failed/skipped |
| UNIT | PASS | 0 | **5697**: 5601 passed, 0 failed/error, 96 skipped |
| SUMMARY | PASS | 0 | `ok=true`; required 9/9; 0 failure/error |
| CI | **PASS** | 0 | run 53172088431 success; Ruff 0 замечаний |
| CONTRACT | **PASS** | 0 | 6/6 критериев |
| SHUTDOWN | PASS | 0 | `QEMU_RC=0`, образ не изменён |
| OVERALL | **PASS** | 0 | все обязательные фазы и критерии |

**REGRESSION (136 случаев, 19 файлов; 108 повторных + 28 новых):**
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
| `test_freepool_background` | 3 |
| `test_freepool_sources` | 2 |
| `test_freepool_candidates` | 5 |
| `test_freepool` | 4 |
| `test_freepool_backend` | 7 |
| `test_freepool_targeted` | 5 |
| `test_freepool_traffic` | 3 |
| `test_dualcore` | 1 |
| `test_cdn_tcp_observation` | 1 |

**UNIT (7 групп):** `unit` 5477 (5381 passed, 96 skipped); `test_gui_poll` 12;
`test_gui_qt` 58; `test_vpn_ui_dashboard` 93; `test_vpn_ui_map_visibility` 1;
`test_vpn_ui_sidebar` 44; `test_vpn_ui_window` 12. Итого 5697 (5601 passed, 96 skipped,
0 failed/error); unit-набор 4976,55 с (1:22:56). Покрытие VM: строки
**44 946/50 594 = 88,84%** (цель 85%), ветви **14 417/17 330 = 83,19%** (цель 80%).
`SUMMARY`: required 9/9 passed (2/2, 3/3, 1/1, 4/4, 4/4, 1/1, 2/2, 1/1, 1/1), `ok=true`.
Пропуски (96): 46 — нет `XGW_XRAY_BIN`, 27 — root/nft/dnsmasq/systemd-изоляция,
10 — Xray/Sing-box/root, 13 — `qemu-img`.
Сопоставление с родителем: было 5575 прошедших и 96 пропусков; добавлено **26** случаев,
получено **5601** прошедших и те же **96** пропусков — совпадает с ожиданием; отказов и
ошибок нет.

## GitHub Actions (раздел E)

- **Запуск:** готового запуска для SHA кандидата не было; после остановки VM выполнен
  **один** `workflow_dispatch` workflow `unit.yml` на ветке
  `codex/a31-freepool-isolation-20270101` (tip = `d315735e…`).
- **Run:** `53172088431`, `Unit and Qt`, event `workflow_dispatch`, status `completed`,
  **conclusion `success`**, создан `2027-01-01T17:18:28Z`, job
  `Ubuntu 24.04 · Python 3.12` — `17:18:33–17:25:32Z`.
  URL: https://github.com/1521572-lang/xgw/actions/runs/53172088431
- **Шаги:** set up ✅, checkout ✅, install test dependencies ✅ (ruff 0.17.5,
  coverage 7.10.7, pytest 8.4.2, PyQt6 6.6.1), **Check Python with Ruff ✅**
  («All checks passed!»), Check panel reads ✅, Check zapret2 panel refresh ✅,
  Run unit and GUI tests with coverage ✅, Upload JUnit and coverage ✅.
- **Ruff:** `ruff check src vpn_ui tests` — **0 ошибок**, 0 fixable; у родителя
  (run 53155627467) также 0; остаток и новые — 0.
- **Unit/GUI/coverage в CI:** unit 5381 passed + 96 skipped (5477); GUI
  12/58/93/1/44/12; всего **5601 passed, 96 skipped, 0 failed/error (5697)**;
  `LINE_COVERAGE_COUNTS=44934/50594` (**88,81%**), `BRANCH_COVERAGE_COUNTS=14411/17330`
  (**83,16%**); оба выше порогов. Отличие от VM (44 946/50 594 и 14 417/17 330) —
  12 строк и 6 ветвей из-за платформы runner; на вывод о порогах не влияет.
- **Артефакт:** `xgw-unit-results`, ID `18415335941`, 370 813 Б, 9 файлов; скачан и
  сверен (`junit.xml`: 5601 passed/96 skipped; `coverage.xml`: те же счётчики). Хеши:
| Файл артефакта | SHA-256 |
| --- | --- |
| `coverage.xml` | `eca823eb96a2d5f504998a42329aaadd6eeb2e477d54f1d38e047c2bf9caf567` |
| `junit-test_gui_poll.xml` | `5a04e1ef74cd25e9f09c3ccceff9352248451000a2d7057780092f6d72cdf990` |
| `junit-test_gui_qt.xml` | `dfb85174a9c07fd637c1f88801ed67c778c9d9a5400a94da08baf744a20f96a9` |
| `junit-test_vpn_ui_dashboard.xml` | `41b162a7423580211edf2421de317cce7e719b439a344cd3a811083006a99c9b` |
| `junit-test_vpn_ui_map_visibility.xml` | `01a8efbccb636de0d603c3d0c1fb58ddc40f67fbad3098bb58499114ab0e150c` |
| `junit-test_vpn_ui_sidebar.xml` | `051b0749f6e98fd99bd9820c5b85857aa8832caeaa5cb8e1034731543515d662` |
| `junit-test_vpn_ui_window.xml` | `81f66a976c872dd3d9ac5eda5c30baa347079f4d35c932271e6915fe3d8f3c7e` |
| `junit-unit.xml` | `f3a6124c66b8aa27c3946854aea377b869825d1cf58cbf601276d613194e2c72` |
| `junit.xml` | `29c1744d723c92de8cebb5a73364b26b6edb544061354a3453b99a8946b47290` |

## Критерии A31-P2.1.5

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **ISOLATION** | **PASS** | Оба ядра и SSTP используют общий probe_core: при UID 0 — systemd-run unit xgw-pool-*.service (DynamicUser=yes, NoNewPrivileges=yes, ProtectSystem=strict, ProtectHome=yes, PrivateTmp/PrivateDevices, RestrictAddressFamilies=AF_UNIX/AF_INET/AF_INET6/AF_NETLINK, CapabilityBoundingSet/AmbientCapabilities=CAP_NET_RAW, TimeoutStartSec=5, TimeoutStopSec=3, RuntimeMaxSec=45, LimitCORE=0); при отказе/тайм-ауте запуска прямой вызов не выполняется. FOCUS 40: 11 случаев на ядро при UID 0, 2 непривилегированных, SSTP, остановка и др. |
| **CREDENTIALS** | **PASS** | LoadCredential=config.json:<path> для обоих ядер; аргумент -c ${CREDENTIALS_DIRECTORY}/config.json; конфиг 0600 во временном каталоге 0700; пароль входа и метка обхода не попадают в argv/ошибки. Файл вывода создаётся 0600 и открывается PID 1 (append), LimitFSIZE=1M, StandardError=inherit; после пробы файлы удаляются. Теневая проба по коду пишет вывод в null (log_path=None). |
| **LIFECYCLE** | **PASS** | Отмена до запуска, в ожидании и при загрузке; отказ открытия порта, тайм-аут, ошибка остановки — UNTESTED со стадией core_stop и сохранением 17 байт учёта; код 5 уже выгруженного unit допустим; остановка того же unit запрашивается и при отказе запуска; при отмене сохраняется прежняя оценка; SSTP освобождает поколение при отказе ядра и сохраняет счётчики |
| **DIRECT** | **PASS** | UID 1000: прямое ядро обоих типов из временного каталога без systemd; последовательность terminate→wait→kill→wait для зависшего процесса; прежнее маскирование ошибки, распознавание просроченного сертификата только при доказательствах, плоский формат Xray и сохранение метки sing-box подтверждены (2 непривилегированных случая + layout-тест) |
| **WEB** | **PASS** | VM WEB_READS 46/46 и WEB_REFRESH 13/13 (Node 18.19.1, 0 fail/skip); CI шаги Check panel reads и Check zapret2 panel refresh — success |
| **CI** | **PASS** | Run 53172088431 (workflow_dispatch, codex/a31-freepool-isolation-20270101, полный SHA d315735e...) — success: все шаги success, Ruff 0.17.5 «All checks passed!» (0 замечаний; у родителя в run 53155627467 также 0), два Node-шага, unit+coverage (5601+96, 88.81%/83.16%) и artifact xgw-unit-results (ID 18415335941, 370813 Б) |

**Границы модели:** фактический запуск systemd с проверкой UID и ограничений PID 1 в
этом задании не выполнялся; `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`,
`LIVE_SINGBOX=NOT_RUN`. Проверены параметры запуска и исходы отказов на подменах.

## Выходы и SHUTDOWN

- **21 выход + `SHA256SUMS`** (21 строка, префикс `./`, SHA-256 `6198e14d…`); порядок и
  хеши — в таблице ниже; `SHA256SUMS` проверен в госте и на хосте.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=5906`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `FPI_INNER_RC=0`,
  `FPI_END_UTC=17:11:42Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные замечания:** поправок команд и кода не было; VM-лимит 10800 с, фактически
  5906 с; `LINT`/`LINT_DIFF` не выполнялись из-за отсутствия `ruff` в образе, что карточка
  допускает при чистом Ruff в Actions. CI-лог и артефакт сохранены приватно; сырые
  журналы/JUnit/XML не публикуются.

## Границы

Только автономная Ubuntu 24.04 VM и один запуск GitHub Actions; реальные systemd-службы,
Xray, sing-box, SSTP/pppd, рабочий шлюз, Tailscale, VPN, Android и внешняя сеть не
затрагивались. `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Установка R6 и переход на другой кандидат согласуются отдельно.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (129), `INPUTS=PASS` (3), `ENVIRONMENT=PASS`,
`LINT=BLOCKED`, `LINT_DIFF=BLOCKED`, `WEB_READS=PASS` 46/46, `WEB_REFRESH=PASS` 13/13,
`FOCUS=PASS` 40/40, `REGRESSION=PASS` 136/136, `UNIT=PASS` 5601/5697 (96 skip),
`SUMMARY=PASS` (`ok=true`, required 9/9), `CI=PASS` (run 53172088431: Ruff 0, все шаги
success, артефакт загружен), `CONTRACT=PASS` (6/6), `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
A31-P2.1.5 подтверждён на подменах; живые systemd/FreePool/sing-box — NOT_RUN до
отдельного окна.

## Входы (полные SHA-256)

| Вход | SHA-256 |
| --- | --- |
| `candidate.tar` | `a94720a5832dafd248a3a12d7dbe266dc0c7cc933860f4cc39de86dcc6849714` |
| `parent.tar` | `8e45328c89ec2d94e26a7ec21b7eb1dcd4d3910480d117f4f8fc129a1357ac72` |
| `files` | `585d27b9205562b51379d534f5e47f2d31d4e2916c180579ea9ade06eefcd744` |

## Порядок строк SHA256SUMS (21 выход, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `f236a4f267baeead8014ff303b48869575b4854ab3921d706bac869d8e397913` |
| 2 | `./LINT.log` | `457ed23a98dc2735c2c089850809409f69cb775a68df706589cb94c9b31b7418` |
| 3 | `./LINT_DIFF.log` | `457ed23a98dc2735c2c089850809409f69cb775a68df706589cb94c9b31b7418` |
| 4 | `./REGRESSION.log` | `24efaa735136ae22f97a3f6d1c447f5324bbca54fd10cff8b548455be833e134` |
| 5 | `./SUMMARY.log` | `c6f2a49c78b07e3adbcce19b3aba26b3b0ad36c5a81b5800c6b441dca7062c7a` |
| 6 | `./UNIT.log` | `7bbb0cc445a5c596d9c78487bd6f8da25b2cf0253f9e8369c708a1421640c88f` |
| 7 | `./WEB_READS.log` | `7980275e7b079698b12d1a96936f9d96f512ae84012a3940c02910c286629a66` |
| 8 | `./WEB_REFRESH.log` | `c9235a5d277e4f08e395bbebe29813a47e9d04d069940866fffd389fc5b42164` |
| 9 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 10 | `./focus.xml` | `2c2d6e1c59a878c200f8923feb4d8f1699c7299c335a2fe73ca3b90b973d1b2f` |
| 11 | `./phases` | `b02a37f08590ce0f353d6e795374279b81ec259fbc5be114d31f05ee8f19ec43` |
| 12 | `./regression.xml` | `2e11274bd80c84becc3672917a905b960c21eed8c02e70d64df39417fa47d7db` |
| 13 | `./unit/coverage.xml` | `3e4c34116b17a9852aa34ee2bb26124909c0cf2358d42d456b1162a398ae939c` |
| 14 | `./unit/junit-test_gui_poll.xml` | `933df3f2b4c32db83fd083332b28c36b3751528bdba09f7cdb7a1af5dc467e90` |
| 15 | `./unit/junit-test_gui_qt.xml` | `07dff2f610138280f68dbaefeae128891cbf06e42d57bcf64edfb17ad1d6ba7d` |
| 16 | `./unit/junit-test_vpn_ui_dashboard.xml` | `de4e43d8e7164faae0a460240aaa8948cd667a106440beadfd2b3c31cd76fe80` |
| 17 | `./unit/junit-test_vpn_ui_map_visibility.xml` | `65811e86c4d048e54b5baed24502a65bbebb7bfc96d5ecb90091c988189a2790` |
| 18 | `./unit/junit-test_vpn_ui_sidebar.xml` | `91680f9c5f7f01644024051802fd0541d056f9c0e1071a945714cf5e72fc9b39` |
| 19 | `./unit/junit-test_vpn_ui_window.xml` | `2854dbc6ec852a9cb917ba087ed472d19e955297f622635bdfb2395ed8e9ca4e` |
| 20 | `./unit/junit-unit.xml` | `62bf8695452aee10df71214deebf56807d8f918ea13edd1d4418d02383dad1bc` |
| 21 | `./unit/junit.xml` | `1c7f0c046dcac24fdb8e665a4f2e7f05a8d3a8730e9a4899d5e8c6f972aadbd6` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `6198e14d2cab0060dda07462d2b716fdcdf3534840660f597d850853f289b268` |
| `sources.sha256` / `inputs.sha256` / `ancestry.txt` | `52304b4927e60716320c2a9fb4061b81f81e0602c95026422c7e3a6dbd475bca` / `4935e3e12534a6966c4c908cc10a273004a10e5bbdd629baa1afb17870d30638` / `8575ecc8bbf5d8ba644c999247675f0a44be44f4aea70a2c00c05da3470d57d5` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `6ca8ec3e2edd86b8b0afbd54987cffd483dc5ad6c5aece799cdcb18c15de6c5a` / `1aec958f64c05d87622196b4de9dd330be4b0060c536e566abf8d840dddc4c2d` / `546ca8e27bc436ef68c872b3ce6c57fb241a86e77c1fa6b6a42b7f060726d90f` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `ci-run.log` / `ci-run-view.json` | `51d06f2df4e4807bc21dd4263fae2cf8e24bcc900b9527045e3e2a1bd15212a9` / `4e035d7fa377a71fb9cf3956e7cf6354ef8ac291efc1f489d1212c1a06b874c3` |
| Образ Qt / манифест | `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий отчёт MD / JSON | `c1c8628fddb6b470ebf72ff3892a7cd63a9de34fa1cad687594686e8b651258f` / `0778f8f2247ca70f68f32273c738512f5bfd6514d858ff39659c36ca986548aa` |

## Изменённые файлы (7)

```
src/xgw/freepool/probe.py
src/xgw/freepool/traffic.py
src/xgw/watch/shadow.py
tests/test_freepool.py
tests/test_freepool_backend.py
tests/test_freepool_cancel.py
tests/test_freepool_candidates.py
```
