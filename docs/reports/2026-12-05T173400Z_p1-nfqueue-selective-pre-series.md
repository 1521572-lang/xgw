# ThinkCentre · проверка снимков перед клиентской серией Selective

Окно по карточке проверки снимков перед клиентской серией: наблюдатель применённой конфигурации
запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии
(10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила до 330 с,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая новый
**`PRE_SERIES_REPLAY=PASS`** — 4 варианта `test_before_series_cli_checks_the_three_active_snapshots`:
три последовательных снимка `active` с совпадающей идентичностью и доступными полями допуска
дают `READY`; при третьем `pending`, обратном порядке меток и изменившейся идентичности команда
возвращает код 1 и соответствующий исход.

Пересчёт по двум окнам: **`ARCHIVE_PRE_SERIES=OBSERVED`** — первый файл (три снимка окна с
`pending/route_reconcile` на третьем) даёт **код 1**, `SNAPSHOT_UNCONFIRMED`, **`snapshot=3`**,
**`reason="expected_active"`**; второй (рабочее окно, где снимки прошли проверку) — **код 0**,
**`READY`**. В живом окне проверка перед серией прошла: **`PRE_SERIES=READY`** (код 0), первые
три снимка были `active` с одинаковой идентичностью. Путь подтверждён
(`PATH_HOSTFAKESPLIT_MD5=PASS`), перестроек маршрута в серии не было (`no_rule_changes`:
63 строки журнала, 0 записей применения), поэтому блок восстановления и пересечений
`NOT_OBSERVED`. В этом окне два TLS-таймаута CDN и один страницы оставили **обе** серии
неполными: `LATENCY_READINESS` `false` по обеим целям, **`LATENCY` и `PROFILE_LATENCY`** —
`UNCOMPARABLE` с единственной причиной `client_latency_not_ready` (путь подтверждён).
Контроль стабилен (7.523 % и 4.975 %), `COMPARE_COMMANDS_LIVE=MATCH`,
`QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+327 395` мс). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-PRE-SERIES-THINKCENTRE-2026-12-05`, `38ea9a7b603d3b852d0af9fb7cd84565b0c0d69a` |
| Кандидат | `b8cf41d40624ab9afb975e520f570bd65c5f38fb` |
| Родитель | `31d2cea561756359c9e4dd6852d8c3d138209d81` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `99e6e76e9661e5a94275b68c1eb26635f13dbf8331c51aea5be79bb5ca4cd34f` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T17:13Z — 17:25Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal`, `selective_tls_queue --before-series` (первые три снимка) |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (227 passed, 21.15 с) |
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
| `CONTROL_DRIFT_REPLAY` | **PASS** |
| `LATENCY_READINESS_REPLAY` | **PASS** |
| `PROFILE_LATENCY_REPLAY` | **PASS** |
| `COMPARE_COMMANDS_REPLAY` | **PASS** |
| `SNAPSHOT_REASON_REPLAY` | **PASS** |
| `PRE_SERIES_REPLAY` | **PASS** (4/4, 5.18 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_PRE_SERIES` | **OBSERVED** (окно с `pending` — код 1, `snapshot=3`, `expected_active`; рабочее окно — код 0, `READY`) |
| `WINDOW` | **COMPLETED** |
| **`PRE_SERIES`** | **READY** (код 0; первые три снимка `active`, идентичность совпала) |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (`ROUTE_PRESENT_AT_SAMPLES`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+327 395` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла, 52 строки) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (63 строки журнала, 0 записей применения) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии не было) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `0` мс (0.0 %) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 7.523 %, CDN `STABLE` 4.975 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — обе цели `false` (неполные серии: TLS CDN ×2, TLS страницы ×1) |
| **`LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — тот же блокер; `selective_path_unconfirmed` отсутствует (путь подтверждён) |
| `LATENCY_TARGETS` | **PARTIAL** (обе цели `incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+5.0` п.п. TLS, CDN `+10.0` п.п. TLS) |
| `COMPARE_COMMANDS_LIVE` | **MATCH** |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `38ea9a7b603d3b852d0af9fb7cd84565b0c0d69a` |
| SHA-256 бандла из карточки | **совпал** (`99e6e76e…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `b8cf41d4` / `31d2cea5` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 227 passed за 21.15 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `PRE_SERIES` проверен отдельно и явно: 4 варианта
`test_before_series_cli_checks_the_three_active_snapshots` — **PASS** за 5.18 с;
**`PRE_SERIES_REPLAY=PASS`**.

