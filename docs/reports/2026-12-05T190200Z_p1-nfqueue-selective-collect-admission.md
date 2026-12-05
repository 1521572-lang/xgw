# ThinkCentre · допуск внутри команды сбора Selective

Окно по карточке допуска внутри команды сбора: кандидат проверяет три снимка
`selective_probe_watch` до первого HTTPS-запроса и при отказе возвращает код 3
(`BLOCKED_ADMISSION`) без вызова клиента, а при нечитаемых снимках — код 2
(`INVALID_SNAPSHOTS`). Фаза A прошла полностью: **`CONTRACTS=PASS`** — **230 passed**
за 14.70 с (было 227; добавились три варианта нового контракта сборщика), плюс
**`COLLECT_ADMISSION_REPLAY=PASS`** (3/3: `READY` с 20 запросами на цель, третий `pending`
→ код 3 и `BLOCKED_ADMISSION` с `snapshot=3`, `reason="expected_active"`, нечитаемые снимки
→ код 2 и `INVALID_SNAPSHOTS`; в обоих отказах вызова клиента нет). Пересчёт на сохранённых
снимках предыдущего окна: **`ARCHIVE_COLLECT_ADMISSION=OBSERVED`** — архивный запуск вернул
код 1, `SNAPSHOT_UNCONFIRMED` с `snapshot=3` и `reason="expected_active"`, все три снимка взяты
до первого клиентского запроса (`−7 838.0`, `−3 670.2`, `−382.4` мс от старта серии).

Впервые живой допуск внутри сбора прошёл: три снимка были `active`, поэтому
**`COLLECT_ADMISSION_LIVE=READY`** и **`PRE_SERIES=READY`** (код 0), серия стартовала.
Впервые в живом окне **`PATH_HOSTFAKESPLIT_MD5=PASS`**: правило присутствовало в 44 из 44
сэмплов наблюдателя, счётчики выросли на `1 205` пакетов при нулевом фоне, очередь
непрерывна, четвёртый снимок `active`. Перестроек конфигурации не было
(`WRITE_ATTRIBUTION=no_rule_changes`, `service_rows=66`, `writes=0`). Обе цели получили
по одному TLS-таймауту (CDN №1, страница №3), поэтому обе серии неполны:
**`LATENCY_TARGETS=PARTIAL`**, **`LATENCY=UNCOMPARABLE`** (`client_latency_not_ready`),
**`LATENCY_SUMMARY_LIVE`** `ready_windows=0` при `page=0, cdn=0`, хотя
**`CLIENT_OUTCOMES=OBSERVED`** (`+5.0` п.п. отказов и TLS на каждой цели). Контроль стабилен
(7.235 % и 2.022 %). Исходное состояние шлюза возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-COLLECT-ADMISSION-THINKCENTRE-2026-12-05`, `1e3a5f2d140b4c60950402c0f1cbccbce0ef32a9` |
| Кандидат | `50d9f91b24d4c885d418bfcb6f837adc57b8826d` |
| Родитель | `0a3f5bc342ab22991b066364ca70bc2c82582e12` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `a85a8b89185161ab1c95ab0fad8c800a7f5c44bc2c791df89312cc9ef8461f60` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T18:47:11Z — 18:59:18Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**), `xray_config_writes --rule-observations --service-journal --series --queue-journal`, `selective_tls_queue --before-series` (живой допуск и архивный пересчёт) |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (230 passed, 14.70 с) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** (2 варианта контракта границ + 4 сценария CLI) |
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
| `SNAPSHOT_REASON_REPLAY` | **PASS** (5 вариантов) |
| `PRE_SERIES_REPLAY` | **PASS** (4/4) |
| `LATENCY_WINDOWS_REPLAY` | **PASS** |
| `LATENCY_SUMMARY_REPLAY` | **PASS** |
| **`COLLECT_ADMISSION_REPLAY`** | **PASS** (3/3: `READY`, `BLOCKED_ADMISSION`, `INVALID_SNAPSHOTS`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| **`ARCHIVE_COLLECT_ADMISSION`** | **OBSERVED** (код 1, `snapshot=3`, `expected_active`; снимки до первого запроса) |
| `WINDOW` | **COMPLETED** |
| **`PRE_SERIES`** | **READY** (код 0; три последовательных снимка `active`) |
| **`COLLECT_ADMISSION_LIVE`** | **READY** (сбор стартовал: 20 запросов на цель) |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| **`PATH_HOSTFAKESPLIT_MD5`** | **PASS** (`ROUTE_PRESENT_AT_SAMPLES`, счётчики, непрерывность очереди, 4-й снимок `active`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 927.3` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (275 сэмплов, `packet_ids +1 205`, сбросы 0) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (44 сэмпла; первое чтение `−6 674.3` мс, правило есть) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=66`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет) |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `0` мс (0.0 %), `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; измеренных пар нет) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`, `+273 992.8` мс) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 7.235 %, CDN `STABLE` 2.022 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — обе цели: `client_times_incomplete_series` |
| **`LATENCY_SUMMARY_LIVE`** | `ready_windows=0`, `ready_windows_by_target={"page": 0, "cdn": 0}`, окно `page=false, cdn=false` |
| **`LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` (путь подтверждён, `selective_path_unconfirmed` нет) |
| `LATENCY_TARGETS` | **PARTIAL** (обе цели: `incomplete_series` из-за TLS-таймаутов) |
| `CLIENT_OUTCOMES` | **OBSERVED** (обе цели `+5.0` п.п. отказов и TLS) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **OK** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `1e3a5f2d140b4c60950402c0f1cbccbce0ef32a9` |
| SHA-256 бандла из карточки | **совпал** (`a85a8b89…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `50d9f91b` / `0a3f5bc3` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 230 passed за 14.70 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `test_collect_selective_checks_admission_before_starting_https` прошёл в трёх
вариантах: `active` → код 0 и `pre_series.result=READY` со сбором 20 запросов на цель;
третий `pending` → код 3, `BLOCKED_ADMISSION`, `pre_series={snapshot: 3,
reason: "expected_active"}`; нечитаемые снимки → код 2, `INVALID_SNAPSHOTS`. В обоих случаях
отказа вызов клиента отсутствует (`calls == []`) — то есть команда действительно
останавливается до первого HTTPS-запроса. **`COLLECT_ADMISSION_REPLAY=PASS`**.

