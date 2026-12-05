# ThinkCentre · таймаут первого байта относительно перестроек Selective

Окно по карточке пересечения таймаутов первого байта с интервалами отсутствия правила:
наблюдатель применённой конфигурации запускается до фоновых снимков, затем `off` →
`hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель), чтение NFQUEUE с шагом
1 с, **чтение правила до 330 с**, четыре снимка и полная выборка журнала `xgw.service`. Все
контракты фазы A прошли, включая **`FIRST_BYTE_OVERLAP_REPLAY=PASS`** (`first_byte_timeouts`
считается в каждой группе пересечения, включая возможное пересечение, `unmeasured` и обе границы;
попытка на двух границах даёт один `crossing_requests`). Пересчёты: **`ARCHIVE_RECOVERY_CLOCK`
= OBSERVED** (монотонные метки: `last_rule_sample_ms=288 438`, `active_ms=286 811`,
`route_reconcile_ms=267 304`, стенной пересчёт `288 439` отдельно) и **`ARCHIVE_FIRST_BYTE_OVERLAP`
= OBSERVED** (в группе `outside` страницы 20 попыток / 16 успехов / 3 TLS / **1 first-byte**,
попытка №8 `98 001…103 040` мс вне интервалов `+2 869` и `+5 044…+9 491`; CDN — 19 вне
интервала + 1 успешная в `unmeasured`, без first-byte; `overlap_state=not_observed`,
`crossing_requests=0`). В рабочем окне — снятие до старта серии (`−2 683` мс) и возврат `+5 647`:
`RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`, отсутствие 5 647 мс (2.07 %); таймаутов первого
байта в этом окне нет. Страница дала 5 TLS-таймаутов из 20, CDN — 1; `CLIENT_OUTCOMES=OBSERVED`
(страница `+25.0` п.п., CDN `+5.0` п.п.), `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-FIRST-BYTE-OVERLAP-THINKCENTRE-2026-12-05`, `c57e3c6e37fb58d531dffa178625aa950c28ca48` |
| Кандидат | `bbd3c0a1f0935ce86120272f1703b175f5ac943e` |
| Родитель | `20223f826504d064a94b648483bd7bdea3912927` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `6b6b165c170bb15dd663d65475d74f3a8d949b90fd4a325afc39d7cbb4bc24c0` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T12:15Z — 12:26Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (198 passed) |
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
| `ABSENCE_BOUNDS_REPLAY` / `BOUNDED_OVERLAP_REPLAY` / `FIRST_BYTE_REPLAY` | **PASS** |
| `RECOVERY_CLOCK_REPLAY` | **PASS** (8 вариантов, сдвиг стенных меток не меняет монотонные границы) |
| `FIRST_BYTE_OVERLAP_REPLAY` | **PASS** (`test_request_overlap_uses_guaranteed_and_possible_brackets` и `test_request_overlap_counts_both_boundary_types_but_only_one_attempt` с отдельным счётчиком `first_byte_timeouts`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_RECOVERY_CLOCK` | **OBSERVED** (пара `after_series` `+266 303→+286 029`; `route_reconcile_ms=267304`, `active_ms=286811`, `last_rule_sample_ms=288438`, `observer_end_ms` нет, `route_reconciled_ms=13195`, очередь непрерывна) |
| `ARCHIVE_FIRST_BYTE_OVERLAP` | **OBSERVED** (`outside.page`: 20 / 16 / 3 TLS / **1 first-byte**, попытка №8; CDN 19 вне + 1 `unmeasured`, без first-byte; `overlap_state=not_observed`, `crossing_requests=0`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`; правило отсутствовало в первом сэмпле `−857` мс) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1853`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (44 сэмпла; первое отсутствие `−857` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2; `service_rows=65`, `writes=2`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** — пара `before_series`: снятие `−2 683` → возврат `+5 647` (`within_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 1 152 мс, CDN 253 мс) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет: 4-й снимок `active`, возврата после серии не было; очередь непрерывна) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273244`, отсутствие **5 647 мс** (2.07 %), интервал `0…5 647`, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=1` (страница №1 внутри, успех); `first_byte_timeouts` во всех группах — 0 |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.30` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 15/20, CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+25.0` / `+25.0`, first-byte 0), CDN (`+5.0` / `+5.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-first-byte-overlap-20261205` → `bbd3c0a1` |
| Кандидат / родитель | `bbd3c0a1` / `20223f82` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 198 passed за 13.90 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_request_overlap_uses_guaranteed_and_possible_brackets` (оба варианта) | `first_byte_timeouts` в каждой группе, включая возможное пересечение и `unmeasured`; группы без таких таймаутов не содержат поле | **PASS** |
| `test_request_overlap_counts_both_boundary_types_but_only_one_attempt` | попытка, пересёкшая обе границы, даёт один `crossing_requests` и отдельный `first_byte_timeouts` в обеих сводках | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` (8 вариантов) | монотонные метки, `last_rule_sample_ms`, `observer_end_ms`, свежий `active` | **PASS** |
| `test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range` | дельта `first_byte_timeout` в одном и нескольких окнах | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно, повтор), `…reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_…` | группы и диапазоны окон | **PASS** |
| `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets`, `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure` | границы длительности | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3), `…identify_a_probe_result_retained_across_withdrawal` (2) | пары и удержанные пробы | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения и запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_zapret2.py::test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт возврата после серии (`ARCHIVE_RECOVERY_CLOCK`)

Использованы приватные файлы окна отчёта `2026-12-05T111700Z` из
`$HOME/zcod/work-firstbyte/window/detail/active` и `$HOME/zcod/work-firstbyte/window/out`
(идентификатор загрузки — единственный в исходных записях XGW).

| Поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Пара `after_series` | `+266 303` → `+286 029` | **найдена** (`withdrawal_bounds_ms=[266303,266303]`, `restoration_bounds_ms=[286029,286029]`) |
| `route_reconcile_ms` | `267 304` | **`267 304`** |
| `active_ms` | `286 811` | **`286 811`** (свежий `active` через 782 мс после записи возврата) |
| `last_rule_sample_ms` | `288 438` (монотонно) | **`288 438`** |
| Пересчёт по стенным | `288 439` отдельно | **`288 439`** (разница 1 мс — округление) |
| `observer_end_ms` | отсутствует | **отсутствует** (старый журнал) |
| `route_reconciled_ms` | `13 195` | **`13 195`** |
| Очередь | непрерывна | **`CONTINUOUS`** (`packet_ids +902`) |

**`ARCHIVE_RECOVERY_CLOCK=OBSERVED`** — все проверяемые значения совпали; расхождение монотонной
и стенной меток (1 мс) объяснено и приведено отдельно.

## C. Пересчёт пересечений first-byte (`ARCHIVE_FIRST_BYTE_OVERLAP`)

Приватные файлы окна отчёта `2026-12-05T120500Z` (`route.jsonl`, `writes.jsonl`, `queue.jsonl`,
серия и снимки), пересчёт `xray_config_writes` без новых запросов:

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| `groups.outside.page` | 20 попыток / 16 успехов / 3 TLS / **1 `first_byte_timeouts`** | **20 / 16 / 3 / 1** |
| Попытка №8 | `98 001…103 040` мс | **`98 001 — 103 040`** мс |
| Границы отсутствия | снятие `+2 869`, возврат `+5 044…+9 491` | `withdrawal_bounds_ms=[2869,2869]`, `restoration_bounds_ms=[5044,9491]` — попытка №8 вне обоих интервалов |
| CDN | 19 вне интервала, 1 успешная в `unmeasured`, без first-byte | **`outside` 19 (18 успехов, 1 TLS), `unmeasured` 1 (1 успех)**, поля `first_byte_timeouts` нет |
| `overlap_state` / `crossing_requests` | `not_observed` / `0` | **`not_observed` / `0`** |

Дополнительно `bounded_groups.possible.cdn = 1 / 1` (та же успешная попытка CDN в возможном
интервале отсутствия). **`ARCHIVE_FIRST_BYTE_OVERLAP=OBSERVED`**.

## D. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 10.0 с → `preparing/probe_inbound` 20.6 с → `preparing/nfqueue` 28.7 с → `active` (`youtube_transport_ok`) на **37.8 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 1 152 мс; CDN — `204`, 253 мс |
| **Первое чтение наблюдателя** | **`−7 138.2` мс** от старта серии, правило **присутствует**; первый сэмпл (`−857` мс) уже без правила |

## E. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 344.245 / 225.094 | 429.427 / 277.201 | 133.61 | 8 |
| `hostfakesplit_md5` | 20 + 20 | **15 / 19** | 6 (5 TLS у страницы, 1 TLS у CDN) | 457.813 / 201.909 | 701.287 / 334.999 | 273.60 | 8 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 354.987 / 225.546 | 384.956 / 275.061 | 133.56 | 11 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 858 705 байт
(15 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +10.742` / `p95 −44.471` мс,
CDN `p50 +0.452` / `p95 −2.140` мс; относительный дрейф `p50` — 3.03 % / 0.20 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.830 / 4.583 | 175.361 / 207.875 | 92.573 / 153.820 | 76.799 / 87.735 |
| `off-before` | CDN | 0.919 / 9.366 | 172.531 / 225.571 | 51.412 / 55.213 | 0.084 / 0.207 |
| `hostfakesplit_md5` | страница | 0.989 / 4.749 | 142.685 / 249.620 | 336.299 / 377.556 | 42.503 / 150.472 |
| `hostfakesplit_md5` | CDN | 0.704 / 4.657 | 156.659 / 285.284 | 47.925 / 58.225 | 0.100 / 0.338 |
| `off-after` | страница | 1.366 / 8.617 | 180.467 / 212.055 | 94.395 / 101.791 | 76.916 / 82.531 |
| `off-after` | CDN | 0.831 / 1.650 | 175.483 / 224.001 | 50.608 / 54.968 | 0.090 / 0.191 |

### Отказы клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.002 — 17.051 | вне интервала отсутствия |
| страница | 5 | `curl_exit_28_tls` | 56.000 — 59.034 | вне интервала |
| страница | 7 | `curl_exit_28_tls` | 84.001 — 87.045 | вне интервала |
| страница | 9 | `curl_exit_28_tls` | 112.000 — 115.049 | вне интервала |
| страница | 14 | `curl_exit_28_tls` | 182.008 — 185.050 | вне интервала |
| CDN | 18 | `curl_exit_28_tls` | 245.000 — 248.053 | вне интервала |

Таймаутов ожидания первого байта в этом окне нет — все `first_byte_timeouts` во всех группах
равны нулю.

## F. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.22 | `active` | 54 / 5 152 | 54 |
| 2 (фон после, +4.60 с) | −3.62 | `active` | 54 / 5 152 | 54 |
| 3 (до серии) | −0.44 | **`pending`** (`route_reconcile`) | 54 / 5 152 | 54 |
| 4 (после серии) | **+274.54** | **`active`** (`youtube_transport_ok`) | 1 794 / 531 975 | 1 907 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`SNAPSHOT_UNCONFIRMED`** (третий снимок `pending route_reconcile`) |
| Дельты по снимкам | фон `0/0`; серия `+1853` пакетов, `+526 823` байт; ID ядра `+1853` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1853`, последнее положительное `+274 127` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 12:18:28 — 12:23:28 UTC |
| 4-й снимок | `+1.30` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 44 сэмпла, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `−857` мс; чтение правила до 330 с |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — правило отсутствовало в первом
сэмпле (`−0.86` с), снимок «до серии» застал `pending route_reconcile`. Счётчики положительные,
фон нулевой, слушатель непрерывен.

## G. Журнал, атрибуция, `RECOVERY_PHASES` и `RECOVERY_COVERAGE`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 333.6 с; строк — 79 |
| Строк службы между первым и последним чтениями | **65** (`service_rows=65`) |
| Записей применения Xray | **2** (`writes=2`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись/чтение) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +4 531 | +4 455 | **−2 683** (до старта серии) | `daemon_rebuild` | `api` | `attributed` |
| 2 | возвращено | +12 853 | +12 785 | **+5 647** | `zapret2_route` | `api` | `attributed` |

`LATE_LOG_LIVE=NOT_OBSERVED`: обе записи совпали точно.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 244** |
| `attributed_absence_ms` / доля | **5 647** / **2.07 %** |
| `attributed_intervals` | **`0 — +5 647`** (открыт слева: снятие до старта серии) |
| `bounded_intervals` / `paired_absence_bounds_ms` | нет / нет |
| `unpaired_removals` / вне серии | **0** / **0** |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — одна пара `before_series`:

| Поле | Значение |
| --- | --- |
| `withdrawal_bounds_ms` / `withdrawal_window` | `[-2 683, -2 683]` / **`before_series`** |
| `restoration_bounds_ms` / `restoration_window` | `[5 647, 5 647]` / **`within_series`** |
| Фазы | `route_reconcile −1 789` (чтение ещё до старта серии), `active +6 534` |
| `last_rule_sample_ms` / `observer_end_ms` | не активируются (пара `within_series`) |
| `service_probes` / `retained_probes` | `{}` / страница 1 152 мс, CDN 253 мс |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пары нет; обе штатные пробы завершились до старта
серии и сохранены как `retained_probes`.

**`RECOVERY_COVERAGE=NOT_OBSERVED`**: пары `after_series` в этом окне нет — 4-й снимок `active`
(`youtube_transport_ok`) через `+1.30` с после конца серии; возврата после серии не было, очередь
непрерывна. Поля `last_rule_sample_ms`/`observer_end_ms` для покрытия не применимы.

## H. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.60 с, 44 сэмпла, 4 снимка) штатный отказ пробы не зафиксирован: снимки 1–2 и 4 `active`, 3-й `pending`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует |

## I. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` / `intersecting_requests` | **observed** / **1** |
| Измеренных пар | **1** |
| `crossing_requests` | **0** |
| `bounded_groups` | `{}` (пар с границами чтений нет) |

| Группа | Страница: попыток / успехов / TLS / **first-byte** | CDN: попыток / успехов / TLS / **first-byte** |
| --- | --- | --- |
| `inside` | **1 / 1 / 0 / 0** (страница №1) | 0 / 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `outside` | **19 / 14 / 5 / 0** | **20 / 19 / 1 / 0** |
| `unmeasured` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS/first-byte) | CDN (попытки/успех/TLS/first-byte) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`−2 683`, до серии) | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | **NOT_OBSERVED** (граница вне серии) |
| `restoration` (`+5 647`) | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | **NOT_OBSERVED** |

Страница №1 целиком попала в интервал отсутствия правила и **успешно** получила `200`; ни одна
попытка не пересёк границы, `first_byte_timeouts` во всех группах — 0.

## J. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 15/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Общий результат пары — **`PARTIAL`**; официальные дельты не рассчитывались (обе серии неполные).
**`LATENCY=UNCOMPARABLE`**; контрольные половины полные и сопоставимые.

## K. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS | first-byte | `delta_pp` (отказ / TLS / first-byte) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 5 / 0** | **0 / 5 / 0** | 0 / 0 / 0 | **`+25.0` / `+25.0` / `0.0`** |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | 0 / 1 / 0 | 0 / 0 / 0 | **`+5.0` / `+5.0` / `0.0`** |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы. Все отказы — TLS-таймауты;
таймаутов первого байта в этом окне нет, поэтому живая дельта `first_byte_timeout` нулевая
(поле не выделяется).

## L. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.30` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` после серии не возникал, пятого снимка
не требовалось. Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box
не было — `HOST_FIELDS=MATCH`.

## M. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 17.74 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1853`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (44 сэмпла, первое отсутствие `−857` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (пара `before_series`: `−2 683 → +5 647`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 1 152 мс, CDN 253 мс) |
| `RECOVERY_COVERAGE` | **NOT_OBSERVED** (пары `after_series` нет; 4-й снимок `active`, очередь непрерывна) |
| `SERIES_EXPOSURE` | **observed** (5 647 мс, 2.07 %, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=1`; `first_byte_timeouts` везде 0) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+25.0` п.п., CDN `+5.0` п.п.; first-byte 0 |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## N. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0,
`youtube_transport_probe` выключена. `nft -j list table inet xgw_guard` — только
`forward/output/pass/transit`; таблица ядра пуста; панель отвечает `200`; прямой контрольный
HTTPS — страница `200` (57 247 байт), CDN `204`; служба `HEALTHY`, `xgw 0.2.0`; поля служб до и
после окна совпали.

## Первое расхождение

1. **`FIRST_BYTE_OVERLAP_REPLAY=PASS`** — новая ветка: `first_byte_timeouts` учитывается в каждой
   группе пересечения (включая возможное пересечение, `unmeasured` и обе границы), одна попытка
   на двух границах даёт один `crossing_requests`, в группах без таких таймаутов поле отсутствует.
2. **`ARCHIVE_RECOVERY_CLOCK=OBSERVED`**: `last_rule_sample_ms=288 438` (монотонно) совпал,
   стенной пересчёт `288 439` приведён отдельно; `active_ms=286 811`, `route_reconcile_ms=267 304`,
   `observer_end_ms` отсутствует, `route_reconciled_ms=13 195`, очередь непрерывна.
3. **`ARCHIVE_FIRST_BYTE_OVERLAP=OBSERVED`**: `outside.page` 20 / 16 / 3 TLS / **1 first-byte**
   (попытка №8 `98 001…103 040` мс вне интервалов `+2 869` и `+5 044…+9 491`); CDN 19 вне
   интервала + 1 успешная в `unmeasured`; `overlap_state=not_observed`, `crossing_requests=0`.
4. **Живое окно**: снятие до старта серии (`−2 683` мс) и возврат `+5 647`; `RECOVERY_PHASES` /
   `RECOVERY_PROBES` `OBSERVED`, отсутствие 5 647 мс (2.07 %), страница №1 внутри интервала
   успешна; таймаутов первого байта нет.
5. **Интенсивные TLS-таймауты страницы** (5 из 20) при подтверждённых счётчиках пути:
   `CLIENT_OUTCOMES=OBSERVED` `+25.0` п.п., `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.

## Остаток

- Получить живое окно с таймаутом первого байта внутри интервала перестройки, чтобы увидеть
  `first_byte_timeouts` в группах `inside`/`overlap`/`bounded_groups` живьём (пока — только
  пересчёт и контракт).
- Собрать окно с полными сериями по обеим целям при подтверждённом пути — для `LATENCY=OBSERVED`.
- Дождаться живого окна с парой `after_series` для `RECOVERY_COVERAGE=OBSERVED`.

## Итог

Окно выполнено: контракты прошли (198 passed; `FIRST_BYTE_OVERLAP_REPLAY`, `RECOVERY_CLOCK_REPLAY`,
`FIRST_BYTE_REPLAY`, `BOUNDED_OVERLAP_REPLAY`, `ABSENCE_BOUNDS_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`,
`OUTCOME_PATH/SPREAD/WINDOWS`, `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`,
`RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель маршрута читал до 330 с, первое чтение (`−7.14` с)
показывало правило; допуск — 37.8 с. В окне — снятие до старта серии и возврат `+5 647`:
`RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED`, отсутствие 5 647 мс (2.07 %), страница №1 внутри
интервала успешна, `RECOVERY_COVERAGE=NOT_OBSERVED` (пары `after_series` нет); счётчики серии
`+1853` пакетов, `+526 823` байта при нулевом фоне; слушатель непрерывен. Путь не подтверждён
(`UNCONFIRMED`). Клиентские серии: страница 15/20 (5 TLS), CDN 19/20 (1 TLS) —
**`CLIENT_OUTCOMES=OBSERVED`** (страница `+25.0` п.п., CDN `+5.0` п.п.; first-byte 0),
`LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`. **`ARCHIVE_RECOVERY_CLOCK=OBSERVED`**,
**`ARCHIVE_FIRST_BYTE_OVERLAP=OBSERVED`**. Исходное состояние возвращено, шлюз `HEALTHY`,
поля служб совпали.
