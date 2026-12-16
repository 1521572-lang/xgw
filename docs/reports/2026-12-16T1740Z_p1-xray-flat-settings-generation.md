# ThinkCentre · P1 · Выбор формата исходящих настроек Xray

Проверка генерации XGW и временных проб в одной Ubuntu 24.04 VM: для текущего `v26.11.9`
сохраняется вложенный `settings`; для ядра с диагностикой удаления `settings.servers` генератор
выбирает плоские настройки VLESS, VMess, Trojan, Shadowsocks, SOCKS и HTTP; критерий выбирается по
бинарнику; многосерверные, неоднозначные и непредставимые записи получают явный отказ без вывода
секретов. Итог — **`FAIL`**: ядра подготовлены и проверены (`GENERATION` 150/150, `PROBES` 163 passed +
4 штатных skipped, `NATIVE_STABLE` 1/1, `NATIVE_FLAT` 1/1, `SHUTDOWN=PASS`), но фаза **`TARGET`**
завершилась **16 passed, 1 failed** вместо ожидаемых 17/17, а в `BASELINE` первый из двух отказов
произошёл не по ожидаемой причине. Ближайшее диагностическое сообщение:
`tests/test_xray_outbound_layout.py:111: NameError: name 'raw' is not defined` — в тестовом файле
кандидата строка 110 присваивает `raws`, а строка 111 использует `raw`. Для рабочего шлюза —
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-flat-settings-generation-2026-12-16-158cd23b` |
| SHA ТЗ (коммит публикации карточки) | `4c7c1e3d458c09699d585027eaffeb6cc2acfca3` |
| Предыдущий отчёт очереди | `c46859121904360e672f90da5f72bdbfc7fb0bb7` — предок ТЗ (`2026-12-16T1655Z_p1-xray-flat-singbox-bridges.md`) |
| Кандидат | `158cd23b4187f40c1f027ddd02c7f341ceb4d930` |
| Родитель и предок бандла | `a99bd09078e4c66698c37f7b93e7a1fb6529fe2c` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-flat-settings-generation-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `d47a65464f3db44dbd2e3dafc362b23d3570bf7eaa696dbee2eb5d196fbbc21b` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `cf9dffc22b482b9302b1893c5b4a21c7085b7a8333236cbb8cc5afe84cacf413` — сверен в хосте и госте |
| SHA-256 parent.tar | `e46b77b4afcc35892c6dded88171294bde68190076ee38e714e17d2d71daae97` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 8: `src/xgw/cli.py`, `src/xgw/engine.py`, `src/xgw/freepool/probe.py`, `src/xgw/generator/builder.py`, `src/xgw/parsers/convert.py`, `src/xgw/watch/shadow.py`, `src/xgw/xraycore/binary.py`, `tests/test_xray_outbound_layout.py` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4, Go 1.27.5; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `9e53e1af-6550-4317-953a-b4ffb2d1f804` |

## Подготовка настоящих ядер

Оба ядра собраны/подготовлены на хосте и переданы в гостя на отдельном диске вместе с `cores.sha256`;
в госте `sha256sum --strict -c cores.sha256` прошёл (`CORES_SHA_RC=0`), после прогона контрольные суммы
ядер и входных tar на диске повторно совпали.

| Ядро | Источник и сборка | Версия и SHA-256 ELF |
| --- | --- | --- |
| `stable-xray` | официальный `xray-linux-64.zip` релиза `v26.11.9`; SHA-256 ZIP `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` сверен до распаковки; ELF извлечён `unzip -p` | `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)`; ELF 35 434 620 байт, SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| `flat-xray` | `XTLS/Xray-core` @ `2c3bd12990b3877c81e179b8402ced25347fd4b5`: чистый checkout, `CGO_ENABLED=0 GOOS=linux GOARCH=amd64 GOTOOLCHAIN=local go build -mod=readonly -trimpath -buildvcs=true ./main`; `go mod verify` — `all modules verified`; `git diff --exit-code` чист; `go version -m` содержит `vcs.revision=2c3bd12990b3877c81e179b8402ced25347fd4b5`, `vcs.modified=false`, `go1.27.5` | `Xray 26.11.9 (Xray, Penetrates Everything.) 2c3bd12 (go1.27.5 linux/amd64)`; ELF 47 665 517 байт, SHA-256 `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` |

Оба ядра доступны, фаз `BLOCKED` нет. Go 1.27.5 скачан с `go.dev` с проверкой SHA-256
(`174b28eaedab04ef98bf14ee72d24122d14f66fcde618c76028b61d9f88fff91`); `flat-build.txt` и
`go-mod-verify.txt` сохранены в `assets/`.

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно 8 перечисленных файлов; SHA-256 `candidate.tar` и `parent.tar` сверены на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `BASELINE` | **FAIL (воспроизведение неполное)** | родитель `a99bd090` с тестовым файлом кандидата: 2 failed, 0 passed, код 1 за 2,22 с. Второй отказ ожидаемый — временные пробы оставляют вложенный `settings` (`[{'servers': …}] != [{'address': …}]`). Но первый отказ — `NameError: name 'raw' is not defined` (`tests/test_xray_outbound_layout.py:111`), поэтому «сборка оставляет вложенную запись» этим тестом не проверена |
| `TARGET` | **FAIL** | 16 passed, **1 failed**, 2 deselected за 5,00 с (JUnit: 17 tests, 1 failure): `test_assembly_uses_the_selected_binary_layout` падает с `NameError: name 'raw' is not defined`; остальные 16 случаев проходят |
| `GENERATION` | **PASS** | 150 passed, 0 failed, 0 errors, 0 skipped за 177,96 с (2:57): `test_generator` 43, `test_engine` 34, `test_cli_commands` 73 |
| `PROBES` | **PASS** | 163 passed, 0 failed, 0 errors, 4 skipped за 52,87 с: `test_freepool` 29, `test_freepool_cancel` 10 (1 skipped), `test_freepool_backend` 44, `test_shadow` 6 (2 skipped), `test_ops` 78 (1 skipped) |
| `NATIVE_STABLE` | **PASS** | 1 passed за 3,41 с на официальном `stable-xray`: `requires_flat_settings` = `False`; вложенный комплект всех шести протоколов принят `xray run -test` |
| `NATIVE_FLAT` | **PASS** | 1 passed за 3,14 с на собранном `flat-xray`: `requires_flat_settings` = `True`; плоский комплект всех шести протоколов принят, а вложенный отвергнут с сообщением, содержащим `removed` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,0 с |

## Провал TARGET и BASELINE: дефект тестового файла

В `tests/test_xray_outbound_layout.py` кандидата (строки 109–112):

```python
def test_assembly_uses_the_selected_binary_layout(tmp_path, monkeypatch):
    cfg = Config()
    paths = Paths(root=tmp_path)
    paths.ensure()
    raws, _, _ = parse_links_text(f"vless://{UUID}@203.0.113.10:443#Server", "fixture")
    inventory = engine.Inventory([raw_to_node(raw, "fixture")])
