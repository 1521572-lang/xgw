# ThinkCentre · P2 · Повтор профиля SQLite с учётом блокировок

Повтор полной матрицы `DELETE`/`WAL` × без записи/с записью × `per_query`/`per_request` × два
порядка пачек на синтетической базе и согласованной копии: стенд различает `SQLITE_BUSY` и
остальные сбои, считает долю отказов, коммиты и `writer_busy`; `LOCK_PROBE` проверяет `busy` под
`BEGIN EXCLUSIVE` и `ok` после освобождения. Итог — **`PASS`**: `LOCK_PROBE` 2/2 в каждом профиле,
`SYNTHETIC` 16/16 строк, `SNAPSHOT_PROFILE` 16/16 строк, `CLEANUP=PASS`, `REGRESSION` 287/287;
гость завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-sqlite-profile-r2-2026-12-17-1ef08d30` |
| SHA ТЗ (коммит публикации карточки) | `6bee1dbb8e2c51e6e825b9075ba92841104f5c24` |
| Предыдущий отчёт очереди | `f5a6e0932a767ca7bee532936223d368001e1ab4` — предок ТЗ (`2026-12-16T2300Z_p2-panel-sqlite-profile.md`, FAIL) |
| Кандидат | `1ef08d30df86dd1b2457d8f4385cd1424b90ab89` |
| Родитель и предок бандла | `3d5d9979540cc809e93766ccdf8a8c9b748983c8` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-sqlite-profile-r2-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `34eab5877f0297e43842deeb7ddfbd106fb51a735c76619a8948a280dee63a4a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `86b1051cc62653e73920045f916487c88c93b2d6b01c0503fc193793ec1661dc` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/panel_sqlite_profile.py`, `src/xgw/watch/panel.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, SQLite 3.45.1; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `e63644d2-a1e5-4c29-af28-87f7ef2abaa4` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `SNAPSHOT` | **PASS** | снимок через Backup API (`state_db_live_audit.py snapshot --report-journal`): RC=0, `SOURCE_JOURNAL_MODE=delete`; SHA-256 снимка сверен в госте; файл и SHA-256 не публикуются и удалены после проверки |
| `LOCK_PROBE` | **PASS (4/4)** | в каждом профиле: `LOCK_PROBE=PASS reader=per_query locked=busy recovered=ok` и `LOCK_PROBE=PASS reader=per_request locked=busy recovered=ok`; под `BEGIN EXCLUSIVE` на копии в `DELETE` оба читателя получают `busy`, после отката — `ok` |
| `SYNTHETIC` | **PASS** | `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete`; 2×`LOCK_PROBE=PASS`; 16 строк `SQLITE_PROFILE` (2 журнала × 2 режима записи × 2 reader × 2 пачки); `CLEANUP=PASS`; RC=0 |
| `SNAPSHOT_PROFILE` | **PASS** | `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete` (копия снимка; `inspect_snapshot` пройден); 2×`LOCK_PROBE=PASS`; 16 строк `SQLITE_PROFILE`; `CLEANUP=PASS`; RC=0 |
| `REGRESSION` | **PASS** | 287 passed, 0 failed, 0 errors, 0 skipped за 165,02 с (2:45), код 0: `test_panel` 257, `test_store` 22, `test_hotpath_optimizations` 8 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~3,8 с |

Неожиданных ошибок нет: `sqlite_error=0`, `mismatch=0`, `http_error=0`, `warmup_failures=0` во всех
32 строках; `busy` встречается только в `DELETE`+писатель и учитывается как результат измерения;
`outcomes.ok + outcomes.busy = 128` в каждой строке; все запросы прошли проверку HTTP/1.0 и
закрытия соединения (`response.version == 10 and response.will_close`, `http_version=1.0`).
Пачек, где все 128 запросов получили `busy`, нет: минимум успешных — 122 (SYNTHETIC, `DELETE`+
писатель, `per_request`, пачка 1); доля `busy` в `DELETE`+писатель 0,78–2,73 %, в остальных
условиях — 0 %. `writer_busy=0` и `fd_delta_after_stop=0` во всех 32 строках.

## Профили: HTTP, отказы и запись

