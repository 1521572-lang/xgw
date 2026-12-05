# ThinkCentre · дрейф контрольных серий Selective

Окно по карточке дрейфа контроля: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение очереди до 330 с с шагом 1 с, чтение правила до 330 с, четыре снимка и полная выборка
журнала `xgw.service`. Все контракты фазы A прошли, включая новый **`CONTROL_DRIFT_REPLAY=PASS`**
(`test_split_control_reports_drift_independently_of_latency_and_client_outcomes`: контроль
считается по каждой цели по полным сериям A1/A2 с совпадающими адресом, расписанием и размерами
ответов; дрейф p50 — абсолютная разница, делённая на больший p50; порог 35 % включительно даёт
`STABLE`, превышение — `DRIFT`, недостаточные данные — `UNCOMPARABLE` с причиной; сравнение
исходов клиента и расчёт дельт задержки сохраняют собственные результаты).
Пересчёт предыдущего окна: **`ARCHIVE_CONTROL_DRIFT=OBSERVED`** — страница `STABLE` (33.147 %),
CDN `DRIFT` (40.862 %), `control_comparable=false` при пороге 35 %, при этом сравнения целей
`COMPARABLE_CLIENT_TIMES`, а дельты исходов нулевые.

Живое окно оказалось спокойным: за всю активную серию **ни одной перестройки маршрута**
(`WRITE_ATTRIBUTION=no_rule_changes`: 55 строк журнала, 0 записей применения), поэтому
`RECOVERY_PHASES`, `RECOVERY_PROBES`, `RECOVERY_COVERAGE`, `POST_SERIES_PAIRS`,
`SERIES_EXPOSURE` (0 мс) и `REQUEST_OVERLAP` (`no_attributed_intervals`) — `NOT_OBSERVED`.
Зато **`PATH_HOSTFAKESPLIT_MD5=PASS`** (`ROUTE_PRESENT_AT_SAMPLES`, положительные дельты
счётчиков, непрерывная очередь, 4-й снимок `active`) и **`CONTROL_DRIFT` стабилен по обеим
целям**: страница 1.786 %, CDN 0.377 % при пороге 35 %. Единственный отказ — TLS-таймаут
страницы №9, из-за которого её серия неполная: `LATENCY_TARGETS=PARTIAL` (CDN сопоставим),
`LATENCY=UNCOMPARABLE`. `QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, последняя метка
`+326 244` мс). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-CONTROL-DRIFT-THINKCENTRE-2026-12-05`, `c12ea97afe804f2b0d4f4c18a95dd2c365d13357` |
| Кандидат | `55150021280ce022cf71d7d93df92e931695c4a6` |
| Родитель | `9d72b1757098585ddb7ebabaa5b9917d9238b2db` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `50467bac098c05b542e9ca5186bd3535fce502d2b41164f81e42de79a88bbbee` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T14:43Z — 14:55Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (207 passed, 15.82 с) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** |
| `RECOVERY_PROBES_REPLAY` | **PASS** (2/2) |
| `RECOVERY_START_REPLAY` | **PASS** (3/3) |
| `CLIENT_OUTCOMES_REPLAY` | **PASS** |
| `EXPOSURE_SCOPE_REPLAY` | **PASS** (2/2) |
| `OUTCOME_WINDOWS_REPLAY` | **PASS** |
| `OUTCOME_SPREAD_REPLAY` | **PASS** |
| `OUTCOME_PATH_REPLAY` | **PASS** |
| `UNCONFIRMED_OUTCOMES_REPLAY` | **PASS** |
| `ABSENCE_BOUNDS_REPLAY` | **PASS** |
| `BOUNDED_OVERLAP_REPLAY` | **PASS** |
| `FIRST_BYTE_REPLAY` | **PASS** |
| `RECOVERY_CLOCK_REPLAY` | **PASS** (8 вариантов) |
| `FIRST_BYTE_ATTEMPTS_REPLAY` | **PASS** |
| `POST_SERIES_PAIRS_REPLAY` | **PASS** |
| `POST_SERIES_QUEUE_REPLAY` | **PASS** (4/4) |
| `QUEUE_DURATION_REPLAY` | **PASS** (3/3) |
| `CONTROL_DRIFT_REPLAY` | **PASS** (1/1, 2.52 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_CONTROL_DRIFT` | **OBSERVED** |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (`ROUTE_PRESENT_AT_SAMPLES`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 244` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла, 50 строк) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** (в серии; отказ пробы был при допуске — см. C) |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (55 строк журнала, 0 записей применения) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии не было) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `0` мс (0.0 %) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 1.786 %, CDN `STABLE` 0.377 %, `control_comparable=true` (порог 35 %) |
| `LATENCY` | **UNCOMPARABLE** (серия страницы неполная) |
| `LATENCY_TARGETS` | **PARTIAL** (страница `incomplete_series`, CDN `COMPARABLE_CLIENT_TIMES`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+5.0` п.п. TLS, CDN `0.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `c12ea97afe804f2b0d4f4c18a95dd2c365d13357` |
| SHA-256 бандла из карточки | **совпал** (`50467bac…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `55150021` / `9d72b175` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 207 passed за 15.82 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `CONTROL_DRIFT` проверен отдельно и явно:
`test_split_control_reports_drift_independently_of_latency_and_client_outcomes` — **PASS**
за 2.52 с; **`CONTROL_DRIFT_REPLAY=PASS`**. Остальные replay-исходы подтверждены полным
набором из 207 контрактов.

## B. Пересчёт дрейфа контроля (`ARCHIVE_CONTROL_DRIFT`)

`compare-window` на сохранённых трёх сериях предыдущего окна (отчёт `2026-12-05T142900Z`,
`$HOME/zcod/work-queue330/window/out`), **без новых запросов**:

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `result` |
| --- | --- | --- | --- |
| страница | `366.144` / `547.683` | **33.147** | **STABLE** |
| CDN | `241.025` / `407.563` | **40.862** | **DRIFT** |

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Страница | `STABLE` около 33.1 % | **`STABLE`, 33.147 %** |
| CDN | `DRIFT` около 40.9 % | **`DRIFT`, 40.862 %** |
| `control_comparable` при пороге 35 % | `false` | **`false`** |
| Сравнение целей | `COMPARABLE_CLIENT_TIMES` по обеим | **по обеим** |
| Дельты исходов | нулевые | **нулевые** (все `delta_pp` и `delta_by_control_pp` = 0) |
| Общая приёмка задержки | `UNCOMPARABLE` | **`UNCOMPARABLE`** (нестабильный контроль + путь) |

**`ARCHIVE_CONTROL_DRIFT=OBSERVED`** — прошлое окно воспроизведено точно: страница стабильна,
CDN дрейфует, общий `control_comparable=false`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | **2** |
| Попытка 1 | история до `9.0` с `off`/`queue 200` → `15.7` с `preparing/probe_inbound` → `24.5` с `preparing/nfqueue` → **`42.2` с `fallback` (`youtube_page_probe_failed`)**; до `active` не дошла |
| Попытка 2 | `selective/pending` 0.1 с → `selective/off` 9.0 с → `preparing/probe_inbound` 13.1 с → `preparing/nfqueue` 27.9 с → **`active`** (`youtube_transport_ok`) на **38.8 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−8 481.8` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

Отказ штатной пробы при допуске (`youtube_page_probe_failed`, попытка 1) произошёл **до** старта
наблюдателя и клиентской серии, поэтому в `SERVICE_PROBE_FALLBACK` измеренной серии он не
учитывается; вторая попытка допуска прошла штатно.

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 14:43:06 — 14:45:19 | 134.0 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 14:47:22 — 14:51:55 | 273.6 с | 20 попыток / **19 успехов / 1 TLS** | 20 / 20 | да |
| A2 `off` | 14:53:18 — 14:55:31 | 133.6 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за A1,
1 087 693 байта за активную серию (19 ответов), 572 470 байт за A2; CDN — 204 без тела.
Единственный отказ — TLS-таймаут страницы №9 (`112 003…115 040` мс).

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.7 / 4.5 | 183.4 / 1197.3 | 97.5 / 134.3 | 78.7 / 103.3 | 392.4 / 1364.8 |
| A1 | CDN | 1.0 / 6.6 | 181.1 / 244.2 | 52.4 / 266.8 | 0.1 / 0.1 | 233.6 / 455.9 |
| B | страница | 0.7 / 5.3 | 136.6 / 371.8 | 125.7 / 400.7 | 55.7 / 142.2 | 336.4 / 909.1 |
| B | CDN | 1.3 / 4.0 | 124.8 / 233.3 | 48.2 / 52.1 | 0.1 / 1.3 | 175.1 / 280.2 |
| A2 | страница | 2.3 / 6.1 | 205.0 / 295.3 | 91.1 / 115.7 | 77.1 / 118.7 | 399.6 / 462.2 |
| A2 | CDN | 1.0 / 3.3 | 180.3 / 706.7 | 50.0 / 57.1 | 0.1 / 0.2 | 232.7 / 760.8 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№9) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

Таймаут первого байта в этом окне не наблюдался; `timeout_windows` содержит одну запись —
TLS-таймаут страницы №9.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 12.3 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−3 051…+326 244` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+326 243.8` мс, 330 чтений, `rc=0`); попытки и первые четыре снимка сохранили порядок |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 177`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `274 203` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +1 177`, `outgoing +1 173` пакета / `+108 327` байт; фон = 0 |
| Снимки профиля | 4: `−8 502.4`, `−4 210.6`, `−571.4`, `+274 261.9` мс — все `active` (`youtube_transport_ok`) |
| Наблюдатель правила | 330 с; 50 строк, **все `active_with_rule`** (42 сэмпла); первая строка `−8 481.8` мс, конец наблюдения `+321 539.1` мс |

