# ThinkCentre · чтение NFQUEUE после клиентской серии Selective

Окно по карточке удлинённого чтения NFQUEUE: наблюдатель применённой конфигурации запускается
до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов
на цель), **чтение очереди до 330 с с шагом 1 с**, чтение правила до 330 с, четыре снимка и полная
выборка журнала `xgw.service`. Все контракты фазы A прошли, включая новый
**`QUEUE_DURATION_REPLAY=PASS`** — 3 варианта
`test_queue_only_duration_limit_applies_to_the_read_interval` (330 с с шагом 1 с принимаются
и дают 330 чтений; 331 с отклоняется; для шага 50 мс предел 120 с сохраняется).
Пересчёт предыдущего окна: **`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`** (`queue_coverage.result=
END_UNOBSERVED`, `from_ms=293 591`, `through_ms=307 753`, последнее чтение `+296 729` мс).
Главное этого прогона — **`QUEUE_DURATION_LIVE=OBSERVED`**: чтение очереди вышло за `+300 000` мс
(330 сэмплов, последняя метка `+326 974` мс), и благодаря этому впервые в живом окне
**`POST_SERIES_PAIRS=OBSERVED`**: пара после серии (снятие `+275 340…277 470`, возврат
`+301 781`, `active +302 475` мс) имеет `queue_coverage.result=CONTINUOUS` — очередь непрерывна
от снятия до свежего `active`. Внутри серии — две точные пары и одна пара с границами;
суммарное точное отсутствие `43 340` мс (**15.86 %**). Два снятия попали в журнал с задержкой
6 и 14 мс (`attributed_late_log`) → `LATE_LOG_LIVE=OBSERVED`. Отказов клиента нет,
`LATENCY_TARGETS=COMPARABLE_CLIENT_TIMES` по обеим целям, но контрольные половины разошлись
сильнее порога → `LATENCY=UNCOMPARABLE`. Путь профиля остался `UNCONFIRMED`
(`ROUTE_RULE_ABSENT_AT_SAMPLE`). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-QUEUE-330-THINKCENTRE-2026-12-05`, `aaedbbf04791c299e708ad19a9b45fb6564a839e` |
| Кандидат | `9d72b1757098585ddb7ebabaa5b9917d9238b2db` |
| Родитель | `87c0d5fb7b898658a5f99b88022e9e4767b40601` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `0da9c41860ad900b4cba20d7ea95359dfb5fba317069ac2c2bfe3e277a6eeeae` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T14:13Z — 14:24Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (206 passed, 14.17 с) |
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
| `POST_SERIES_QUEUE_REPLAY` | **PASS** (4/4) |
| `QUEUE_DURATION_REPLAY` | **PASS** (3/3, 2.43 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_POST_SERIES_QUEUE` | **OBSERVED** |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 974` мс > 300 000 мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `+125 264` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (8/8; два снятия — `attributed_late_log`) |
| `LATE_LOG_LIVE` | **OBSERVED** (задержки `6` и `14` мс) |
| `RECOVERY_PHASES` | **OBSERVED** (2 точные пары + 1 пара с границами) |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` в `pairs_with_bounds` нет; пара после серии вынесена в `POST_SERIES_PAIRS`) |
| `POST_SERIES_PAIRS` | **OBSERVED** — `queue_coverage.result=CONTINUOUS`, `from_ms=275 340`, `through_ms=302 475`, `last_listener_ms=302 948` |
| `SERIES_EXPOSURE` | **observed**, точное отсутствие `43 340` мс (15.86 %) |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=7` |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `LATENCY` | **UNCOMPARABLE** (контрольные половины разошлись: 33.1 % / 40.9 %) |
| `LATENCY_TARGETS` | **COMPARABLE_CLIENT_TIMES** (обе цели) |
| `CLIENT_OUTCOMES` | **OBSERVED** (отказов нет) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `aaedbbf04791c299e708ad19a9b45fb6564a839e` |
| SHA-256 бандла из карточки | **совпал** (`0da9c418…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `9d72b175` / `87c0d5fb` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 206 passed за 14.17 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `QUEUE_DURATION` проверен отдельно и явно: 3 варианта
`test_queue_only_duration_limit_applies_to_the_read_interval` — **PASS** за 2.43 с.
Ограничения в закреплённом дереве: `MAX_SLOW_QUEUE_SECONDS=330` для шага 1 с,
`MAX_QUEUE_SECONDS=120` для шага 50 мс. **`QUEUE_DURATION_REPLAY=PASS`**.
Остальные replay-исходы подтверждены полным набором из 206 контрактов.

