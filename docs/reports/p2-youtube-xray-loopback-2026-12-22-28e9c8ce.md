# ThinkCentre · P2 · Выбор маршрута YouTube и возврат к подписке в локальном Xray

**Итог — PASS.** Три независимых прогона локального Xray (26.11.9) на
искусственных HTTP CONNECT к `127.0.0.1` прошли **9/9** без ошибок и
пропусков: `REFERENCE` — 3/3 (7,12 с), `CANDIDATE` — 3/3 (7,33 с),
`ARCHIVE` — 3/3 (6,56 с); `AUDIT=PASS CASES=9 CONNECTIONS=324 CHANGES=18`.
Старая версия `16c0e437` в `SINGLE` и `RANGE` воспроизвела прежнее
перекрытие — 11 V и 1 D после включения; в `CONTROL` — 4 Y, 7 V, 1 D.
Кандидат `28e9c8ce` и код из принятого архива `efb08763…` во всех трёх
случаях дали 4 Y, 7 V, 1 D; до включения и после отказа обработчика —
11 V, 1 D. В каждом случае 36 наблюдений (12 соединений × 3 фазы), всего
324 ответа и 18 замен правил через API Xray без перезапуска; каждый процесс
подтверждённо остановлен. `PIN`, `TREE` (710/710, история 7/0 и 32/0),
`TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `XRAY`,
`CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` —
`SKIPPED`; настоящий zapret2/NFQUEUE, захват, сторонние VPN и внешние домены
не использовались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Результат
ограничен выбором маршрута по имени, порту и тегу и не подтверждает TLS,
перехват, скорость или воспроизведение YouTube.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-youtube-xray-loopback-2026-12-22-28e9c8ce` |
| SHA ТЗ | `e55e0d4e581dba4c23f0b48b13f5c1f7d5a5d50e` |
| Кандидат | `28e9c8ceeb6d73323e13b2194ebe0562a65430fb` |
| Родитель | `d125812f5eb152d766bef93c77b419a6deaaf77f` |
| Исторический контроль | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Предыдущий отчёт и ТЗ | `5622049bdcef4370cc90bc400ca8fd3630f04ee4` (MD `8a985804f60e8476f1428a18328aef8cd37e8faebca137fceca0a83217f8f45f`, JSON `9396aea3b496ae1cac4e2639dd4df04823c81a555976d9c3963f588fe650c60b`) и `7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/youtube-xray-loopback-20261222`; `d135e437aa0c875519c4571a0a4e65f042c9bb46dae35f4c2483a7dad3d33e45` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `1c6aa42789e21f8d531755f3042d7a4923a07a4f4eec7be0f69afe3da9c195f4`; изменён ровно 1 файл — `tests/release_selective_loopback.py` `875355ed…`; отличаются от `16c0e437` только `src/xgw/generator/builder.py` и `src/xgw/zapret2.py`; `src` совпадает с принятым `2c511d82`; `freepool_lifecycle.py` и `test_generator.py` не менялись |
| SHA-256 parent.tar | `5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543` |
| SHA-256 reference.tar | `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425` |
| SHA-256 `sources.sha256` | `0211a62057a99337821796812d7897126f1c580bb18a4123037d9fda64feee4d` |
| Xray 26.11.9 ZIP / ELF | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` / `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`; `xray version` — `Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)` |
| Архив XGW `efb08763…` (upgrade) | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, 2 214 124 байта |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `REFERENCE.xml` `7691202d304f4354725dc714725f43c0f69fa64f6033fce7355601a3ba14aff9`; `CANDIDATE.xml` `caac08bc1ea4b77dc11089bfb9d770ac99ffc18c9f5a4bc24d5b289851cffd0e`; `ARCHIVE.xml` `b4d330eded40fc49d9d8e89e1d787fd960d738f631e4070edcabd43e174201a2` |
| Новый последовательный журнал | `serial.log` `5f058f5ddfdec8d39495faa88f527e03b97da9863495c94590a29dd486affb68` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; Xray 26.11.9; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 05:24:14–05:25:38Z (1 мин 24 с; старт гостя 05:24:44Z); `POWEROFF_REQUEST` 05:25:34Z, QEMU вышел 05:25:38Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `5622049b…`, `report^` = `47260d76…`, `report^^` = `7f3fcd97…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменён 1 файл; отчёты репетиции и Xray-инвентаря, `3d82b624…`, `dbfa9685…` в истории; `candidate.tar`, `reference.tar`, parent.tar, `upgrade.tar.gz`, `Xray-linux-64.zip`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=7`, `target_only=0`; от `30bff0ad` — `candidate_only=32`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,94 % allocated, 11,51 % fragmented, end offset 203 882 496) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `XRAY` | **PASS** | `Xray-linux-64.zip` `b651f7e1…`; извлечены `xray`, `geoip.dat`, `geosite.dat`; SHA-256 ELF `e87bce58…`; `xray version` = `Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)`; установленный бинарник не использовался |
| `REFERENCE` | **PASS** | **3/3 passed** (7,12 с), 0 failed/errors/skipped, RC=0; `SINGLE`/`RANGE` — 11 V, 1 D (прежнее перекрытие); `CONTROL` — 4 Y, 7 V, 1 D |
| `CANDIDATE` | **PASS** | **3/3 passed** (7,33 с), 0 failed/errors/skipped, RC=0; `SINGLE`/`RANGE`/`CONTROL` — 4 Y, 7 V, 1 D |
| `ARCHIVE` | **PASS** | **3/3 passed** (6,56 с), 0 failed/errors/skipped, RC=0; код из принятого архива `efb08763…` распакован в отдельное дерево; `src` совпал с `candidate` (только `zapret2.py` и `builder.py` отличаются от reference), `tests`/`docs/helpers` скопированы отдельно; `SINGLE`/`RANGE`/`CONTROL` — 4 Y, 7 V, 1 D |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS CASES=9 CONNECTIONS=324 CHANGES=18`; 3 JUnit по 3 случая без ошибок/пропусков; все 9 строк `POLICY` имеют `revision`, `changes=2`, `stopped=true`; `before=fallback=11V1D` во всех случаях |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `release_selective_loopback`, `xray` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние 169 и 9 случаев, маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | реальные обращения к YouTube, TLS-перехват, воспроизведение, скорость, сторонние VPN и внешние домены не проверялись; все соединения — локальные `127.0.0.1` |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Три группы и последовательности меток

