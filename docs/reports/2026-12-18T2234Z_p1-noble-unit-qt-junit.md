# ThinkCentre · P1 · Сводная приёмка Unit and Qt и проверка полноты JUnit

В принятой Ubuntu 24.04 VM выполнена сводная приёмка дерева на штатном
`tests/run_unit_ci.sh`. Кандидат `57c9d338` добавляет в `docs/helpers/acceptance_test_gate.py`
проверку объявленных счётчиков `tests`/`skipped` у корня и каждого `testsuite` JUnit
(непредставленные случаи и пропуски, несогласованные группы и итог) и пять тестов в
`tests/test_acceptance_gate.py`; поставляемые файлы (README, `pyproject.toml`,
`config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`) побайтно совпадают с
принятой ревизией `9d6a1d29` и Linux-архивом `46a74837…`. На родителе с тестовым файлом
кандидата ожидаемо воспроизведены четыре отказа по недостающим проверкам, пятый тест
(корректные счётчики) прошёл; на кандидате — **15/15**.

Полная штатная приёмка `UNIT_QT` прошла с кодом 0: **5 400 passed, 0 failed, 0 errors,
88 skipped**; шесть Qt-групп и `unit` завершены, семь отдельных JUnit совпали со сводным
`junit.xml` (проверка `release_ci_summary`: `ok=true`), `coverage.xml` создан. Покрытие:
**строки 44 623/50 297 = 88,72 %**, **ветви 14 307/17 224 = 83,06 %**. Фактическая
длительность `UNIT_QT` — **6 625 с = 1:50:25** (с 20:40:41 до 22:31:06 UTC; при высокой
нагрузке хоста load average 7–9), суммарное время JUnit-групп 6 529,56 с; группа `unit` —
6 295,24 с (pytest 6 297,25 с). Все 88 пропусков штатные: в изолированном госте нет
закреплённых бинарников Xray/sing-box, root/nft-фикстур, отдельной сети и `qemu-img`.
`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `JUNIT_CONTRACT`, `UNIT_QT`, `SUMMARY`,
`SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-unit-qt-junit-2026-12-18-57c9d338` |
| SHA ТЗ (коммит публикации карточки) | `216cd2e3a26b7ebd909324d2383962f4149b6ae7` |
| Предыдущий отчёт очереди | `9d2e07993eb779653b74ecf694d0741794ad9041` — `2026-12-18T2018Z_p1-gui-location-scroll-system.md`, входит в ТЗ |
| Кандидат | `57c9d33864b246ad4b0c079016591d145f3ec2b1` |
| Родитель и предок бандла | `ab99376930d20c2d60a6b609df66f550c850ae87` — совпал (`candidate^`) |
| Принятая ревизия Linux-архива | `9d6a1d29e6e2d93901bf8c71b58be108c2368bb4`; SHA-256 архива `46a74837b79588dbfa90f327b0b689a460b0ea8175cb6966f54d0ef9a5c83781`; предок кандидата; поставляемые файлы равны (`git diff --exit-code`) |
| Ветка бандла | `refs/heads/codex/noble-unit-qt-junit-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `e2b1aa7c4a273977f88c9ebfc96b7bf2d322530d2868bc9aadfe972670429fd2` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `5b88c6141ea0bfefc5715b97c8be40ea66f3a57ded78489cb1c6cff5fb18af69`; изменены 2 файла: `docs/helpers/acceptance_test_gate.py`, `tests/test_acceptance_gate.py` (список — `ec3ae82ed54516ef0d823f71bc9de1087f1930e8fbdf81dcbfd16c46c7e9bcf7`); сверен на хосте и в госте |
| SHA-256 parent.tar | `29fefcc3bfb55b897885c8e88225dfccf92f8384adc7a91eee46734df3b06d51` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; закреплённое виртуальное окружение образа: pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2, SQLite 3.45.1; OpenSSL 3.0.13, iproute2 6.1.0 (`ss`); `boot_id` `186e2027-28fb-44a3-aec1-5714c0450cfd` |

## Результаты по фазам