## B. Пересчёт покрытия очередью (`ARCHIVE_POST_SERIES_QUEUE`)

Пересчёт `xray_config_writes` на сохранённых файлах окна из раздела B отчёта
`2026-12-05T135900Z`, **без новых запросов**:

| Поле | Значение |
| --- | --- |
| `SAVED_DETAIL` | `$HOME/zcod/work-firstbyteattempts/window/detail/active` |
| `SAVED_SERIES` | `$HOME/zcod/work-firstbyteattempts/window/out/hostfakesplit_md5.json` |
| `SAVED_BOOT_ID` | единственный в записях окна и совпал с текущим (значение приватно) |

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Пара `post_series_pairs` | `+293 591` → `+307 112`, `active +307 753` | **совпало** |
| `queue_coverage.result` | `END_UNOBSERVED` | **`END_UNOBSERVED`** |
| `from_ms` / `through_ms` | `293 591` / `307 753` | **`293 591` / `307 753`** |
| Последнее подтверждённое чтение | около `+296 729` мс | **`last_listener_ms=296 729`** (5 сэмплов) |
| Последнее чтение правила / конец наблюдения | приводятся | **`316 765` / `321 503`** |
| Данные очереди в пределах серии | совпадают с отчётом | **совпали** |
| Отсутствие правила внутри серии | `8 274` мс | **`8 274` мс** |

