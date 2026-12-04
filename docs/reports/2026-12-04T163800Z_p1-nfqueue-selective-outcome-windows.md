# ThinkCentre · доли отказов HTTPS Selective по повторным окнам

Окно по карточке объединения исходов: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`OUTCOME_WINDOWS_REPLAY=PASS`** (суммарные попытки, дельты каждого
окна, разный адрес страницы при сопоставимом CDN, отклонение повторно переданного окна). В рабочем
окне перестроек правила **не было** (`writes=0`, `no_rule_changes`), наблюдатель всё время видел
правило — **`PATH_HOSTFAKESPLIT_MD5=PASS`**; но страница дала **6 TLS-таймаутов из 20** (30 %),
поэтому `CLIENT_OUTCOMES=OBSERVED` с дельтой `+30.0` п.п., `LATENCY_TARGETS=PARTIAL`,
`LATENCY=UNCOMPARABLE`. Пересчёт двух сохранённых окон (`ARCHIVE_OUTCOME_WINDOWS`) дал
**`OBSERVED`**: объединённые попытки 40 + 40, страница `+7.5` п.п., CDN `+2.5` п.п., контроль
0/40 — ровно как ожидалось. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-OUTCOME-WINDOWS-THINKCENTRE-2026-12-04`, `4c3bf5097aee93ec9d633e9f99d53fcf653cab42` |
| Кандидат | `b2f9dbddd9bf2282faa6f293f91c1a200c7e01bc` |
| Родитель | `df3837e4e1189c2ac0e10c4639411822c5dc7585` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `054fc500239ce111f7f3ac0e3f25ac802d8bd64240ecd3a995eef044540c02f9` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T16:25Z — 16:36Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (184 passed) |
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
| `OUTCOME_WINDOWS_REPLAY` | **PASS** (`test_compare_outcome_windows_combines_attempts_and_keeps_target_checks`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_OUTCOME_WINDOWS` | **OBSERVED** (объединённые 40 + 40 попыток; страница `+7.5` п.п., CDN `+2.5` п.п.) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (правило во всех чтениях, счётчики положительные, фон нулевой, слушатель непрерывен) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1300`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (39 сэмплов; отсутствия правила нет) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=53`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии нет) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273231`, подтверждённое отсутствие **0 мс**, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.09` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 14/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN **`COMPARABLE_CLIENT_TIMES`** |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+30.0` п.п.), CDN `COMPARABLE_CLIENT_OUTCOMES` (`0.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-outcome-windows-20261204` → `b2f9dbdd` |
| Кандидат / родитель | `b2f9dbdd` / `df3837e4` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 184 passed за 12.55 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks` | суммарные попытки двух окон, `delta_pp` каждого окна, разный адрес страницы при сопоставимом CDN (CDN остаётся сопоставимым), отклонение повторно переданного окна | **PASS** |
| `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | полные попытки с отказами/TLS и таймаутом процесса; потеря попытки → `PARTIAL` | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) | одиночный таймаут, несовпадения адреса/размеров/расписания | **PASS** |
| CLI `compare-window` | стандартные три файла и неполный вход | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `test_selective_unpaired_withdrawal_before_start_extends_into_series` | границы подсчёта снятий внутри и вне серии | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3 варианта) | `before_series`, `straddles_series_start`, пара до старта вне сводки | **PASS** |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (2 варианта) | свежие `service_probes` и `retained_probes` | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | полный CLI по изолированным данным | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя и открытый остаток | **PASS** |

## B. Пересчёт двух сохранённых окон (`ARCHIVE_OUTCOME_WINDOWS`)

Сравнены две тройки серий с подтверждённым путём и полными фактическими сериями
10 + 20 + 10 на цель (помощник `docs.helpers.selective_https_latency compare-outcome-windows`,
без новых запросов):

| Поле | Значение |
| --- | --- |
| `SAVED_EARLIER` | `$HOME/zcod/work-recoverystart/window/out` — окно отчёта `2026-12-04T124500Z` (recovery-start), путь приватный |
| `SAVED_LATEST` | `$HOME/zcod/work-exposurescope/window/out` — окно отчёта `2026-12-04T155200Z` (exposure-scope), путь приватный |
| `ARCHIVE_OUTCOME_WINDOWS` | **OBSERVED** (обе цели `COMPARABLE_CLIENT_OUTCOMES`, общий результат — `COMPARABLE_CLIENT_OUTCOMES`) |
| Объединённый контроль | страница 0 отказов / 40, CDN 0 отказов / 40 |
| Объединённая активная | страница 3 TLS-таймаута / 40, CDN 1 TLS-таймаут / 40 |

| Цель | `delta_pp` объединённая (отказ / TLS) | Окно 1 (recovery-start) | Окно 2 (exposure-scope) |
| --- | --- | --- | --- |
| страница | **`+7.5` / `+7.5`** п.п. | `+10.0` / `+10.0` (2 TLS / 20) | `+5.0` / `+5.0` (1 TLS / 20) |
| CDN | **`+2.5` / `+2.5`** п.п. | `+5.0` / `+5.0` (1 TLS / 20) | `0.0` / `0.0` (0 / 20) |

Все ожидаемые по карточке значения совпали: суммарные попытки 40 + 40, дельты `+7.5` п.п. для
страницы и `+2.5` п.п. для CDN, объединённый контроль без отказов. Дельты каждого окна сохранены
отдельно; в обоих окнах дельты к `off_before` и `off_after` совпадают с общими.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 7.1 с → `preparing/probe_inbound` 17.6 с → `preparing/nfqueue` 22.0 с → `active` (`youtube_transport_ok`) на **34.7 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 329 мс; CDN — `204`, 195 мс |
| **Первое чтение наблюдателя** | **`−8 094.8` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 350.138 / 233.567 | 413.927 / 260.245 | 133.69 | 3 |
| `hostfakesplit_md5` | 20 + 20 | **14 / 20** | 6 (`curl_exit_28_tls`) | 362.664 / 189.025 | 683.108 / 499.985 | 273.62 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 362.711 / 234.754 | 586.130 / 309.669 | 133.56 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 801 458 байт
(14 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +12.573` / `p95 +172.203` мс,
CDN `p50 +1.187` / `p95 +49.424` мс; относительный дрейф `p50` — 3.47 % / 0.51 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.034 / 5.045 | 181.373 / 228.870 | 90.681 / 135.154 | 76.344 / 116.934 |
| `off-before` | CDN | 0.883 / 1.408 | 180.302 / 202.494 | 52.499 / 56.289 | 0.123 / 0.630 |
| `hostfakesplit_md5` | страница | 1.058 / 4.005 | 146.389 / 215.308 | 124.275 / 440.985 | 62.389 / 215.088 |
| `hostfakesplit_md5` | CDN | 0.823 / 2.916 | 138.573 / 437.383 | 47.205 / 61.880 | 0.090 / 0.987 |
| `off-after` | страница | 0.855 / 3.638 | 184.688 / 274.673 | 94.072 / 118.530 | 76.967 / 223.094 |
| `off-after` | CDN | 0.675 / 3.346 | 181.972 / 252.214 | 52.988 / 56.372 | 0.086 / 0.213 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 4 | `curl_exit_28_tls` | 42.000 — 45.032 | перестроек правила нет |
| страница | 7 | `curl_exit_28_tls` | 84.000 — 87.039 | нет |
| страница | 11 | `curl_exit_28_tls` | 140.003 — 143.039 | нет |
| страница | 15 | `curl_exit_28_tls` | 196.000 — 199.046 | нет |
| страница | 18 | `curl_exit_28_tls` | 238.000 — 241.030 | нет |
| страница | 20 | `curl_exit_28_tls` | 266.003 — 269.068 | нет |

