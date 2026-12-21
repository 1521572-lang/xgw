# ThinkCentre · P2 · Параллельное сохранение настроек в двух процессах

Проверено исправление `7c003751`: оба процесса обновления настроек теперь
стартуют через `spawn` и встречаются у барьера после импорта модуля. В
одноразовой Noble VM с `-nic none` (только `lo`) и временным плагином, который
держит фоновый поток и блокирует прямой `os.fork`, получены: **`CONTROL` RC=1** —
ровно один ожидаемый отказ `MULTITHREADED_FORK_BLOCKED` на старом коде;
**`TARGET1`–`TARGET3`** — по **1 passed**, RC=0 (три независимых запуска
кандидата с тем же плагином); **`REGRESSION`** без плагина — **72 passed**,
RC=0 (`test_managed` 36 + `test_zapret2_management` 35 +
`test_zapret2_management_linux` 1), 0 пропусков, 0 ошибок, 0 отказов, 0
предупреждений. `AUDIT` подтвердил точные имена, отсутствие предупреждений,
`BASELINE_CI=PASS MATCH=72/72` по сохранённому общему JUnit
(`a037c418…`, 5 746 случаев: 5 650 passed, 96 skipped). `PIN`, `TREE`,
`TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`,
`SHUTDOWN` — PASS. **Итог — PASS.** Успешная регрессия не даёт разрешения
изменить рабочий шлюз; `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; `SYSTEMD_RELOAD_PENDING` остаётся
открытым. Сборка, переустановка, перезапуск, слияние и выпуск не выполнялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-management-lock-spawn-2026-12-21-7c003751` |
| SHA ТЗ (коммит карточки и бандла) | `65c0dd79c71d6bb94258d1d52266f736438629b9` |
| Предыдущий отчёт и ТЗ | отчёт общей регрессии `05e6c9f9aab524c1e40064f71d599e10e313d774` (`2026-12-21T1340Z_p2-panel-snapshot-ci.md`, SHA-256 `5f8cde9dbdca44f2d18a127aa9e4b548216dbfa144f8a39d79017c9eceb5cb62`); его ТЗ `42a6495b8f2ee69342b7c2a686dd642689990b5d` |
| Кандидат | `7c0037513ac079218b4b2eaabdfe1fe391e83b83` |
| Родитель и предок бандла | `40759d120535cae2cf5be955139a89db1cbdfc59` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/management-lock-spawn-20261221`; `bab7ecad71c920a31532adf660c775ba36a8c1f04a8c6c97a149ccda475fe812` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `ac20590cc6b9bce829b2b978a5828420462bbb21d3538302bdf65373b52ba4d2`; изменён ровно 1 файл `tests/test_zapret2_management_linux.py` (SHA-256 `ed5c386213713417ec44a66775ce744a170bd87c095f356e1f95da71c7d51dc5`; у родителя `b2e6746a66d23af1391e12cdeb6226b12e7b072a409a02743feb9f9697eaebc0`) |
| SHA-256 parent.tar | `004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723` — равен SHA-256 tar кандидата предыдущей приёмки `40759d12` |
| `main` и `integration/proton-ui-20261211` | обе фактические головы `30bff0adb238e87b833bdc267fc7cb5741235d5e`; `TARGET_HEADS=MATCH` |
| Ревизия и отчёт архива | `a25e235f6ffe66ff9d935928684194a5c3382c75` и `43812c80063433bc578274d2d8ac5ba72b51b222`; SHA-256 архива обновления `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены до/после |
| Базовый JUnit общей регрессии | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8`, **5 746 случаев**: 5 650 passed, 96 skipped; передан read-only и сверен |
| SHA-256 пяти новых JUnit | `CONTROL.xml` `8db793a03a26271df1e08c9b04375cc6bff636dd8bf9e0d4a4aeaa232d8bcc9d`; `TARGET1.xml` `ab6bf2a6e672609546a69077e12091ad911aafa720c07167bed9640b631d5cbd`; `TARGET2.xml` `678fd0a536e7be7ffdade1543da76f249b46413ba219bf9f0f64eef157f0ff75`; `TARGET3.xml` `db3a225422a65b34305caf3e6cae64c27ac736144db3fab18fad2eb6094baacf`; `REGRESSION.xml` `d13ed527719d50267385559b12c16a19dcbd48441b79dce21a41169d095edc64` |
| SHA-256 журналов | `CONTROL.log` `390cc7e56dbb031d9118f500eacbaf2895f18c9dbcd36203eb642503eb80d1b6`; `TARGET1.log` `5609cac15c9d7f6f073b051509ac650fa0c67c3c13828a48c1d1ad407d08dc64`; `TARGET2.log` `08c6f1ae9378a17bf3316499cd8060788ec6a745139d4d0578697872a5112502`; `TARGET3.log` `15a77e6134b2d13661b2d80e18a74d7d412636bbf27d2554038ab0e61d69d5f6`; `REGRESSION.log` `d5364cb52fc3e6a337c3cf532b477770bcebc6e0a82ca0a93e5947e4782a31f9`; `audit.log` `ff0ab5d47ee22ea40c8b426b04476ada47f73a91065e6241e86dd3a9463c70be`; `rc.log` `b5eb0cef3c6c4dc1a8e2fbd4d04cc1228912b2ad9fa7447389347f7ff5bba073`; `evidence.sha256` `a8ba9984ba9112d3650f34f6dd109ea0d8361766e35dc00a5db1e5fc676f3835` |
| SHA-256 последовательного журнала VM | `a5312bc0d9b1ba3285b2e3401ad36c2e0586c1e218bd9b1aba16cf82990c630f` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до и после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | запуск QEMU 14:06:31Z, старт гостя 14:07:33Z, `GUEST_CHECK_DONE` 14:09:46Z, `POWEROFF_REQUEST` 14:09:47Z, выход QEMU 14:09:53Z; всего **3 мин 22 с** |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт общей регрессии (`05e6c9f9…`) — родитель ТЗ, его родитель `4debbe12…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `40759d12…`; изменён ровно один файл; SHA-256 старого и нового файла сверены; `candidate.tar`, `parent.tar`, `sources.sha256`, `unit-qt-environment.txt`, `ci.xml`, кеш Qt и принятый qcow2 сверены; оверлей создан из кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=[]`; история относительно принятого архива `candidate_only=3`, `target_only=0`; цель `candidate_only=16`, `target_only=0`; новых файлов поставки нет — изменён только тест стенда |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0ad…`; `TARGET_HEADS=CHANGED` не требовался |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до/после; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, `ro,noatime`; `qemu-img check` — 0 ошибок (allocated 0,79 %, fragmented 14,30 %, end offset 170 196 992) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; `OFFLINE_RC=0` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, обновления остановлены; пакеты и окружение не менялись; входы сверены после (`INPUTS_AFTER_RC=0`) |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до и после совпал с `unit-qt-environment.txt`: `ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`, оба diff пусты; `ENV_BEFORE_RC=0`, `ENV_AFTER_RC=0` |
| `CONTROL` | **PASS** | старый файл `tests/test_zapret2_management_linux.py` с плагином `threaded_parent`: RC=1, JUnit 1 случай — 0 passed, **1 failure**, 0 errors/skipped; единственный отказ — `AssertionError: MULTITHREADED_FORK_BLOCKED` в `test_processes_compare_revision_inside_file_lock`; других отказов/предупреждений нет; это ожидаемый отрицательный контроль |
| `TARGET1` | **PASS** | кандидат с плагином, `PYTHONHASHSEED=1`: RC=0, 1 passed, 0 failed/errors/skipped (7,25 с); JUnit 1/0/0/0 |
| `TARGET2` | **PASS** | кандидат с плагином, `PYTHONHASHSEED=2`: RC=0, 1 passed, 0/0/0 (5,47 с) |
| `TARGET3` | **PASS** | кандидат с плагином, `PYTHONHASHSEED=3`: RC=0, 1 passed, 0/0/0 (4,97 с) |
| `REGRESSION` | **PASS** | кандидат без плагина, `PYTHONHASHSEED=4`: RC=0, **72 passed**, 0 failed/errors/skipped (47,82 с); `test_managed` 36, `test_zapret2_management` 35, `test_zapret2_management_linux` 1; целевой случай входит |
| `BASELINE_CI` | **PASS** | сохранённый JUnit общей регрессии `a037c418…`: 5 746 случаев, 5 650 passed, 96 skipped; набор случаев трёх модулей совпал с `REGRESSION` (72/72); `check_focus` для каждого из TARGET1–3 и REGRESSION — `ok=true`; `BASELINE_CI=PASS MATCH=72/72` |
| `AUDIT` | **PASS** | RC=0; `CONTROL=PASS`; `TARGET1 PASS 1`; `TARGET2 PASS 1`; `TARGET3 PASS 1`; `REGRESSION PASS 72`; `BASELINE_CI=PASS MATCH=72/72`; `rc.log` — ровно `CONTROL 1`, `TARGET1 0`, `TARGET2 0`, `TARGET3 0`, `REGRESSION 0`; в логах нет `DeprecationWarning`, `PytestUnraisableExceptionWarning`, `resource_tracker:`, `MULTITHREADED_FORK_BLOCKED` (кроме CONTROL), `Exception ignored in`, `Traceback` (кроме CONTROL) |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_CHILD_PROCESSES=0`; процессов `spawn_main`, `resource_tracker`, `pytest`, `coverage`, `test_zapret2_management_linux`, `test_managed`, `test_zapret2_management`, `Xvfb`, `xvfb-run`, `dbus-run-session` — по 0; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `POWEROFF_REQUEST` 14:09:47Z, `reboot: Power down` через ≈6,1 с, QEMU вышел в 14:09:53Z; принятый qcow2, кеш Qt и входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (штатный `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, настройкам, БД, журналам, трафику и резервной копии отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег, выпуск, изменение настроек и рабочего шлюза не выполнялись; успех не даёт разрешения на изменение ThinkCentre |