**`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`** — в прошлом окне 300 с чтения действительно
заканчивались до возврата (`END_UNOBSERVED`), что и стало мотивом удлинения до 330 с.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.1 с → `off` 4.5 с → `selective/off` 6.6 с → `preparing/probe_inbound` 13.0 с → `preparing/nfqueue` 19.4 с → **`active`** (`youtube_transport_ok`) на **26.1 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−7 843.0` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 14:13:10 — 14:15:23 | 133.8 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 14:15:59 — 14:20:32 | 273.6 с | 20 / 20 | 20 / 20 | да |
| A2 `off` | 14:21:54 — 14:24:07 | 133.7 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за A1,
1 144 940 байт за активную серию (20 ответов), 572 470 байт за A2; CDN — 204 без тела.
Отказов и таймаутов в этом окне нет ни в одной серии.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.8 / 3.0 | 181.0 / 222.9 | 100.5 / 142.8 | 76.8 / 120.5 | 366.1 / 468.4 |
| A1 | CDN | 0.8 / 6.4 | 182.7 / 264.1 | 54.7 / 108.3 | 0.1 / 3.0 | 241.0 / 319.0 |
| B | страница | 0.7 / 3.8 | 155.2 / 244.8 | 123.6 / 367.9 | 70.8 / 124.4 | 373.2 / 564.6 |
| B | CDN | 0.8 / 4.4 | 144.0 / 208.1 | 49.6 / 54.0 | 0.1 / 0.8 | 194.6 / 271.3 |
| A2 | страница | 1.3 / 8.5 | 236.8 / 663.2 | 99.3 / 129.7 | 135.1 / 470.4 | 547.7 / 918.1 |
| A2 | CDN | 1.2 / 2.3 | 226.4 / 1265.9 | 56.4 / 350.4 | 0.1 / 0.2 | 407.6 / 1323.5 |

A2 оказалась заметно медленнее A1 (страница `p50` 547.7 против 366.1 мс, CDN 407.6 против
241.0 мс) — это и дало расхождение контрольных половин.

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

Таймаутов первого байта и TLS-таймаутов в этом окне нет; `timeout_windows` пуст.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 12.73 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 396…+326 974` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+326 974.1` мс, 330 чтений, `rc=0`); клиентские попытки (40 окон, `lag ≤ 4` мс) и первые четыре снимка сохранили прежний порядок |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +948`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `273 918` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +948`, `outgoing +942` пакета / `+94 937` байт; фон = 0 |
| Снимки профиля | 4: `−7 869.3` active, `−3 629.8` active, `−416.5` active, `+274 929.7` active |
| Наблюдатель правила | 330 с; 54 строки; первая строка `−7 843.0` мс, конец наблюдения `+322 205.7` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие правила в сэмпле — **`+125 264` мс**
(границы записи `[123 624, 125 264]` мс, `attributed_late_log`), правило вновь прочитано
`+144 928` мс (запись возврата `+144 858`). Далее: снятие `+188 176` / возврат `+211 664`;
снятие `+234 648` / возврат `+254 486`; снятие `+277 470` (границы `[275 340, 277 470]`) /
возврат `+301 862` (запись `+301 781`). Положительные дельты счётчиков и непрерывность очереди
есть, но критерий присутствия правила в сэмплах не выполнен →
**`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`** для всей серии.

## H. Журнал, атрибуция, `RECOVERY_PHASES`, `POST_SERIES_PAIRS` и `LATE_LOG_LIVE`

Выборка журнала `xgw.service`: `service_rows=178`, `writes=8`. Все изменения **attributed**,
два снятия — **`attributed_late_log`**.

| Событие | Запись, мс от старта серии | Вид |
| --- | --- | --- |
| снятие №1 | `[123 624, 125 264]` | `daemon_rebuild`, `api`, `attributed_late_log` (`+6` мс) |
| возврат №1 | `+144 858` | `zapret2_route`, `api` |
| снятие №2 | `+188 133` | `daemon_rebuild`, `api` |
| возврат №2 | `+211 645` | `zapret2_route`, `api` |
| снятие №3 | `+234 630` | `daemon_rebuild`, `api` |
| возврат №3 | `+254 458` | `zapret2_route`, `api` |
| снятие №4 | `[275 340, 277 470]` | `daemon_rebuild`, `api`, `attributed_late_log` (`+14` мс) |
| возврат №4 | `+301 781` | `zapret2_route`, `api` |

| Поле `RECOVERY_PHASES` | Значение |
| --- | --- |
| `pairs` (точные) | **две**: `+188 133 → +211 645` (фазы `route_reconcile +190 825`, `active +212 388`) и `+234 630 → +254 458` (`route_reconcile +235 582`, `active +255 326`) |
| `pairs_with_bounds` | **одна**: снятие `[123 624, 125 264]`, возврат `[+144 858]`, `restoration_window=within_series`; фазы `route_reconcile +126 289`, `active +145 660` |
| `retained_probes` | для пар — страница/CDN с метками около `−14 200…−13 600` мс (и `+182 593…+183 151` для последней) |
| `service_probes` | нет |

| Поле `POST_SERIES_PAIRS` | Значение |
| --- | --- |
| `state` | **OBSERVED** — ровно одна пара целиком после конца серии |
| Границы | снятие `[275 340, 277 470]` мс, возврат `[+301 781]` мс, `withdrawal_window=after_series`, `restoration_window=after_series` |
| Фазы | `route_reconcile_ms=+281 121`, `active_ms=+302 475` |
| `queue_coverage` | **`result=CONTINUOUS`**, `from_ms=275 340`, `through_ms=302 475`, `last_listener_ms=302 948`, `samples=29`, `packet_ids=1`, сбросы 0 |
| Последнее чтение правила / конец наблюдения | `+321 402` / `+322 206` мс |
| Чтение очереди | 330 чтений, последняя метка `+326 974` мс — **покрывает** возврат и `active` |

**`LATE_LOG_LIVE=OBSERVED`**: два снятия попали в журнал с задержкой — `+125 264` мс
(записано через `6` мс, `logged +125 270`) и `+277 470` мс (через `14` мс, `logged +277 484`);
в обоих случаях оба чтения видят одинаковый отпечаток и состояние, других записей между
чтениями нет (`source=daemon_rebuild`, `method=api`).

**`RECOVERY_COVERAGE=NOT_OBSERVED`**: пары `after_series` в `pairs_with_bounds` нет — пара после
серии вынесена в `POST_SERIES_PAIRS` (её покрытие очередью подтверждено), а все пары
`pairs_with_bounds` завершаются внутри серии (`restoration_window=within_series`); четвёртый
снимок — `active` на `+274 929.7` мс. `SERIES_EXPOSURE=observed`: длительность `273 198` мс,
точное отсутствие `43 340` мс (**15.86 %**), интервалы `188 133…211 645` и `234 630…254 458` мс;
`paired_absence_bounds_ms` `min=62 934`, `max=64 574`; `bounded_intervals` —
гарантированный `[125 264, 144 858]`, возможный `[123 624, 144 858]`;
`untimed_intervals` `123 624…144 928` мс; `unpaired_removals=0`.

## I. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован; фон и активная серия без `probe_failed` |

## J. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 2. `overlap_state=observed`, `intersecting_requests=7`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | **4 / 4 / 0 / 0** | **3 / 3 / 0 / 0** |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 14 / 14 / 0 / 0 | 16 / 16 / 0 / 0 |
| `unmeasured` | **2 / 2 / 0 / 0** | **1 / 1 / 0 / 0** |

`bounded_groups.inside`: страница `2 / 2 / 0 / 0`, CDN `1 / 1 / 0 / 0` (гарантированный интервал
`125 264…144 858` мс); `bounded_groups.possible` пуст. `boundary_crossings`: снятие `0`/`0`,
возврат `0`/`0`; `attributed_boundaries` — снятие `[188 133, 234 630]`, возврат `[144 858,
211 645, 254 458]`. **`REQUEST_BOUNDARIES=NOT_OBSERVED`** по обеим границам.
Строк `first_byte_timeout_attempts` нет — таймаутов первого байта не было.

## K. `LATENCY_TARGETS` (живое окно)

| Цель | Результат | `delta_ms` (p50 / p95) | `control_drift_ms` | `delta_by_control_ms` |
| --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_TIMES** | `−56.9` / `−250.0` | `+181.5` / `+449.8` | A1: `+7.1` / `+96.3`; A2: `−174.5` / `−353.5` |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−63.2` / `−1043.9` | `+166.5` / `+1004.5` | A1: `−46.4` / `−47.7`; A2: `−212.9` / `−1052.2` |