**`ROUTE_OBSERVATION=ROUTE_PRESENT_AT_SAMPLES`**: правило присутствовало во всех чтениях
наблюдателя, отсутствий не зафиксировано. Вместе с положительными дельтами счётчиков, нулевым
фоном, непрерывной очередью и `active` в четвёртом снимке это даёт
**`PATH_HOSTFAKESPLIT_MD5=PASS`** — впервые за последние окна путь подтверждён полностью.

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=55`, `writes=0` между первым и последним чтениями конфигурации |
| `WRITE_ATTRIBUTION` | **`no_rule_changes`** — записей применения в интервале нет |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` / `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пар `after_series` нет) |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** (последнее чтение очереди `+326 244` мс, пар нет) |
| `SERIES_EXPOSURE` | **observed**: длительность `273 199` мс, отсутствие `0` мс (**0.0 %**), интервалов нет, `unpaired_removals=0` |

За всё окно не было ни `daemon_rebuild`, ни `zapret2_route` — естественных перестроек в серии
не случилось, поэтому весь блок восстановления остался `NOT_OBSERVED`, а отсутствие правила
равно нулю во всех границах.

## I. `CONTROL_DRIFT` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `result` |
| --- | --- | --- | --- |
| страница | `392.449` / `399.586` | **1.786** | **STABLE** |
| CDN | `233.590` / `232.709` | **0.377** | **STABLE** |

`control_comparable=true` при пороге `35 %` (включительно); `unstable_targets=[]`.
Адрес, интервал запросов и размеры ответов в A1/A2 совпали (`[57 247]` для страницы, `[0]`
для CDN), поэтому обе цели измерены как `STABLE`, а не `UNCOMPARABLE`. Неполных серий
контроля нет (по 10/10 успехов в каждой половине).

## J. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в измеренной серии естественного отказа штатной пробы не было (отказ `youtube_page_probe_failed` произошёл при попытке допуска №1, до старта наблюдателя и серии) |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` в серии нет, четыре списка попыток пусты |
| `fallback` в журнале | за измеренный интервал не зафиксирован |

