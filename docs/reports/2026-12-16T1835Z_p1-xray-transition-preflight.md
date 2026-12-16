# ThinkCentre · P1 · Предварительная проверка перехода и возврата Xray

Проверка `xgw cores preflight-xray` в одной Ubuntu 24.04 VM: для применённого, резервного и
отложенного конфигов команда ищет форму исходящих настроек, которую принимают текущее и кандидатное
ядра; для применённого конфига отдельно проверяется его исходная форма на текущем ядре. Проверка
идёт без записи конфигов, замены бинарника или перезапуска службы. Итог — **`PASS`**: `TARGET` 6/6,
`REGRESSION` 274 passed + 6 штатных skipped, `NATIVE` 2/2 на настоящих ядрах в обоих направлениях
(`forward`: `converted=6`; `return`: `converted=0`), исходные файлы не изменены; гость завершён
штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-transition-preflight-2026-12-16-17636650` |
| SHA ТЗ (коммит публикации карточки) | `8de1480c495eeb9c97518124cb9253c02aeb7f2a` |
| Предыдущий отчёт очереди | `d3c0e19cc12bf87723309d67e20ce3f5c0695c3e` — предок ТЗ (`2026-12-16T1800Z_p1-xray-flat-settings-generation-r2.md`) |
| Кандидат | `17636650b856734b8d7c45ac37b49ce52d04a5ac` |
| Родитель и предок бандла | `7ec1da9ab19f51e4287de319f4870bbae048bdd7` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-transition-preflight-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `044cc443aa1f0a57f68e2c4f3329f5221635e811c43e5c4174b35c7e9e4eb1aa` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `3d2006c56f5ab156bb63ff1cc7693c9a2fdf32fdd4786783ee70ac0cc407dadb` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 3: `src/xgw/cli.py`, `src/xgw/xraycore/update.py`, `tests/test_xray_transition.py` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` (`Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)`) |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` (`Xray 26.11.9 … 2c3bd12 (go1.27.5 linux/amd64)`) |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `e4824fb0-c8c6-4316-903e-c88156501a98` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно три файла; SHA-256 `candidate.tar` сверен на хосте и в госте (`sources.sha256` OK); SHA-256 обоих ELF совпали в хосте и госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `TARGET` | **PASS** | 6 passed, 0 failed, 0 errors, 0 skipped, 2 deselected за 4,45 с (JUnit: 6 tests, 0 failures) |
| `REGRESSION` | **PASS** | 274 passed, 0 failed, 0 errors, 6 skipped за 329,00 с (5:29): `test_cores` 129, `test_ops` 78, `test_cli_commands` 73; код 0 |
| `NATIVE` | **PASS** | 2 passed, 0 failed за 6,24 с на настоящих ядрах: `forward` (stable→flat) и `return` (flat→stable) |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~6,8 с |

Незавершённых фаз нет; первые отказы фаз отсутствуют.

## Реализация preflight

- `xgw cores preflight-xray <candidate>` (`cli.py`) вызывает `update.preflight_transition(paths, candidate)`,
  печатает JSON-отчёт и возвращает `0` при `ready`, иначе `1`.
- `preflight_transition` проверяет незавершённое обновление ядра (`core_update_pending`), маркер
  `api_dirty` (`api_dirty`), снимает штампы `(dev, ino, size, mtime_ns, ctime_ns)` с трёх конфигов
  (`applied`, `last_good`, `pending`), маркера `api_dirty`, текущего и кандидатного бинарников;
  отсутствие/непригодность бинарника даёт `{current|candidate}_binary_unavailable`. Форма для
  совместной проверки выбирается по бинарникам: `flat = requires_flat_settings(current) or
  requires_flat_settings(candidate)`. Каждый существующий конфиг разбирается, при необходимости
  переводится в плоскую форму через `convert.xray_flat_outbound`, число изменённых outbound
  записывается в `converted`; непригодные данные дают состояния `unreadable`, `invalid` или
  `unsupported_layout`.
- Вердикты `current` и `candidate` считает `_preflight_verdict`: для пробы конфиг копируется с
  удалёнными `tun`-inbound и `log.loglevel = "none"` (TUN не создаётся, рабочий журнал не
  открывается), вызывается `validate.validate_config`, наружу отдаётся только
  `pass`/`rejected`/`unavailable` — текст ядра (`_detail`) в отчёт не попадает. Для `applied` при
  изменении формы дополнительно проверяется `original` на текущем ядре. Состояние файла — `pass`,
  если все проверки `pass`, иначе `blocked`; `ready` требует `pass`/`absent` для всех файлов.
- После проверки штампы и `cores.pending_updates` сверяются повторно: любое изменение даёт
  `state_changed`; `OSError` при работе с путями — `paths_unavailable`. Никаких записей в конфиги,
  подмены бинарника или обращений к службе нет.

## Шесть сценариев TARGET

| Сценарий | Что подтверждено |
| --- | --- |
| `test_preflight_cli_checks_all_configs_without_writing_them` | CLI с тремя файлами (`applied`, `last_good`, `pending`) возвращает `0`; `applied` — `pass`, `converted=1`, `original=pass`, `current=pass`, `candidate=pass`; `last_good` и `pending` — `pass`, `converted=1`; валидатор получает только `http`-inbound (TUN удалён) и `log={"loglevel":"none"}`; байты всех трёх файлов до/после совпали; `config_file` и `cores_state_file` не созданы |
| `test_preflight_stops_if_rollback_kernel_cannot_read_shared_form` | при отказе текущего ядра принять общую плоскую форму и приёме её кандидатом CLI возвращает `1`; `ready=false`, `reason=config_incompatible`, `applied` — `blocked`, `converted=1`, `current=rejected`, `candidate=pass`, `original=pass`, `last_good`/`pending` — `absent`; текст ошибки ядра с `private-fixture-password` в вывод не попадает, исходный файл остаётся во вложенной форме |
| `test_preflight_rejects_configuration_changed_during_check` | изменение `xray.json` во время проверки даёт `ready=false`, `reason=state_changed` |
| `test_preflight_stops_while_a_transition_is_unsettled[api]` | существующий `api_dirty` → `ready=false`, `reason=api_dirty`, `files={}`; валидатор не вызывается |
| `test_preflight_stops_while_a_transition_is_unsettled[core]` | отложенное обновление ядра → `ready=false`, `reason=core_update_pending`, `files={}`; валидатор не вызывается |
| `test_preflight_requires_a_valid_applied_configuration` | отсутствующий `applied` → `missing`; повреждённый JSON → `unreadable`; `{"outbounds":[None]}` → `invalid`; валидатор не вызывается |

## NATIVE и EVIDENCE: оба направления

`NATIVE` (`tests/test_xray_transition.py::test_real_xray_preflight_in_both_directions[forward|return]`)
прошёл 2/2 на настоящих ядрах; дополнительный EVIDENCE-прогон с тремя конфигами зафиксировал отчёты и
неизменность байтов:

| Направление | Текущее → кандидат | Конфиг | `rc` / `ready` | `applied` | `last_good` / `pending` | Байты файлов |
| --- | --- | --- | --- | --- | --- | --- |
| `forward` | stable `e87bce58…` → flat `7c79a63c…` | вложенный, 6 протоколов | `0` / `true` | `state=pass`, `converted=6`, `current=pass`, `candidate=pass`, `original=pass` | `pass`, `converted=6`, `current=pass`, `candidate=pass` | не изменены (`unchanged=True`) |
| `return` | flat `7c79a63c…` → stable `e87bce58…` | плоский, 6 протоколов | `0` / `true` | `state=pass`, `converted=0`, `current=pass`, `candidate=pass`, `original=pass` | `pass`, `converted=0`, `current=pass`, `candidate=pass` | не изменены (`unchanged=True`) |

При переходе к плоскому формату `converted` равен `6` для применённого конфига; при возврате текущий
плоский комплект принимают оба ядра, а `converted` равен `0`. В обоих направлениях `ready=true`,
`reason=""`, исходные байты конфигов не изменились; TUN-пробы не запускались, подробности ядер в
отчёт не попали.

## Шесть штатных пропусков REGRESSION

- `tests/test_cores.py::test_boot_recovery_with_restricted_systemd_unit[activating-xray|activating-sing-box|verified-xray|verified-sing-box]`
  — 4 пропуска: требуется изолированная приёмка восстановления systemd.
- `tests/test_cores.py::test_xray_precheck_with_the_real_binary` — не задан `XGW_XRAY_BIN`.
- `tests/test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` — нужен root.

Остальные 274 случая `test_cores`/`test_ops`/`test_cli_commands` прошли; `TARGET` и `NATIVE`
пропусков не имеют.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе есть
Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в offscreen-режиме.
`candidate.tar`, `sources.sha256` и оба ELF переданы на отдельном диске; после прогона их SHA-256 на
диске совпали с закреплёнными, `sources.sha256` проверен повторно — входы и ядра не изменялись.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 18:29:59 UTC,
`reboot: Power down` примерно через 6,8 с (метки ядра 439,09 → 445,85 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 2,05 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не сработал; от запуска QEMU до
выключения — около 7 мин 37 с. Логи и JUnit всех групп сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи, JUnit и `EVIDENCE.log` сохранены локально.

## Вывод

Кандидат `17636650` добавляет `xgw cores preflight-xray`: команда проверяет применённый, резервный и
отложенный конфиги на текущем и кандидатном ядрах, подбирает общую форму (вложенную или плоскую) и
отдельно проверяет исходную форму применённого конфига на текущем ядре; при несовместимом ядре
возврата, изменении файла во время проверки, незавершённом применении и отсутствующем/повреждённом
применённом конфиге она блокирует переход (`ready=false`, код 1) без записи конфигов, без TUN-проб и
без раскрытия подробностей ядра. `TARGET` 6/6, `REGRESSION` 274 passed + 6 штатных skipped,
`NATIVE` 2/2: `forward` — `converted=6`, `return` — `converted=0`, исходные байты файлов не изменены;
гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог
приёмки — **`PASS`**.
