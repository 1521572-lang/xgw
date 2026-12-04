# ThinkCentre · разброс доли отказов HTTPS Selective между окнами

Окно по карточке разброса исходов: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`OUTCOME_SPREAD_REPLAY=PASS`** (три окна с разными долями отказов,
суммарные попытки, общие дельты и наблюдаемый диапазон каждой цели). Пересчёт трёх сохранённых
окон (`ARCHIVE_OUTCOME_SPREAD`) дал **`OBSERVED`**: 60 + 60 попыток на цель, страница
**`+15` п.п.** (диапазон `+5…+30`), CDN **`+1.667` п.п.** (диапазон `0…+5`), контроль 0/60.
В рабочем окне были две естественные перестройки правила (`daemon_rebuild` → `zapret2_route`),
`RECOVERY_PHASES=OBSERVED`, подтверждённое отсутствие 17 365 мс (6.36 %); клиентские исходы снова
сопоставимы (`CLIENT_OUTCOMES=OBSERVED`, страница и CDN по `+5.0` п.п.), задержка `PARTIAL` по
обеим целям. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-OUTCOME-SPREAD-THINKCENTRE-2026-12-04`, `cddf33f0fd5efb23bd9f332c8de8cb1c209a2925` |
| Кандидат | `63ad51fd90a321e568f7a7dcc8fd725d99eaeef0` |
| Родитель | `b2f9dbddd9bf2282faa6f293f91c1a200c7e01bc` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `13e74e5cc8399399e1e8bd1c52c77368b7c1fe8c9eab7275ad2dd063a07d95e5` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T16:48Z — 16:59Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (185 passed) |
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
| `OUTCOME_WINDOWS_REPLAY` | **PASS** |
| `OUTCOME_SPREAD_REPLAY` | **PASS** (`test_compare_outcome_windows_reports_observed_delta_ranges`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_OUTCOME_SPREAD` | **OBSERVED** (страница `+15` п.п., CDN `+1.667` п.п., диапазоны `+5…+30` и `0…+5`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+11.3` с) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1225`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (49 сэмплов; первое отсутствие `+11 332` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (4/4; `service_rows=88`, `writes=4`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** (все записи совпали точно) |
| `RECOVERY_PHASES` | **OBSERVED**: две пары `+11 306` → `+18 738` и `+82 280` → `+92 213` |
| `RECOVERY_PROBES` | **OBSERVED**: `service_probes={}`, `retained_probes` — страница и CDN в обеих парах |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273189`, подтверждённое отсутствие **17 365 мс** (6.36 %), `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=3` (страница №2, страница №7, CDN №7 — все успешны) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.14` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 19/20, CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+5.0` п.п.), CDN `COMPARABLE_CLIENT_OUTCOMES` (`+5.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-outcome-spread-20261204` → `63ad51fd` |
| Кандидат / родитель | `63ad51fd` / `b2f9dbdd` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 185 passed за 12.68 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_compare_outcome_windows_reports_observed_delta_ranges` | три окна с разными долями отказов: суммарные попытки, общие дельты и `delta_pp_range` (min/max) каждой цели | **PASS** |
| `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks` | суммарные попытки, дельты окон, разный адрес страницы при сопоставимом CDN, отклонение повторного окна | **PASS** |
| `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | полные попытки с отказами/TLS и таймаутом процесса | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) | одиночный таймаут, несовпадения адреса/размеров/расписания | **PASS** |
| CLI `compare-window` | стандартные три файла и неполный вход | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `test_selective_unpaired_withdrawal_before_start_extends_into_series` | границы подсчёта снятий внутри и вне серии | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3 варианта) | `before_series`, `straddles_series_start`, пара до старта вне сводки | **PASS** |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (2 варианта) | свежие `service_probes` и `retained_probes` | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | полный CLI по изолированным данным | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя и открытый остаток | **PASS** |

## B. Пересчёт трёх сохранённых окон (`ARCHIVE_OUTCOME_SPREAD`)

Сравнены три тройки серий с подтверждённым путём и фактическими сериями 10 + 20 + 10 на цель
(помощник `docs.helpers.selective_https_latency compare-outcome-windows`, без новых запросов):

| Поле | Значение |
| --- | --- |
| `SAVED_FIRST` | `$HOME/zcod/work-recoverystart/window/out` — окно отчёта `2026-12-04T124500Z` (recovery-start), путь приватный |
| `SAVED_SECOND` | `$HOME/zcod/work-exposurescope/window/out` — окно отчёта `2026-12-04T155200Z` (exposure-scope), путь приватный |
| `SAVED_THIRD` | `$HOME/zcod/work-outcomewindows/window/out` — окно отчёта `2026-12-04T163800Z` (outcome-windows), путь приватный |
| `ARCHIVE_OUTCOME_SPREAD` | **OBSERVED** (обе цели `COMPARABLE_CLIENT_OUTCOMES`) |

| Цель | Попытки активные / контрольные | Отказы активные | `delta_pp` (отказ / TLS) | `delta_pp_range` (min…max) | Дельты окон |
| --- | --- | --- | --- | --- | --- |
| страница | 60 / 60 | **9** TLS-таймаутов (2 + 1 + 6) | **`+15.0` / `+15.0`** п.п. | **`+5.0…+30.0`** п.п. | `+10.0`, `+5.0`, `+30.0` |
| CDN | 60 / 60 | **1** TLS-таймаут (1 + 0 + 0) | **`+1.667` / `+1.667`** п.п. | **`0.0…+5.0`** п.п. | `+5.0`, `0.0`, `0.0` |
| объединённый контроль | — | **0 / 60** на цель | — | — | — |

Все ожидаемые по карточке значения совпали: 60 активных и 60 контрольных попыток на цель,
2 + 1 + 6 TLS-таймаутов страницы, 1 + 0 + 0 CDN, дельты `+15` п.п. и `+1.667` п.п., диапазоны
`+5…+30` и `0…+5` п.п., контроль без отказов. Общая дельта лежит между минимумом и максимумом
окон; дельты каждого окна сохранены отдельно.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 7.0 с → `preparing/probe_inbound` 11.1 с → `preparing/nfqueue` 15.6 с → `active` (`youtube_transport_ok`) на **29.9 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 378 мс; CDN — `204`, 263 мс |
| **Первое чтение наблюдателя** | **`−9 554.2` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 362.543 / 227.007 | 625.711 / 320.849 | 133.65 | 3 |
| `hostfakesplit_md5` | 20 + 20 | **19 / 19** | 2 (`curl_exit_28_tls`) | 484.842 / 179.867 | 603.504 / 353.904 | 273.62 | 13 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 381.019 / 233.174 | 431.450 / 527.036 | 133.63 | 7 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 087 693 байта
(19 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +18.476` / `p95 −194.261` мс,
CDN `p50 +6.167` / `p95 +206.187` мс; относительный дрейф `p50` — 4.85 % / 2.64 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.357 / 6.285 | 176.075 / 254.625 | 98.848 / 115.588 | 76.758 / 362.711 |
| `off-before` | CDN | 1.087 / 3.469 | 171.796 / 231.576 | 51.142 / 86.348 | 0.138 / 5.887 |
| `hostfakesplit_md5` | страница | 0.778 / 3.760 | 150.579 / 321.661 | 139.104 / 377.607 | 56.146 / 196.871 |
| `hostfakesplit_md5` | CDN | 0.922 / 4.754 | 131.909 / 300.244 | 47.777 / 59.794 | 0.095 / 0.202 |
| `off-after` | страница | 0.691 / 1.679 | 178.260 / 206.412 | 92.644 / 154.374 | 76.812 / 134.340 |
| `off-after` | CDN | 0.690 / 2.014 | 181.029 / 471.689 | 51.497 / 54.563 | 0.092 / 0.556 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| CDN | 8 | `curl_exit_28_tls` | 105.001 — 108.031 | вне интервалов отсутствия (второй интервал закончился на `+92.2` с) |
| страница | 9 | `curl_exit_28_tls` | 112.000 — 115.032 | вне интервалов отсутствия |

Оба таймаута — вне измеренных интервалов отсутствия правила.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −9.05 | `active` | 40 / 3 798 | 40 |
| 2 (фон после, +4.60 с) | −4.45 | `active` | 40 / 3 798 | 40 |
| 3 (до серии) | −0.65 | `active` | 40 / 3 798 | 40 |
| 4 (после серии) | **+274.33** | **`active`** (`youtube_transport_ok`) | 1 256 / 222 369 | 1 265 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1216`, `rule_bytes +218 571`, `packet_ids +1225` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1225`, последнее положительное `+273 488` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 16:51:12 — 16:56:12 UTC |
| 4-й снимок | `+1.14` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 49 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+11 332` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — наблюдатель зафиксировал отсутствие
правила на `+11.3` с (первая естественная перестройка). Счётчики при этом положительные, фон
нулевой, слушатель непрерывен.

## F. Журнал, атрибуция и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 310.3 с; строк — 90 |
| Строк службы между первым и последним чтениями | **88** (`service_rows=88`) |
| Записей применения Xray | **4** (`writes=4`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +20 886 | +20 860 | **+11 306** | `daemon_rebuild` | `api` | **`attributed`** |
| 2 | возвращено | +28 374 | +28 292 | **+18 738** | `zapret2_route` | `api` | **`attributed`** |
| 3 | снято | +91 883 | +91 834 | **+82 280** | `daemon_rebuild` | `api` | **`attributed`** |
| 4 | возвращено | +101 810 | +101 767 | **+92 213** | `zapret2_route` | `api` | **`attributed`** |

`LATE_LOG_LIVE=NOT_OBSERVED`: все записи совпали точно; `unattributed`, `ambiguous`,
`no_rule_changes`, `inconclusive`, `BLOCKED_READ` не возникали.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 189** |
| `attributed_absence_ms` / доля | **17 365** / **6.36 %** |
| `attributed_intervals` | `+11 306 — +18 738` (7.43 с) и `+82 280 — +92 213` (9.93 с) |
| `untimed_intervals` | нет |
| `unpaired_removals` / вне серии | **0** / **0** (поле вне серии отсутствует) |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — две полные измеренные пары:

| Пара | Снятие | Возврат | Первое `route_reconcile` | Первое `active` | `service_probes` | `retained_probes` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `+11 306` | `+18 738` | `+12 248` | `+19 535` | `{}` | страница `−17 716…−17 338` (378 мс), CDN `−17 338…−17 075` (263 мс) |
| 2 | `+82 280` | `+92 213` | `+85 275` | `+92 868` | `{}` | страница `−17 717…−17 339`, CDN `−17 338…−17 075` |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пар нет (`service_probes={}`); обе штатные пробы
(страница 378 мс, CDN 263 мс) завершились до старта серии и сохранены как `retained_probes` в обеих
парах — метки совпали в свежих снимках `active` до снятия и после возврата.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.62 с, 49 сэмплов маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует; снятия/возвраты — штатные `daemon_rebuild` / `zapret2_route` |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **observed** |
| `intersecting_requests` | **3** |
| `overlap_reason` | — |
| Измеренных пар | **2** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | **2 / 2 / 0** (страница №2 `14 001—14 437`, №7 `84 002—84 658`) | **1 / 1 / 0** (CDN №7 `91 003—91 263`) |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 18 / 17 / 1 | 19 / 18 / 1 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+11 306`, `+82 280`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` (`+18 738`, `+92 213`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Три попытки, целиком попавшие в интервалы отсутствия правила (страница №2, страница №7, CDN №7),
завершились **успешно**; обе границы перестроек живыми запросами не пересекались.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Общий результат пары — **`PARTIAL`**; официальные дельты не рассчитывались, потому что обе
активные серии неполные (по одному TLS-таймауту). **`LATENCY=UNCOMPARABLE`**. Контрольные
половины полные и сопоставимые, но для вывода о задержке нужны полные активные серии.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |

**`CLIENT_OUTCOMES=OBSERVED`**: полное расписание, обе цели сопоставимы. Это окно — четвёртое
с подтверждённым путём для будущего объединения: доля отказов страницы `5 %`, CDN `5 %` (в первые
три окна CDN давал 0 %). Дельты относятся к этому окну и малой выборке.

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.14` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений); обе перестройки прошли с сохранением
слушателя. Смены поколения sing-box не было — `HOST_FIELDS=MATCH` (`xgw.service`,
`xgw-xray.service`, `xgw-singbox-green.service`: те же InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 11.67 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+11.3` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1225`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (49 сэмплов, первое отсутствие `+11 332` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (4/4) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (две пары: `+11 306→+18 738`, `+82 280→+92 213`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` в обеих парах) |
| `SERIES_EXPOSURE` | **observed** (17 365 мс, 6.36 %, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=3`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+5.0` п.п., CDN `+5.0` п.п., обе цели сопоставимы |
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

1. **`OUTCOME_SPREAD_REPLAY=PASS` — новая ветка разброса**: `delta_pp_range` (min/max) считается
   по окнам рядом с общей дельтой по всем попыткам.
2. **`ARCHIVE_OUTCOME_SPREAD=OBSERVED`**: три сохранённых окна дали 60 + 60 попыток на цель,
   страница `+15` п.п. (9 TLS / 60, диапазон `+5…+30`), CDN `+1.667` п.п. (1 / 60, диапазон
   `0…+5`), контроль 0/60 — все ожидаемые значения совпали, дельты окон `10/5/30` и `5/0/0`.
3. **Две естественные перестройки в одном окне**: пары `+11 306→+18 738` и `+82 280→+92 213`,
   `RECOVERY_PHASES=OBSERVED`, отсутствие 17 365 мс (6.36 %), `RECOVERY_PROBES=OBSERVED`
   с удержанными пробами страницы (378 мс) и CDN (263 мс).
4. **Три клиентские попытки внутри интервалов отсутствия успешны** (страница №2, страница №7,
   CDN №7); оба TLS-таймаута — вне интервалов. Путь не подтверждён из-за отсутствия правила
   в чтении на `+11.3` с.
5. **`CLIENT_OUTCOMES=OBSERVED`**: страница и CDN по `+5.0` п.п. — CDN впервые дал отказ
   в активной серии; окно станет четвёртым для будущего разброса.

## Остаток

- Собрать окно с полными сериями по обеим целям при подтверждённом пути — тогда `LATENCY_TARGETS`
  даст живые дельты и `LATENCY=OBSERVED`.
- Добавить четвёртое окно (`$HOME/zcod/work-outcomespread/window/out`) в следующее объединение:
  ожидаемые доли страницы/ CDN `5 % / 5 %` расширят наблюдаемый диапазон CDN.
- Дождаться окна с пересечением границы перестройки живым запросом (сейчас `crossing_requests=0`
  при трёх попытках внутри интервалов).

## Итог

Окно выполнено: контракты прошли (185 passed; `OUTCOME_SPREAD_REPLAY`, `OUTCOME_WINDOWS_REPLAY`,
`EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`,
`RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`,
`FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS).
Наблюдатель стартовал до фоновых снимков, первое чтение (`−9.55` с) показывало правило; допуск —
29.9 с. В окне прошли две естественные перестройки: снятия `daemon_rebuild` на `+11 306` и
`+82 280` мс, возвраты `zapret2_route` на `+18 738` и `+92 213` мс — **`RECOVERY_PHASES=OBSERVED`**,
отсутствие 17 365 мс (6.36 %), **`RECOVERY_PROBES=OBSERVED`**; счётчики серии `+1216` пакета,
`+218 571` байт при нулевом фоне; слушатель непрерывен (300/300). Путь не подтверждён
(`UNCONFIRMED`). Клиентские серии: страница 19/20, CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`**
(обе цели `+5.0` п.п.), `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.
**`ARCHIVE_OUTCOME_SPREAD=OBSERVED`**: три сохранённых окна дали страница `+15` п.п. (диапазон
`+5…+30`), CDN `+1.667` п.п. (диапазон `0…+5`), контроль 0/60. Исходное состояние возвращено,
шлюз `HEALTHY`, поля служб совпали.
