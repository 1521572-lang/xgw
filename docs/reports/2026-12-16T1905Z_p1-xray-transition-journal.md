# ThinkCentre · P1 · Журнал смены ядра и конфигураций Xray

Проверка управляемого обновления `xgw cores update xray` с подменёнными бинарниками и службами в
одной Ubuntu 24.04 VM: обе версии должны принять общую форму применённого, резервного и отложенного
файлов до записи на диск; проверяются конфиги при запуске кандидата, возврат исходных байтов при
отказе и восстановление после прерывания записи или обмена каталогов; штатный возврат после
успешного обновления использует общую форму, которую принимает прежнее ядро. Итог — **`PASS`**:
`SCOPE` 0, `TARGET` 8/8, `REGRESSION` 250 passed + 6 штатных skipped, `NATIVE` 2/2 на настоящих
ядрах; гость завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-transition-journal-2026-12-16-80a34e14` |
| SHA ТЗ (коммит публикации карточки) | `534b96c31f57a3da6614f3a25e4b8485ccb028b2` |
| Предыдущий отчёт очереди | `66c3f5daac3b0c582a7666fa1f9d7d1245758901` — предок ТЗ (`2026-12-16T1835Z_p1-xray-transition-preflight.md`) |
| Кандидат | `80a34e1499d2ef6090e40c4ef79c219c38424d4d` |
| Родитель и предок бандла | `d24a6d0dda38bdec06c6e947fc948d4aef28d908` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-transition-journal-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `97afb41dfbc60369546b0731ee3268c339a3f4578797340fd6ca4bec625b600f` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `9ff6dbe190296567f92dbd760c2529dbcb06e4d5360bca0dba540ab86ce2f4b3` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 6: `packaging/xgw-core-recover@.service`, `packaging/xgw-core.service`, `src/xgw/cores.py`, `src/xgw/paths.py`, `src/xgw/xraycore/update.py`, `tests/test_cores.py` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` (`Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)`) |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` (`Xray 26.11.9 … 2c3bd12 (go1.27.5 linux/amd64)`) |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `da1d908b-d6d4-4d9f-9ea5-760c6e2295c4` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно шесть файлов; SHA-256 `candidate.tar` сверен на хосте и в госте (`sources.sha256` OK); SHA-256 обоих ELF совпали в хосте и госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `SCOPE` | **PASS (RC=0)** | в `packaging/xgw-core.service` и `packaging/xgw-core-recover@.service` есть `ProtectSystem=strict` и точная строка `ReadWritePaths=/opt/xgw /var/lib/xgw -/run/xgw -/etc/xgw/xray` |
| `TARGET` | **PASS** | 8 passed, 0 failed, 0 errors, 0 skipped, 129 deselected за 38,26 с (JUnit: 8 tests, 0 failures) |
| `REGRESSION` | **PASS** | 250 passed, 0 failed, 0 errors, 6 skipped, 2 deselected за 222,23 с (3:42), код 0: `test_cores` 137, `test_applier` 35, `test_ops` 78, `test_xray_transition` 6 |
| `NATIVE` | **PASS** | 2 passed, 0 failed за 7,74 с на настоящих ядрах: `forward` и `return` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,8 с |

Незавершённых фаз нет; первые отказы фаз отсутствуют.

## Восемь сценариев TARGET: результаты и состояние после отказов

Во всех сценариях обновление идёт с `26.11.9` на `26.12.1`; подменённые ядро и служба считают
плоскую форму обязательной для `26.12.1`, а вложенную — отклоняют. Исходные байты трёх файлов
(`applied`, `last_good`, `pending`) — вложенный `socks`-outbound; тестовые секреты в отчёт не
переносятся.

| Сценарий | Код / итог | Журнал (`xray.pending`) и файлы |
| --- | --- | --- |
| `test_xray_format_upgrade_sets_shared_configs_before_restart` | update `0`, rollback `0` | перед перезапуском кандидата: установлен `26.12.1`, журнал имеет режим **0600** и `xray_configs` с ключами `applied`, `pending`, `last_good`; все три конфига уже в общей плоской форме и с режимом **0600**. После успеха журнал удалён, байты отличаются от исходных. Штатный `rollback` на `26.11.9` проходит и **сохраняет общие плоские байты** — прежнее ядро их принимает |
| `test_xray_format_upgrade_restores_bytes_when_candidate_does_not_start` | update `1` | первый перезапуск видит `26.12.1` и изменённые конфиги; после отказа кандидата запущен `26.11.9` с **исходными байтами** трёх конфигов; журнал удалён |
| `test_xray_format_upgrade_restores_bytes_if_exchange_fails` | update `1` | обмен каталогов падает после записи конфигов; перезапусков нет (`restarts=0`), установлен `26.11.9`, все три конфига возвращены к **исходным байтам**, журнал удалён |
| `test_xray_format_upgrade_recovers_config_bytes_after_interruption[partial-config]` | update прерван, recover `0` | после сбоя на записи первого конфига: `applied` изменён, `last_good` и `pending` ещё исходные; после `recover(before_start=True)`: установлен `26.11.9`, перезапусков нет, все три файла — **исходные байты**, журнал удалён |
| `test_xray_format_upgrade_recovers_config_bytes_after_interruption[before-exchange]` | update прерван, recover `0` | после сбоя перед обменом: все три конфига в плоской форме (отличаются от исходных); после `recover`: `26.11.9`, перезапусков нет, **исходные байты**, журнал удалён |
| `test_xray_format_upgrade_recovers_config_bytes_after_interruption[after-exchange]` | update прерван, recover `0` | после сбоя после обмена каталогов: конфиги изменены; после `recover`: `26.11.9`, перезапусков нет, **исходные байты**, журнал удалён |
| `test_xray_format_upgrade_preserves_concurrent_config_and_recovery_journal` | update `1` | во время проверки в `last_good` выполнена посторонняя запись: она **сохранена без изменений**; журнал `xray.pending` и каталог `xray.new` с новым бинарником остались для ручного восстановления; выполнена 1 перезагрузка (`restarts=1`); авто-возврат не перезаписал посторонний файл |
| `test_xray_format_upgrade_stops_on_unreadable_pending_config` | update `1` | `pending` содержит `not a config`: обновление остановлено до записи; установлен `26.11.9`, перезапусков нет; `applied` и `last_good` — исходные байты, `pending` — `not a config`; журнал и каталог `xray.new` отсутствуют |

Итого: при штатном успехе журнал и конфиги имеют режим **0600**; после аварийного возврата
(отказ запуска, ошибка обмена, прерывание на любой из трёх стадий) три конфига восстановлены
байт-в-байт к исходным, журнал снят, установлено прежнее ядро; при посторонней записи файл не
перезаписывается, а журнал и `xray.new` сохраняются.

## Реализация журнала и возврата

- `update.prepare_transition` вызывает общий разбор `_inspect_transition` и возвращает только
  проверенные `ConfigChange` (исходные байты, спроецированный JSON с отступом 2 и переводом строки,
  `mode`, `owner`, SHA-256 исходного и спроецированного); при `ready=false` поднимает `JobError` с
  причиной. `_preflight_file` для применённого/резервного/отложенного проверяет обычный файл,
  режим (не более `0777`), разбирает JSON, при необходимости переводит outbounds в плоскую форму,
  считает `current`/`candidate`, а для `applied` — ещё и `original` на текущем ядре.
- `update.apply_transition` перед записью сверяет, что каждый файл всё ещё равен исходным байтам,
  и записывает спроецированную форму через `paths.atomic_write_bytes(..., mode=..., owner=...,
  strict_sync=True)`.
- `update.restore_transition` проверяет ключи записи, base64, SHA-256 оригинала, права/владельца;
  файл, уже равный оригиналу, пропускает; если текущие байты не равны спроецированным, поднимает
  `JobError` («конфиг изменился после начала обновления. Журнал сохранён») и ничего не перезаписывает;
  иначе атомарно возвращает исходные байты с исходными режимом и владельцем.
- `cores.Job.update`: при `requires_flat_settings(new_bin)` предполётная проверка идёт с
  `check_applied=False`; под блокировкой проверяется неизменность применённого конфига,
  `prepare_transition` формирует изменения; в `xray.pending` пишутся `xray_configs` (base64
  оригинала, SHA-256, режим, владелец), режим журнала — `0600` при наличии записей; затем
  `apply_transition` и обмен каталогов. При отказе обмена, перезапуска/проверки или при восстановлении
  (`_recover_update`) вызывается `restore_transition`; при `verified` штатный `rollback` оставляет
  общие конфиги, которые принимает прежнее ядро.
- `paths.atomic_write_bytes` получил необязательного `owner`: `fchmod`/`fchown` до записи данных,
  явный режим сохраняется и после публикации; `cores.XrayAdapter.precheck` принимает
  `check_applied`; оба systemd-юнита обновления получили `ReadWritePaths=… -/etc/xgw/xray` при
  `ProtectSystem=strict`, чтобы журнал/конфиги были доступны для записи.

## REGRESSION, NATIVE и штатные пропуски

`REGRESSION`: 250 passed, 6 skipped, 2 deselected (настоящие ядра исключены `-k 'not
real_xray_preflight'`) за 222,23 с; по модулям `test_cores` 137, `test_applier` 35, `test_ops` 78,
`test_xray_transition` 6. Штатные пропуски: 4× `test_cores.py::test_boot_recovery_with_restricted_systemd_unit[…]`
— требуется изолированная приёмка восстановления systemd; `test_cores.py::test_xray_precheck_with_the_real_binary` —
не задан `XGW_XRAY_BIN`; `test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` —
нужен root. В `TARGET` и `NATIVE` пропусков нет.

