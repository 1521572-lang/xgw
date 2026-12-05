# ThinkCentre · готовность клиентских данных по целям Selective

Окно по карточке готовности клиентских замеров: наблюдатель применённой конфигурации
запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии
(10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила до 330 с,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая новый
**`LATENCY_READINESS_REPLAY=PASS`** (`test_split_control_reports_drift_independently_of_latency_and_client_outcomes`:
признак готовности по цели требует полных сопоставимых клиентских замеров и стабильного контроля;
признак по окну — выполнения этих условий по обеим целям).
Пересчёт двух архивных окон: **`ARCHIVE_LATENCY_READINESS=OBSERVED`** — в окне с дрейфом CDN
`client_latency_ready=false` при `page=true, cdn=false` (CDN-дрейф 40.862 %), в окне со стабильным
контролем `client_latency_ready=false` при `page=false, cdn=true` (неполная серия страницы,
дельта p50 CDN `−57.6` мс при `control_comparable=true`).

Живое окно оказалось первым, где клиентские данные готовы по обеим целям:
**`LATENCY_READINESS` `READY`** (`client_latency_ready=true`, страница и CDN), контроль `STABLE`
по обеим целям (0.472 % и 11.075 %), сравнения целей `COMPARABLE_CLIENT_TIMES`, отказов нет вовсе.
Поэтому **`LATENCY=OBSERVED`** — но подтверждение рабочего пути указывается отдельно:
`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` (`ROUTE_RULE_ABSENT_AT_SAMPLE` на `+79 819` мс), так что
клиентская приёмка задержки пройдена, а причинная привязка к пути Selective — нет.
В серии было четыре перестройки: две точные пары внутри, одна пара с границами и одна пара
целиком после серии — последняя покрыта очередью (`queue_coverage.result=CONTINUOUS`).
`QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, последняя метка `+326 616` мс),
`POST_SERIES_PAIRS=OBSERVED`, `LATE_LOG_LIVE=OBSERVED` (задержка журнала 2 мс).
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-LATENCY-READINESS-THINKCENTRE-2026-12-05`, `425ee5219090c185f7628995f951f67adcebc4ab` |
| Кандидат | `b85f223f36f4a241be575e3a344cbdf9e95229d3` |
| Родитель | `55150021280ce022cf71d7d93df92e931695c4a6` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `8e7cf48f51e105cf34cf86f56a7ca7bce0043e40c6b25de4950465093959325b` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T15:12Z — 15:24Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (207 passed, 12.94 с) |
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
| `CONTROL_DRIFT_REPLAY` | **PASS** (1/1) |
| `LATENCY_READINESS_REPLAY` | **PASS** (1/1, 2.48 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_LATENCY_READINESS` | **OBSERVED** (оба архивных окна) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`, `+79 819` мс) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 616` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `+79 819` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (8/8; одно снятие — `attributed_late_log`) |
| `LATE_LOG_LIVE` | **OBSERVED** (задержка `2` мс) |
| `RECOVERY_PHASES` | **OBSERVED** (2 точные пары + 1 пара с границами) |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` в `pairs_with_bounds` нет — она в `POST_SERIES_PAIRS`) |
| `POST_SERIES_PAIRS` | **OBSERVED** — `queue_coverage.result=CONTINUOUS`, `from_ms=295 076`, `through_ms=315 261`, `last_listener_ms=315 612` |
| `SERIES_EXPOSURE` | **observed**, точное отсутствие `38 874` мс (14.23 %) |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=6` |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 0.472 %, CDN `STABLE` 11.075 %, `control_comparable=true` |
| **`LATENCY_READINESS`** | **READY** — `client_latency_ready=true`; обе цели готовы (контроль `STABLE` + `COMPARABLE_CLIENT_TIMES`) |
| **`LATENCY`** | **OBSERVED** (клиентские данные; путь отдельно `UNCONFIRMED`) |
| `LATENCY_TARGETS` | **COMPARABLE_CLIENT_TIMES** (обе цели) |
| `CLIENT_OUTCOMES` | **OBSERVED** (отказов нет) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `425ee5219090c185f7628995f951f67adcebc4ab` |
| SHA-256 бандла из карточки | **совпал** (`8e7cf48f…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `b85f223f` / `55150021` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 207 passed за 12.94 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `LATENCY_READINESS` проверен отдельно и явно:
`test_split_control_reports_drift_independently_of_latency_and_client_outcomes` — **PASS**
за 2.48 с (три случая: полные серии + дрейф CDN; полные серии + стабильный контроль обеих целей;
стабильный контроль и неполная серия страницы). **`LATENCY_READINESS_REPLAY=PASS`**.

