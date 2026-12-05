# ThinkCentre · готовность замеров Selective в нескольких окнах

Окно по карточке готовности клиентских замеров в нескольких окнах: наблюдатель применённой
конфигурации запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три
серии (10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила
до 330 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли,
включая **`LATENCY_WINDOWS_REPLAY=PASS`** — проверены числа готовых окон по целям и для обеих
целей сразу, исходы отдельных окон, сохранение прежних дельт отказов и отдельный подсчёт для
окон с неподтверждённым путём. Пересчёт двух окон: **`ARCHIVE_LATENCY_WINDOWS=OBSERVED`** —
`latency_readiness.ready_windows=0`, `ready_windows_by_target` = `page=0, cdn=1`, состояния
в порядке командной строки — `page=false, cdn=true` (более раннее окно) и
`page=false, cdn=false` (последнее); по каждой цели 2 TLS-таймаута из 40 в активных сериях
и 0 из 40 в контроле, объединённые дельты `+5.0` п.п., диапазон страницы `5…5`, CDN `0…10`.

В живом окне допуск перед серией прошёл (**`PRE_SERIES=READY`**), была одна перестройка
маршрута: снятие `+161 391` мс, возврат `+180 639` мс (точная пара, отсутствие `19 248` мс,
7.05 %); правило отсутствовало в сэмплах, поэтому **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`**.
Один TLS-таймаут страницы (№9) оставил её серию неполной: **`LATENCY_READINESS`** показывает
`ready_windows=0` при `page=0, cdn=1`; **`LATENCY`** и **`PROFILE_LATENCY`** — `UNCOMPARABLE`
(`client_latency_not_ready`, у профиля ещё `selective_path_unconfirmed`).
`CONTROL_DRIFT` стабилен по обеим целям (14.297 % и 4.292 %), `QUEUE_DURATION_LIVE=OBSERVED`
(330 чтений, последняя метка `+326 997` мс). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-LATENCY-WINDOWS-THINKCENTRE-2026-12-05`, `c43fabd9f611402626f28341968242ff5cecee00` |
| Кандидат | `52e6d2b44a1139a3adf31f694a6af83272d4e408` |
| Родитель | `b8cf41d40624ab9afb975e520f570bd65c5f38fb` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `abdeb057979ba42061c32574c2729174d586e4310b8f271b69914ccb36c4c70a` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T17:38Z — 17:50Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**), `xray_config_writes --rule-observations --service-journal --series --queue-journal`, `selective_tls_queue --before-series` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (227 passed, 22.66 с) |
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
| `LATENCY_WINDOWS_REPLAY` | **PASS** (2/2 отобранных теста, 3.15 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_LATENCY_WINDOWS` | **OBSERVED** (`ready_windows=0`, `page=0`, `cdn=1`, состояния `false/true` и `false/false`) |
| `WINDOW` | **COMPLETED** (сбор полный; сводка пересчитана, см. примечание) |
| `PRE_SERIES` | **READY** (код 0) |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 997` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `+161 426` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (одна точная пара) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes`, `retained_probes` пуст) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет) |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `19 248` мс (7.05 %) |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=2` |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 14.297 %, CDN `STABLE` 4.292 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — `ready_windows=0`; страница `false`, CDN `true` |
| **`LATENCY_WINDOWS`** | `ready_windows=0`, `ready_windows_by_target={"page": 0, "cdn": 1}`, окно `page=false, cdn=true` |
| **`LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready", "selective_path_unconfirmed"]` |
| `LATENCY_TARGETS` | **PARTIAL** (страница `incomplete_series`, CDN `COMPARABLE_CLIENT_TIMES`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+5.0` п.п. TLS, CDN `0.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `c43fabd9f611402626f28341968242ff5cecee00` |
| SHA-256 бандла из карточки | **совпал** (`abdeb057…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `52e6d2b4` / `b8cf41d4` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 227 passed за 22.66 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `LATENCY_WINDOWS` проверен отдельно: `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks`
и `test_compare_outcome_windows_keeps_unconfirmed_path_separate` — **PASS** за 3.15 с;
**`LATENCY_WINDOWS_REPLAY=PASS`**.

## B. Пересчёт окон (`ARCHIVE_LATENCY_WINDOWS`)

`compare-outcome-windows` на сохранённых сериях двух непересекающихся окон, **без новых
запросов** (`SAVED_EARLIER_WINDOW=$HOME/zcod/work-snapshotreason/window/out`,
`SAVED_LATEST_WINDOW=$HOME/zcod/work-preseries/window/out`).

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| `latency_readiness.ready_windows` | `0` | **`0`** |
| `ready_windows_by_target` | `page=0, cdn=1` | **`page=0, cdn=1`** |
| Состояния окон (порядок командной строки) | `page=false, cdn=true`; `page=false, cdn=false` | **совпало** |
| TLS в активных сериях | 2 из 40 на цель | **по 2 из 40** |
| TLS в контроле | 0 из 40 | **0 из 40** |
| Объединённые дельты | `+5` п.п. | **`+5.0` п.п. по обеим целям** |
| Диапазоны | страница `5…5`, CDN `0…10` | **`5…5` / `0…10`** |

**`ARCHIVE_LATENCY_WINDOWS=OBSERVED`** — счётчики готовых окон независимы по целям и по окнам.
Адреса и расписание в обоих окнах по каждой цели совпали, поэтому объединение не стало
`PARTIAL`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Проверка перед серией | **`PRE_SERIES=READY`**, код 0: первые три снимка `active` |
| Попыток допуска | 1 |
| История | `selective/pending` 0.2 с → `off` 4.9 с → `selective/pending` 7.7 с → `selective/off` 9.9 с → `preparing/probe_inbound` 16.7 с → `preparing/nfqueue` 34.2 с → **`active`** на **42.7 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−8 118.3` мс** относительно старта серии; правило присутствовало |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 17:38:58 — 17:41:11 | 134.2 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 17:42:05 — 17:46:38 | 273.5 с | 20 попыток / **19 успехов / 1 TLS** | 20 / 20 | да |
| A2 `off` | 17:48:14 — 17:50:27 | 133.6 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 7 мс. Объём: страница 572 470 байт за A1,
1 087 693 байта за активную серию (19 ответов), 572 470 байт за A2; CDN — 204 без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 2.2 / 5.0 | 224.8 / 292.8 | 110.4 / 207.8 | 92.5 / 454.4 | 447.9 / 904.7 |
| A1 | CDN | 1.0 / 7.6 | 198.7 / 229.1 | 56.5 / 106.8 | 0.1 / 0.2 | 263.8 / 302.8 |
| B | страница | 0.7 / 6.9 | 140.7 / 1149.3 | 116.8 / 469.2 | 40.1 / 131.7 | 350.7 / 1545.0 |
| B | CDN | 0.7 / 2.7 | 128.5 / 225.5 | 47.8 / 55.6 | 0.1 / 0.1 | 176.1 / 276.2 |
| A2 | страница | 1.2 / 3.7 | 189.1 / 1185.8 | 99.5 / 131.9 | 81.2 / 140.1 | 383.9 / 1401.6 |
| A2 | CDN | 1.0 / 7.8 | 193.5 / 536.6 | 54.5 / 109.9 | 0.1 / 1.0 | 252.4 / 602.2 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№9) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

TLS-таймаут страницы №9 — `112 001…115 062` мс; таймаутов первого байта нет.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 24.5 с |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 328…+326 997` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (`+326 996.6` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 134`, сбросы 0, последний слушатель `273 949` мс |
| Счётчики пула (снимки) | `queue sequence +1 134`, `outgoing +1 134` пакета / `+95 558` байт; фон = 0 |
| Снимки профиля | 4: `−8 068.2`, `−3 778.0`, `−392.1`, `+274 199.9` мс — все `active` |
| Наблюдатель правила | 330 с; 54 строки; первая строка `−8 118.3` мс, конец `+321 919.6` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие — **`+161 426` мс** (запись снятия
`+161 391`), возврат прочитан `+180 769` (запись `+180 639`). Положительные дельты счётчиков
и непрерывная очередь есть, но критерий присутствия правила в сэмплах не выполнен →
**`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`**.

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=71`, `writes=2` |
| Изменения | снятие `+161 391` (`daemon_rebuild`), возврат `+180 639` (`zapret2_route`), оба `attributed` |
| `RECOVERY_PHASES` | **OBSERVED**: точная пара `+161 391 → +180 639` (`route_reconcile +162 260`, `active +181 697`) |
| `RECOVERY_PROBES` | **OBSERVED**: `service_probes` страница `178 671…178 992`, CDN `178 992…179 179`; `retained_probes` пуст |
| `RECOVERY_COVERAGE` / `POST_SERIES_PAIRS` | **NOT_OBSERVED** (пары `after_series` нет; последнее чтение очереди `+326 997` мс) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**: отсутствие `19 248` мс (**7.05 %**), интервал `161 391…180 639`, `unpaired_removals=0` |

## I. `CONTROL_DRIFT`, `LATENCY_READINESS` и `LATENCY_WINDOWS` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | Контроль | Клиентские замеры | Готовность |
| --- | --- | --- | --- | --- | --- |
| страница | `447.948` / `383.903` | **14.297** | `STABLE` | `PARTIAL` (`incomplete_series`, TLS №9) | **`false`** |
| CDN | `263.763` / `252.442` | **4.292** | `STABLE` | `COMPARABLE_CLIENT_TIMES` (p50 `−81.1` мс) | **`true`** |

`control_comparable=true` (порог 35 %). **`LATENCY_WINDOWS`**: `ready_windows=0`,
`ready_windows_by_target={"page": 0, "cdn": 1}`, единственное окно `page=false, cdn=true`
(в отличие от архивных двух окон, где CDN готов в более раннем и не готов в последнем).

## J. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready", "selective_path_unconfirmed"]`** |

Клиентская задержка не принята из-за неполной серии страницы; профильная — дополнительно
из-за отсутствия подтверждённого пути Selective (правило отсутствовало в сэмплах).

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 1. `overlap_state=observed`, `intersecting_requests=2`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | **1 / 1 / 0 / 0** | **1 / 1 / 0 / 0** |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 19 / 18 / **1** / 0 | 19 / 19 / 0 / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings` пусты; **`REQUEST_BOUNDARIES=NOT_OBSERVED`**. Строк
`first_byte_timeout_attempts` нет.

## M. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `delta_ms` (p50 / p95) | `control_drift_ms` | `CLIENT_OUTCOMES` | `delta_pp` |
| --- | --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`) | — | — | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0 / +5.0 / 0.0` |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−81.1` / `−299.8` | `−11.3` / `+299.3` | **COMPARABLE_CLIENT_OUTCOMES** | `0.0 / 0.0 / 0.0` |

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

Первое расхождение — **правило отсутствует в сэмплах** уже на `+161 426` мс (запись снятия
`+161 391`), из-за чего путь `UNCONFIRMED` и у `PROFILE_LATENCY` появился второй блокер
`selective_path_unconfirmed`. Второе — TLS-таймаут страницы №9 оставил её серию неполной:
`LATENCY_READINESS` `ready_windows=0` при `page=0, cdn=1`, `LATENCY` `UNCOMPARABLE`.
Техническая особенность прогона: первый проход сводки завершился `NameError` (`cc_res` не был
определён в новом блоке `LATENCY_WINDOWS`) уже после полного сбора данных; сводка пересчитана
тем же помощником закреплённого кандидата на сохранённых сериях, журнале и очереди
(`compare-window --path-off CONFIRMED_NO_PATH --path-selective UNCONFIRMED` и
`xray_config_writes`), **без новых запросов**; сбор окна полный (серии, очередь, журнал,
наблюдатель правила). В архивном пересчёте расхождений нет — `ARCHIVE_LATENCY_WINDOWS=OBSERVED`.

## Остаток

1. `LATENCY_WINDOWS` в живом окне: `ready_windows=0`, только CDN готов; страница закрыта одним
   TLS-таймаутом.
2. Путь `UNCONFIRMED` (одна перестройка, правило отсутствовало в сэмплах) — профильная задержка
   дополнительно заблокирована `selective_path_unconfirmed`.
3. `RECOVERY_COVERAGE`/`POST_SERIES_PAIRS` `NOT_OBSERVED`: перестройка была внутри серии
   (отсутствие `19 248` мс, 7.05 %), после серии пар нет.
4. Сводка пересчитана на сохранённых файлах после `NameError` (см. «Первое расхождение»);
   новых запросов не было, сбор полный.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `52e6d2b4` закреплён (бандл `abdeb057…`), база `eff17262` совпала, все контракты
прошли (227), включая **`LATENCY_WINDOWS_REPLAY=PASS`** и пересчёт
**`ARCHIVE_LATENCY_WINDOWS=OBSERVED`** (`ready_windows=0`, `page=0`, `cdn=1`, состояния
`false/true` и `false/false`, по 2 TLS из 40 в активных сериях, 0 из 40 в контроле,
дельты `+5` п.п., диапазоны `5…5` и `0…10`). Живое окно: `PRE_SERIES=READY`, `PATH_OFF`
подтверждён, путь Selective `UNCONFIRMED`, одна перестройка (`+161 391 → +180 639`,
отсутствие `19 248` мс = 7.05 %), `RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`,
`QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 997` мс), контроль стабилен
(14.297 % и 4.292 %). `LATENCY_WINDOWS` `ready_windows=0` при `page=0, cdn=1` →
**`LATENCY=UNCOMPARABLE`** (`client_latency_not_ready`) и **`PROFILE_LATENCY=UNCOMPARABLE`**
(`client_latency_not_ready` + `selective_path_unconfirmed`); `CLIENT_OUTCOMES=OBSERVED`
(страница `+5.0` п.п. TLS), `LATENCY_TARGETS=PARTIAL`. Исходное состояние шлюза возвращено
(`off/off`, `fresh`, политика и ключ совпали, слушателя нет, служба `HEALTHY`).
