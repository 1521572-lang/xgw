# ThinkCentre · P2 · Полная регрессия панели, YouTube с VPN и FreePool

Общая регрессия после `3b892a6d` подтверждена на собранном архиве с исправлением
панели (`7925cdf1…`, 2 212 910 байт): полный `tests/run_unit_ci.sh` завершился
**RC=0** — **5 650 passed, 0 failed, 0 errors, 96 skipped**, всего **5 746**
случаев (`UNIT_QT` ≈2:00:36); все семь групп `CI_SUITE` — RC=0, покрытие строк
**88,76 %** (44 772/50 439), ветвей **83,17 %** (14 362/17 268). Восемь целевых
групп прошли: `TARGET` 31/31, `PROFILE` 40/40, `ARCHIVE` 18/18, `ROLLBACK`
23/23, `PANEL` 18/18, `POLL` 2/2, `GUI` 2/2, `DASHBOARD` 3/3 (всего 137
случаев, 0 пропусков/ошибок/отказов). Относительно сохранённого JUnit R2
(`e8e6d9f7…`, 5 648 случаев): добавлено ровно **98** случаев (3 `test_panel`,
40 `test_panel_state_profile`, 18 `test_release_archive_panel`, 23
`test_release_panel_snapshot`, 14 `test_release_ci_summary`), пропавших и новых
пропусков нет; `LEGACY` `ok=true`, `FOCUSED` `ok=true` (8 отчётов, 137 случаев),
`UNIT_SUMMARY` `ok=true` (`focus.added`: 98/98, `not_in_focus=[]`), `OMITTED` и
`COUNT` дали ожидаемые RC=2 с `not_in_focus` 23 и пустым соответственно;
`AUDIT=PASS BASELINE=5648 ADDED=98 FOCUS=137 OMITTED=23`. **Итог — PASS.**
Успешная регрессия не даёт разрешения изменить рабочий шлюз; `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`;
`SYSTEMD_RELOAD_PENDING` остаётся открытым. Сборка, переустановка, перезапуск,
слияние и выпуск не выполнялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-snapshot-ci-2026-12-21-40759d12` |
| SHA ТЗ (коммит карточки и бандла) | `42a6495b8f2ee69342b7c2a686dd642689990b5d` |
| Предыдущий отчёт и ТЗ | репетиция установки/отката: отчёт `ad16064f0894fd4b1e998defec5b016a3799c0eb`, ТЗ `2b4416ca18b91a4ce8e1c5d1099bbe9d08bfed47`; отчёт R2: `3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7` (`2026-12-21T0650Z_p2-combined-ci-evidence-r2.md`, SHA-256 `0d518364dc3fddb70db2576ca8c86a702c91d30cc06ddb101f1058e4257eaec3`), его ТЗ `9a7fa59a7af54e75a5b2d351be2127886831cb35` |
| База R2 | `3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f`; SHA-256 сохранённого JUnit R2 `e8e6d9f7f3612185bebaa3afff04e1fc75f4fdc18fa2763aa55a00a7ad9c7481`, **5 648 случаев** |
| Ревизия и отчёт архива | `a25e235f6ffe66ff9d935928684194a5c3382c75` и `43812c80063433bc578274d2d8ac5ba72b51b222`; SHA-256 архива обновления `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6` |
| Кандидат | `40759d120535cae2cf5be955139a89db1cbdfc59` |
| Родитель и предок бандла | `908d8683115d649937ee6997076a9820c1950e3a` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/panel-snapshot-ci-20261221`; `2b444248050ceedabcc10d8827cd661d0770bea12614448728fa087c4bea9e0e` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723`; изменены ровно 2 файла: `docs/helpers/release_ci_summary.py` (`d02fbe652c9eb71d0c8473500190476f096a399b6c0d3372dde854c8fd7dda83`) и `tests/test_release_ci_summary.py` (`b6bfedc4f242d81b3c196a6790328f99aa8e0269c3c2fcca777e0b3af52ff607`) |
| `main` и `integration/proton-ui-20261211` | обе фактические головы `30bff0adb238e87b833bdc267fc7cb5741235d5e`; `TARGET_HEADS=MATCH` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены до/после |
| Помощник завершения VM | `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8` (`noble_vm_shutdown.py`) |
| SHA-256 итогового JUnit / coverage | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8` / `cf571c09406ff80d9b4240fe612afd88f0eb2176382313f22786ca5bf8164a51`; манифест `JUNIT.sha256` `7ae8caba963fe05f4d9996f48e3195aa9aeef510f63eda1d049ffd0f6e8383ec` |
| SHA-256 восьми целевых JUnit | `TARGET` `ba489cf0abf322218b10ba4df0734905b07f9d018d789195181f606128969309`; `PROFILE` `07a5793ff5487e55d12eed7c1331fa2320e46dfda6e28d7ea27cf1c370104271`; `ARCHIVE` `c849dcd034b611e10e3a432e730a48304d7fbe0ec7bacf3f1ba67d9a328f7e90`; `ROLLBACK` `4aabe016b7238fa8e42e909154efa748bd01d8a3c9bb5aa7d3ffc371c9129d20`; `PANEL` `1bf67a6c02840ad2697c4adf7ae3c1edcfd304c7a9256b7f8cf90c06b2202458`; `POLL` `2f8a0669d34cc44f5a5a3244632e05091364b43de0b4232ef71d13c4e4370079`; `GUI` `ffca6896cc65be702ff4e108541dcfd8f4c58c3a5614563d93166f39dc2312df`; `DASHBOARD` `62e1760b06c4b95d2c600c18d219dd9d314c5299247d5592c0afc91d61f4318d` |
| SHA-256 журналов | `UNIT-QT.log` `fe1bd9f07a7e628b2547660f1a484be200e21354286479fd425d89b7ffef9161`; `audit.log` `8e6c8f2c2b1c536a91bb4d92d3a419bb0e7ab8e895e1f26172215089ca470b07`; последовательный журнал VM `aa66c6771474eb55984cb9e0e9da15c707f6b0a43be731dff44029459ac9202c` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до и после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | запуск QEMU 11:26:55Z, старт гостя 11:28:05Z, `UNIT_QT` RC=0 13:31:39Z, `POWEROFF_REQUEST` 13:31:51Z, выход QEMU 13:31:59Z; всего **2 ч 05 мин 04 с**; `UNIT_QT` ≈2:00:36 |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт репетиции (`ad16064f…`), R2 (`3e2a0b3b…`) и их ТЗ в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `908d8683…`; изменены ровно два файла; SHA-256 обоих новых файлов совпали; `candidate.tar`, `sources.sha256`, `r2.xml`, `unit-qt-environment.txt`, кеш Qt и принятый qcow2 сверены; оверлей создан из принятого кеша |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0ad…`; `TARGET_HEADS=CHANGED` не требовался |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=[]`; история принятого архива `candidate_only=2`, `target_only=0`; цель `candidate_only=15`, `target_only=0`; новых файлов поставки нет — менялись только стенд и тесты |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до/после; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, `ro,noatime`; `qemu-img check` — 0 ошибок (allocated 6,44 %, fragmented 32,73 %, end offset 1 383 989 248) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; `OFFLINE_RC=0` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, обновления остановлены; пакеты и окружение не менялись; входы сверены до/после (`INPUTS_AFTER_RC=0`) |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до и после совпал с `unit-qt-environment.txt`: `ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`, оба diff пусты (38 805 байт); `ENV_BEFORE_RC=0`, `ENV_AFTER_RC=0` |
| `BASELINE_R2` | **PASS** | `r2.xml` SHA-256 `e8e6d9f7…`, 5 648 случаев; `LEGACY` `ok=true`, `baseline_cases=5648`, `missing_tests=[]`, `new_skips=[]`, `added_tests` — ровно 98; все 98 прошли; 96 штатных пропусков сохранены; 9 прежних обязательных регрессий — `passed==cases` |
| `TARGET` | **PASS** | `tests/test_release_ci_summary.py`: **31 passed**, 0 failed/errors/skipped (2,91 с), RC=0; JUnit 31/0/0/0 |
| `PROFILE` | **PASS** | `tests/test_panel_state_profile.py`: **40 passed**, 0/0/0 (71,12 с), RC=0; JUnit 40/0/0/0 |
| `ARCHIVE` | **PASS** | `tests/test_release_archive_panel.py`: **18 passed**, 0/0/0 (2,61 с), RC=0; JUnit 18/0/0/0 |
| `ROLLBACK` | **PASS** | `tests/test_release_panel_snapshot.py`: **23 passed**, 0/0/0 (2,04 с), RC=0; JUnit 23/0/0/0 |
| `PANEL` | **PASS** | 18 случаев по точному списку `CASES` (12 `test_panel` + 6 `test_netcheck`): **18 passed**, 0/0/0 (29,06 с), RC=0; оба журнала SQLite с писателем (`[delete]`, `[wal]`) входят; JUnit 18/0/0/0 |
| `POLL` | **PASS** | `test_stop_during_a_subscription_poll_ends_it_at_once` — **2 passed** (`[off]`, `[auto]`), 0/0/0 (15,04 с), RC=0; JUnit 2/0/0/0 |
| `GUI` | **PASS** | первичная кнопка YouTube+VPN и пресеты YouTube в Qt — **2 passed**, 0/0/0 (5,65 с), RC=0; JUnit 2/0/0/0 |
| `DASHBOARD` | **PASS** | список ответивших серверов и обе темы превью — **3 passed**, 0/0/0 (7,79 с), RC=0; JUnit 3/0/0/0 |
| `UNIT_QT` | **PASS** | `tests/run_unit_ci.sh`: **RC=0**; **5 650 passed, 0 failed, 0 errors, 96 skipped** (5 746 случаев); все 7 групп `CI_SUITE` — RC=0; `unit` 5 526 случаев: **5 430 passed, 96 skipped** (1:54:15, 2 предупреждения `DeprecationWarning` о fork в многопоточном процессе); шесть Qt-групп: 12 + 60 + 94 + 1 + 44 + 9 = **220 passed**, 0 skipped; `GUI_PASS` совпал; итоговый JUnit и `coverage.xml` созданы; покрытие: строки **88,76 %** (44 772/50 439), ветви **83,17 %** (14 362/17 268); длительность ≈2:00:36, внешние лимиты 300m/30m не сработали |
| `LEGACY` | **PASS** | RC=0, `ok=true`; поля `focus` нет; `baseline_cases=5648`; добавлено 98 случаев, `missing_tests=[]`, `new_skips=[]`; `suites`: `unit` 5 430 passed/96 skipped, Qt 220 passed; 9 required — все pass |
| `FOCUSED` | **PASS** | RC=0, `ok=true`; `focus.ok=true`, `reports=8`, `cases=137`; `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]`; поля `focus.added` нет; все 8 отчётов — RC=0, без пропусков; `LEGACY` совпадает с `FOCUSED` без `focus` |
| `UNIT_SUMMARY` | **PASS** | RC=0, `ok=true`; `focus.added={"expected":98,"actual":98,"not_in_focus":[]}`; после исключения только `focus.added` совпадает с `FOCUSED`; отчёт по 5 746 случаям, 5 650 passed, 96 skipped |
| `OMITTED` | **PASS** | ожидаемый RC=2, `ok=false`, `focus.ok=false`; при исключении только `ROLLBACK` из аргументов: `focus.reports=7`, `cases=114`, `focus.added={"expected":98,"actual":98,"not_in_focus":[23 случая test_release_panel_snapshot]}`, `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]`; `baseline` совпал с LEGACY |
| `COUNT` | **PASS** | ожидаемый RC=2, `ok=false`, `focus.ok=false`; при неизменных файлах: `focus.added={"expected":97,"actual":98,"not_in_focus":[]}`; `reports=8`, `cases=137`, `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]` |
| `AUDIT` | **PASS** | RC=0; `AUDIT=PASS BASELINE=5648 ADDED=98 FOCUS=137 OMITTED=23`; все 8 целевых JUnit — точно 31/40/18/23/18/2/2/3 случаев без ошибок/пропусков; 7 RC-строк фаз, 5 JSON-сводок и 9 required-регрессий сверены |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `run_unit_ci`, `pytest`, `coverage`, `test_release_ci_summary`, `test_panel_state_profile`, `test_release_archive_panel`, `test_release_panel_snapshot`, `test_gui_qt`, `test_vpn_ui_dashboard`, `test_daemon` — по 0; входы сверены после; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈8,7 с; QEMU вышел в 13:31:59Z; принятый qcow2, кеш Qt, входы и журнал сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (штатный `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, БД, журналам, трафику и резервной копии отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег, выпуск, изменение настроек и рабочего шлюза не выполнялись; успех регрессии не даёт разрешения на изменение ThinkCentre |

## Целевые группы, `UNIT_QT` и покрытие

Восемь целевых групп запускались отдельными процессами с `XGW_ROOT` и
`QT_QPA_PLATFORM=offscreen`, каждая — с собственным JUnit; все они вошли в
`FOCUSED`/`UNIT_SUMMARY` через `--require-passed`. Девять обязательных регрессий
`LEGACY` (`test_usage` — 5, `test_daemon` — 1, `test_freepool_diary_window` — 2,
`test_freepool_diary_collect` — 1) прошли.

| Группа | JUnit случаев | passed | skipped | errors | failures | RC | Длительность |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `TARGET` | 31 | 31 | 0 | 0 | 0 | 0 | 2,91 с |
| `PROFILE` | 40 | 40 | 0 | 0 | 0 | 0 | 71,12 с |
| `ARCHIVE` | 18 | 18 | 0 | 0 | 0 | 0 | 2,61 с |
| `ROLLBACK` | 23 | 23 | 0 | 0 | 0 | 0 | 2,04 с |
| `PANEL` | 18 | 18 | 0 | 0 | 0 | 0 | 29,06 с |
| `POLL` | 2 | 2 | 0 | 0 | 0 | 0 | 15,04 с |
| `GUI` | 2 | 2 | 0 | 0 | 0 | 0 | 5,65 с |
| `DASHBOARD` | 3 | 3 | 0 | 0 | 0 | 0 | 7,79 с |
| **Итого focus** | **137** | **137** | **0** | **0** | **0** | — | ≈136,2 с |

Полный `run_unit_ci.sh` выполнял шесть Qt-групп и `unit` в чистых окружениях
(каждая — `coverage run --branch --source=src/xgw,vpn_ui`), затем объединил
JUnit и coverage. Qt-группы: `test_gui_poll` 12 (3,48 с), `test_gui_qt` 60
(115,93 с), `test_vpn_ui_map_visibility` 1 (4,67 с), `test_vpn_ui_sidebar` 44
(8,96 с), `test_vpn_ui_window` 9 (26,69 с), `test_vpn_ui_dashboard` 94
(141,48 с) — всего 220 passed, 0 skipped/errors/failures. `unit`: 5 526 случаев
— 5 430 passed, 96 skipped, 0 failed/errors, 6 855,06 с (1:54:15); два
предупреждения — `DeprecationWarning` о `fork()` в многопоточном процессе
(`test_zapret2_management_linux.py::test_processes_compare_revision_inside_file_lock`),
не отказ. Итоговый JUnit: 5 746 случаев — 5 650 passed, 96 skipped, 0
failed/errors. Покрытие: строки 44 772/50 439 = **88,76 %**, ветви
14 362/17 268 = **83,17 %**; `GUI_PASS` по всем шести Qt-группам; `CI_SUITE`
для всех семи групп — RC=0.

Сравнение с JUnit R2 (`e8e6d9f7…`, 5 648 случаев): `baseline_cases=5648`,
`missing_tests=[]`, `new_skips=[]`, добавлено 98 случаев — 3 в `test_panel`
(новый путь `snapshot` и оба сценария конкурентной записи), 40 в
`test_panel_state_profile`, 18 в `test_release_archive_panel`, 23 в
`test_release_panel_snapshot`, 14 в `test_release_ci_summary`; все 98 прошли,
96 прежних штатных пропусков сохранены. `LEGACY` не содержит `focus`;
`FOCUSED` — 8 отчётов/137 случаев; `UNIT_SUMMARY` добавляет только
`focus.added` 98/98; `OMITTED` без `ROLLBACK` даёт RC=2 и ровно 23 новых случая
`test_release_panel_snapshot` в `not_in_focus`; `COUNT` с ожиданием 97 при
фактических 98 — RC=2 и пустой `not_in_focus`. Все условия `AUDIT` выполнены.

## Граница, изоляция и выключение

Гость запущен из дочернего overlay принятого кеша Qt с `-nic none` (только
`lo`); входной диск с `candidate.tar`, `sources.sha256`, `r2.xml` и
`unit-qt-environment.txt` подключён `readonly=on` и смонтирован `ro,noatime`.
`OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; `ENVIRONMENT` до и после совпал с
принятым инвентарём; `sources.sha256` и входы сверены до и после. Принятый
qcow2, кеш Qt и JUnit R2 не менялись; `qemu-img check` — 0 ошибок. `boot_id`
до и после опыта совпал (`BOOT_ID_SAME=1`), значение не публикуется; SHA-256
последовательного журнала — `aa66c677…`.

Основной гость выключен одним `sudo -n systemctl poweroff`; после выключения
временные диски, seed, overlay и pin-каталог удалены, JUnit, coverage, JSON,
логи и итоговый JUnit сохранены локально для следующей приёмки. На хосте
`sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не
выполнялись (`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`); сборка, переустановка, перезапуск,
слияние и выпуск не выполнялись. Нарушений границы нет.

## Вывод

Общая регрессия после `3b892a6d` на архиве `7925cdf1…` прошла: **`UNIT_QT`
RC=0, 5 650 passed, 0 failed, 0 errors, 96 skipped (5 746 случаев)**, все семь
групп RC=0, покрытие 88,76 % строк / 83,17 % ветвей; восемь целевых групп —
137/137 без пропусков и ошибок; `BASELINE_R2` 5 648/0/0/0 с 98 добавленными
случаями; `LEGACY`/`FOCUSED`/`UNIT_SUMMARY` `ok=true`; `OMITTED` и `COUNT` —
ожидаемые RC=2 с 23 и пустым `not_in_focus`; `AUDIT=PASS`; `PIN`, `TREE`,
`TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`,
`CLEANUP`, `SHUTDOWN` — PASS. **Итог — PASS.** Успешная регрессия не даёт
разрешения изменить рабочий шлюз; `SYSTEMD_RELOAD_PENDING` остаётся открытым,
`APPLY=SKIPPED`, установка/слияние/выпуск не выполнялись.
