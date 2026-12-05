# ThinkCentre · границы наблюдения возврата правила Selective

Окно по карточке границ наблюдения: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая **`RECOVERY_COVERAGE_REPLAY=PASS`** (для любой пары `after_series` сводка
показывает время последнего чтения правила; монотонный конец наблюдения — только если он есть
и следует за последним чтением; свежий `active` и границы пробы сверяются отдельно).
В рабочем окне перестроек правила **не было** (`writes=0`, `no_rule_changes`), наблюдатель всё
время видел правило — **`PATH_HOSTFAKESPLIT_MD5=PASS`**; поэтому «хвостовая» ветка живьём не
возникла. Пересчёт прошлого окна (`ARCHIVE_RECOVERY_COVERAGE`) дал **`UNCONFIRMED`**: пара
`after_series` `+266 303 → +286 029` найдена, `route_reconcile_ms=267304`, `active_ms=286811`
и `last_rule_sample_ms` присутствуют, `observer_end_ms` отсутствует, `route_reconciled_ms=13 195`
и непрерывность очереди подтверждены — но `last_rule_sample_ms` вышел **288 438** вместо
ожидаемых **288 439** (расхождение 1 мс: помощник считает по монотонным меткам, карточка —
по стенным часам). Клиентские исходы сопоставимы (`CLIENT_OUTCOMES=OBSERVED`), задержка CDN
сопоставима, страница неполная — общий `LATENCY=UNCOMPARABLE`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-COVERAGE-THINKCENTRE-2026-12-05`, `e14b69348549f7a87cf6b804e8c49ce11837c277` |
| Кандидат | `5e72e6aed0abd8f5f2f49644229acb6fad28a5ee` |
| Родитель | `7e66825c768d1319be16d4bb42e0a5e5a89a5da7` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `58dd7f31045d2471db442f25a09723f7f0e5b561d8605a78da0e7e8d3863ac5f` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T11:29Z — 11:40Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (192 passed) |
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
| `RECOVERY_COVERAGE_REPLAY` | **PASS** (все варианты `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_RECOVERY_COVERAGE` | **UNCONFIRMED** — пара `after_series` `+266 303 → +286 029` найдена, `route_reconcile_ms=267304`, `active_ms=286811`, `last_rule_sample_ms=288438` (ожидалось 288439; 1 мс расхождения), `observer_end_ms` отсутствует, `route_reconciled_ms=13 195`, очередь непрерывна |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (правило во всех чтениях, счётчики положительные, фон нулевой, слушатель непрерывен) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +2358`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла; отсутствия правила нет) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=56`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии нет) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273321`, подтверждённое отсутствие **0 мс**, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.09` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 16/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN **`COMPARABLE_CLIENT_TIMES`** |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+20.0` п.п.), CDN (`0.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-coverage-20261205` → `5e72e6ae` |
| Кандидат / родитель | `5e72e6ae` / `7e66825c` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 192 passed за 11.73 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` — вариант `fresh` | свежий `active`: метка фазы, границы пробы, `last_rule_sample_ms` для пары `after_series` | **PASS** |
| тот же тест — `legacy` | старый журнал без монотонного конца: `last_rule_sample_ms` есть, `observer_end_ms` нет | **PASS** |
| тот же тест — `stale` | конец наблюдения раньше последнего чтения: `observer_end_ms` отсутствует | **PASS** |
| тот же тест — `bad_end` | конец после последнего чтения: `observer_end_ms` присутствует | **PASS** |
| `test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range`, `test_request_overlap_uses_guaranteed_and_possible_brackets`, `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets` | прежние ветки | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно, повтор), `…reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_…` | группы и диапазоны окон | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `…before_start_extends_into_series`, пары через старт серии (3), удержанные пробы (2) | границы и пары | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `…counts_both_boundary_types…`, `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения, границы, запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт прошлого окна (`ARCHIVE_RECOVERY_COVERAGE`)

Использованы приватные файлы окна отчёта `2026-12-05T111700Z`: `route.jsonl`, `writes.jsonl`,
`queue.jsonl`, `hostfakesplit_md5.json` и снимки панели — из
`$HOME/zcod/work-firstbyte/window/detail/active` и `$HOME/zcod/work-firstbyte/window/out`
(идентификатор загрузки — единственный в исходных записях XGW).

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Пара `after_series` | `+266 303` → `+286 029` | **найдена**: `withdrawal_bounds_ms=[266303,266303]`, `restoration_bounds_ms=[286029,286029]`, `restoration_window=after_series` |
| `route_reconcile_ms` | `267 304` | **`267 304`** |
| `active_ms` | `286 811` | **`286 811`** (свежий `active` через 782 мс после записи возврата) |
| `last_rule_sample_ms` | `288 439` | **`288 438`** — расхождение **1 мс** (помощник считает по монотонным меткам; по стенным часам `288 438.626` мс, что округляется до `288 439`) |
| `observer_end_ms` | отсутствует (старый журнал) | **отсутствует** — строка `end` не содержит монотонной метки |
| `route_reconciled_ms` из снимков | `13 195` | **`13 195`** (`selective_tls_queue --profile-path`: `COUNTERS_OBSERVED`) |
| Непрерывность очереди | подтверждена | **`CONTINUOUS`** (`packet_ids +902`, 275 сэмплов, сбросы `0/0`) |

**`ARCHIVE_RECOVERY_COVERAGE=UNCONFIRMED`**: первая несовпавшая метрика —
`recovery_phases.pairs_with_bounds[after_series].last_rule_sample_ms = 288 438` вместо ожидаемых
`288 439` (разница 1 мс, округление: монотонные метки против стенных часов). Все остальные
проверяемые значения совпали: пара и её метки, `route_reconcile_ms`, `active_ms`, отсутствие
`observer_end_ms`, `route_reconciled_ms` и непрерывность очереди. Семантика новой ветки
подтверждена: для пары `after_series` поле `last_rule_sample_ms` выдаётся и при наличии свежего
`active` (в прошлом окне отчёт этот факт не приводил).

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 6.9 с → `preparing/probe_inbound` 13.3 с → `preparing/nfqueue` 21.8 с → `active` (`youtube_transport_ok`) на **40.9 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 606 мс; CDN — `204`, 161 мс |
| **Первое чтение наблюдателя** | **`−7 986.3` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 337.950 / 223.809 | 431.737 / 320.223 | 133.52 | 4 |
| `hostfakesplit_md5` | 20 + 20 | **16 / 20** | 4 (`curl_exit_28_tls`) | 492.273 / 161.891 | 1043.835 / 217.675 | 273.69 | 5 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 348.435 / 221.556 | 716.269 / 281.542 | 133.54 | 1 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 915 952 байта
(16 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +10.485` / `p95 +284.532` мс,
CDN `p50 −2.253` / `p95 −38.681` мс; относительный дрейф `p50` — 3.01 % / 1.01 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.102 / 2.486 | 167.230 / 174.710 | 93.583 / 187.140 | 74.864 / 93.558 |
| `off-before` | CDN | 1.068 / 13.191 | 172.436 / 256.855 | 50.415 / 52.424 | 0.081 / 0.163 |
| `hostfakesplit_md5` | страница | 0.749 / 2.423 | 99.759 / 445.380 | 343.385 / 446.636 | 45.522 / 150.685 |
| `hostfakesplit_md5` | CDN | 0.625 / 2.635 | 114.007 / 164.829 | 45.903 / 51.024 | 0.072 / 0.193 |
| `off-after` | страница | 0.401 / 4.680 | 162.764 / 538.357 | 96.523 / 147.334 | 75.526 / 85.218 |
| `off-after` | CDN | 0.526 / 8.527 | 169.957 / 219.966 | 50.585 / 54.182 | 0.071 / 0.981 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.043 | перестроек правила в серии нет |
| страница | 4 | `curl_exit_28_tls` | 42.000 — 45.031 | нет |
| страница | 16 | `curl_exit_28_tls` | 210.000 — 213.022 | нет |
| страница | 17 | `curl_exit_28_tls` | 224.000 — 227.029 | нет |

Все отказы — при неизменном правиле, слушатель непрерывен.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −7.81 | `active` | 41 / 3 828 | 41 |
| 2 (фон после, +4.34 с) | −3.47 | `active` | 41 / 3 828 | 41 |
| 3 (до серии) | −0.43 | `active` | 41 / 3 828 | 41 |
| 4 (после серии) | **+274.41** | **`active`** (`youtube_transport_ok`) | 2 339 / 537 484 | 2 399 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +2298`, `rule_bytes +533 656`, `packet_ids +2358` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +2358`, последнее положительное `+273 796` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 11:33:02 — 11:38:02 UTC |
| 4-й снимок | `+1.09` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 42 сэмпла, **`ROUTE_PRESENT_AT_SAMPLES`**, отсутствия правила нет |

**`PATH_HOSTFAKESPLIT_MD5=PASS`**: положительные дельты правила и ID ядра, нулевой фон,
неизменный владелец очереди, непрерывность и `active` в четвёртом снимке.

## F. Журнал и отсутствие перестроек

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.4 с; строк — 61 |
| Строк службы между первым и последним чтениями | **56** (`service_rows=56`) |
| Записей применения Xray | **0** (`writes=0`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

`WRITE_ATTRIBUTION=no_rule_changes`: при 56 подтверждённых строках службы записей применения
не было. `LATE_LOG_LIVE`, `RECOVERY_PHASES`, `RECOVERY_PROBES` — `NOT_OBSERVED`; «хвостовая»
ветка (`after_series`) в этом окне не возникала, поэтому живьём проверена только контрактами.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.69 с, 42 сэмпла маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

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
| `outside` | 20 / 16 / 4 | 20 / 20 / 0 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 16/20) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 −60.489` / `p95 −76.006` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 −2.253` / `p95 −38.681`;
`delta_by_control_ms` — к `off_before`: `p50 −61.918` / `p95 −102.548`, к `off_after`:
`p50 −59.665` / `p95 −63.867` мс. Отрицательные дельты — CDN в активной серии быстрее контроля.
Общий результат пары — **`PARTIAL`**; **`LATENCY=UNCOMPARABLE`** из-за неполной страницы.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS | first-byte | `delta_pp` (отказ / TLS) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 4 / 0** | **0 / 4 / 0** | 0 / 0 / 0 | **`+20.0` / `+20.0`** |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | **`0.0` / `0.0`** |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы; все четыре отказа страницы —
TLS-таймауты, таймаутов первого байта нет. Путь подтверждён (`PATH_HOSTFAKESPLIT_MD5=PASS`).

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.09` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box не было —
`HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`: те же
InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 15.35 с |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +2358`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=56`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL`, CDN `COMPARABLE_CLIENT_TIMES` |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+20.0` п.п., CDN `0.0` п.п. |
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

1. **`RECOVERY_COVERAGE_REPLAY=PASS`** — новая ветка: для любой пары `after_series` выдаётся
   `last_rule_sample_ms`; `observer_end_ms` — только при наличии монотонного конца после последнего
   чтения; свежий `active` и границы пробы проверяются отдельно.
2. **`ARCHIVE_RECOVERY_COVERAGE=UNCONFIRMED`**: пара `after_series` `+266 303 → +286 029` найдена,
   `route_reconcile_ms=267304`, `active_ms=286811`, `observer_end_ms` отсутствует,
   `route_reconciled_ms=13 195` и непрерывность очереди подтверждены; расхождение только в
   `last_rule_sample_ms` — **288 438** против **288 439** в карточке (1 мс, монотонные метки против
   стенных часов: `288 438.626` мс). Семантика поля подтверждена.
3. **Окно без перестроек правила, но с `PATH_HOSTFAKESPLIT_MD5=PASS`** (третий раз за наблюдения):
   `+2298` пакетов и `+533 656` байт при нулевом фоне, слушатель непрерывен, 4-й снимок `active`.
4. **Страница дала 4 TLS-таймаута из 20 (20 %)** при неизменном правиле: `CLIENT_OUTCOMES`
   `+20.0` п.п., CDN 20/20 без отказов; `LATENCY_TARGETS=PARTIAL` (CDN `p50 −60.5` / `p95 −76.0` мс).

## Остаток

- Дождаться живого окна с парой `after_series`, чтобы увидеть `last_rule_sample_ms` и
  `observer_end_ms` на реальных данных (пока ветка подтверждена контрактом и пересчётом).
- Собрать окно с полными сериями по обеим целям при подтверждённом пути — для `LATENCY=OBSERVED`.
- Согласовать методику округления `last_rule_sample_ms` (монотонные метки vs стенные часы):
  расхождение 1 мс влияет на точное сравнение в архивных проверках.

## Итог

Окно выполнено: контракты прошли (192 passed; `RECOVERY_COVERAGE_REPLAY` во всех вариантах,
`FIRST_BYTE_REPLAY`, `BOUNDED_OVERLAP_REPLAY`, `ABSENCE_BOUNDS_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`,
`OUTCOME_PATH/SPREAD/WINDOWS`, `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`,
`RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−7.99` с) показывало правило; допуск — 40.9 с. Перестроек правила не было (`no_rule_changes`,
`writes=0`), наблюдатель всё время видел правило: **`PATH_HOSTFAKESPLIT_MD5=PASS`** (`+2298`
пакетов, `+533 656` байт, фон 0, слушатель непрерывен). Клиентские серии: страница 16/20
(4 TLS), CDN 20/20 — **`CLIENT_OUTCOMES=OBSERVED`** (страница `+20.0` п.п., CDN `0.0` п.п.),
`LATENCY_TARGETS=PARTIAL` (CDN `COMPARABLE_CLIENT_TIMES`, `p50 −60.5` / `p95 −76.0` мс),
`LATENCY=UNCOMPARABLE`. **`ARCHIVE_RECOVERY_COVERAGE=UNCONFIRMED`**: все проверяемые значения
совпали, кроме `last_rule_sample_ms` (288 438 против 288 439, 1 мс — округление). Исходное
состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