`NATIVE`: 2 passed за 7,74 с на настоящих ELF (`stable-xray` и `flat-xray`, SHA-256 сверены в
госте): `forward` и `return` подтверждают, что предварительная проверка совместимости с реальными
ядрами проходит в обоих направлениях.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе есть
Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в offscreen-режиме.
`candidate.tar`, `sources.sha256` и оба ELF переданы на отдельном диске; после прогона их SHA-256 на
диске совпали с закреплёнными, `sources.sha256` проверен повторно — входы и ядра не изменялись.
Содержимое резервных конфигов с тестовыми секретами оставалось в приватных временных каталогах VM и в
отчёт не переносилось.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 18:58:37 UTC,
`reboot: Power down` примерно через 7,8 с (метки ядра 361,74 → 369,54 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 1,61 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не сработал; от запуска QEMU до
выключения — около 6 мин 18 с. Логи и JUnit всех групп сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `80a34e14` добавляет журналируемую смену конфигураций Xray при обновлении ядра: общая
плоская форма проверяется для применённого, резервного и отложенного файлов до записи, применяется
атомарно с сохранением режима/владельца, журнал с `xray_configs` пишется с режимом 0600, а при отказе
запуска, ошибке обмена или прерывании на любой стадии исходные байты восстанавливаются, журнал
снимается, и прежнее ядро возвращается; штатный `rollback` сохраняет общую форму, принятую прежним
ядром. Посторонняя запись в конфиг не перезаписывается — журнал и `xray.new` остаются для ручного
восстановления; нечитаемый отложенный конфиг останавливает обновление до записи. `SCOPE` подтвердил
`ProtectSystem=strict` и доступ `-/etc/xgw/xray` обоим юнитам; `TARGET` 8/8, `REGRESSION` 250 passed +
6 штатных skipped, `NATIVE` 2/2; гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
