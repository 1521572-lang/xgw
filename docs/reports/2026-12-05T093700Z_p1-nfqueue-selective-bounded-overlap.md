# ThinkCentre · клиентские запросы при известных границах отсутствия правила

Окно по карточке границ пересечения: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`BOUNDED_OVERLAP_REPLAY=PASS`** (`request_overlap` сверяет попытки
с гарантированным и возможным интервалами отсутствия правила). В рабочем окне перестройка снова
попала **до старта серии**: снятие записано на `−3 032` мс, возврат — на `+7 130` мс; окно
относится к ветке `before_series` (`RECOVERY_PHASES` дало пару с границами, возможный интервал
`0…7 130` мс, подтверждённое отсутствие `7 130` мс = 2.61 %). Пересечения: страница №1 целиком
внутри интервала (успех), CDN №1 пересёк возврат (успех, `crossing_requests=1`). Клиентские исходы
сопоставимы (`CLIENT_OUTCOMES=OBSERVED`: страница `+15.0` п.п. отказов / `+10.0` TLS, CDN
`+5.0/+5.0`), задержка `PARTIAL` по обеим целям. Пересчёт прошлого окна
(`ARCHIVE_BOUNDED_OVERLAP`) дал **`OBSERVED`** — все ожидаемые метрики и категории совпали.
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-BOUNDED-OVERLAP-THINKCENTRE-2026-12-05`, `58a57ee61f377a6c7bf434cdbadfd219c192c0d5` |
| Кандидат | `9873914ce0e619ff75cb75a151dfb7e52255b8f1` |
| Родитель | `abe53ff7766c53b8963657ce600249abda88297b` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `aff65aed584150ed5cbbe7df34e6ef253eed962365b64efd011fc01a878946fe` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T09:24Z — 09:35Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (188 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** |
| `RECOVERY_PROBES_REPLAY` | **PASS** (2/2 варианта) |
| `RECOVERY_START_REPLAY` | **PASS** (3/3 варианта) |
| `CLIENT_OUTCOMES_REPLAY` | **PASS** |
| `EXPOSURE_SCOPE_REPLAY` | **PASS** (2 теста) |
| `OUTCOME_WINDOWS_REPLAY` / `OUTCOME_SPREAD_REPLAY` / `OUTCOME_PATH_REPLAY` / `UNCONFIRMED_OUTCOMES_REPLAY` | **PASS** |
| `ABSENCE_BOUNDS_REPLAY` | **PASS** |
| `BOUNDED_OVERLAP_REPLAY` | **PASS** (`test_request_overlap_uses_guaranteed_and_possible_brackets`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_BOUNDED_OVERLAP` | **OBSERVED** (диапазон `46 903…48 227`, точные пары `26 451` мс, интервалы `205 097…226 873` / `206 421…226 873`, все три попытки — `inside`, успешны) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`; правило отсутствовало в чтении на `−1.9` с, 4-й снимок `active`) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1065`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (43 сэмпла; первое отсутствие `−1 903` мс, ещё до старта серии) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2; `service_rows=70`, `writes=2`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** — пара с границами: снятие `−3 032` (`before_series`) → возврат `+7 130` (`within_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 544 мс и CDN 199 мс) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273159`, отсутствие **7 130 мс** (2.61 %), интервал `0…7 130`, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=2` (страница №1 внутри, CDN №1 с пересечением возврата) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: observed** (CDN №1, успех); `crossing_requests=1` |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+0.68` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 17/20, CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+15.0` отказов / `+10.0` TLS), CDN (`+5.0` / `+5.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-bounded-overlap-20261205` → `9873914c` |
| Кандидат / родитель | `9873914c` / `abe53ff7` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 188 passed за 12.43 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_request_overlap_uses_guaranteed_and_possible_brackets` | точные пределы длительности, полное и частичное пересечение гарантированного интервала, попадание только в возможный интервал, запрос вне интервалов | **PASS** |
| `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets` | сумма точной пары и пар с границами чтений | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно окно, повтор), `…reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_…` | группы и диапазоны окон, исходы | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `…before_start_extends_into_series` | границы подсчёта снятий | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3), `…identify_a_probe_result_retained_across_withdrawal` (2), `…preserve_late_withdrawal_and_post_series_restoration` | пары через старт, пробы, запоздавшее снятие | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `…counts_both_boundary_types…`, `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения, границы, запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт прошлого окна (`ARCHIVE_BOUNDED_OVERLAP`)

Сохранённый комплект окна с тремя перестройками (`hostfakesplit_md5.json`, `route.jsonl`,
`writes.jsonl`) пересчитан помощником `xray_config_writes` без новых запросов:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-absencebounds/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-absencebounds/window/detail/active` (приватный каталог) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходных записях XGW (значение приватно) |
| `ARCHIVE_BOUNDED_OVERLAP` | **OBSERVED** |
| `paired_absence_bounds_ms` | **`46 903…48 227` мс** |
| `attributed_absence_ms` | **26 451 мс** (две точные пары) |
| `bounded_intervals` | **возможный `205 097…226 873`**, **гарантированный `206 421…226 873`** |
| `intersecting_requests` | **4** (прежние точные интервалы: страница №11, №19; CDN №18, №19) |

