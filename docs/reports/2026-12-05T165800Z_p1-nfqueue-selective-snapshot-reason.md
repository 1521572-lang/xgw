# ThinkCentre · причина неподтверждённого снимка Selective

Окно по карточке причины неподтверждённого снимка: наблюдатель применённой конфигурации
запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии
(10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила до 330 с,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая новый
**`SNAPSHOT_REASON_REPLAY=PASS`** — 5 вариантов
`test_profile_path_reports_failed_snapshot_without_host_details` (снимки нумеруются с единицы;
проверены отсутствие счётчика правила или очереди, выключенная метка допуска, отсутствующее
число байтов и состояние вместо ожидаемого `active`; вывод содержит номер снимка и стабильную
причину, без деталей хоста). Пересчёт предыдущего окна: **`ARCHIVE_SNAPSHOT_REASON=OBSERVED`** —
вызов `selective_tls_queue --profile-path` на сохранённых снимках вернул
`SNAPSHOT_UNCONFIRMED` с **`snapshot=3`** и **`reason="expected_active"`**: третий снимок имел
состояние `pending`/`route_reconcile` вместо `active`; четвёртый (по нумерации драйвера) был
`pending` на `+275 389.2` мс, пятый — `active` на `+283 482.1` мс, что согласуется с возвратом
правила `+277 484` мс и свежим `active` наблюдателя `+279 334` мс.

В живом окне проверка пути прошла без неподтверждённых снимков: **`PATH_HOSTFAKESPLIT_MD5=PASS`**
(`ROUTE_PRESENT_AT_SAMPLES`), `PROFILE_PATH_RESULT=COUNTERS_OBSERVED`, четвёртый снимок `active`
на `+276 482.8` мс (`RECONCILE=NOT_OBSERVED`). Перестроек маршрута в серии не было
(`no_rule_changes`: 58 строк журнала, 0 записей применения), поэтому блок восстановления
и пересечений `NOT_OBSERVED`. Один TLS-таймаут страницы (№9) оставил её серию неполной:
`LATENCY_READINESS` `false` по странице, `true` по CDN; **`LATENCY` и `PROFILE_LATENCY`** —
`UNCOMPARABLE` с единственной причиной `client_latency_not_ready` (путь подтверждён, поэтому
`selective_path_unconfirmed` нет). Контроль стабилен по обеим целям (8.253 % и 2.514 %),
`COMPARE_COMMANDS_LIVE=MATCH`, `QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 444` мс).
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-SNAPSHOT-REASON-THINKCENTRE-2026-12-05`, `1342ceb8f07f2c8addd9d412e1defbcf795508ad` |
| Кандидат | `31d2cea561756359c9e4dd6852d8c3d138209d81` |
| Родитель | `d23bd7fdb6e3b23d932820f172f8d9f9c462dd7e` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `4a3b5aae7122c2cd51b0174199bc9000dccdd095f86bfb57d0547f5a7790e7fd` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T16:43Z — 16:55Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (223 passed, 22.26 с) |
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
| `SNAPSHOT_REASON_REPLAY` | **PASS** (5/5, 3.24 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_SNAPSHOT_REASON` | **OBSERVED** (`snapshot=3`, `reason="expected_active"`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (`ROUTE_PRESENT_AT_SAMPLES`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 444` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла, 51 строка) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (58 строк журнала, 0 записей применения) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии не было) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `0` мс (0.0 %) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 8.253 %, CDN `STABLE` 2.514 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — страница `false` (неполная серия), CDN `true` |
| **`LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — тот же блокер; `selective_path_unconfirmed` отсутствует (путь подтверждён) |
| `LATENCY_TARGETS` | **PARTIAL** (страница `incomplete_series`, CDN `COMPARABLE_CLIENT_TIMES`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+5.0` п.п. TLS, CDN `0.0`) |
| `COMPARE_COMMANDS_LIVE` | **MATCH** (обе команды сравнения на сериях окна дали одинаковый результат) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `1342ceb8f07f2c8addd9d412e1defbcf795508ad` |
| SHA-256 бандла из карточки | **совпал** (`4a3b5aae…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `31d2cea5` / `d23bd7fd` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 223 passed за 22.26 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `SNAPSHOT_REASON` проверен отдельно и явно: 5 вариантов
`test_profile_path_reports_failed_snapshot_without_host_details` — **PASS** за 3.24 с;
**`SNAPSHOT_REASON_REPLAY=PASS`**.

## B. Причина неподтверждённого снимка (`ARCHIVE_SNAPSHOT_REASON`)

Вызов `selective_tls_queue --profile-path` на сохранённых файлах предыдущего окна (отчёт
`2026-12-05T163400Z`, `$HOME/zcod/work-comparecommands/window/detail/active/path.jsonl`,
`queue.jsonl`, `out/hostfakesplit_md5.json`), **без новых запросов**:

~~~text
{"result": "SNAPSHOT_UNCONFIRMED", "snapshot": 3, "reason": "expected_active"}
~~~

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Исход | `SNAPSHOT_UNCONFIRMED` | **`SNAPSHOT_UNCONFIRMED`** |
| Номер снимка | 1…4 | **`3`** |
| Причина | совпадает с состоянием или отсутствующим полем снимка | **`expected_active`**: третий снимок имел состояние `pending/route_reconcile` вместо `active` |
| Четвёртый снимок окна | `pending/route_reconcile` на `+275 389.2` мс | **подтверждён** (в сохранённых снимках) |
| Пятый снимок окна | `active` на `+283 482.1` мс | **подтверждён** |
| Возврат правила | `+277 484` мс | **совпадает** с отчётом окна |
| Свежий `active` наблюдателя | `+279 334` мс | **совпадает** с отчётом окна |

**`ARCHIVE_SNAPSHOT_REASON=OBSERVED`** — причина теперь указывается явно: номер снимка и
стабильная причина без деталей хоста (только `expected_active`, без адресов/идентификаторов).

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.1 с → `off` 5.2 с → `selective/pending` 7.6 с → `selective/off` 9.7 с → `preparing/probe_inbound` 14.2 с → `preparing/nfqueue` 25.0 с → **`active`** (`youtube_transport_ok`) на **50.1 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−11 121.5` мс** относительно старта серии; правило **присутствовало** |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 16:43:48 — 16:46:01 | 134.2 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 16:47:06 — 16:51:40 | 274.2 с | 20 попыток / **19 успехов / 1 TLS** | 20 / 20 | да |
| A2 `off` | 16:52:59 — 16:55:12 | 133.7 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за A1,
1 087 693 байта за активную серию (19 ответов), 572 470 байт за A2; CDN — 204 без тела.
Единственный отказ — TLS-таймаут страницы №9 (`112 000…115 036` мс).

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 1.2 / 3.4 | 213.0 / 1219.8 | 93.8 / 109.7 | 77.3 / 86.5 | 382.9 / 1390.7 |
| A1 | CDN | 0.9 / 4.5 | 221.9 / 376.5 | 54.4 / 113.9 | 0.1 / 2.0 | 274.1 / 434.5 |
| B | страница | 0.7 / 6.2 | 206.7 / 730.5 | 119.9 / 359.6 | 47.3 / 128.7 | 398.9 / 942.0 |
| B | CDN | 0.7 / 3.3 | 184.9 / 350.0 | 49.0 / 56.1 | 0.1 / 0.1 | 238.4 / 398.6 |
| A2 | страница | 0.7 / 6.9 | 222.9 / 1195.9 | 95.9 / 135.6 | 78.5 / 112.9 | 417.4 / 1363.8 |
| A2 | CDN | 1.5 / 5.7 | 200.9 / 239.9 | 52.1 / 110.2 | 0.1 / 2.2 | 267.2 / 299.7 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№9) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

Таймаутов первого байта нет; строк `first_byte_timeout_attempts` нет.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 14.34 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−3 165…+326 444` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+326 444.2` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 183`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `274 335` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +1 183`, `outgoing +1 183` пакета / `+99 056` байт; фон = 0 |
| Снимки профиля | 4: `−10 479.3`, `−5 093.7`, `−1 081.8`, `+276 482.8` мс — все `active` (`youtube_transport_ok`) |
| Наблюдатель правила | 330 с; 51 строка, **все `active_with_rule`** (42 сэмпла); первая строка `−11 121.5` мс, конец наблюдения `+318 870.1` мс |

**`ROUTE_OBSERVATION=ROUTE_PRESENT_AT_SAMPLES`**, отсутствий правила нет; положительные дельты
счётчиков, нулевой фон, непрерывная очередь и `active` в четвёртом снимке дают
**`PATH_HOSTFAKESPLIT_MD5=PASS`**. `PROFILE_PATH_RESULT=COUNTERS_OBSERVED` — проверка снимков
прошла без неподтверждённых: `snapshot`/`reason` не заполнялись, потому что все четыре снимка
прошли проверку (`active`, счётчики правила и очереди присутствуют, число байтов совпало).
Четвёртый снимок — `active` на `+276 482.8` мс → **`RECONCILE=NOT_OBSERVED`** (пятый не нужен).

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=58`, `writes=0` между первым и последним чтениями конфигурации |
| `WRITE_ATTRIBUTION` | **`no_rule_changes`** — записей применения нет |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` / `RECOVERY_PROBES` / `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** (последнее чтение очереди `+326 444` мс, пар нет) |
| `SERIES_EXPOSURE` | **observed**: длительность `273 456` мс, отсутствие `0` мс (**0.0 %**), `unpaired_removals=0` |

## I. `CONTROL_DRIFT` и `LATENCY_READINESS` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `CONTROL_DRIFT` | Клиентские замеры | `LATENCY_READINESS` |
| --- | --- | --- | --- | --- | --- |
| страница | `382.938` / `417.386` | **8.253** | **STABLE** | `PARTIAL` (`incomplete_series`, TLS №9) | **`false`** (`client_times_incomplete_series`) |
| CDN | `274.074` / `267.184` | **2.514** | **STABLE** | `COMPARABLE_CLIENT_TIMES` (p50 `−35.2` мс) | **`true`** |

`control_comparable=true` при пороге `35 %`; `client_latency_ready=false`,
`client_latency_ready_by_target={"page": false, "cdn": true}`, `not_ready_targets=["page"]`.

## J. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |

Оба исхода закрыты только клиентским блокером: путь Selective подтверждён
(`PATH_HOSTFAKESPLIT_MD5=PASS`), поэтому `selective_path_unconfirmed` отсутствует. Причина —
единственный TLS-таймаут страницы №9 (`112 000…115 036` мс), интервала отсутствия в окне не было.
**`COMPARE_COMMANDS_LIVE=MATCH`** — обе команды сравнения на сериях окна дали одинаковый результат.

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 0 (`no_attributed_intervals`): `overlap_state=not_observed`,
`intersecting_requests=0`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 20 / 19 / **1** / 0 | 20 / 20 / 0 / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings` пусты; **`REQUEST_BOUNDARIES=NOT_OBSERVED`** (пересекать было нечего).
Строк `first_byte_timeout_attempts` нет.

## M. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `delta_ms` (p50 / p95) | `control_drift_ms` | `CLIENT_OUTCOMES` | `delta_pp` |
| --- | --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`) | — | — | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0 / +5.0 / 0.0` (отказ / TLS / first-byte) |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−35.2` / `+38.0` | `−6.9` / `−134.8` | **COMPARABLE_CLIENT_OUTCOMES** | `0.0 / 0.0 / 0.0` |

Попытки в активной серии: страница 20 (19 успехов, 1 TLS), CDN 20 (20 успехов).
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

Первое расхождение — единственный TLS-таймаут страницы №9 (`112 000…115 036` мс): он оставил
серию страницы неполной, хотя оба пути подтверждены, контроль стабилен (8.253 % и 2.514 %),
а CDN полностью сопоставим. Поэтому `LATENCY` и `PROFILE_LATENCY` `UNCOMPARABLE` только из-за
`client_latency_not_ready`; `selective_path_unconfirmed` в блокерах нет. Второе — в живом окне
неподтверждённых снимков не было (`PROFILE_PATH_RESULT=COUNTERS_OBSERVED`, четвёртый снимок
`active`), поэтому новый вывод «номер снимка + причина» проверен на архивном окне, где он дал
`snapshot=3`, `reason="expected_active"`. В архивном пересчёте расхождений нет —
`ARCHIVE_SNAPSHOT_REASON=OBSERVED`.

## Остаток

1. `LATENCY` и `PROFILE_LATENCY` не приняты из-за одного TLS-таймаута страницы; при этом оба
   пути подтверждены — «чистый» случай блокера `client_latency_not_ready`.
2. Перестроек маршрута в серии не было (`no_rule_changes`), поэтому `RECOVERY_*`,
   `POST_SERIES_PAIRS` и `SERIES_EXPOSURE` остаются `NOT_OBSERVED` (отсутствие 0 мс).
3. Новый механизм причины снимка в живом окне не сработал (все снимки прошли проверку);
   подтверждение получено архивным пересчётом (`snapshot=3`, `expected_active`).
4. `PROFILE_PATH_RESULT=COUNTERS_OBSERVED` и `RECONCILE=NOT_OBSERVED`: четвёртый снимок `active`
   на `+276 482.8` мс, пятый не потребовался.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `31d2cea5` закреплён (бандл `4a3b5aae…`), база `eff17262` совпала, все контракты
прошли (223), включая **`SNAPSHOT_REASON_REPLAY=PASS`** (5 вариантов) и пересчёт
**`ARCHIVE_SNAPSHOT_REASON=OBSERVED`** (предыдущее окно: `SNAPSHOT_UNCONFIRMED`, `snapshot=3`,
`reason="expected_active"`; четвёртый/пятый снимки `pending→active` согласуются с возвратом
`+277 484` мс и свежим `active +279 334` мс). Живое окно: оба пути подтверждены
(`PATH_OFF=CONFIRMED_NO_PATH`, `PATH_HOSTFAKESPLIT_MD5=PASS`), четвёртый снимок `active`
(`RECONCILE=NOT_OBSERVED`), контроль стабилен (8.253 % и 2.514 %), `COMPARE_COMMANDS_LIVE=MATCH`;
TLS-таймаут страницы №9 оставил её серию неполной → `LATENCY_READINESS` `false` по странице,
`true` по CDN, **`LATENCY=UNCOMPARABLE`** и **`PROFILE_LATENCY=UNCOMPARABLE`** с единственным
блокером `client_latency_not_ready`. `QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 444` мс),
`CLIENT_OUTCOMES=OBSERVED`, `LATENCY_TARGETS=PARTIAL`. Перестроек не было (`no_rule_changes`),
блок восстановления `NOT_OBSERVED`. Исходное состояние шлюза возвращено (`off/off`, `fresh`,
политика и ключ совпали, слушателя нет, служба `HEALTHY`).
