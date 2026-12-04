# ThinkCentre · границы возврата правила Selective по чтениям

Окно по карточке границ возврата: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`RECOVERY_BOUNDS_REPLAY=PASS`** (запоздавшее снятие + возврат после
серии + свежие фазы в одной паре). В рабочем окне зафиксирована **штатная смена поколения
sing-box** (`dns_hosts`): правило снято источником `singbox_generation` на `+0.677` с и возвращено
`zapret2_route` на `+8.686` с — это **измеренная пара** с границами чтений
(`RECOVERY_PHASES=OBSERVED`), подтверждённое отсутствие `8 009` мс (2.93 % серии). Клиентская
попытка CDN, целиком попавшая в интервал отсутствия, завершилась успешно; остальные сбои — 7
таймаутов TLS вне интервала. Активная серия неполная по обеим целям: `LATENCY=UNCOMPARABLE`,
`LATENCY_TARGETS=PARTIAL`. Пересчёт сохранённого предыдущего окна (`ARCHIVE_RECOVERY`) дал
**`OBSERVED`**: две пары с границами, вторая — `restoration_window=after_series`. Исходное
состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-BOUNDS-THINKCENTRE-2026-12-04`, `1fc9778e909a6d233d0811a4dacc4cae40530279` |
| Кандидат | `d397f43a7edb678c9363ab3d44debccb59c750e2` |
| Родитель | `d0a339d1d78181d1367695628818c3f3a3c3d851` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `caa4c5fab92634a723b2f09715f40476c66b14f4f783d03d757d3f7a1a55c498` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T11:45Z — 11:56Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (175 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI: `stable`, `paired`, `open_start`, `late_log`) |
| `BOUNDARY_REPLAY` | **PASS** (одна попытка на обеих границах; CDN-таймаут на границе возврата) |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 `failure_closes_gate_before_fallback`) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса запоздавших записей) |
| `RECOVERY_PHASES_REPLAY` | **PASS** (точные фазы в `paired`; в `late_log` — `pairs=[]` и `pairs_with_bounds` с окном `within_series`) |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** (`test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration`: запоздавшее снятие, возврат после серии, свежие фазы в одной паре, устаревшая проба отброшена) |
| `LATENCY_TARGETS_REPLAY` | **PASS** (`test_split_control_compares_complete_targets_independently`, `test_compare_window_uses_standard_files_and_reports_incomplete_input`) |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения: `no_listener`, `denied`) |
| `ARCHIVE_RECOVERY` | **OBSERVED** (две пары с границами; вторая — `restoration_window=after_series`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в первом же чтении на `+0.715` с) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +992`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (44 сэмпла; первое отсутствие `+715` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** (штатный отказ пробы не зафиксирован) |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** (потери слушателя и `fallback` нет) |
| `WRITE_ATTRIBUTION` | **attributed** (2/2; `service_rows=68`, `writes=2`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** (обе записи совпали точно) |
| `RECOVERY_PHASES` | **OBSERVED**: пара `+677` → `+8 686` мс, фазы `route_reconcile +3 461`, первое `active` `+9 360` |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273232`, подтверждённое отсутствие **8 009 мс** (2.93 %), `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=1` (CDN №1 внутри интервала, успех) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.13` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 15/20, CDN 18/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **CHANGED** (поколение sing-box: `blue` → `green`, `dns_hosts`; `xgw.service` и `xgw-xray.service` без изменений) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-bounds-20261204` → `d397f43a` |
| Кандидат / родитель | `d397f43a` / `d0a339d1` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 175 passed за 13.23 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие и возврат после серии связываются в одну пару с границами чтений `[0, 4000]` и `[12 300, 12 300]`, `restoration_window=after_series`, свежие `route_reconcile`/`probe_inbound`/`active`, проба до достоверной границы снятия отброшена | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | `stable` — 0 записей и `no_attributed_intervals`; `paired` — 5 000 мс отсутствия, 2 пересечения; `open_start` — `crossing_requests=1`, `intersecting_requests=0`; `late_log` — 36 мс, `attributed_late_log`, `pairs=[]` + `pairs_with_bounds` `within_series`, попытки в `unmeasured` | **PASS** |
| `test_request_overlap_counts_both_boundary_types_but_only_one_attempt` | одна попытка, пересёкшая обе границы, считается один раз | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | запись за пределом 100 мс, конкурирующая запись, иной следующий отпечаток, отсутствие следующего чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | подтверждённая потеря слушателя и открытый остаток `unmeasured`; при отказе чтения привязка неподтверждена | **PASS** |
| `test_route_observations_link_fresh_fallback_to_its_failed_service_probe` | свежий `fallback` ↔ отказ штатной пробы | **PASS** |
| `test_failure_closes_gate_before_fallback` (4 кейса) | порядок «закрыть допуск → снять маршрут → остановить процесс» | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) + `test_compare_window_uses_standard_files_and_reports_incomplete_input` | одиночный таймаут одной цели, несовпадения адреса/размеров/расписания, неполный вход | **PASS** |

## B. Пересчёт предыдущего окна (`ARCHIVE_RECOVERY`)

Сохранённый комплект окна предыдущего отчёта (`hostfakesplit_md5.json`, `route.jsonl`,
`writes.jsonl`) пересчитан помощником `docs.helpers.xray_config_writes` с
`--rule-observations --service-journal --boot-id --series`:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-fallbackrequests/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-fallbackrequests/window/detail/active` (приватный каталог наблюдений) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходном журнале (совпал во всех 93 записях; значение приватно) |
| `ARCHIVE_RECOVERY` | **OBSERVED** |
| Записей службы / применений | `service_rows=82`, `writes=4` |
| Пары | `pairs=[]`; `pairs_with_bounds` — **2** |

| Пара | Границы снятия, мс | Границы возврата, мс | `restoration_window` | Фазы, мс | Пробы |
| --- | --- | --- | --- | --- | --- |
| 1 | `11 888 — 13 207` | `23 039 — 23 039` | **`within_series`** | `route_reconcile 15 842`, `active 23 660` | нет |
| 2 | `265 215 — 267 149` | `281 693 — 281 693` | **`after_series`** | `route_reconcile 269 882`, `active 282 363` | нет |

Обе записи снятия — `daemon_rebuild/api` с запозданием (4 и 22 мс, `attributed_late_log`), оба
возврата — `zapret2_route/api` (`attributed`). Границы снятий совпали с исходными чтениями
прошлого отчёта (`+11 888`/`+13 207` и `+265 215`/`+267 149`); вторая пара действительно имеет
`restoration_window=after_series`. Успешных штатных проб целиком внутри пар не найдено. Пересчёт
выполнен по сохранённым данным, без новых запросов.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` на 6.8 с → `preparing/probe_inbound` 13.3 с → `preparing/nfqueue` 20.0 с → `active` (`youtube_transport_ok`) на **32.8 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 594 мс; CDN — `204`, 217 мс |
| **Первое чтение наблюдателя** | **`−9 099.1` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

Во время допуска прошла штатная смена поколения sing-box (см. раздел M): новый процесс
`xgw-singbox-green` запущен примерно на `−6.3` с от старта серии, новое поколение проверено на
`−5.63` с, применение маршрута с источником `singbox_generation` попало уже в серию.

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 375.785 / 233.993 | 420.544 / 270.028 | 133.67 | 4 |
| `hostfakesplit_md5` | 20 + 20 | **15 / 18** | 7 (`curl_exit_28_tls`) | 548.693 / 185.149 | 1103.437 / 375.225 | 273.78 | 5 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 372.130 / 252.630 | 443.050 / 299.689 | 133.83 | 8 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 858 705 байт
(15 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 −3.655` / `p95 +22.506` мс,
CDN `p50 +18.637` / `p95 +29.661` мс; относительный дрейф `p50` — страница 0.97 %, CDN 7.38 %
(порог 35 %) — половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.038 / 2.528 | 188.245 / 250.637 | 97.600 / 106.904 | 83.023 / 117.576 |
| `off-before` | CDN | 0.749 / 3.737 | 181.557 / 211.103 | 52.812 / 57.325 | 0.080 / 0.163 |
| `hostfakesplit_md5` | страница | 1.105 / 7.875 | 150.742 / 508.203 | 347.800 / 456.396 | 58.500 / 206.081 |
| `hostfakesplit_md5` | CDN | 1.002 / 9.496 | 130.835 / 315.729 | 50.789 / 56.534 | 0.095 / 0.174 |
| `off-after` | страница | 0.644 / 2.654 | 190.774 / 253.553 | 96.281 / 126.317 | 85.118 / 114.530 |
| `off-after` | CDN | 0.868 / 2.774 | 191.733 / 213.534 | 55.882 / 109.147 | 0.105 / 0.171 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.071 | вне интервала отсутствия |
| страница | 4 | `curl_exit_28_tls` | 42.000 — 45.039 | вне интервала |
| CDN | 7 | `curl_exit_28_tls` | 91.000 — 94.039 | вне интервала |
| страница | 10 | `curl_exit_28_tls` | 126.000 — 129.038 | вне интервала |
| страница | 14 | `curl_exit_28_tls` | 182.000 — 185.038 | вне интервала |
| страница | 17 | `curl_exit_28_tls` | 224.000 — 227.051 | вне интервала |
| CDN | 18 | `curl_exit_28_tls` | 245.000 — 248.071 | вне интервала |

Все семь таймаутов лежат вне измеренного интервала отсутствия правила `+0.677…+8.686` с.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −9.07 | `active` | 44 / 3 980 | 44 |
| 2 (фон после, +4.46 с) | −4.61 | `active` | 44 / 3 980 | 44 |
| 3 (до серии) | −0.76 | `active` | 44 / 3 980 | 44 |
| 4 (после серии) | **+274.36** | **`active`** (`youtube_transport_ok`) | 1 036 / 103 522 | 1 036 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +992`, `rule_bytes +99 542`, `packet_ids +992` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +992`, последнее положительное `+273 931` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 11:48:17 — 11:53:17 UTC |
| 4-й снимок | `+1.13` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 44 сэмпла, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+715` мс; `observer_rc=0` |

Путь профиля **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Счётчики положительные,
фон нулевой, слушатель непрерывен, но наблюдатель зафиксировал отсутствие правила в первом же
чтении внутри серии — по контракту этого достаточно, чтобы не подтверждать путь для всей серии.

## F. Журнал, атрибуция и границы возврата (`RECOVERY_PHASES`)

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.4 с; строк — 80 |
| Строк службы между первым и последним чтениями | **68** (`service_rows=68`) |
| Записей применения Xray | **2** (`writes=2`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | правило исчезло | +714.9 | +676.9 | `singbox_generation` | `api` | **`attributed`** |
| 2 | правило вернулось | +8 743.9 | +8 685.9 | `zapret2_route` | `api` | **`attributed`** |

`LATE_LOG_LIVE=NOT_OBSERVED`: обе записи попали в интервал между соседними чтениями и однозначно
совпали с отпечатком новой конфигурации; запоздавших (`attributed_late_log`), а также
`unattributed`, `ambiguous`, `no_rule_changes`, `inconclusive`, `BLOCKED_READ` не было.

**`RECOVERY_PHASES=OBSERVED`** — одна измеренная пара (точные метки из `pairs`):

| Поле | Значение |
| --- | --- |
| Снятие `withdrawal_ms` | **+677** |
| Возврат `restoration_ms` | **+8 686** |
| Первое свежее `route_reconcile` | **+3 461** (следующее чтение `+4 391`) |
| Первое свежее `probe_inbound` / `nfqueue` | нет в интервале |
| Первое свежее `active` | **+9 360** |
| Задержка от снятия до первого этапа | **+2 784** мс |
| Штатные пробы целиком внутри пары | нет (`service_probes={}`) |
| Задержка возврата после последней пробы | нет данных (проба не попала в интервал) |

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** (границы покрывают серию, часы сходятся) |
| `series_ms` | **273 232** |
| `attributed_absence_ms` / доля | **8 009** / **2.93 %** |
| `attributed_intervals` | `+677 — +8 686` (одна пара) |
| `untimed_intervals` | нет |
| `unpaired_removals` | **0** |
| `absent_at_first_read` | **false** |

Сверка с журналом: оба изменения подтверждены записями применения, порядок «снятие
(`singbox_generation`) → перестройка маршрута → возврат (`zapret2_route`)» совпал с чтениями
наблюдателя; длительность отсутствия измерена точными границами, а не `logged_ms`.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.78 с, 44 сэмпла маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки — `active` (`youtube_transport_ok`); в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует; снятие и возврат правила — штатная смена поколения sing-box, а не отказ пробы |
| Что проверено | журнал службы (68 записей), очередь (300/300 `listener`), снимки (4-й `active`) |

Обе ветки (`SERVICE_PROBE_FALLBACK`, `FALLBACK_REQUESTS`) подтверждены контрактами фазы A и
сохранённым предыдущим окном; в этом окне служба отказа пробы не допустила.

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **observed** |
| `intersecting_requests` | **1** |
| `overlap_reason` | — |
| Измеренных пар | **1** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 | **1 / 1 / 0** (CDN №1, 7.003 — 7.335) |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 20 / 15 / 5 | 19 / 17 / 2 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+677`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` (`+8 686`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Ни одна попытка не пересекла границы снятия и возврата: страница №1 закончилась на `+635` мс, до
снятия; CDN №1 (`+7.003…+7.335`) целиком попала внутрь интервала отсутствия и **успешно**
получила `204` за 332 мс; страница №2 началась уже после возврата. Отсутствие пересечений при
`intersecting_requests=1` — согласованная комбинация: запрос внутри интервала есть, но границ он
не касается.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 15/20, 5 TLS-таймаутов) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 18/20, 2 TLS-таймаута) | — |

Общий результат пары — **`PARTIAL`**; официальные `delta_ms`, `control_drift_ms` и
`delta_by_control_ms` не рассчитывались, потому что обе активные серии неполные. Контрольные
половины полные и сопоставимые (дрейф `p50` 0.97 % / 7.38 %, состав ответов одинаковый), но путь
не подтверждён — для выводов о режиме по задержке этого окна недостаточно.
**`LATENCY=UNCOMPARABLE`**, `COMPARE_PROFILES=NOT_RUN`.

## J. `ARCHIVE_RECOVERY` — сводка

| Поле | Значение |
| --- | --- |
| `ARCHIVE_RECOVERY` | **OBSERVED** |
| Комплект | серия клиента + `route.jsonl` + `writes.jsonl`, одна загрузка, 82 строки службы / 4 применения |
| Пары | две: `within_series` (`+11 888…+13 207` → `+23 039`) и **`after_series`** (`+265 215…+267 149` → `+281 693`) |
| Записи снятий | `daemon_rebuild/api`, `attributed_late_log`, задержки 4 и 22 мс |
| Фазы | `route_reconcile` и `active` есть; `probe_inbound`/`nfqueue` в парах не наблюдались; успешных проб внутри пар нет |
| Вывод | ожидаемое поведение границ возврата воспроизведено на сохранённых данных без новых запросов |

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.13` с после конца серии — `active`
(`youtube_transport_ok`), состояние `pending route_reconcile` не возникало, пятого снимка не
требовалось. Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смена поколения sing-box
завершилась в начале серии, дальнейших перестроек не было.

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 12.52 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в первом чтении на `+0.715` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +992`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (44 сэмпла, первое отсутствие `+715` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (`+677` → `+8 686` мс; `route_reconcile +3 461`, `active +9 360`) |
| `SERIES_EXPOSURE` | **observed** (8 009 мс, 2.93 %, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=1`, CDN №1 внутри интервала — успех) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **CHANGED** (поколение sing-box `blue` → `green`, `dns_hosts`; `xgw.service`/`xgw-xray.service` без изменений) |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## M. Смена поколения sing-box и возврат настроек

| Событие | Время (MSK) | Относительно старта серии |
| --- | --- | --- |
| Запуск `xgw-singbox-green` (`ExecMainStartTimestampMonotonic`) | ≈ 14:48:10.5 | ≈ **−6.27** с |
| «новое поколение sing-box проверено: мостов в работе нет» | 14:48:11.150 | **−5.63** с |
| `xray_config_write source=singbox_generation method=api` | 14:48:17.461 | **+0.677** с |
| «поколение sing-box сменено: изменились `dns_hosts`» | 14:48:17.521 | **+0.737** с |
| `xray_config_write source=zapret2_route method=api` (возврат правила) | 14:48:25.470 | **+8.686** с |

Поля служб до/после окна: `xgw-singbox-blue.service` (InvocationID `21f1a8cc…`, active) →
`xgw-singbox-green.service` (InvocationID `28b5b7e4…`, active, `NRestarts=0`); `xgw.service` и
`xgw-xray.service` не менялись. Смена поколения штатная и подтверждена журналом.

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0,
`youtube_transport_probe` выключена. `nft -j list table inet xgw_guard` — только
`forward/output/pass/transit`; таблица ядра пуста; панель отвечает `200`; прямой контрольный
HTTPS — страница `200` (57 247 байт, 0.43 с), CDN `204` (0.30 с); служба `HEALTHY`,
`xgw 0.2.0`.

## Первое расхождение

1. **Первая живая измеренная пара с границами**: снятие `singbox_generation` на `+677` мс и
   возврат `zapret2_route` на `+8 686` мс; `RECOVERY_PHASES=OBSERVED`, подтверждённое отсутствие
   `8 009` мс (2.93 %), `SERIES_EXPOSURE` с точными границами.
2. **Источник снятия — смена поколения sing-box, а не `daemon_rebuild`**: журнал показывает
   `xray_config_write source=singbox_generation` и «поколение sing-box сменено: изменились
   dns_hosts»; служба `blue` заменена на `green`. Ранее наблюдавшееся звено `fallback` в этом окне
   не воспроизводилось.
3. **Клиентская попытка внутри подтверждённого отсутствия правила успешна**: CDN №1
   (`+7.003…+7.335`) получила `204` за 332 мс при отсутствии правила в чтениях — отсутствие
   правила само по себе не означает клиентского отказа.
4. **Обе активные серии неполные** (страница 15/20, CDN 18/20): 7 TLS-таймаутов, все вне
   интервала отсутствия; `LATENCY_TARGETS=PARTIAL` по обеим целям, `LATENCY=UNCOMPARABLE`.
5. **Пересчёт предыдущего окна** (`ARCHIVE_RECOVERY=OBSERVED`) воспроизвёл обе пары с границами
   чтений, включая `restoration_window=after_series` у второй, — ожидаемое поведение нового
   разбора границ подтверждено.

## Остаток

- Получить окно с полной серией по обеим целям при подтверждённом пути, чтобы `LATENCY_TARGETS`
  дал живые `delta_ms` и `delta_by_control_ms`, а `LATENCY` стал `OBSERVED`.
- Поймать `RECOVERY_PHASES` в паре с успешными штатными пробами внутри интервала (сейчас
  `service_probes={}`) и с чтениями `probe_inbound`/`nfqueue` между снятием и возвратом.
- Отдельно проверить, сохраняется ли успех клиентских запросов внутри интервала отсутствия
  правила на большей выборке (в этом окне — один запрос CDN).

## Итог

Окно выполнено: контракты прошли (175 passed; `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — все PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−9.10` с) показывало правило; допуск — 32.8 с. В окне прошла штатная смена поколения sing-box:
правило снято `singbox_generation` на `+677` мс, возвращено `zapret2_route` на `+8 686` мс —
**`RECOVERY_PHASES=OBSERVED`** с фазами `route_reconcile +3 461` и `active +9 360`;
подтверждённое отсутствие `8 009` мс (2.93 %), `unpaired_removals=0`. Счётчики серии: `+992`
пакета, `+99 542` байта при нулевом фоне; слушатель непрерывен (300/300). Путь не подтверждён
(`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`), потому что первое чтение внутри серии уже не видело
правила. Клиентские серии неполные (страница 15/20, CDN 18/20; 7 таймаутов вне интервала):
`LATENCY=UNCOMPARABLE`, `LATENCY_TARGETS=PARTIAL`. Одна попытка CDN внутри интервала отсутствия
успешна. **`ARCHIVE_RECOVERY=OBSERVED`**: пересчёт сохранённого предыдущего окна дал две пары с
границами чтений, вторая — `restoration_window=after_series`. Исходное состояние возвращено,
шлюз `HEALTHY`, поля служб изменены только штатной сменой поколения sing-box.