Для поштучной проверки новых гейтов (`COLLECT_ADMISSION`, `OVERLAP`, `BOUNDARY`, `LATE_LOG`,
`FALLBACK_REQUESTS`) выполнен изолированный прогон тех же пяти файлов: **225 passed за 7.03 с**,
варианты — 3/3, 4/4, 2 + 4, 4/4 и 2/2 соответственно, все `PASS`. Остальные replay-гейты
подтверждены прогоном фазы A. Первый разбор статусов внутри драйвера некорректно считывал
строки `pytest -v` (из-за процентов прогресса) и дал ложный `FAIL` по этим пяти гейтам;
значения пересчитаны по свежему сохранённому логу, с фазой A расхождений нет.

## B. Архивная сверка допуска (`ARCHIVE_COLLECT_ADMISSION`)

`SAVED_SNAPSHOTS` — абсолютный путь в домашнем каталоге рабочего аккаунта:
`$HOME/zcod/work-latencysummary/window/detail/active/path.jsonl` (окно отчёта
`2026-12-05T184000Z`). Взяты первые три строки, запуск — без новых запросов:

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Код возврата `--before-series` | 1 | **1** |
| `result` | `SNAPSHOT_UNCONFIRMED` | **`SNAPSHOT_UNCONFIRMED`** |
| `snapshot` | 3 | **3** |
| `reason` | `expected_active` | **`expected_active`** |
| Снимки до первого клиентского запроса | да | **да** (смещения `−7 838.0`, `−3 670.2`, `−382.4` мс) |
| Контракт сборщика: остановка до первого запроса | да | **да** (`COLLECT_ADMISSION_REPLAY`, `calls == []`) |

Исходное окно после отказа допуска продолжило измерение (данные остались в группе с
неподтверждённым путём) — это отдельный случай, а не поведение новой команды сбора.
**`ARCHIVE_COLLECT_ADMISSION=OBSERVED`**.

## C. Допуск профиля и допуск внутри сбора

