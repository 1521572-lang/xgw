# ThinkCentre · P2 · Остановка опроса подписок и полный Unit and Qt · R2

Исправленный замер `stop_s` от первого сигнала (`ShutdownTiming.request()`) снял
единственный отказ R1: полный `tests/run_unit_ci.sh` в одноразовой Ubuntu 24.04 VM
завершился **`RC=0`** — **5 552 passed, 0 failed, 0 errors, 96 skipped** (5 648
случаев; ровно ожидаемый набор). Все шесть Qt-групп и `unit` — RC=0; оба варианта
`[off]`/`[auto]` прошли и в `POLL` 5/5, и в трёх повторных прогонах с coverage
(6/6). Контрольные задержки в отдельных процессах подтвердили границу замера:
`CONTROL_before` — RC=0, `before_stop_s=2,81 с`, `total_s=3,08 с`, `stop_s=0,27 с`;
`CONTROL_background` — RC=1 только по `assert 0 <= stop_s < 2`, `stop_s=2,48 с`,
`phases_s.background=2,20 с`. Focus-группы: **`POLL` 5/5**, **`TARGET` 17/17**,
**`CONTRACT` 98/98**, **`GUI` 2/2**, **`DASHBOARD` 3/3**; `LEGACY` `ok=true` и
RC=0; `UNIT_SUMMARY` `ok=true` и RC=0 (`focus` 5 отчётов, 125 случаев); `DUPLICATE`
дал ожидаемые RC=2, `ok=false`, `error=invalid_or_inconsistent_release_reports`;
`PRIOR_INVENTORY` подтвердил 5 648 прежних случаев и пустые `missing_tests`,
`added_tests`, `new_skips`. **`PIN`, `TARGET_HEADS`, `TREE`, `IMAGE`, `PACKAGES`,
`OFFLINE_GUEST`, `CONTROL_before`, `CONTROL_background`, `POLL`, `REPEAT`, `TARGET`,
`CONTRACT`, `GUI`, `DASHBOARD`, `UNIT_QT`, `LEGACY`, `UNIT_SUMMARY`, `DUPLICATE`,
`PRIOR_INVENTORY`, `CLEANUP`, `SHUTDOWN` — PASS; итог — `PASS`.** `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; успех не снимает
блокировку установки на ThinkCentre и не разрешает слияние.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-combined-ci-evidence-r2-2026-12-21-3b892a6d` |
| SHA ТЗ (коммит публикации карточки и бандла) | `9a7fa59a7af54e75a5b2d351be2127886831cb35` |
| Предыдущий отчёт | `86b4b37910df5969b7b75cda90a45db54a425d11` — `2026-12-21T0400Z_p2-combined-ci-evidence.md` |
| Предыдущее ТЗ | `cb0f00f32bd20fe95044d5d99d779d548ed6a326` |
| Кандидат | `3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f` |
| Родитель и предок бандла | `7b521154ee2dc5a1167867ce3d754740a95c00cd` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-stop-timing-20261221`; `59bb038a2574375c96f8ceda55e7c5c57059f82f1523e3c5bbd599d9ba3e4216` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `34d1a49f7cdfaed04499cdc40ee4d1bd3a59fdaf079866ef8c25bcf0ed716e75`; изменён ровно один файл `tests/test_daemon.py` (+26/−5) |
| Ревизия и отчёт принятого архива | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c`; SHA-256 архива `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| `main` и `integration/proton-ui-20261211` | обе фактические головы `30bff0adb238e87b833bdc267fc7cb5741235d5e`; совпали с закреплённой (`TARGET_HEADS=MATCH`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены до/после; overlay создан помощником из кеша |
| Историческая база | SHA-256 `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d`, **5 539 случаев**; вторая величина `dfa17b974bcf5385ef2be07eaf055e5df27599fb` — базовая ревизия Unit и Qt (`codex/noble-unit-qt-baseline-20261219`) |
| JUnit первого прогона | SHA-256 `b1e223ac0b5a524e6b72a9fc2f5337d5d1eb6f0c902a28db20c5872d1c3055cc`, 5 648 случаев; передан read-only и сверен до/после |
| SHA-256 итогового JUnit / coverage | `e8e6d9f7f3612185bebaa3afff04e1fc75f4fdc18fa2763aa55a00a7ad9c7481` / `97f3ad73fd3b6620be24caf3f752be8c1c4e877c7fda21883c7af19634820578` |
| SHA-256 пяти целевых JUnit | `TARGET` `2a1894797efbab084362375e774a0343d961c6b0d442eb6c20f8a91d2f251082`; `CONTRACT` `1ae1098ba7a40bd67e201881dc21870853148b9e960ec7be34d0781ce9b64962`; `GUI` `642e6448434fb8a93b6f92334fe154db8488ce115935c009089321729310b910`; `DASHBOARD` `5cd84ec913521c7fb090e3d4608377cebb76337cea67f76b11add2038c40902b`; `POLL` `cadfad4537fc417196d946249522d02a4fbbdf90c4fee89f7ee1255bc1483118` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id` `ea9a2c38-ff1e-4836-8945-8c2695515ac0` |
| Окно VM | запуск QEMU 04:16:29Z, старт гостя 04:17:48Z, `POWEROFF_REQUEST` 06:34:49Z, выход QEMU 06:34:57Z; всего 2 ч 18 мин 28 с; `UNIT_QT` ≈2:13:27; внешний предел 300m и `XGW_CI_QT_TIMEOUT=30m` не сработали, код 124 не возникал |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; предыдущий отчёт — предок ТЗ, `cb0f00f3` — предок отчёта, бандл предыдущего ТЗ сверен; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `7b521154`; изменён ровно `tests/test_daemon.py`; `candidate.tar`, `sources.sha256`, оба JUnit и кеш Qt сверены; overlay создан из кеша |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0ad…`, совпали с закреплённой; `TARGET_HEADS=CHANGED` не требовался |
| `TREE` | **PASS** | `TREE.json`: `ok=true`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=[]`; история `accepted` 0/4, `target` 0/9 (`target_only=0`); `TREE_RC=0` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до/после; оверлей из кеша Qt; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, `ro,noatime`; `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, apt-обновления остановлены штатным помощником; пакеты и окружение не менялись; входы сверены до/после |
| `CONTROL_before` | **PASS** | отдельный процесс с задержкой 2,2 с до входа в `Daemon.run`: один маркер `POLL_CONTROL before`, RC=0; `before_stop_s=2,8127 с`, `total_s=3,0817 с`, `stop_s=0,2682 с` (`<2`); отмена и инвентарь подтверждены |
| `CONTROL_background` | **PASS** | отдельный процесс с задержкой 2,2 с в `_drain_background_on_stop`: один маркер `POLL_CONTROL background`, RC=1; единственное падение — `assert 0 <= stop_s < 2`; `stop_s=2,4850 с`, `phases_s.background=2,204 с`; других ошибок нет |
| `POLL` | **PASS** | **5 passed**, 0 failed/skipped (12,85 с), RC=0; `[off]` и `[auto]` плюс три соседних контракта остановки; JUnit `POLL.xml` |
| `REPEAT` | **PASS** | три прогона (`PYTHONHASHSEED=1,2,3`) под `coverage run --branch` для `[off]`/`[auto]`: **6 passed**, 0 failed/skipped, все RC=0; данные coverage сохранены |
| `TARGET` | **PASS** | `tests/test_release_ci_summary.py`: **17 passed**, 0 failed/skipped (3,56 с), RC=0 |
| `CONTRACT` | **PASS** | 5 + 68 + 18 + 1 + 6 = **98 passed**, 0 failed/skipped (12,67 с), RC=0; порядок сохранён |
| `GUI` | **PASS** | 2 целевых GUI-теста zapret2: **2 passed**, 0 failed/skipped (8,37 с), RC=0 |
| `DASHBOARD` | **PASS** | обе темы и список ответивших серверов: **3 passed**, 0 failed/skipped (16,69 с), RC=0 |
| `UNIT_QT` | **PASS** | `tests/run_unit_ci.sh`: **RC=0**; **5 552 passed, 0 failed, 0 errors, 96 skipped** (5 648 случаев); группы: `test_gui_poll` 12, `test_gui_qt` 60, `test_vpn_ui_dashboard` 94, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44, `test_vpn_ui_window` 9, `unit` **5 332 passed, 96 skipped**; `UNIT_QT` ≈2:13:27, `unit` 7 511,84 с (2:05:12); `GUI_PASS` по всем шести Qt-группам; итоговый JUnit и `coverage.xml` созданы; покрытие: строки **88,76 %** (44 761/50 429), ветви **83,15 %** (14 357/17 266) |
| `LEGACY` | **PASS** | RC=0, `ok=true`; поля `focus` нет; `baseline_cases=5539`, `added_tests=109`, `missing_tests=[]`, `new_skips=[]`; все 9 прежних обязательных регрессий прошли |
| `UNIT_SUMMARY` | **PASS** | RC=0, `ok=true`; за вычетом `focus` объект совпал с LEGACY; `focus`: `ok=true`, `reports=5`, `cases=125`, `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]`; все пять исходных JUnit — RC=0 и без пропусков |
| `DUPLICATE` | **PASS** | при полном валидном прогоне один GUI-отчёт передан дважды: RC=2, `ok=false`, `error=invalid_or_inconsistent_release_reports` — ровно ожидаемое поведение |
| `PRIOR_INVENTORY` | **PASS** | RC=0, `ok=true`; сравнение с сохранённым JUnit первого прогона (`b1e223ac…`): `baseline_cases=5648`, `added_tests=[]`, `missing_tests=[]`, `new_skips=[]`; все 5 648 случаев совпали по составу, прежний единственный failure теперь passed |
| `CLEANUP` | **PASS** | `WORKDIR_REMOVED=1`; временных каталогов `0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `run_unit_ci`, `pytest`, `coverage`, тестовых модулей (`test_release_ci_summary`, `test_gui_qt`, `test_vpn_ui_dashboard`, `test_daemon`) — по 0; входы сверены до/после; после проверки удалены overlay, seed, диски и pin-каталог |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 6,32 %, fragmented 32,82 %, end offset 1 357 971 456); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈8,4 с; принятый qcow2, кеш Qt, оба JUnit и входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; все привилегированные операции — только внутри гостя (`systemctl poweroff`); на хосте — git, `qemu-img`, контрольные суммы, запуск QEMU и публикация |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет/класс планирования QEMU не менялись (процесс работал с `nice=0`); `renice`, `chrt` и подобные команды не применялись |
| `HOST_RELOAD` | **SKIPPED** | на хосте не выполнялись команды systemd, не читались и не менялись службы, панель, настройки, логи и трафик; `SYSTEMD_RELOAD_PENDING` не проверялся и остаётся открытым по последней живой сверке |
| `APPLY` | **SKIPPED** | слияние, выпуск, пересборка принятого архива, установка и изменение шлюза не выполнялись; успех проверки не даёт разрешения на изменение ThinkCentre |

