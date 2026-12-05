# ThinkCentre · отдельные попытки с таймаутом первого байта в Selective

Окно по карточке отдельных попыток с таймаутом первого байта: наблюдатель применённой
конфигурации запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`,
три серии (10 + 20 + 20 запросов на цель), чтение NFQUEUE с шагом 1 с, **чтение правила до 330 с**,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая
**`FIRST_BYTE_ATTEMPTS_REPLAY=PASS`** (проверены оба варианта
`test_request_overlap_uses_guaranteed_and_possible_brackets` и оба варианта
`test_request_overlap_counts_both_boundary_types_but_only_one_attempt`: счётчики
`first_byte_timeouts`, строки `first_byte_timeout_attempts`, попытка на двух границах даёт одну
строку с группами `overlap`/`withdrawal`/`restoration`, возможное пересечение — строку
`unmeasured`/`bounded_possible`). Пересчёт двух архивных окон:
**`ARCHIVE_FIRST_BYTE_ATTEMPTS=OBSERVED`** — в окне с таймаутом ровно одна строка страницы №8
(`98 001…103 040` мс, группа `outside`), в окне без таких таймаутов строк нет. В рабочем окне
снятие до старта серии (`−3 620` мс) и возврат `+8 274` мс: `RECOVERY_PHASES`/`RECOVERY_PROBES`
`OBSERVED`, отсутствие `8 274` мс (3.03 %); правило отсутствовало в сэмплах наблюдателя
(`ROUTE_RULE_ABSENT_AT_SAMPLE`), поэтому `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Страница дала одну
попытку с таймаутом первого байта (№10, `126 000…131 037` мс) вне интервала отсутствия; CDN — без
отказов. `CLIENT_OUTCOMES=OBSERVED` (страница `+5.0` п.п., CDN `0.0`), `LATENCY_TARGETS=PARTIAL`,
`LATENCY=UNCOMPARABLE`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-FIRST-BYTE-ATTEMPTS-THINKCENTRE-2026-12-05`, `9361af2f8beb778a9425989151aeb4f073b7e8b0` |
| Кандидат | `d22641378afc7670b34c00633f1103cfad3793ac` |
| Родитель | `bbd3c0a1f0935ce86120272f1703b175f5ac943e` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `fdf0a2cecd0c8c57e4cdc05223a70e52188ccacc07c733a8a3cf9d7d8de6bb79` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T12:40Z — 12:51Z |
| Согласие на окно | **да** (полный авто-прогон разрешён 2026-12-05: «Полный авто-прогон», «Да, выполнить полностью»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (198 passed, 12.96 с) |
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
| `FIRST_BYTE_ATTEMPTS_REPLAY` | **PASS** (4/4 отобранных теста, 3.06 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_FIRST_BYTE_ATTEMPTS` | **OBSERVED** |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`) |
| `QUEUE_READER` | **COMPLETE** (300/300) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `−3 605.2` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (4/4) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет) |
| `SERIES_EXPOSURE` | **observed**, отсутствие `8 274` мс (3.03 %) |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=2` |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** (0 пересечений) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** |
| `CLIENT_OUTCOMES` | **OBSERVED** |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| Полный клон с `origin`, `FETCH_HEAD` | обновлён до `docs/thinkcentre-updates` |
| `TASK` (коммит карточки) | `9361af2f8beb778a9425989151aeb4f073b7e8b0` |
| SHA-256 бандла из карточки | **совпал** (`fdf0a2ce…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `d2264137` / `bbd3c0a1` — **совпали** |
| `git diff` базы `eff17262` → кандидат (`src packaging third_party vpn_ui config.example.toml`) | **пусто** |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 198 passed за 12.96 с (venv pytest 9.1.1, Python 3.12.3) |

Новый контракт `FIRST_BYTE_ATTEMPTS` проверен отдельно и явно: 4 отобранных варианта
(`…uses_guaranteed_and_possible_brackets` и `…counts_both_boundary_types_but_only_one_attempt`)
прошли за 3.06 с. **`FIRST_BYTE_ATTEMPTS_REPLAY=PASS`**. Остальные replay-исходы подтверждены
полным набором из 198 контрактов (перечень тестов — в таблицах выше).

## B. Пересчёт двух архивных окон (`ARCHIVE_FIRST_BYTE_ATTEMPTS`)

Пересчёт `xray_config_writes` на сохранённых файлах, **без новых запросов**. Идентификатор
загрузки в обоих окнах единственный и совпал с текущим (значение остаётся приватным).

| Окно | `SAVED_DETAIL` | `SAVED_SERIES` |
| --- | --- | --- |
| 1 — с таймаутом first-byte (отчёт `2026-12-05T120500Z`) | `$HOME/zcod/work-recoveryclock/window/detail/active` | `$HOME/zcod/work-recoveryclock/window/out/hostfakesplit_md5.json` |
| 2 — без таймаутов first-byte (отчёт `2026-12-05T122800Z`) | `$HOME/zcod/work-firstbyteoverlap/window/detail/active` | `$HOME/zcod/work-firstbyteoverlap/window/out/hostfakesplit_md5.json` |

Окно 1:

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Строки `first_byte_timeout_attempts` | ровно одна для страницы №8 | **одна**: `page`, попытка **8**, `98 001 — 103 040` мс, `groups=["outside"]` |
| `groups.outside.page` | 20 попыток / 16 успехов / 3 TLS / **1 first-byte** | **20 / 16 / 3 / 1** |
| CDN | ни одного first-byte | **`outside` 19 (18 успехов, 1 TLS), `unmeasured` 1 (1 успех), first-byte нет** |
| `bounded_groups.possible.cdn` | 1 / 1 | **1 / 1** |
| `overlap_state` / `crossing_requests` | `not_observed` / `0` | **`not_observed` / `0`** |
| Границы отсутствия | снятие `+2 869`, возврат `+5 044…+9 491` | **`[2 869, 2 869]`, `[5 044, 9 491]`** — попытка №8 вне интервалов |

Окно 2:

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Строки `first_byte_timeout_attempts` | отсутствуют | **отсутствуют** |
| Попытка страницы №1 внутри интервала | целиком внутри отсутствия | **`inside.page` 1 / 1**, попытка №1 `0…364` мс внутри `0…5 647` мс |
| TLS-таймауты | по обеим целям | **страница 5 (вне интервала), CDN 1** |
| `groups.outside` | — | страница 19 (14 успехов, 5 TLS), CDN 20 (19 успехов, 1 TLS) |

**`ARCHIVE_FIRST_BYTE_ATTEMPTS=OBSERVED`** — оба окна совпали с ожиданиями карточки.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.1 с → `off` 2.4 с → `selective/pending` 7.0 с → `selective/off` 9.3 с → `preparing/probe_inbound` 13.6 с → `preparing/nfqueue` 20.5 с → **`active`** (`youtube_transport_ok`) на **31.1 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−8 497.1` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 12:40:30 — 12:42:43 | 133.6 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 12:43:25 — 12:47:59 | 273.7 с | 20 попыток / **19 успехов / 1 first-byte** | 20 / 20 | да |
| A2 `off` | 12:49:18 — 12:51:31 | 133.6 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за
контрольную серию, 1 087 614 байт за активную; CDN — 204 без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 1.2 / 2.9 | 177.0 / 457.4 | 94.5 / 156.2 | 74.6 / 80.0 | 349.4 / 625.6 |
| A1 | CDN | 0.7 / 2.2 | 170.2 / 209.2 | 52.0 / 54.0 | 0.1 / 0.2 | 221.3 / 263.5 |
| B | страница | 0.8 / 7.3 | 147.5 / 505.3 | **343.6 / 440.9** | 50.3 / 101.6 | 487.5 / 682.2 |
| B | CDN | 0.8 / 1.9 | 125.6 / 246.5 | 47.8 / 52.0 | 0.1 / 0.1 | 175.6 / 307.3 |
| A2 | страница | 1.2 / 4.1 | 173.5 / 218.0 | 94.4 / 160.4 | 77.5 / 160.4 | 362.0 / 447.9 |
| A2 | CDN | 0.9 / 4.9 | 171.0 / 569.1 | 52.5 / 270.3 | 0.1 / 0.7 | 223.0 / 626.0 |

Рост `after_tls_to_first_byte` на странице в активной серии (94 → 344 мс по p50) приходится на
единственную неуспешную попытку №10 (ожидание первого байта); остальные 19 попыток уложились в
обычный диапазон.

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **1** / 0 / **1** (`curl_exit_28_first_byte`) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

Неуспешная попытка страницы — №10, `126 000…131 037` мс от старта серии, `curl_exit_28_first_byte`
(первый байт не получен; тело и TLS не завершились). Относительный интервал попытки лежит **вне**
измеренного интервала отсутствия `0…8 274` мс, пересечений с границами нет.

## G. Счётчики, очередь и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 11.95 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — 300 сэмплов (шаг 1 с), интервал `−2 542…+296 729` мс |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +1 134`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `273 709` мс |
| Счётчики пула (снимки) | `outgoing packets +1 132`, `bytes +100 247`, `queue sequence +1 134`; фон = 0 |
| Снимки профиля | 4: `−8 496.9` active, `−3 940.2` active, `−749.5` **pending `route_reconcile`**, `+274 407.1` active |
| Наблюдатель правила | 330 с; 59 строк (50 `active_with_rule`, 4 `route_reconcile`, 4 `sample`, 1 `end`); первая строка `−8 497.1` мс, конец наблюдения `+321 499.6` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие правила в сэмпле — **`−3 605.2` мс**
(запись снятия `−3 620` мс), правило вновь прочитано с **`+8 364.4`** мс (запись возврата
`+8 274` мс). Положительные дельты счётчиков и непрерывность очереди есть, но критерий
присутствия правила в сэмплах не выполнен → **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`** для всей
серии (как и требует карточка).

## H. Журнал, атрибуция, `RECOVERY_PHASES` и `RECOVERY_COVERAGE`

Выборка журнала `xgw.service`: `service_rows=83`, `writes=4`, между первым и последним чтениями
конфигурации. Все изменения **attributed** (`zapret2_route/api` и `daemon_rebuild/api`).

| Событие | Запись, мс от старта серии | Вид |
| --- | --- | --- |
| снятие №1 | `−3 620` | `daemon_rebuild`, `api` |
| возврат №1 | `+8 274` | `zapret2_route`, `api` |
| снятие №2 | `+293 591` | `daemon_rebuild`, `api` |
| возврат №2 | `+307 112` | `zapret2_route`, `api` |

| Поле `RECOVERY_PHASES` | Значение |
| --- | --- |
| `pairs` (точные) | нет |
| Пара `pairs_with_bounds` | снятие `[−3 620, −3 620]`, `withdrawal_window=before_series`; возврат `[+8 274, +8 274]`, `restoration_window=within_series` |
| Фазы пары | `route_reconcile_ms=−2 671`, `active_ms=+8 993`; от снятия до первой фазы `949` мс |
| `retained_probes` | страница `−15 159…−14 807` мс, CDN `−14 807…−14 584` мс (результаты проб сохранены по обе стороны снятия) |
| `service_probes` | нет (новых результатов проб внутри пары не было) |
| `last_rule_sample_ms` / `observer_end_ms` | отсутствуют (нет пары `after_series`) |

**`RECOVERY_COVERAGE=NOT_OBSERVED`**: пары `after_series` нет — возврат произошёл в пределах
клиентской серии (`+8 274` мс); четвёртый снимок — `active` на `+274 407.1` мс. Повторная
естественная перестройка (`daemon_rebuild` → `zapret2_route`) прошла уже после серии: снятие
`+293.6` с (в пределах чтения очереди), возврат `+307.1` с (после окончания чтения), поэтому
цепочку «возврат после серии + свежий `active` + непрерывность очереди» подтвердить нельзя.
**`LATE_LOG_LIVE=NOT_OBSERVED`**, `unattributed`/`ambiguous` — нет. `SERIES_EXPOSURE=observed`:
длительность `273 209` мс, отсутствие `8 274` мс (**3.03 %**), интервал `0…8 274` мс,
`unpaired_removals=0`, `bounded_intervals` пуст.

## I. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован; фон и активная серия без `probe_failed` |

## J. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 1 (интервал отсутствия `0…8 274` мс). `overlap_state=observed`,
`intersecting_requests=2`, `crossing_requests=0`.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | 1 / 1 / 0 / 0 | 1 / 1 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | 19 / 18 / 0 / **1** | 19 / 19 / 0 / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings`: снятие `0`/`0`, возврат `0`/`0`; `attributed_boundaries` —
возврат `[8 274]`, снятие `[]` (снятие было до начала серии). **`REQUEST_BOUNDARIES=NOT_OBSERVED`**
по обеим границам: ни одна попытка границу не пересекла.

Строки `first_byte_timeout_attempts` (сверены с журналом клиента):

| Источник | Цель | Попытка | Интервал, мс | Группы |
| --- | --- | --- | --- | --- |
| живое окно | `page` | **10** | `126 000 — 131 037` | `["outside"]` |
| архив, окно 1 | `page` | **8** | `98 001 — 103 040` | `["outside"]` |
| архив, окно 2 | — | — | — | строк нет |

Формат строки соответствует карточке: цель, номер попытки, начало и конец в миллисекундах от
старта серии и все группы; при отсутствии таймаутов список отсутствует.

## K. `LATENCY_TARGETS` (живое окно)

| Цель | Результат | `delta_ms` (p50 / p95) | `control_drift_ms` | `delta_by_control_ms` |
| --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`: `selective`) | — | — | — |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−46.5` / `−136.6` | `1.8` / `362.4` | A1: `−45.6` / `+43.8`; A2: `−47.4` / `−318.6` |

Общий `compare_window=PARTIAL`; `control_comparable=true` (относительный дрейф контрольных
половин: страница 3.5 %, CDN 0.8 %). Для страницы полная серия не сопоставима из-за
единственной неуспешной попытки (таймаут первого байта) → `LATENCY_TARGETS=PARTIAL`,
**`LATENCY=UNCOMPARABLE`**. Дельты — клиентское время.

## L. `CLIENT_OUTCOMES` (живое окно)

| Цель | Результат | A1 отказы | B отказы | A2 отказы | `delta_pp` (отказ / TLS / first-byte) | `delta_by_control_pp` |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | **1 / 20** (5.0 %) | 0 / 10 | **+5.0 / 0.0 / +5.0** | A1 `+5.0 / 0.0 / +5.0`; A2 `+5.0 / 0.0 / +5.0` |
| CDN | **COMPARABLE_CLIENT_OUTCOMES** | 0 / 10 | 0 / 20 | 0 / 10 | `0.0 / 0.0 / 0.0` | `0.0 / 0.0 / 0.0` |

Попытки в активной серии: страница 20 (19 успехов), CDN 20 (20 успехов). Дельта первого байта
`+5.0` п.п. обусловлена единственной попыткой №10. **`CLIENT_OUTCOMES=OBSERVED`** — обе цели
сопоставимы, набор адресов совпал во всех сериях.

## M. Реконсиляция и общее состояние

| Проверка | Результат |
| --- | --- |
| Четвёртый снимок | `active` на `+274 407.1` мс → **`RECONCILE=NOT_OBSERVED`** |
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

Первое наблюдаемое расхождение — **правило отсутствует уже в первом сэмпле наблюдателя**:
снятие записано на `−3 620` мс, первое отсутствие прочитано на `−3 605.2` мс, возврат — на
`+8 274` мс. Из-за этого получен `ROUTE_RULE_ABSENT_AT_SAMPLE`, и путь профиля остаётся
`UNCONFIRMED` при положительных дельтах счётчиков и непрерывной очереди. Второе расхождение —
единственная неуспешная попытка страницы №10 (`126 000…131 037` мс, `curl_exit_28_first_byte`);
она лежит вне измеренного интервала отсутствия `0…8 274` мс, строки
`first_byte_timeout_attempts` относят её к группе `outside`, причинной связи с перестройками
не подтверждено. Числовых ожиданий для живой серии карточка не задаёт; в архивных пересчётах
расхождений нет.

## Остаток

1. Пары `after_series` нет: возврат случился в пределах серии; повторная перестройка
   (`+293.6` / `+307.1` с) целиком вне клиентской серии, её возврат — уже после окончания
   чтения очереди, поэтому `RECOVERY_COVERAGE` остаётся `NOT_OBSERVED`.
2. `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`: критерий присутствия правила в сэмплах не выполнен,
   хотя счётчики и очередь согласованы.
3. Причина таймаута первого байта на странице (попытка №10) не установлена: в этом же окне
   CDN и остальные 19 попыток страницы успешны, TLS-таймаутов нет.
4. `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE` — серия страницы неполная из-за одной
   неуспешной попытки.
5. Смена поколения sing-box не наблюдалась; `COMPARE_PROFILES=NOT_RUN` (один профиль).

## Итог

Кандидат `d2264137` закреплён (бандл `fdf0a2ce…`), база `eff17262` совпала, все контракты
прошли (198), включая **`FIRST_BYTE_ATTEMPTS_REPLAY=PASS`** и пересчёт
**`ARCHIVE_FIRST_BYTE_ATTEMPTS=OBSERVED`** (окно с таймаутом: одна строка страницы №8
`98 001…103 040` мс, группа `outside`; окно без таймаутов: строк нет). Живое окно: снятие до
серии `−3 620` мс, возврат `+8 274` мс (`RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`,
отсутствие 3.03 %), правило отсутствовало в сэмплах → `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`;
одна попытка страницы с таймаутом первого байта (№10, вне интервала) дала `CLIENT_OUTCOMES`
`+5.0` п.п., `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`. Исходное состояние шлюза
возвращено (`off/off`, `fresh`, политика и ключ совпали, слушателя нет, служба `HEALTHY`).