| Попытка (точные времена исходной серии) | Категория `bounded_groups` | Результат |
| --- | --- | --- |
| страница №16 (`210 000—210 359`) | **`inside`** (гарантированный интервал) | успех |
| CDN №16 (`217 000—217 255`) | **`inside`** | успех |
| страница №17 (`224 000—224 367`) | **`inside`** | успех |

Категории `bounded_groups`: `inside` — страница 2/2 успеха, CDN 1/1 успех; `overlap` и `possible` —
по нулю. Все три попытки целиком попали в гарантированный интервал отсутствия и завершились
успешно, как и в предшествующем отчёте; четыре запроса в точных интервалах по-прежнему учтены
в `intersecting_requests`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 4.4 с → `preparing/probe_inbound` 12.9 с → `preparing/nfqueue` 15.1 с → `active` (`youtube_transport_ok`) на **23.8 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 544 мс; CDN — `204`, 199 мс |
| **Первое чтение наблюдателя** | **`−7 884.1` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 335.829 / 214.576 | 386.768 / 236.645 | 133.49 | 1 |
| `hostfakesplit_md5` | 20 + 20 | **17 / 19** | 4 (2 TLS, 1 first-byte, 1 TLS CDN) | 488.994 / 149.326 | 1860.613 / 195.483 | 273.45 | 2 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 323.166 / 210.214 | 623.381 / 223.466 | 133.46 | 5 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 973 199 байт
(17 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 −12.663` / `p95 +236.613` мс,
CDN `p50 −4.362` / `p95 −13.179` мс; относительный дрейф `p50` — 3.77 % / 2.03 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.848 / 1.189 | 167.706 / 181.778 | 93.132 / 145.629 | 74.325 / 76.478 |
| `off-before` | CDN | 0.799 / 2.840 | 162.894 / 177.321 | 49.785 / 58.557 | 0.085 / 0.119 |
| `hostfakesplit_md5` | страница | 0.434 / 1.626 | 104.117 / 1316.437 | 351.429 / 411.354 | 46.249 / 131.837 |
| `hostfakesplit_md5` | CDN | 0.494 / 0.879 | 103.612 / 151.303 | 44.867 / 47.617 | 0.071 / 0.459 |
| `off-after` | страница | 0.447 / 3.775 | 159.743 / 381.307 | 90.215 / 153.654 | 73.934 / 359.851 |
| `off-after` | CDN | 0.863 / 2.645 | 160.324 / 174.126 | 48.032 / 57.637 | 0.080 / 0.139 |

### Ошибки клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| CDN | 9 | `curl_exit_28_tls` | 119.000 — 122.018 | вне интервала перестройки |
| страница | 12 | `curl_exit_28_tls` | 154.000 — 157.019 | вне интервала |
| страница | 14 | **`curl_exit_28_first_byte`** | 182.000 — 187.019 | вне интервала; первый живой отказ этого вида |
| страница | 18 | `curl_exit_28_tls` | 238.000 — 241.026 | вне интервала |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −7.81 | `active` | 42 / 3 859 | 42 |
| 2 (фон после, +4.06 с) | −3.75 | `active` | 42 / 3 859 | 42 |
| 3 (до серии) | −0.47 | **`pending`** (`route_reconcile`) | 42 / 3 859 | 42 |
| 4 (после серии) | **+273.84** | **`active`** (`youtube_transport_ok`) | 1 107 / 99 773 | 1 107 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`SNAPSHOT_UNCONFIRMED`** (третий снимок — `pending route_reconcile`) |
| Дельты по снимкам | фон `0/0`; серия `+1065` пакетов, `+95 914` байт; ID ядра `+1065` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1065`, последнее положительное `+273 388` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 09:27:18 — 09:32:18 UTC |
| 4-й снимок | `+0.68` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 43 сэмпла, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `−1 903` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — правило отсутствовало уже в первом
сэмпле (`−1.9` с, снятие произошло до старта серии), а снимок «до серии» застал
`pending route_reconcile`. Счётчики при этом положительные, фон нулевой, слушатель непрерывен.

## F. Журнал, атрибуция и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.0 с; строк — 81 |
| Строк службы между первым и последним чтениями | **70** (`service_rows=70`) |
| Записей применения Xray | **2** (`writes=2`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +4 866 | +4 852 | **−3 032** (до старта серии) | `daemon_rebuild` | `api` | **`attributed`** |
| 2 | возвращено | +15 037 | +15 014 | **+7 130** | `zapret2_route` | `api` | **`attributed`** |

`LATE_LOG_LIVE=NOT_OBSERVED`: обе записи совпали точно.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 159** |
| `attributed_absence_ms` / доля | **7 130** / **2.61 %** |
| `attributed_intervals` | **`0 — +7 130`** (открыт слева: снятие до старта серии) |
| `paired_absence_bounds_ms` / `bounded_intervals` | нет / нет (пара в границах `before_series`, но внутри серии обе границы точные) |
| `unpaired_removals` / вне серии | **0** / **0** |
| `absent_at_first_read` | **false** (первое чтение — за 7.88 с до старта, правило было) |

**`RECOVERY_PHASES=OBSERVED`** — одна пара в `pairs_with_bounds`:

| Поле | Значение |
| --- | --- |
| `withdrawal_bounds_ms` / `withdrawal_window` | `[-3 032, -3 032]` / **`before_series`** |
| `restoration_bounds_ms` / `restoration_window` | `[7 130, 7 130]` / **`within_series`** |
| Первое свежее `route_reconcile` | **`−1 903`** (чтение ещё до старта серии) |
| Первое свежее `active` | **`+7 661`** |
| `service_probes` / `retained_probes` | `{}` / страница 544 мс, CDN 199 мс |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пары нет; обе штатные пробы завершились до старта
серии и сохранены как `retained_probes` (метки совпали в свежих снимках `active` до снятия и после
возврата). Пара относится к ветке «снятие до начала измерения», что подтверждает
`RECOVERY_START_REPLAY` живыми данными.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.45 с, 43 сэмпла маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active` или `pending`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **observed** |
| `intersecting_requests` | **2** |
| `overlap_reason` | — |
| Измеренных пар | **1** |
| `crossing_requests` | **1** |
| `bounded_groups` | `{}` (в этом окне нет пар с границами чтений) |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | **1 / 1 / 0** (страница №1, `0—349` мс) | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | **1 / 1 / 0** (CDN №1, `7 001—7 166`) |
| `outside` | 19 / 16 / 2 (+1 `first-byte`) | 19 / 18 / 1 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`−3 032`, до серии) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (граница вне серии) |
| `restoration` (`+7 130`) | 0 / 0 / 0 | **1 / 1 / 0** (CDN №1) | **observed** |

Страница №1 целиком попала в интервал отсутствия правила и **успешно** получила `200`; CDN №1
пересёк возврат правила на `+7 130` и тоже завершился успешно. Остальные отказы (2 TLS + 1
first-byte у страницы, 1 TLS у CDN) — вне интервала.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 17/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Общий результат пары — **`PARTIAL`**; **`LATENCY=UNCOMPARABLE`**. Контрольные половины полные и
сопоставимые; у страницы `p95` вырос из-за одного медленного ответа (1 861 мс).

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 3 / 0** | **0 / 2 / 0** | **`+15.0` / `+10.0`** | `+15.0/+10.0` и `+15.0/+10.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы. Один отказ страницы —
`curl_exit_28_first_byte` (не TLS), поэтому дельта отказов `+15` п.п. выше дельты TLS `+10` п.п.
Путь не подтверждён (снятие до серии, `pending` в снимке «до серии»).

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+0.68` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` после серии не возникал, пятого снимка не
требовалось. Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box
не было — `HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`:
те же InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 13.63 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1065`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (43 сэмпла, первое отсутствие `−1 903` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (пара `before_series` → `within_series`: `−3 032` → `+7 130`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 544 мс, CDN 199 мс) |
| `SERIES_EXPOSURE` | **observed** (7 130 мс, 2.61 %, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=2`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration observed** (CDN №1); `crossing_requests=1` |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+15.0` / `+10.0` п.п., CDN `+5.0` / `+5.0` п.п. |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## M. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0,
`youtube_transport_probe` выключена. `nft -j list table inet xgw_guard` — только
`forward/output/pass/transit`; таблица ядра пуста; панель отвечает `200`; прямой контрольный
HTTPS — страница `200` (57 247 байт), CDN `204`; служба `HEALTHY`, `xgw 0.2.0`; поля служб до и
после окна совпали.

## Первое расхождение

1. **`BOUNDED_OVERLAP_REPLAY=PASS`** — новая ветка: попытки сверяются с гарантированным
   и возможным интервалами отсутствия правила.
2. **`ARCHIVE_BOUNDED_OVERLAP=OBSERVED`**: диапазон `46 903…48 227` мс, точные пары `26 451` мс,
   возможный интервал `205 097…226 873`, гарантированный `206 421…226 873`; страница №16,
   страница №17 и CDN №16 — все `inside` гарантированного интервала и все успешны;
   `intersecting_requests` по-прежнему 4.
3. **Впервые в живом окне ветка `before_series`**: снятие записано на `−3 032` мс (до старта
   серии), возврат — на `+7 130` мс; `RECOVERY_PHASES` дал пару с границами, подтверждённое
   отсутствие внутри серии `7 130` мс (2.61 %), `route_reconcile` наблюдался на `−1 903` мс.
4. **Страница №1 внутри интервала и CDN №1 на возврате — успешны**: `intersecting_requests=2`,
   `crossing_requests=1` с восстановлением (`restoration observed`).
5. **Первый живой `curl_exit_28_first_byte`** (страница №14, 182–187 с): отказы страницы `+15` п.п.
   против TLS `+10` п.п.; остальные три отказа — TLS, все вне интервала отсутствия.

## Остаток

- Собрать окно с подтверждённым путём и полными сериями — для `LATENCY=OBSERVED`.
- Проверить `bounded_groups` живым окном, где возврат задан границами чтений (сейчас в живом окне
  пара с точным возвратом, поэтому `bounded_groups={}`).
- Проследить, повторяется ли `curl_exit_28_first_byte` — это отдельный вид отказа, не TLS.

## Итог

Окно выполнено: контракты прошли (188 passed; `BOUNDED_OVERLAP_REPLAY`, `ABSENCE_BOUNDS_REPLAY`,
`UNCONFIRMED_OUTCOMES_REPLAY`, `OUTCOME_PATH/SPREAD/WINDOWS`, `EXPOSURE_SCOPE_REPLAY`,
`CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`,
`RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`,
`LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых
снимков, первое чтение (`−7.88` с) показывало правило; допуск — 23.8 с. Снятие произошло до старта
серии (`−3 032` мс), возврат — на `+7 130` мс: `RECOVERY_PHASES=OBSERVED` (ветка `before_series`),
`RECOVERY_PROBES=OBSERVED`, подтверждённое отсутствие `7 130` мс (2.61 %); счётчики серии `+1065`
пакетов, `+95 914` байт при нулевом фоне; слушатель непрерывен (300/300). Путь не подтверждён
(`SNAPSHOT_UNCONFIRMED`). Пересечения: `intersecting_requests=2`, `crossing_requests=1`
(восстановление пересечено CDN №1, успех). Клиентские серии: страница 17/20 (2 TLS + 1 first-byte),
CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`** (страница `+15.0`/`+10.0` п.п., CDN `+5.0`/`+5.0` п.п.),
`LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`. **`ARCHIVE_BOUNDED_OVERLAP=OBSERVED`**:
прошлое окно дало ровно ожидаемые интервалы и категории. Исходное состояние возвращено, шлюз
`HEALTHY`, поля служб совпали.