## Группы, длительности и предупреждения

| Группа | RC | Длительность | passed | skipped | errors | failures | warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `CONTROL` (старый код + плагин) | 1 (ожидаемо) | 3,72 с | 0 | 0 | 0 | 1 | 0 |
| `TARGET1` (кандидат + плагин, seed 1) | 0 | 7,25 с | 1 | 0 | 0 | 0 | 0 |
| `TARGET2` (кандидат + плагин, seed 2) | 0 | 5,47 с | 1 | 0 | 0 | 0 | 0 |
| `TARGET3` (кандидат + плагин, seed 3) | 0 | 4,97 с | 1 | 0 | 0 | 0 | 0 |
| `REGRESSION` (кандидат без плагина) | 0 | 47,82 с | 72 | 0 | 0 | 0 | 0 |

Плагин `threaded_parent` удерживает фоновый поток до конца теста и подменяет
только `os.fork` — при вызове из потока он поднимает
`MULTITHREADED_FORK_BLOCKED`. Старый код в CONTROL вызывает `os.fork` при
`spawn`-ожидании и падает ровно с этим маркером; кандидат в TARGET1–3 и
REGRESSION проходит без обращения к `fork`, с реальной файловой блокировкой и
одним исходным ключом ревизии. Оба ответа содержат ключ сохранённой версии, а в
файле остаётся значение победителя — это проверяет сам тест; `flock`,
`command` и результат записи не подменялись. Запуск с
`-W error::DeprecationWarning`; предупреждений нет, в логах отсутствуют
`DeprecationWarning`, `PytestUnraisableExceptionWarning`, `resource_tracker:` и
`Exception ignored in`. После выхода Python дочерних процессов `spawn_main` и
`resource_tracker` не осталось.

