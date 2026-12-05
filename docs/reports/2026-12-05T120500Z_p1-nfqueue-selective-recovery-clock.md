# ThinkCentre · монотонные метки восстановления Selective

Окно по карточке монотонных меток: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, **чтение правила до 330 с**, четыре снимка и полная выборка журнала
`xgw.service`. Все контракты фазы A прошли, включая **`RECOVERY_CLOCK_REPLAY=PASS`** (все восемь
вариантов `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration`; при сдвиге
стенных меток на `+0.626` мс границы чтения и окончания по монотонным меткам совпадают с вариантом
без сдвига). Пересчёт (`ARCHIVE_RECOVERY_CLOCK`) дал **`OBSERVED`**: пара `after_series`
`+266 303 → +286 029`, `route_reconcile_ms=267 304`, `active_ms=286 811`,
**`last_rule_sample_ms=288 438`** (монотонный расчёт; пересчёт по стенным часам `288 439`
приводится отдельно), `observer_end_ms` отсутствует, `route_reconciled_ms=13 195`. Пересчёт окна
с подтверждённым путём (`ARCHIVE_CONFIRMED_PATH`) тоже **`OBSERVED`**: страница — 4 TLS-таймаута
из 20 (попытки №2, №4, №16, №17), `+20` п.п. отказов и TLS, `PARTIAL`/`incomplete_series`;
CDN — 20/20, нулевые дельты исходов, `COMPARABLE_CLIENT_TIMES` (`p50 −60.489`, `p95 −76.006` мс).
В рабочем окне — одна перестройка с **запоздавшей записью возврата** (2 мс):
`LATE_LOG_LIVE=OBSERVED`, `RECOVERY_PHASES`/`RECOVERY_PROBES` `OBSERVED` (пара с границами
чтений `[5 044…9 491]`), подтверждённое отсутствие 0 мс, интервал границ `2 175…6 622` мс.
Путь не подтверждён (правило отсутствовало в первом сэмпле на `+2.9` с). Клиентские исходы:
страница `+20` п.п. отказов (`+15` TLS, **`+5` first-byte**), CDN `+5/+5`; `LATENCY=UNCOMPARABLE`
(обе цели неполные). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-CLOCK-THINKCENTRE-2026-12-05`, `03f40d6547a974cf5a74bdef2d4cedd46f40c276` |
| Кандидат | `20223f826504d064a94b648483bd7bdea3912927` |
| Родитель | `5e72e6aed0abd8f5f2f49644229acb6fad28a5ee` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `b3b1149b0bb89a0e9c5c5c21997341153fe5f0a82944ae8c17143c2eab923a1d` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T11:53Z — 12:04Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации (до 330 с) и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (**330 с**, до фоновых снимков), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (196 passed) |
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
| `RECOVERY_CLOCK_REPLAY` | **PASS** (все 8 вариантов; сдвиг стенных меток `+0.626` мс не меняет монотонные границы) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_RECOVERY_CLOCK` | **OBSERVED** (пара `after_series` `+266 303→+286 029`; `route_reconcile_ms=267304`, `active_ms=286811`, `last_rule_sample_ms=288438`, `observer_end_ms` нет, `route_reconciled_ms=13195`, очередь непрерывна) |
| `ARCHIVE_CONFIRMED_PATH` | **OBSERVED** (страница: 4 TLS/20, `+20` п.п., `PARTIAL`/`incomplete_series`; CDN: 20/20, нулевые дельты, `COMPARABLE_CLIENT_TIMES` `p50 −60.489` / `p95 −76.006` мс; журнал без перестроек) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в первом сэмпле на `+2.9` с) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1870`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов; первое отсутствие `+2 911` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2; `service_rows=69`, `writes=2`) |
| `LATE_LOG_LIVE` | **OBSERVED** — возврат `zapret2_route/api` с запоздавшей записью **2 мс** |
| `RECOVERY_PHASES` | **OBSERVED** — пара с точным снятием `+2 869` и возвратом в границах чтений `[5 044…9 491]` |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 569 мс, CDN 199 мс) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273227`, точного отсутствия 0 мс, `paired_absence_bounds_ms` **`2 175…6 622`**, один `bounded_intervals`, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; 1 попытка CDN в возможном интервале) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.47` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 16/20, CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+20.0` отказов / `+15.0` TLS / **`+5.0` first-byte**), CDN (`+5.0` / `+5.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-clock-20261205` → `20223f82` |
| Кандидат / родитель | `20223f82` / `5e72e6ae` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 196 passed за 12.04 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` — 8 вариантов | монотонные метки не зависят от сдвига стенных на `+0.626` мс: границы чтения/окончания совпадают с вариантом без сдвига; `last_rule_sample_ms` для `after_series`; `observer_end_ms` только при корректном конце; свежий `active` и границы пробы | **PASS** |
| `test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range`, `test_request_overlap_uses_guaranteed_and_possible_brackets`, `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets` | прежние ветки | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно, повтор), `…reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_…` | группы и диапазоны окон | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `…before_start_extends_into_series`, пары через старт серии (3), удержанные пробы (2) | границы и пары | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `…counts_both_boundary_types…`, `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения, границы, запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт возврата после серии (`ARCHIVE_RECOVERY_CLOCK`)

Использованы приватные файлы окна отчёта `2026-12-05T111700Z`: `route.jsonl`, `writes.jsonl`,
`queue.jsonl`, `hostfakesplit_md5.json` и снимки панели — из
`$HOME/zcod/work-firstbyte/window/detail/active` и `$HOME/zcod/work-firstbyte/window/out`
(идентификатор загрузки — единственный в исходных записях XGW).

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Пара `after_series` | `+266 303` → `+286 029` | **найдена**: `withdrawal_bounds_ms=[266303,266303]`, `restoration_bounds_ms=[286029,286029]` |
| `route_reconcile_ms` | `267 304` | **`267 304`** |
| `active_ms` | `286 811` | **`286 811`** (свежий `active` через 782 мс после записи возврата) |
| `last_rule_sample_ms` | `288 438` (монотонный расчёт) | **`288 438`** — округлённый монотонный интервал от первого чтения минус смещение старта серии |
| Пересчёт по стенным часам | `288 439` (приводится отдельно) | **`288 439`** — разница 1 мс только из-за округления стенных меток |
| `observer_end_ms` | отсутствует (старый журнал) | **отсутствует** — строка `end` без монотонной метки |
| `route_reconciled_ms` из снимков | `13 195` | **`13 195`** (`selective_tls_queue --profile-path`: `COUNTERS_OBSERVED`) |
| Непрерывность очереди | подтверждена | **`CONTINUOUS`** (`packet_ids +902`, 275 сэмплов, сбросы `0/0`) |

**`ARCHIVE_RECOVERY_CLOCK=OBSERVED`**: монотонная метка последнего чтения правила (`288 438` мс)
совпала с ожидаемой; пересчёт по стенным часам (`288 439` мс) отличается на 1 мс и приводится
отдельно, как и требует карточка. Расхождение прошлой проверки объяснено методикой округления.

## C. Пересчёт окна с подтверждённым путём (`ARCHIVE_CONFIRMED_PATH`)

`SAVED_CONFIRMED_WINDOW = $HOME/zcod/work-recoverycoverage/window/out` (приватный каталог:
`off-before.json`, `hostfakesplit_md5.json`, `off-after.json`), `compare-window` без новых
запросов:

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Попытки | 10 + 20 + 10 на цель | **10 + 20 + 10** |
| `PATH_OFF` / `PATH_HOSTFAKESPLIT_MD5` (из отчёта) | `CONFIRMED_NO_PATH` / `PASS` | совпали с отчётом |
| Страница: TLS-таймауты | 4 из 20 | **4** (`curl_exit_28_tls`), попытки **№2, №4, №16, №17** |
| Страница: дельта исходов | `+20` п.п. отказов и TLS | **`+20.0` / `+20.0`** |
| `LATENCY_TARGETS` (страница) | `PARTIAL`, `incomplete_series` | **`PARTIAL`**, `incomplete_series: ["selective"]` |
| CDN: успешные | 20 из 20 | **20 / 20** |
| CDN: дельты исходов | нулевые | **`0.0` / `0.0`** |
| CDN: задержка | `COMPARABLE_CLIENT_TIMES`, `p50 ≈ −60.5`, `p95 ≈ −76.0` | **`COMPARABLE_CLIENT_TIMES`**, `p50 −60.489`, `p95 −76.006` мс |
| Журнал | без перестроек правила | `writes=0`, `no_rule_changes` (из окна отчёта) |

**`ARCHIVE_CONFIRMED_PATH=OBSERVED`**: все ожидаемые числа и номера попыток совпали; в пересчёте
общий результат пары остаётся `PARTIAL` из-за неполной страницы, но дельты CDN и исходы страницы
воспроизводятся полностью.

## D. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 7.3 с → `preparing/probe_inbound` 14.0 с → `preparing/nfqueue` 20.6 с → `active` (`youtube_transport_ok`) на **27.0 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 569 мс; CDN — `204`, 199 мс |
| **Первое чтение наблюдателя** | **`−7 655.2` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`); чтение правила — **до 330 с** (58 строк) |

## E. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 343.783 / 217.397 | 447.425 / 430.370 | 133.57 | 1 |
| `hostfakesplit_md5` | 20 + 20 | **16 / 19** | 5 (3 TLS + 1 first-byte у страницы; 1 TLS у CDN) | 541.406 / 166.207 | 878.301 / 514.234 | 273.52 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 352.415 / 222.040 | 454.050 / 253.401 | 133.63 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 915 952 байта
(16 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +8.632` / `p95 +6.625` мс,
CDN `p50 +4.643` / `p95 −176.969` мс; относительный дрейф `p50` — 2.45 % / 2.09 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.006 / 3.220 | 170.117 / 253.280 | 89.975 / 147.530 | 75.876 / 77.340 |
| `off-before` | CDN | 1.111 / 3.581 | 167.223 / 380.192 | 49.242 / 107.048 | 0.089 / 0.186 |
| `hostfakesplit_md5` | страница | 0.793 / 2.825 | 132.197 / 413.957 | 354.245 / 400.013 | 52.526 / 201.765 |
| `hostfakesplit_md5` | CDN | 0.725 / 5.443 | 120.422 / 436.323 | 46.802 / 77.300 | 0.088 / 0.552 |
| `off-after` | страница | 0.845 / 3.084 | 177.654 / 199.902 | 94.790 / 184.332 | 75.959 / 77.648 |
| `off-after` | CDN | 0.729 / 2.786 | 167.968 / 199.816 | 51.094 / 60.772 | 0.103 / 1.075 |

### Отказы клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.055 | вне интервала отсутствия |
| страница | 6 | `curl_exit_28_tls` | 70.002 — 73.041 | вне интервала |
| страница | 8 | **`curl_exit_28_first_byte`** | 98.001 — 103.040 | вне интервала; таймаут ожидания первого байта |
| CDN | 16 | `curl_exit_28_tls` | 217.001 — 220.045 | вне интервала |
| страница | 19 | `curl_exit_28_tls` | 252.000 — 255.043 | вне интервала |

## F. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −7.91 | `active` | 48 / 4 322 | 48 |
| 2 (фон после, +4.14 с) | −3.77 | `active` | 48 / 4 322 | 48 |
| 3 (до серии) | −0.38 | `active` | 48 / 4 322 | 48 |
| 4 (после серии) | **+274.70** | **`active`** (`youtube_transport_ok`) | 1 894 / 368 320 | 1 918 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1846`, `rule_bytes +363 998`, `packet_ids +1870` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1870`, последнее положительное `+273 638` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 11:56:42 — 12:01:42 UTC |
| 4-й снимок | `+1.47` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 48 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+2 911` мс; чтение правила до 330 с |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — правило отсутствовало в первом
сэмпле (`+2.9` с). Счётчики положительные, фон нулевой, слушатель непрерывен.

## G. Журнал, атрибуция, `LATE_LOG_LIVE` и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 332.9 с; строк — 81 |
| Строк службы между первым и последним чтениями | **69** (`service_rows=69`) |
| Записей применения Xray | **2** (`writes=2`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись/чтение) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +10 566 | +10 524 | **+2 869** | `daemon_rebuild` | `api` | `attributed` |
| 2 | возвращено | +17 146 | +17 148 | чтения `+5 044…+9 491`, лог `+9 493` | `zapret2_route` | `api` | **`attributed_late_log`** (2 мс) |

**`LATE_LOG_LIVE=OBSERVED`**: возврат — `zapret2_route/api` с запоздавшей записью 2 мс; следующее
чтение видело тот же отпечаток и состояние.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 227** |
| `attributed_absence_ms` / доля | **0** / 0 % (точных пар нет) |
| `paired_absence_bounds_ms` | **`min=2 175`, `max=6 622`** |
| `bounded_intervals` | `possible 2 869…9 491` / `guaranteed 2 869…5 044` |
| `untimed_intervals` | `+1 794 — +9 491` |
| `unpaired_removals` / вне серии | **0** / **0** |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — одна пара с границами чтений:

| Поле | Значение |
| --- | --- |
| Снятие `withdrawal_bounds_ms` | `[2 869, 2 869]` (точно) |
| Возврат `restoration_bounds_ms` / окно | `[5 044, 9 491]` / **`within_series`** |
| Фазы | `route_reconcile 4 126`, `active 10 105` |
| `last_rule_sample_ms` / `observer_end_ms` | не активируются (пара `within_series`) |
| `service_probes` / `retained_probes` | `{}` / страница 569 мс, CDN 199 мс |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пары нет; обе штатные пробы завершились до старта
серии и сохранены как `retained_probes`.

## H. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.52 с, 48 сэмплов, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует |

## I. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` / `intersecting_requests` | **not_observed** / **0** |
| `overlap_reason` | **`no_attributed_intervals`** |
| Измеренных пар | **0** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 20 / 16 / 3 (+1 `first-byte`) | 19 / 18 / 1 |
| `unmeasured` | 0 / 0 / 0 | 1 / 1 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+2 869`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

## J. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 16/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Общий результат пары — **`PARTIAL`**; официальные дельты не рассчитывались, потому что обе
активные серии неполные. **`LATENCY=UNCOMPARABLE`**; контрольные половины полные и сопоставимые.

## K. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS | first-byte | `delta_pp` (отказ / TLS / first-byte) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 4 / 0** | **0 / 3 / 0** | **0 / 1 / 0** | **`+20.0` / `+15.0` / `+5.0`** |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | 0 / 1 / 0 | 0 / 0 / 0 | **`+5.0` / `+5.0` / `0.0`** |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы. Впервые за наблюдения живая
дельта `first_byte_timeout` ненулевая (`+5.0` п.п., попытка страницы №8), отдельно от TLS (`+15.0`).

## L. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.47` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box не было —
`HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`: те же
InvocationID, `NRestarts=0`).

