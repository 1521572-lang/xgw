# ThinkCentre · P1 · Сводная приёмка 43 пропусков Unit and Qt на настоящих Xray

В полной приёмке 15:43 UTC прошли 5 451 проверка, 88 были штатно пропущены, в том числе
43 сценария, требующих закреплённых бинарников Xray и выполняемых без root. Эти 43
сценария выполнены в одном изолированном госте без сети на Xray 26.11.9 (стабильный
архив и принятый flat-ELF) с использованием подготовленного кеша Qt от 16:41 UTC.
Кандидат `3e9e4b81` добавляет помощник `docs/helpers/noble_xray_inventory.py` и контракты
`tests/test_noble_xray_inventory.py`: помощник выбирает точные идентификаторы ранее
пропущенных тестов из сохранённого JUnit полной приёмки и требует, чтобы каждый из них
теперь прошёл; поставляемые файлы равны принятой ревизии `a8046707` и Linux-архиву
`c85d1aa9…`, а помощники кеша совпадают с принятой ревизией `af0aa32c`.

Результаты в госте: **TARGET 7/7** (3,54 с) и все 43 ранее пропущенных сценария прошли —
**API 24/24** (67,70 с), **APPLY 7/7** (18,65 с), **SYNTAX 5/5** (15,75 с),
**LAYOUT 4/4** (7,66 с), **SHADOW 1/1** (3,28 с), **GRPC 1/1** (6,47 с),
**FREEPOOL 1/1** (2,67 с); отказов, ошибок и пропусков в этих группах нет.
`INVENTORY` — `ok=true`, `expected=43`, `passed=43`; во всех группах
`missing`, `unexpected`, `not_previously_skipped`, `not_passed`, `duplicates` пусты;
`PREVIOUS_INVENTORY=PASS` подтвердил прежний JUnit (`47164420…`, 5 539 случаев:
5 451 успешная проверка, 0 падений/ошибок, 88 штатных пропусков). `ENVIRONMENT=PASS`:
инвентарь до и после тестов побайтно равен закреплённому (`cac36309…`), пакеты и
виртуальное окружение не обновлялись; колёса gRPC ставились только во временный
каталог для группы `GRPC`. `CLEANUP=PASS`: дочерних процессов Xray из временных
каталогов не осталось, установленных файлов XGW нет. `SHUTDOWN` — `PASS`;
`qemu-img check` — 0 ошибок; кеш Qt и входы не изменились. `PIN`, `TARGET`, `API`,
`APPLY` (группа), `SYNTAX`, `LAYOUT`, `SHADOW`, `GRPC`, `FREEPOOL`, `INVENTORY`,
`ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-xray-native-inventory-2026-12-19-3e9e4b81` |
| SHA ТЗ (коммит публикации карточки) | `ad3c8917cbf5a56ea672b0b5680e27b8af158307` |
| Предыдущий отчёт очереди | `947c8aedbb9bd4b4a5e633a7fabce649e7312451` — `2026-12-19T1641Z_p2-noble-qt-image-reuse.md`, входит в ТЗ |
| Кандидат | `3e9e4b814f867fb5041873fdecef463b394a937c` |
| Родитель и предок бандла | `85f0bdda5c1494aa7db12082b66324292ad75dda` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/noble-xray-native-inventory-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `27bb8a81e34055bfc6450741d69f0c9dbcf7f6df2f107345260fe9e0e5ab455a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `f0b730ad608eff384070114377e3cef78a479e41294f826fd66ddddec0a40e0f`; изменены 2 файла: `docs/helpers/noble_xray_inventory.py`, `tests/test_noble_xray_inventory.py` (список — `73baa8362ff8b6bbd8654fa0cf3c424e134d583d1ddb75f2e0e08d6fa9ecb575`) |
| Принятая ревизия Linux-архива | `a8046707e2c342f6b88f372a8ddee0c4e2516e44`; SHA-256 архива `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3`, размер 2 210 722 байта; поставляемые файлы равны (`git diff --exit-code`); помощники `noble_image_cache.py`, `noble_qt_image.py`, `noble_qt_environment.sh` равны принятой ревизии `af0aa32c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен при закреплении и после выключения |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` — `unit-qt-base.qcow2`, 6 211 436 544 байта; сверен до и после |
| SHA-256 записи кеша | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — `unit-qt-base.json`, `schema=1`, `profile=noble-unit-qt` |
| SHA-256 инвентаря Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — `unit-qt-environment.txt`, 38 805 байт; до и после тестов совпал |
| SHA-256 предыдущего полного JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d` — `full-unit-qt.xml`, 5 539 случаев: 5 451 успешная проверка, 0 падений, 0 ошибок, 88 штатных пропусков |
| SHA-256 стабильного архива Xray 26.11.9 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`; стабильный ELF `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`, версия `Xray 26.11.9 (676eaf6, go1.27.3)` |
| SHA-256 flat Xray | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` — принятый flat-ELF; версия `Xray 26.11.9 (2c3bd12, go1.27.5)` |
| Колёса gRPC | `grpcio-1.86.1…whl` — `9c0c24336610a4a02607336b73ddd12d8751cbff6fb1d6e3ba937ef30a3bffb5`; `protobuf-7.37.0…whl` — `b711b8fea9ed92527a2239b1fc22b6f70a05ef1d58ff602d4698e35f10b271c7`; `typing_extensions-4.16.0…whl` — `481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8` |
| SHA-256 `sources.sha256` | `7e9ea08f02a11fad81faee0d5989856017f59dc5c919b7e8b77d3fac2385a686` — охватывает `candidate.tar`, `unit-qt-environment.txt`, `Xray-linux-64.zip`, `flat-xray`, три колеса и `full-unit-qt.xml`; сверен в госте до и после и на хосте после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; Xray 26.11.9; `boot_id` `f67ca87e-3a34-4b16-8b63-530051189ba2` |