Значения — миллисекунды, медиана/p95; для двух пачек указан диапазон `[min..max]` (если замеры
двух порядков расходятся). `busy` — число отказов из 128 в пачках 1/2 и их доля из 256.

| Профиль | Журнал | Запись | Reader | busy b1/b2 (доля) | Коммиты b1/b2 | writer_busy | Задержка записи med / p95 | HTTP all med / p95 | HTTP ok med / p95 | FD Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SYNTHETIC | DELETE | нет | per_query | 0/0 (0 %) | 0/0 | 0 | — | 27,3–35,9 / 58,2–92,9 | 27,3–35,9 / 58,2–92,9 | 0 |
| SYNTHETIC | DELETE | нет | per_request | 0/0 (0 %) | 0/0 | 0 | — | 19,9–24,7 / 47,5–78,7 | 19,9–24,7 / 47,5–78,7 | 0 |
| SYNTHETIC | DELETE | есть | per_query | 0/5 (1,95 %) | 65/70 | 0 | 77,3–78,1 / 142,7–153,6 | 141,0–158,2 / 840,7–1064,3 | 141,0–157,7 / 631,5–1064,3 | 0 |
| SYNTHETIC | DELETE | есть | per_request | 6/1 (2,73 %) | 86/62 | 0 | 76,2–78,2 / 105,3–146,3 | 104,4–113,0 / 1056,9–1842,4 | 101,1–104,2 / 941,6–1053,9 | 0 |
| SYNTHETIC | WAL | нет | per_query | 0/0 (0 %) | 0/0 | 0 | — | 26,8–27,8 / 40,4–51,3 | 26,8–27,8 / 40,4–51,3 | 0 |
| SYNTHETIC | WAL | нет | per_request | 0/0 (0 %) | 0/0 | 0 | — | 19,4–20,0 / 30,4–34,0 | 19,4–20,0 / 30,4–34,0 | 0 |
| SYNTHETIC | WAL | есть | per_query | 0/0 (0 %) | 13/14 | 0 | 33,8–49,4 / 73,8–88,0 | 26,0–30,7 / 55,4–77,7 | 26,0–30,7 / 55,4–77,7 | 0 |
| SYNTHETIC | WAL | есть | per_request | 0/0 (0 %) | 11/11 | 0 | 30,9–35,5 / 72,5–83,1 | 21,7–22,2 / 37,9–38,4 | 21,7–22,2 / 37,9–38,4 | 0 |
| SNAPSHOT | DELETE | нет | per_query | 0/0 (0 %) | 0/0 | 0 | — | 22,4–22,5 / 45,0–46,3 | 22,4–22,5 / 45,0–46,3 | 0 |
| SNAPSHOT | DELETE | нет | per_request | 0/0 (0 %) | 0/0 | 0 | — | 24,0–39,8 / 42,4–93,1 | 24,0–39,8 / 42,4–93,1 | 0 |
| SNAPSHOT | DELETE | есть | per_query | 0/2 (0,78 %) | 72/90 | 0 | 74,0–74,4 / 104,8–106,0 | 138,9–160,5 / 869,7–1635,5 | 134,4–160,5 / 869,7–1350,9 | 0 |
| SNAPSHOT | DELETE | есть | per_request | 2/0 (0,78 %) | 66/71 | 0 | 72,5–80,4 / 103,8–131,9 | 96,8–104,5 / 1183,2–1770,7 | 94,5–104,5 / 1088,1–1770,7 | 0 |
| SNAPSHOT | WAL | нет | per_query | 0/0 (0 %) | 0/0 | 0 | — | 21,7–25,9 / 35,1–46,6 | 21,7–25,9 / 35,1–46,6 | 0 |
| SNAPSHOT | WAL | нет | per_request | 0/0 (0 %) | 0/0 | 0 | — | 16,2–19,1 / 29,5–35,0 | 16,2–19,1 / 29,5–35,0 | 0 |
| SNAPSHOT | WAL | есть | per_query | 0/0 (0 %) | 15/12 | 0 | 35,5–53,3 / 67,4–379,3 | 22,0–35,1 / 37,4–110,2 | 22,0–35,1 / 37,4–110,2 | 0 |
| SNAPSHOT | WAL | есть | per_request | 0/0 (0 %) | 10/10 | 0 | 39,6–40,6 / 69,0–69,1 | 18,0–20,6 / 30,1–44,4 | 18,0–20,6 / 30,1–44,4 | 0 |