Общий `compare_window=COMPARABLE_CLIENT_TIMES`; оба сравнения целей полные. Однако
`control_comparable=false`: относительный дрейф контрольных половин — страница **33.1 %**,
CDN **40.9 %** (порог 35 %), A2 заметно медленнее A1. По прежнему критерию (`compare_control`
сопоставим, контрольные половины сопоставимы, путь `off` подтверждён) общий
**`LATENCY=UNCOMPARABLE`** — дельты B к контролю приведены, но опираться на них как на
устойчивую оценку нельзя. Дельты — клиентское время.

## L. `CLIENT_OUTCOMES` (живое окно)

| Цель | Результат | A1 отказы | B отказы | A2 отказы | `delta_pp` | `delta_by_control_pp` |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0` |
| CDN | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0` |

Попытки в активной серии: страница 20 (20 успехов), CDN 20 (20 успехов).
**`CLIENT_OUTCOMES=OBSERVED`** — обе цели сопоставимы, отказов нет, набор адресов совпал.

## M. Реконсиляция и общее состояние

| Проверка | Результат |
| --- | --- |
| Четвёртый снимок | `active` на `+274 929.7` мс → **`RECONCILE=NOT_OBSERVED`** |
| Пятый снимок | не потребовался |
| Ожидание пятого снимка | ограничено первыми 300 с чтения очереди (карточка); не понадобилось |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали до и после, `NRestarts=0`, идентификаторы вызовов те же) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** (один профиль) |
| Итог `LATENCY` | **`UNCOMPARABLE`** (контрольные половины разошлись сильнее порога, несмотря на полные сравнения целей) |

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

