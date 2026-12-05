# ThinkCentre · сводка отказов HTTPS Selective для окон с неподтверждённым путём

Окно по карточке двух групп окон: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая расширенный **`UNCONFIRMED_OUTCOMES_REPLAY=PASS`** (два окна
с неподтверждённым путём дают собственный диапазон, статистика подтверждённых окон сохраняется,
индивидуальный вывод при одном окне и отказ при повторной передаче тех же серий).
В рабочем окне прошли **две естественные перестройки** `daemon_rebuild` → `zapret2_route`
с **запоздавшими записями возврата** — **`LATE_LOG_LIVE=OBSERVED`** (задержки 12 и 10 мс) и
**`RECOVERY_PHASES=OBSERVED`** с границами чтений по возвратам. Путь не подтверждён
(правило отсутствовало в чтении на `+121.6` с), поэтому окно относится к группе «неподтверждённый
путь». Пересчёт (`ARCHIVE_UNCONFIRMED_OUTCOMES`) дал **`PARTIAL`**: подтверждённая сводка полностью
совпала с ожидаемой, страница неподтверждённой группы тоже (`+22.5` п.п., диапазон `+5…+40`),
а объединённая дельта CDN не выдана из-за `peer_mismatch` (разные разрешённые адреса CDN в двух
окнах группы) — приведены индивидуальные дельты `+5.0` и `0.0`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-UNCONFIRMED-OUTCOMES-THINKCENTRE-2026-12-04`, `ab57b297e72745d629c89603c91b4c2a7f1bc70d` |
| Кандидат | `cbb6221f78d5cbdc66e4d6f2a68b7107a8ffac65` |
| Родитель | `4fc6b6ec20d46dd0af07a12d1257ee33dbd04c1e` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `429e626a7707fb5ec6ed3b3e300a08a5b01a5d98f4cbb4f06d4a65f3521b1d8d` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T08:32Z — 08:43Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (186 passed) |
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
| `OUTCOME_SPREAD_REPLAY` | **PASS** |
| `OUTCOME_PATH_REPLAY` | **PASS** |
| `UNCONFIRMED_OUTCOMES_REPLAY` | **PASS** (`test_compare_outcome_windows_keeps_unconfirmed_path_separate`: два окна → свой диапазон, подтверждённая статистика сохранена, одно окно — индивидуально, повторная передача серий отклонена) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_UNCONFIRMED_OUTCOMES` | **PARTIAL**: подтверждённая сводка — `OBSERVED` (60 + 60, `+15` / `+1.667` п.п., диапазоны `+5…+30` / `0…+5`); страница неподтверждённой группы — `OBSERVED` (40 + 40, `+22.5` п.п., диапазон `+5…+40`); CDN неподтверждённой группы — `PARTIAL` (`peer_mismatch`), индивидуальные дельты `+5.0` и `0.0` |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+121.6` с) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1375`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (51 сэмпл; первое отсутствие `+121 615` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** (штатный отказ пробы не зафиксирован) |
| `WRITE_ATTRIBUTION` | **attributed** (4/4; `service_rows=94`, `writes=4`) |
| `LATE_LOG_LIVE` | **OBSERVED** — два возврата `zapret2_route/api` с задержкой 12 и 10 мс |
| `RECOVERY_PHASES` | **OBSERVED** (две пары с границами чтений: снятия `+121 602` и `+157 604`, возвраты `[123 247…127 095]` и `[161 181…166 319]`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` — страница 581 мс и CDN 172 мс) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273175`, точного отсутствия **0 мс**, `unpaired_removals=0`, два возможных интервала `+120 594…+127 095` и `+155 681…+166 319` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; 1 + 1 попытка в возможных интервалах — `unmeasured`) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+0.93` с) |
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
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-unconfirmed-outcomes-20261204` → `cbb6221f` |
| Кандидат / родитель | `cbb6221f` / `4fc6b6ec` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 186 passed за 17.21 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (расширенный) | два окна с неподтверждённым путём дают собственный диапазон, подтверждённая сводка сохраняется; при одном окне — индивидуальный вывод; повторная передача тех же серий отклоняется | **PASS** |
| `test_compare_outcome_windows_reports_observed_delta_ranges` | диапазоны по трём окнам | **PASS** |
| `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks` | суммарные попытки, дельты окон, разные адреса при сопоставимой другой цели | **PASS** |
| `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | полные попытки с отказами/TLS и таймаутом процесса | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `test_selective_unpaired_withdrawal_before_start_extends_into_series` | границы подсчёта снятий | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3 варианта), `…identify_a_probe_result_retained_across_withdrawal` (2), `…preserve_late_withdrawal_and_post_series_restoration` | пары через старт серии, свежие/удержанные пробы, запоздавшее снятие | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария), `…counts_both_boundary_types_but_only_one_attempt` | пересечения и границы | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса), `test_fallback_cli_links_attempts_…` (2 варианта), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | запоздавшие записи, `fallback`, порядок закрытия допуска | **PASS** |

## B. Пересчёт двух групп окон (`ARCHIVE_UNCONFIRMED_OUTCOMES`)

Пять сохранённых троек серий сравнены помощником `compare-outcome-windows` с двумя
`--unconfirmed-window` (без новых запросов):

| Поле | Значение |
| --- | --- |
| `SAVED_FIRST` / `SAVED_SECOND` / `SAVED_THIRD` | `$HOME/zcod/work-recoverystart/window/out`, `$HOME/zcod/work-exposurescope/window/out`, `$HOME/zcod/work-outcomewindows/window/out` (подтверждённые окна; пути приватные) |
| `SAVED_REBUILDS` | `$HOME/zcod/work-outcomespread/window/out` — окно с двумя снятиями правила |
| `SAVED_FALLBACK` | `$HOME/zcod/work-outcomepath/window/out` — окно со штатным `fallback` |
| `ARCHIVE_UNCONFIRMED_OUTCOMES` | **PARTIAL** |

| Группа | Цель | Попытки активные / контрольные | Отказы активные | `delta_pp` | `delta_pp_range` | Результат |
| --- | --- | --- | --- | --- | --- | --- |
| подтверждённые | страница | 60 / 60 | 9 TLS | **`+15.0`** | **`+5.0…+30.0`** | `COMPARABLE_CLIENT_OUTCOMES` |
| подтверждённые | CDN | 60 / 60 | 1 TLS | **`+1.667`** | **`0.0…+5.0`** | `COMPARABLE_CLIENT_OUTCOMES` |
| неподтверждённые | страница | 40 / 40 | 9 TLS (1 + 8) | **`+22.5`** | **`+5.0…+40.0`** | `COMPARABLE_CLIENT_OUTCOMES` |
| неподтверждённые | CDN | 40 / 40 | 1 TLS (1 + 0) | — | — | **`PARTIAL`**, причина **`peer_mismatch`** |

Индивидуальные дельты неподтверждённых окон: окно с двумя снятиями — страница `+5.0`, CDN `+5.0`;
окно со штатным `fallback` — страница `+40.0`, CDN `0.0`. Объединённый контроль в обеих группах
без отказов. Подтверждённая сводка полностью совпала с ожидаемой; страница неподтверждённой
группы тоже (`+22.5` п.п., диапазон `+5…+40`). CDN неподтверждённой группы объединённую дельту
не получил, потому что в двух окнах группы использовались **разные разрешённые адреса CDN**
(адреса остаются на машине); при этом страница во всех окнах использовала один и тот же адрес.
Это наблюдение о клиентских исходах окон с неодинаковыми событиями пути: подтверждённая группа
и страница неподтверждённой группы сохраняют статистику, а CDN требует одинакового адреса.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 6.7 с → `preparing/probe_inbound` 20.9 с → `preparing/nfqueue` 28.7 с → `active` (`youtube_transport_ok`) на **35.4 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 581 мс; CDN — `204`, 172 мс |
| **Первое чтение наблюдателя** | **`−7 682.8` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 348.958 / 223.300 | 428.360 / 232.171 | 133.51 | 6 |
| `hostfakesplit_md5` | 20 + 20 | **19 / 19** | 2 (`curl_exit_28_tls`) | 492.845 / 162.679 | 888.770 / 264.028 | 273.51 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 335.513 / 216.090 | 424.735 / 305.725 | 133.79 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 087 693 байта
(19 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 −13.445` / `p95 −3.625` мс,
CDN `p50 −7.210` / `p95 +73.554` мс; относительный дрейф `p50` — 3.85 % / 3.23 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.877 / 4.635 | 172.543 / 187.323 | 95.127 / 164.907 | 75.026 / 85.683 |
| `off-before` | CDN | 0.732 / 2.208 | 168.846 / 181.972 | 51.162 / 54.278 | 0.085 / 0.106 |
| `hostfakesplit_md5` | страница | 0.811 / 1.390 | 99.460 / 438.610 | 353.734 / 403.324 | 41.207 / 78.778 |
| `hostfakesplit_md5` | CDN | 0.626 / 6.534 | 115.375 / 209.652 | 46.701 / 49.438 | 0.102 / 0.319 |
| `off-after` | страница | 0.875 / 2.100 | 166.244 / 188.266 | 94.186 / 156.745 | 73.881 / 78.274 |
| `off-after` | CDN | 0.629 / 2.074 | 165.174 / 254.691 | 50.068 / 53.176 | 0.102 / 0.139 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.031 | вне интервалов перестроек |
| CDN | 16 | `curl_exit_28_tls` | 217.000 — 220.029 | вне интервалов перестроек |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −7.62 | `active` | 42 / 3 888 | 42 |
| 2 (фон после, +4.08 с) | −3.54 | `active` | 42 / 3 888 | 42 |
| 3 (до серии) | −0.48 | `active` | 42 / 3 888 | 42 |
| 4 (после серии) | **+274.10** | **`active`** (`youtube_transport_ok`) | 1 395 / 342 121 | 1 417 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1353`, `rule_bytes +338 233`, `packet_ids +1375` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1375`, последнее положительное `+273 682` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 08:35:32 — 08:40:32 UTC |
| 4-й снимок | `+0.93` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 51 сэмпл, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+121 615` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — наблюдатель зафиксировал отсутствие
правила на `+121.6` с (первая перестройка). Счётчики при этом положительные, фон нулевой,
слушатель непрерывен.

## F. Журнал, атрибуция, `LATE_LOG_LIVE` и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 307.6 с; строк — 95 |
| Строк службы между первым и последним чтениями | **94** (`service_rows=94`) |
| Записей применения Xray | **4** (`writes=4`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +129 297 | +129 285 | `+121 602` | `daemon_rebuild` | `api` | **`attributed`** |
| 2 | возвращено | +134 778 | +134 790 | `+127 107` (лог), чтение `+127 095` | `zapret2_route` | `api` | **`attributed_late_log`** (12 мс) |
| 3 | снято | +165 300 | +165 287 | `+157 604` | `daemon_rebuild` | `api` | **`attributed`** |
| 4 | возвращено | +174 002 | +174 013 | `+166 330` (лог), чтение `+166 319` | `zapret2_route` | `api` | **`attributed_late_log`** (10 мс) |

**`LATE_LOG_LIVE=OBSERVED`**: оба возврата — `zapret2_route/api` с задержкой записи 12 и 10 мс;
следующее чтение видело тот же отпечаток и состояние, конкурирующих записей нет.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 175** |
| `attributed_absence_ms` / доля | **0** / 0 % (точных пар нет) |
| `untimed_intervals` | `+120 594 — +127 095` (6.50 с) и `+155 681 — +166 319` (10.64 с) |
| `unpaired_removals` / вне серии | **0** / **0** |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — две пары с границами чтений (`pairs_with_bounds`):

| Пара | Границы снятия, мс | Границы возврата, мс | `restoration_window` | Фазы, мс | `retained_probes` |
| --- | --- | --- | --- | --- | --- |
| 1 | `121 602 — 121 602` | `123 247 — 127 095` | **`within_series`** | `route_reconcile 122 431`, `active 127 613` | страница `−12 039…−11 458` (581 мс), CDN `−11 457…−11 285` (172 мс) |
| 2 | `157 604 — 157 604` | `161 181 — 166 319` | **`within_series`** | `route_reconcile 160 265`, `active 166 849` | страница `−12 039…−11 458`, CDN `−11 457…−11 285` |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пар нет (`service_probes={}`); обе штатные пробы
завершились до старта серии и сохранены как `retained_probes` — метки совпали в свежих снимках
`active` до снятия и после возврата.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.51 с, 51 сэмпл маршрута, 4 снимка) штатный отказ пробы не зафиксирован: снимки 1–3 и 4 — `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует; снятия/возвраты — штатные `daemon_rebuild` / `zapret2_route` |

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
| `outside` | 19 / 18 / 1 | 19 / 18 / 1 |
| `unmeasured` | **1 / 1 / 0** (в возможном интервале) | **1 / 1 / 0** |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+121 602`, `+157 604`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Попытки в возможных интервалах отсутствия завершились успешно; обе границы перестроек живыми
запросами не пересекались.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Общий результат пары — **`PARTIAL`** (по одному TLS-таймауту на цель); официальные дельты не
рассчитывались. **`LATENCY=UNCOMPARABLE`**. Контрольные половины полные и сопоставимые.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы. Это окно — шестое
с подтверждённым `PATH_OFF`; путь неподтверждён из-за двух перестроек, поэтому в будущих
объединениях оно войдёт в группу «неподтверждённый путь»; адреса страницы и CDN совпали
с подтверждённой группой.

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+0.93` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений); обе перестройки прошли с сохранением
слушателя. Смены поколения sing-box не было — `HOST_FIELDS=MATCH` (`xgw.service`,
`xgw-xray.service`, `xgw-singbox-green.service`: те же InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 16.20 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+121.6` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1375`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (51 сэмпл, первое отсутствие `+121 615` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (4/4) |
| `LATE_LOG_LIVE` | **OBSERVED** (два возврата, задержки 12 и 10 мс) |
| `RECOVERY_PHASES` | **OBSERVED** (две пары с границами чтений, `within_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` в обеих парах) |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=0`, два возможных интервала) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; 1 + 1 в `unmeasured`) |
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

1. **`UNCONFIRMED_OUTCOMES_REPLAY=PASS`** — расширенный контракт: два окна с неподтверждённым
   путём дают собственный диапазон, подтверждённая статистика сохраняется, одно окно — отдельно,
   повторная передача тех же серий отклоняется.
2. **`ARCHIVE_UNCONFIRMED_OUTCOMES=PARTIAL`**: подтверждённая сводка совпала полностью
   (60 + 60, `+15` / `+1.667` п.п., диапазоны `+5…+30` / `0…+5`); страница неподтверждённой
   группы тоже (`40 + 40`, 9 TLS, `+22.5` п.п., диапазон `+5…+40`); CDN неподтверждённой группы —
   `peer_mismatch` (разные разрешённые адреса CDN в двух окнах), объединённая дельта не выдана,
   индивидуальные — `+5.0` и `0.0`.
3. **`LATE_LOG_LIVE=OBSERVED` живым окном**: два возврата `zapret2_route/api` с задержкой записи
   12 и 10 мс; `RECOVERY_PHASES` дал пары с границами чтений (`[123 247…127 095]` и
   `[161 181…166 319]`), `SERIES_EXPOSURE` — два возможных интервала, точного отсутствия 0 мс.
4. **Обе цели по одному TLS-таймауту** (страница №2, CDN №16) при подтверждённых счётчиках пути:
   `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`; `CLIENT_OUTCOMES=OBSERVED` по `+5.0` п.п.
5. **CDN требует одинакового адреса для объединения**: даже в группе «неподтверждённый путь»
   смена разрешённого адреса CDN между окнами делает сводку частичной, тогда как страница
   с неизменным адресом сохраняет полную сводку.

## Остаток

- Собрать окно с подтверждённым путём и полными сериями, чтобы получить `LATENCY=OBSERVED`.
- Для CDN неподтверждённой группы получить окно с тем же разрешённым адресом, что и в соседнем
  окне, — тогда объединённая дельта `+2.5` п.п. станет вычислимой.
- Проверить, воспроизводится ли `LATE_LOG_LIVE` на каждой естественной перестройке (сейчас 2/2
  возврата запоздали на 10–12 мс).

## Итог

Окно выполнено: контракты прошли (186 passed; `UNCONFIRMED_OUTCOMES_REPLAY`, `OUTCOME_PATH_REPLAY`,
`OUTCOME_SPREAD_REPLAY`, `OUTCOME_WINDOWS_REPLAY`, `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`,
`RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−7.68` с) показывало правило; допуск — 35.4 с. В окне прошли две перестройки с запоздавшими
записями возврата: **`LATE_LOG_LIVE=OBSERVED`** (12 и 10 мс), **`RECOVERY_PHASES=OBSERVED`**
с границами чтений, **`RECOVERY_PROBES=OBSERVED`**; счётчики серии `+1353` пакета,
`+338 233` байта при нулевом фоне; слушатель непрерывен (300/300). Путь не подтверждён
(`UNCONFIRMED`). Клиентские серии: страница 19/20, CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`**
(обе цели `+5.0` п.п.), `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.
**`ARCHIVE_UNCONFIRMED_OUTCOMES=PARTIAL`**: подтверждённая сводка и страница неподтверждённой
группы совпали с ожидаемыми (`+15` / `+22.5` п.п., диапазоны `+5…+30` / `+5…+40`), CDN
неподтверждённой группы — `peer_mismatch` с индивидуальными дельтами `+5.0` и `0.0`.
Исходное состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
