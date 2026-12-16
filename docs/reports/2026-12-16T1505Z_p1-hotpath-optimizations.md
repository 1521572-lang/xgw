# ThinkCentre · P1 · Приёмка оптимизаций горячих путей XGW

Приёмка пакета ускорений `f19e1ba7` и исправления `27f6bb0c` в одной одноразовой Ubuntu 24.04 VM:
кандидат сохраняет кэши горячих путей и повторяет чтение инвентаря и флага паузы FreePool после
временной ошибки при неизменном файле. Итог — **`PASS`**: исходная оптимизация `f19e1ba7` воспроизводит два
ожидаемых отказа по утверждениям, кандидат даёт `TARGET` 8/8, полный штатный `UNIT_QT` — код 0
(5 060 passed, 0 failed, 73 skipped), планы SQLite подтверждают индексы `nodes_tag` и
`events_kind_id`, обе сборки архива побайтно совпали (`cbe7843e…93be6`), гость завершён штатно
(`SHUTDOWN=PASS`). Рабочий шлюз вне проверки: **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-hotpath-optimizations-2026-12-16-27f6bb0c` |
| SHA ТЗ (коммит публикации карточки) | `d238088b7b0bd8dc34e6d006dface2e4ccdea454` |
| Последний отчёт очереди | `6b34a237f01af38310101ae7c4c4a00034b6c95a` — предок ТЗ (`2026-12-16T0730Z_p2-gui-degraded-member-counts.md`) |
| Кандидат | `27f6bb0ce7d1619a5090cc3bef36e70284e8b511` |
| Родитель кандидата | `81050cf748a4ab0684b86f33f9ffbc8a70dde184` — совпал (`candidate^`) |
| Исходная оптимизация для воспроизведения | `f19e1ba764804265c5a3a0bd7e147bc5bbe278a0` — совпала (`parent^`, `baseline.tar`) |
| Предок бандла | `8ca9f9c30755e67552768018430ae0865b5766ef` — совпал (`baseline^`) |
| Ветка бандла | `refs/heads/codex/hotpath-optimizations-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `87f1c315465b07a574a4b6de1a300926e4d01a3035940ea29c13c619e96566bf` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `3a3dde72a36b09f7b66264bb5ade0a4415a060b543e56e1a3951f8fd358e931e` — сверен в хосте и госте |
| SHA-256 baseline.tar | `6a1c31adaec7e0620699b04c52664617b0a10f6df98e335e72316f8a974631cc` — сверен в хосте и госте |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Изменённые файлы кандидата | ровно `src/xgw/engine.py`, `src/xgw/freepool/store.py`, `tests/test_hotpath_optimizations.py` |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, coverage 7.10.7, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; сборка: gcc 13.3.0, GNU Make 4.3, pkg-config 1.8.1, OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `af75c089-b520-49ff-81c5-537fb14474da` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `prereq` существует, отчёт-предок входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат; `candidate^` = родитель, `parent^` = `f19e1ba7`, `baseline^` = `8ca9f9c3`; изменены ровно три файла; SHA-256 `candidate.tar` и `baseline.tar` сверены на хосте и в госте (`sources.sha256` OK) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии до и после измеримого прогона — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `BASELINE` | **PASS (воспроизведение)** | `f19e1ba7` с тестовым файлом кандидата: 2 failed, 0 passed за 2,12 с, код 1; оба отказа — по утверждениям, без ошибок импорта/фикстур (подробности ниже) |
| `TARGET` | **PASS** | 8 passed, 0 failed, 0 errors, 0 skipped за 4,11 с — все контракты `tests/test_hotpath_optimizations.py`, включая два новых сценария повторного чтения |
| `UNIT_QT` | **PASS** | штатный `tests/run_unit_ci.sh`: код 0; 5 060 passed, 0 failed, 0 errors, 73 skipped; все шесть Qt-групп и `unit`; merged JUnit и `coverage.xml` созданы; строки 88,60 % (44 141/49 818), ветви 82,92 % (14 129/17 040) |
| `SQLITE` | **PASS** | новая база: `SEARCH` через `nodes_tag` и `events_kind_id`; прежняя v1 до записи: `SCAN` без индексов, read-only не изменил байты файла; после первой записи индексы созданы, планы `SEARCH`, данные `kept=yes` и порядок событий сохранены; `journal_mode=delete`; `SQLITE=PASS` |
| `PACK` | **PASS** | две сборки `build_release.py` из распакованного кандидата: архивы по 2 188 960 байт, побайтно совпали, SHA-256 `cbe7843e61e2c5dd7d22054bf81a1bd6d02a5b044aa85bd4819e139e42193be6`; оба `.sha256` сверены; три файла поставки совпали с кандидатом; `PACK=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,5 с |

## Воспроизведение отказов исходной оптимизации и исправление кандидата

Тестовый файл кандидата (`tests/test_hotpath_optimizations.py`, SHA-256 `95557b3c…3e29`) установлен в
дерево `f19e1ba7`. На исходной оптимизации оба новых сценария падают по утверждениям; файл при этом не изменяется:

| Сценарий | Исходная оптимизация `f19e1ba7` | Кандидат `27f6bb0c` |
| --- | --- | --- |
| `test_inventory_cache_retries_after_read_error_without_file_change` | **отказ**: после первой временной ошибки чтения `_read_inventory_cached` кэширует `None`, и вторая попытка при неизменном файле возвращает `None` вместо строки инвентаря: `assert None == [{'fingerprint': 'fp-current', 'name': 'NL'}]` | **PASS**: `load_inventory` возвращает `[]` при ошибке, затем `_singbox_inventory` и `load_inventory` читают файл заново и отдают строку; ровно два чтения одного пути; успешный результат далее переиспользуется из кэша по `(st_ino, st_mtime_ns, st_size)` |
| `test_freepool_pause_cache_retries_after_read_error_without_file_change` | **отказ**: `_read` при ошибке возвращает `{}`, `background_paused()` кэширует `False` по неизменившемуся `stat`, и `_ExplorationCancel.is_set()` остаётся `False`: `assert False` | **PASS**: при ошибке чтения `paused` не является `bool` и не кэшируется; `_ExplorationCancel` повторяет проверку, вторая попытка читает `background.json`, возвращает `True` и кэширует логическое значение; ровно два чтения пути |

Кандидат вынес чтение строк инвентаря в `_read_inventory_rows`: ошибка чтения/формата поднимает
`ValueError`, поэтому `lru_cache` не сохраняет неуспешный результат; `_inventory_rows` преобразует
`ValueError` в `None`, а успешное чтение кэшируется по штампу файла. В `PoolStore.background_paused`
кэш `(stamp, paused)` обновляется только для настоящего `bool`; отсутствие файла или ошибка чтения
больше не фиксируют `False` до следующей записи. Остальные контракты `f19e1ba7` (TLS-кэш, индексы
SQLite, кэш множителей, независимые копии инвентаря и плоский `settings` Xray) сохранены: `TARGET`
проходит 8/8.

## Полный Unit and Qt

Штатный `tests/run_unit_ci.sh` выполнен в измеримом госте без сети, с `TEST_PY` из
`/home/ubuntu/xgw-venv`; JUnit и `coverage.xml` сохранены. Итог — `UNIT_QT RC=0`, `GUI_PASS`
подтверждает все шесть Qt-групп, объединённый `junit.xml` и покрытие созданы.

| Группа | Passed | Failed | Skipped | Время |
| --- | --- | --- | --- | --- |
| `test_gui_poll` | 12 | 0 | 0 | 4,44 с |
| `test_gui_qt` | 52 | 0 | 0 | 70,04 с |
| `test_vpn_ui_map_visibility` | 1 | 0 | 0 | 3,06 с |
| `test_vpn_ui_sidebar` | 18 | 0 | 0 | 6,06 с |
| `test_vpn_ui_window` | 9 | 0 | 0 | 10,30 с |
| `test_vpn_ui_dashboard` | 64 | 0 | 0 | 49,78 с |
| `unit` | 4 904 | 0 | 73 | 5 657,48 с (1:34:17) |
| **Всего** | **5 060** | **0** | **73** | **5 799,9 с** |

В `unit` 4 977 случаев (4 904 passed, 73 skipped, 2 warnings); в объединённом JUnit — 5 133 случая,
0 failed, 0 errors. Пропуски — штатные условия без root/отдельной сети/`XGW_XRAY_BIN`/`XGW_SINGBOX_BIN`
(`test_ops`, `test_shadow`, `test_singbox_live`, `test_xray_restart_sections` и др.). Покрытие:
строки **88,60 %** (44 141/49 818), ветви **82,92 %** (14 129/17 040).

## Планы SQLite и сохранность данных

Проверка выполнена на синтетических базах `fresh.db` и `legacy-v1.db`; `PRAGMA quick_check=ok`,
`user_version=SCHEMA_VERSION=1`, `journal_mode=delete` во всех режимах.

| База / режим | `nodes_tag` | `events_kind_id` | Результат |
| --- | --- | --- | --- |
| `fresh` | `SEARCH nodes USING INDEX nodes_tag (tag=?)` | `SEARCH events USING INDEX events_kind_id (kind=?)` | **PASS**: оба индекса используются |
| `legacy-read-only` (индексы удалены) | `SCAN nodes` | `SCAN events` | **PASS**: индексов нет, read-only не пишет в файл — байты до и после совпали |
| `legacy-after-write` (первая штатная запись) | `SEARCH nodes USING INDEX nodes_tag (tag=?)` | `SEARCH events USING INDEX events_kind_id (kind=?)` | **PASS**: недостающие индексы созданы; `kept=yes` сохранён; `recent_events(2)` = `["after", "before"]` |

## Сборка и воспроизводимость архива

Обе сборки выполнены из распакованного кандидата `27f6bb0c` в измеримом госте одной цепочкой
инструментов (`gcc 13.3.0`, `GNU Make 4.3`, `pkg-config 1.8.1`, `liblua5.4-dev 5.4.6`, OpenSSL
3.0.13, iproute2 6.1.0). Встроенный `nfqws2` — версия `1.0.8`, коммит
`93fbe9af8110107f44b70dba1ee956a0902f65b6`, строка компилятора
`cc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0`.

| Сборка | Архив | Байт | SHA-256 | `.sha256` |
| --- | --- | --- | --- | --- |
| `dist-a` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 188 960 | `cbe7843e61e2c5dd7d22054bf81a1bd6d02a5b044aa85bd4819e139e42193be6` | OK |
| `dist-b` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 188 960 | `cbe7843e61e2c5dd7d22054bf81a1bd6d02a5b044aa85bd4819e139e42193be6` | OK |

`cmp` подтвердил побайтовое равенство архивов. Распакованный `dist-a` сверен с деревом кандидата:
`src/xgw/engine.py`, `src/xgw/freepool/store.py` и `src/xgw/store.py` совпали; `PACK=PASS`.
Обе сборки и их контрольные суммы сохранены локально.

## Условия, завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Входные `candidate.tar`, `baseline.tar` и `sources.sha256` переданы на
отдельном диске; после прогона их SHA-256 на диске совпали с закреплёнными, `sources.sha256`
проверен повторно — входы не изменялись. Для зависимостей до измеримого прогона выполнен отдельный
онлайн-сеанс на той же одноразовой копии: `APT_RC=0` (сборочные зависимости, X11/Qt-библиотеки,
`trayer`, `xdotool`), в venv из локального wheel установлен `coverage 7.10.7` (`PIP_RC=0`), после чего
гость перезапущен без адаптера.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 14:59:31 UTC,
`reboot: Power down` примерно через 7,5 с (метки ядра 5990,56 → 5998,04 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 7,35 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале измеримого прогона нет (одна безвредная строка `tee: /dev/ttyS0: Input/output error` при
старте на вывод не повлияла — журнал полон). Ограничение 120 с не сработало; от запуска QEMU до
выключения — около 1 ч 40 мин (UNIT_QT — 1:34:17).

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменные диски и временные
каталоги удалены; журналы, JUnit, `coverage.xml`, планы SQLite и оба архива сохранены локально.

## Вывод

Кандидат `27f6bb0c` сохраняет оптимизации `f19e1ba7` и устраняет залипание неуспешного чтения в
кэшах инвентаря и паузы FreePool: при неизменном файле после временной ошибки обе подсистемы
повторяют чтение и затем переиспользуют успешный результат. Исходная оптимизация `f19e1ba7` воспроизводит два
ожидаемых отказа по утверждениям; кандидат проходит `TARGET` 8/8, полный `UNIT_QT` (5 060 passed,
73 skipped, 0 failed; покрытие 88,60 % строк / 82,92 % ветвей), проверку планов SQLite на новой и
прежней базе v1 и две побайтно совпадающие сборки архива `cbe7843e…93be6`. Гость завершён штатно
(`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