| Признак | Значение |
| --- | --- |
| Попыток допуска профиля | 1 |
| История | `selective/pending` 0.3 с → `off` 5.3 с → `selective/pending` 7.7 с → `selective/off` 10.3 с → `preparing/probe_inbound` 19.8 с → `preparing/nfqueue` 37.1 с → **`active`** на **60.4 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5`; штатная проба успешна |
| Очередь | `200`, владелец и ревизия совпали |
| Снимки до серии | 3: `−6 930.3` `active`, `−3 077.3` `active`, `−287.3` `active` |
| **Допуск внутри сбора** | **`READY`** — все три снимка `active`, команда `collect-selective` вернула код 0 и начала сбор (20 запросов на цель) |
| **`PRE_SERIES`** | **`READY`** (код 0) |
| Первое чтение правила | **`−6 674.3` мс** относительно старта серии; правило присутствовало |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 18:47:14 — 18:49:27 | 133.6 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 18:50:37 — 18:55:10 | 273.4 с | 20 попыток / **19 успехов / 1 TLS** | 20 попыток / **19 успехов / 1 TLS** | да |
| A2 `off` | 18:56:50 — 18:59:04 | 133.6 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 3 мс. Объём: страница 572 470 байт за A1,
1 087 693 байта за активную серию (19 ответов по 57 247), 572 470 байт за A2; CDN — 204
без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.6 / 0.8 | 200.5 / 230.1 | 114.1 / 250.5 | 100.4 / 144.3 | 427.0 / 540.6 |
| A1 | CDN | 0.4 / 1.1 | 188.6 / 237.4 | 58.4 / 74.5 | 0.1 / 0.1 | 249.9 / 312.4 |
| B | страница | 0.5 / 2.5 | 119.5 / 187.3 | 122.6 / 382.8 | 54.1 / 218.4 | 346.4 / 648.8 |
| B | CDN | 0.5 / 5.3 | 144.3 / 390.3 | 48.0 / 494.5 | 0.1 / 0.1 | 212.2 / 675.4 |
| A2 | страница | 0.5 / 1.3 | 182.5 / 1190.4 | 98.9 / 184.5 | 82.1 / 126.3 | 396.1 / 1380.3 |
| A2 | CDN | 0.8 / 4.4 | 185.0 / 238.1 | 56.5 / 91.0 | 0.1 / 0.2 | 244.9 / 305.8 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№3) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№1) | 10 / 0 / 0 / 0 |

Таймауты TLS (окна запросов): CDN №1 — `7 000…10 024` мс; страница №3 — `28 000…31 022` мс.
Таймаутов первого байта нет, `first_byte_timeout_attempts` пуст.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 22.55 с |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 206.9…+326 927.3` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (`+326 927.3` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 205`, сбросы 0, последний слушатель `273 905` мс |
| Счётчики пула (снимки) | `rule_packets +1 205`, `packet_ids +1 205`, `rule_bytes +106 665`; фон = 0 |
| Снимки профиля | 4: `−6 930.3` active, `−3 077.3` active, `−287.3` active, `+273 992.8` active |
| Наблюдатель правила | 330 с; 54 строки, 44 сэмпла; первая строка `−6 674.3` мс; журнал пуст, ошибок чтения нет |

**`PATH_HOSTFAKESPLIT_MD5=PASS`**: правило присутствовало в каждом сэмпле, счётчики и ID ядра
положительны, владелец неизменен, очередь непрерывна, четвёртый снимок `active`,
`fallback` в журнале панели нет.

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=66`, `journal_rows=67`, `writes=0` |
| Изменения | нет (`no_rule_changes`) |
| `RECOVERY_PHASES` / `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` / `POST_SERIES_PAIRS` | **NOT_OBSERVED** (пары после серии нет) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**: отсутствие `0` мс (**0.0 %**), `unpaired_removals=0`, `absent_at_first_read=false` |

## I. `CONTROL_DRIFT` и `LATENCY_READINESS` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | Контроль | Клиентские замеры | Готовность |
| --- | --- | --- | --- | --- | --- |
| страница | `427.047` / `396.149` | **7.235** | `STABLE` | `PARTIAL` (`incomplete_series`) | **`false`** |
| CDN | `249.942` / `244.887` | **2.022** | `STABLE` | `PARTIAL` (`incomplete_series`) | **`false`** |

`control_comparable=true` (порог 35 %). **`LATENCY_SUMMARY_LIVE`**: `ready_windows=0`,
`ready_windows_by_target={"page": 0, "cdn": 0}` — обе цели не готовы из-за собственных
TLS-таймаутов.

## J. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |

В отличие от предыдущих окон, блокера `selective_path_unconfirmed` нет: путь подтверждён
(`PATH_HOSTFAKESPLIT_MD5=PASS`). `COMPARE_COMMANDS_LIVE=MATCH` — `compare` и `compare-window`
на этом окне дали одинаковый результат.

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** (штатная проба успешна, отказа не было) |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 0, `overlap_state=not_observed`, `overlap_reason=no_attributed_intervals`,
`intersecting_requests=0`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 20 / 19 / **1** / 0 | 20 / 19 / **1** / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings` пусты; **`REQUEST_BOUNDARIES=NOT_OBSERVED`**. Строк
`first_byte_timeout_attempts` нет.

## M. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `delta_ms` | `CLIENT_OUTCOMES` | `delta_pp` (отказы / TLS) |
| --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`) | — | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0` / `+5.0` |
| CDN | **PARTIAL** (`incomplete_series`) | — | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0` / `+5.0` |

