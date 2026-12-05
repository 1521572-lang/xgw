# ThinkCentre · клиентская задержка и задержка профиля Selective

Окно по карточке разделения клиентской задержки и задержки профиля: наблюдатель применённой
конфигурации запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три
серии (10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила
до 330 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли,
включая новый **`PROFILE_LATENCY_REPLAY=PASS`** — 5 вариантов
`test_compare_window_reports_client_and_profile_latency_acceptance` (два подтверждённых пути,
незакрытый путь Selective, неполные данные, незакрытый контрольный путь и отсутствие записи
о пути Selective). Пересчёт двух архивных окон: **`ARCHIVE_PROFILE_LATENCY=OBSERVED`** —
в окне готовности `latency_acceptance.client.result=OBSERVED`, а `profile.result=UNCOMPARABLE`
с единственной причиной `selective_path_unconfirmed`; в окне со стабильным контролем и
TLS-таймаутом страницы оба исхода `UNCOMPARABLE` с причиной `client_latency_not_ready`.

В живом окне впервые подтверждены **оба** пути (`PATH_OFF=CONFIRMED_NO_PATH`,
`PATH_HOSTFAKESPLIT_MD5=PASS`), но страница дала один TLS-таймаут (№9), из-за чего её серия
неполная: `LATENCY_READINESS` `false` по странице, `true` по CDN; поэтому
**`LATENCY=UNCOMPARABLE` и `PROFILE_LATENCY=UNCOMPARABLE`** с единственной причиной
`client_latency_not_ready` — незакрытого пути Selective здесь нет. Контроль стабилен по обеим
целям (17.922 % и 31.451 %), отказов клиента — один (TLS), таймаутов первого байта нет.
`QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, последняя метка `+326 888` мс). Перестроек маршрута
в серии не было (`no_rule_changes`), поэтому блок восстановления `NOT_OBSERVED`.
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-PROFILE-LATENCY-THINKCENTRE-2026-12-05`, `27406a4b9247e2bb93aa59cd4dc58d225bbdea0f` |
| Кандидат | `fca0993e2fe71fd3fdc0b0ea9628fb16c7543582` |
| Родитель | `b85f223f36f4a241be575e3a344cbdf9e95229d3` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `c167e839643a7cdc68d410f41ca15f22468d79cfd3492c7404fef10f3a61adb1` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T15:43Z — 15:54Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (212 passed, 15.93 с) |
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
| `PROFILE_LATENCY_REPLAY` | **PASS** (5/5, 3.23 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_PROFILE_LATENCY` | **OBSERVED** (оба архивных окна) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (`ROUTE_PRESENT_AT_SAMPLES`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+326 888` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла, 51 строка) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (60 строк журнала, 0 записей применения) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии не было) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**, отсутствие `0` мс (0.0 %) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 17.922 %, CDN `STABLE` 31.451 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — `client_latency_ready=false`; страница `false` (неполная серия), CDN `true` |
| **`LATENCY`** | **UNCOMPARABLE** — `latency_acceptance.client.blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — `latency_acceptance.profile.blockers=["client_latency_not_ready"]` (путь Selective подтверждён, `selective_path_unconfirmed` нет) |
| `LATENCY_TARGETS` | **PARTIAL** (страница `incomplete_series`, CDN `COMPARABLE_CLIENT_TIMES`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+5.0` п.п. TLS, CDN `0.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `27406a4b9247e2bb93aa59cd4dc58d225bbdea0f` |
| SHA-256 бандла из карточки | **совпал** (`c167e839…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `fca0993e` / `b85f223f` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 212 passed за 15.93 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `PROFILE_LATENCY` проверен отдельно и явно: 5 вариантов
`test_compare_window_reports_client_and_profile_latency_acceptance` — **PASS** за 3.23 с;
**`PROFILE_LATENCY_REPLAY=PASS`**. Остальные replay-исходы подтверждены полным набором
из 212 контрактов.

## B. Пересчёт клиентской задержки и задержки профиля (`ARCHIVE_PROFILE_LATENCY`)

`compare-window` с `--path-off` / `--path-selective` на сохранённых сериях двух окон отчёта
`2026-12-05T152800Z`, **без новых запросов**:

