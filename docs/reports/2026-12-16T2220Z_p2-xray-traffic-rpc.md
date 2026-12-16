# ThinkCentre · P2 · Опциональное чтение свежих счётчиков Xray через gRPC

Проверка `watchdog.traffic_metrics_grpc` в Ubuntu 24.04 VM: по умолчанию используется HTTP и
сторонние пакеты не нужны; при явном включении XGW читает свежий счётчик отдельного выхода через
`QueryStats(reset=false)` по штатному Unix-сокету Xray, повторно использует один канал, закрывает
его при смене сокета/настроек и при недоступности gRPC возвращается к совместимым HTTP-метрикам
(включая loopback-порт прежнего конфига); `observatory` и счётчики регулярного шага остаются на
HTTP. Итог — **`PASS`**: `GRPC_PREP` RC=0, `WIRE=PASS`, `TARGET` 11 passed / 0 skipped (10 целевых
проверок + 1 существующая, также попавшая под фильтр `fresh_traffic`), `NATIVE` 1/1,
`REGRESSION` 511 passed + 1 штатный skipped; гость завершён штатно (`SHUTDOWN=PASS`);
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-xray-traffic-rpc-2026-12-17-90656983` |
| SHA ТЗ (коммит публикации карточки) | `9b9958a15e2cde679530c8bc6d1dd947e9c5c237` |
| Предыдущий отчёт очереди | `0e6abbcf4e938a5673bbc46d6dcea8725a5d3dba` — предок ТЗ (`2026-12-16T2140Z_p2-xray-metrics-grpc-profile.md`) |
| Кандидат | `9065698366b71f9914a1b41a8b520f2571f081cf` |
| Родитель и предок бандла | `2a556347b224872a267b881536817c2d904186c6` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-traffic-rpc-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `9b7891dee0200d0cf2539061c0e918f35670f9b63a23de18dec244fd777c6bb5` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e8484d1eeb1b7eff6d64e675b4d96b6463000b4d2ec6dfea82d9ece7c73656bf` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 9: `config.example.toml`, `packaging/release-files.txt`, `pyproject.toml`, `src/xgw/cli.py`, `src/xgw/config.py`, `src/xgw/daemon.py`, `src/xgw/xraycore/traffic_rpc.py`, `tests/test_daemon.py`, `tests/test_xray_traffic_rpc.py` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` — сверен в хосте и госте; `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)` |
| SHA-256 `command.proto` | `aadeb6b30e2bd13782896fa7addba101f522ea99438f9511aa4d8f1d62dcf58a` (2 083 Б, Xray v26.11.9) |
| Пакеты (SHA-256 колёс) | `grpcio-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` `9c0c24336610a4a02607336b73ddd12d8751cbff6fb1d6e3ba937ef30a3bffb5` (7 389 901 Б); `grpcio_tools-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` `c126390f7a5fce825870eccecb34aa8ab8c09f20d7263e24da43e4ceafc3b66d` (2 813 475 Б); `protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl` `b711b8fea9ed92527a2239b1fc22b6f70a05ef1d58ff602d4698e35f10b271c7` (360 692 Б); `typing_extensions-4.16.0-py3-none-any.whl` `481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8` (45 571 Б) |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, pip 24.0, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `39d0721a-2e3c-4ebe-96bb-9a3db984d50f` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно девять файлов; SHA-256 `candidate.tar`, `xray.sha256` и `inputs.sha256` сверены в хосте и госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `GRPC_PREP` | **PASS** | `pip 24.0` установил четыре колеса офлайн в частный `deps` (`--no-index --no-deps`); `protoc` из `command.proto` создал `command_pb2.py` (6 409 Б; `--python_out` без gRPC-заглушек, как требует проверка); `GRPC_PREP RC=0` |
| `WIRE` | **PASS** | `WIRE=PASS`: сериализация запроса `_message_types()` побайтно совпала с `command_pb2.QueryStatsRequest(pattern=…, reset=False)`; ответ из официального `QueryStatsResponse` (`uplink=0`, `downlink=2**40`) разобран динамическим сообщением; пустой ответ даёт пустой список `stat`; RC=0 |
| `TARGET` | **PASS** | 11 passed, 0 failed, 0 errors, 0 skipped, 233 deselected за 9,74 с: 7 проверок `test_xray_traffic_rpc` (без `NATIVE`) + 4 проверки `test_daemon` с `fresh_traffic` (3 новых + существующая `test_missing_metrics_do_not_supply_a_fresh_traffic_sample`); 10 целевых проверок + 1 существующая, также попавшая под `-k fresh_traffic`. JUnit: 11 tests, 0 failures |
| `NATIVE` | **PASS** | 1 passed, 0 skipped за 2,99 с: `test_real_grpc_preserves_counters_and_reopens_after_restart` на настоящем Xray 26.11.9 |
| `REGRESSION` | **PASS** | 511 passed, 0 failed, 0 errors, 1 skipped за 583,96 с (9:43), код 0: `test_metrics` 28, `test_daemon` 236, `test_freepool_traffic` 77, `test_config` 68, `test_ops` 78, `test_build_release` 25 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~6,6 с |

Незавершённых фаз нет; первая ошибка отсутствует. `FINAL_INPUT_SHA_RC=0` и
`FINAL_GRPC_INPUTS_SHA_RC=0` — входы после прогона не изменились.

## TARGET: что подтверждено

`TARGET` выполнялся в базовом окружении без `deps` (`PYTHONPATH=.:src:tests`), то есть XGW и
`xgw.xraycore.traffic_rpc` импортируются без `grpc`/`protobuf`; gRPC-клиент создаётся лениво.

| Проверка | Подтверждение |
| --- | --- |
| `test_grpc_requires_an_explicit_toml_setting` | без `traffic_metrics_grpc` в `[watchdog]` значение `False`; при `traffic_metrics_grpc = true` — `True` |
| `test_reuses_channel_but_not_across_socket_replacement` | два чтения одного тега используют один созданный `_StatsClient` (factory вызван один раз, `read` дважды), HTTP не вызывается; после замены Unix-сокета (`os.replace` нового сокета на место `xray_api_socket`) старый клиент закрыт, создан новый, чтение вернуло новый счётчик (downlink 90); `reader.close()` закрывает и новый клиент |
| `test_failure_falls_back_and_recovers_after_cooldown[OSError|ImportError|ValueError]` | при ошибке чтения/импорта/некорректном ответе два чтения возвращают HTTP-счётчики (`uplink=20, downlink=50`), фабрика вызвана один раз; после паузы 5 с (`_RETRY_SECONDS=5.0`) следующее чтение снова пробует gRPC, фабрика вызвана второй раз, возвращён gRPC-счётчик; при OSError/ValueError сломанный клиент закрыт |
| `test_never_connects_to_legacy_or_unconfirmed_api` | при конфиге с `api.listen="127.0.0.1:10085"` и `metrics.listen="127.0.0.1:10086"` gRPC-клиент не создаётся, чтение идёт через HTTP на loopback-порт 10086; при наличии `api_dirty` — `RuntimeError` «применение конфигурации Xray не подтверждено», gRPC не создаётся и HTTP-запрос не повторяется |
| `test_discards_counter_sample_during_apply` | если `api_dirty` появляется во время gRPC-чтения, отсчёт отбрасывается (`RuntimeError`), клиент закрывается |
| `test_daemon_closes_fresh_traffic_channel_on_exit[False|True]` | `daemon.run()` закрывает канал `fresh_traffic` один раз как при остановке (`stop` установлен), так и при перечитывании/смене настроек (`changed`) |
| `test_fresh_traffic_reader_does_not_replace_observatory` | `_downlink_now` и `_traffic_now` берут свежие счётчики у `FreshTraffic` (downlink 9, uplink+downlink 11), а `_read_observatory` по-прежнему вызывает HTTP `metrics.fetch_applied` и получает `observatory`-данные; gRPC-читатель вызывается 2 раза, HTTP — 1 раз |
| `test_missing_metrics_do_not_supply_a_fresh_traffic_sample` | существующая проверка (совпала по `fresh_traffic` в имени) — отсутствие метрик не даёт свежего отсчёта; прошла |

Итог `TARGET`: **11 passed, 0 skipped** (10 целевых + 1 существующая; карточка ожидала 10 —
фактический фильтр `-k 'test_xray_traffic_rpc and not test_real_grpc or fresh_traffic'` дополнительно
захватывает существующую `test_missing_metrics_do_not_supply_a_fresh_traffic_sample`), пропусков и
падений нет.

## NATIVE: настоящий Xray 26.11.9

`NATIVE` (1/1, 2,99 с) с `XGW_TRAFFIC_RPC_XRAY=/var/tmp/.../xray` и `PYTHONPATH=deps:.:src:tests`:
на loopback-фикстуре с двумя последовательными запусками отдельного Xray (остановка и новый запуск
процесса) для тега `proxy-001` подтверждено:

- `metrics.outbound_stats(FreshTraffic.read("proxy-001"))` совпадает с HTTP-счётчиками
  (`uplink`/`downlink`), то есть оба счётчика одинаковы с HTTP;
- повторное чтение возвращает те же счётчики — сброса нет (`reset=False`), канал не пересоздаётся;
- чтение отсутствующего тега `proxy-missing` возвращает пустой набор `{"proxy-missing": {}}`;
- после остановки и нового запуска отдельного Xray `reader._client` заменён на новый (не тот же
  объект), канал переоткрыт по новому сокету, счётчики снова совпадают с HTTP.

## REGRESSION и контракты сборки

`REGRESSION`: 511 passed, 1 skipped, 583,96 с, код 0. Единственный пропуск —
`tests/test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over` («нужен root»);
остальные причины пропусков отсутствуют. По модулям: `test_metrics` 28, `test_daemon` 236,
`test_freepool_traffic` 77, `test_config` 68, `test_ops` 78, `test_build_release` 25.

Контракты сборки (`test_build_release.py`, 25 проверок) прошли: новый модуль
`src/xgw/xraycore/traffic_rpc.py` объявлен в `packaging/release-files.txt` и входит в исходную
поставку (`test_release_archive_contains_only_declared_sources`,
`test_new_python_source_must_be_declared_in_release` и др.); `pyproject.toml` добавляет
необязательную группу `xray-grpc = ["grpcio>=1.86.1,<2", "protobuf>=7.37,<8"]`, базовые
зависимости остались пустыми. Импорт XGW без сторонних пакетов подтверждён выполнением
`TARGET`/`REGRESSION` в базовом окружении без `deps` и проверкой fallback при `ImportError`.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. `candidate.tar`, `sources.sha256`, `xray.sha256`, `stable-xray` и
`grpc-input/` (4 колеса, `command.proto`, `inputs.sha256`) переданы на отдельном диске; после прогона
их SHA-256 совпали с закреплёнными, `sources.sha256`, `xray.sha256` и `inputs.sha256` проверены
повторно — входы не изменялись. Сеть в госте не использовалась: pip работал с `--no-index`,
gRPC-проверки — только Unix-сокет и loopback.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 22:13:49 UTC,
`reboot: Power down` примерно через 6,6 с (метки ядра 669,29 → 675,84 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 2,15 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не сработал; от запуска QEMU до
выключения — около 11 мин 22 с. Логи и JUnit (`TARGET.xml`, `NATIVE.xml`, `REGRESSION.xml`,
`GRPC_PREP.log`, `WIRE.log`) сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**; включение опции и смена пакетов на рабочем шлюзе не
выполнялись. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги удалены; логи и JUnit
сохранены локально.

## Вывод

Кандидат `90656983` добавляет опциональное чтение свежих счётчиков Xray через gRPC: по умолчанию
(`traffic_metrics_grpc=false`) XGW работает по HTTP без новых пакетов; при явном включении создаётся
один канал на подтверждённый Unix-сокет, повторные запросы его переиспользуют, при смене сокета или
конфига канал закрывается и переоткрывается, при ошибке/отсутствии grpc/protobuf включается
HTTP-fallback (в том числе на loopback-порт прежнего конфига) с паузой 5 с, при неподтверждённом
применении (`api_dirty`) чтение отказывает и канал закрывается, а при выходе/перечитывании настроек
канал закрывается. `WIRE` подтвердил побайтную совместимость с официальным `command.proto`,
`NATIVE` — совпадение счётчиков с HTTP, отсутствие сброса, пустой ответ для отсутствующего тега и
замену канала после перезапуска Xray; `TARGET` 11 passed (10 целевых + 1 существующая), `NATIVE`
1/1, `REGRESSION` 511 passed + 1 штатный skipped; гость завершён штатно (`SHUTDOWN=PASS`); рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