Общий `compare_window=PARTIAL`, `control_comparable=true`; дельт p50/p95 нет, потому что в
обеих активных сериях по одному TLS-таймауту. `CLIENT_OUTCOMES=OBSERVED` — доли отказов
сопоставимы по полному числу попыток (20 против 10 + 10).

## N. Возврат настроек и состояние шлюза

| Проверка | Результат |
| --- | --- |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали, `NRestarts=0`) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** |
| Режим / состояние | `off` / `off`, `fresh=true`, `policy_matched=true` |
| Профиль / домены / пробы | `hostfakesplit_md5` / `seqovl`; 10 / 0; ключ совпал |
| Цепочки `nft` / слушатель | только `forward`, `output`, `pass`, `transit`; `no_listener` |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204`; служба `HEALTHY` (`xgw 0.2.0`) |
| **`PROFILE_RESTORE`** / **`HOST_FIELDS`** | **OK** / **MATCH** |

## Первое расхождение

Первое расхождение — **с исходным окном по допуску**: в живом окне все три снимка оказались
`active`, поэтому `COLLECT_ADMISSION_LIVE=READY` и `PRE_SERIES=READY` (код 0), тогда как на
архивных снимках та же проверка даёт код 1 и `SNAPSHOT_UNCONFIRMED` (`snapshot=3`,
`expected_active`) — `ARCHIVE_COLLECT_ADMISSION=OBSERVED`. Ветка блокировки живым прогоном
не проверена, только архивом и контрактом. Второе — обе цели получили по одному
TLS-таймауту, поэтому `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`, а
`LATENCY_SUMMARY_LIVE` дал `ready_windows=0` при `page=0, cdn=0`; при этом путь впервые
подтверждён (`PATH_HOSTFAKESPLIT_MD5=PASS`), и профильная сводка блокируется только
`client_latency_not_ready`.

## Остаток

1. Живая ветка `BLOCKED_ADMISSION` не наблюдалась — в этом окне допуск прошёл; поведение
   блокировки подтверждено архивным пересчётом и тремя контрактами.
2. Обе серии неполны из-за TLS-таймаутов (CDN №1, страница №3) — `LATENCY_TARGETS=PARTIAL`
   по обеим целям, `LATENCY=UNCOMPARABLE`; дельт p50/p95 нет.
3. Перестроек не было (`no_rule_changes`, `writes=0`), поэтому `RECOVERY_*`,
   `REQUEST_OVERLAP`, `REQUEST_BOUNDARIES`, `LATE_LOG_LIVE`, `POST_SERIES_*` —
   `NOT_OBSERVED`; путь подтверждён счётчиками, очередью и сэмплами правила.
4. `SERVICE_PROBE_FALLBACK`/`FALLBACK_REQUESTS` `NOT_OBSERVED` — штатная проба успешна.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN`.

## Итог

Кандидат `50d9f91b` закреплён (бандл `a85a8b89…`), база `eff17262` совпала, все контракты
прошли (**230 passed**), включая **`COLLECT_ADMISSION_REPLAY=PASS`** (3/3: `READY` со сбором
20 запросов на цель, `pending` → код 3 `BLOCKED_ADMISSION` без вызова клиента, нечитаемые
снимки → код 2 `INVALID_SNAPSHOTS`). Архивный пересчёт **`ARCHIVE_COLLECT_ADMISSION=OBSERVED`**
(код 1, `snapshot=3`, `expected_active`; снимки взяты до первого запроса). Живое окно:
**`COLLECT_ADMISSION_LIVE=READY`**, **`PRE_SERIES=READY`** — впервые допуск внутри сбора
пропустил серию; **`PATH_HOSTFAKESPLIT_MD5=PASS`** (правило в 44/44 сэмплов, `+1 205` пакетов,
непрерывность очереди, 4-й снимок `active`), `QUEUE_DURATION_LIVE=OBSERVED` (330 чтений,
`+326 927.3` мс), контроль стабилен (7.235 % и 2.022 %). Обе цели получили по одному
TLS-таймауту: **`LATENCY=UNCOMPARABLE`** (`client_latency_not_ready`),
**`PROFILE_LATENCY=UNCOMPARABLE`** (без `selective_path_unconfirmed`),
`LATENCY_TARGETS=PARTIAL`, `LATENCY_SUMMARY_LIVE` `ready_windows=0` (`page=0, cdn=0`),
`CLIENT_OUTCOMES=OBSERVED` (`+5.0` п.п. отказов и TLS). Исходное состояние шлюза возвращено
(`off/off`, `fresh`, политика и ключ совпали, слушателя нет, служба `HEALTHY`).