| Фаза | Итог | Счётчик / основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `report`, `shutdown` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла; `git diff --exit-code 9d6a1d29 → 57c9d338` по README, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party` — отличий нет; SHA-256 `candidate.tar`, `parent.tar`, `sources.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; `qemu-img check` — 0 ошибок: 2,39 % после подготовки, 7,84 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0; `make 4.3`, `gcc 13.2.0`, `pkg-config 1.8.1`, `liblua5.4-dev 5.4.6`, `libnetfilter-queue-dev 1.0.5`, `libnfnetlink-dev 1.0.2`, `libmnl-dev 1.0.5`, `libcap-dev 2.66`, `zlib1g-dev 1.3`, `xvfb 21.1.12`, `xauth 1.1.2`, `dbus-x11 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `x11-utils 7.7+6`, `libxkbcommon-x11-0 1.6.0`, `libgl1`/`libegl1 1.7.0`, `trayer 1.1.8`, `xdotool 3.20160805.1`, `iproute2 6.1.0`, `openssl 3.0.13`, `python3-pyqt6`/`python3-pyqt6.qtsvg 6.6.1`; в закреплённое виртуальное окружение из локальных колёс установлены `pytest==8.4.2` и `coverage==7.10.7` (PIP RC=0); `VENV_CHECK_RC=0`, `VENV_IMPORTS=PASS`: Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; в измерительном госте `noble_vm_baseline.sh` — `PACKAGES=PASS`, `PYTEST=8.4.2 COVERAGE=7.10.7 PYQT=6.6.1 QT=6.4.2`, `openssl`/`ss` найдены; `unattended-upgrades`/`apt-daily*` замаскированы в обеих одноразовых VM (`PREP_UNATTENDED_MASKED=masked`, `UNATTENDED_MASKED=masked`); подготовка заняла ~3 мин 57 с |
| `BASELINE` | **PASS (воспроизведение)** | **4 failed, 1 passed** (2,85 с), RC=1: `test_incomplete_junit_counters_are_rejected` падает в вариантах `missing-case`, `missing-skip`, `inconsistent-groups`, `inconsistent-total` (на родителе проверки счётчиков отсутствуют); `test_junit_accepts_matching_totals_and_suite_counters` — PASS |
| `TARGET` | **PASS** | **15 passed** (2,81 с), RC=0 — все контракты `tests/test_acceptance_gate.py` |
| `JUNIT_CONTRACT` | **PASS** | скрипт карточки: в `BASELINE` множество упавших — ровно четыре ожидаемых параметра, набор исходов `{"failure": 4, "passed": 1}`; в `TARGET` — `{"passed": 15}`; `JUNIT_CONTRACT=PASS`, RC=0 |
| `UNIT_QT` | **PASS** | `bash tests/run_unit_ci.sh <TEST_PY> <out>` с `XGW_CI_QT_TIMEOUT=15m`, внешний предел 150m: **RC=0**, `CI_SUITE=` для всех семи групп `RC=0`; `UNIT_QT_SECONDS=6625` (1:50:25); `GUI_PASS` — все шесть Qt-групп; сводный JUnit и `coverage.xml` созданы; код 124 (тайм-аут) не возникал |
| `SUMMARY` | **PASS** | `docs.helpers.release_ci_summary`: **RC=0**, `ok=true`; все семь отдельных JUnit тождественны сводному `junit.xml`; все 9 обязательных регрессионных тестов прошли (`passed == cases`); у каждой из семи групп есть успешные проверки; `SUMMARY_OK=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 ч 52 мин; от `POWEROFF_REQUEST` до `reboot: Power down` ~7,5 с |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не затрагивался; установка/сборка на него не выполнялась |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `UNIT_QT`: семь групп

| Группа | passed | failed | error | skipped | Время JUnit, с |
| --- | --- | --- | --- | --- | --- |
| `unit` | 5 206 | 0 | 0 | 88 | 6 295,24 |
| `test_gui_poll` | 12 | 0 | 0 | 0 | 8,03 |
| `test_gui_qt` | 58 | 0 | 0 | 0 | 104,43 |
| `test_vpn_ui_dashboard` | 74 | 0 | 0 | 0 | 88,17 |
| `test_vpn_ui_map_visibility` | 1 | 0 | 0 | 0 | 3,55 |
| `test_vpn_ui_sidebar` | 40 | 0 | 0 | 0 | 11,35 |
| `test_vpn_ui_window` | 9 | 0 | 0 | 0 | 18,79 |
| **Итого** | **5 400** | **0** | **0** | **88** | **6 529,56** (сводный JUnit) |

- Внешняя длительность `UNIT_QT` (от старта `run_unit_ci.sh` до его завершения):
  **6 625 с = 1:50:25** (20:40:41 → 22:31:06 UTC); pytest группы `unit` —
  `5206 passed, 88 skipped, 2 warnings in 6297.25s (1:44:57)`.
- Семь отдельных JUnit (`junit-unit.xml` и `junit-<группа>.xml` для шести Qt-групп)
  сверены со сводным `junit.xml`: множества случаев и исходы совпадают (проверка
  `release_ci_summary` завершилась с кодом 0).
