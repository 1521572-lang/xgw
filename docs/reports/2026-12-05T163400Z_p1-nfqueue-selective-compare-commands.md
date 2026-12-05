# ThinkCentre · согласованность команд сравнения Selective

Окно по карточке согласованности команд сравнения: наблюдатель применённой конфигурации
запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии
(10 + 20 + 20 запросов на цель), чтение очереди до 330 с с шагом 1 с, чтение правила до 330 с,
четыре снимка и полная выборка журнала `xgw.service`. Все контракты фазы A прошли, включая новый
**`COMPARE_COMMANDS_REPLAY=PASS`** — варианты
`test_compare_window_reports_client_and_profile_latency_acceptance` для каждой команды и
`test_compare_requires_split_control_when_path_verdicts_are_provided`: `compare-window` и
`compare --off-after` при одинаковых путях и данных дают одинаковый результат, а при двух сериях
флаги пути отклоняются с указанием требуемого `--off-after`. Пересчёт на сохранённых сериях
предыдущего окна: **`ARCHIVE_COMPARE_COMMANDS=OBSERVED`** — обе команды вернули код 0 и
**байт-в-байт одинаковую** сводку (`cmp` без расхождений), `control_comparable=true`,
готовность `page=false, cdn=true`, оба `latency_acceptance` `UNCOMPARABLE` с единственной
причиной `client_latency_not_ready`.