## Граница замера и `POLL_STOP`

Замер `stop_s` теперь идёт от `ShutdownTiming.request()` — того же первого сигнала,
что у CLI, — до возврата `Daemon.run` со всеми фазами очистки; время до сигнала
(`before_stop_s`) и повторное открытие SQLite тестом (`reopen_s`) учитываются
отдельно. Ранее порог `total_s < 2` включал посторонние затраты, что и дало отказ R1
(`total_s=2,34 с`). В R2 все 8 штатных измерений (`POLL` + три `REPEAT`) прошли,
`failed_phases=[]`, `cancel_set=true`, `cancelled=true`, каждое `stop_s < 2 с`.

| Вариант | Прогонов | `before_stop_s`, диапазон | `stop_s`, диапазон | `reopen_s`, диапазон | `total_s`, диапазон |
| --- | --- | --- | --- | --- | --- |
| `[off]` | 4 | 0,413–1,009 с | **0,269–0,774 с** | 0,0004–0,0368 с | 0,682–1,685 с |
| `[auto]` | 4 | 0,391–0,694 с | **0,299–0,620 с** | 0,0004–0,0126 с | 0,747–1,316 с |

Самое медленное завершение: `[off]` — `stop_s=0,774 с` (REPEAT-1), фазы:
`finish_tick=0,773 с`, `store=0,001 с`, остальные 0; `[auto]` — `stop_s=0,620 с`
(REPEAT-3), фазы: `finish_tick=0,614 с`, `background=0,005 с`, остальные 0.
Самый долгий полный цикл: `[off]` `total_s=1,685 с` (REPEAT-3), `[auto]`
`total_s=1,316 с` (REPEAT-3); во всех случаях доминирует `finish_tick`.