- `GUI_PASS`: `test_gui_poll` 12, `test_gui_qt` 58, `test_vpn_ui_dashboard` 74,
  `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 40, `test_vpn_ui_window` 9 —
  каждая Qt-группа содержит успешные проверки.
- Обязательные регрессионные тесты (все прошли полностью): `test_meter_keeps_nft_baseline_after_an_unavailable_listing` 4/4,
  `test_meter_records_final_nft_sample_before_replacing_table` 2/2,
  `test_meter_keeps_the_sample_day_when_nft_replacement_crosses_midnight` 1/1,
  `test_meter_retry_preserves_days_without_duplicate_traffic` 1/1,
  `test_meter_resumes_writing_after_the_wall_clock_moves_back` 1/1,
  `test_daemon_preserves_pending_traffic_at_exit` 2/2,
  `test_cli_sums_large_traffic_integers_across_midnight` 1/1,
  `test_window_keeps_traffic_and_time_when_speed_is_incomplete` 4/4,
  `test_collector_schedules_after_slow_read` 3/3.
- Покрытие (`coverage.xml`, суммарно по `src/xgw` и `vpn_ui`, `--branch`):
  **строки 44 623/50 297 = 88,72 %**; **ветви 14 307/17 224 = 83,06 %**;
  `LINE_COVERAGE=88.72%`, `BRANCH_COVERAGE=83.06%`.

## Штатные пропуски (88)

Все 88 пропусков — ожидаемые для изолированного гостя без сети и root-фикстур; 22
различных сообщения. По причинам:

- **41** — нет закреплённого бинарника Xray (`XGW_XRAY_BIN` не задан): интеграционные
  проверки API Xray, применения на живом Xray, синтаксической репетиции, gRPC-приёмки,
  stable/flat-вариантов и установленного ядра;
- **15** — одновременно требуются Xray/sing-box и root либо изолированная приёмка
  (включая 9 случаев «нужны `XGW_XRAY_BIN`, `XGW_SINGBOX_BIN` и root» и 4 — «isolated
  Xray transition recovery acceptance»);
- **27** — root/nft/сеть/изолированные фикстуры: 14 — «нужны nft и root», 4 — изолированная
  systemd recovery-приёмка, 4 — изолированная root-owned preflight-фикстура, остальные —
  root, `nft -c`, отдельная сеть, `dnsmasq`;
- **5** — `qemu-img` не установлен в изолированном госте.

Ни один пропуск не скрывает падение: `failed=0`, `error=0`; все 88 входят в штатные
условия `pytest.skip` и отражены в счётчиках `skipped` семи отдельных JUnit и сводного
JUnit.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером установила зависимости сборки и X11, а также `pytest==8.4.2` и
`coverage==7.10.7` из локальных колёс в закреплённое виртуальное окружение образа, после
чего выключилась. Измерительный гость запущен с `-nic none` (только `lo`), входы
(`candidate.tar`, `parent.tar`, `sources.sha256`) — на отдельном ext4-диске с
`readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до
и после (`FINAL_INPUT_SHA=0`). В обеих одноразовых VM остановлены и замаскированы
`unattended-upgrades` и `apt-daily*`; поставляемый код и рабочий шлюз это не затрагивает.
Сохранены: `PACKAGES.log`, `BASELINE.log/xml`, `TARGET.log/xml`, `CONTRACT.log`,
`UNIT-QT.log`, `UNIT-QT-SUMMARY.json`, семь отдельных JUnit и сводный `junit.xml`,
`coverage.xml`, а также журналы подготовки (`prep-packages.txt`, `venv-before/after`,
`pip-install.log`). Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок.
Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `57c9d338` добавляет в приёмку JUnit проверку согласованности объявленных
счётчиков `tests`/`skipped` с фактическими случаями и пропусками; поставляемые файлы не
меняются относительно принятой ревизии `9d6a1d29` и архива `46a74837…`. На родителе
воспроизведены четыре отказа (`missing-case`, `missing-skip`, `inconsistent-groups`,
`inconsistent-total`) при одном проходе корректного отчёта; на кандидате `TARGET` 15/15,
`JUNIT_CONTRACT=PASS`. Полная штатная приёмка `UNIT_QT` завершилась с кодом 0 за
1:50:25: **5 400 passed, 0 failed, 0 errors, 88 skipped**; все семь групп (шесть
Qt-групп и `unit`) завершены, семь отдельных JUnit совпали со сводным, `SUMMARY` — RC=0,
`ok=true`, все 9 обязательных регрессий пройдены; покрытие — **88,72 % строк
(44 623/50 297)** и **83,06 % ветвей (14 307/17 224)**; 88 пропусков штатные (41 — нет
бинарника Xray; 15 — Xray/sing-box/root/изолированная приёмка; 27 — root/nft/сеть и
изолированные фикстуры; 5 — `qemu-img`). Гость выключен штатно, принятый образ и входы не
изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
