# ThinkCentre · P1 · Восстановление конфигов Xray в systemd

Проверка четырёх состояний журнала восстановления Xray под ограничениями systemd из принятого юнита
`xgw-core-recover@.service` в одной Ubuntu 24.04 VM: временная служба получает его свойства, каталоги
записи переносятся в изолированные префиксы, реальные ELF выполняют `xray run -test`. Итог —
**`PASS`**: `SCOPE` 0, `SYSTEMD` 4/4 без пропусков, `CLEANUP=PASS`,
`CORE_NATIVE=PASS xray_transition=4`, `REGRESSION` 250 passed + 6 штатных skipped; гость завершён
штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-transition-systemd-2026-12-16-3bb35bab` |
| SHA ТЗ (коммит публикации карточки) | `4d49946f86a12a7e6ddb079bcea66c73d40dd9a2` |
| Предыдущий отчёт очереди | `8cbd613e570c73a6bf1bb651960d6e5f103ea3bf` — предок ТЗ (`2026-12-16T1905Z_p1-xray-transition-journal.md`) |
| Кандидат | `3bb35bab7d5a7a56550ba368b5268af409edc552` |
| Родитель и предок бандла | `253d5a4b8b295b543863e7f76699260b3fb81782` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-transition-systemd-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `acdf33490cf9dab6c259fb1f3a4324077ba155402bf6ee2282c797ee6578a6e9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `9447a2c45c5c2a7f38468d537fa88bf34a3c2c99e0dfb4c4030c8693c9a07988` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/core_boot_native_vm.py`, `tests/test_cores.py` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` (`Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)`) |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` (`Xray 26.11.9 … 2c3bd12 (go1.27.5 linux/amd64)`) |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, systemd 255 (255.4-1ubuntu8.18), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `b9c42c07-0310-4dc5-82b0-8b9a4c7d81ee` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте (`sources.sha256` OK); SHA-256 обоих ELF совпали в хосте и госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `SCOPE` | **PASS (RC=0)** | оба юнита (`packaging/xgw-core.service`, `packaging/xgw-core-recover@.service`) содержат `ProtectSystem=strict` и точную строку `ReadWritePaths=/opt/xgw /var/lib/xgw -/run/xgw -/etc/xgw/xray` |
| `SYSTEMD` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 45,22 с; `CLEANUP=PASS`; `CORE_NATIVE=PASS xray_transition=4`; JUnit `SYSTEMD.xml` (4 tests, 0 failures/errors/skips), SHA-256 `363a791aa300f6ddd89c13000fcba09e2b08c90a4f5f433d55486b38db1823e8` |
| `REGRESSION` | **PASS** | 250 passed, 0 failed, 0 errors, 6 skipped, 6 deselected за 205,02 с (3:25), код 0: `test_cores` 137, `test_applier` 35, `test_ops` 78, `test_xray_transition` 6 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,4 с |

Незавершённых фаз нет.

## Четыре исхода восстановления под systemd

`SYSTEMD.xml` содержит четыре пройденных случая (без пропусков):

| Сценарий | Время | Код `cores recover xray --before-start` | Журнал и файлы после восстановления |
| --- | --- | --- | --- |
| `partial-config` | 6,82 с | `0` | Прерывание на записи первого конфига: изменён только `applied`; после recovery установлен прежний каталог (inode совпал), все три конфига восстановлены к исходным байтам с режимами `0640`/`0600`/`0640` и владельцами `(0,group)`, `(0,0)`, `(0,group)`, журнал и `xray.new` удалены, состояние задания `ok`; `restart` не вызывался |
| `after-exchange` | 10,62 с | `0` | Прерывание после обмена каталогов: все три конфига уже были изменены; recovery вернул старый каталог по inode, побайтно восстановил все три конфига с исходными режимами/владельцами, удалил журнал и `xray.new`; `restart` не вызывался |
| `conflict` | 9,66 с | `1` | В `last_good` посторонняя запись; recovery завершился с кодом 1 до запуска ядра: конфликтующий файл (`original + "\n"`), остальные файлы и журнал сохранены; видны оба комплекта — старый каталог по inode и новый бинарник в `xray.new`; текст задания содержит «Журнал сохранён» |
| `verified` | 6,84 с | `0` | Новый ELF остался активным (inode совпал), исходный комплект перемещён в `.prev` (inode совпал), общая плоская форма трёх конфигов сохранена, журнал и `xray.new` удалены; `validate_config` с активным ELF принимает конфиг |

Во всех четырёх случаях проверены ограничения sandbox: `Umask=0077`, `NoNewPrivs=1`,
маски `CapEff`/`CapPrm`/`CapBnd` равны только `CAP_NET_ADMIN` (`1<<12`), сетевое пространство имён
отличается от хостового, запись рядом с разрешённым каталогом (`/etc/xgw/outside-policy`) завершается
`EROFS`. Во всех сценариях `restart` при `cores recover xray --before-start` подменён на отказ, поэтому
подтверждено, что команда не запускает daemon Xray и не меняет службы шлюза. Режимы: конфиги Xray —
`0640` в каталоге `xray` с setgid (`2750`, группа `nogroup`), резервный файл — `0600`, журнал
`xray.pending` — `0600`, lock-файл задания — `0600`.

## Доступ к интерпретатору для ограниченной службы

Временная служба запускает `$TEST_PY` (`/home/ubuntu/xgw-venv/bin/python`) с
`CapabilityBoundingSet=CAP_NET_ADMIN`, то есть без `CAP_DAC_OVERRIDE`; каталог `/home/ubuntu` в образе
имеет режим `750`, поэтому первый пробный запуск `SYSTEMD` получил
`/home/ubuntu/xgw-venv/bin/python: No module named pytest`. Перед измеримым прогоном доступ был
открыт без изменения самого venv: `chmod o+x /home/ubuntu` и `chmod -R o+rX
/home/ubuntu/xgw-venv` (лог `ACCESS.log`: `/home/ubuntu` — `drwxr-x--x`, venv и site-packages —
`drwxr-xr-x`, `VENV_PYTEST=8.4.2`). После этого `SYSTEMD` прошёл 4/4. Изменение затрагивает только
одноразовую VM и не публикуется как часть продукта.

## Очистка временного юнита, REGRESSION и пропуски

Помощник создаёт временный юнит `systemd-run --unit=…` и в `finally` удаляет его (`remove_unit`),
копирует JUnit в `--junit`; после выхода временный каталог `/opt/xgw-core-native-*` удаляется, что
подтверждено `CLEANUP=PASS`; `SYSTEMD.xml` (SHA-256 `363a791a…`) сохранён в артефактах.

`REGRESSION` (без `real_xray_preflight` и без четырёх systemd-сценариев, которые выполнены в
`SYSTEMD`): 250 passed, 6 skipped, 6 deselected за 205,02 с; по модулям `test_cores` 137,
`test_applier` 35, `test_ops` 78, `test_xray_transition` 6. Штатные пропуски: 4×
`test_cores.py::test_boot_recovery_with_restricted_systemd_unit[…]` — требуется изолированная приёмка
восстановления systemd; `test_cores.py::test_xray_precheck_with_the_real_binary` — не задан
`XGW_XRAY_BIN`; `test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` — нужен root.
В `SYSTEMD` пропусков нет.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. `candidate.tar`, `sources.sha256` и оба ELF переданы на отдельном
диске; после прогона их SHA-256 на диске совпали с закреплёнными, `sources.sha256` проверен повторно —
входы и ядра не изменялись. Содержимое тестовых конфигов оставалось в приватных временных каталогах
VM и в отчёт не переносилось.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 19:41:52 UTC,
`reboot: Power down` примерно через 7,4 с (метки ядра 339,82 → 347,26 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 3,11 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не сработал; от запуска QEMU до
выключения — около 5 мин 55 с. Логи и JUnit всех групп сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи, JUnit, `ACCESS.log` и `SCOPE.log` сохранены локально.

## Вывод

Кандидат `3bb35bab` добавляет в `core_boot_native_vm.py` режим проверки Xray-перехода под реальным
systemd-sandbox: временная служба получает свойства `xgw-core-recover@.service`, каталоги записи
переносятся в изолированные префиксы, а `tests/test_cores.py` проверяет четыре состояния журнала.
`SYSTEMD` 4/4: `partial-config` и `after-exchange` восстанавливают старый каталог по inode и исходные
байты конфигов с исходными режимами/владельцами и удаляют журнал; `conflict` сохраняет конфликтующий
файл, остальные файлы, журнал и оба комплекта и завершается кодом 1 до запуска ядра; `verified`
оставляет новый ELF активным, переносит прежний комплект в `.prev` и сохраняет общую форму.
Ограничения `CAP_NET_ADMIN`, `NoNewPrivileges`, `UMask=0077`, сетевой изоляции и `EROFS` вне
разрешённых путей подтверждены; `restart` при восстановлении не вызывается; временный юнит и каталог
удалены (`CLEANUP=PASS`, `CORE_NATIVE=PASS xray_transition=4`). `SCOPE` 0, `REGRESSION` 250 passed +
6 штатных skipped; гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