## B. Пересчёт готовности по двум окнам (`ARCHIVE_LATENCY_READINESS`)

`compare-window` на сохранённых сериях двух окон отчёта `2026-12-05T150300Z`, **без новых
запросов**; `SAVED_LATENCY_WINDOW` — `$HOME/zcod/work-queue330/window/out` (окно с дрейфом CDN)
и `$HOME/zcod/work-controldrift/window/out` (окно со стабильным контролем и TLS-таймаутом
страницы).

| Поле | Окно с дрейфом CDN | Окно со стабильным контролем |
| --- | --- | --- |
| `client_latency_ready` | **false** | **false** |
| `client_latency_ready_by_target` | **`page=true, cdn=false`** | **`page=false, cdn=true`** |
| Контроль | CDN `DRIFT` **40.862 %**, страница `STABLE` 33.147 % | обе цели `STABLE` (0.377 % и 1.786 %) |
| `control_comparable` | **false** (порог 35 %) | **true** |
| Сравнение целей | обе `COMPARABLE_CLIENT_TIMES` | страница `PARTIAL` (`incomplete_series`, TLS №9), CDN `COMPARABLE_CLIENT_TIMES` |
| Дельты исходов | нулевые | страница `+5.0` п.п. TLS, CDN `0.0` |
| Дельта p50 CDN | `−63.2` мс (справочно) | `−57.597` мс (совпало с карточкой) |

**`ARCHIVE_LATENCY_READINESS=OBSERVED`** — оба окна воспроизведены: готовность по цели не
совпадает между окнами именно из-за разных причин (дрейф CDN в первом, неполная серия страницы
во втором), а признаки по цели считаются независимо.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.1 с → `off` 2.3 с → `selective/off` 4.4 с → `preparing/probe_inbound` 10.7 с → `preparing/nfqueue` 31.9 с → **`active`** (`youtube_transport_ok`) на **40.5 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−8 662.6` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 15:12:48 — 15:15:01 | 133.7 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 15:15:53 — 15:20:26 | 273.7 с | 20 / 20 | 20 / 20 | да |
| A2 `off` | 15:21:55 — 15:24:09 | 134.8 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за A1,
1 144 940 байт за активную серию (20 ответов), 572 470 байт за A2; CDN — 204 без тела.
**Отказов и таймаутов нет ни в одной серии** — `timeout_windows` пуст, полные серии по обеим целям.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.8 / 4.6 | 168.8 / 207.5 | 94.0 / 98.1 | 79.0 / 92.2 | 353.2 / 382.6 |
| A1 | CDN | 0.8 / 1.3 | 176.3 / 1266.9 | 51.7 / 56.6 | 0.1 / 3.8 | 228.2 / 1319.1 |
| B | страница | 0.9 / 3.8 | 143.1 / 390.4 | 110.7 / 156.0 | 65.4 / 156.1 | 340.3 / 583.9 |
| B | CDN | 0.6 / 2.9 | 119.0 / 206.7 | 49.8 / 56.0 | 0.1 / 0.2 | 170.9 / 263.8 |
| A2 | страница | 1.0 / 3.0 | 172.6 / 533.5 | 92.6 / 102.1 | 75.6 / 107.4 | 351.6 / 737.8 |
| A2 | CDN | 1.0 / 4.6 | 185.3 / 1234.2 | 54.8 / 338.9 | 0.1 / 6.5 | 256.7 / 1283.9 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

Таймаутов первого байта и TLS в этом окне нет; строк `first_byte_timeout_attempts` нет.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 20.48 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 666…+326 616` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+326 616.3` мс, 330 чтений, `rc=0`); попытки и первые четыре снимка сохранили порядок |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 749`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `273 575` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +1 749`, `outgoing +1 681` пакет / `+416 455` байт; фон = 0 |
| Снимки профиля | 4: `−8 485.0`, `−4 086.9`, `−594.3`, `+274 736.0` мс — все `active` |
| Наблюдатель правила | 330 с; 57 строк; первая строка `−8 662.6` мс, конец наблюдения `+321 430.1` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие правила в сэмпле — **`+79 819` мс**
(запись снятия `+79 805`); далее возврат `+105 477` (запись `+105 402`), снятие `+121 486`
(запись `+121 474`), возврат `+134 833` (запись `+134 751`), снятие `+248 078`
(`attributed_late_log`, задержка 2 мс), возврат `+268 326` (запись `+268 276`), снятие
`+295 156` (запись `+295 076`) и возврат `+314 435` (запись `+314 403`).
Положительные дельты счётчиков и непрерывность очереди есть, но критерий присутствия правила
в сэмплах не выполнен → **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`** для всей серии.
**`LATENCY` при этом `OBSERVED`** — клиентская приёмка не требует подтверждения пути, но
утверждение о причинной роли Selective остаётся неподтверждённым.

