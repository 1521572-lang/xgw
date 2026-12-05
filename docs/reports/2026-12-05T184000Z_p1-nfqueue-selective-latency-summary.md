# ThinkCentre · готовая сводка клиентского окна Selective

Окно по карточке единой сводки клиентского окна: наблюдатель применённой конфигурации
запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии
(10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила до 330 с,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая
**`LATENCY_SUMMARY_REPLAY=PASS`** — проверены стандартные файлы окна, отчёт о неполных входных
данных, `latency_acceptance` в обоих режимах и многооконная проверка; в JSON одного окна
появились счётчики `latency_readiness` для полных и частичных данных.
Пересчёт на сохранённых сериях предыдущего окна: **`ARCHIVE_LATENCY_SUMMARY=OBSERVED`** —
одна команда вернула код 0 и готовую сводку: `latency_readiness.ready_windows=0`,
`ready_windows_by_target` = `page=0, cdn=1`, одна строка `windows` со значениями
`page=false, cdn=true`; `latency_acceptance.client` `UNCOMPARABLE` с `client_latency_not_ready`,
профильная — дополнительно `selective_path_unconfirmed`; TLS-таймаут страницы, у CDN отказов нет.

Впервые в живом окне **`PRE_SERIES=SNAPSHOT_UNCONFIRMED`**: третий снимок перед серией был
`pending/route_reconcile` (перестройка началась до первого клиентского запроса — снятие
`−1 665` мс, возврат `+4 082` мс). Путь остался `UNCONFIRMED`; суммарное отсутствие `4 082` мс
(1.49 %). Готовность окна зеркальна архиву: **`LATENCY_SUMMARY_LIVE`** — `ready_windows=0`,
`ready_windows_by_target={"page": 1, "cdn": 0}`, окно `page=true, cdn=false` (CDN дал один
TLS-таймаут №10). Поэтому **`LATENCY=UNCOMPARABLE`** (`client_latency_not_ready`) и
**`PROFILE_LATENCY=UNCOMPARABLE`** (плюс `selective_path_unconfirmed`); `LATENCY_TARGETS=PARTIAL`
(страница `COMPARABLE_CLIENT_TIMES`, CDN `incomplete_series`). Контроль стабилен по обеим целям
(2.727 % и 0.769 %), `QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 623` мс).
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-LATENCY-SUMMARY-THINKCENTRE-2026-12-05`, `05ef3514cecf15a64b80d7709512f480f278c2e1` |
| Кандидат | `0a3f5bc342ab22991b066364ca70bc2c82582e12` |
| Родитель | `52e6d2b44a1139a3adf31f694a6af83272d4e408` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `a9452d24bd4e5cc0d7e95bdf575ba40ad3e43840d7cab1d652215ba3bb6bf929` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T18:12Z — 18:24Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**), `xray_config_writes --rule-observations --service-journal --series --queue-journal`, `selective_tls_queue --before-series` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (227 passed, 13.84 с) |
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
| `PRE_SERIES_REPLAY` | **PASS** (4/4) |
| `LATENCY_WINDOWS_REPLAY` | **PASS** |
| `LATENCY_SUMMARY_REPLAY` | **PASS** (11/11 отобранных тестов, 3.03 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_LATENCY_SUMMARY` | **OBSERVED** (счётчики готовности есть в сводке одного окна) |
| `WINDOW` | **COMPLETED** |
| **`PRE_SERIES`** | **SNAPSHOT_UNCONFIRMED**, код 1: `snapshot=3`, `reason="expected_active"` (третий снимок был `pending/route_reconcile`) |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 623` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `−655` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2; `service_rows=69`, `writes=2`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (одна пара с границами, снятие до серии) |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет) |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `4 082` мс (1.49 %) |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=1` |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 2.727 %, CDN `STABLE` 0.769 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — страница `true`, CDN `false` (TLS №10) |
| **`LATENCY_SUMMARY_LIVE`** | `ready_windows=0`, `ready_windows_by_target={"page": 1, "cdn": 0}`, окно `page=true, cdn=false` |
| **`LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready", "selective_path_unconfirmed"]` |
| `LATENCY_TARGETS` | **PARTIAL** (страница `COMPARABLE_CLIENT_TIMES`, CDN `incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `0.0`, CDN `+5.0` п.п. TLS) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `05ef3514cecf15a64b80d7709512f480f278c2e1` |
| SHA-256 бандла из карточки | **совпал** (`a9452d24…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `0a3f5bc3` / `52e6d2b4` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 227 passed за 13.84 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `LATENCY_SUMMARY` проверен отдельно: 11 отобранных тестов
(`test_compare_window_uses_standard_files_and_reports_incomplete_input`,
`test_compare_window_reports_client_and_profile_latency_acceptance` в обоих режимах,
многооконная проверка) — **PASS** за 3.03 с; **`LATENCY_SUMMARY_REPLAY=PASS`**.

## B. Пересчёт сводки одного окна (`ARCHIVE_LATENCY_SUMMARY`)

`compare-window` на сохранённых сериях предыдущего окна (отчёт `2026-12-05T180800Z`,
`$HOME/zcod/work-latencywindows/window/out`) с `--path-off CONFIRMED_NO_PATH
--path-selective UNCONFIRMED`, **без новых запросов**:

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Код возврата | 0 | **0** |
| `latency_readiness.ready_windows` | `0` | **`0`** |
| `ready_windows_by_target` | `page=0, cdn=1` | **`page=0, cdn=1`** |
| Строки `windows` | одна, `page=false, cdn=true` | **одна, `page=false, cdn=true`** |
| `latency_acceptance.client` | `UNCOMPARABLE`, `client_latency_not_ready` | **совпало** |
| `latency_acceptance.profile` | плюс `selective_path_unconfirmed` | **`["client_latency_not_ready", "selective_path_unconfirmed"]`** |
| TLS-таймаут страницы | есть | **есть** (№9 в том окне) |
| Отказы CDN | нет | **нет** |
| Согласованность команд | `compare` = `compare-window` | **идентичны** |

**`ARCHIVE_LATENCY_SUMMARY=OBSERVED`** — счётчики готовности появились прямо в выводе
сравнения одного окна, и обе команды сравнения дают одинаковую сводку.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Проверка перед серией | **`SNAPSHOT_UNCONFIRMED`**, код 1: `snapshot=3`, `reason="expected_active"` — третий снимок был `pending/route_reconcile` (перестройка началась до первого клиентского запроса) |
| Попыток допуска | 1 |
| История | `selective/pending` 0.2 с → `off` 2.4 с → `selective/pending` 4.5 с → `selective/off` 6.6 с → `preparing/probe_inbound` 13.0 с → `preparing/nfqueue` 17.4 с → **`active`** на **40.7 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−7 857.0` мс** относительно старта серии; правило присутствовало |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 18:12:32 — 18:14:46 | 133.6 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 18:15:37 — 18:20:10 | 273.5 с | 20 / 20 | 20 попыток / **19 успехов / 1 TLS** | да |
| A2 `off` | 18:21:35 — 18:23:48 | 133.7 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 3 мс. Объём: страница 572 470 байт за A1,
1 144 940 байт за активную серию (20 ответов), 572 470 байт за A2; CDN — 204 без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.9 / 5.7 | 217.5 / 527.2 | 102.5 / 122.8 | 101.0 / 189.6 | 445.6 / 723.4 |
| A1 | CDN | 1.1 / 3.4 | 223.6 / 302.1 | 67.1 / 378.7 | 0.1 / 0.2 | 300.9 / 576.4 |
| B | страница | 0.8 / 3.3 | 144.9 / 342.1 | 128.9 / 365.7 | 70.3 / 175.2 | 390.5 / 697.3 |
| B | CDN | 0.6 / 3.7 | 142.0 / 193.5 | 60.9 / 155.1 | 0.1 / 0.4 | 205.0 / 313.1 |
| A2 | страница | 0.6 / 3.9 | 222.5 / 299.0 | 110.4 / 232.5 | 102.7 / 137.2 | 458.1 / 565.0 |
| A2 | CDN | 0.8 / 4.5 | 236.6 / 465.8 | 60.8 / 90.3 | 0.1 / 0.3 | 303.3 / 533.6 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№10) | 10 / 0 / 0 / 0 |

CDN TLS-таймаут №10 — `133 001…136 049` мс; таймаутов первого байта нет.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 20.18 с |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 654…+326 623` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (`+326 623.2` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 185`, сбросы 0, последний слушатель `273 574` мс |
| Счётчики пула (снимки) | `queue sequence +1 185`, `outgoing +1 185` пакетов / `+105 972` байт; фон = 0 |
| Снимки профиля | 4: `−7 868.8` active, `−3 698.7` active, `−412.8` **pending**, `+274 169.5` active |
| Наблюдатель правила | 330 с; 55 строк; первая строка `−7 857.0` мс, конец `+322 159.1` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие — **`−655` мс** (запись снятия
`−1 665` мс), возврат прочитан `+4 109` (запись `+4 082`). Путь `UNCONFIRMED`, хотя счётчики
и очередь согласованы.

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=69`, `writes=2` |
| Изменения | снятие `−1 665` мс (`daemon_rebuild`), возврат `+4 082` мс (`zapret2_route`), оба `attributed` |
| `RECOVERY_PHASES` | **OBSERVED**: пара с границами `[−1 665] → [+4 082]`, `withdrawal_window=before_series`, `restoration_window=within_series`; фазы `route_reconcile −659`, `active +4 724`; `retained_probes` страница `−14 561…−13 861`, CDN `−13 860…−13 577` |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` / `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**: отсутствие `4 082` мс (**1.49 %**), интервал `0…4 082`, `unpaired_removals=0` |

## I. `CONTROL_DRIFT` и `LATENCY_READINESS` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | Контроль | Клиентские замеры | Готовность |
| --- | --- | --- | --- | --- | --- |
| страница | `445.642` / `458.134` | **2.727** | `STABLE` | `COMPARABLE_CLIENT_TIMES` (p50 `−56.5` мс) | **`true`** |
| CDN | `300.932` / `303.263` | **0.769** | `STABLE` | `PARTIAL` (`incomplete_series`, TLS №10) | **`false`** |

`control_comparable=true` (порог 35 %). **`LATENCY_SUMMARY_LIVE`**: `ready_windows=0`,
`ready_windows_by_target={"page": 1, "cdn": 0}`, окно `page=true, cdn=false` — зеркально
архивному окну (`page=0, cdn=1`).

## J. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready", "selective_path_unconfirmed"]`** |

Клиентская задержка не принята из-за неполной серии CDN; профильная — дополнительно из-за
неподтверждённого пути Selective (правило отсутствовало в сэмплах).

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 1. `overlap_state=observed`, `intersecting_requests=1`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | **1 / 1 / 0 / 0** | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 19 / 19 / 0 / 0 | 20 / 19 / **1** / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings` пусты; **`REQUEST_BOUNDARIES=NOT_OBSERVED`**. Строк
`first_byte_timeout_attempts` нет.

## M. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `delta_ms` (p50 / p95) | `control_drift_ms` | `CLIENT_OUTCOMES` | `delta_pp` |
| --- | --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_TIMES** | `−56.5` / `+21.0` | `+12.5` / `−158.4` | **COMPARABLE_CLIENT_OUTCOMES** | `0.0 / 0.0 / 0.0` |
| CDN | **PARTIAL** (`incomplete_series`) | — | — | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0 / +5.0 / 0.0` |

Общий `compare_window=PARTIAL`; `CLIENT_OUTCOMES=OBSERVED`, `LATENCY_TARGETS=PARTIAL`.

## N. Возврат настроек и состояние шлюза

| Проверка | Результат |
| --- | --- |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали, `NRestarts=0`) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** |
| Режим / состояние | `off` / `off`, `fresh=true`, `policy_matched=true` |
| Профиль / домены / пробы | `hostfakesplit_md5` / `seqovl`; 10 / 0; ключ совпал |
| Цепочки `nft` / слушатель | только `forward`, `output`, `pass`, `transit`; `no_listener` |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204`; служба `HEALTHY` (`xgw 0.2.0`) |
| **`PROFILE_RESTORE`** / **`HOST_FIELDS`** | **PASS** / **MATCH** |

## Первое расхождение

Первое расхождение — **проверка перед серией провалилась в живом окне**:
`PRE_SERIES=SNAPSHOT_UNCONFIRMED` (код 1, `snapshot=3`, `expected_active`), потому что
перестройка началась до первого клиентского запроса (снятие `−1 665` мс, возврат `+4 082` мс).
Путь остался `UNCONFIRMED`, и профильная сводка получила `selective_path_unconfirmed`.
Второе — CDN TLS-таймаут №10 оставил CDN неполным: `LATENCY_SUMMARY_LIVE` `ready_windows=0`
при `page=1, cdn=0` (страница готова, CDN нет) — это зеркальный случай архивного окна
(`page=0, cdn=1`). В архивном пересчёте расхождений нет —
`ARCHIVE_LATENCY_SUMMARY=OBSERVED`.

## Остаток

1. `PRE_SERIES` впервые в живом окне вернул `SNAPSHOT_UNCONFIRMED` (`snapshot=3`,
   `expected_active`) — перестройка попала в первые снимки до серии; на измерения это влияет
   только через `selective_path_unconfirmed` в профильной сводке.
2. `LATENCY_SUMMARY_LIVE`: `ready_windows=0`, готова только страница; CDN закрыт одним
   TLS-таймаутом.
3. `LATENCY_TARGETS=PARTIAL` и `LATENCY=UNCOMPARABLE` — из-за неполного CDN и неподтверждённого
   пути; страница даёт полные дельты (`p50 −56.5`, `p95 +21.0`).
4. `RECOVERY_COVERAGE`/`POST_SERIES_PAIRS` `NOT_OBSERVED`: перестройка была до серии и
   завершилась внутри неё (отсутствие `4 082` мс, 1.49 %).
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN`.

## Итог

Кандидат `0a3f5bc3` закреплён (бандл `a9452d24…`), база `eff17262` совпала, все контракты
прошли (227), включая **`LATENCY_SUMMARY_REPLAY=PASS`** и пересчёт
**`ARCHIVE_LATENCY_SUMMARY=OBSERVED`** (счётчики `latency_readiness` появились в сводке одного
окна; `compare` и `compare-window` идентичны). Живое окно: **`PRE_SERIES=SNAPSHOT_UNCONFIRMED`**
(`snapshot=3`, `expected_active` — перестройка до серии `−1 665 → +4 082` мс, отсутствие
`4 082` мс = 1.49 %), путь `UNCONFIRMED`, `RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`,
`QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 623` мс), контроль стабилен
(2.727 % и 0.769 %). **`LATENCY_SUMMARY_LIVE`** — `ready_windows=0`, `page=1, cdn=0`;
**`LATENCY=UNCOMPARABLE`** (`client_latency_not_ready`), **`PROFILE_LATENCY=UNCOMPARABLE`**
(плюс `selective_path_unconfirmed`); `CLIENT_OUTCOMES=OBSERVED` (CDN `+5.0` п.п. TLS),
`LATENCY_TARGETS=PARTIAL`. Исходное состояние шлюза возвращено (`off/off`, `fresh`, политика
и ключ совпали, слушателя нет, служба `HEALTHY`).