| Поле | Окно готовности (`$HOME/zcod/work-latencyreadiness/window/out`) | Окно стабильного контроля с TLS (`$HOME/zcod/work-controldrift/window/out`) |
| --- | --- | --- |
| Пути | `CONFIRMED_NO_PATH` / `UNCONFIRMED` | `CONFIRMED_NO_PATH` / `PASS` |
| `latency_acceptance.client` | **`OBSERVED`**, `blockers=[]` | **`UNCOMPARABLE`**, `blockers=["client_latency_not_ready"]` |
| `latency_acceptance.profile` | **`UNCOMPARABLE`**, `blockers=["selective_path_unconfirmed"]` | **`UNCOMPARABLE`**, `blockers=["client_latency_not_ready"]` |
| Готовность по целям | `page=true, cdn=true` | `page=false, cdn=true` |
| Сравнение целей | обе `COMPARABLE_CLIENT_TIMES` | страница `PARTIAL` (`incomplete_series`), CDN `COMPARABLE_CLIENT_TIMES` |
| Доли отказов | нулевые | страница `+5.0` п.п. TLS, CDN `0.0` |

**`ARCHIVE_PROFILE_LATENCY=OBSERVED`** — обе комбинации воспроизведены: клиентская задержка
готова там, где готовы данные и контрольный путь; профильная задержка дополнительно требует
подтверждённого пути Selective; неполные данные закрывают оба исхода.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.1 с → `off` 4.8 с → `selective/off` 7.3 с → `preparing/probe_inbound` 22.9 с → `preparing/nfqueue` 43.2 с → **`active`** (`youtube_transport_ok`) на **54.2 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−8 943.9` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 15:43:15 — 15:45:28 | 133.8 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 15:46:34 — 15:51:07 | 273.5 с | 20 попыток / **19 успехов / 1 TLS** | 20 / 20 | да |
| A2 `off` | 15:52:27 — 15:54:40 | 133.8 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 9 мс. Объём: страница 572 470 байт за A1,
1 087 693 байта за активную серию (19 ответов), 572 470 байт за A2; CDN — 204 без тела.
Единственный отказ — TLS-таймаут страницы №9 (`112 002…115 042` мс).

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.7 / 6.9 | 182.8 / 1210.4 | 92.4 / 106.7 | 79.5 / 130.9 | 362.9 / 1400.1 |
| A1 | CDN | 0.8 / 4.5 | 181.0 / 252.1 | 52.1 / 63.4 | 0.1 / 0.2 | 234.9 / 302.7 |
| B | страница | 0.5 / 4.9 | 149.6 / 408.7 | 139.9 / 444.5 | 49.9 / 129.5 | 479.2 / 845.4 |
| B | CDN | 0.6 / 5.8 | 122.6 / 208.8 | 46.3 / 59.6 | 0.1 / 0.2 | 171.9 / 270.2 |
| A2 | страница | 0.9 / 10.2 | 267.6 / 474.9 | 98.4 / 125.1 | 76.4 / 116.7 | 442.1 / 652.5 |
| A2 | CDN | 0.7 / 6.3 | 287.8 / 534.3 | 53.3 / 61.4 | 0.1 / 0.6 | 342.7 / 592.1 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / **1** / 0 (№9) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

Таймаутов первого байта нет; `timeout_windows` содержит одну запись — TLS-таймаут страницы №9.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 13.53 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 373…+326 888` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+326 888.3` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +2 197`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `273 879` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +2 197`, `outgoing +2 171` пакет / `+394 115` байт; фон = 0 |
| Снимки профиля | 4: `−8 925.8`, `−4 119.4`, `−643.8`, `+273 835.4` мс — все `active` |
| Наблюдатель правила | 330 с; 51 строка, **все `active_with_rule`** (42 сэмпла); первая строка `−8 943.9` мс, конец наблюдения `+321 085.1` мс |

**`ROUTE_OBSERVATION=ROUTE_PRESENT_AT_SAMPLES`**, отсутствий правила нет; положительные дельты
счётчиков, нулевой фон, непрерывная очередь и `active` в четвёртом снимке дают
**`PATH_HOSTFAKESPLIT_MD5=PASS`** — оба пути подтверждены в одном окне.

## H. Журнал, атрибуция и перестройки

| Поле | Значение |
| --- | --- |
| Выборка журнала | `service_rows=60`, `writes=0` между первым и последним чтениями конфигурации |
| `WRITE_ATTRIBUTION` | **`no_rule_changes`** — записей применения нет |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` / `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** (последнее чтение очереди `+326 888` мс, пар нет) |
| `SERIES_EXPOSURE` | **observed**: длительность `273 160` мс, отсутствие `0` мс (**0.0 %**), интервалов нет, `unpaired_removals=0` |

## I. `CONTROL_DRIFT` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `result` |
| --- | --- | --- | --- |
| страница | `362.882` / `442.121` | **17.922** | **STABLE** |
| CDN | `234.891` / `342.662` | **31.451** | **STABLE** |

`control_comparable=true` при пороге `35 %`; `unstable_targets=[]`. Адрес, интервал запросов
и размеры ответов в A1/A2 совпали (`[57 247]` и `[0]`).

## J. `LATENCY_READINESS` (живое окно)

| Цель | Контроль | Клиентские замеры | Готовность | Не выполнено |
| --- | --- | --- | --- | --- |
| страница | `STABLE` (17.922 %) | `PARTIAL` (`incomplete_series`, TLS №9) | **`false`** | `client_times_incomplete_series` |
| CDN | `STABLE` (31.451 %) | `COMPARABLE_CLIENT_TIMES` (p50 `−80.2` мс) | **`true`** | — |

`client_latency_ready=false`, `client_latency_ready_by_target={"page": false, "cdn": true}`,
`not_ready_targets=["page"]`. Готовность клиентских данных не зависит от пути; путь в этом
окне подтверждён отдельно (`PATH_HOSTFAKESPLIT_MD5=PASS`).

## K. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |

Клиентская задержка не принята из-за неполной серии страницы; профильная задержка унаследовала
тот же блокер, а **`selective_path_unconfirmed` отсутствует** — путь Selective подтверждён
(`PATH_HOSTFAKESPLIT_MD5=PASS`), и это ровно тот случай контракта, где незакрыт только
клиентский блокер. Клиентская попытка №9 страницы — TLS-таймаут `112 002…115 042` мс,
интервала отсутствия в окне не было.

Примечание о сводке: первый проход драйвера вызвал `compare` с флагами пути, которые этот
подкомандовый режим не принимает, и получил `INVALID_INPUT`; сводка и `latency_acceptance`
пересчитаны тем же помощником закреплённого кандидата на сохранённых трёх сериях
(`compare-window --path-off CONFIRMED_NO_PATH --path-selective PASS`), **без новых запросов**.
Серии, счётчики, очередь, журнал и наблюдения правила не пересчитывались.

## L. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован; фон и активная серия без `probe_failed` |

## M. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 0 (`no_attributed_intervals`): `overlap_state=not_observed`,
`intersecting_requests=0`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 20 / 19 / **1** / 0 | 20 / 20 / 0 / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings`: снятие `0`/`0`, возврат `0`/`0`; `attributed_boundaries` пусты.
**`REQUEST_BOUNDARIES=NOT_OBSERVED`**. Строк `first_byte_timeout_attempts` нет.

