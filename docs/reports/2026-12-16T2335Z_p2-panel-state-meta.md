# ThinkCentre · P2 · Один запрос SQLite для двух полей панели

Проверка `GET /api/state` с одним read-only запросом на закреплённый сервер и бюджет проб:
`_state_meta()` читает `pin` и `zapret2.BUDGET` одним `SELECT` с двумя подзапросами, сразу
закрывает соединение, а `pin` и `probe_budget` разбираются независимо; формат JSON, отдельные
чтения трея и компактной карточки, `observatory` и `/api/state` сохраняют контракт. Сравнены три
способа на синтетической базе и согласованной копии: `per_query` (2 соединения / 2 SQL),
`per_request` (1 соединение / 2 SQL) и `combined` (1 соединение / 1 SQL, тот же запрос, что у
панели). Итог — **`PASS`**: `LOCK_PROBE` 6/6, `SYNTHETIC` и `SNAPSHOT_PROFILE` по 24 строки
`SQLITE_PROFILE` с `CLEANUP=PASS`, `TARGET` 4/4, `REGRESSION` 371/371; гость завершён штатно
(`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-meta-2026-12-17-2a6abf53` |
| SHA ТЗ (коммит публикации карточки) | `6911299930896f31a56a078c7ef52524dc29a4b8` |
| Предыдущий отчёт очереди | `3efacd36ecd2e87efeb1cfaeeebe1b373f485271` — предок ТЗ (`2026-12-16T2310Z_p2-panel-sqlite-profile-r2.md`) |
| Кандидат | `2a6abf53e64cce913acdc31ee0d40e1ef3635563` |
| Родитель и предок бандла | `c638fe4360ab8b239fddce50c1e502239a3e3daf` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-state-meta-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `f843f79ac322e13e2fa2310388d91977ed1d77a9b0d3c7dd772a6d1ea2e3e58f` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `d0909c15a650ca6c7c0a9c32eb39214c7198d3f59e9faa408af68b5dd1a5df00` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 3: `docs/helpers/panel_sqlite_profile.py`, `src/xgw/watch/panel.py`, `tests/test_panel.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, SQLite 3.45.1; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `063c28b9-e3fc-494b-9731-ac0b37a4855e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно три файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `SNAPSHOT` | **PASS** | снимок через Backup API (`state_db_live_audit.py snapshot --report-journal`): RC=0, `SOURCE_JOURNAL_MODE=delete`; SHA-256 снимка сверен в госте; файл и SHA-256 не публикуются и удалены после проверки |
| `LOCK_PROBE` | **PASS (6/6)** | в каждом профиле три проверки: `per_query`, `per_request`, `combined` — все `LOCK_PROBE=PASS reader=… locked=busy recovered=ok`; под `BEGIN EXCLUSIVE` на частной копии в `DELETE` читатель получает `busy`, после отката — `ok` |
| `SYNTHETIC` | **PASS** | `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete`; 3×`LOCK_PROBE=PASS`; 24 строки `SQLITE_PROFILE` (2 журнала × 2 режима записи × 2 пачки × 3 reader); `CLEANUP=PASS`; RC=0 |
| `SNAPSHOT_PROFILE` | **PASS** | `SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete` (копия снимка; `inspect_snapshot` пройден); 3×`LOCK_PROBE=PASS`; 24 строки `SQLITE_PROFILE`; `CLEANUP=PASS`; RC=0 |
| `TARGET` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 10,63 с (`tests/test_panel.py`): `…once_per_request`, `…missing_meta_distinct_from_a_sqlite_failure`, `…validates_both_meta_fields_independently[pin]`, `…[zapret2_probe_budget]`; JUnit: 4 tests, 0 failures |
| `REGRESSION` | **PASS** | 371 passed, 0 failed, 0 errors, 0 skipped за 178,24 с (2:58), код 0: `test_panel` 261, `test_zapret2_panel` 80, `test_store` 22, `test_hotpath_optimizations` 8 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,4 с |

Неожиданных ошибок нет: во всех 48 строках профилей `sqlite_error=0`, `mismatch=0`, `http_error=0`,
`warmup_failures=0`, `writer_busy=0`, `fd_delta_after_stop=0`; `outcomes.ok + outcomes.busy = 128` в
каждой строке; `http_version=1.0`, каждый ответ прошёл проверку `response.version == 10 and
response.will_close`. `busy` встречается только в `DELETE`+писатель; пачек, где все 128 запросов
получили `busy`, нет (минимум успешных — 122 из 128).

## TARGET: контракт `/api/state`

| Проверка | Что подтверждено |
| --- | --- |
| `test_state_reads_pin_and_probe_budget_once_per_request` | при каждом авторизованном `GET /api/state` открывается ровно одно read-only соединение и выполняется **один** SQL-запрос с аргументами `("pin", zapret2.BUDGET)`; после ответа соединение закрыто (`opened == closed`); первый GET вернул `pin.tag=proxy-nl-aaaa` и `probe_budget.spent_bytes=128`, второй GET после изменения `meta` — свежие `proxy-de-bbbb` и `256` (всего 2 открытия / 2 запроса на два GET) |
| `test_state_keeps_missing_meta_distinct_from_a_sqlite_failure` | при `sqlite3.OperationalError("database is locked")` из `_open_db` оба поля `None` (`pin=None`, `probe_budget=None`); при пустой базе без ключей `pin=None`, а `probe_budget` — валидный объект с `spent_bytes=0`; отсутствие ключей отличается от недоступной базы |
| `test_state_validates_both_meta_fields_independently[pin]` | битый JSON в `pin` даёт `pin=None`, но `probe_budget.spent_bytes=256` сохраняется |
| `test_state_validates_both_meta_fields_independently[zapret2_probe_budget]` | битый JSON в `BUDGET` даёт `probe_budget=None`, но `pin.tag=proxy-nl-aaaa` сохраняется |

Формат JSON и отдельные чтения трея/карточки проверены `REGRESSION` (371 проверка, включая
`test_zapret2_panel` 80 и `test_store` 22); полный `/api/state` проверялся на функциональную
совместимость, а не на полную производительность сборки.

## Профили: 24 строки на профиль

В таблицах — диапазоны медианы и p95 успешных замеров (`http_ok`, `sqlite_pair_ok`) по двум пачкам;
`busy` — число отказов из 128 в пачках 1/2 и доля из 256; запись — задержка коммитов писателя
(медиана / p95, диапазон пачек). `combined` выполняет тот же SQL, что и панель.

### SYNTHETIC

| Журнал | Запись | Reader (соед./SQL) | busy b1/b2 (доля) | Коммиты b1/b2 | Запись med / p95, мс | HTTP ok med / p95, мс | SQLite ok med / p95, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DELETE | нет | per_query (2/2) | 0/0 (0 %) | 0/0 | — | 20,0–22,3 / 37,6–39,1 | 8,9–9,1 / 18,8–20,8 |
| DELETE | нет | per_request (1/2) | 0/0 (0 %) | 0/0 | — | 16,8–20,5 / 25,8–32,9 | 5,8–6,1 / 12,0–14,1 |
| DELETE | нет | combined (1/1) | 0/0 (0 %) | 0/0 | — | 16,3–20,6 / 24,4–29,2 | 4,5–5,4 / 9,8–10,6 |
| DELETE | есть | per_query (2/2) | 2/3 (1,95 %) | 94/88 | 72,4–83,4 / 121,8–139,9 | 152,3–193,0 / 1150,0–1327,1 | 128,6–173,7 / 1137,4–1320,4 |
| DELETE | есть | per_request (1/2) | 3/6 (3,52 %) | 65/94 | 73,6–88,5 / 130,1–146,6 | 94,4–102,4 / 747,0–1542,9 | 83,7–90,3 / 734,5–1506,7 |
| DELETE | есть | combined (1/1) | 1/3 (1,56 %) | 64/83 | 73,7–81,5 / 117,0–135,1 | 104,4–121,5 / 954,1–1748,4 | 89,4–113,7 / 946,0–1740,8 |
| WAL | нет | per_query (2/2) | 0/0 (0 %) | 0/0 | — | 23,3–24,2 / 35,0–42,7 | 9,8–10,0 / 16,9–22,6 |
| WAL | нет | per_request (1/2) | 0/0 (0 %) | 0/0 | — | 18,9–19,1 / 27,7–34,9 | 6,4–6,4 / 14,0–15,0 |
| WAL | нет | combined (1/1) | 0/0 (0 %) | 0/0 | — | 19,8–22,4 / 37,4–40,8 | 5,1–5,5 / 12,4–14,2 |
| WAL | есть | per_query (2/2) | 0/0 (0 %) | 10/14 | 39,2–44,0 / 91,5–106,3 | 20,5–25,8 / 40,6–52,4 | 8,1–10,5 / 20,1–22,9 |
| WAL | есть | per_request (1/2) | 0/0 (0 %) | 9/15 | 40,1–44,8 / 91,2–100,5 | 18,7–26,3 / 29,6–96,3 | 5,4–5,7 / 14,2–21,6 |
| WAL | есть | combined (1/1) | 0/0 (0 %) | 9/11 | 45,2–61,2 / 69,7–112,9 | 20,9–21,5 / 32,3–43,3 | 4,1–4,9 / 11,1–12,7 |

### SNAPSHOT

| Журнал | Запись | Reader (соед./SQL) | busy b1/b2 (доля) | Коммиты b1/b2 | Запись med / p95, мс | HTTP ok med / p95, мс | SQLite ok med / p95, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DELETE | нет | per_query (2/2) | 0/0 (0 %) | 0/0 | — | 22,3–24,6 / 39,3–49,5 | 9,2–11,6 / 18,9–19,8 |
| DELETE | нет | per_request (1/2) | 0/0 (0 %) | 0/0 | — | 16,2–16,6 / 25,3–34,0 | 5,8–6,1 / 12,1–14,0 |
| DELETE | нет | combined (1/1) | 0/0 (0 %) | 0/0 | — | 16,0–16,7 / 27,8–30,4 | 4,3–4,9 / 9,4–12,4 |
| DELETE | есть | per_query (2/2) | 0/3 (1,17 %) | 98/87 | 74,6–76,0 / 109,1–128,0 | 95,7–168,2 / 1250,2–1455,9 | 85,0–158,0 / 1241,7–1432,9 |
| DELETE | есть | per_request (1/2) | 6/0 (2,34 %) | 85/65 | 70,9–74,0 / 102,1–107,8 | 92,9–105,5 / 845,6–1047,9 | 84,5–89,7 / 838,4–1043,6 |
| DELETE | есть | combined (1/1) | 1/1 (0,78 %) | 91/52 | 71,2–72,8 / 101,5–107,8 | 98,4–109,4 / 364,9–1275,8 | 86,2–106,8 / 330,2–1259,6 |
| WAL | нет | per_query (2/2) | 0/0 (0 %) | 0/0 | — | 23,2–25,3 / 42,5–53,8 | 9,0–10,0 / 17,4–25,9 |
| WAL | нет | per_request (1/2) | 0/0 (0 %) | 0/0 | — | 18,2–19,0 / 29,6–38,5 | 6,2–6,4 / 13,6–15,5 |
| WAL | нет | combined (1/1) | 0/0 (0 %) | 0/0 | — | 16,9–18,6 / 32,7–35,0 | 4,7–4,9 / 12,1–12,6 |
| WAL | есть | per_query (2/2) | 0/0 (0 %) | 14/13 | 32,6–33,6 / 97,0–235,6 | 23,5–27,0 / 55,3–75,4 | 8,4–9,6 / 21,6–23,8 |
| WAL | есть | per_request (1/2) | 0/0 (0 %) | 13/10 | 46,5–55,2 / 75,8–81,3 | 19,8–28,7 / 42,7–77,4 | 5,3–6,0 / 16,0–20,7 |
| WAL | есть | combined (1/1) | 0/0 (0 %) | 9/10 | 43,8–50,6 / 88,2–93,6 | 19,3–22,3 / 39,5–43,4 | 4,7–5,0 / 11,0–12,7 |

Отказы и хвосты `DELETE`+писатель: `busy`-ожидания длятся ~2,0–2,2 с
(`sqlite_pair_busy` med/p95 2009–2104 / 2009–2195 мс); `http_all` (включая `busy`) даёт медианы
92,9–201,5 мс и p95 0,37–2,05 с; `sqlite_pair_busy` p95 2,03–2,20 с. `writer_busy=0` во всех
строках, `fd_delta_after_stop=0` во всех 48 строках. В `WAL`+писатель и без записи `busy=0`;
`writer_latency` в `DELETE`+писатель med 70,9–88,5 мс / p95 101,5–146,6 мс, в `WAL`+писатель med
32,6–61,2 мс / p95 69,7–235,6 мс.

## Режим журнала и владелец

Исходная рабочая база при снятии снимка — **`journal_mode=delete`** (`SOURCE_JOURNAL_MODE=delete`);
копия снимка — **`journal_mode=delete`** (`SNAPSHOT_SCHEMA=PASS version=1 journal_mode=delete` в
обоих профилях). `WAL` выставляется только на **частной копии** стенда и проверяется
(`observed == journal`); исходная база и копия снимка открываются `mode=ro` и не изменяются;
рабочие настройки панели и SQLite остаются прежними. Снимок и его SHA-256 в отчёт не переносились
и удалены после проверки.

## Вывод для двух полей и HTTP-обёртки

- **`combined` (1 соединение / 1 SQL) — самый дешёвый способ в тихих условиях и в `WAL`:** медиана
  SQLite-пары 4,1–5,5 мс против 5,3–6,4 мс у `per_request` и 8,1–11,6 мс у `per_query` (экономия
  ~20–35 % к `per_request` и ~45–55 % к `per_query`); медиана HTTP 16,0–22,4 мс против 16,2–28,7 и
  20,5–27,0 мс. Один SQL вместо двух и одно соединение вместо двух/одного — меньше накладных
  расходов на открытие соединения и второй запрос.
- **`DELETE`+писатель:** все три способа деградируют из-за блокировок: `busy` 0,78–3,52 %,
  p95 успешных SQLite/HTTP 0,33–1.75 с, медианы SQLite 85–174 мс. Доля `busy` ниже у `combined`
  (0,78–1,56 % против 1,17–1,95 % у `per_query` и 2,34–3,52 % у `per_request`); медианы успешных
  замеров у `combined` и `per_request` близки (86–114 против 84–90 мс SQLite; 98–121 против
  93–106 мс HTTP), `per_query` заметно хуже по медиане в части пачек (до 193 мс HTTP). Полностью
  `busy`-пачек нет; `writer_busy=0`; `fd_delta=0`.
- **`WAL`+писатель:** `busy=0` у всех, хвосты ниже, чем в `DELETE`+писатель; `combined` снова
  быстрее по SQLite (4,1–5,0 мс против 5,3–6,0 и 8,1–10,5 мс).
- **Итог:** объединённый SQL панели (`_STATE_META_READ`) читает оба поля одним запросом и одним
  соединением, закрывает соединение сразу после чтения и в тихих/`WAL` условиях даёт лучшую
  медиану SQLite-пары и HTTP-обёртки; под `DELETE`+писатель он сохраняет корректность (0,78–1,56 %
  `busy`, остальные исходы нулевые) и меньшую долю отказов, хотя хвосты остаются высокими у всех
  вариантов. `TARGET` 4/4 подтверждает один SQL, закрытие соединения, свежесть, различие
  отсутствующих ключей и недоступной базы, независимый разбор; `REGRESSION` 371/371 — формат JSON и
  остальные чтения панели сохранены. Стенд измеряет два поля и HTTP-обёртку, а не полную сборку
  `/api/state`.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. `candidate.tar`, `sources.sha256`, `state.snapshot` и
`snapshot.sha256` переданы на отдельном диске только для чтения; после прогона SHA-256 tar и
снимка сверены повторно (`sources.sha256`, `snapshot.sha256` — OK); входы не изменялись. Сеть в
госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 23:28:01 UTC,
`reboot: Power down` примерно через 7,4 с (метки ядра 354,89 → 362,34 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 1,23 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 6 мин 11 с. Логи и JUnit (`SYNTHETIC.log`,
`SNAPSHOT_PROFILE.log`, `TARGET.log`, `TARGET.xml`, `REGRESSION.log`, `REGRESSION.xml`) сохранены
локально. Снимок рабочей базы, его SHA-256 и диски, содержавшие снимок, удалены после проверки; в
отчёт не переносились ни файл базы, ни строки SQL-результатов, ни контрольная сумма снимка — только
факт `SNAPSHOT=PASS`, режимы журнала и агрегированные метрики.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет;
рабочие настройки панели и SQLite не менялись. Для рабочего шлюза — **`APPLY=SKIPPED`**. Снимок и
одноразовые диски/каталоги удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `2a6abf53` добавляет `_STATE_META_READ` и `_state_meta()`: `GET /api/state` читает `pin` и
`zapret2.BUDGET` одним SQL-запросом на одном read-only соединении, сразу закрывает его, разбирает
поля независимо и различает отсутствующие ключи и недоступную базу; `_zapret2_card` получает
готовый `budget` из того же чтения, отдельные представления сохраняют контракт. `TARGET` 4/4;
`LOCK_PROBE` 6/6; `SYNTHETIC` и `SNAPSHOT_PROFILE` по 24 строки, `CLEANUP=PASS`, неожиданных ошибок
нет; в тихих/`WAL` условиях `combined` быстрее `per_request` и `per_query` по SQLite-паре и
HTTP-обёртке, в `DELETE`+писатель — меньшая доля `busy` при высоких хвостах у всех; `REGRESSION`
371/371; гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог приёмки — **`PASS`**.
