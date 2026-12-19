# ThinkCentre · P1 · Заключительная приёмка 21 пропуска Unit and Qt

Исходная сводная приёмка 15:43 UTC дала 5 451 успешную проверку и 88 штатных пропусков;
приёмки 17:15 UTC и 17:48 UTC закрыли 43 сценария Xray и 24 сценария платформы
(nftables, worker, qcow2). Настоящая приёмка закрывает оставшиеся 21: восемь проверок
восстановления ядер через systemd (BOOT и TRANSITION), девять живых проверок sing-box,
теневую пробу с systemd и меткой, две проверки событий/владения архивом и проверку
синтаксиса dnsmasq. Кандидат `162c42d3` добавляет `docs/helpers/core_boot_native_vm.py` и
`docs/helpers/noble_final_native_inventory.py`, обобщает `docs/helpers/noble_xray_inventory.py`
на сводную проверку покрытия и расширяет `tests/test_noble_xray_inventory.py`. Поставляемые
файлы равны принятой ревизии `a8046707` и Linux-архиву `c85d1aa9…`; помощники кеша равны
`af0aa32c`, а `tests/test_cores.py`, `tests/test_singbox_live.py`, `tests/test_shadow.py`,
`tests/test_events.py`, `tests/test_ops.py`, `tests/test_net.py` не изменены относительно
родителя.

В изолированном госте без сети (`-nic none`, только `lo`) пройдены все группы:
**TARGET 26/26** (3,08 с), **DNSMASQ 1/1** (4,02 с), **BOOT 4/4** (26,12 с;
`CORE_NATIVE=PASS boot_sandbox=4`, `CLEANUP=PASS`), **TRANSITION 4/4** (48,42 с;
`CORE_NATIVE=PASS xray_transition=4`, `CLEANUP=PASS`), **SINGBOX 9/9** (14,14 с),
**ROOT 2/2** (15,65 с), **SHADOW_ROOT 1/1** (8,60 с; `SHADOW_RULESET=PASS`) — всего
**47/47** без падений, ошибок и пропусков. **INVENTORY** — `ok=true`, `expected=21`,
`passed=21`; по группам BOOT 4, TRANSITION 4, SINGBOX 9, SHADOW_ROOT 1, ROOT 2, DNSMASQ 1 —
все ранее пропущены и теперь прошли; списки расхождений пусты. **PARTITION** —
`ok=true`, `previously_skipped=88`, `selected=88`, `missing=[]`,
`not_previously_skipped=[]`, `duplicates=[]`, `wrong_counts={}`: три набора (43 Xray,
24 платформы, 21 финальный) образуют точное непересекающееся покрытие всех 88 исходных
пропусков; после блока не остаётся ни одного из 88. **ENVIRONMENT** — `PASS`
(`CACHE_ENVIRONMENT=PASS`, инвентарь до/после равен принятому `cac36309…`, Python-окружение
неизменно); `dnsmasq-base 2.91` уже присутствовал в кеше, установка не потребовалась.
Временная root-owned копия venv для root-фаз с `CAP_NET_ADMIN` создана с правами чтения и
обхода, версии совпали с `TEST_PY`, копия удалена перед выключением. **CLEANUP** — `PASS`:
временных core/shadow unit-файлов, процессов и каталогов нет, тестовые фикстуры удалены,
установленных файлов XGW нет. `PIN`, `TARGET`, `BOOT`, `TRANSITION`, `SINGBOX`,
`SHADOW_ROOT`, `ROOT`, `DNSMASQ`, `INVENTORY`, `PARTITION`, `ENVIRONMENT`, `CLEANUP`,
`SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-final-native-inventory-2026-12-19-162c42d3` |
| SHA ТЗ (коммит публикации карточки) | `fd05c24d859c2d07fd80e55e3bf1050c9bcb1cd4` |
| Предыдущий отчёт очереди | `ed7f65415287b4c3ade88302350260700ac13bd4` — `2026-12-19T1748Z_p1-noble-platform-native-inventory.md`, входит в ТЗ |
| Предыдущая полная приёмка | `ac4ac69c38a87157d3c3bd41bbd0f53fbc560371` — отчёт `2026-12-19T1543Z_p1-noble-unit-qt-baseline.md`, входит в ТЗ |
| Кандидат | `162c42d3ea35cc62a00d85898f0fcc260bf0bb96` |
| Родитель и предок бандла | `9cc61a2cc6c28aac2a56e143d83c24785d248962` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/noble-final-native-inventory-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `eea7241705968bc1ae812aa36101cafbefc4a2f62aee2087722cfad5930dde9d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `790ea6ed62d45528fafc7bdb2ff33f5ef8f041b469059af7f6f8f16e2cea4e8b`; изменены 4 файла: `docs/helpers/core_boot_native_vm.py`, `docs/helpers/noble_final_native_inventory.py`, `docs/helpers/noble_xray_inventory.py`, `tests/test_noble_xray_inventory.py` (список — `867c27cd88026cfe1e6665fa5b97ec288f1934624f4ced4545f578079ef7c176`) |
| Принятая ревизия Linux-архива | `a8046707e2c342f6b88f372a8ddee0c4e2516e44`; SHA-256 архива `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3`, 2 210 722 байта; поставляемые файлы, помощники кеша и перечисленные тестовые файлы равны (`git diff --exit-code`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен при закреплении и после выключения |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`; инвентарь `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены до и после |
| SHA-256 предыдущего полного JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d` — 5 539 случаев: 5 451 успешная проверка, 0 падений, 0 ошибок, 88 штатных пропусков |
| SHA-256 `INVENTORY.json` | `2430991aeedec491d9edb4b4c8ebf1afab0fe95b59c99e779ccb58925e1747a2` — `ok=true`, `expected=21`, `passed=21`; `partition.ok=true`, `previously_skipped=88`, `selected=88` |
| SHA-256 `sources.sha256` | `71042c7c4c7c22944f855267486526e2e767719a2e77b0afca8958e2c5f7b3d0` — охватывает `candidate.tar`, `unit-qt-environment.txt`, `full-unit-qt.xml`, `stable-xray`, `flat-xray`, `sing-box-1.14.7-linux-amd64.tar.gz`; сверен в госте до и после и на хосте после выключения |
| SHA-256 стабильного ELF Xray 26.11.9 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` — извлечён из принятого архива `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`; версия `Xray 26.11.9 (676eaf6, go1.27.3)` |
| SHA-256 flat Xray | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` — `Xray 26.11.9 (2c3bd12, go1.27.5)` |
| SHA-256 архива sing-box 1.14.7 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; Xray 26.11.9, sing-box 1.14.7, `dnsmasq`/`dnsmasq-base 2.91-0ubuntu0.24.04.2`, `nftables 1.0.9-1ubuntu0.2`; `boot_id`: подготовительная контрольная загрузка `39ff05b8-0c7e-483a-bbaf-4250c063e940`, измерительная — `c2de6578-9608-4d4d-904c-908d0daadb76` |