## M. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 11.90 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в первом сэмпле на `+2.9` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1870`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2) |
| `LATE_LOG_LIVE` | **OBSERVED** (2 мс) |
| `RECOVERY_PHASES` | **OBSERVED** (снятие `+2 869`, возврат `[5 044…9 491]`, `within_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 569 мс, CDN 199 мс) |
| `SERIES_EXPOSURE` | **observed** (0 мс, `paired_absence_bounds_ms 2 175…6 622`, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+20.0` / `+15.0` / `+5.0` п.п., CDN `+5.0` / `+5.0` / `0.0` |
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

1. **`RECOVERY_CLOCK_REPLAY=PASS`** — новая ветка: монотонные границы чтения и окончания не
   зависят от сдвига стенных меток (`+0.626` мс); `last_rule_sample_ms` для `after_series` есть
   всегда, `observer_end_ms` — только при корректном конце.
2. **`ARCHIVE_RECOVERY_CLOCK=OBSERVED`**: `last_rule_sample_ms=288 438` совпал с монотонным
   расчётом; стенной пересчёт `288 439` приведён отдельно (разница 1 мс — округление).
3. **`ARCHIVE_CONFIRMED_PATH=OBSERVED`**: окно с подтверждённым путём воспроизвело 4 TLS-таймаута
   страницы (попытки №2, №4, №16, №17), `+20` п.п., `PARTIAL`/`incomplete_series`; CDN 20/20,
   нулевые дельты исходов, `COMPARABLE_CLIENT_TIMES` `p50 −60.489` / `p95 −76.006` мс.
4. **Живое окно с запоздавшей записью возврата (2 мс)**: `LATE_LOG_LIVE=OBSERVED`,
   `RECOVERY_PHASES=OBSERVED` с границами `[5 044…9 491]`, `RECOVERY_PROBES=OBSERVED`.
5. **Впервые живая ненулевая дельта `first_byte_timeout`** (`+5.0` п.п., страница №8) отдельно
   от TLS (`+15.0`); общие исходы `+20.0` п.п. у страницы, `+5.0/+5.0` у CDN.

## Остаток

- Дождаться живого окна с парой `after_series`, чтобы увидеть `last_rule_sample_ms`/`observer_end_ms`
  в живом окне (сейчас — только в пересчёте).
- Собрать окно с подтверждённым путём и полными сериями — для `LATENCY=OBSERVED`.
- Проверить, воспроизводится ли `first_byte_timeout` как отдельный класс отказа в следующих окнах.

## Итог

Окно выполнено: контракты прошли (196 passed; `RECOVERY_CLOCK_REPLAY` в 8 вариантах,
`FIRST_BYTE_REPLAY`, `BOUNDED_OVERLAP_REPLAY`, `ABSENCE_BOUNDS_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`,
`OUTCOME_PATH/SPREAD/WINDOWS`, `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`,
`RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель маршрута читал до 330 с, первое чтение (`−7.66` с)
показывало правило; допуск — 27.0 с. В окне — снятие `+2 869` и возврат с запоздавшей записью
(2 мс): **`LATE_LOG_LIVE=OBSERVED`**, **`RECOVERY_PHASES`/`RECOVERY_PROBES` OBSERVED**, точное
отсутствие 0 мс, интервал границ `2 175…6 622` мс; счётчики серии `+1846` пакетов, `+363 998`
байт при нулевом фоне; слушатель непрерывен. Путь не подтверждён (`UNCONFIRMED`). Клиентские
серии: страница 16/20 (3 TLS + 1 first-byte), CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`**
(страница `+20.0`/`+15.0`/`+5.0` п.п., CDN `+5.0`/`+5.0`), `LATENCY_TARGETS=PARTIAL`,
`LATENCY=UNCOMPARABLE`. **`ARCHIVE_RECOVERY_CLOCK=OBSERVED`** (монотонная метка `288 438` мс,
стенная `288 439` — отдельно) и **`ARCHIVE_CONFIRMED_PATH=OBSERVED`** (4 TLS/20, `+20` п.п.,
CDN `COMPARABLE`, `p50 −60.5` / `p95 −76.0` мс). Исходное состояние возвращено, шлюз `HEALTHY`,
поля служб совпали.
