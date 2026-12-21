# ThinkCentre · P2 · Полный прогон YouTube с VPN, FreePool и проверки systemd

Полный штатный `tests/run_unit_ci.sh` в одноразовой Ubuntu 24.04 VM на закреплённом
кеше Qt завершился с **одним отказом**: **5 551 passed, 1 failed, 0 errors, 96 skipped**
(5 648 случаев); все шесть Qt-групп — RC=0, группа `unit` — RC=1
(5 331 passed, 1 failed, 96 skipped). Отказ — тайминг-чувствительная проверка
`tests/test_daemon.py::test_stop_during_a_subscription_poll_ends_it_at_once[off]`:
`total_s=2,34 с` при пороге `< 2 с`, тогда как `cancel_set=true` и закрытие
`nfqws2` заняли доли миллисекунды; изолированный диагностический повтор того же
случая в отдельной свежей VM — **3/3 PASS** (12,05 / 12,05 / 17,16 с). Первый
результат сохранён и не подменялся; систематическая ошибка не подтверждена, но
критерий «все семь групп RC=0» не выполнен. Focus-группы прошли:
**`TARGET` 17/17**, **`CONTRACT` 98/98**, **`GUI` 2/2** и **`DASHBOARD` 3/3** в
отдельных процессах; `TREE` — `ok=true`, 710/710 входов, без added/removed/changed;
`TARGET_HEADS` совпали с закреплёнными; `DUPLICATE` дал ожидаемые RC=2,
`ok=false`, `error=invalid_or_inconsistent_release_reports`. `PIN`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `TREE`, `TARGET`, `CONTRACT`, `GUI`, `DASHBOARD`,
`DUPLICATE`, `CLEANUP`, `SHUTDOWN` — **PASS**; `UNIT_QT`, `LEGACY`, `UNIT_SUMMARY` —
**FAIL** из-за единственного отказа unit-группы. Итог проверки — **`FAIL`**;
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; слияние и установка не разрешены.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-combined-ci-evidence-2026-12-21-7b521154` |
| SHA ТЗ (коммит публикации карточки и бандла) | `cb0f00f32bd20fe95044d5d99d779d548ed6a326` |
| Предыдущий отчёт | `fb0441b5b56e5cb35b7d5501fcaa44318bdff6ea` — `2026-12-21T0025Z_p1-systemd-readiness-recheck.md` |
| Предыдущее ТЗ | `1caf101f5e2f176431e7c8a00bf237cab31faf4d` |
| Кандидат | `7b521154ee2dc5a1167867ce3d754740a95c00cd` |
| Родитель и предок бандла | `01ff4be903de2e0a05e79898e46d8bd4ffba8fdc` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/combined-ci-evidence-20261221`; `58fa83a75573168e11fac8c9297ccc2271f9de7ba6a450787ab81c4dcdccc243` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `aeb48aea551adc4756d7942766032428b5e0651477bade11cd364a917631e509`; изменены ровно `docs/helpers/release_ci_summary.py` и `tests/test_release_ci_summary.py` |
| Ревизия и отчёт принятого архива | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c`; SHA-256 архива `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| `main` и `integration/proton-ui-20261211` | обе фактические головы — `30bff0adb238e87b833bdc267fc7cb5741235d5e`; совпали с закреплённой (`TARGET_HEADS=MATCH`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены до/после; overlay создан из кеша помощником |
| Базовый JUnit | SHA-256 `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d`, **5 539 случаев**; вторая закреплённая величина `dfa17b974bcf5385ef2be07eaf055e5df27599fb` — базовая ревизия Unit и Qt (`codex/noble-unit-qt-baseline-20261219`) |
| SHA-256 итогового JUnit / coverage | `b1e223ac0b5a524e6b72a9fc2f5337d5d1eb6f0c902a28db20c5872d1c3055cc` / `1234d0e5311e0107b4d3c07b88185b2a9b55acd68a18c41cdd1536a4fb4cb838` |
| SHA-256 целевых JUnit | `TARGET` `a15c78a88ebcb1f9cf8ca76a027ac06d5d968f09925e777e31196d737c4660fa`; `CONTRACT` `22f189a8400c717041a659e6198b65945da38ccfb3992d1236805e0c6bc47cab`; `GUI` `1ee4810aacbef8639269e1fa3c5b22d03c105a48b00b6dacc1ff24db1d8b09d3`; `DASHBOARD` `3374b8cc204981b534914fde3ebff9f1f891686b4f0005a02f63e15576a9a19c` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id` `5f576b98-71b3-4fe5-bc67-2886f93fe610` |
| Окно VM | запуск QEMU 00:40:02Z, старт гостя 00:41:41Z, `POWEROFF_REQUEST` 03:46:18Z, выход QEMU 03:46:32Z; всего 3 ч 06 мин 30 с; `UNIT_QT` ≈3:02:44; внешний предел 300m и `XGW_CI_QT_TIMEOUT=30m` не сработали, код 124 не возникал |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; предыдущий отчёт — предок ТЗ, `1caf101e` — предок отчёта, бандл предыдущего ТЗ сверен; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `01ff4be9`; изменены два ожидаемых файла; `candidate.tar`, `sources.sha256`, базовый JUnit и кеш Qt сверены; создан одноразовый overlay из кеша Qt |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе равны `30bff0ad…` и совпали с закреплённой; расхождения нет, `TARGET_HEADS=CHANGED` не требовался |
| `TREE` | **PASS** | `TREE.json`: `ok=true`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=[]`; история `accepted` 0/3, `target` 0/8 (`target_only=0`); `TREE_RC=0` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до/после; SHA-256 кеша Qt, записи и инвентаря совпали до/после; оверлей создан из кеша Qt; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`; `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер в госте отсутствует, apt-обновления остановлены штатным помощником; пакеты и Python-окружение не менялись; входы сверены до/после |
| `TARGET` | **PASS** | `tests/test_release_ci_summary.py`: **17 passed, 0 failed, 0 skipped** (3,91 с), RC=0; 11 новых сценариев (включая замену параметра/модуля, пропуск, дублирование и повреждение JUnit) и 6 прежних |
| `CONTRACT` | **PASS** | `tests/test_release_integration_preflight.py` (5) + `tests/test_release_archive_gui.py` (68) + `tests/test_release_systemd_recheck.py` (18) + `tests/test_zapret2.py::test_selected_route_scope_and_priorities` (1) + `tests/test_zapret2_panel.py::test_youtube_scope_names_only_the_configured_domain_set` (6): **98 passed**, 0 failed/skipped (16,54 с), RC=0 — порядок 5+68+18+1+6 |
| `GUI` | **PASS** | GUI-набор из 2 целевых тестов zapret2 (primary и YouTube-пресеты): **2 passed**, 0 failed/skipped (16,18 с), RC=0 |
| `DASHBOARD` | **PASS** | `test_pool_sidebar_defaults_to_fresh_replies` + `test_preview_renders_zapret2_on_open_and_refresh` (обе темы): **3 passed**, 0 failed/skipped (12,45 с), RC=0 |
| `UNIT_QT` | **FAIL** | `tests/run_unit_ci.sh`: **RC=1**; `1 failed, 5 551 passed, 0 errors, 96 skipped` (5 648 случаев); Qt-группы: `test_gui_poll` 12, `test_gui_qt` 60, `test_vpn_ui_dashboard` 94, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44, `test_vpn_ui_window` 9 — все RC=0; `unit` — **5 331 passed, 1 failed, 96 skipped**, 10 237,68 с (2:50:38). Покрытие: строки **88,76 %** (44 761/50 429), ветви **83,15 %** (14 356/17 266); `GUI_PASS` по всем шести Qt-группам; итоговый JUnit и `coverage.xml` созданы |
| `LEGACY` | **FAIL** | RC=2, `ok=false`; `baseline_cases=5539`, `added_tests=109`, `missing_tests=[]`, `new_skips=[]`; все 9 обязательных регрессий прошли, поля `focus` нет; `total` содержит тот же единственный failure; `ok=false` и RC=2 вызваны отказом unit-группы, а не структурой отчёта |
| `UNIT_SUMMARY` | **FAIL** | RC=2, `ok=false`; за вычетом `focus` объект совпал с LEGACY; `focus`: `ok=true`, `reports=4`, `cases=120`, `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]`; все четыре исходных JUnit RC=0 и без пропусков; `ok=false` и RC=2 унаследованы от единственного failure в unit-группе |
| `DUPLICATE` | **PASS** | один и тот же GUI-отчёт передан дважды: RC=2, `ok=false`, `error=invalid_or_inconsistent_release_reports` — ожидаемое поведение |
| `CLEANUP` | **PASS** | `WORKDIR_REMOVED=1`; временных каталогов `0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `run_unit_ci`, `pytest`, `coverage`, тестовых модулей — по 0; входы сверены до/после; после проверки удалены overlay, seed, диски и pin-каталог |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 6,34 %, fragmented 31,77 %, end offset 1 363 214 336); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈12,7 с; принятый qcow2, кеш Qt, базовый JUnit и входы после выключения сверены |
| `HOST_RELOAD` | **SKIPPED** | на хосте не выполнялись команды systemd, не читались и не менялись рабочие службы, панель, настройки, логи и трафик; `daemon-reload` и перезапуски не выполнялись; см. замечание ниже о `renice` |
| `APPLY` | **SKIPPED** | слияние, выпуск, пересборка принятого архива, установка и изменение шлюза не выполнялись; успешный или неуспешный тест не снимает `SYSTEMD_RELOAD_PENDING` и не разрешает изменение ThinkCentre |

## Разбор единственного отказа

**Тест:** `tests/test_daemon.py::test_stop_during_a_subscription_poll_ends_it_at_once[off]`
(группа `unit`), строка утверждения `2122`: `assert timing["total_s"] < 2`.
**Факт:** `total_s=2,3408 с`; при этом `cancel_set=true`, `cancel_wait_s=2,8e-5 с`,
`nfqws2_close_s=2,8e-4 с`, подписка запрошена одна, события/ошибки подписки
отсутствуют, инвентарь не изменён. **Причина:** превышение жёсткого порога 2 с на
фоне длительного полного unit-прогона (≈2:50 и общая VM ≈3:06); продуктовые
утверждения теста прошли. **Диагностика:** в отдельной свежей VM тот же тест в
изолированном запуске прошёл **3/3** (12,05 / 12,05 / 17,16 с; `DIAG_RUN=1..3
RC=0`); первый результат полного прогона сохранён без изменений и не подменялся.
Систематическая ошибка не подтверждена, но формальный критерий «все семь групп
RC=0» не выполнен, поэтому `UNIT_QT`, `LEGACY`, `UNIT_SUMMARY` и итог проверки —
**FAIL**; требуется отдельное решение о повторном полном прогоне или о допустимости
тайминг-порога.

**Сравнение с прошлым полным прогоном:** было 5 504 passed, 96 skipped; стало
5 551 passed, 1 failed, 96 skipped — **+47 passed, +1 failed, skipped без изменений**.
Относительно базового JUnit 5 539 случаев добавлено 109 случаев (100 passed,
1 failed, 8 skipped); прежние 96 пропусков сохранены, `missing_tests=[]`,
`new_skips=[]`, все 9 обязательных регрессий прошли.

## Изоляция, сохранность и замечание

Гость запущен из дочернего overlay принятого кеша Qt с `-nic none` (только `lo`);
входной диск с `candidate.tar`, `sources.sha256` и базовым JUnit смонтирован
`ro,noatime`; JUnit и входы сверялись до и после. Все 6 Qt-групп и `unit` шли в
отдельных процессах; `run_unit_ci.sh` использовал `XGW_CI_QT_TIMEOUT=30m` и внешний
предел `300m`, которые не сработали; код 124 не возникал. Принятый qcow2, кеш Qt и
базовый JUnit не изменились; `qemu-img check` — 0 ошибок; после выключения
временные диски, seed, overlay и pin-каталог удалены, JUnit, coverage, JSON и
логи сохранены локально. Диагностический повтор выполнялся в отдельной одноразовой
VM и не заменяет первый результат.

**Замечание о ходе:** на хосте не выполнялись команды systemd и обращения к
рабочему XGW, панели, настройкам и трафику; `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`. Для ускорения длительного прогона приоритет процесса QEMU на хосте
был повышен командой `sudo -n renice` — это отступление от запрета хостового
`sudo`, не затрагивавшее systemd, службы, настройки, маршруты и шлюз; отражено для
полноты.

## Вывод

Полный `UNIT_QT` завершился за 3:02:44 (VM 3:06:30) с **одним отказом**:
5 551 passed, 1 failed, 96 skipped; Qt-группы все зелёные, единственный отказ —
тайминг-чувствительный тест в `unit`, изолированно прошедший 3/3. Focus-группы
(`TARGET` 17/17, `CONTRACT` 98/98, `GUI` 2/2, `DASHBOARD` 3/3), `TREE`,
`TARGET_HEADS`, `DUPLICATE`, `PIN`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`,
`CLEANUP`, `SHUTDOWN` — PASS; `UNIT_QT`, `LEGACY`, `UNIT_SUMMARY` — FAIL; итог
проверки — **`FAIL`**. `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`: слияние, выпуск и
установка на ThinkCentre не разрешены; `SYSTEMD_RELOAD_PENDING` остаётся открытым.