## H. Журнал, атрибуция, `RECOVERY_PHASES`, `POST_SERIES_PAIRS` и `LATE_LOG_LIVE`

Выборка журнала `xgw.service`: `service_rows=174`, `writes=8`. Все изменения **attributed**,
одно снятие — **`attributed_late_log`**.

| Событие | Запись, мс от старта серии | Вид |
| --- | --- | --- |
| снятие №1 | `+79 805` | `daemon_rebuild`, `api` |
| возврат №1 | `+105 402` | `zapret2_route`, `api` |
| снятие №2 | `+121 474` | `daemon_rebuild`, `api` |
| возврат №2 | `+134 751` | `zapret2_route`, `api` |
| снятие №3 | `+248 077` (журнал `+248 079`, задержка `2` мс) | `daemon_rebuild`, `api`, `attributed_late_log` |
| возврат №3 | `+268 276` | `zapret2_route`, `api` |
| снятие №4 | `+295 076` | `daemon_rebuild`, `api` |
| возврат №4 | `+314 403` | `zapret2_route`, `api` |

| Поле `RECOVERY_PHASES` | Значение |
| --- | --- |
| `pairs` (точные) | **две**: `+79 805 → +105 402` (фазы `route_reconcile +81 540`, `active +106 198`) и `+121 474 → +134 751` (`route_reconcile +124 119`, `active +135 460`) |
| `pairs_with_bounds` | **одна**: снятие `[246 940, 248 077]`, возврат `[268 276]`, `restoration_window=within_series`; фазы `route_reconcile +249 100`, `active +270 070` |
| `retained_probes` | страница/CDN до старта серии (`−15 363…−14 680` мс) и `+171 687…+172 494` мс для пары с границами |
| `service_probes` | нет |

| Поле `POST_SERIES_PAIRS` | Значение |
| --- | --- |
| `state` | **OBSERVED** — одна пара целиком после серии |
| Границы | снятие `[295 076]`, возврат `[314 403]`, `withdrawal_window=after_series`, `restoration_window=after_series` |
| Фазы | `route_reconcile_ms=+295 972`, `active_ms=+315 261` |
| `queue_coverage` | **`result=CONTINUOUS`**, `from_ms=295 076`, `through_ms=315 261`, `last_listener_ms=315 612`, `samples=22`, `packet_ids=451`, сбросы 0 |
| Последнее чтение правила / конец наблюдения | `+317 396` / `+321 430` мс |
| Чтение очереди | 330 чтений, последняя метка `+326 616` мс — покрывает возврат и `active` |