## K. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 0 (`no_attributed_intervals`), поэтому `overlap_state=not_observed`,
`intersecting_requests=0`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 20 / 19 / **1** / 0 | 20 / 20 / 0 / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings`: снятие `0`/`0`, возврат `0`/`0`; `attributed_boundaries` пусты.
**`REQUEST_BOUNDARIES=NOT_OBSERVED`** (пересекать было нечего). Строк
`first_byte_timeout_attempts` нет.

## L. `LATENCY_TARGETS` (живое окно)

| Цель | Результат | `delta_ms` (p50 / p95) | `control_drift_ms` | `delta_by_control_ms` |
| --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`: `selective`, TLS №9) | — | — | — |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−57.6` / `−175.7` | `−0.9` / `+305.0` | A1: `−58.5` / `−175.7`; A2: `−57.6` / `−480.7` |

Общий `compare_window=PARTIAL`: контроль стабилен (`CONTROL_DRIFT` по обеим целям `STABLE`,
`control_comparable=true`), путь подтверждён, но серия страницы неполная из-за одного
TLS-таймаута. По прежнему критерию `LATENCY_TARGETS=PARTIAL`, **`LATENCY=UNCOMPARABLE`**.
Дельты — клиентское время.

## M. `CLIENT_OUTCOMES` (живое окно)

| Цель | Результат | A1 отказы | B отказы | A2 отказы | `delta_pp` | `delta_by_control_pp` |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | **1 / 20** (5.0 %) | 0 / 10 | **+5.0 / +5.0 / 0.0** | A1 `+5.0 / +5.0 / 0.0`; A2 `+5.0 / +5.0 / 0.0` |
| CDN | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0 / 0.0 / 0.0` |