## Профили: SQLite-пара и отказы

| Профиль | Журнал | Запись | Reader | SQLite ok med / p95 | SQLite busy med / p95 |
| --- | --- | --- | --- | --- | --- |
| SYNTHETIC | DELETE | нет | per_query | 10,0–13,5 / 26,4–43,3 | — |
| SYNTHETIC | DELETE | нет | per_request | 6,7–7,4 / 14,3–20,8 | — |
| SYNTHETIC | DELETE | есть | per_query | 135,2–140,1 / 627,8–1050,7 | 2154,1 / 2284,9 (пачка 2) |
| SYNTHETIC | DELETE | есть | per_request | 87,7–91,4 / 934,5–1046,7 | 2016,7 / 2082,7 (п.1); 2028,7 / 2028,7 (п.2) |
| SYNTHETIC | WAL | нет | per_query | 11,1–11,6 / 25,0–25,2 | — |
| SYNTHETIC | WAL | нет | per_request | 6,4–7,3 / 14,1–15,7 | — |
| SYNTHETIC | WAL | есть | per_query | 10,1–11,8 / 26,3–29,7 | — |
| SYNTHETIC | WAL | есть | per_request | 6,7–6,8 / 15,9–17,4 | — |
| SNAPSHOT | DELETE | нет | per_query | 9,1–9,8 / 21,1–24,1 | — |
| SNAPSHOT | DELETE | нет | per_request | 6,5–7,7 / 16,8–29,1 | — |
| SNAPSHOT | DELETE | есть | per_query | 129,1–146,0 / 850,9–1347,2 | 2032,3 / 2040,6 (пачка 2) |
| SNAPSHOT | DELETE | есть | per_request | 86,3–86,6 / 1080,2–1756,6 | 2010,7 / 2011,2 (пачка 1) |
| SNAPSHOT | WAL | нет | per_query | 9,5–10,7 / 19,0–22,8 | — |
| SNAPSHOT | WAL | нет | per_request | 5,7–6,4 / 14,7–19,1 | — |
| SNAPSHOT | WAL | есть | per_query | 9,2–13,7 / 21,4–54,3 | — |
| SNAPSHOT | WAL | есть | per_request | 5,5–6,8 / 14,7–15,8 | — |

## Режим журнала, владелец и сохранность исходников

Исходная рабочая база при снятии снимка — **`journal_mode=delete`** (`SOURCE_JOURNAL_MODE=delete`);
копия снимка при открытии — **`journal_mode=delete`** (`SNAPSHOT_SCHEMA=PASS version=1
journal_mode=delete` в обоих профилях). В профиле каждый журнал выставляется на **частной копии**
(`DELETE`/`WAL`) и проверяется (`observed == journal`), поэтому `WAL` — только режим рабочей копии
стенда, а не исходной базы и не снимка; исходная база и копия снимка не изменяются (`mode=ro`).
`REGRESSION` (287 проверок, включая `test_panel` и `test_store`) прошёл; изменение `Panel._db`
вынесено в `_open_db`/`_db_once` без смены политики чтения: рабочий `Panel._db` по-прежнему читает
каждый SELECT отдельным read-only соединением. Стенд измеряет только две выборки из `meta` и
HTTP-обёртку, а не полную сборку ответа `/api/state`.

## Вывод для выделенных SQLite-запросов

- **Владение соединением на HTTP-обработчик (`per_request`, 1 read-only соединение на пару SELECT)
  дешевле, чем соединение на каждый SELECT (`per_query`, 2 соединения):** медиана SQLite-пары
  ниже во всех 16 условиях — примерно 5,5–7,7 мс против 9,1–13,7 мс без записи и в `WAL` (экономия
  ~3–7 мс на запрос, 30–50 %), и 86–91 мс против 129–146 мс в `DELETE`+писатель. Медиана HTTP
  ниже у `per_request` в большинстве условий: 16–40 мс против 22–36 мс без записи/`WAL` и
  95–105 мс против 134–161 мс в `DELETE`+писатель; в `SNAPSHOT/DELETE/без записи` порядок пачек
  дал обратный знак (24–40 мс против 22–23 мс) — разброс между порядками учтён диапазонами.
