# ThinkCentre · P2 · Резервная копия SQLite из DELETE и WAL

Проверка `docs/helpers/state_db_live_audit.py`: переносимый файл SQLite из источника в `DELETE` или
`WAL`, включающий подтверждённые записи, открывающийся read-only в отдельном каталоге и проходящий
`quick_check` без `-wal`/`-shm`; исходник открывается read-only, переключение в `DELETE` — только на
частной копии; проверены два размера страницы и отказ без частичного вывода при ограничении размера
или времени. Итог — **`PASS`**: `SNAPSHOT` RC=0 (`SOURCE_JOURNAL_MODE=delete`),
`SNAPSHOT_SCHEMA` RC=0 (`SCHEMA=PASS VERSION=1 TABLES=6 QUICK_CHECK=OK SCAN_PURPOSE=OK`),
`TARGET` 4/4, `REGRESSION` 291/291; гость завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-sqlite-portable-backup-2026-12-17-010f211b` |
| SHA ТЗ (коммит публикации карточки) | `c7c3c8c4f1d04973d7703cfccb47b490f00df599` |
| Предыдущий отчёт очереди | `c9436062836878533f8aa54485cdd7dac396d322` — предок ТЗ (`2026-12-16T2335Z_p2-panel-state-meta.md`) |
| Кандидат | `010f211b9be7171c98e0504a16aab5c76dfe450b` |
| Родитель и предок бандла | `e545c3ac0d1e90fe7fe188c6958eba4c3e682073` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-sqlite-portable-backup-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `211ba2e617a29884d50699a3e1c7e3af551248e03ce558f5158435f170427611` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `18a1aa9db35305f7b6715467295126d3006e93a50b18a6faea6a9ca8015463db` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/state_db_live_audit.py`, `tests/test_state_db_live_audit.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, SQLite 3.45.1; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1; `libsqlite3-0 3.45.1-1ubuntu2.12`; CLI-пакет `sqlite3` в госте не установлен; PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `c060a9dc-5400-40c9-a7d0-bb1e4a74b179` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `SNAPSHOT` | **PASS** | снимок новым помощником: RC=0, `SOURCE_JOURNAL_MODE=delete`; файл 18 894 848 Б, режим `600`; SHA-256 сверен в хосте и госте; файл и SHA-256 не публикуются и удалены после проверки |
| `SNAPSHOT_SCHEMA` | **PASS** | `state_db_live_audit inspect` (guest, RC=0): `SCHEMA=PASS VERSION=1 TABLES=6 QUICK_CHECK=OK SCAN_PURPOSE=OK`; независимо read-only на хосте: `SNAPSHOT_JOURNAL_MODE=delete`, `page_size=4096`, `user_version=1`, `quick_check=ok` |
| `TARGET` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 3,77 с (`tests/test_state_db_live_audit.py`): `…[delete-4096]`, `…[wal-8192]`, `…[MAX_SNAPSHOT_BYTES-SNAPSHOT_SIZE_LIMIT]`, `…[SNAPSHOT_TIMEOUT_SECONDS-SNAPSHOT_TIMEOUT]`; JUnit: 4 tests, 0 failures |
| `REGRESSION` | **PASS** | 291 passed, 0 failed, 0 errors, 0 skipped за 190,03 с (3:10), код 0: `test_store` 22, `test_hotpath_optimizations` 8, `test_panel` 261 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~4,8 с |

Неожиданных ошибок в итоговом прогоне нет. Примечание к команде проверки снимка: буквальное
`PYTHONPATH=src` с `python -P -m docs.helpers.state_db_live_audit` не находит пакет `docs`
(`ModuleNotFoundError: No module named 'docs'`) — это особенность пути импорта в команде карточки,
а не кандидата; в итоговом прогоне использован `PYTHONPATH=.:src` (корень проекта + `src`), после
чего `SCHEMA=PASS`; `TARGET`/`REGRESSION` в обоих прогонах прошли одинаково (4/4 и 291/291).
Лог первой попытки сохранён локально (`artifacts-attempt1`).

## Карманы выпуска SQLite

Публичная проверка Launchpad API (`getPublishedSources`, `sqlite3`, `exact_match=true`, версия
`3.45.1-1ubuntu2.13`, `noble`, `status=Published`, 2026-12-16 23:51 UTC):

| Карман | Найдено публикаций |
| --- | --- |
| `Proposed` | **1** |
| `Updates` | **0** |
| `Security` | **0** |

То есть исправление WAL-reset доступно в `noble-proposed`, но отсутствует в `noble-updates` и
`noble-security`; репозитории и пакеты шлюза не менялись. В госте `libsqlite3-0` —
`3.45.1-1ubuntu2.12`, Python SQLite `3.45.1`; рабочий режим базы остаётся `DELETE`.

## TARGET: переносимость и границы

| Проверка | Что подтверждено |
| --- | --- |
| `test_backup_keeps_committed_data_and_has_no_journal_sidecars[delete-4096]` | источник в `DELETE`, `page_size=4096`: писатель фиксирует `snapshot_fixture=committed`; `export_snapshot(report_journal=True)` печатает `SOURCE_JOURNAL_MODE=delete`; режим исходника после снимка остаётся `delete`; затем писатель меняет значение на `after_snapshot`; восстановленная копия в отдельном каталоге открывается read-only, `journal_mode=delete`, `page_size=4096`, содержит подтверждённое `committed`; `inspect_snapshot` проходит; в каталоге восстановления только файл `snapshot.db` — без `-wal`/`-shm` |
| `test_backup_keeps_committed_data_and_has_no_journal_sidecars[wal-8192]` | источник в `WAL` (`wal_autocheckpoint=0`, `-wal` > 32 Б), `page_size=8192`: `export_snapshot` печатает `SOURCE_JOURNAL_MODE=wal`, исходник остаётся в `wal` и после записи `after_snapshot`; восстановленная копия: `journal_mode=delete`, `page_size=8192`, `committed`, `inspect_snapshot` OK, sidecar-файлов нет |
| `test_aborted_backup_emits_no_partial_database[MAX_SNAPSHOT_BYTES-SNAPSHOT_SIZE_LIMIT]` | при `MAX_SNAPSHOT_BYTES=0` — `AuditError("SNAPSHOT_SIZE_LIMIT")`, буфер вывода пуст (`b""`), исходник и его запись не повреждены |
| `test_aborted_backup_emits_no_partial_database[SNAPSHOT_TIMEOUT_SECONDS-SNAPSHOT_TIMEOUT]` | при `SNAPSHOT_TIMEOUT_SECONDS=0` — `AuditError("SNAPSHOT_TIMEOUT")`, буфер пуст, исходник не повреждён |

Реализация: снимок пишется в временный файл (не `:memory:`), после Backup API на копии
выставляется `PRAGMA journal_mode=DELETE` и проверяется (`delete`), проверяются предел размера и
30-секундный дедлайн в `progress`; только после всех проверок файл копируется в `output`, временный
каталог удаляется. `inspect_snapshot` и `--report-journal` сохраняют контракт.

Снимок рабочей базы дополнительно проверен read-only на хосте: `journal_mode=delete`,
`page_size=4096`, `user_version=1`, `quick_check=ok`; переносимый файл не содержит sidecar-файлов.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. `candidate.tar`, `sources.sha256`, `state.snapshot` и
`snapshot.sha256` переданы на отдельном диске только для чтения; после прогона SHA-256 tar и
снимка сверены повторно (`sources.sha256`, `snapshot.sha256` — OK); входы не изменялись. Сеть в
госте не использовалась; Launchpad опрашивался только на хосте.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 00:00:27 UTC,
`reboot: Power down` примерно через 4,8 с (метки ядра 224,79 → 229,60 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,92 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 3 мин 55 с. Логи и JUnit (`TARGET.log`,
`TARGET.xml`, `REGRESSION.log`, `REGRESSION.xml`, `SNAPSHOT_SCHEMA.log`, `SQLITE.log`,
`SNAPSHOT_COPY.log`, `POCKETS.log`) сохранены локально. Снимок рабочей базы, его SHA-256 и диски,
содержавшие снимок, удалены после проверки; в отчёт не переносились ни файл базы, ни строки
SQL-результатов, ни контрольная сумма снимка — только факт `SNAPSHOT=PASS`, режимы журнала,
`page_size`/`quick_check` и агрегированные метрики.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет;
рабочий режим базы (`DELETE`) и пакеты не менялись. Для рабочего шлюза — **`APPLY=SKIPPED`**.
Снимок и одноразовые диски/каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `010f211b` делает резервную копию переносимой: `export_snapshot` создаёт файл через
Backup API, переводит копию в `DELETE` и проверяет это, ограничивает размер (128 МиБ) и время (30 с)
в `progress`, не отдаёт частичный вывод при сбое и только после проверок копирует готовый файл в
`output`; исходник открывается read-only, его режим (`DELETE` или `WAL`) не меняется. `TARGET` 4/4
подтверждает целостность и подтверждённые записи, два размера страницы (4096/8192), отсутствие
`-wal`/`-shm` в каталоге восстановления, сохранение исходного режима и пустой вывод при превышении
размера/времени. Снимок рабочей базы (`delete`) прошёл `SCHEMA=PASS`, `quick_check=ok`; `REGRESSION`
291/291; SQLite `3.45.1-1ubuntu2.13` найден только в `noble-proposed` (Updates/Security — 0), пакеты
и репозитории не менялись. Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
