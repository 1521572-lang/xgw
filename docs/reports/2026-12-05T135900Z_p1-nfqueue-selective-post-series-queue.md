# ThinkCentre · покрытие очередью перестройки Selective после серии

Окно по карточке покрытия очередью перестройки после серии: наблюдатель применённой
конфигурации запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`,
три серии (10 + 20 + 20 запросов на цель), чтение NFQUEUE с шагом 1 с, **чтение правила до 330 с**,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая новый
**`POST_SERIES_QUEUE_REPLAY=PASS`** — 4 варианта
`test_post_series_queue_coverage_checks_the_recovery_bounds` (непрерывность очереди проверяется
от ранней границы снятия до свежего `active`, либо до поздней границы возврата при отсутствии
`active`; проверены неполное покрытие до снятия, неполное покрытие до `active`, полное покрытие
и случай без `active`). Пересчёт предыдущего окна: **`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`** —
у пары `post_series_pairs` со снятием `+293 591` мс, возвратом `+307 112` мс и `active` `+307 753` мс
получено `queue_coverage.result=END_UNOBSERVED`, `from_ms=293591`, `through_ms=307753`,
последнее подтверждённое чтение `+296 729` мс; данные очереди внутри серии и отсутствие
`8 274` мс совпали с отчётом. В рабочем окне перестроек было три: одна пара пересекает старт
серии (`−2 253` мс, возврат `−155…+4 417` мс, **`attributed_late_log`**, задержка журнала `3` мс),
две точные пары — внутри серии (`+114 992 → +137 216` и `+156 766 → +164 185` мс); суммарное
отсутствие `29 643` мс (**10.85 %**). Пары целиком после серии в этом ряду нет →
`POST_SERIES_PAIRS=NOT_OBSERVED`. Правило отсутствовало в сэмплах наблюдателя
(`ROUTE_RULE_ABSENT_AT_SAMPLE`), поэтому `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Страница дала
3 TLS-таймаута из 20 (вне интервалов отсутствия), CDN — без отказов: `CLIENT_OUTCOMES=OBSERVED`
(страница `+15.0` п.п.), `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`. Исходное состояние
возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-POST-SERIES-QUEUE-THINKCENTRE-2026-12-05`, `59ec0b7b3ed7d909bc3ee05ca55e20591ab72a48` |
| Кандидат | `87c0d5fb7b898658a5f99b88022e9e4767b40601` |
| Родитель | `b550af09ca70ac2da17077bf5dfaa181f8d7ef6f` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `a0cd898cbf010fc92ad78fb95a0270a2d22485693de6caa52e4e345f5be44e2d` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T13:42Z — 13:53Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (203 passed, 14.46 с) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** (включая `…preserve_late_withdrawal_and_post_series_restoration`) |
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
| `POST_SERIES_QUEUE_REPLAY` | **PASS** (4/4, 3.02 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_POST_SERIES_QUEUE` | **OBSERVED** |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`) |
| `QUEUE_READER` | **COMPLETE** (300/300) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `−2 215` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (6/6; одно восстановление — `attributed_late_log`) |
| `LATE_LOG_LIVE` | **OBSERVED** (`restored`, `log_delay_ms=3`) |
| `RECOVERY_PHASES` | **OBSERVED** (2 точные пары + 1 пара с границами) |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет) |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** (в ряду нет пары целиком после серии) |
| `SERIES_EXPOSURE` | **observed**, отсутствие `29 643` мс (10.85 %) |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=4` |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** (страница `incomplete_series`, CDN сопоставим) |
| `CLIENT_OUTCOMES` | **OBSERVED** |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `59ec0b7b3ed7d909bc3ee05ca55e20591ab72a48` |
| SHA-256 бандла из карточки | **совпал** (`a0cd898c…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `87c0d5fb` / `b550af09` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 203 passed за 14.46 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `POST_SERIES_QUEUE` проверен отдельно и явно: 4 варианта
`test_post_series_queue_coverage_checks_the_recovery_bounds` — **PASS** за 3.02 с;
**`POST_SERIES_QUEUE_REPLAY=PASS`**. Остальные replay-исходы подтверждены полным набором
из 203 контрактов.

## B. Пересчёт покрытия очередью (`ARCHIVE_POST_SERIES_QUEUE`)

Пересчёт `xray_config_writes` на сохранённых файлах окна, пересчитанного в разделе B отчёта
`2026-12-05T132900Z`, **без новых запросов**:

| Поле | Значение |
| --- | --- |
| `SAVED_DETAIL` | `$HOME/zcod/work-firstbyteattempts/window/detail/active` |
| `SAVED_SERIES` | `$HOME/zcod/work-firstbyteattempts/window/out/hostfakesplit_md5.json` |
| `SAVED_BOOT_ID` | единственный в записях окна и совпал с текущим (значение приватно) |

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Пара `post_series_pairs` | снятие `+293 591`, возврат `+307 112`, `active` `+307 753` | **одна пара**: `[293 591]`, `[307 112]`, фазы `route_reconcile 298 092` / `active 307 753` |
| `queue_coverage.result` | `END_UNOBSERVED` | **`END_UNOBSERVED`** |
| `queue_coverage.from_ms` / `through_ms` | `293 591` / `307 753` | **`293 591` / `307 753`** |
| Последнее подтверждённое чтение | около `+296 729` мс | **`last_listener_ms=296 729`** (5 сэмплов, `packet_ids=0`, сбросы 0) |
| Последнее чтение правила / конец наблюдения | приводятся | **`316 765` / `321 503`** |
| Данные очереди в пределах серии | совпадают с отчётом | **совпали** |
| Отсутствие правила внутри серии | `8 274` мс | **`8 274` мс** |
| Пара внутри серии | снятие `−3 620`, возврат `+8 274` | **`[−3 620]` / `[+8 274]`**, `within_series` |

**`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`** — покрытие очередью пары после серии подтверждено:
очередь читалась от снятия до `+296 729` мс, а свежий `active` и возврат (`+307 112`/`+307 753` мс)
уже после окончания чтения, поэтому исход `END_UNOBSERVED`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.1 с → `off` 2.3 с → `selective/off` 6.6 с → `preparing/probe_inbound` 13.3 с → `preparing/nfqueue` 17.8 с → **`active`** (`youtube_transport_ok`) на **26.3 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−8 508.6` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 13:42:48 — 13:45:01 | 133.7 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 13:45:39 — 13:50:12 | 273.6 с | 20 попыток / **17 успехов / 3 TLS** | 20 / 20 | да |
| A2 `off` | 13:51:25 — 13:53:39 | 133.6 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за A1,
973 199 байт за активную серию (17 ответов), 572 470 байт за A2; CDN — 204 без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.7 / 2.7 | 181.8 / 492.7 | 116.6 / 185.9 | 74.9 / 91.9 | 397.3 / 666.2 |
| A1 | CDN | 0.7 / 2.2 | 174.4 / 1262.4 | 51.8 / 70.6 | 0.1 / 1.7 | 229.6 / 1333.4 |
| B | страница | 0.8 / 4.0 | 144.0 / 346.3 | 130.9 / 368.6 | 44.2 / 80.2 | 406.8 / 606.7 |
| B | CDN | 0.7 / 3.6 | 128.8 / 219.0 | 47.5 / 50.9 | 0.1 / 0.1 | 178.2 / 271.0 |
| A2 | страница | 0.6 / 7.3 | 189.1 / 347.5 | 93.9 / 140.8 | 77.5 / 176.2 | 372.6 / 524.5 |
| A2 | CDN | 0.9 / 1.3 | 177.9 / 469.1 | 52.2 / 57.1 | 0.1 / 0.2 | 231.5 / 522.3 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | **20 / 3 / 3 / 0** (`curl_exit_28_tls`: №2, №16, №19) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

TLS-таймауты страницы: №2 `14 002…17 065` мс, №16 `210 000…213 064` мс,
№19 `252 000…255 043` мс. Все три — **вне** измеренных интервалов отсутствия
`114 992…137 216` и `156 766…164 185` мс. Таймаутов первого байта в этом окне не было.

## G. Счётчики, очередь и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 11.41 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — 300 сэмплов (шаг 1 с), интервал `−2 502…+296 798` мс |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 030`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `273 768` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +1 030`, `outgoing +1 024` пакета / `+108 196` байт; фон = 0 |
| Снимки профиля | 4: `−8 728.6` active, `−4 091.9` active, `−434.2` **pending `route_reconcile`**, `+274 459.4` active |
| Наблюдатель правила | 330 с; 63 строки (50 `active_with_rule`, 4 `sample`, 8 `route_reconcile`, 1 `end`); первая строка `−8 508.6` мс, конец наблюдения `+321 483.8` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие правила в сэмпле — **`−2 215` мс**
(запись снятия `−2 253` мс), правило вновь прочитано с **`+4 417`** мс (запись восстановления
`+4 417` мс, `attributed_late_log`). Второе снятие — `+115 023` мс (запись `+114 992`),
возврат прочитан `+137 295` (запись `+137 216`); третье — `+156 847` / `+164 273`
(записи `+156 766` / `+164 185`). Положительные дельты счётчиков и непрерывность очереди есть,
но критерий присутствия правила в сэмплах не выполнен → **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`**
для всей серии.

## H. Журнал, атрибуция, `RECOVERY_PHASES`, `POST_SERIES_PAIRS` и `LATE_LOG_LIVE`

Выборка журнала `xgw.service`: `service_rows=104`, `writes=6`. Все изменения **attributed**,
одно восстановление — **`attributed_late_log`**.

| Событие | Запись, мс от старта серии | Вид |
| --- | --- | --- |
| снятие №1 | `−2 253` | `daemon_rebuild`, `api` |
| возврат №1 | `+4 417` (журнал `+4 420`, задержка `3` мс) | `zapret2_route`, `api`, `attributed_late_log` |
| снятие №2 | `+114 992` | `daemon_rebuild`, `api` |
| возврат №2 | `+137 216` | `zapret2_route`, `api` |
| снятие №3 | `+156 766` | `daemon_rebuild`, `api` |
| возврат №3 | `+164 185` | `zapret2_route`, `api` |

| Поле `RECOVERY_PHASES` | Значение |
| --- | --- |
| `pairs` (точные) | **две**: `+114 992 → +137 216` (фазы `route_reconcile +117 682`, `active +138 015`) и `+156 766 → +164 185` (`route_reconcile +158 278`, `active +165 099`) |
| `pairs_with_bounds` | **одна**: снятие `[−2 253]`, `withdrawal_window=before_series`; возврат `[−155, +4 417]`, `restoration_window=within_series`; фазы `route_reconcile −1 189`, `active +5 034` |
| `retained_probes` | для каждой пары — страница/CDN с метками до старта серии (около `−15 100…−14 600` мс) |
| `service_probes` | нет (новых результатов проб внутри пар не было) |

**`LATE_LOG_LIVE=OBSERVED`**: восстановление №1 записано в журнал через **3 мс** после чтения
(`observed +4 417.4` мс, `logged +4 420.4` мс), оба чтения видят одинаковый отпечаток и состояние,
других записей между чтениями нет (`source=zapret2_route`, `method=api`,
`previous_ms=8 354`, `observed_ms=12 926`, `logged_ms=12 929`).

| Поле `POST_SERIES_PAIRS` | Значение |
| --- | --- |
| `state` | **NOT_OBSERVED** — в ряду нет пары, целиком лежащей после конца серии |
| `pairs` | пусто |
| `queue_coverage` | нет (пары нет) |
| Последнее чтение очереди | `+296 798` мс |

**`RECOVERY_COVERAGE=NOT_OBSERVED`**: пары `after_series` нет — все три пары либо целиком
внутри серии, либо начинаются до её старта; четвёртый снимок — `active` на `+274 459.4` мс.
`SERIES_EXPOSURE=observed`: длительность `273 217` мс, точное отсутствие `29 643` мс
(**10.85 %**), интервалы `114 992…137 216` и `156 766…164 185` мс;
`paired_absence_bounds_ms` `min=29 643`, `max=34 060`; `bounded_intervals` —
`possible [0, 4 417]` (гарантированной части нет); `untimed_intervals` `0…4 417` мс;
`unpaired_removals=0`, `absent_at_first_read=false`.
Пара, пересекающая старт серии, есть (`RECOVERY_START_REPLAY` пройден, наблюдалась
`withdrawal_window=before_series`).

## I. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован; фон и активная серия без `probe_failed` |

## J. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 2. `overlap_state=observed`, `intersecting_requests=4`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | **1 / 1 / 0 / 0** (№10, `126 000…126 607` мс) | **3 / 3 / 0 / 0** (№9, №10, №12) |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 18 / 15 / **3** / 0 (TLS №2, №16, №19) | 17 / 17 / 0 / 0 |
| `unmeasured` | **1 / 1 / 0 / 0** (№1, `0…342` мс в `untimed 0…4 417`) | 0 / 0 / 0 / 0 |

`bounded_groups`: `possible` — страница `1 / 1 / 0 / 0` (та же попытка №1), CDN пусто.
`boundary_crossings`: снятие `0`/`0`, возврат `0`/`0`; `attributed_boundaries` —
снятие `[114 992, 156 766]`, возврат `[137 216, 164 185]`. **`REQUEST_BOUNDARIES=NOT_OBSERVED`**
по обеим границам: ни одна попытка границу не пересекла.
Строк `first_byte_timeout_attempts` нет — таймаутов первого байта в этом окне не было,
атрибуция first-byte не требовалась.

## K. `LATENCY_TARGETS` (живое окно)

| Цель | Результат | `delta_ms` (p50 / p95) | `control_drift_ms` | `delta_by_control_ms` |
| --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`: `selective`, 3 TLS-таймаута) | — | — | — |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−53.0` / `−251.3` | `+1.9` / `−811.1` | A1: `−51.4` / `−1062.4`; A2: `−53.3` / `−251.3` |

Общий `compare_window=PARTIAL`; `control_comparable=true` (относительный дрейф контрольных
половин: страница 6.2 %, CDN 0.8 %). Страница неполная из-за трёх TLS-таймаутов →
`LATENCY_TARGETS=PARTIAL`, **`LATENCY=UNCOMPARABLE`**. Дельты — клиентское время.

## L. `CLIENT_OUTCOMES` (живое окно)

| Цель | Результат | A1 отказы | B отказы | A2 отказы | `delta_pp` (отказ / TLS / first-byte) | `delta_by_control_pp` |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | **3 / 20** (15.0 %) | 0 / 10 | **+15.0 / +15.0 / 0.0** | A1 `+15.0 / +15.0 / 0.0`; A2 `+15.0 / +15.0 / 0.0` |
| CDN | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0 / 0.0 / 0.0` |