## B. Сверка допуска по архивным снимкам (`ARCHIVE_PRE_SERIES`)

`head -n 3` из сохранённых `path.jsonl` двух окон отчёта `2026-12-05T165800Z` и запуск
`selective_tls_queue --before-series`, **без новых запросов**:

| Окно | Источник трёх снимков | Код | Исход |
| --- | --- | --- | --- |
| С третьим `pending` | `$HOME/zcod/work-comparecommands/window/detail/active/path.jsonl` | **1** | **`SNAPSHOT_UNCONFIRMED`**, `snapshot=3`, `reason="expected_active"` |
| Рабочее окно | `$HOME/zcod/work-snapshotreason/window/detail/active/path.jsonl` | **0** | **`READY`** |

**`ARCHIVE_PRE_SERIES=OBSERVED`** — обе ветки воспроизведены: третий `pending` даёт код 1 с
номером и причиной, три `active` — `READY` с кодом 0. Сверено с опубликованными наблюдениями
пути: в первом окне третий снимок был `pending/route_reconcile`, во втором — все три `active`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Проверка перед серией | **`PRE_SERIES=READY`**, код 0: первые три снимка `active` (`youtube_transport_ok`), идентичность (поколение/`worker_invocation`) совпала, поля допуска (метка, очередь, счётчики) доступны |
| Попыток допуска | 1 |
| История допуска | `selective/pending` 0.4 с → `off` 2.9 с → `selective/pending` 7.9 с → `selective/off` 10.2 с → `preparing/probe_inbound` 18.0 с → `preparing/nfqueue` 31.2 с → **`active`** на **53.1 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−10 118.1` мс** относительно старта серии; правило присутствовало |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 17:13:26 — 17:15:39 | 133.9 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 17:16:51 — 17:21:27 | 276.5 с | 20 попыток / **19 успехов / 1 TLS** | 20 попыток / **18 успехов / 2 TLS** | да |
| A2 `off` | 17:22:44 — 17:24:58 | 133.9 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 7 мс. Объём: страница 572 470 байт за A1,
1 087 693 байта за активную серию (19 ответов), 572 470 байт за A2; CDN — 204 без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 1.2 / 3.5 | 232.4 / 378.8 | 108.0 / 191.6 | 106.5 / 177.6 | 459.3 / 659.9 |
| A1 | CDN | 1.1 / 3.5 | 243.9 / 454.6 | 64.7 / 75.8 | 0.1 / 2.7 | 312.6 / 519.4 |
| B | страница | 0.8 / 3.9 | 205.6 / 350.6 | 121.5 / 175.9 | 53.3 / 626.7 | 422.6 / 1035.3 |
| B | CDN | 0.7 / 7.9 | 180.1 / 290.2 | 57.4 / 307.3 | 0.1 / 1.6 | 240.4 / 491.7 |
| A2 | страница | 0.8 / 3.8 | 262.8 / 404.7 | 117.3 / 161.0 | 111.2 / 157.2 | 496.6 / 589.9 |
| A2 | CDN | 2.0 / 4.4 | 250.7 / 527.9 | 75.3 / 86.6 | 0.2 / 7.8 | 329.0 / 617.2 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№13) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / **2** / **2** / 0 (№12, №20) | 10 / 0 / 0 / 0 |

TLS-таймауты: CDN №12 `161 000…164 078` мс, страница №13 `168 001…171 063` мс,
CDN №20 `273 000…276 078` мс. Таймаутов первого байта нет; строк
`first_byte_timeout_attempts` нет.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 14.02 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 225…+327 395` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+327 395.3` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 277 сэмплов, `packet_ids +1 155`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `276 308` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +1 157`, `outgoing +1 157` пакетов / `+100 637` байт; фон = 0 |
| Снимки профиля | 4: `−9 916.8`, `−4 305.4`, `−446.6`, `+278 590.6` мс — все `active` |
| Наблюдатель правила | 330 с; 52 строки, все `active_with_rule` (42 сэмпла); первая строка `−10 118.1` мс, конец наблюдения `+319 894.7` мс |