Живое окно было насыщенным: **три** перестройки маршрута (снятие до серии `−5 503` мс с
возвратом `+6 546`; точная пара `+211 213 → +234 277`; пара со снятием в серии `+257 368` и
возвратом `+277 484` после серии), **одно пересечение границы** (`crossing_requests=1`:
попытка страницы №16 перекрыла снятие `+211 213` мс и завершилась TLS-таймаутом), суммарное
отсутствие `45 602` мс (**16.68 %**). **`COMPARE_COMMANDS_LIVE=MATCH`** — обе команды на
сохранённых сериях живого окна дали одинаковый результат. Четвёртый снимок был `pending
route_reconcile`, пятый — `active` (`RECONCILE=SNAPSHOT_UNCONFIRMED`), пара после серии
покрыта `RECOVERY_COVERAGE=OBSERVED`. Путь `UNCONFIRMED` (`ROUTE_RULE_ABSENT_AT_SAMPLE`),
поэтому `LATENCY=UNCOMPARABLE` (`client_latency_not_ready`) и `PROFILE_LATENCY=UNCOMPARABLE`
(`client_latency_not_ready` + `selective_path_unconfirmed`). `QUEUE_DURATION_LIVE=OBSERVED`
(330 чтений, последняя метка `+327 464` мс). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-COMPARE-COMMANDS-THINKCENTRE-2026-12-05`, `f5348262e00e743f3d805fb561c92dbf03eac06a` |
| Кандидат | `d23bd7fdb6e3b23d932820f172f8d9f9c462dd7e` |
| Родитель | `fca0993e2fe71fd3fdc0b0ea9628fb16c7543582` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `55852860bb93cd0f84a758c1cdb64230514b84063acc34346615da4900a20fc2` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T16:15Z — 16:28Z |
| Согласие на окно | **да** (автопрогон разрешён 2026-12-05; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only` до 330 с), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (218 passed, 19.78 с) |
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
| `COMPARE_COMMANDS_REPLAY` | **PASS** (11/11 отобранных тестов, 3.96 с) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (оба варианта чтения) |
| `ARCHIVE_COMPARE_COMMANDS` | **OBSERVED** (выводы обеих команд совпали байт-в-байт) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`) |
| `QUEUE_READER` | **COMPLETE** (330/330) |
| `QUEUE_DURATION_LIVE` | **OBSERVED** (последняя метка `+327 464` мс) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `−3 639` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (7/7) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (1 точная пара + 2 пары с границами) |
| `RECOVERY_PROBES` | **OBSERVED** (только `retained_probes`) |
| `RECOVERY_COVERAGE` | **OBSERVED** (пара `after_series`, `last_rule_sample_ms=306 821`, `observer_end_ms=319 062`) |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** (пара начинается в серии, целиком после серии нет) |
| `SERIES_EXPOSURE` | **observed**, отсутствие `45 602` мс (16.68 %), `unpaired_removals_outside_series=1` |
| `REQUEST_OVERLAP` | **observed**, `intersecting_requests=8` |
| `REQUEST_BOUNDARIES` | **observed**, `crossing_requests=1` (снятие, страница №16) |
| `RECONCILE` | **SNAPSHOT_UNCONFIRMED** (4-й снимок `pending`, 5-й `active`) |
| `CONTROL_DRIFT` | **стабилен**: страница `STABLE` 13.167 %, CDN `STABLE` 1.509 %, `control_comparable=true` |
| `LATENCY_READINESS` | **NOT READY** — страница `false` (неполная серия), CDN `true` |
| **`LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready"]` |
| **`PROFILE_LATENCY`** | **UNCOMPARABLE** — `blockers=["client_latency_not_ready", "selective_path_unconfirmed"]` |
| `LATENCY_TARGETS` | **PARTIAL** (страница `incomplete_series`, CDN `COMPARABLE_CLIENT_TIMES`) |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+10.0` п.п. TLS, CDN `0.0`) |
| `COMPARE_COMMANDS_LIVE` | **MATCH** (обе команды на сериях окна дали одинаковый результат) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (смены поколений нет) |

## A. Закрепление и контракты

| Проверка | Результат |
| --- | --- |
| `TASK` (коммит карточки) | `f5348262e00e743f3d805fb561c92dbf03eac06a` |
| SHA-256 бандла из карточки | **совпал** (`55852860…`) |
| `bundle verify` | **PASS** (требуется база `ef0ef9da…`) |
| Кандидат / родитель | `d23bd7fd` / `fca0993e` — **совпали** |
| `git diff` базы `eff17262` → кандидат | **пусто** (`src packaging third_party vpn_ui config.example.toml`) |
| `LIVE_BASE` | **PASS** — 6/6 файлов совпали с `/opt/xgw/lib/xgw` |
| `CONTRACTS` | **PASS** — 218 passed за 19.78 с (venv pytest 9.1.1, Python 3.12.3) |

Новые контракты `COMPARE_COMMANDS` проверены отдельно и явно: 11 отобранных вариантов
`test_compare_window_reports_client_and_profile_latency_acceptance` (для `compare-window` и
`compare`) и `test_compare_requires_split_control_when_path_verdicts_are_provided` — **PASS**
за 3.96 с; **`COMPARE_COMMANDS_REPLAY=PASS`**. Первый запуск фазы A в этом окне прервался из-за
внешней очистки `/tmp` (pytest-каталог `pytest-of-xxx` исчез во время прогона: 65 ошибок
`FileNotFoundError` при 153 пройденных); повторный запуск с приватным `TMPDIR` прошёл полностью
(218 passed), пины и бандл не менялись.

## B. Сверка команд сравнения трёх серий (`ARCHIVE_COMPARE_COMMANDS`)

Команды на сохранённых сериях предыдущего окна (отчёт `2026-12-05T160700Z`,
`$HOME/zcod/work-profilelatency/window/out`, `PATH_OFF=CONFIRMED_NO_PATH`,
`PATH_HOSTFAKESPLIT_MD5=PASS`), **без новых запросов**:

~~~text
compare-window .../out --path-off CONFIRMED_NO_PATH --path-selective PASS   (rc=0)
compare off-before.json hostfakesplit_md5.json --off-after off-after.json \
        --path-off CONFIRMED_NO_PATH --path-selective PASS                  (rc=0)
cmp → расхождений нет (файлы идентичны байт-в-байт)
~~~

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Коды возврата | обе команды `0` | **0 / 0** |
| Идентичность сводок | одинаковые | **идентичны** |
| `control_comparable` | `true` | **`true`** |
| Готовность по целям | `page=false, cdn=true` | **`page=false, cdn=true`** |
| `latency_acceptance.client` | `UNCOMPARABLE` | **`UNCOMPARABLE`**, `blockers=["client_latency_not_ready"]` |
| `latency_acceptance.profile` | `UNCOMPARABLE` | **`UNCOMPARABLE`**, тот же единственный блокер |
| Серия страницы | TLS-таймаут №9 | **TLS-таймаут №9** (из отчёта окна) |

**`ARCHIVE_COMPARE_COMMANDS=OBSERVED`** — обе команды теперь принимают флаги пути и дают
согласованный результат, включая `latency_acceptance`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/pending` 0.2 с → `off` 5.1 с → `selective/pending` 7.6 с → `selective/off` 9.9 с → `preparing/probe_inbound` 16.6 с → `preparing/nfqueue` 21.3 с → **`active`** (`youtube_transport_ok`) на **47.6 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Первое чтение правила | **`−11 018.8` мс** относительно старта серии; правило **присутствовало** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Интервал UTC | Длительность | Страница | CDN | Совпадение адресов |
| --- | --- | --- | --- | --- | --- |
| A1 `off` | 16:16:02 — 16:18:15 | 134.0 с | 10 / 10 | 10 / 10 | да |
| B `hostfakesplit_md5` | 16:19:18 — 16:23:51 | 273.8 с | 20 попыток / **18 успехов / 2 TLS** | 20 / 20 | да |
| A2 `off` | 16:25:44 — 16:27:58 | 134.0 с | 10 / 10 | 10 / 10 | да |