```

Строка 110 сохраняет результат в `raws`, а строка 111 использует неопределённое имя `raw`; функция
падает с `NameError` до проверки формата `settings`. От этого дефекта страдают обе фазы:

- `TARGET`: из 17 выбранных случаев (`-k 'not real_xray_outbound_layout'`) 16 проходят, один —
  `test_assembly_uses_the_selected_binary_layout` — падает с `NameError`; ожидаемые 17/17 не
  достигнуты, `TARGET RC=1`.
- `BASELINE`: из двух названных тестов первый падает с тем же `NameError`, поэтому отказ не
  подтверждает ожидаемое поведение родителя (вложенный `settings` при сборке); второй тест
  `test_temporary_xray_probes_use_flat_settings_when_required` падает по существу — захваченные
  настройки проб остаются вложенными (`{'servers': [...]}`) вместо плоских.

Ближайшее диагностическое сообщение: `tests/test_xray_outbound_layout.py:111: NameError: name 'raw' is
not defined`; вероятное исправление — `raw_to_node(raws[0], "fixture")` (и повторный прогон с
перезакреплением). В закреплённом кандидате тест не исправлен, поэтому приёмка — **`FAIL`** по фазам
`TARGET` и `BASELINE`; пинить «зелёный» результат на этом коммите нельзя.

## Реализация кандидата (подтверждена остальными фазами)

- `xraycore.binary.requires_flat_settings(path)` ищет в ELF точную строку
  `SOCKS outbound "settings.servers"` (признак удаления вложенного формата), кэширует результат по
  `(st_dev, st_ino, st_ctime_ns, st_mtime_ns, st_size)`; отсутствующий/нечитаемый файл даёт `False`.
  В тестах подтверждено переключение при замене файла по тому же пути и отсутствие зависимости от
  строки версии.
- `parsers.convert.xray_flat_outbound` переносит единственный сервер и его учётную запись во плоский
  `settings` для VLESS, VMess, Trojan, Shadowsocks, SOCKS и HTTP, сохраняя транспорт. Отказы
  `Unsupported` без секретов: несколько серверов, смешение форматов, конфликт полей, неизвестные поля,
  пустой логин для SOCKS/HTTP при наличии пароля, ненулевой `alterId` у VMess, непустой `flow` у
  Trojan. Уже плоские и посторонние outbound сохраняются без изменений, исходный словарь не мутируется.
- `engine.assemble` определяет `flat_settings` по `xray_bin` и передаёт в `builder.build`; при
  `Unsupported` сборка получает `BuildError`. `cli._cmd_generate` теперь всегда находит бинарник для
  выбора формата (даже при `--no-validate`).
- `watch.shadow.probe` и `freepool.probe.check_xray` конвертируют outbound при необходимости; в
  FreePool `Unsupported` даёт `Outcome("UNTESTED", stage="core_config")` без утечки секретов, в shadow —
  `ShadowError`.
- `NATIVE_STABLE`/`NATIVE_FLAT` подтверждают выбор по реальным ELF: официальный `v26.11.9` не содержит
  маркера и принимает вложенный формат; собранный `2c3bd12` содержит маркер, принимает плоский формат
  и отвергает вложенный с `removed`. `GENERATION` 150/150 и `PROBES` 163 passed подтверждают
  отсутствие регрессий в генерации, CLI, движке, FreePool, shadow и ops.

Причины штатных пропусков в `PROBES` (4): `test_freepool_cancel.py::test_cancelled_download_stops_real_loopback_socket[xray]` —
не задан `XGW_TEST_FREEPOOL_XRAY`; `test_shadow.py::test_shadow_xray_answers_a_scan_and_stops` — нужен
непривилегированный запуск с `XGW_XRAY_BIN`; `test_shadow.py::test_live_shadow_systemd_identity_and_packet_mark` —
нужна отдельная сеть и root; `test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` —
нужен root. В `TARGET`/`GENERATION`/`NATIVE_*` пропусков нет.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе есть
Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в offscreen-режиме.
Входные `candidate.tar`, `parent.tar`, `sources.sha256`, `stable-xray`, `flat-xray` и `cores.sha256`
переданы на отдельном диске; после прогона их SHA-256 на диске совпали с закреплёнными, `sources.sha256`
и `cores.sha256` проверены повторно — входы и ядра не изменялись.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 17:34:48 UTC,
`reboot: Power down` примерно через 7,0 с (метки ядра 354,30 → 361,25 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 1,46 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не сработал; от запуска QEMU до
выключения — около 6 мин 10 с. Логи и JUnit всех групп сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи, JUnit и оба ядра сохранены локально.

## Вывод

Кандидат `158cd23b` реализует выбор формата исходящих настроек Xray по бинарнику и плоские настройки для
шести протоколов; реальные ядра `NATIVE_STABLE` и `NATIVE_FLAT`, генерация (`GENERATION` 150/150),
пробы и смежные группы (`PROBES` 163 passed, 4 штатных skipped) и завершение гостя (`SHUTDOWN=PASS`)
проходят. Однако закреплённый кандидат **не проходит приёмку**: в `tests/test_xray_outbound_layout.py`
опечатка (`raws` против `raw`), из-за которой `TARGET` даёт 16/17 с `NameError: name 'raw' is not
defined` (`tests/test_xray_outbound_layout.py:111`), а в `BASELINE` первый из двух отказов происходит
по той же причине и не подтверждает поведение сборки на родителе. Итог — **`FAIL`** по фазам `TARGET`
и `BASELINE`; после исправления теста (`raws[0]`) и повторного прогона кандидат может быть принят.
Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