**`LATE_LOG_LIVE=OBSERVED`**: снятие №3 записано в журнал через **2 мс** после чтения
(`series_observed_ms=248 077.4`, `series_logged_ms=248 079.4`), оба чтения видят одинаковый
отпечаток и состояние, других записей между чтениями нет (`source=daemon_rebuild`, `method=api`).
**`RECOVERY_COVERAGE=NOT_OBSERVED`**: пары `after_series` в `pairs_with_bounds` нет — она вынесена
в `POST_SERIES_PAIRS`; четвёртый снимок `active` на `+274 736.0` мс.
`SERIES_EXPOSURE=observed`: длительность `273 247` мс, точное отсутствие `38 874` мс
(**14.23 %**), интервалы `79 805…105 402` и `121 474…134 751` мс;
`paired_absence_bounds_ms` `min=59 073`, `max=60 210`; `bounded_intervals` — гарантированный
`[248 077, 268 276]`, возможный `[246 940, 268 276]`; `untimed_intervals` `246 940…268 326` мс;
`unpaired_removals=0`.

## I. `CONTROL_DRIFT` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `result` |
| --- | --- | --- | --- |
| страница | `353.246` / `351.577` | **0.472** | **STABLE** |
| CDN | `228.234` / `256.659` | **11.075** | **STABLE** |

`control_comparable=true` при пороге `35 %`; `unstable_targets=[]`. Адрес, интервал запросов
и размеры ответов в A1/A2 совпали (`[57 247]` и `[0]`), дрейф измерен корректно.

## J. `LATENCY_READINESS` (живое окно)

| Цель | Контроль | Клиентские замеры | Готовность |
| --- | --- | --- | --- |
| страница | `STABLE` (0.472 %) | `COMPARABLE_CLIENT_TIMES` (p50 `−11.3` мс) | **`true`** |
| CDN | `STABLE` (11.075 %) | `COMPARABLE_CLIENT_TIMES` (p50 `−71.0` мс) | **`true`** |

`client_latency_ready=true`, `client_latency_ready_by_target={"page": true, "cdn": true}`,
`not_ready_targets=[]`. Условия выполнены: полные сопоставимые клиентские серии по обеим целям
и стабильный контроль по обеим. Подтверждение рабочего пути указывается отдельно —
`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`, поэтому готовность описывает клиентские данные, а не
причинную роль Selective.

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован; фон и активная серия без `probe_failed` |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 2. `overlap_state=observed`, `intersecting_requests=6`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | **3 / 3 / 0 / 0** | **3 / 3 / 0 / 0** |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 15 / 15 / 0 / 0 | 16 / 16 / 0 / 0 |
| `unmeasured` | **2 / 2 / 0 / 0** | **1 / 1 / 0 / 0** |

`bounded_groups.inside`: страница `2 / 2 / 0 / 0`, CDN `1 / 1 / 0 / 0` (гарантированный интервал
`248 077…268 276` мс); `bounded_groups.possible` пуст. `boundary_crossings`: снятие `0`/`0`,
возврат `0`/`0`; `attributed_boundaries` — снятие `[79 805, 121 474]`, возврат `[105 402,
134 751, 268 276]`. **`REQUEST_BOUNDARIES=NOT_OBSERVED`** по обеим границам; ни одна попытка
границу не пересекла. Строк `first_byte_timeout_attempts` нет.

## M. `LATENCY_TARGETS` и `LATENCY` (живое окно)