## N. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `delta_ms` (p50 / p95) | `control_drift_ms` | `CLIENT_OUTCOMES` | `delta_pp` |
| --- | --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`) | — | — | **COMPARABLE_CLIENT_OUTCOMES** | `+5.0 / +5.0 / 0.0` (отказ / TLS / first-byte) |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−80.2` / `−189.6` | `+107.8` / `+289.4` | **COMPARABLE_CLIENT_OUTCOMES** | `0.0 / 0.0 / 0.0` |

Попытки в активной серии: страница 20 (19 успехов, 1 TLS), CDN 20 (20 успехов).
Общий `compare_window=PARTIAL`; `CLIENT_OUTCOMES=OBSERVED` (обе цели сопоставимы),
`LATENCY_TARGETS=PARTIAL` (страница неполная), дельты — клиентское время.

## O. Реконсиляция, возврат настроек и состояние шлюза

| Проверка | Результат |
| --- | --- |
| Четвёртый снимок | `active` на `+273 835.4` мс → **`RECONCILE=NOT_OBSERVED`** |
| Пятый снимок | не потребовался |
| Смена поколения sing-box | нет (`HOST_FIELDS` совпали до и после, `NRestarts=0`) |
| Сравнение профилей | **`COMPARE_PROFILES=NOT_RUN`** (один профиль) |
| Режим / состояние | `off` / `off`, `fresh=true`, `policy_matched=true` |
| Профиль / домены / пробы | `hostfakesplit_md5` / `seqovl`; 10 / 0; ключ совпал с исходным |
| Цепочки `nft` / слушатель | только `forward`, `output`, `pass`, `transit`; `no_listener` |
| Прямой контроль | страница `200` / `57 247` байт; CDN `204`; служба `HEALTHY` (`xgw 0.2.0`) |
| **`PROFILE_RESTORE`** / **`HOST_FIELDS`** | **PASS** / **MATCH** |

