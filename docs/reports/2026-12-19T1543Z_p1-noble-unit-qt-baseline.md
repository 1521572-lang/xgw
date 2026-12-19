# ThinkCentre · P1 · Сводная приёмка Unit and Qt со сверкой прежних тестов

В принятой Ubuntu 24.04 VM выполнена сводная приёмка текущего дерева на штатном
`tests/run_unit_ci.sh`. Кандидат `dfa17b97` добавляет в `docs/helpers/release_ci_summary.py`
обязательную сверку с прежним принятым JUnit: растущий набор тестов допускается, но
пропавшие ранее принятые тесты и новые пропуски ранее выполненных тестов переводят сводку
в `ok=false`; добавлены шесть контрактных проверок `tests/test_release_ci_summary.py`.
Поставляемые файлы (README, `pyproject.toml`, `config.example.toml`, `src`, `packaging`,
`vpn_ui`, `third_party`) побайтно совпадают с принятой ревизией `a8046707` и Linux-архивом
`c85d1aa9…`. На родителе `538af8d4` с тестовым файлом кандидата воспроизведены ожидаемые
два отказа (`missing`, `new-skip`) и четыре прохода; на кандидате — **6/6**, на прежних
контрактах `tests/test_acceptance_gate.py` — **15/15**.

Полная штатная приёмка `UNIT_QT` прошла с кодом 0: **5 451 passed, 0 failed, 0 errors,
88 skipped** (5 539 случаев); шесть Qt-групп и `unit` завершены, семь отдельных JUnit
совпали со сводным `junit.xml` (проверка `release_ci_summary`: `ok=true`), `coverage.xml`
создан. Покрытие: **строки 44 644/50 313 = 88,73 %**, **ветви 14 321/17 234 = 83,10 %**
(относительно прежнего прогона: +21/+16 строк и +14/+10 ветвей — новые проверки).
Фактическая длительность `UNIT_QT` — **7 925 с = 2:12:05** (13:26:42 → 15:38:47 UTC; при
повышенной нагрузке хоста load average около 8–12); суммарное время JUnit-групп
7 826,42 с; группа `unit` — 7 352,01 с (pytest 7 353,29 с). Сверка с сохранённым прежним
JUnit (`0d944e7e…`, 5 488 случаев: 5 400 успешных и 88 штатных пропусков) прошла:
`missing_tests=[]`, `new_skips=[]`, добавлена 51 проверка — **12 Dashboard, 15 контрактов
архива, 18 готовности и 6 новых контрактов сводки**; `BASELINE_INVENTORY=PASS`.
`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `GATE`, `JUNIT_CONTRACT`, `UNIT_QT`,
`SUMMARY`, `BASELINE_INVENTORY`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-unit-qt-baseline-2026-12-19-dfa17b97` |
| SHA ТЗ (коммит публикации карточки) | `d0c72e06dcb252e358bb4fc7b5857615a7ddf1da` |
| Последний отчёт очереди | `1513b6424678c23bddd56d19c4cbc0ec6947d012` — `2026-12-19T1248Z_p1-gui-session-desktop-readiness.md`, входит в ТЗ |
| Предыдущая сводная приёмка | `57c9d33864b246ad4b0c079016591d145f3ec2b1`; отчёт `cf6f71874705bc9ad85dbf1808efaf66c38f8da8` — `2026-12-18T2234Z_p1-noble-unit-qt-junit.md`, входит в ТЗ |
| Кандидат | `dfa17b974bcf5385ef2be07eaf055e5df27599fb` |
| Родитель и предок бандла | `538af8d48d58a9b48449e5be1de078eef5b7f663` — совпал (`candidate^`) |
| Принятая ревизия Linux-архива | `a8046707e2c342f6b88f372a8ddee0c4e2516e44`; SHA-256 архива `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3`, размер 2 210 722 байта; поставляемые файлы равны (`git diff --exit-code` по README, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`) |
| Ветка бандла | `refs/heads/codex/noble-unit-qt-baseline-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `40a1bc9be62b3b4c89d8ed6dc48207fe6fdd4e03bcbb42071d4279df953cd349` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `7711605ac6edebe44b9c4d29875283a2a4ce6ab7d649f0b7079357ad5aea7e21`; изменены 2 файла: `docs/helpers/release_ci_summary.py`, `tests/test_release_ci_summary.py` (список — `513419606393c4b9e0a75446d6a4016e18cb6fef6472054d8d0e1dd8d7ee9e97`); сверен на хосте и в госте |
| SHA-256 parent.tar | `77ed28241214f6952c8ba07e063572ac9ec5994c5f3b03a834ae60d38dae9899` — сверен на хосте и в госте |
| SHA-256 сохранённого прежнего JUnit | `0d944e7e485b56e6b28e6f05724dd6ab39d05eca765f52926b185a76903e9234` — `previous-junit.xml`, 5 488 случаев: 5 400 успешных, 0 отказов/ошибок, 88 штатных пропусков; сверен на хосте и в госте |
| SHA-256 `sources.sha256` | `73a0a347ba3e2f17ef555b0ba8d760c97f204dd467bf52f2e40a0e3477ec1506` — охватывает `candidate.tar`, `parent.tar`, `previous-junit.xml`; сверен на хосте (до и после) и в госте (до и после) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; закреплённое виртуальное окружение образа: pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2, SQLite 3.45.1; OpenSSL 3.0.13, iproute2 6.1.0 (`ss`); `boot_id` `c2f1c0cb-7a64-46e3-b095-87ed7f23c25e` |

## Результаты по фазам

| Фаза | Итог | Счётчик / основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `d0c72e06`; `parent`, `accepted`, `report` (`1513b642`), `prior_report` (`cf6f7187`), `shutdown` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла; `git diff --exit-code a8046707 → dfa17b97` по поставляемым файлам — отличий нет; SHA-256 `candidate.tar`, `parent.tar`, `previous-junit.xml`, `sources.sha256` и Linux-архива сверены; `sources.sha256` перепроверен в госте до и после и на хосте после прогона |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; `qemu-img check` — 0 ошибок (7,79 % allocated, 24,94 % fragmented); принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0; установлены 24 пакета: `make 4.3`, `gcc 13.2.0`, `pkg-config 1.8.1`, `liblua5.4-dev 5.4.6`, `libnetfilter-queue-dev 1.0.5`, `libnfnetlink-dev 1.0.2`, `libmnl-dev 1.0.5`, `libcap-dev 2.66`, `zlib1g-dev 1.3`, `xvfb 21.1.12`, `xauth 1.1.2`, `dbus-x11 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `x11-utils 7.7+6`, `libxkbcommon-x11-0 1.6.0`, `libgl1`/`libegl1 1.7.0`, `trayer 1.1.8`, `xdotool 3.20160805.1`, `iproute2 6.1.0`, `openssl 3.0.13`, `python3-pyqt6`/`python3-pyqt6.qtsvg 6.6.1`; в закреплённое виртуальное окружение из локальных колёс установлен `coverage==7.10.7` (`pytest==8.4.2` уже присутствовал), `PIP_RC=0`; `VENV_CHECK_RC=0`, `VENV_IMPORTS=PASS`: Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; в измерительном госте `noble_vm_baseline.sh` — `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `PYTEST=8.4.2 COVERAGE=7.10.7 PYQT=6.6.1 QT=6.4.2`, `openssl`/`ss` найдены; `unattended-upgrades`/`apt-daily*` замаскированы в обеих одноразовых VM (`PREP_UNATTENDED_MASKED=masked`, `UNATTENDED_MASKED=masked`); подготовка заняла ~5 мин 50 с |
| `BASELINE` | **PASS (воспроизведение)** | **2 failed, 4 passed** (4,67 с), RC=1: `test_release_summary_enforces_previous_cases` падает в вариантах `missing` и `new-skip` (прежний помощник не понижает `ok` при пропавшем тесте или новом пропуске); `unchanged`, `added`, `recovered-skip`, `without-baseline` — PASS |
| `TARGET` | **PASS** | **6 passed** (3,47 с), RC=0 — все контракты `tests/test_release_ci_summary.py` на кандидате; JUnit: 6 тестов, 0 ошибок/сбоев/пропусков |
| `GATE` | **PASS** | **15 passed** (4,26 с), RC=0 — прежние контракты `tests/test_acceptance_gate.py`; JUnit: 15 тестов, 0 ошибок/сбоев/пропусков |
| `JUNIT_CONTRACT` | **PASS** | скрипт карточки: в `BASELINE` множество упавших — ровно `test_release_summary_enforces_previous_cases[missing-2]` и `[new-skip-2]`, набор исходов `{"failure": 2, "passed": 4}`; в `TARGET` — `{"passed": 6}`; в `GATE` — `{"passed": 15}`; `JUNIT_CONTRACT=PASS`, RC=0 |
| `UNIT_QT` | **PASS** | `bash tests/run_unit_ci.sh <TEST_PY> <out>` с `XGW_CI_QT_TIMEOUT=15m`, внешний предел 180m: **RC=0**; `CI_SUITE=` для всех семи групп `RC=0`; `UNIT_QT_SECONDS=7925` (2:12:05); `GUI_PASS` — все шесть Qt-групп (12, 58, 86, 1, 40, 9); сводный JUnit и `coverage.xml` созданы; код 124 (тайм-аут) не возникал |
| `SUMMARY` | **PASS** | `docs.helpers.release_ci_summary` с `--baseline`: **RC=0**, `ok=true`; `total={"passed":5451,"failure":0,"error":0,"skipped":88}`; все семь отдельных JUnit тождественны сводному `junit.xml`; все 9 обязательных регрессионных тестов прошли (`passed == cases`); у каждой из семи групп есть успешные проверки; `baseline`: `baseline_cases=5488`, `missing_tests=[]`, `new_skips=[]`, `added_tests` — 51; `SUMMARY_OK=PASS` |
| `BASELINE_INVENTORY` | **PASS** | прежний JUnit `previous-junit.xml` (SHA-256 `0d944e7e…`): **5 488 случаев**, `outcome_counts={"passed":5400,"failure":0,"error":0,"skipped":88}`; `PREVIOUS_INVENTORY=PASS`, RC=0; в сводке `missing_tests=[]`, `new_skips=[]`, `added_tests` — 51; `BASELINE_INVENTORY=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~2 ч 14 мин 18 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~7,2 с |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не затрагивался; установка/сборка на него не выполнялась |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `UNIT_QT`: семь групп

| Группа | passed | failed | error | skipped | Время JUnit, с |
| --- | --- | --- | --- | --- | --- |
| `unit` | 5 245 | 0 | 0 | 88 | 7 352,01 |
| `test_gui_poll` | 12 | 0 | 0 | 0 | 14,85 |
| `test_gui_qt` | 58 | 0 | 0 | 0 | 165,57 |
| `test_vpn_ui_dashboard` | 86 | 0 | 0 | 0 | 213,21 |
| `test_vpn_ui_map_visibility` | 1 | 0 | 0 | 0 | 8,21 |
| `test_vpn_ui_sidebar` | 40 | 0 | 0 | 0 | 36,79 |
| `test_vpn_ui_window` | 9 | 0 | 0 | 0 | 35,78 |
| **Итого** | **5 451** | **0** | **0** | **88** | **7 826,42** (сумма JUnit) |

- Внешняя длительность `UNIT_QT` (от старта `run_unit_ci.sh` до его завершения):
  **7 925 с = 2:12:05** (13:26:42 → 15:38:47 UTC); pytest группы `unit` —
  `5245 passed, 88 skipped, 2 warnings in 7353.29s (2:02:33)`.
- Семь отдельных JUnit (`junit-unit.xml` и `junit-<группа>.xml` для шести Qt-групп)
  сверены со сводным `junit.xml`: множества случаев и исходы совпадают (проверка
  `release_ci_summary` завершилась с кодом 0).
- `GUI_PASS`: `test_gui_poll` 12, `test_gui_qt` 58, `test_vpn_ui_dashboard` 86,
  `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 40, `test_vpn_ui_window` 9 —
  каждая Qt-группа содержит успешные проверки; `DASHBOARD` — 86/86.
- Обязательные регрессионные тесты (все прошли полностью):
  `test_meter_keeps_nft_baseline_after_an_unavailable_listing` 4/4,
  `test_meter_records_final_nft_sample_before_replacing_table` 2/2,
  `test_meter_keeps_the_sample_day_when_nft_replacement_crosses_midnight` 1/1,
  `test_meter_retry_preserves_days_without_duplicate_traffic` 1/1,
  `test_meter_resumes_writing_after_the_wall_clock_moves_back` 1/1,
  `test_daemon_preserves_pending_traffic_at_exit` 2/2,
  `test_cli_sums_large_traffic_integers_across_midnight` 1/1,
  `test_window_keeps_traffic_and_time_when_speed_is_incomplete` 4/4,
  `test_collector_schedules_after_slow_read` 3/3.
- Покрытие (`coverage.xml`, суммарно по `src/xgw` и `vpn_ui`, `--branch`):
  **строки 44 644/50 313 = 88,73 %**; **ветви 14 321/17 234 = 83,10 %**;
  `LINE_COVERAGE=88.73%`, `BRANCH_COVERAGE=83.10%`. Относительно прежнего принятого
  прогона (44 623/50 297 = 88,72 % и 14 307/17 224 = 83,06 %) покрытых строк +21 при
  +16 валидных, покрытых ветвей +14 при +10 валидных — рост дают новые проверки;
  окружение и версии зависимостей совпали с закреплёнными.

## `BASELINE_INVENTORY`: сверка с прежним принятым JUnit

- Сохранённый `junit.xml` предыдущего принятого прогона `57c9d338` (отчёт 22:34 UTC):
  SHA-256 `0d944e7e485b56e6b28e6f05724dd6ab39d05eca765f52926b185a76903e9234`, **5 488
  случаев** — 5 400 успешных, 0 отказов, 0 ошибок, 88 штатных пропусков; проверка
  `outcome_counts` и `read` прошла (`PREVIOUS_INVENTORY=PASS`).
- В новом сводном JUnit 5 539 случаев (5 451 успешный + 88 пропусков);
  `missing_tests=[]`, `new_skips=[]`, `added_tests` — **51** проверка; все добавленные
  проверки успешны, ранее принятые 5 400 успешных сохранены.
- Добавленные проверки по группам:
  - `test_vpn_ui_dashboard` — **12**: `test_search_down_focuses_first_result` ×6
    (`countries`, `compact`, `subscriptions`, `recent`, `no-match`, `empty`),
    `test_search_escape_clears_only_focused_query` ×3 (`wide`, `compact`, `outside`),
    `test_search_shortcut_reselects_current_query` ×3 (`wide-shortcut`,
    `compact-shortcut`, `compact-button`);
  - `test_release_archive_gui` — **15**: `test_gui_rehearsals_check_installed_modules`
    ×15 (сценарии `search-escape`, `search-results-focus`, `search-shortcut` по пять
    вариантов исходов);
  - `test_release_archive_window_readiness` — **18**:
    `test_session_desktop_entrypoint_resolves_id_in_precedence_order` ×11,
    `test_session_data_dirs_uses_xdg_precedence` ×3,
    `test_readiness_blocks_incomplete_unit_directive_comparison` ×4;
  - `test_release_ci_summary` — **6**: `test_release_summary_enforces_previous_cases`
    ×6 (`unchanged`, `added`, `missing`, `new-skip`, `recovered-skip`,
    `without-baseline`).
- Итого 12 + 15 + 18 + 6 = **51**, что совпадает с ожидаемым ростом после прежних
  5 400 успешных: 5 400 + 51 = 5 451; `DASHBOARD` 74 → 86.

## Штатные пропуски (88)

Все 88 пропусков — ожидаемые для изолированного гостя без сети, root-фикстур и
закреплённых бинарников; 22 различных сообщения, ни один пропуск не скрывает падение
(`failed=0`, `error=0`). По причинам:

- **43** — отсутствует/не задан Xray (`XGW_XRAY_BIN`, стабильный/flat-бинарник,
  закреплённый gRPC/syntax rehearsal, интеграционные проверки API и живого применения);
- **13** — одновременно требуются Xray/sing-box и root либо изолированная приёмка
  (9 — «нужны `XGW_XRAY_BIN`, `XGW_SINGBOX_BIN` и root», 4 — изолированная Xray
  transition recovery);
- **14** — нужны nft и root;
- **4** — изолированная systemd recovery-приёмка;
- **4** — изолированная root-owned preflight-фикстура;
- **5** — `qemu-img` не установлен в изолированном госте;
- **5** — прочие root/сеть/`nft -c`/`dnsmasq` (root в Linux, root, отдельная сеть и root,
  `nft -c` с root/nft, отсутствие `dnsmasq`).

Все 88 пропусков отражены в счётчиках `skipped` семи отдельных JUnit и сводного JUnit;
в сводке `new_skips=[]` — новых пропусков относительно прежнего принятого JUnit нет.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером установила 24 системных пакета, а также `coverage==7.10.7` из локальных
колёс в закреплённое виртуальное окружение образа, после чего выключилась. Измерительный
гость запущен с `-nic none` (только `lo`), входы (`candidate.tar`, `parent.tar`,
`previous-junit.xml`, `sources.sha256`) — на отдельном ext4-диске с `readonly=on`,
смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). В обеих одноразовых VM остановлены и замаскированы
`unattended-upgrades` и `apt-daily*`; поставляемый код и рабочий шлюз это не затрагивает.
Сохранены: `PACKAGES.log`, `BASELINE.log/xml`, `TARGET.log/xml`, `GATE.log/xml`,
`CONTRACT.log`, `PREVIOUS-INVENTORY.log`, `ENV.log`, `UNIT-QT.log`,
`UNIT-QT-SUMMARY.json`, семь отдельных JUnit и сводный `junit.xml`, `coverage.xml`, а
также журналы подготовки (`prep-packages.txt`, `venv-before/after`, `pip-install.log`).
Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок. Временные диски, seed,
оверлей, распакованные исходники и pin-каталог удалены; сохранённые релизные сборки
оставлены для следующих приёмок.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `dfa17b97` делает сводную приёмку строгой к прежнему набору тестов: сводка
отвергает пропавшие ранее принятые тесты и новые пропуски, допускает добавленные проверки
и сохраняет штатные пропуски; поставляемые файлы не отличаются от принятой ревизии
`a8046707` и Linux-архива `c85d1aa9…`. На родителе воспроизведены ожидаемые два отказа
(`missing`, `new-skip`) при четырёх проходах; на кандидате `TARGET` 6/6, `GATE` 15/15,
`JUNIT_CONTRACT=PASS`. Полная штатная приёмка `UNIT_QT` прошла за 2:12:05: **5 451
passed, 0 failed, 0 errors, 88 skipped**, все семь групп завершены с кодом 0, семь
отдельных JUnit совпали со сводным, `SUMMARY` — RC=0, `ok=true`; сверка с прежним JUnit
(5 488 случаев, 5 400 успешных/88 пропусков) подтвердила отсутствие пропавших тестов и
новых пропусков и ровно 51 добавленную проверку (12 Dashboard, 15 архива, 18 готовности,
6 сводки); покрытие — **88,73 % строк (44 644/50 313)** и **83,10 % ветвей
(14 321/17 234)**. Гость выключен штатно, принятый образ и входы не изменились, рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