Шесть таймаутов страницы (30 % попыток) возникли при неизменном правиле (`writes=0`) и без
потери слушателя — по этому окну исходы клиента хуже, чем в двух предыдущих.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.03 | `active` | 42 / 3 881 | 42 |
| 2 (фон после, +4.23 с) | −3.80 | `active` | 42 / 3 881 | 42 |
| 3 (до серии) | −0.51 | `active` | 42 / 3 881 | 42 |
| 4 (после серии) | **+274.32** | **`active`** (`youtube_transport_ok`) | 1 335 / 153 102 | 1 343 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1293`, `rule_bytes +149 221`, `packet_ids +1301` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1300`, последнее положительное `+273 825` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 16:28:53 — 16:33:53 UTC |
| 4-й снимок | `+1.09` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 39 сэмплов, **`ROUTE_PRESENT_AT_SAMPLES`**, отсутствия правила нет |

**`PATH_HOSTFAKESPLIT_MD5=PASS`**: положительные дельты правила и ID ядра, нулевой фон, неизменный
владелец очереди, непрерывность и `active` в четвёртом снимке.

## F. Журнал, атрибуция и отсутствие изменений

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.8 с; строк — 56 |
| Строк службы между первым и последним чтениями | **53** (`service_rows=53`) |
| Записей применения Xray | **0** (`writes=0`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

`WRITE_ATTRIBUTION=no_rule_changes`: при 53 подтверждённых строках службы записей применения не
было; `LATE_LOG_LIVE`, `RECOVERY_PHASES`, `RECOVERY_PROBES` — `NOT_OBSERVED`.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 231** |
| `attributed_absence_ms` / доля | **0** / 0 % |
| `unpaired_removals` / вне серии | **0** / **0** (поле вне серии отсутствует) |
| `absent_at_first_read` | **false** |

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.62 с, 39 сэмплов маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует, снятий правила не было |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **not_observed** |
| `intersecting_requests` | **0** |
| `overlap_reason` | **`no_attributed_intervals`** |
| Измеренных пар | **0** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 20 / 14 / 6 | 20 / 20 / 0 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 14/20) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 −44.786` / `p95 +214.363` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 +1.187` / `p95 +49.424`;
`delta_by_control_ms` — к `off_before`: `p50 −44.542` / `p95 +239.740`, к `off_after`:
`p50 −45.729` / `p95 +190.316` мс. По `p50` CDN в активной серии быстрее контроля на ~45 мс, но
`p95` вырос из-за одного медленного ответа. Общий результат пары — **`PARTIAL`**;
**`LATENCY=UNCOMPARABLE`** из-за неполной страницы.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 6 / 0** | **0 / 6 / 0** | **`+30.0` / `+30.0`** | `+30.0/+30.0` и `+30.0/+30.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 0 / 0** | **0 / 0 / 0** | **`0.0` / `0.0`** | `0.0/0.0` и `0.0/0.0` |

**`CLIENT_OUTCOMES=OBSERVED`** при подтверждённом пути: расписание полное, доли отказов и
TLS-таймаутов сопоставимы. Страница в этом окне дала 30 % отказов — заметно больше, чем в двух
предыдущих окнах (10 % и 5 %); CDN снова без отказов. Это окно расширяет разброс по странице и
войдёт в следующее объединение как третье.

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
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 30.34 с |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1300`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (39 сэмплов) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=53`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL`, CDN `COMPARABLE_CLIENT_TIMES` |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+30.0` п.п., CDN `0.0` п.п., обе цели сопоставимы |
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

1. **`OUTCOME_WINDOWS_REPLAY=PASS` — новая ветка объединения окон**: помощник суммирует попытки
   двух окон (40 + 40), сохраняет дельты каждого окна и корректно обрабатывает разный адрес
   страницы при сопоставимом CDN и повторно переданное окно.
2. **`ARCHIVE_OUTCOME_WINDOWS=OBSERVED`**: объединение окон recovery-start и exposure-scope дало
   ровно ожидаемые значения — страница `+7.5` п.п., CDN `+2.5` п.п., объединённый контроль
   0/40 по обеим целям; дельты окон: страница `+10.0` и `+5.0`, CDN `+5.0` и `0.0`.
3. **Страница дала 6 TLS-таймаутов из 20 (30 %)** при неизменном правиле и подтверждённом пути —
   это худший исход страницы за три окна (10 %, 5 %, 30 %); CDN снова 0 отказов.
   `CLIENT_OUTCOMES=OBSERVED` (полное расписание), `LATENCY=UNCOMPARABLE`.
4. **Путь подтверждён (третий раз подряд)**: `+1293` пакета и `+149 221` байт, фон 0, слушатель
   непрерывен, 4-й снимок `active`.
5. **CDN по `p50` быстрее контроля** (`−44.8` мс), но `p95` вырос из-за одного медленного
   ответа — при полных сериях это допустимая дельта `COMPARABLE_CLIENT_TIMES`.

## Остаток

- Собрать окно со страницей 20/20 без таймаутов при подтверждённом пути — тогда `LATENCY_TARGETS`
  даст живые дельты по обеим целям и `LATENCY=OBSERVED`.
- Проверить устойчивость доли отказов страницы между окнами: 10 %, 5 %, 30 % — выборка малая,
  нужно ещё несколько окон для следующего объединения (третье окно уже готово к добавлению).
- Дождаться живого окна с перестройкой правила, чтобы ветки `RECOVERY_PHASES`/`EXPOSURE_SCOPE`
  проявились не только в пересчётах.

## Итог

Окно выполнено: контракты прошли (184 passed; `OUTCOME_WINDOWS_REPLAY`, `EXPOSURE_SCOPE_REPLAY`,
`CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`,
`RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`,
`FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS).
Наблюдатель стартовал до фоновых снимков, первое чтение (`−8.09` с) показывало правило; допуск —
34.7 с. Перестроек правила не было (`no_rule_changes`, `writes=0`), наблюдатель всё время видел
правило: **`PATH_HOSTFAKESPLIT_MD5=PASS`** (`+1293` пакета, `+149 221` байт, фон 0, слушатель
непрерывен). Клиентские серии: страница 14/20 (6 TLS-таймаутов, 30 %), CDN 20/20 —
**`CLIENT_OUTCOMES=OBSERVED`** (страница `+30.0` п.п., CDN `0.0` п.п.).
`LATENCY_TARGETS=PARTIAL` (CDN `COMPARABLE_CLIENT_TIMES`, `p50 −44.8` / `p95 +214.4` мс),
`LATENCY=UNCOMPARABLE`. **`ARCHIVE_OUTCOME_WINDOWS=OBSERVED`**: объединение двух сохранённых окон
дало 40 + 40 попыток, страница `+7.5` п.п., CDN `+2.5` п.п., контроль 0/40. Исходное состояние
возвращено, шлюз `HEALTHY`, поля служб совпали.
