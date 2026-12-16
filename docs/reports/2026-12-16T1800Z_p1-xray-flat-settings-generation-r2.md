# ThinkCentre · P1 · Повтор приёмки выбора формата Xray

Повторная проверка кандидата `a6c475c5` с исправленной фикстурой: в первом прогоне сценарий сборки
падал с `NameError: name 'raw' is not defined`; теперь тест явно извлекает единственный разобранный
узел `(raw,), _, _ = parse_links_text(...)`. Итог — **`PASS`**: `FIRST` подтверждает прежний
`NameError`; `BASELINE` на дореализационной ревизии `a99bd090` с исправленным тестом даёт два
ожидаемых отказа по формату `settings`; кандидат проходит `TARGET` 17/17, `GENERATION` 150/150,
`PROBES` 163 passed + 4 штатных skipped, `NATIVE_STABLE` 1/1 и `NATIVE_FLAT` 1/1; гость завершён
штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-flat-settings-generation-r2-2026-12-16-a6c475c5` |
| SHA ТЗ (коммит публикации карточки) | `8b657cb2b80a5c7c9ed941c87ad1400533dcdd2b` |
| Предыдущий отчёт очереди | `7a3fc4d75d9fdabdb2021141abca302122c1b422` — предок ТЗ (`2026-12-16T1740Z_p1-xray-flat-settings-generation.md`, `FAIL` по `TARGET`/`BASELINE`) |
| Кандидат | `a6c475c5d11e638f37f4d03246b0a79f14056548` |
| Родитель и предок бандла | `6c3dcd367654f7135f65701e41e30952b9d27b7f` — совпал (`candidate^`) |
| Ревизия первого прогона | `158cd23b4187f40c1f027ddd02c7f341ceb4d930` — совпала (`parent^`); `git diff 158cd23b a6c475c5 -- src` пуст |
| Дореализационная ревизия | `a99bd09078e4c66698c37f7b93e7a1fb6529fe2c` — совпала (`first^`, `baseline.tar`) |
| Ветка бандла | `refs/heads/codex/xray-flat-settings-generation-r2-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `2a9555c2d3453abdddfb1e849d519c9ab2256ab0417b4319b2deebce170e1f6c` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `cd7c7a37fca9a276c2259c1279355012592133ccd178117465b6dc219f366f3d` — сверен в хосте и госте |
| SHA-256 first.tar | `cf9dffc22b482b9302b1893c5b4a21c7085b7a8333236cbb8cc5afe84cacf413` — сверен в хосте и госте |
| SHA-256 baseline.tar | `e46b77b4afcc35892c6dded88171294bde68190076ee38e714e17d2d71daae97` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно `tests/test_xray_outbound_layout.py` (одна строка: `(raw,), _, _ = parse_links_text(...)`); продуктивный `src/` не изменён относительно `158cd23b` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` — ELF из первого прогона, сверен в хосте и госте |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` — ELF из первого прогона, сверен в хосте и госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `c580fb9b-a861-4003-93a1-fecf67f1187d` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат; `candidate^` = родитель, `parent^` = `158cd23b`, `first^` = `a99bd090`; изменён ровно `tests/test_xray_outbound_layout.py`; `git diff 158cd23b a6c475c5 -- src` пуст; SHA-256 `candidate.tar`, `first.tar`, `baseline.tar` сверены на хосте и в госте (`sources.sha256` OK) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `FIRST` | **PASS (подтверждение дефекта первого прогона)** | `158cd23b` с собственным тестом: 1 failed, 0 passed за 3,42 с; `tests/test_xray_outbound_layout.py:111: NameError: name 'raw' is not defined` — прежний дефект фикстуры воспроизведён |
| `BASELINE` | **PASS (воспроизведение)** | `a99bd090` с исправленным тестом кандидата: 2 failed, 0 passed, код 1 за 4,37 с; оба отказа — по формату `settings`, без ошибок импорта/фикстур (подробности ниже) |
| `TARGET` | **PASS** | 17 passed, 0 failed, 0 errors, 0 skipped, 2 deselected за 3,44 с (JUnit: 17 tests, 0 failures) |
| `GENERATION` | **PASS** | 150 passed, 0 failed, 0 errors, 0 skipped за 197,46 с (3:17): `test_generator` 43, `test_engine` 34, `test_cli_commands` 73 |
| `PROBES` | **PASS** | 163 passed, 0 failed, 0 errors, 4 skipped за 43,69 с: `test_freepool` 29, `test_freepool_cancel` 10 (1 skipped), `test_freepool_backend` 44, `test_shadow` 6 (2 skipped), `test_ops` 78 (1 skipped) |
| `NATIVE_STABLE` | **PASS** | 1 passed за 4,20 с на официальном `stable-xray` (ELF `e87bce58…`, `Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)`) |
| `NATIVE_FLAT` | **PASS** | 1 passed за 4,30 с на собранном `flat-xray` (ELF `7c79a63c…`, `Xray 26.11.9 … 2c3bd12 (go1.27.5 linux/amd64)`) |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~6,4 с |

## FIRST и BASELINE: подтверждение дефекта и воспроизведение отказов

- `FIRST` (ревизия первого прогона `158cd23b`, её собственный тест): `test_assembly_uses_the_selected_binary_layout`
  падает на строке 111 с `NameError: name 'raw' is not defined`; код 1, 1 failed за 3,42 с — прежний
  результат воспроизведён.
