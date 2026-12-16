# ThinkCentre · P2 · Профиль read-only SQLite для панели XGW

Проверка `docs/helpers/panel_sqlite_profile.py` в Ubuntu 24.04 VM: сравнение штатного соединения на
каждый SELECT с одним read-only соединением на пару SELECT в HTTP-обработчике панели, две рабочие
выборки из `meta`, штатный HTTP-сервер панели, фоновый писатель и два режима журнала (`DELETE` и
`WAL`), в обоих порядках пачек. Итог — **`FAIL`**: `PIN`/`IMAGE`/`PACKAGES`/`SNAPSHOT`/`REGRESSION`/
`SHUTDOWN` прошли, но **`SYNTHETIC` и `SNAPSHOT_PROFILE` завершились с кодом 1**: каждый выполнил
только 4 из 16 строк `SQLITE_PROFILE` (только `DELETE` без записи) и упал на 5-й строке —
`DELETE` с фоновой записью, `per_query` — с `HTTP 503`; `CLEANUP=PASS` не достигнут. Для рабочего
шлюза — **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-sqlite-profile-2026-12-17-28b4056b` |
| SHA ТЗ (коммит публикации карточки) | `ef63f37463b59930139bb7895e5b6441ae167604` |
| Предыдущий отчёт очереди | `716347092eb69f258fc39470823d2e6f8cc49967` — предок ТЗ (`2026-12-16T2220Z_p2-xray-traffic-rpc.md`) |
| Кандидат | `28b4056b3b03674ff6d584c4f73bd6294874a553` |
| Родитель и предок бандла | `e7813a46df2608f02c245718b786f52157dd66ce` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-sqlite-profile-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `90667b754a77265524f65d6246b1cf46f75a93e1964df494fe4e5f4d4efb361d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `ed23c876cb2b7535007110c83bb23722aed6ef74151fa5b1cd3c42e13fa1bc81` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/panel_sqlite_profile.py`, `docs/helpers/state_db_live_audit.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, SQLite 3.45.1; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `85b69277-31a6-47f1-9cf7-32fb1f9cac1b` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `SNAPSHOT` | **PASS** | ограниченный по времени снимок через Backup API (`state_db_live_audit.py snapshot --report-journal`): RC=0, `SOURCE_JOURNAL_MODE=delete`; SHA-256 снимка сверен в госте (`snapshot.sha256: OK`); файл снимка и его SHA-256 не публикуются и удалены после проверки |
| `SYNTHETIC` | **FAIL** | `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete`; выполнено **4 из 16** строк `SQLITE_PROFILE` (только `DELETE` без записи); на 5-й строке (`DELETE`, `writer=true`, пачка 1, `reader=per_query`) — `RuntimeError: profile request failed: HTTP 503`; `CLEANUP=PASS` отсутствует; RC=1 |
| `SNAPSHOT_PROFILE` | **FAIL** | `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete` (копия снимка проверена: `inspect_snapshot`, schema version 1); также **4 из 16** строк `SQLITE_PROFILE`; та же ошибка на 5-й строке (`DELETE`, `writer=true`, `per_query`, HTTP 503); `CLEANUP=PASS` отсутствует; RC=1 |
| `REGRESSION` | **PASS** | 287 passed, 0 failed, 0 errors, 0 skipped за 187,99 с (3:07), код 0: `test_panel` 257, `test_store` 22, `test_hotpath_optimizations` 8 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~3,4 с |

## Первая ошибка и причина

Оба профиля (синтетический и по снимку) воспроизводимо падают на одной и той же комбинации:
`journal=delete`, `writer=true`, `batch=1`, `reader=per_query` (2 read-only соединения на запрос,
6 клиентских потоков, 128 запросов). Трасса в госте:

```
File ".../candidate/docs/helpers/panel_sqlite_profile.py", line 178, in profile
    row = measure(paths, reuse=reuse, requests=requests, workers=workers, write=write)
File ".../panel_sqlite_profile.py", line 134, in measure
    samples = [future.result() for future in submitted]
File ".../panel_sqlite_profile.py", line 89, in request
    raise RuntimeError(f"profile request failed: HTTP {response.status}")
RuntimeError: profile request failed: HTTP 503
```

Причина в госте подтверждена отдельным диагностическим запуском (тот же кандидат, тот же стенд;
лог `DEBUG.log`): при `journal=delete`, `writer=true`, `per_query` четыре раза подряд
`sqlite3.OperationalError: database is locked` из read-only соединения
(`sqlite3.connect(...?mode=ro, timeout=2)`), после чего `Panel._db` возвращает `[]`, а
`ProfilePanel.handle` отвечает HTTP 503. В диагностике `delete writer reuse=True` прошёл один раз
(67 коммитов писателя), `wal writer` прошёл в обоих режимах (14 и 12 коммитов) — то есть проблема
связана с **конкуренцией read-only соединений и писателя в режиме журнала `DELETE` при 6
клиентских потоках и 2 соединениях на запрос**: `timeout=2` у читателей и коммит каждые ~10 мс с
`DELETE`-журналом на диске не выдерживают; `Panel._db` маскирует `database is locked` пустым
результатом, и обработчик отдаёт 503. В WAL-режиме запись и чтение в диагностике прошли, но в
полном профиле до `WAL` выполнение не дошло — обрыв на `DELETE+writer`.

`REGRESSION` (287 проверок) при этом проходит; проблема не в юнит-контрактах, а в самом профиле.