Первое наблюдаемое расхождение — **правило отсутствует в сэмплах наблюдателя** уже с
`+125 264` мс (границы записи `[123 624, 125 264]` мс, `attributed_late_log` с задержкой `6` мс).
Из-за этого получен `ROUTE_RULE_ABSENT_AT_SAMPLE`, и путь профиля остаётся `UNCONFIRMED` при
положительных дельтах счётчиков и непрерывной очереди. Главное расхождение в поведении службы —
**четыре** естественные перестройки за одну серию (в предыдущих окнах было 2–3), две из них
со снятием, записанным в журнал с задержкой (`6` и `14` мс). Клиентских отказов нет вообще,
поэтому `LATENCY_TARGETS` полный, но контрольные половины разошлись (A2 медленнее A1 на 33–41 %),
что и оставляет `LATENCY=UNCOMPARABLE`. В архивном пересчёте расхождений нет —
`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`.

## Остаток

1. `QUEUE_DURATION_LIVE=OBSERVED` и `POST_SERIES_PAIRS=OBSERVED` с `queue_coverage=CONTINUOUS`:
   удлинение чтения до 330 с впервые покрыло возврат после серии в живом окне; но это один ряд,
   и пара после серии здесь одна.
2. `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`: правило отсутствовало в сэмплах (четыре перестройки),
   хотя счётчики и очередь согласованы.
3. `RECOVERY_COVERAGE=NOT_OBSERVED`: в `pairs_with_bounds` нет пары `after_series` (она вынесена
   в `POST_SERIES_PAIRS`); восстановление после серии подтверждено именно там.
4. `LATENCY=UNCOMPARABLE` из-за дрейфа контроля (33.1 % / 40.9 %), хотя пообеим целям сравнение
   полное (`COMPARABLE_CLIENT_TIMES`). Причины дрейфа (нагрузка на шлюзе в A2) не разделялись.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `9d72b175` закреплён (бандл `0da9c418…`), база `eff17262` совпала, все контракты
прошли (206), включая **`QUEUE_DURATION_REPLAY=PASS`** (330 с/1 с принимаются, 331 с
отклоняется, 50 мс/120 с сохраняются) и **`ARCHIVE_POST_SERIES_QUEUE=OBSERVED`**
(`END_UNOBSERVED`, `from 293 591`, `through 307 753`, очередь `+296 729` до возврата).
Живое окно: **`QUEUE_DURATION_LIVE=OBSERVED`** — 330 чтений, последняя метка `+326 974` мс,
и **`POST_SERIES_PAIRS=OBSERVED`** с `queue_coverage.result=CONTINUOUS`
(`from 275 340`, `through 302 475`, `last_listener 302 948`, 29 сэмплов без сбросов);
внутри серии две точные пары и одна с границами, точное отсутствие `43 340` мс (15.86 %);
`LATE_LOG_LIVE=OBSERVED` (задержки 6 и 14 мс), `RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`;
путь `UNCONFIRMED` (`ROUTE_RULE_ABSENT_AT_SAMPLE`); отказов клиента нет, `CLIENT_OUTCOMES`
`OBSERVED`, `LATENCY_TARGETS=COMPARABLE_CLIENT_TIMES`, `LATENCY=UNCOMPARABLE` из-за дрейфа
контроля. Исходное состояние шлюза возвращено (`off/off`, `fresh`, политика и ключ совпали,
слушателя нет, служба `HEALTHY`).