## Граница, изоляция и выключение

Гость запущен из дочернего overlay принятого кеша Qt с `-nic none` (только
`lo`); входной диск с `candidate.tar`, `parent.tar`, `sources.sha256`,
`unit-qt-environment.txt` и `ci.xml` подключён `readonly=on` и смонтирован
`ro,noatime`. `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; `ENVIRONMENT` до и после
совпал с принятым инвентарём; входы сверены до и после. Принятый qcow2, кеш Qt
и исходный JUnit общей регрессии не менялись; `qemu-img check` — 0 ошибок.
`boot_id` до и после опыта совпал (`BOOT_ID_SAME=1`), значение не публикуется;
SHA-256 последовательного журнала — `a5312bc0…`.

Основной гость выключен одним `sudo -n systemctl poweroff`; после выключения
временные диски, seed, overlay и pin-каталог удалены, JUnit, логи, `audit.log`,
`rc.log`, `evidence.sha256` и исходный JUnit общей регрессии сохранены локально.
На хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу
не выполнялись (`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`); сборка, переустановка, перезапуск,
слияние и выпуск не выполнялись. Нарушений границы нет.

## Вывод

Исправление `7c003751` прошло проверку: под плагином с живым потоком и
блокировкой `os.fork` старый код даёт ровно один ожидаемый отказ
`MULTITHREADED_FORK_BLOCKED` (CONTROL RC=1), а кандидат трижды проходит
(TARGET1–3, по 1 passed, RC=0); без плагина три модуля дают **72 passed**, RC=0,
0 пропусков/ошибок/отказов/предупреждений; `BASELINE_CI=PASS MATCH=72/72` и
`AUDIT` RC=0. `PIN`, `TREE`, `TARGET_HEADS`, `IMAGE`, `PACKAGES`,
`OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS. **Итог — PASS.**
Успешная регрессия не даёт разрешения изменить рабочий шлюз;
`SYSTEMD_RELOAD_PENDING` остаётся открытым, `APPLY=SKIPPED`, установка, слияние
и выпуск не выполнялись.