| Цель | Результат | `delta_ms` (p50 / p95) | `control_drift_ms` | `delta_by_control_ms` |
| --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_TIMES** | `−11.3` / `+201.3` | `−1.7` / `+355.2` | A1: `−12.9` / `+201.3`; A2: `−11.3` / `−154.0` |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−71.0` / `−1020.1` | `+28.4` / `−35.2` | A1: `−57.3` / `−1055.3`; A2: `−85.8` / `−1020.1` |

Общий `compare_window=COMPARABLE_CLIENT_TIMES`; `control_comparable=true`; путь `off` подтверждён
крайними сериями → **`LATENCY=OBSERVED`** (клиентская приёмка). Ограничение: путь Selective
не подтверждён (`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`), поэтому вывод о задержке относится к
клиентскому измерению без причинной привязки к профилю.

## N. `CLIENT_OUTCOMES` (живое окно)

| Цель | Результат | A1 отказы | B отказы | A2 отказы | `delta_pp` | `delta_by_control_pp` |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0` |
| CDN | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0` |

Попытки в активной серии: страница 20 (20 успехов), CDN 20 (20 успехов).
**`CLIENT_OUTCOMES=OBSERVED`** — обе цели сопоставимы, отказов нет.

## O. Реконсиляция, возврат настроек и состояние шлюза

| Проверка | Результат |
| --- | --- |
| Четвёртый снимок | `active` на `+274 736.0` мс → **`RECONCILE=NOT_OBSERVED`** |
| Пятый снимок | не потребовался |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали до и после, `NRestarts=0`) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** (один профиль) |
| Режим / состояние | `off` / `off`, `fresh=true`, `policy_matched=true` |
| Профиль / домены / пробы | `hostfakesplit_md5` / `seqovl`; 10 / 0; ключ совпал с исходным |
| Цепочки `nft` / слушатель | только `forward`, `output`, `pass`, `transit`; `no_listener` |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204`; служба `HEALTHY` (`xgw 0.2.0`) |
| **`PROFILE_RESTORE`** / **`HOST_FIELDS`** | **PASS** / **MATCH** |

## Первое расхождение

Первое расхождение — **правило отсутствует в сэмпле наблюдателя** уже на `+79 819` мс
(запись снятия `+79 805`), и всего за серию было **четыре** перестройки; поэтому путь
`UNCONFIRMED`, хотя клиентские данные полные. Второе — **`LATENCY=OBSERVED` впервые**:
обе цели дали полные сопоставимые серии (`COMPARABLE_CLIENT_TIMES`), контроль `STABLE`
(0.472 % и 11.075 %), отказов нет, готовность `READY` по обеим целям. Числовых ожиданий для
живой серии карточка не задаёт; в архивном пересчёте расхождений нет —
`ARCHIVE_LATENCY_READINESS=OBSERVED`.

## Остаток

1. `LATENCY_READINESS=READY` по обеим целям — но путь Selective остаётся `UNCONFIRMED`
   (четыре перестройки, правило отсутствовало в сэмплах); причинный вывод требует отдельного
   подтверждённого пути.
2. `RECOVERY_COVERAGE=NOT_OBSERVED`: пара после серии вынесена в `POST_SERIES_PAIRS` и покрыта
   очередью (`CONTINUOUS`), но в `pairs_with_bounds` пары `after_series` нет.
3. Одно снятие попало в журнал с задержкой `2` мс (`attributed_late_log`) — окно атрибуции
   узкое, но подтверждено обоими чтениями.
4. `A2` завершилась за 20.48 с (медленнее обычных 11–13 с), контроль при этом стабилен; на выводы
   не влияет.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `b85f223f` закреплён (бандл `8e7cf48f…`), база `eff17262` совпала, все контракты
прошли (207), включая **`LATENCY_READINESS_REPLAY=PASS`** и пересчёт
**`ARCHIVE_LATENCY_READINESS=OBSERVED`** (окно с дрейфом: `page=true, cdn=false`; окно со
стабильным контролем: `page=false, cdn=true`). Живое окно — первое с готовыми клиентскими
данными по обеим целям: **`LATENCY_READINESS` `READY`**, `CONTROL_DRIFT` `STABLE`
(0.472 % и 11.075 %), **`LATENCY=OBSERVED`**, `LATENCY_TARGETS=COMPARABLE_CLIENT_TIMES`,
`CLIENT_OUTCOMES=OBSERVED` (0 отказов). Четыре перестройки: две точные пары внутри,
одна с границами (`+246 940…248 077 → +268 276`), одна после серии (`+295 076 → +314 403`,
`active +315 261`) с `queue_coverage.result=CONTINUOUS` (`last_listener 315 612`, 22 сэмпла);
`QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 616` мс), `LATE_LOG_LIVE=OBSERVED`
(задержка 2 мс). Путь `UNCONFIRMED` (`ROUTE_RULE_ABSENT_AT_SAMPLE`, `+79 819` мс) — приводится
отдельно от клиентской приёмки. Исходное состояние шлюза возвращено (`off/off`, `fresh`,
политика и ключ совпали, слушателя нет, служба `HEALTHY`).