## Результаты по фазам

| Фаза | Итог | Счётчик / основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `ad3c8917`; `parent`, `report` (`947c8aed`), `prior` (`ac4ac69c`), `release` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно 2 ожидаемых файла; `git diff --exit-code a8046707 → 3e9e4b81` по поставляемым файлам и `af0aa32c → 3e9e4b81` по помощникам кеша — отличий нет; SHA-256 `candidate.tar`, кеша Qt (`unit-qt-base.qcow2`, `unit-qt-base.json`, `unit-qt-environment.txt`) и всех входов (`Xray-linux-64.zip`, `flat-xray`, три колеса, `full-unit-qt.xml`) сверены; `sources.sha256` проверен; `trial.qcow2` создан помощником как дочерняя копия кеша (`TRIAL.json`: `schema=1`, `profile=noble-unit-qt`, `image_sha256=5a11364a…`, `accepted_sha256=b87f0ac5…`, `environment_sha256=cac36309…`) |
| `TARGET` | **PASS** | **7 passed** (3,54 с; JUnit 3,477 с), 0 failed/error/skipped — `tests/test_noble_xray_inventory.py`: контракт требует, чтобы каждый ранее пропущенный случай стал `passed`; проверены отказы при отсутствии/прохождении в базе, пропавшем/пропущенном/упавшем текущем тесте и лишнем случае |
| `API` | **PASS** | **24 passed** (67,70 с; JUnit 67,699 с), 0 failed/error/skipped — `tests/test_api_integration.py`; все 24 случая ранее были пропущены (`previously_skipped=24`) |
| `APPLY` | **PASS** | **7 passed** (18,65 с; JUnit 18,588 с), 0 failed/error/skipped — `tests/test_apply_live.py`; все 7 ранее пропущены |
| `SYNTAX` | **PASS** | **5 passed** (15,75 с; JUnit 15,750 с), 0 failed/error/skipped — пять синтаксических проверок Xray (fragment, finalmask/xhttp/xmux, phone config, precheck, staged capture sniffing); все 5 ранее пропущены |
| `LAYOUT` | **PASS** | **4 passed** (7,66 с; JUnit 7,663 с), 0 failed/error/skipped — `test_real_xray_outbound_layout` (2) и `test_real_xray_preflight_in_both_directions` (2); все 4 ранее пропущены |
| `SHADOW` | **PASS** | **1 passed** (3,28 с; JUnit 3,281 с), 0 failed/error/skipped — `test_shadow_xray_answers_a_scan_and_stops`; ранее пропущен |
| `GRPC` | **PASS** | **1 passed** (6,47 с; JUnit 6,458 с), 0 failed/error/skipped — `test_real_grpc_preserves_counters_and_reopens_after_restart`; колёса gRPC установлены только во временный каталог `deps`; ранее пропущен |
| `FREEPOOL` | **PASS** | **1 passed** (2,67 с; JUnit 2,677 с), 0 failed/error/skipped — `test_cancelled_download_stops_real_loopback_socket[xray]`; ранее пропущен |
| `INVENTORY` | **PASS** | `PREVIOUS_INVENTORY=PASS` (JUnit `47164420…`: 5 539 случаев, 5 451 успешная, 0 падений/ошибок, 88 пропусков); `docs.helpers.noble_xray_inventory verify` — RC=0, `ok=true`, `expected=43`, `passed=43`; по группам `previously_skipped` = 24/7/5/4/1/1/1; `missing=[]`, `unexpected=[]`, `not_previously_skipped=[]`, `not_passed=[]`, `duplicates=[]` во всех семи группах; `INVENTORY.json` SHA-256 `95a6806e4cd230d558973ccca010f60eff4428ae5ec418e53c1f40d8b5dea176` |
| `ENVIRONMENT` | **PASS** | `noble_vm_baseline.sh` — `PACKAGES=PASS` (`KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`); инвентарь до и после тестов совпал с закреплённым `unit-qt-environment.txt` (`cac36309…`, 38 805 байт); `ENVIRONMENT=PASS`; пакеты и venv в запуске не обновлялись |
| `CLEANUP` | **PASS** | `LEFTOVER_XRAY=0` — дочерних процессов Xray из временных каталогов нет; установленные файлы XGW отсутствуют; `CLEANUP=PASS`; все JUnit и логи сохранены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` `trial.qcow2` — 0 ошибок (1,34 % allocated, 6,16 % fragmented); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~8,8 с; от запуска QEMU до выхода ~5 мин 04 с; проверка в госте `CHECK_SECONDS=220` |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не затрагивался; установка/сборка/перезапуск на нём не выполнялись; изменений рабочих служб и файлов шлюза нет |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Группы: фактические счётчики и длительности

| Группа | Случаев | passed | failed | error | skipped | Длительность (JUnit), с |
| --- | --- | --- | --- | --- | --- | --- |
| `TARGET` | 7 | 7 | 0 | 0 | 0 | 3,477 (pytest 3,54) |
| `API` | 24 | 24 | 0 | 0 | 0 | 67,699 (pytest 67,70) |
| `APPLY` | 7 | 7 | 0 | 0 | 0 | 18,588 (pytest 18,65) |
| `SYNTAX` | 5 | 5 | 0 | 0 | 0 | 15,750 (pytest 15,75) |
| `LAYOUT` | 4 | 4 | 0 | 0 | 0 | 7,663 (pytest 7,66) |
| `SHADOW` | 1 | 1 | 0 | 0 | 0 | 3,281 (pytest 3,28) |
| `GRPC` | 1 | 1 | 0 | 0 | 0 | 6,458 (pytest 6,47) |
| `FREEPOOL` | 1 | 1 | 0 | 0 | 0 | 2,677 (pytest 2,67) |
| **Итого 7 групп** | **43** | **43** | **0** | **0** | **0** | **125,593** |

- Все 43 случая в семи группах — ранее пропущенные тесты полной приёмки; в новом прогоне
  каждый из них `passed`, новых пропусков и падений нет. Оставшиеся 45 из 88 пропусков
  полной приёмки не входят в выбранные 43 сценария.
- `TARGET` (7 контрактов помощника) выполнен в том же госте до групп; все 7 прошли.
- Колёса gRPC (`grpcio 1.86.1`, `protobuf 7.37.0`, `typing_extensions 4.16.0`) ставились
  только во временный каталог `deps` через `pip --isolated --no-index --no-deps`; системное
  и закреплённое окружение не менялось (`ENVIRONMENT=PASS`).
- Стабильный Xray распакован из принятого архива (`xray`, `geoip.dat`, `geosite.dat`);
  SHA-256 стабильного ELF `e87bce58…` подтверждён, `xray version` — `26.11.9 (676eaf6,
  go1.27.3)`; flat-ELF `7c79a63c…` — `26.11.9 (2c3bd12, go1.27.5)`.

## Изоляция, сохранность и рабочий шлюз

Гость загружен из `trial.qcow2` — дочерней копии запечатанного кеша Qt; сетевой адаптер
отсутствовал (`-nic none`, в госте только `lo`); входы (`candidate.tar`,
`unit-qt-environment.txt`, `Xray-linux-64.zip`, `flat-xray`, колёса gRPC,
`full-unit-qt.xml`, `sources.sha256`) подключены отдельным диском с `readonly=on` и
смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены в госте до и
после и на хосте после выключения (`sources.sha256` — `7e9ea08f…`, OK). Кеш Qt
(`unit-qt-base.qcow2` `5a11364a…`, запись `dae37c41…`, инвентарь `cac36309…`) после
запусков не изменился; `cache.sha256` сверен до и после. Установленных файлов XGW в
госте нет; дочерних процессов Xray из временных каталогов не осталось (`CLEANUP=PASS`).
Принятый образ `b87f0ac5…` не изменялся; `qemu-img check` `trial.qcow2` — 0 ошибок.
Временные диски, seed, `trial.qcow2` и каталог закрепления удалены; кеш Qt оставлен
локально для повторной приёмки.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `3e9e4b81` добавляет проверку, что все 43 ранее пропущенных сценария Unit and Qt
с закреплёнными Xray действительно выполняются и проходят: `TARGET` 7/7, `API` 24/24,
`APPLY` 7/7, `SYNTAX` 5/5, `LAYOUT` 4/4, `SHADOW` 1/1, `GRPC` 1/1, `FREEPOOL` 1/1 — всего
**43/43** без падений, ошибок и пропусков; `INVENTORY` `ok=true` (`expected=43`,
`passed=43`, все расхождения пусты) при прежнем JUnit `47164420…` (5 451 успешная
проверка, 88 пропусков). `ENVIRONMENT` подтвердил неизменность закреплённого окружения
(`cac36309…`), `CLEANUP` — отсутствие оставшихся процессов Xray и установленных файлов
XGW, `SHUTDOWN` — штатное выключение и целостность диска; кеш Qt, принятый образ и входы
не изменились. Рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