Контроль границы подтверждён: при задержке 2,2 с **до** входа в `Daemon.run`
`before_stop_s=2,813 с` и `total_s=3,082 с`, но `stop_s=0,268 с` — тест проходит;
при задержке 2,2 с **в** `_drain_background_on_stop` `stop_s=2,485 с` и
`phases_s.background=2,204 с` — единственное падение `assert 0 <= stop_s < 2`.
Контрольные запуски не включены в пять целевых JUnit.

## `UNIT_QT` и отличия от предыдущего прогона

Полный прогон завершился **RC=0** за ≈2:13:27: **5 552 passed, 0 failed, 0 errors,
96 skipped**; 5 648 случаев — тот же набор, что в R1, при сохранении 96 штатных
пропусков. Оба варианта опроса (`[off]`, `[auto]`) прошли как в `POLL`, так и в
`REPEAT`, и в общем `unit`-прогоне. Qt-группы: 12 + 60 + 94 + 1 + 44 + 9 = 220
passed; `unit` — 5 332 passed, 96 skipped. Покрытие: строки 88,76 % (44 761/50 429)
— без изменений; ветви 83,15 % (14 357/17 266) — **+1 покрытая ветвь** относительно
R1 (14 356/17 266), что согласуется с новым замером `ShutdownTiming.request()`.