Попытки в активной серии: страница 20 (17 успехов, 3 TLS), CDN 20 (20 успехов).
**`CLIENT_OUTCOMES=OBSERVED`** — обе цели сопоставимы, набор адресов совпал во всех сериях.

## M. Реконсиляция и общее состояние

| Проверка | Результат |
| --- | --- |
| Четвёртый снимок | `active` на `+274 459.4` мс → **`RECONCILE=NOT_OBSERVED`** (третий снимок был `pending route_reconcile` на `−434.2` мс) |
| Пятый снимок | не потребовался |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали до и после, `NRestarts=0`, идентификаторы вызовов те же) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** (один профиль) |
| Итог `LATENCY` | **`UNCOMPARABLE`** (серия страницы неполная, несмотря на сопоставимые контроли) |

## N. Возврат настроек и состояние шлюза

| Поле | Значение |
| --- | --- |
| Режим / состояние | `off` / `off` |
| Свежесть и политика | `fresh=true`, `policy_matched=true` |
| Выбранный / применённый профиль | `hostfakesplit_md5` / `seqovl` (исходные) |
| Домены / пробы | 10 / 0 |
| Ключ конфигурации | совпал с исходным |
| Цепочки `nft` | только `forward`, `output`, `pass`, `transit`; `zapret2_queue` отсутствует |
| Слушатель NFQUEUE | нет (`no_listener`) |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204` |
| Служба | `HEALTHY`, `xgw 0.2.0` |
| **`PROFILE_RESTORE`** | **PASS** |
| **`HOST_FIELDS`** | **MATCH** |

## Первое расхождение

Первое наблюдаемое расхождение — **правило отсутствует в сэмплах наблюдателя** уже с `−2 215` мс
(снятие записано на `−2 253` мс), правило возвращается только на `+4 417` мс, причём это
восстановление попало в журнал с задержкой `3` мс (`attributed_late_log`). Из-за отсутствия
правила в сэмплах получен `ROUTE_RULE_ABSENT_AT_SAMPLE`, и путь профиля остаётся `UNCONFIRMED`
при положительных дельтах счётчиков и непрерывной очереди. Второе расхождение — 3 TLS-таймаута
страницы из 20 (№2, №16, №19, все вне измеренных интервалов отсутствия), из-за чего серия
страницы неполная. В архивном пересчёте расхождений нет — `ARCHIVE_POST_SERIES_QUEUE=OBSERVED`.

## Остаток

1. В рабочем окне пары целиком после серии не было: все три перестройки попали в серию или
   пересекли её старт, поэтому `POST_SERIES_PAIRS=NOT_OBSERVED`, а покрытие очередью пары после
   серии подтверждено только архивным пересчётом (`END_UNOBSERVED`).
2. `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`: критерий присутствия правила в сэмплах не выполнен,
   хотя счётчики и очередь согласованы.
3. `LATE_LOG_LIVE=OBSERVED` опирается на единственную запись с задержкой `3` мс; для остальных
   пар журнал и чтения сходятся без задержки.
4. Причины трёх TLS-таймаутов страницы не установлены; все они вне интервалов отсутствия,
   CDN и остальные 17 попыток успешны.
5. `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE` — серия страницы неполная; CDN сопоставим.
6. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `87c0d5fb` закреплён (бандл `a0cd898c…`), база `eff17262` совпала, все контракты
прошли (203), включая **`POST_SERIES_QUEUE_REPLAY=PASS`** (4 варианта проверки покрытия очередью)
и **`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`**: у пары после серии (`+293 591` → `+307 112`,
`active +307 753`) получено `queue_coverage.result=END_UNOBSERVED`, `from_ms=293 591`,
`through_ms=307 753`, последнее чтение очереди `+296 729` — очередь заканчивается раньше возврата;
внутри серии `−3 620` / `+8 274`, отсутствие `8 274` мс. Живое окно: три перестройки
(`−2 253 → +4 417` с `attributed_late_log` и задержкой 3 мс; `+114 992 → +137 216`;
`+156 766 → +164 185`), отсутствие `29 643` мс (10.85 %), `POST_SERIES_PAIRS=NOT_OBSERVED`,
`LATE_LOG_LIVE=OBSERVED`, `RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`; правило отсутствовало
в сэмплах → `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`; 3 TLS-таймаута страницы (вне интервалов) дали
`CLIENT_OUTCOMES` `+15.0` п.п., `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.
Исходное состояние шлюза возвращено (`off/off`, `fresh`, политика и ключ совпали, слушателя нет,
служба `HEALTHY`).