## Частичные данные `SQLITE_PROFILE` (только `DELETE`, без записи)

Полные 16 строк на профиль не получены; ниже — все 4 завершённые строки каждого профиля. Все они
выполнены при `http_version=1.0`, `writer_commits=0`, `fd_delta_after_stop=0`; каждый запрос прошёл
проверку `response.version == 10 and response.will_close` в `request()` (HTTP/1.0 соединение
закрывается после ответа).

| Профиль | Пачка | Reader | Соединений/запрос | HTTP медиана / p95, мкс | SQLite-пара медиана / p95, мкс |
| --- | --- | --- | --- | --- | --- |
| SYNTHETIC | 1 | `per_query` | 2 | 51 447,4 / 112 279,2 | 11 083,5 / 46 073,9 |
| SYNTHETIC | 1 | `per_request` | 1 | 43 474,7 / 96 209,2 | 5 594,0 / 39 827,4 |
| SYNTHETIC | 2 | `per_request` | 1 | 27 932,7 / 99 874,4 | 5 485,5 / 18 977,5 |
| SYNTHETIC | 2 | `per_query` | 2 | 50 232,1 / 94 218,5 | 12 369,7 / 41 187,8 |
| SNAPSHOT | 1 | `per_query` | 2 | 43 764,6 / 85 787,3 | 12 986,4 / 37 070,1 |
| SNAPSHOT | 1 | `per_request` | 1 | 37 727,5 / 157 498,0 | 7 976,6 / 44 762,9 |
| SNAPSHOT | 2 | `per_request` | 1 | 36 074,5 / 70 974,2 | 5 550,7 / 20 748,6 |
| SNAPSHOT | 2 | `per_query` | 2 | 27 433,8 / 94 297,7 | 10 401,9 / 38 293,6 |

В этих частичных данных `per_request` (1 соединение на пару SELECT) даёт меньшую медиану
SQLite-пары во всех четырёх сопоставлениях: 5 485–7 977 мкс против 10 402–12 986 мкс у
`per_query`; медиана HTTP ниже у `per_request` в трёх парах из четырёх (27 933–43 475 против
27 434–51 447 мкс; в одной паре порядок/разброс меняет знак). p95 HTTP сильно шумит
(70 974–157 498 мкс). `fd_delta_after_stop=0` во всех завершённых строках. **Однако** это только
`DELETE` без записи: замеры с писателем и `WAL` не завершены, поэтому итоговое сравнение
`DELETE`/`WAL` и «без записи/с записью» по карточке не получено, и вывод об экономии владения
соединением в HTTP-обработчике остаётся предварительным.

## Режим журнала снимка и копии

- Рабочая база при снятии снимка: `SOURCE_JOURNAL_MODE=delete` (read-only источник, Backup API).
- Копия снимка: `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete` (та же в синтетическом
  профиле: `version=1 journal_mode=delete`). Профиль для `DELETE` выставляет `PRAGMA
  journal_mode=delete`, для `WAL` — `wal`; до `WAL` выполнение не дошло.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. `candidate.tar`, `sources.sha256`, `state.snapshot` и
`snapshot.sha256` переданы на отдельном диске только для чтения; после прогона SHA-256 tar и
снимка сверены повторно (`sources.sha256`, `snapshot.sha256` — OK); входы не изменялись. Сеть в
госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 22:47:05 UTC,
`reboot: Power down` примерно через 3,4 с (метки ядра 280,77 → 284,19 с), QEMU завершился с кодом 0, `qemu-img check` — без ошибок
(0 ошибок, 1,01 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и
после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в журнале нет. От запуска QEMU до
выключения — около 4 мин 49 с. Логи и JUnit (`SYNTHETIC.log`, `SNAPSHOT_PROFILE.log`,
`REGRESSION.log`, `REGRESSION.xml`, `DEBUG.log`, `SNAPSHOT.log`) сохранены локально. Снимок рабочей
базы, его SHA-256 и диски, содержавшие снимок, удалены после проверки; в отчёт не переносились ни
файл базы, ни строки SQL-результатов, ни контрольная сумма снимка — только факт `SNAPSHOT=PASS`,
режимы журнала и агрегированные метрики.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет;
рабочие настройки панели и SQLite не менялись. Для рабочего шлюза — **`APPLY=SKIPPED`**. Снимок и
одноразовые диски/каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `28b4056b` добавляет профиль `panel_sqlite_profile.py` и `--report-journal` в
`state_db_live_audit.py`: снимок рабочей базы снят успешно (`SOURCE_JOURNAL_MODE=delete`, копия
`journal_mode=delete`), `REGRESSION` 287/287 прошёл, но **`SYNTHETIC` и `SNAPSHOT_PROFILE` не
завершены**: при `DELETE`-журнале с фоновой записью и `per_query` read-only соединения получают
`sqlite3.OperationalError: database is locked`, `Panel._db` превращает это в HTTP 503, и профиль
обрывается на 5-й из 16 строк. Полные пары `DELETE`/`WAL` × без записи/с записью, 16 строк
`SQLITE_PROFILE`, сравнение экономии владения соединением и `CLEANUP=PASS` не получены. Требуется
доработка кандидата (устойчивость read-only чтения к блокировке писателя в `DELETE`: больший
busy-timeout/повторы/сериализация, либо иной способ развести писателя и читателей; не маскировать
`database is locked` пустым результатом) и повторный прогон обоих профилей. Итог приёмки —
**`FAIL`**; рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