Попытки в активной серии: страница 20 (19 успехов, 1 TLS), CDN 20 (20 успехов).
**`CLIENT_OUTCOMES=OBSERVED`** — исходы сопоставимы независимо от дрейфа контроля; в этой
карточке стабильный контроль (`STABLE` по обеим целям) не меняет собственный результат
сравнения исходов.

## N. Реконсиляция, возврат настроек и состояние шлюза

| Проверка | Результат |
| --- | --- |
| Четвёртый снимок | `active` на `+274 261.9` мс → **`RECONCILE=NOT_OBSERVED`** |
| Пятый снимок | не потребовался |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали до и после, `NRestarts=0`) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** (один профиль) |
| Режим / состояние | `off` / `off`, `fresh=true`, `policy_matched=true` |
| Профиль / домены / пробы | `hostfakesplit_md5` / `seqovl`; 10 / 0; ключ совпал с исходным |
| Цепочки `nft` / слушатель | только `forward`, `output`, `pass`, `transit`; `no_listener` |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204`; служба `HEALTHY` (`xgw 0.2.0`) |
| **`PROFILE_RESTORE`** / **`HOST_FIELDS`** | **PASS** / **MATCH** |

## Первое расхождение

Первое расхождение — **при допуске**: попытка №1 завершилась `fallback`
(`youtube_page_probe_failed`) на `42.2` с, и допуск потребовал второй попытки (штатная
`active` на `38.8` с). В измеренной серии отказов пробы нет. Второе расхождение — TLS-таймаут
страницы №9 (`112 003…115 040` мс) при полностью стабильном контроле; из-за него серия
страницы неполная. Остальное совпало с ожиданиями карточки: **`ARCHIVE_CONTROL_DRIFT=OBSERVED`**
(страница `STABLE` 33.147 %, CDN `DRIFT` 40.862 %, `control_comparable=false`), живой контроль
`STABLE` по обеим целям (1.786 % и 0.377 %), путь впервые подтверждён (`PATH_HOSTFAKESPLIT_MD5`
`PASS`).

## Остаток

1. `PATH_HOSTFAKESPLIT_MD5=PASS` получен в окне без перестроек — это подтверждает путь, но не
   проверяет его поведение при снятии правила; блок восстановления в этом ряду `NOT_OBSERVED`.
2. `LATENCY=UNCOMPARABLE` из-за единственного TLS-таймаута страницы №9; CDN-сравнение полное
   и сопоставимое (`delta p50 −57.6` мс).
3. Контроль в живом окне стабилен (`1.786 %` и `0.377 %`), но дрейф прошлого окна (33.1 %/40.9 %)
   воспроизведён архивным пересчётом — это разные окна, и общий вывод о стабильности контроля
   требует повторных стабильных окон.
4. Отказ штатной пробы при первой попытке допуска (`youtube_page_probe_failed`) остаётся
   вне измеренной серии; в `SERVICE_PROBE_FALLBACK` он не учитывается.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `55150021` закреплён (бандл `50467bac…`), база `eff17262` совпала, все контракты
прошли (207), включая **`CONTROL_DRIFT_REPLAY=PASS`** и **`ARCHIVE_CONTROL_DRIFT=OBSERVED`**
(страница `STABLE` 33.147 %, CDN `DRIFT` 40.862 %, `control_comparable=false` при пороге 35 %,
сравнения целей `COMPARABLE_CLIENT_TIMES`, дельты исходов нулевые). Живое окно: перестроек
маршрута не было (`WRITE_ATTRIBUTION=no_rule_changes`), поэтому `RECOVERY_*`,
`POST_SERIES_PAIRS`, `SERIES_EXPOSURE` (0 мс) и `REQUEST_OVERLAP` — `NOT_OBSERVED`; зато
**`CONTROL_DRIFT` стабилен по обеим целям** (1.786 % и 0.377 %) и **`PATH_HOSTFAKESPLIT_MD5=PASS`**
(`ROUTE_PRESENT_AT_SAMPLES`, счётчики `queue sequence +1 177`, `outgoing +1 173` пакета
/ `+108 327` байт, фон 0, очередь непрерывна, 4-й снимок `active`). `QUEUE_DURATION_LIVE=OBSERVED`
(330 чтений, последняя метка `+326 244` мс). Единственный отказ — TLS-таймаут страницы №9:
`CLIENT_OUTCOMES` `+5.0` п.п., `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.
Исходное состояние шлюза возвращено (`off/off`, `fresh`, политика и ключ совпали, слушателя нет,
служба `HEALTHY`).