Интервал 7 с, максимальное запаздывание старта ≤ 4 мс. Объём: страница 572 470 байт за A1,
1 030 446 байт за активную серию (18 ответов), 572 470 байт за A2; CDN — 204 без тела.

## E. Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` | Итог `p50` / `p95` |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | страница | 0.9 / 3.3 | 249.4 / 408.0 | 105.5 / 156.3 | 79.4 / 116.6 | 450.1 / 644.3 |
| A1 | CDN | 1.3 / 5.7 | 229.6 / 286.5 | 56.3 / 63.0 | 0.1 / 0.1 | 283.6 / 346.3 |
| B | страница | 0.8 / 4.6 | 190.8 / 474.6 | 111.0 / 227.1 | 53.1 / 219.7 | 361.9 / 922.4 |
| B | CDN | 0.7 / 5.0 | 217.7 / 303.0 | 50.2 / 59.6 | 0.1 / 0.3 | 269.6 / 360.3 |
| A2 | страница | 0.6 / 9.5 | 270.8 / 592.2 | 154.1 / 174.7 | 82.9 / 130.0 | 518.3 / 826.9 |
| A2 | CDN | 1.4 / 5.3 | 226.6 / 430.7 | 55.5 / 68.0 | 0.1 / 2.3 | 287.9 / 485.3 |

## F. Отказы клиента

| Цель | A1: попытки / отказы / TLS / first-byte | B: попытки / отказы / TLS / first-byte | A2: попытки / отказы / TLS / first-byte |
| --- | --- | --- | --- |
| страница | 10 / 0 / 0 / 0 | 20 / **2** / **2** / 0 (№5, №16) | 10 / 0 / 0 / 0 |
| CDN | 10 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |

TLS-таймауты страницы: №5 `56 000…59 075` мс (вне интервалов отсутствия) и №16
`210 000…213 046` мс — она **пересекает снятие** `+211 213` мс (граница внутрь запроса) и
относится к группе `overlap`. Таймаутов первого байта нет; строк
`first_byte_timeout_attempts` нет.

## G. Счётчики, очередь, длительность чтения и путь профиля

| Проверка | Результат |
| --- | --- |
| A1 `off` | политика совпала, цепочки `forward/output/pass/transit`, ядерной очереди нет, слушателя нет |
| A2 `off` | штатный возврат, `fresh`, политика совпала, `no_listener` через 33.14 с, цепочки обычные, ядерной очереди нет |
| Чтение NFQUEUE | **COMPLETE** — **330/330** сэмплов (шаг 1 с), интервал `−2 191…+327 464` мс |
| **`QUEUE_DURATION_LIVE`** | **OBSERVED** — чтение продолжалось после `+300 000` мс (последняя метка `+327 463.9` мс, 330 чтений, `rc=0`) |
| Непрерывность | **CONTINUOUS** — 275 сэмплов, `packet_ids +995`, `kernel_drops=0`, `socket_drops=0`, последний слушатель `274 342` мс |
| Счётчики пула (снимки) | положительные дельты серии: `queue sequence +995`, `outgoing +995` пакетов / `+84 275` байт; фон = 0 |
| Снимки профиля | 5: `−11 513.1` active, `−4 964.7` active, `−547.3` **pending**, `+275 389.2` **pending**, `+283 482.1` active |
| Наблюдатель правила | 330 с; 55 строк; первая строка `−11 018.8` мс, конец наблюдения `+319 058.4` мс |