**`ROUTE_OBSERVATION=ROUTE_PRESENT_AT_SAMPLES`**, отсутствий правила нет; положительные дельты
счётчиков, нулевой фон, непрерывная очередь и `active` в четвёртом снимке дают
**`PATH_HOSTFAKESPLIT_MD5=PASS`**. `PROFILE_PATH_RESULT=COUNTERS_OBSERVED` — все снимки прошли
проверку; четвёртый снимок `active` на `+278 590.6` мс → **`RECONCILE=NOT_OBSERVED`**.

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=63`, `writes=0` |
| `WRITE_ATTRIBUTION` | **`no_rule_changes`** — записей применения нет |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` / `RECOVERY_PROBES` / `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** (последнее чтение очереди `+327 395` мс) |
| `SERIES_EXPOSURE` | **observed**: длительность `276 078` мс, отсутствие `0` мс (**0.0 %**), `unpaired_removals=0` |

## I. `CONTROL_DRIFT` и `LATENCY_READINESS` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `CONTROL_DRIFT` | Клиентские замеры | `LATENCY_READINESS` |
| --- | --- | --- | --- | --- | --- |
| страница | `459.251` / `496.613` | **7.523** | **STABLE** | `PARTIAL` (`incomplete_series`, TLS №13) | **`false`** (`client_times_incomplete_series`) |
| CDN | `312.588` / `328.952` | **4.975** | **STABLE** | `PARTIAL` (`incomplete_series`, TLS №12/№20) | **`false`** (`client_times_incomplete_series`) |

`control_comparable=true` при пороге `35 %`; `client_latency_ready=false`,
`client_latency_ready_by_target={"page": false, "cdn": false}`, `not_ready_targets=["page", "cdn"]`.

## J. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |

Оба исхода закрыты только клиентским блокером: путь Selective подтверждён, поэтому
`selective_path_unconfirmed` отсутствует. Причина — три TLS-таймаута (CDN ×2, страница ×1);
интервалов отсутствия правила в окне не было. **`COMPARE_COMMANDS_LIVE=MATCH`**.

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет |
| `fallback` в журнале | не зафиксирован |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 0 (`no_attributed_intervals`): `overlap_state=not_observed`,
`intersecting_requests=0`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 20 / 19 / **1** / 0 | 20 / 18 / **2** / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings` пусты; **`REQUEST_BOUNDARIES=NOT_OBSERVED`** (пересекать было нечего).

## M. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `CLIENT_OUTCOMES` | `delta_pp` |
| --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`) | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0 / +5.0 / 0.0` (отказ / TLS / first-byte) |
| CDN | **PARTIAL** (`incomplete_series`) | **COMPARABLE_CLIENT_OUTCOMES** | `+10.0 / +10.0 / 0.0` |

Общий `compare_window=PARTIAL`; `CLIENT_OUTCOMES=OBSERVED`, `LATENCY_TARGETS=PARTIAL`,
дельты — клиентское время.

## N. Возврат настроек и состояние шлюза