Отличия от полного прогона R1: было 5 551 passed, **1 failed**, 96 skipped; стало
5 552 passed, **0 failed**, 96 skipped — единственный прежний отказ
`test_stop_during_a_subscription_poll_ends_it_at_once[off]` теперь проходит;
набор случаев и пропуски не изменились. Относительно исторической базы 5 539
случаев: добавлено 109 случаев, 100 из них прошли в R1 и ещё один (исправленный
тайминг-тест) — в R2; 8 новых штатных пропусков; прежние 96 пропусков (88 базовых
+ 8 новых) сохранены, `missing_tests=[]`, `new_skips=[]`.

## Изоляция, сохранность и публикация

Гость запущен из дочернего overlay принятого кеша Qt с `-nic none` (только `lo`);
входной диск с `candidate.tar`, `sources.sha256`, обоими JUnit и окружением
смонтирован `ro,noatime`; SHA-256 кандидата, обоих JUnit и входов сверялись до и
после. Контрольные и обычные запуски фиксировались раздельно, в пять целевых JUnit
не включались. Принятый qcow2, кеш Qt, оба JUnit и входы не изменились;
`qemu-img check` — 0 ошибок; после выключения временные диски, seed, overlay и
pin-каталог удалены, JUnit, coverage, JSON и логи сохранены локально. На хосте
`sudo` и изменение приоритета не применялись (`HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`), команды systemd и обращения к ThinkCentre не
выполнялись (`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`).

## Вывод

R2 подтвердил исправленный замер: полный `UNIT_QT` — **5 552 passed, 0 failed,
96 skipped**, все семь групп RC=0; `POLL` 5/5 и `REPEAT` 6/6, каждое `stop_s`
0,269–0,774 с (`<2`), `failed_phases=[]`; контроли дали ожидаемые RC=0 и RC=1;
`LEGACY`/`UNIT_SUMMARY` `ok=true`, `PRIOR_INVENTORY` 5 648/0/0/0; `TARGET` 17/17,
`CONTRACT` 98/98, `GUI` 2/2, `DASHBOARD` 3/3; `TREE`, `TARGET_HEADS`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `CLEANUP`, `SHUTDOWN` — PASS. Итог — **`PASS`**.
Слияние, выпуск, пересборка и установка не разрешены; `SYSTEMD_RELOAD_PENDING` на
ThinkCentre остаётся открытым до отдельного решения владельца.