**`ROUTE_RULE_ABSENT_AT_SAMPLE`**: первое отсутствие в сэмпле — **`−5 419` мс**
(запись снятия `−5 503`); правило возвращено `+6 658` (запись `+6 546`). Далее снятие
`+211 280` / возврат `+234 318`; снятие `+257 447` / возврат `+277 498`; в конце —
снятие `+304 704` **без возврата** до конца наблюдения (`+319 058`).
Положительные дельты счётчиков и непрерывность очереди есть, но критерий присутствия правила
в сэмплах не выполнен → **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`** для всей серии.

## H. Журнал, атрибуция, `RECOVERY_PHASES`, `RECOVERY_COVERAGE` и `POST_SERIES_PAIRS`

Выборка журнала `xgw.service`: `service_rows=127`, `writes=7`; все изменения **attributed**.

| Событие | Запись, мс от старта серии | Вид |
| --- | --- | --- |
| снятие №1 | `−5 503` | `daemon_rebuild`, `api` |
| возврат №1 | `+6 546` | `zapret2_route`, `api` |
| снятие №2 | `+211 213` | `daemon_rebuild`, `api` |
| возврат №2 | `+234 277` | `zapret2_route`, `api` |
| снятие №3 | `+257 368` | `daemon_rebuild`, `api` |
| возврат №3 | `+277 484` | `zapret2_route`, `api` |
| снятие №4 | `+304 699` | `daemon_rebuild`, `api` (возврата до конца наблюдения нет) |

| Поле `RECOVERY_PHASES` | Значение |
| --- | --- |
| `pairs` (точные) | **одна**: `+211 213 → +234 277` (фазы `route_reconcile +213 650`, `active +235 167`) |
| `pairs_with_bounds` | **две**: `[−5 503] → [+6 546]` (`before_series`, фазы `route_reconcile −4 565`, `active +7 386`) и `[+257 368] → [+277 484]` (`restoration_window=after_series`, фазы `route_reconcile +258 387`, `active +279 334`, `last_rule_sample_ms=306 821`, `observer_end_ms=319 062`) |
| `retained_probes` | для пар — страница/CDN около `−18 800…−23 300` мс и `+181 170…+181 855` мс |
| `service_probes` | нет |

| Поле | Значение |
| --- | --- |
| `RECOVERY_COVERAGE` | **OBSERVED** — пара `after_series` покрыта: снятие `[257 368]`, возврат `[277 484]`, `last_rule_sample_ms=306 821`, `observer_end_ms=319 062`, `active +279 334` |
| `POST_SERIES_PAIRS` | **NOT_OBSERVED** — пара начинается внутри серии (`+257 368`), целиком после серии пары нет |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | отсутствие `45 602` мс (**16.68 %**), интервалы `0…6 546`, `211 213…234 277`, `257 368…273 360`; `paired_absence_bounds_ms` нет; `bounded_intervals` нет (все границы точные); `unpaired_removals=0`, **`unpaired_removals_outside_series=1`** (снятие `+304 699` без возврата) |
| `RECONCILE` | **SNAPSHOT_UNCONFIRMED** — 4-й снимок `pending/route_reconcile` на `+275 389.2` мс, 5-й `active` на `+283 482.1` мс (задержка ≈`8.1` с); `route_reconciled_ms` не вычислен |

Снятие `+304 699` мс произошло после серии и после четвёртого/пятого снимков; возврата правила
до конца наблюдения (`+319 062` мс) не было — это и есть `unpaired_removals_outside_series=1`.

## I. `CONTROL_DRIFT` и `LATENCY_READINESS` (живое окно)

| Цель | `p50` A1 / A2, мс | `p50_drift_pct` | `CONTROL_DRIFT` | Клиентские замеры | `LATENCY_READINESS` |
| --- | --- | --- | --- | --- | --- |
| страница | `450.056` / `518.299` | **13.167** | **STABLE** | `PARTIAL` (`incomplete_series`, TLS №5/№16) | **`false`** (`client_times_incomplete_series`) |
| CDN | `283.582` / `287.928` | **1.509** | **STABLE** | `COMPARABLE_CLIENT_TIMES` (p50 `−16.4` мс) | **`true`** |

`control_comparable=true` при пороге `35 %`; `client_latency_ready=false`,
`client_latency_ready_by_target={"page": false, "cdn": true}`, `not_ready_targets=["page"]`.

## J. `LATENCY` и `PROFILE_LATENCY` (живое окно)

| Поле | `result` | `blockers` |
| --- | --- | --- |
| `latency_acceptance.client` | **`UNCOMPARABLE`** | **`["client_latency_not_ready"]`** |
| `latency_acceptance.profile` | **`UNCOMPARABLE`** | **`["client_latency_not_ready", "selective_path_unconfirmed"]`** |

Клиентская задержка не принята из-за неполной серии страницы (два TLS-таймаута); профильная
дополнительно требует подтверждённого пути Selective, а правило в этом окне отсутствовало
в сэмплах (`ROUTE_RULE_ABSENT_AT_SAMPLE`). **`COMPARE_COMMANDS_LIVE=MATCH`**: `compare-window`
и `compare --off-after` на сохранённых сериях этого окна вернули одинаковую сводку
(флаг `COMPARE_COMMANDS_REPLAY` подтверждён контрактами, живая проверка — совпадением вывода).

## K. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Результат |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** — в полной серии естественного отказа штатной пробы не было |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** — событий `fallback` нет, четыре списка попыток пусты |
| `fallback` в журнале | не зафиксирован |

## L. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

Измеренных пар — 3. `overlap_state=observed`, `intersecting_requests=8`,
**`crossing_requests=1`**.

| Группа | Страница: попытки / успехи / TLS / first-byte | CDN: попытки / успехи / TLS / first-byte |
| --- | --- | --- |
| `inside` | **3 / 3 / 0 / 0** | **4 / 4 / 0 / 0** |
| `overlap` | **1 / 0 / 1 / 0** (№16, пересекает снятие `+211 213`) | 0 / 0 / 0 / 0 |
| `outside` | 16 / 15 / **1** / 0 (TLS №5) | 16 / 16 / 0 / 0 |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

`boundary_crossings`: снятие — страница `1 / 0 / 1`, CDN `0`; возврат — `0`/`0`.
**`REQUEST_BOUNDARIES=observed`**: `crossing_requests=1`, подтверждённые границы
`withdrawal=[211 213, 257 368]`, `restoration=[6 546, 234 277]`. Попытка №16 началась
`210 000` мс, то есть до снятия `211 213`, и закончилась `213 046` — граница попала внутрь
запроса; TLS-таймаут не позволяет утверждать причинную роль, но номинальное пересечение
зафиксировано. Строк `first_byte_timeout_attempts` нет.

## M. `LATENCY_TARGETS` и `CLIENT_OUTCOMES` (живое окно)

| Цель | `LATENCY_TARGETS` | `delta_ms` (p50 / p95) | `control_drift_ms` | `CLIENT_OUTCOMES` | `delta_pp` |
| --- | --- | --- | --- | --- | --- |
| страница | **PARTIAL** (`incomplete_series`) | — | — | **COMPARABLE_CLIENT_OUTCOMES** | `+10.0 / +10.0 / 0.0` (отказ / TLS / first-byte) |
| CDN | **COMPARABLE_CLIENT_TIMES** | `−16.4` / `−30.5` | `+4.3` / `+139.1` | **COMPARABLE_CLIENT_OUTCOMES** | `0.0 / 0.0 / 0.0` |

Попытки в активной серии: страница 20 (18 успехов, 2 TLS), CDN 20 (20 успехов).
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

Первое расхождение — **правило отсутствует в сэмплах наблюдателя** уже с `−5 419` мс
(запись снятия `−5 503`); в серии было три перестройки, а последнее снятие `+304 699` мс
осталось без возврата до конца наблюдения. Из-за этого путь `UNCONFIRMED`, а `PROFILE_LATENCY`
получил второй блокер `selective_path_unconfirmed` (в отличие от прошлого окна, где путь был
подтверждён). Второе — **пересечение границы**: попытка страницы №16 (`210 000…213 046` мс)
перекрыла снятие `+211 213` мс и завершилась TLS-таймаутом; это первый подтверждённый
`crossing_requests=1` в серии окон. Третье — четвёртый снимок был `pending route_reconcile`,
пятый `active` (через ≈8.1 с), но `route_reconciled_ms` не вычислен →
`RECONCILE=SNAPSHOT_UNCONFIRMED`. Техническая особенность: первый запуск фазы A прервался
внешней очисткой `/tmp` (ошибки pytest `FileNotFoundError`), повторный запуск с приватным
`TMPDIR` прошёл 218 контрактов. В архивной сверке команд расхождений нет —
`ARCHIVE_COMPARE_COMMANDS=OBSERVED` (идентичные выводы обеих команд).

## Остаток

1. `LATENCY` и `PROFILE_LATENCY` `UNCOMPARABLE`: страница не готова (2 TLS-таймаута), профиль
   дополнительно без подтверждённого пути; CDN-сравнение полное и сопоставимое (p50 `−16.4` мс).
2. `RECONCILE=SNAPSHOT_UNCONFIRMED`: четвёртый снимок `pending`, пятый `active`, но
   `route_reconciled_ms` не вычислен; пара `after_series` при этом покрыта
   (`RECOVERY_COVERAGE=OBSERVED`, `last_rule_sample_ms=306 821`).
3. `unpaired_removals_outside_series=1`: снятие `+304 699` мс без возврата до конца наблюдения;
   это событие вне клиентской серии, на её границы не влияет.
4. `POST_SERIES_PAIRS=NOT_OBSERVED`: пара начинается внутри серии, поэтому целиком после серии
   пар нет (в отличие от прошлых окон).
5. Первый запуск фазы A прерван внешней очисткой `/tmp`; окно и пины не затронуты, повторный
   прогон чистый. Смена поколения sing-box не наблюдалась.

## Итог

Кандидат `d23bd7fd` закреплён (бандл `55852860…`), база `eff17262` совпала, все контракты
прошли (218), включая **`COMPARE_COMMANDS_REPLAY=PASS`** (11/11) и
**`ARCHIVE_COMPARE_COMMANDS=OBSERVED`** (обе команды сравнения трёх серий дают идентичную
сводку, в т.ч. `latency_acceptance`); живая проверка — **`COMPARE_COMMANDS_LIVE=MATCH`**.
Живое окно: три перестройки (`−5 503→+6 546`, `+211 213→+234 277`, `+257 368→+277 484`),
отсутствие `45 602` мс (16.68 %), `crossing_requests=1` (страница №16 пересекла снятие
`+211 213`), `RECOVERY_COVERAGE=OBSERVED` (пара `after_series`, `last_rule_sample_ms=306 821`),
`RECONCILE=SNAPSHOT_UNCONFIRMED` (4-й снимок `pending`, 5-й `active`), `QUEUE_DURATION_LIVE`
`OBSERVED` (330 чтений, `+327 464` мс), `CLIENT_OUTCOMES=OBSERVED` (страница `+10.0` п.п. TLS,
CDN `0.0`), `LATENCY_TARGETS=PARTIAL`. Путь `UNCONFIRMED`, поэтому `LATENCY` и `PROFILE_LATENCY`
`UNCOMPARABLE` (`client_latency_not_ready`; у профиля ещё `selective_path_unconfirmed`).
Исходное состояние шлюза возвращено (`off/off`, `fresh`, политика и ключ совпали, слушателя
нет, служба `HEALTHY`).
