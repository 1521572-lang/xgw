# ThinkCentre · доли отказов HTTPS Selective по целям

Окно по карточке сравнения клиентских исходов: наблюдатель применённой конфигурации запускается
до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов
на цель), чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все
контракты фазы A прошли, включая новый **`CLIENT_OUTCOMES_REPLAY=PASS`** (полное число попыток с
отказами и TLS-таймаутами, изолированные варианты с таймаутом процесса и TLS). В рабочем окне
**`CLIENT_OUTCOMES=OBSERVED`**: обе цели дали `COMPARABLE_CLIENT_OUTCOMES` — страница
`+10.0` п.п. отказов и TLS-таймаутов к объединённому контролю, CDN `0.0` п.п. (20/20).
Две естественные перестройки `daemon_rebuild` дали измеримые пары с удержанными пробами
(`RECOVERY_PHASES=OBSERVED`, `RECOVERY_PROBES=OBSERVED`), третье снятие попало за конец серии.
Путь не подтверждён (правило отсутствовало в первом чтении на `+1.02` с). Пересчёт сохранённого
прошлого окна (`ARCHIVE_CLIENT_OUTCOMES`) дал **`OBSERVED`**: страница `+10` п.п., CDN `+5` п.п.,
обе цели сопоставимы, общая задержка — `PARTIAL`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-CLIENT-OUTCOMES-THINKCENTRE-2026-12-04`, `1827f6b3ed3aca841d582072109d044d79b543b8` |
| Кандидат | `746e56dbbcc265d57d8126b70ab559d3947a3309` |
| Родитель | `72c354d4286058452d9b23263cc4adfb4d6e063e` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `de66df9d4cd32724d1cf4fbbfb01141bc73b7b8b4c11c64f1730003d5d54c2a4` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T14:16Z — 14:27Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (181 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** |
| `RECOVERY_PROBES_REPLAY` | **PASS** (2/2 варианта) |
| `RECOVERY_START_REPLAY` | **PASS** (3/3 варианта) |
| `CLIENT_OUTCOMES_REPLAY` | **PASS** (`test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` — включая `process_timeout` и `curl_exit_28_tls`; `test_split_control_compares_complete_targets_independently` 5/5; CLI `compare-window`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_CLIENT_OUTCOMES` | **OBSERVED** (обе цели `COMPARABLE_CLIENT_OUTCOMES`; страница `+10` п.п., CDN `+5` п.п.; латентность `PARTIAL`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в первом сэмпле на `+1.02` с; счётчики положительные) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1788`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (46 сэмплов; первое отсутствие `+1 020` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (5/5; `service_rows=90`, `writes=5`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** (все записи совпали точно) |
| `RECOVERY_PHASES` | **OBSERVED**: две пары `+936` → `+12 086` и `+105 256` → `+118 046` |
| `RECOVERY_PROBES` | **OBSERVED**: `service_probes={}` в обеих парах, `retained_probes` — страница и CDN |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273276`, подтверждённое отсутствие **23 940 мс** (8.76 %), две пары, `unpaired_removals=1` (снятие после конца серии) |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=3` (страница №9 и CDN №1 внутри, CDN №8 с пересечением) |
| `REQUEST_BOUNDARIES` | **withdrawal: observed** (CDN №8 пересёк снятие, успех), **restoration: NOT_OBSERVED**; `crossing_requests=1` |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.43` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 18/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN **`COMPARABLE_CLIENT_TIMES`** |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+10.0` п.п. отказа и TLS), CDN `COMPARABLE_CLIENT_OUTCOMES` (`0.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-client-outcomes-20261204` → `746e56db` |
| Кандидат / родитель | `746e56db` / `72c354d4` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 181 passed за 13.08 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | полное число попыток: страница с TLS-таймаутами и CDN с таймаутом процесса дают `delta_pp` и `delta_by_control_pp`; потеря попытки даёт `PARTIAL` + `incomplete_attempts` только для этой цели | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) | одиночный таймаут одной цели; несовпадения адреса/размеров/расписания; в т.ч. `outcome_comparisons` остаются `PARTIAL` с причиной | **PASS** |
| CLI `compare-window` (`test_compare_window_uses_standard_files_and_reports_incomplete_input`) | стандартные три файла и неполный вход | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3 варианта) | `before_series`, `straddles_series_start`, пара до старта вне сводки | **PASS** |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (2 варианта) | свежие `service_probes` и `retained_probes` | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | полный CLI по изолированным данным | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя и открытый остаток | **PASS** |

## B. Пересчёт предыдущего окна (`ARCHIVE_CLIENT_OUTCOMES`)

Три сохранённые серии прошлого окна пересчитаны помощником
`docs.helpers.selective_https_latency compare-window` без новых запросов:

| Поле | Значение |
| --- | --- |
| `SAVED_WINDOW` | `$HOME/zcod/work-recoverystart/window/out` (приватный каталог: `off-before.json`, `hostfakesplit_md5.json`, `off-after.json`) |
| `ARCHIVE_CLIENT_OUTCOMES` | **OBSERVED** |
| Общая задержка | **`PARTIAL`** (обе цели `incomplete_series` в активной серии) |
| Страница | **`COMPARABLE_CLIENT_OUTCOMES`**: `delta_pp` отказов **`+10.0`**, TLS-таймаутов **`+10.0`**; `delta_by_control_pp` к `off_before` и `off_after` — `+10.0/+10.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`**: `delta_pp` отказов **`+5.0`**, TLS-таймаутов **`+5.0`**; `delta_by_control_pp` — `+5.0/+5.0` |
| Попытки | контроль `off` 20/20 + 20/20; активная 18/20 страница (2 TLS) и 19/20 CDN (1 TLS) |

Доли совпали с ожидаемыми по карточке: `+10` п.п. для страницы и `+5` п.п. для CDN; состав
попыток полный, поэтому сравнение исходов сопоставимо, хотя сравнение задержки осталось `PARTIAL`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 7.0 с → `preparing/probe_inbound` 11.7 с → `preparing/nfqueue` 28.7 с → `active` (`youtube_transport_ok`) на **37.3 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 732 мс; CDN — `204`, 246 мс |
| **Первое чтение наблюдателя** | **`−8 222.5` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 341.242 / 218.725 | 634.256 / 231.339 | 133.66 | 4 |
| `hostfakesplit_md5` | 20 + 20 | **18 / 20** | 2 (`curl_exit_28_tls`) | 391.576 / 201.259 | 740.206 / 252.073 | 273.66 | 9 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 356.067 / 231.681 | 689.625 / 323.291 | 133.61 | 2 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 030 446 байт
(18 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +14.825` / `p95 +55.369` мс,
CDN `p50 +12.956` / `p95 +91.952` мс; относительный дрейф `p50` — 4.16 % / 5.59 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.870 / 2.938 | 171.193 / 460.778 | 92.895 / 125.047 | 75.227 / 77.483 |
| `off-before` | CDN | 0.710 / 2.412 | 167.161 / 180.735 | 49.811 / 51.844 | 0.092 / 0.481 |
| `hostfakesplit_md5` | страница | 1.164 / 6.037 | 143.453 / 280.003 | 141.230 / 378.700 | 61.322 / 153.563 |
| `hostfakesplit_md5` | CDN | 0.628 / 2.635 | 150.846 / 201.884 | 49.930 / 53.950 | 0.095 / 0.198 |
| `off-after` | страница | 1.040 / 4.177 | 173.595 / 291.305 | 96.120 / 169.884 | 76.214 / 416.019 |
| `off-after` | CDN | 1.002 / 6.783 | 176.233 / 260.209 | 52.252 / 103.319 | 0.124 / 0.241 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.053 | после первого возврата (`+12.086`), вне интервалов |
| страница | 3 | `curl_exit_28_tls` | 28.000 — 31.054 | вне интервалов |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.14 | `active` | 54 / 5 105 | 54 |
| 2 (фон после, +4.23 с) | −3.91 | `active` | 54 / 5 105 | 54 |
| 3 (до серии) | −0.47 | `active` | 54 / 5 105 | 54 |
| 4 (после серии) | **+274.71** | **`active`** (`youtube_transport_ok`) | 1 839 / 157 076 | 1 842 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1785`, `rule_bytes +151 971`, `packet_ids +1788` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1788`, последнее положительное `+273 621` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 14:19:39 — 14:24:39 UTC |
| 4-й снимок | `+1.43` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 46 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+1 020` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — правило отсутствовало в первом же
сэмпле серии (перестройка началась через 0.94 с). Счётчики при этом положительные, фон нулевой,
слушатель непрерывен.

## F. Журнал, атрибуция и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.7 с; строк — 117 |
| Строк службы между первым и последним чтениями | **90** (`service_rows=90`) |
| Записей применения Xray | **5** (`writes=5`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +9 242 | +9 158 | **+936** | `daemon_rebuild` | `api` | **`attributed`** |
| 2 | возвращено | +20 321 | +20 308 | **+12 086** | `zapret2_route` | `api` | **`attributed`** |
| 3 | снято | +113 560 | +113 478 | **+105 256** | `daemon_rebuild` | `api` | **`attributed`** |
| 4 | возвращено | +126 318 | +126 268 | **+118 046** | `zapret2_route` | `api` | **`attributed`** |
| 5 | снято | +283 203 | +283 152 | **+274 930** (после конца серии) | `daemon_rebuild` | `api` | **`attributed`** |

`LATE_LOG_LIVE=NOT_OBSERVED`: все записи совпали точно; `unattributed`, `ambiguous`,
`no_rule_changes`, `inconclusive`, `BLOCKED_READ` не возникали. Пятое снятие — после конца серии,
поэтому `unpaired_removals=1`, но открытого интервала внутри серии нет.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 276** |
| `attributed_absence_ms` / доля | **23 940** / **8.76 %** |
| `attributed_intervals` | `+936 — +12 086` (11.15 с) и `+105 256 — +118 046` (12.79 с) |
| `untimed_intervals` | нет |
| `unpaired_removals` | **1** (снятие `+274 930` уже после серии) |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — две полные измеренные пары:

| Пара | Снятие | Возврат | Первое `route_reconcile` | Первое `active` | `service_probes` | `retained_probes` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `+936` | `+12 086` | `+4 480` | `+13 841` | `{}` | страница `−14 635…−13 903` (732 мс), CDN `−13 902…−13 656` (246 мс) |
| 2 | `+105 256` | `+118 046` | `+106 261` | `+118 709` | `{}` | страница `−14 636…−13 904`, CDN `−13 903…−13 657` |

**`RECOVERY_PROBES=OBSERVED`**: новых проб, целиком завершившихся внутри пар, нет
(`service_probes={}`); обе штатные пробы (страница 732 мс, CDN 246 мс) завершились до старта серии
и совпали по меткам в свежих снимках `active` до снятия и после возврата — сохранены как
`retained_probes` в обеих парах. Пар, пересекающих старт серии (`before_series` /
`straddles_series_start`), в этом окне нет — обе пары лежат внутри.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.66 с, 46 сэмплов маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует; снятия/возвраты — штатные `daemon_rebuild` / `zapret2_route` |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **observed** |
| `intersecting_requests` | **3** |
| `overlap_reason` | — |
| Измеренных пар | **2** |
| `crossing_requests` | **1** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | **1 / 1 / 0** (страница №9, 112 001 — 112 433) | **1 / 1 / 0** (CDN №1, 7 000 — 7 271) |
| `overlap` | 0 / 0 / 0 | **1 / 1 / 0** (CDN №8, 105 000 — 105 273) |
| `outside` | 19 / 17 / 2 | 18 / 18 / 0 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+936`, `+105 256`) | 0 / 0 / 0 | **1 / 1 / 0** (CDN №8 на `+105 000…+105 273`) | **observed** |
| `restoration` (`+12 086`, `+118 046`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Запрос страницы №9 и CDN №1 целиком попали в интервалы подтверждённого отсутствия и **успешно**
завершились; CDN №8 пересёк снятие на `+105 256` — тоже успешно. Обе клиентские попытки внутри
первого интервала (CDN №1) и второго (страница №9) не пострадали, а два TLS-таймаута страницы
(№2, №3) лежат вне интервалов — при неизменном правиле после первого возврата.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 18/20) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 −24.103` / `p95 −39.554` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 +12.956` / `p95 +91.952`;
`delta_by_control_ms` — к `off_before`: `p50 −17.466` / `p95 +20.734`, к `off_after`:
`p50 −30.422` / `p95 −71.218` мс. Общий результат пары — **`PARTIAL`**;
**`LATENCY=UNCOMPARABLE`** из-за неполной страницы.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 2 / 0** | **0 / 2 / 0** | **`+10.0` / `+10.0`** | `+10.0/+10.0` и `+10.0/+10.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 0 / 0** | **0 / 0 / 0** | **`0.0` / `0.0`** | `0.0/0.0` и `0.0/0.0` |

Итог: **`CLIENT_OUTCOMES=OBSERVED`** — расписание попыток полное (10 + 20 + 10 на цель), поэтому
доли отказов и TLS-таймаутов сопоставимы по обеим целям даже при частичном сравнении задержки.
Страница в активной серии дала 2 отказа из 20 (10 %), оба — TLS-таймауты; контроль — 0 %;
CDN — 0 отказов из 20 и в контроле. Дельты в процентных пунктах относятся к этому окну и малой
выборке; о режиме по ним судить нельзя без подтверждённого пути (`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`).

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.43` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` после серии не возникал, пятого снимка не
требовалось. Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box не
было — `HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`: те же
InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 22.06 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в первом сэмпле на `+1.02` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1788`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (46 сэмплов, первое отсутствие `+1 020` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (5/5) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (две пары: `+936→+12 086`, `+105 256→+118 046`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` в обеих парах) |
| `SERIES_EXPOSURE` | **observed** (23 940 мс, 8.76 %, `unpaired_removals=1` после серии) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=3`) |
| `REQUEST_BOUNDARIES` | **withdrawal observed** (CDN №8, успех), **restoration NOT_OBSERVED**; `crossing_requests=1` |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL`, CDN `COMPARABLE_CLIENT_TIMES` |
| `CLIENT_OUTCOMES` | **OBSERVED** (страница `+10.0` п.п., CDN `0.0` п.п., обе цели сопоставимы) |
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

1. **`CLIENT_OUTCOMES=OBSERVED` впервые живым окном**: обе цели `COMPARABLE_CLIENT_OUTCOMES` —
   страница `+10.0` п.п. отказов и TLS-таймаутов (2/20 против 0/20 в обоих контролях), CDN
   `0.0` п.п. (20/20 и там, и там). Полное расписание 10 + 20 + 10 позволяет сравнивать исходы
   даже при неполном сравнении задержки.
2. **Две естественные перестройки в одном окне**: `+936 → +12 086` и `+105 256 → +118 046`,
   суммарное подтверждённое отсутствие 23 940 мс (8.76 %), `RECOVERY_PHASES=OBSERVED`; третье
   снятие (`+274 930`) — уже после конца серии (`unpaired_removals=1`).
3. **`RECOVERY_PROBES=OBSERVED`**: в обеих парах `service_probes={}` (новых проб внутри пар нет),
   а штатные пробы страницы (732 мс) и CDN (246 мс) сохранены как `retained_probes` — их метки
   совпали в свежих снимках `active` до снятия и после возврата.
4. **Клиентские попытки внутри интервалов отсутствия успешны**: CDN №1 (7 000 — 7 271) и
   страница №9 (112 001 — 112 433) внутри интервалов, CDN №8 пересёк снятие на `+105 256` —
   все успешны; TLS-таймауты страницы (№2, №3) лежат вне интервалов.
5. **Путь не подтверждён**: правило отсутствовало в первом сэмпле серии (`+1 020` мс), хотя
   счётчики положительные (`+1785` пакетов, `+151 971` байт) и слушатель непрерывен.
6. **`ARCHIVE_CLIENT_OUTCOMES=OBSERVED`**: пересчёт прошлого окна дал ровно ожидаемые доли —
   страница `+10` п.п., CDN `+5` п.п., обе цели сопоставимы, общая задержка `PARTIAL`.

## Остаток

- Собрать окно с подтверждённым путём (`PATH_HOSTFAKESPLIT_MD5=PASS`) и полными сериями, чтобы
  получить одновременно `CLIENT_OUTCOMES=OBSERVED` и живые дельты задержки по обеим целям.
- Проверить `RECOVERY_PROBES` с новой пробой, завершившейся внутри пары (сейчас только
  `retained_probes`), и `straddles_series_start` на живом окне.
- Оценить, воспроизводится ли доля отказов страницы (≈10 % в активной серии при неизменном
  правиле) в следующем окне — это малая выборка одного окна.

## Итог

Окно выполнено: контракты прошли (181 passed; `CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`,
`RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`,
`BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−8.22` с) показывало правило; допуск — 37.3 с. В окне прошли две естественные перестройки:
снятия `daemon_rebuild` на `+936` и `+105 256` мс, возвраты `zapret2_route` на `+12 086` и
`+118 046` мс — **`RECOVERY_PHASES=OBSERVED`**, подтверждённое отсутствие 23 940 мс (8.76 %),
**`RECOVERY_PROBES=OBSERVED`** (`service_probes={}`, `retained_probes` — страница 732 мс и CDN
246 мс). Счётчики серии: `+1785` пакетов, `+151 971` байт при нулевом фоне; слушатель непрерывен
(300/300). Путь не подтверждён (`UNCONFIRMED`, правило отсутствовало в первом сэмпле).
**`CLIENT_OUTCOMES=OBSERVED`**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+10.0` п.п. отказов и
TLS-таймаутов), CDN `COMPARABLE_CLIENT_OUTCOMES` (`0.0` п.п.); `LATENCY_TARGETS=PARTIAL` (CDN
`COMPARABLE_CLIENT_TIMES`, `p50 −24.1` / `p95 −39.6` мс), `LATENCY=UNCOMPARABLE`.
**`ARCHIVE_CLIENT_OUTCOMES=OBSERVED`** — пересчёт прошлого окна дал ожидаемые `+10` п.п. страницы
и `+5` п.п. CDN при общей задержке `PARTIAL`. Исходное состояние возвращено, шлюз `HEALTHY`,
поля служб совпали.