## Первое расхождение

Первое расхождение — TLS-таймаут страницы №9 (`112 002…115 042` мс): он закрыл страницу для
клиентской приёмки, хотя оба пути подтверждены (`PATH_OFF=CONFIRMED_NO_PATH`,
`PATH_HOSTFAKESPLIT_MD5=PASS`), контроль стабилен (17.922 % и 31.451 %) и CDN полностью
сопоставим. В итоге `LATENCY=UNCOMPARABLE` и `PROFILE_LATENCY=UNCOMPARABLE` только из-за
`client_latency_not_ready`; `selective_path_unconfirmed` в блокерах нет. Второе — техническая
особенность прогона: первый проход сводки вызвал `compare` с неподдерживаемыми флагами пути
и получил `INVALID_INPUT`, поэтому сводка пересчитана тем же помощником на сохранённых сериях
без новых запросов (серии, счётчики, очередь и журнал не затронуты). В архивном пересчёте
расхождений нет — `ARCHIVE_PROFILE_LATENCY=OBSERVED`.

## Остаток

1. `LATENCY` и `PROFILE_LATENCY` не приняты из-за одного TLS-таймаута страницы; при этом оба
   пути подтверждены — это окно даёт «чистый» случай блокера `client_latency_not_ready`.
2. В серии не было перестроек маршрута (`no_rule_changes`), поэтому блок восстановления
   (`RECOVERY_*`, `POST_SERIES_PAIRS`, `SERIES_EXPOSURE`) остаётся `NOT_OBSERVED`.
3. Сводка живого окна пересчитана на сохранённых сериях (см. K) — это единственное отклонение
   от штатного порядка, новых запросов не было.
4. Контроль стабилен по обеим целям, но CDN-дрейф 31.451 % близок к порогу 35 %; для вывода
   о стабильности нужны повторные окна.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `fca0993e` закреплён (бандл `c167e839…`), база `eff17262` совпала, все контракты
прошли (212), включая **`PROFILE_LATENCY_REPLAY=PASS`** (5 вариантов) и пересчёт
**`ARCHIVE_PROFILE_LATENCY=OBSERVED`** (окно готовности: клиент `OBSERVED`, профиль
`UNCOMPARABLE` только из-за `selective_path_unconfirmed`; окно со стабильным контролем и TLS:
оба `UNCOMPARABLE` из-за `client_latency_not_ready`). Живое окно: оба пути подтверждены
(`PATH_OFF=CONFIRMED_NO_PATH`, `PATH_HOSTFAKESPLIT_MD5=PASS`), контроль стабилен
(17.922 % и 31.451 %), но TLS-таймаут страницы №9 оставил серию неполной:
`LATENCY_READINESS` `false` по странице, `true` по CDN → **`LATENCY=UNCOMPARABLE`** и
**`PROFILE_LATENCY=UNCOMPARABLE`** с блокером `client_latency_not_ready` (без
`selective_path_unconfirmed`). `QUEUE_DURATION_LIVE=OBSERVED` (330 чтений, `+326 888` мс),
`CLIENT_OUTCOMES=OBSERVED`, `LATENCY_TARGETS=PARTIAL`. Перестроек не было
(`no_rule_changes`), блок восстановления `NOT_OBSERVED`. Исходное состояние шлюза возвращено
(`off/off`, `fresh`, политика и ключ совпали, слушателя нет, служба `HEALTHY`).