## Результаты по фазам

| Фаза | Итог | Счётчик / основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `fd05c24d`; `parent`, `report`, `prior`, `release`, `af0aa32c` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно 4 ожидаемых файла; `git diff --exit-code` по поставляемым файлам, помощникам кеша и неизменённым тестовым файлам — отличий нет; SHA-256 `candidate.tar`, кеша Qt, `full-unit-qt.xml`, `stable-xray` (из архива с проверкой `b651f7e1…`), `flat-xray`, архива sing-box и `sources.sha256` сверены; `trial.qcow2` создан из кеша (`TRIAL.json`) |
| `TARGET` | **PASS** | **26 passed** (3,08 с; JUnit 3,076 с), RC=0 — `tests/test_noble_xray_inventory.py`: 7 сценариев отказов отбора для трёх наборов групп (Xray 43, платформа 24, финальный 21 — 21 тест) и 5 сценариев полного непересекающегося partition всех 88 пропусков |
| `BOOT` | **PASS** | **4 passed** (26,12 с; JUnit 26,122 с), RC=0 — `systemd-run` с ограничениями `xgw-core-recover@.service` и `CAP_NET_RAW`: 4 случая `test_boot_recovery_with_restricted_systemd_unit`; `CORE_NATIVE=PASS boot_sandbox=4`, `CLEANUP=PASS` |
| `TRANSITION` | **PASS** | **4 passed** (48,42 с; JUnit 48,420 с), RC=0 — `test_boot_recovers_xray_transition_with_restricted_systemd_unit` на стадиях `partial-config`, `after-exchange`, `conflict`, `verified` с flat-Xray; `CORE_NATIVE=PASS xray_transition=4`, `CLEANUP=PASS` |
| `SINGBOX` | **PASS** | **9 passed** (14,14 с; JUnit 14,139 с), RC=0 — `tests/test_singbox_live.py` в отдельном сетевом пространстве имён на loopback `192.0.2.10/24` с маршрутом только через `lo` и изолированным sing-box `1.14.7` |
| `SHADOW_ROOT` | **PASS** | **1 passed** (8,60 с; JUnit 8,602 с), RC=0 — `test_live_shadow_systemd_identity_and_packet_mark`: теневой Xray `26.11.9` в transient unit с `DynamicUser`, `CAP_NET_RAW`, `NetworkNamespacePath`, метка пакета в nftables и удаление таблицы; `SHADOW_RULESET=PASS`. В образе `/run` смонтирован с `noexec`; в одноразовом измерительном госте перед прогоном включён `exec` на `/run` (`RUN_REMOUNT_RC=0`, опции `rw,nosuid,nodev,relatime`), иначе systemd не мог исполнить Xray из временного каталога; изменение не сохранилось после выключения |
| `ROOT` | **PASS** | **2 passed** (15,65 с; JUnit 15,652 с), RC=0 — `tests/test_events.py::test_monitor_events_arrive_while_process_runs` и `tests/test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` |
| `DNSMASQ` | **PASS** | **1 passed** (4,02 с; JUnit 4,020 с), RC=0 — `tests/test_net.py::test_real_dnsmasq_accepts_config`; `Dnsmasq version 2.91`; установка `dnsmasq-base` не потребовалась — пакет `2.91-0ubuntu0.24.04.2` уже присутствовал в кеше (контрольная подготовительная загрузка: `apt-get install dnsmasq-base` — «already the newest version», 0 установлено/обновлено; инвентарь до/после равен принятому, Python неизменен; QEMU RC=0, штатное выключение ~7,5 с) |
| `INVENTORY` | **PASS** | `PREVIOUS_INVENTORY=PASS` (JUnit `47164420…`: 5 539 случаев, 5 451 успешная, 0 падений/ошибок, 88 пропусков); `docs.helpers.noble_final_native_inventory verify` — RC=0, `ok=true`, `expected=21`, `passed=21`; `previously_skipped` = 4/4/9/1/2/1; все `missing`, `unexpected`, `not_previously_skipped`, `not_passed`, `duplicates` пусты; `INVENTORY.json` — `2430991a…` |
| `PARTITION` | **PASS** | `ok=true`, `previously_skipped=88`, `selected=88`, `missing=[]`, `not_previously_skipped=[]`, `duplicates=[]`, `wrong_counts={}` — наборы 43 (Xray) + 24 (платформа) + 21 (финальный) точно и без пересечений покрывают все 88 пропусков исходной приёмки; после блока остаётся 0 из 88 |
| `ENVIRONMENT` | **PASS** | `CACHE_ENVIRONMENT=PASS`; `noble_vm_baseline.sh` — `PACKAGES=PASS` (`RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `KERNEL_USN/…=MEETS`); инвентарь до и после тестов и `recovery-environment` равны принятому `unit-qt-environment.txt` (`cac36309…`, 38 805 байт; все три файла совпали); Python-окружение неизменно; добавленных/изменённых пакетов нет |
| `CLEANUP` | **PASS** | `LEFTOVER_UNITS=0`, `LEFTOVER_PROCESSES=0`, `LEFTOVER_DIRS=0`; установленных файлов XGW нет; временная root-копия venv удалена; core-хелперы напечатали `CLEANUP=PASS`; `SHADOW_RULESET=PASS`; тестовые фикстуры удалены; `CLEANUP=PASS`; все JUnit и логи сохранены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` `trial.qcow2` — 0 ошибок (4,41 % allocated, 3,44 % fragmented); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~6,3 с; от запуска QEMU до выхода ~4 мин 29 с; проверка в госте `CHECK_SECONDS=191` |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не затрагивался; установка/сборка/перезапуск на нём не выполнялись; изменений служб и файлов шлюза нет |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Группы: фактические счётчики, длительности и RC

| Группа | Случаев | passed | failed | error | skipped | Длительность (JUnit), с | RC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `TARGET` | 26 | 26 | 0 | 0 | 0 | 3,076 (pytest 3,08) | 0 |
| `BOOT` | 4 | 4 | 0 | 0 | 0 | 26,122 (pytest 26,12) | 0 |
| `TRANSITION` | 4 | 4 | 0 | 0 | 0 | 48,420 (pytest 48,41) | 0 |
| `SINGBOX` | 9 | 9 | 0 | 0 | 0 | 14,139 (pytest 14,17) | 0 |
| `SHADOW_ROOT` | 1 | 1 | 0 | 0 | 0 | 8,602 (pytest 8,60) | 0 |
| `ROOT` | 2 | 2 | 0 | 0 | 0 | 15,652 (pytest 15,68) | 0 |
| `DNSMASQ` | 1 | 1 | 0 | 0 | 0 | 4,020 (pytest 4,02) | 0 |
| **Итого** | **47** | **47** | **0** | **0** | **0** | **120,031** | **0** |

- Новый блок — 21 случай (BOOT 4, TRANSITION 4, SINGBOX 9, SHADOW_ROOT 1, ROOT 2,
  DNSMASQ 1); `TARGET` — 26 контрактов отбора/покрытия. Все 21 ранее пропущенных случая
  прошли, новых пропусков и падений нет.
- Сверка с прежним JUnit (`47164420…`): `missing`/`unexpected`/`not_previously_skipped`/
  `not_passed`/`duplicates` пусты во всех группах; `previously_skipped` по группам
  4/4/9/1/2/1; в `PARTITION` — `88/88`, `wrong_counts={}`. Идентификаторов несовпавших
  тестов и причин нет.
- Root-фазы (BOOT, TRANSITION, SINGBOX, SHADOW_ROOT, ROOT) выполнены от root в
  изолированных пространствах имён; для BOOT/TRANSITION использована временная
  root-owned копия того же venv с правами чтения и обхода: `RECOVERY_PY_OK 3.12.3 3.45.1
  8.4.2 7.10.7 6.6.1 6.4.2`, `recovery-environment.txt` совпал с `environment-before.txt`
  (`cac36309…`); копия удалена перед выключением. Внешней сети в измерительном госте не
  было; sing-box использовал только loopback `192.0.2.10` в приватном netns.

## Изоляция, сохранность и рабочий шлюз

Измерительный гость загружен из дочерней копии кеша Qt без сетевого адаптера
(`-nic none`, только `lo`); входы (`candidate.tar`, `unit-qt-environment.txt`,
`full-unit-qt.xml`, `stable-xray`, `flat-xray`, `sing-box-1.14.7-linux-amd64.tar.gz`,
`sources.sha256`) подключены отдельным диском с `readonly=on` и смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены в госте до и после и на хосте после
выключения (`sources.sha256` — `71042c7c…`, OK). Кеш Qt (`unit-qt-base.qcow2` `5a11364a…`,
запись `dae37c41…`, инвентарь `cac36309…`), принятый образ `b87f0ac5…` и Linux-архив
`c85d1aa9…` не изменились; `qemu-img check` `trial.qcow2` — 0 ошибок. Подготовительная
контрольная загрузка (для проверки dnsmasq) прошла штатно (QEMU RC=0, выключение ~7,5 с)
и не изменила ни одного пакета; измерительная — выключена штатно (QEMU RC=0).
Временные диски, seed, `trial.qcow2` и каталог закрепления удалены; кеш Qt оставлен
локально.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `162c42d3` закрывает оставшиеся 21 из 88 пропусков Unit and Qt: `TARGET` 26/26,
`BOOT` 4/4 (`CORE_NATIVE=PASS boot_sandbox=4`), `TRANSITION` 4/4
(`CORE_NATIVE=PASS xray_transition=4`), `SINGBOX` 9/9, `SHADOW_ROOT` 1/1
(`SHADOW_RULESET=PASS`), `ROOT` 2/2, `DNSMASQ` 1/1 — 47/47 без падений, ошибок и пропусков.
`INVENTORY` — `ok=true` (`expected=21`, `passed=21`), `PARTITION` — `ok=true`
(`previously_skipped=88`, `selected=88`, все списки пусты, `wrong_counts={}`); три набора
образуют полное непересекающееся покрытие всех 88 исходных пропусков. Инвентарь и
Python-окружение не менялись (`CACHE_ENVIRONMENT=PASS`, `ENVIRONMENT=PASS`); root-копия
venv и все временные фикстуры удалены (`CLEANUP=PASS`); кеш, принятый образ, архив и
входы сохранены; рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