| Проверка | Результат |
| --- | --- |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали до и после, `NRestarts=0`) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** (один профиль) |
| Режим / состояние | `off` / `off`, `fresh=true`, `policy_matched=true` |
| Профиль / домены / пробы | `hostfakesplit_md5` / `seqovl`; 10 / 0; ключ совпал с исходным |
| Цепочки `nft` / слушатель | только `forward`, `output`, `pass`, `transit`; `no_listener` |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204`; служба `HEALTHY` (`xgw 0.2.0`) |
| **`PROFILE_RESTORE`** / **`HOST_FIELDS`** | **PASS** / **MATCH** |

## Первое расхождение

Первое расхождение — **три TLS-таймаута** (CDN №12 и №20, страница №13): обе серии целей
неполные, поэтому `LATENCY_READINESS` `false` по обеим целям и `LATENCY`/`PROFILE_LATENCY`
`UNCOMPARABLE` только из-за `client_latency_not_ready` — при подтверждённом пути
(`PATH_HOSTFAKESPLIT_MD5=PASS`) и стабильном контроле (7.523 % и 4.975 %). Второе — в живом окне
проверка перед серией прошла (`PRE_SERIES=READY`, код 0), поэтому ветка с `SNAPSHOT_UNCONFIRMED`
в живом окне не наблюдалась; она воспроизведена архивом (`snapshot=3`, `expected_active`, код 1).
В архивном пересчёте расхождений нет — `ARCHIVE_PRE_SERIES=OBSERVED`.

## Остаток

1. Обе цели не готовы из-за TLS-таймаутов (CDN 2, страница 1); при этом путь подтверждён и
   контроль стабилен — «чистый» случай блокера `client_latency_not_ready` для обеих целей.
2. Перестроек маршрута в серии не было (`no_rule_changes`), поэтому `RECOVERY_*`,
   `POST_SERIES_PAIRS` и `SERIES_EXPOSURE` — `NOT_OBSERVED` (отсутствие 0 мс).
3. `PRE_SERIES` в живом окне дал `READY`; отрицательная ветка (третий `pending`) подтверждена
   только архивом.
4. `QUEUE_DURATION_LIVE=OBSERVED`: 330 чтений, `+327 395` мс; непрерывность 277 сэмплов
   (`packet_ids +1 155`, сбросы 0).
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `b8cf41d4` закреплён (бандл `99e6e76e…`), база `eff17262` совпала, все контракты
прошли (227), включая **`PRE_SERIES_REPLAY=PASS`** (4 варианта) и пересчёт
**`ARCHIVE_PRE_SERIES=OBSERVED`** (окно с третьим `pending`: код 1, `SNAPSHOT_UNCONFIRMED`,
`snapshot=3`, `expected_active`; рабочее окно: код 0, `READY`). Живое окно:
**`PRE_SERIES=READY`** (первые три снимка `active`), оба пути подтверждены
(`PATH_OFF=CONFIRMED_NO_PATH`, `PATH_HOSTFAKESPLIT_MD5=PASS`), контроль стабилен
(7.523 % и 4.975 %), `COMPARE_COMMANDS_LIVE=MATCH`, `QUEUE_DURATION_LIVE=OBSERVED`
(330 чтений, `+327 395` мс). Три TLS-таймаута оставили обе серии неполными:
`LATENCY_READINESS` `false` по обеим целям, **`LATENCY=UNCOMPARABLE`** и
**`PROFILE_LATENCY=UNCOMPARABLE`** с единственным блокером `client_latency_not_ready`;
`CLIENT_OUTCOMES=OBSERVED` (страница `+5.0` п.п., CDN `+10.0` п.п. TLS),
`LATENCY_TARGETS=PARTIAL`. Перестроек не было (`no_rule_changes`), блок восстановления
`NOT_OBSERVED`. Исходное состояние шлюза возвращено (`off/off`, `fresh`, политика и ключ
совпали, слушателя нет, служба `HEALTHY`).