- `BASELINE` (дореализационная ревизия `a99bd090` + исправленный тестовый файл кандидата): оба теста
  падают именно на формате `settings`:
  - `test_assembly_uses_the_selected_binary_layout` (`tests/test_xray_outbound_layout.py:133`):
    `assert "vnext" not in observed[1][1] and observed[1][1]["id"] == UUID` падает, потому что для
    современного бинарника `a99bd090` передаёт в валидатор вложенную форму:
    `{'vnext': [{'address': '203.0.113.10', 'port': 443, 'users': [{'encryption': 'none', 'id': '11111111-2222-4333-8444-555555555555'}]}]}`.
  - `test_temporary_xray_probes_use_flat_settings_when_required` (`tests/test_xray_outbound_layout.py:159`):
    `assert captured == [ENDPOINT | ACCOUNTS["socks"], ENDPOINT | ACCOUNTS["socks"]]` падает — временные
    пробы получают вложенные `{'servers': [{'address': '127.0.0.1', 'port': 1080, 'users': [{'user': 'fixture', 'pass': 'password'}]}]}`
    вместо плоских `{'address': '127.0.0.1', 'port': 1080, 'user': 'fixture', 'pass': 'password'}`.

## Формы settings в сценарии сборки (EVIDENCE)

Дополнительный прогон повторил сценарий сборки с подменённым `validate_config` и зафиксировал формы,
переданные в валидатор, и результаты реального `xray run -test`:

| Бинарник | Форма `settings` у `vless`-outbound | Признак |
| --- | --- | --- |
| `stable` (без маркера) | `{"vnext": [{"address": "203.0.113.10", "port": 443, "users": [{"encryption": "none", "id": "11111111-2222-4333-8444-555555555555"}]}]}` | вложенная; `nested=True`, ключи `['vnext']` |
| `modern` (с маркером) | `{"address": "203.0.113.10", "port": 443, "id": "11111111-2222-4333-8444-555555555555", "encryption": "none"}` | плоская; `nested=False`, ключи `['address', 'encryption', 'id', 'port']` |

Результаты `validate.validate_config` (`xray run -test`) для обоих ELF:

| Ядро + набор | `valid` | Итог `xray run -test` |
| --- | --- | --- |
| `stable-xray` + вложенный (6 протоколов) | `True` | `Configuration OK.` |
| `stable-xray` + плоский (6 протоколов) | `True` | `Configuration OK.` (текущий `v26.11.9` принимает и плоский формат, однако маркер отсутствует, поэтому генератор выбирает вложенный) |
| `flat-xray` + плоский (6 протоколов) | `True` | `Configuration OK.` |
| `flat-xray` + вложенный (6 протоколов) | **`False`** | `Failed to start: main: failed to load config files: … > infra/conf: failed to build outbound config with tag vless > infra/conf: failed to build outbound handler for protocol vless > common/errors: The feature VLESS outbound "settings.vnext" has been removed and migrated to flat "settings" ("address", "port", ... directly in "settings"). Please update your config(s) according to release note and documentation.` |

`NATIVE_STABLE` подтверждает `requires_flat_settings(stable-xray) == False` и приём вложенного
комплекта; `NATIVE_FLAT` — `requires_flat_settings(flat-xray) == True`, приём плоского комплекта и
ожидаемый явный отказ на вложенном наборе (`"removed"` в сообщении).

## Штатные пропуски и смежные группы

В `PROBES` четыре штатных пропуска: `test_freepool_cancel.py::test_cancelled_download_stops_real_loopback_socket[xray]` —
не задан `XGW_TEST_FREEPOOL_XRAY`; `test_shadow.py::test_shadow_xray_answers_a_scan_and_stops` — нужен
непривилегированный запуск с `XGW_XRAY_BIN`; `test_shadow.py::test_live_shadow_systemd_identity_and_packet_mark` —
нужна отдельная сеть и root; `test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` —
нужен root. В `FIRST`, `BASELINE`, `TARGET`, `GENERATION`, `NATIVE_*` пропусков нет. `GENERATION`
150/150 и `PROBES` 163 passed подтверждают отсутствие регрессий в генерации, CLI, движке, FreePool,
shadow и ops; единственное изменение кандидата — исправление фикстуры в тесте, продуктивный код
совпадает с первым прогоном (`git diff 158cd23b a6c475c5 -- src` пуст).

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе есть
Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в offscreen-режиме.
Входные `candidate.tar`, `first.tar`, `baseline.tar`, `sources.sha256`, `stable-xray`, `flat-xray` и
`cores.sha256` переданы на отдельном диске; после прогона их SHA-256 на диске совпали с закреплёнными,
`sources.sha256` и `cores.sha256` проверены повторно — входы и ядра не изменялись.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 17:58:44 UTC,
`reboot: Power down` примерно через 6,4 с (метки ядра 355,52 → 361,89 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 1,68 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не сработал; от запуска QEMU до
выключения — около 6 мин 12 с. Логи и JUnit всех групп сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи, JUnit, `EVIDENCE.log` и оба ядра сохранены локально.

## Вывод

Кандидат `a6c475c5` исправляет дефект фикстуры первого прогона (`(raw,), _, _ = parse_links_text(...)`),
не меняя продуктивный код: `FIRST` воспроизводит прежний `NameError`, `BASELINE` на `a99bd090` с
исправленным тестом даёт два ожидаемых отказа по формату `settings` (сборка и временные пробы
оставляют вложенную запись), а кандидат проходит `TARGET` 17/17, `GENERATION` 150/150, `PROBES`
163 passed + 4 штатных skipped, `NATIVE_STABLE` 1/1 и `NATIVE_FLAT` 1/1. На современном Xray
подтверждён приём вложенного и плоского наборов, а `flat-xray` отвергает вложенный набор с сообщением
`settings.vnext has been removed`; генератор для текущего `v26.11.9` по-прежнему передаёт вложенную
форму, а для бинарника с маркером — плоскую. Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