В каждом случае 36 наблюдений (12 новых соединений на фазу × 3 фазы); первые
четыре поля — YouTube, видеосеть, API и встроенное плеер; следующие семь —
обычный домен, два похожих имени, два служебных входа и два других порта;
последнее — явное исключение. Для PASS нужны 324 ответа и 18 замен правил;
служебные подключения ожидания портов не входят.

| Группа | Случай | До включения | При включении | После отказа | `changes` / `stopped` |
| --- | --- | --- | --- | --- | --- |
| `REFERENCE` | `SINGLE` | 11 V, 1 D | 11 V, 1 D (перекрытие) | 11 V, 1 D | 2 / true |
| `REFERENCE` | `RANGE` | 11 V, 1 D | 11 V, 1 D (перекрытие) | 11 V, 1 D | 2 / true |
| `REFERENCE` | `CONTROL` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |
| `CANDIDATE` | `SINGLE` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |
| `CANDIDATE` | `RANGE` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |
| `CANDIDATE` | `CONTROL` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |
| `ARCHIVE` | `SINGLE` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |
| `ARCHIVE` | `RANGE` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |
| `ARCHIVE` | `CONTROL` | 11 V, 1 D | 4 Y, 7 V, 1 D | 11 V, 1 D | 2 / true |

`V` — метка подписки, `Y` — выборочного выхода, `D` — исключения. Каждый
процесс Xray остановлен (`stopped=true`), изменения правил прошли через API
Xray в одном процессе (`changes=2`); маршруты до включения и после отказа
совпали. Код `ARCHIVE` распакован из `efb08763…` в отдельное дерево; `src`
сверен с `candidate` (отличаются от `reference` только `zapret2.py` и
`builder.py`), тесты и помощники скопированы отдельно, импорт из принятого
кода подтверждён.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `REFERENCE.xml` / `CANDIDATE.xml` / `ARCHIVE.xml` | 3/3 / 3/3 / 3/3 | `7691202d…` / `caac08bc…` / `b4d330ed…` |
| `REFERENCE.log` / `CANDIDATE.log` / `ARCHIVE.log` | 9 строк `POLICY` | `282a2d13229b1c05224514727a74dd058d74371a52f52083dc3107e272cc6168` / `bb7c0091b58e8ab2052d46e875ef273d8e9704e5b39cf09c3107948aeab931b5` / `fb886cc6b59c8fbdf17166e49c911eb972d468210c3f33e884562132298682f7` |
| `AUDIT.log` | `AUDIT=PASS CASES=9 CONNECTIONS=324 CHANGES=18` | `4ec8658435797aec2e7d9a9f71a1734596f9945fd914f7ded735ac1d1e0016c9` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `1fac6823c4e55e372b479b3811e5bb54e12e6c9251ef8fac59f4f9e7da89adea` / `0471f674c5bcad83cf3aafab925bbc511413f74cbb6c488d1370e7295a4345a6` |
| `card-BC.log` / `cleanup.log` | — | `0af2a40e629af149116f752188b4ca9a7e10c007deb5cd747ed62bf0c4551e1f` / `49e23975cb4bef61294c21d8dd5d85cb5c4411dbd354fa36b22824577ca99175` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `5f058f5ddfdec8d39495faa88f527e03b97da9863495c94590a29dd486affb68` / `b6e13f558fd5fc428cba5bf2bd05949f59d206f216deecc33f9f5e4ac4801180` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `17350c5cb4b6d06492a68343cfe1eb497bcff81aedd250f7aabfc26a0e91fa63` |
| `candidate.tar` / `parent.tar` / `reference.tar` | — | `1c6aa427…` / `5a35fe00…` / `e354cb61…` |
| `Xray-linux-64.zip` / ELF / `upgrade.tar.gz` | — | `b651f7e1…` / `e87bce58…` / `efb08763…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних запросов не было. Xray получал локальную тестовую
конфигурацию, все выходы перенаправлены на эхо-серверы внутри гостя; настоящий
zapret2/NFQUEUE, захват, сторонние VPN и внешние домены не запускались.
Входные суммы сверены после (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш,
архивы, Xray ZIP, сохранённые XML и снимки не изменились; `boot_id` до/после
совпал (значение не публикуется). Временный рабочий каталог, диски, seed,
оверлей и pin-каталог удалены; процессов и временных каталогов нет; XGW не
установлен. JUnit, логи групп, `AUDIT.log`, JSON, журналы и исходные
материалы сохранены локально. На хосте `sudo`, `renice`/`chrt`, команды
systemd и обращения к рабочему шлюзу не выполнялись. Журналы, XML, пути,
идентификаторы и конфигурации в отчёт не включены.

## Вывод

**Итог — PASS.** `REFERENCE` 3/3, `CANDIDATE` 3/3, `ARCHIVE` 3/3; 9/9
случаев, 324 локальных ответа, 18 замен правил без перезапуска, каждый
процесс остановлен. Старая версия воспроизвела перекрытие 443 в `SINGLE` и
`RANGE`; кандидат и код из принятого архива дали 4 Y, 7 V, 1 D во всех трёх
случаях; до включения и после отказа — 11 V, 1 D. `AUDIT=PASS CASES=9
CONNECTIONS=324 CHANGES=18`; `PIN`, `TREE` (710/710, история 7/0 и 32/0),
`IMAGE`, `XRAY`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`,
`PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`,
`APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка
ограничена выбором маршрута по имени, порту и тегу и не подтверждает TLS,
перехват, скорость или воспроизведение YouTube.
