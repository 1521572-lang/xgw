# ThinkCentre · P2 · Маршрут YouTube по имени в TLS и два диапазона HTTPS

**Итог — PASS.** Три независимых прогона локального Xray 26.11.9 с TLS
ClientHello (без CONNECT) прошли **9/9** без ошибок и пропусков:
`REFERENCE` — 3/3 (21,23 с), `CANDIDATE` — 3/3 (13,31 с), `ARCHIVE` — 3/3
(16,38 с). `AUDIT=PASS CASES=9 RANGES=432 REJECTS=9 CHANGES=18`,
`TLS_FILES_REMOVED=1`; OpenSSL 3.0.13. Прежняя версия `16c0e437` в
`tproxy-in` и `tun-in` воспроизвела перекрытие: при включении `VVVVVVVD`;
контроль `tproxy-in6` дал `YYYYVVVD`. Кандидат `99c9e6cf` и код из принятого
архива `efb08763…` во всех трёх тегах дали `YYYYVVVD`; до включения и после
отказа — `VVVVVVVD`; `shifted=range`, `changes=2`, процесс остановлен.
`PIN`, `TREE` (710/710, история 8/0 и 33/0), `TARGET_HEADS`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `XRAY`, `OPENSSL`, `CLEANUP`,
`SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`,
`HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — `SKIPPED`; настоящий
zapret2/NFQUEUE, захват, сторонние VPN и внешние домены не использовались;
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка ограничена выбором
маршрута по имени/порту в локальном TLS и не подтверждает реальный захват,
CDN, воспроизведение или перемотку.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-youtube-tls-range-2026-12-22-99c9e6cf` |
| SHA ТЗ | `b0d3e01e4d730535246175e495f092fa7d3e6030` |
| Кандидат | `99c9e6cf5e527dd0732dce912b7f38f8642b1482` |
| Родитель | `28e9c8ceeb6d73323e13b2194ebe0562a65430fb` |
| Исторический контроль | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Предыдущий отчёт и ТЗ | `a68ceeeb781f74641bbbcf7f6ec7b4ce6d141c3e` (MD `8df399e08cdbd5f2c3432680243a0f87c320759c4b7f88ae2d232f14ea219c80`, JSON `35c212253776a2db70f43ec0e4c7f2862149f73e069a15e50a12abfbe992b2ce`) и `e55e0d4e581dba4c23f0b48b13f5c1f7d5a5d50e` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/youtube-tls-range-20261222`; `eb609770c123430d375fb43cbabb54d40fc4a5a7ae2c918b8ca3730cf4132889` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `5d9f6cb92e49a57a109995126c7093c2e7d0f025aed307804bfa7edde5f2bc68`; изменён 1 файл — `tests/release_selective_tls.py` `23f7649d…`; `src` совпадает с принятым `2c511d82`; от `16c0e437` отличаются только `src/xgw/generator/builder.py` и `src/xgw/zapret2.py`; `src/xgw/watch/checks.py`, `freepool_lifecycle.py`, `test_generator.py` не менялись |
| SHA-256 parent.tar | `1c6aa42789e21f8d531755f3042d7a4923a07a4f4eec7be0f69afe3da9c195f4` |
| SHA-256 reference.tar | `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425` |
| SHA-256 `sources.sha256` | `feb73e955a7ce20618166fe83f0ac8d6058dfb489b3388730966c751470c9347` |
| Xray 26.11.9 ZIP / ELF | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` / `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`; `xray version` — `Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)` |
| OpenSSL | `OpenSSL 3.0.13 30 Jan 2024`; одноразовый сертификат создан в госте; ключ и сертификат удалены после загрузки в память (`TLS_FILES_REMOVED=1`) |
| Архив XGW `efb08763…` | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, 2 214 124 байта |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `REFERENCE.xml` `39a6b8b0552b754e452a9a3a06fc7565af812d5e0c45d13b55eed6ec238ff65e`; `CANDIDATE.xml` `197f56d8359122b0092c7abe1cf8e1b8ddfb204f5b74739852e10b5119da1538`; `ARCHIVE.xml` `00507f835d41a01f0a169f8c5957a2dc4280d6c1876a31a7b3b453339c0b466a` |
| Новый последовательный журнал | `serial.log` `e223b79d37e0fb648ea395da8cbd48c0364455c0a54430f5c967777cf29e54e2` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2, OpenSSL 3.0.13, Xray 26.11.9; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 05:44:13–05:46:00Z (1 мин 47 с; старт гостя 05:44:45Z); `POWEROFF_REQUEST` 05:45:56Z, QEMU вышел 05:46:00Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `a68ceeeb…`, `report^` = `ed28f2f8…`, `report^^` = `e55e0d4e…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменён 1 файл; `src` принятого архива совпал; отличия от `16c0e437` — только `builder.py` и `zapret2.py`; отчёты `3d82b624…`, `dbfa9685…` в истории; `candidate.tar`, `reference.tar`, parent.tar, `upgrade.tar.gz`, `Xray-linux-64.zip`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=8`, `target_only=0`; от `30bff0ad` — `candidate_only=33`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,94 % allocated, 10,47 % fragmented, end offset 202 047 488) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `XRAY` | **PASS** | `Xray-linux-64.zip` `b651f7e1…`; извлечены `xray`, `geoip.dat`, `geosite.dat`; ELF `e87bce58…`; `xray version` = `Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)`; установленный бинарник не использовался |
| `OPENSSL` | **PASS** | CLI `openssl`, `OpenSSL 3.0.13 30 Jan 2024`; одноразовый сертификат создан в госте; ключ и сертификат удалены после загрузки в память (`TLS_FILES_REMOVED=1`); системное доверие не менялось |
| `REFERENCE` | **PASS** | **3/3 passed** (21,23 с), 0 failed/errors/skipped, RC=0; `tproxy-in` и `tun-in` при включении — `VVVVVVVD` (прежнее перекрытие); `tproxy-in6` — `YYYYVVVD`; до включения и после отказа — `VVVVVVVD` |
| `CANDIDATE` | **PASS** | **3/3 passed** (13,31 с), 0 failed/errors/skipped, RC=0; все три тега при включении — `YYYYVVVD`, до/после — `VVVVVVVD` |
| `ARCHIVE` | **PASS** | **3/3 passed** (16,38 с), 0 failed/errors/skipped, RC=0; код из принятого архива `efb08763…` распакован отдельно; `src` совпал с `candidate`, `tests`/`docs/helpers` скопированы отдельно; все три тега — `YYYYVVVD` |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS CASES=9 RANGES=432 REJECTS=9 CHANGES=18`; 3 JUnit по 3 случая; все 9 строк `TLS_RANGE` имеют `shifted=range`, `changes=2`, `stopped=true`; `before=fallback=VVVVVVVD`; `/start` и `/seek` совпали; 432 диапазона (9×3×2×8), 9 ожидаемых отказов по заголовкам, 18 замен правил; `TLS_FILES_REMOVED=1` |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `release_selective_tls`, `xray` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние 169/9/125 случаев, маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | реальные YouTube, CDN, TLS-перехват, воспроизведение, перемотка, скорость и сторонние VPN не проверялись; все назначения — локальные `127.0.0.1` |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Три группы и последовательности меток

В каждом случае три фазы по восемь имён и два независимых соединения на имя
(два диапазона: начало `0–65535` и конец `196608–262143` файла 262 144 байта;
на активной фазе — отрицательная проба `bytes 1-65536/262144`). `V` — метка
подписки, `Y` — выборочного выхода, `D` — исключения. Порядок имён: страница
YouTube, видеосеть, API, встроенный плеер, обычный сайт, похожее имя другого
домена, запрос без SNI с зашифрованным Host страницы, исключённый поддомен.
`/start` и `/seek` в каждом поле совпали.

| Группа | Тег | До включения | При включении | После отказа | `shifted` / `changes` / `stopped` |
| --- | --- | --- | --- | --- | --- |
| `REFERENCE` | `tproxy-in` | `VVVVVVVD` | `VVVVVVVD` (перекрытие) | `VVVVVVVD` | `range` / 2 / true |
| `REFERENCE` | `tun-in` | `VVVVVVVD` | `VVVVVVVD` (перекрытие) | `VVVVVVVD` | `range` / 2 / true |
| `REFERENCE` | `tproxy-in6` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |
| `CANDIDATE` | `tproxy-in` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |
| `CANDIDATE` | `tun-in` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |
| `CANDIDATE` | `tproxy-in6` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |
| `ARCHIVE` | `tproxy-in` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |
| `ARCHIVE` | `tun-in` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |
| `ARCHIVE` | `tproxy-in6` | `VVVVVVVD` | `YYYYVVVD` | `VVVVVVVD` | `range` / 2 / true |

Всего 9 случаев, 432 диапазона, 9 ожидаемых отказов по заголовкам, 18 замен
правил без перезапуска; каждый процесс остановлен. `ARCHIVE` использует код
из принятого Linux-архива `efb08763…`; он совпал с `candidate` по `src`
(отличия от `reference` — только `zapret2.py` и `builder.py`), тесты и
помощники скопированы отдельно. Первых отказов подготовки окружения, TLS,
заголовков или выбора выхода нет.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `REFERENCE.xml` | 3/3 passed | `39a6b8b0552b754e452a9a3a06fc7565af812d5e0c45d13b55eed6ec238ff65e` |
| `CANDIDATE.xml` | 3/3 passed | `197f56d8359122b0092c7abe1cf8e1b8ddfb204f5b74739852e10b5119da1538` |
| `ARCHIVE.xml` | 3/3 passed | `00507f835d41a01f0a169f8c5957a2dc4280d6c1876a31a7b3b453339c0b466a` |
| `REFERENCE.log` | 3 строки `TLS_RANGE` | `e5c559931a284f0bb91f417a9c6d4a27314932079f6a32707103e9c1f639b008` |
| `CANDIDATE.log` | 3 строки `TLS_RANGE` | `68c64a4d71b2badaf022932a0fa36bc86ccc6cb537071251f117d610c86d7779` |
| `ARCHIVE.log` | 3 строки `TLS_RANGE` | `aec5c66358bb1a820687e51577516d962fc13cbe9ac48ee09b428972b1760c4d` |
| `AUDIT.log` | `AUDIT=PASS CASES=9 RANGES=432 REJECTS=9 CHANGES=18` | `1900e9a7f7eeffb178bbcb4a024a642a42419018a8aa64fe318b223c13158436` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS; `TLS_FILES_REMOVED=1` | `26103ea63b17e443ea6da939483281248b53e0b2af9156d57eb3e56828dfac13` / `0471f674c5bcad83cf3aafab925bbc511413f74cbb6c488d1370e7295a4345a6` |
| `card-BC.log` / `cleanup.log` | — | `c56b5917b4e8c95b0ca4390827d2ae869c23cc56cb533361b57efded1cbda83c` / `0e4e10632ad82b2a1edd2d89b7df157124a70d25156535a8da725754079c0104` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `e223b79d37e0fb648ea395da8cbd48c0364455c0a54430f5c967777cf29e54e2` / `6030346e76d3b53947358175b8230fd89438d267d16f84ccfaa0bd23a60cfc49` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `4070a986ac2226db23362a5ca63a5f3c7fc98730eab652d0f979fd55d2f7873b` |
| `candidate.tar` / `parent.tar` / `reference.tar` | — | `5d9f6cb9…` / `1c6aa427…` / `e354cb61…` |
| `Xray-linux-64.zip` / ELF / `upgrade.tar.gz` | — | `b651f7e1…` / `e87bce58…` / `efb08763…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Все выходы Xray вели на локальные
HTTPS-серверы в госте, сертификат одноразовый, системное доверие не менялось;
ключ и сертификат удалены после загрузки в память. Настоящий zapret2/NFQUEUE,
захват и сторонние VPN не запускались. Входные суммы сверены после
(`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы, Xray ZIP, сохранённые
XML и снимки не изменились; `boot_id` до/после совпал (значение не
публикуется). Временный рабочий каталог, диски, seed, оверлей и pin-каталог
удалены; процессов и временных каталогов нет; ключей и сертификатов не
сохранено; XGW не установлен. JUnit, логи групп, `AUDIT.log`, JSON, журналы и
исходные материалы сохранены локально. На хосте `sudo`, `renice`/`chrt`,
команды systemd и обращения к рабочему шлюзу не выполнялись. Журналы, XML,
пути и конфигурации в отчёт не включены.

## Вывод

**Итог — PASS.** `REFERENCE` 3/3, `CANDIDATE` 3/3, `ARCHIVE` 3/3; 9/9
случаев, 432 диапазона, 9 ожидаемых отказов по заголовкам, 18 замен правил
без перезапуска, каждый процесс остановлен, TLS-файлы удалены. Прежняя версия
воспроизвела перекрытие в `tproxy-in`/`tun-in` (`VVVVVVVD`); кандидат и код
из архива дали `YYYYVVVD` во всех трёх тегах; `tproxy-in6` у reference —
`YYYYVVVD`. `AUDIT=PASS CASES=9 RANGES=432 REJECTS=9 CHANGES=18`; `PIN`,
`TREE` (710/710, история 8/0 и 33/0), `IMAGE`, `XRAY`, `OPENSSL`, `CLEANUP`,
`SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`,
`HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — SKIPPED;
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка ограничена выбором
маршрута по имени/порту в локальном TLS и не подтверждает реальный захват,
CDN, воспроизведение или перемотку.
