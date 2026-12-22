# ThinkCentre · P1 · Повтор PAIR для устойчивости HEALTHY

**Итог — PASS.** `PAIR` — **9/9 passed** за 54,14 с, RC=0, без ошибок, отказов и
пропусков; в журнале шесть записей `ONE_SHOT` и шесть `SERIES`. Оба одиночных
вызова — `reference` и `candidate` — совпали: `MISSING` (поля нет) —
`blocked_by=["XGW_RESTART_STATE_UNKNOWN"]`, `ready=false`; `REQUESTED`
(`true`) — `["XGW_RESTART_PENDING"]`, `ready=false`; `CLEAR` (`false`) —
`[]`, `ready=true`. Шесть серий дали ожидаемые результаты: `STABLE` — 16/15,
`stable=true`, `[]`, `INCOMPLETE`; `PENDING` — 16/15, `stable=true`,
`["SYSTEMD_RELOAD_PENDING"]`, `BLOCKED`; `FROZEN` — 190 с, 1/18,
`XGW_HEALTH_OBSERVATION_NOT_FRESH`, `ready=false`; `FLAP` — 120 с, 6/6,
`XGW_HEALTH_STATE_CHANGED`; `REPLACED` — 120 с, 6/6,
`XGW_MEMBERS_CHANGED`; `RESTART` — 300 с, 16/15,
`SYSTEMD_DAEMON_CHANGED_DURING_READ`; `checkpoints=0` во всех; дерево и снимки
не менялись, 636 файлов и 10 unit-файлов совпали. `PIN`, `TREE` (710/710,
история 6/0 и 31/0), `TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`,
`ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`; шесть ранее
принятых групп и 169 случаев не повторялись. `SYSTEMD_RELOAD_PENDING` остаётся
за владельцем; проверка на фикстурах не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-stable-health-pair-2026-12-22-d125812f` |
| SHA ТЗ | `7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7` |
| Кандидат | `d125812f5eb152d766bef93c77b419a6deaaf77f` |
| Родитель | `86f356091e893f76cfcd255be22286f68cf5737d` |
| Исходная версия одиночной проверки | `691459650408bd38a73d48d6402095c2e33a8aa9` |
| Предыдущий отчёт и ТЗ | `7f940298024c61b862b36653972c094196127095` (MD `cf917e477d0417961e787578b20f98fd49bc9fae54b12d32d5e93bcfcb93b863`, JSON `4833cb4c5dc2fd9f12020a347a624633ce2e43635a28ab998601432e8c75dac5`) и `0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/stable-health-pair-20261222`; `fa904f96cacbc94695f22dc9aed6f431fdb9ef1d80a8fcd29e0ee4955d2b5a0d` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543`; изменён ровно 1 файл — `tests/release_stable_health_pair.py` `f1862462…`; `docs/helpers/`, `tests/test_release_stable_health.py`, `install_code_runtime.py` не менялись относительно родителя/исходной версии |
| SHA-256 parent.tar | `bd8fadb93a6436b59da8c1b6484ef3095fb7483a8644afe6f707673a360b5b7a` |
| SHA-256 reference.tar | `dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5` |
| SHA-256 `sources.sha256` | `9e1b037227a5a9d948ed7c26ffa20962f886e366c1427aa65d196e58f86bb771` |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| Архив выборочной маршрутизации R2 | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, 2 214 124 байта |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| `PAIR.xml` / `PAIR.log` | `2a6819cafac8451aeddc52ff8d602afe8a531bcbb5ecde70d9b272650d852c13` / `e3f4ee86f2ad358a47cf755461766ec01fcac5a4cc0ce4a0d4040afb6bad3aac` |
| Новый последовательный журнал | `serial.log` `5634c52406216fa73c9f040aa0c8bc80ba40a7016158479910a9e48f90d8d66b` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 04:54:07–04:55:47Z (1 мин 40 с; старт гостя 04:54:35Z); `POWEROFF_REQUEST` 04:55:43Z, QEMU вышел 04:55:47Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `7f940298…`, `report^` = `91163dda…`, `report^^` = `0f53b9d8…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменён 1 файл; `parent^` = `reference`; `docs/helpers`, `tests/test_release_stable_health.py`, `install_code_runtime.py` не менялись; отчёт репетиции `3d82b624…` в истории; `candidate.tar`, `reference.tar`, parent.tar, baseline/upgrade, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=6`, `target_only=0`; от `30bff0ad` — `candidate_only=31`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,92 % allocated, 14,07 % fragmented, end offset 198 967 296) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PAIR` | **PASS** | `PAIR RC=0`, `PAIR.xml`: **9/9 passed**, 0 failed/errors/skipped, `9 passed in 54.14s`; `ONE_SHOT` 6 записей, `SERIES` 6 записей; оба одиночных вызова и все шесть серий совпали с ожиданиями; дерево/снимки не менялись, 636 файлов и 10 unit-файлов; `JUNIT_AUDIT=PASS` |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `release_stable_health_pair` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | шесть ранее принятых групп (169 случаев), полный Unit и Qt, маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Одиночные вызовы: обе версии

| Снимок | `reference` (`69145965`) | `candidate` (`d125812f`) | `ready` |
| --- | --- | --- | --- |
| `MISSING`, поля нет | `blocked_by=reasons=["XGW_RESTART_STATE_UNKNOWN"]` | `blocked_by=reasons=["XGW_RESTART_STATE_UNKNOWN"]` | false |
| `REQUESTED`, `true` | `blocked_by=reasons=["XGW_RESTART_PENDING"]` | `blocked_by=reasons=["XGW_RESTART_PENDING"]` | false |
| `CLEAR`, `false` | `blocked_by=reasons=[]` | `blocked_by=reasons=[]` | true |

Обе версии совпали попарно после удаления только `snapshot_age_s`.
Прежнее предположение о двух одновременных причинах для отсутствующего поля
не подтвердилось: фактически только `XGW_RESTART_STATE_UNKNOWN` (условие
`pending_restart is not True` при `None` выполняется, а
`type(None) is bool` — нет). Первый FAIL сохранён в истории.

## Шесть серий

| Серия | Время модели, с | Завершено / повторено | `checkpoints` | `observed_s` / `measurement_span_s` | `stable` | `reason` | `blocked_by` | `ready` | `window_check` |
| --- | ---: | --- | ---: | --- | --- | --- | --- | --- | --- |
| `STABLE` | 300 | 16 / 15 | 0 | 300 / 300 | true | — | `[]` | true | `INCOMPLETE` |
| `PENDING` | 300 | 16 / 15 | 0 | 300 / 300 | true | — | `["SYSTEMD_RELOAD_PENDING"]` | true | `BLOCKED` |
| `FROZEN` | 190 | 1 / 18 | 0 | 0 / 0 | false | `XGW_HEALTH_OBSERVATION_NOT_FRESH` | `["XGW_HEALTH_OBSERVATION_NOT_FRESH"]` | false | `BLOCKED` |
| `FLAP` | 120 | 6 / 6 | 0 | 100 / 100 | false | `XGW_HEALTH_STATE_CHANGED` | `["XGW_HEALTH_STATE_CHANGED"]` | true | `BLOCKED` |
| `REPLACED` | 120 | 6 / 6 | 0 | 100 / 100 | false | `XGW_MEMBERS_CHANGED` | `["XGW_MEMBERS_CHANGED"]` | true | `BLOCKED` |
| `RESTART` | 300 | 16 / 15 | 0 | 300 / 300 | false | `SYSTEMD_DAEMON_CHANGED_DURING_READ` | `["SYSTEMD_DAEMON_CHANGED_DURING_READ"]` | true | `BLOCKED` |

В `STABLE` `window_check.state=INCOMPLETE`, так как директивы и ярлыки в
`PAIR` намеренно пропущены; `PENDING` сохраняет отдельную блокировку systemd;
`FROZEN` — единственная серия с `ready=false` у последнего снимка. Дерево и
снимки после каждого сценария не менялись, 636 файлов базовой версии и 16
изменений между архивами совпали, 10 unit-файлов совпали. Модельное время
(120–300 с) отделено от длительности VM (100 с) и `PAIR` (54,14 с).

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PAIR.xml` | 9/9 passed | `2a6819cafac8451aeddc52ff8d602afe8a531bcbb5ecde70d9b272650d852c13` |
| `PAIR.log` | 6 × `ONE_SHOT`, 6 × `SERIES` | `e3f4ee86f2ad358a47cf755461766ec01fcac5a4cc0ce4a0d4040afb6bad3aac` |
| `card-BC.log` | — | `d1e674ee3223950de18a10044a6ca560eb952e2f6f3b1c56ba4d67e4425a5f88` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `09d8bc50fe8ccddaaa66aed93a1ff4d73a8f527556e67da87ad05488978a9326` / `1d27c03f6a1a2c1778beb1e02be35d96caa4ee2732f0134ec648765da687bb91` |
| `cleanup.log` | — | `2bc8ebb4e1bd048c758646a9463792d9c53beef176e18b04c77496e06dfad88a` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `5634c52406216fa73c9f040aa0c8bc80ba40a7016158479910a9e48f90d8d66b` / `cf8f477ab9ddece7bdba5158fd70e49702ea09f88db08a02f5b6a22775404ed5` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `4633bfd229e9d8a5cc7488fe6a1baa9876d9c0360584b510138312bf69963baf` |
| `candidate.tar` / `parent.tar` / `reference.tar` | — | `5a35fe00…` / `bd8fadb9…` / `dcaf5134…` |
| `baseline.tar.gz` / `upgrade.tar.gz` | — | `ae5c6b30…` / `efb08763…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних запросов не было. Входные суммы сверены после
(`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы, сохранённые XML и
снимки не изменились; `boot_id` до/после совпал (значение не публикуется).
Временный рабочий каталог, диски, seed, оверлей и pin-каталог удалены;
процессов и временных каталогов нет; XGW не установлен. JUnit, `PAIR.log`,
JSON, журналы и исходные материалы сохранены локально. На хосте `sudo`,
`renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не выполнялись.
Журналы, снимки, XML, идентификаторы участников, локальные пути и
конфигурации в отчёт не включены.

## Вывод

**Итог — PASS.** `PAIR` 9/9 (54,14 с): одиночные `MISSING`/`REQUESTED`/`CLEAR`
совпали у `reference` и `candidate` (`XGW_RESTART_STATE_UNKNOWN` /
`XGW_RESTART_PENDING` / `[]`); шесть серий `STABLE`, `PENDING`, `FROZEN`,
`FLAP`, `REPLACED`, `RESTART` дали ожидаемые время модели, завершённые и
повторные измерения, `stable`, `reason`, `blocked_by`, `ready` и
`window_check`; дерево и снимки не менялись. `PIN`, `TREE` (710/710, история
6/0 и 31/0), `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS; прежние 169 случаев не
повторялись. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`,
`HOST_RELOAD`, `APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за
владельцем.