- **`DELETE`+писатель — тяжёлый режим:** у обоих читателей резко растут задержки и хвосты
  (HTTP p95 0,63–1,84 с; SQLite ok p95 0,63–1,76 с) и появляются `busy`-отказы 0,78–2,73 %
  (2,0–2,3 с ожидания до тайм-аута); коммиты писателя 62–90. Пачек, полностью состоящих из
  `busy`, нет; `writer_busy=0`. Это объясняет прошлый обрыв: теперь `SQLITE_BUSY` — учитываемый
  исход, а не ошибка; остальные исходы (`sqlite_error`, `mismatch`, `http_error`, `warmup_failures`)
  нулевые.
- **`WAL`+писатель:** `busy=0` во всех 4 условиях, коммиты 10–15, хвосты существенно ниже
  (HTTP p95 30–110 мс, SQLite ok p95 15–54 мс), `per_request` снова быстрее `per_query`
  (5,5–6,8 мс против 9,2–13,7 мс медианы SQLite-пары; 18–22 мс против 22–35 мс HTTP).
  Задержка записи: `DELETE`+писатель med 72,5–80,4 мс / p95 103,8–153,6 мс; `WAL`+писатель med
  30,9–53,3 мс / p95 67,4–379,3 мс (один выброс p95 379 мс в SNAPSHOT/WAL/per_query).
- **FD и утечки:** `fd_delta_after_stop=0` во всех 32 строках; `writer_busy=0`; `busy`-тайм-ауты
  (~2,0–2,3 с) — единственные отказы, и только при `DELETE`+писатель. Итог для выделенных
  запросов: владение одним read-only соединением на пару SELECT снижает стоимость пары на
  ~30–50 % и HTTP-медиану в большинстве условий; под конкурентной записью `WAL` предпочтительнее
  `DELETE` (нет `busy` и меньше хвосты), а `DELETE`+писатель остаётся источником тайм-аутов.
  Решение о смене рабочей политики чтения панели — за пределами этого стенда (она остаётся
  прежней); полная сборка `/api/state` не измерялась.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. `candidate.tar`, `sources.sha256`, `state.snapshot` и
`snapshot.sha256` переданы на отдельном диске только для чтения; после прогона SHA-256 tar и
снимка сверены повторно (`sources.sha256`, `snapshot.sha256` — OK); входы не изменялись. Сеть в
госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 23:06:43 UTC,
`reboot: Power down` примерно через 3,8 с (метки ядра 284,22 → 288,04 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 1,11 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 4 мин 52 с. Логи и JUnit (`SYNTHETIC.log`,
`SNAPSHOT_PROFILE.log`, `REGRESSION.log`, `REGRESSION.xml`, `profile-analysis.json`) сохранены
локально. Снимок рабочей базы, его SHA-256 и диски, содержавшие снимок, удалены после проверки; в
отчёт не переносились ни файл базы, ни строки SQL-результатов, ни контрольная сумма снимка — только
факт `SNAPSHOT=PASS`, режимы журнала и агрегированные метрики.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет;
рабочие настройки панели и SQLite не менялись. Для рабочего шлюза — **`APPLY=SKIPPED`**. Снимок и
одноразовые диски/каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `1ef08d30` исправляет прошлый обрыв: `Panel._open_db`/`_db_once` отдают ошибки SQLite
обработчику, профиль различает `busy` и остальные исходы, считает `busy` результатом измерения при
фоновой записи, учитывает `writer_busy` и проверяет блокировку через `LOCK_PROBE`. Оба профиля
завершены: `SNAPSHOT_SCHEMA=PASS`, 2×`LOCK_PROBE=PASS`, 16 строк `SQLITE_PROFILE`,
`CLEANUP=PASS`, `SYNTHETIC` и `SNAPSHOT_PROFILE` RC=0; `sqlite_error`/`mismatch`/`http_error`/
`warmup_failures` — 0, `ok+busy=128` во всех строках, `fd_delta=0`, `writer_busy=0`. Исходная база и
копия снимка — `journal_mode=delete`; `WAL` применяется только к частной копии и проверяется.
`REGRESSION` 287/287; гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
