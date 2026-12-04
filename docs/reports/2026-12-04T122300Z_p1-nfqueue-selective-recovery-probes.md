# ThinkCentre · штатные пробы при возврате правила Selective

Окно по карточке проб при возврате: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`RECOVERY_PROBES_REPLAY=PASS`** (в обоих вариантах: свежий снимок
до снятия сохраняет неизменившуюся пробу, устаревший — нет). В рабочем окне перестройка попала
**до старта серии**: снятие `daemon_rebuild/api` зафиксировано на `−2.15` с, возврат
`zapret2_route/api` — на `+5.63` с, поэтому измеренной пары внутри серии нет
(`RECOVERY_PHASES=NOT_OBSERVED`, `RECOVERY_PROBES=NOT_OBSERVED`), зато `SERIES_EXPOSURE` даёт
открытый слева интервал подтверждённого отсутствия **5 633 мс** (2.06 %). Клиентская попытка
страницы, целиком попавшая в этот интервал, завершилась успешно. Четыре TLS-таймаута страницы —
вне интервала. Активная серия неполная (страница 16/20), CDN — полная и сопоставимая:
`LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`. Пересчёт прошлого окна
(`ARCHIVE_RECOVERY_PROBES`) дал **`OBSERVED`**: пара найдена, `service_probes={}`, а обе штатные
пробы сохранены как `retained_probes`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-PROBES-THINKCENTRE-2026-12-04`, `9fc9ae310d37fa3aefda19acd940b299850673fc` |
| Кандидат | `a04423a77a395eb779e75da39809a879345707b0` |
| Родитель | `d397f43a7edb678c9363ab3d44debccb59c750e2` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `12152c95e6e92fc514d47e204f3721e727b5db15641616f0976598affebd27b5` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T12:09Z — 12:20Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (177 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** (точные фазы в `paired`; `late_log` — `pairs=[]` + `pairs_with_bounds`) |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** (`test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration`) |
| `RECOVERY_PROBES_REPLAY` | **PASS** (оба варианта `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_RECOVERY_PROBES` | **OBSERVED** (пара найдена; `service_probes={}`, `retained_probes` — страница и CDN) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`; правило отсутствовало в первом сэмпле серии) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1017`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (43 сэмпла; первое отсутствие `−9` мс, т.е. на старте серии) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2; `service_rows=70`, `writes=2`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** (обе записи совпали точно) |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (снятие на `−2.15` с, до старта серии; измеренной пары нет) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** (нет измеренной пары; свежих/удержанных проб в паре нет) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273186`, подтверждённое отсутствие **5 633 мс** (2.06 %), открытый слева интервал, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=1` (страница №1 внутри интервала, успех) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.11` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 16/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN `COMPARABLE_CLIENT_TIMES` |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-probes-20261204` → `a04423a7` |
| Кандидат / родитель | `a04423a7` / `d397f43a` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 177 passed за 11.95 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (`before_fresh=True`) | новая проба страницы внутри пары → `service_probes`; неизменившийся результат CDN из свежего снимка до снятия → `retained_probes` | **PASS** |
| тот же тест (`before_fresh=False`) | устаревший снимок до снятия не даёт `retained_probes` | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии в одной паре с границами, свежие фазы, старая проба отброшена | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | `stable`/`paired`/`open_start`/`late_log` — полный CLI, пересечения и границы, `pairs_with_bounds` | **PASS** |
| `test_request_overlap_counts_both_boundary_types_but_only_one_attempt` | одна попытка на двух границах считается один раз | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие следующего чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя, открытый остаток `unmeasured`, отказ чтения | **PASS** |
| `test_route_observations_link_fresh_fallback_to_its_failed_service_probe` + `test_failure_closes_gate_before_fallback` (4 кейса) | связка `fallback` ↔ проба и порядок закрытия допуска | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) + `test_compare_window_uses_standard_files_and_reports_incomplete_input` | одиночный таймаут одной цели, несовпадения адреса/размеров/расписания | **PASS** |

## B. Пересчёт предыдущего окна (`ARCHIVE_RECOVERY_PROBES`)

Сохранённый комплект окна предыдущего отчёта (`hostfakesplit_md5.json`, `route.jsonl`,
`writes.jsonl`) пересчитан помощником `docs.helpers.xray_config_writes` с
`--rule-observations --service-journal --boot-id --series`:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-recoverybounds/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-recoverybounds/window/detail/active` (приватный каталог наблюдений) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходном журнале (совпал во всех 80 записях; значение приватно) |
| `ARCHIVE_RECOVERY_PROBES` | **OBSERVED** |
| Записей службы / применений | `service_rows=68`, `writes=2` |
| Пара | `+677` (`singbox_generation/api`) → `+8 686` (`zapret2_route/api`); фазы `route_reconcile +3 461`, `active +9 360` |

| Цель | `service_probes` (новые внутри пары) | `retained_probes` (одинаковые метки до снятия и после возврата) |
| --- | --- | --- |
| страница | нет | **есть**: `start_ms −16 180` — `end_ms −15 586` (594 мс) |
| CDN | нет | **есть**: `start_ms −15 586` — `end_ms −15 369` (217 мс) |

Обе пробы завершились ещё до старта серии (отрицательные метки), их метки совпали в свежем
снимке `active` до снятия и в свежем снимке после возврата — поэтому они сохранены как
`retained_probes`. Новых проб, целиком завершившихся внутри пары, в сохранённом окне не было
(`service_probes={}`). Пересчёт выполнен по сохранённым данным, без новых запросов.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 10.0 с → `preparing/probe_inbound` 17.8 с → `preparing/nfqueue` 38.2 с → `active` (`youtube_transport_ok`) на **46.8 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 609 мс; CDN — `204`, 208 мс |
| **Первое чтение наблюдателя** | **`−8 272.4` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

Допуск был длинным (46.8 с): во время него прошла перестройка `daemon_rebuild`, снявшая правило
на `−2.15` с относительно старта серии; к началу серии правило ещё отсутствовало.

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 368.510 / 251.088 | 481.707 / 468.512 | 133.86 | 2 |
| `hostfakesplit_md5` | 20 + 20 | **16 / 20** | 4 (`curl_exit_28_tls`) | 403.058 / 164.941 | 712.491 / 226.588 | 273.53 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 364.055 / 233.690 | 596.222 / 344.541 | 133.64 | 6 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 915 952 байта
(16 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 −4.455` / `p95 +114.515` мс,
CDN `p50 −17.398` / `p95 −123.971` мс; относительный дрейф `p50` — страница 1.21 %, CDN 6.93 %
(порог 35 %) — половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.125 / 3.961 | 183.189 / 287.616 | 93.199 / 99.452 | 77.245 / 132.530 |
| `off-before` | CDN | 0.764 / 7.155 | 197.423 / 417.915 | 51.340 / 53.702 | 0.138 / 0.172 |
| `hostfakesplit_md5` | страница | 0.873 / 2.709 | 123.989 / 229.854 | 133.741 / 387.496 | 55.751 / 187.703 |
| `hostfakesplit_md5` | CDN | 0.774 / 2.804 | 116.403 / 169.129 | 47.808 / 54.918 | 0.090 / 0.196 |
| `off-after` | страница | 0.980 / 4.239 | 185.510 / 383.122 | 90.831 / 115.323 | 76.056 / 134.685 |
| `off-after` | CDN | 1.064 / 2.607 | 181.361 / 291.572 | 50.925 / 54.686 | 0.104 / 0.495 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.052 | вне интервала отсутствия |
| страница | 8 | `curl_exit_28_tls` | 98.000 — 101.038 | вне интервала |
| страница | 14 | `curl_exit_28_tls` | 182.000 — 185.050 | вне интервала |
| страница | 18 | `curl_exit_28_tls` | 238.000 — 241.032 | вне интервала |

Все четыре таймаута лежат вне интервала отсутствия правила `0 — 5.633` с.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.55 | `active` | 40 / 3 759 | 40 |
| 2 (фон после, +4.68 с) | −3.87 | `active` | 40 / 3 759 | 40 |
| 3 (до серии) | −0.42 | **`pending`** (`route_reconcile`) | 40 / 3 759 | 40 |
| 4 (после серии) | **+274.30** | **`active`** (`youtube_transport_ok`) | 1 057 / 100 977 | 1 057 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`SNAPSHOT_UNCONFIRMED`** (третий снимок — `pending route_reconcile`, не `active`) |
| Дельты (по снимкам) | фон `0/0`; серия `+1017` пакетов, `+97 218` байт; ID ядра `+1017` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1017`, последнее положительное `+273 749` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 12:12:58 — 12:17:58 UTC |
| 4-й снимок | `+1.11` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 43 сэмпла, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `−9` мс (сразу на старте серии) |

Путь профиля **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Причины: наблюдатель не
видел правила в первом сэмпле серии и снимок «до серии» застал `pending route_reconcile`. Счётчики
при этом положительные, фон нулевой, слушатель непрерывен.

## F. Журнал, атрибуция и длительность отсутствия

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.0 с; строк — 82 |
| Строк службы между первым и последним чтениями | **70** (`service_rows=70`) |
| Записей применения Xray | **2** (`writes=2`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно старта серии (запись) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | правило исчезло | +6 200 | +6 120 | **−2 152.4** (до серии) | `daemon_rebuild` | `api` | **`attributed`** |
| 2 | правило вернулось | +13 921 | +13 905 | **+5 632.6** | `zapret2_route` | `api` | **`attributed`** |

`LATE_LOG_LIVE=NOT_OBSERVED`: обе записи однозначно совпали с отпечатком новой конфигурации;
запоздавших, несопоставленных и неоднозначных записей не было.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 186** |
| `attributed_absence_ms` / доля | **5 633** / **2.06 %** |
| `attributed_intervals` | `0 — +5 633` (открыт слева: снятие раньше старта серии) |
| `untimed_intervals` | нет |
| `unpaired_removals` | **0** |
| `absent_at_first_read` | **false** (первое чтение наблюдателя — за 8.27 с до старта, правило было) |
| Границы | возврат `+5 633` (запись); снятие — до старта серии, поэтому в границы серии не попало |

`RECOVERY_PHASES=NOT_OBSERVED` и `RECOVERY_PROBES=NOT_OBSERVED`: измеренной пары внутри серии
нет — снятие произошло до её старта, а проверка пары требует обе границы внутри клиентской серии.
Отдельно: в интервале отсутствия нет ни одной штатной пробы (пробы завершились до снятия), поэтому
и `service_probes`, и `retained_probes` для живой серии не формируются; для пересчёта это
показано в разделе B.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.53 с, 43 сэмпла маршрута, 4 снимка) штатный отказ пробы не зафиксирован: снимки 1–2 и 4 — `active`, третий — `pending route_reconcile` при перестройке; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует; снятие и возврат — штатная перестройка `daemon_rebuild` |
| Что проверено | журнал службы (70 записей), очередь (300/300 `listener`), снимки (4-й `active`) |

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
| `inside` | **1 / 1 / 0** (страница №1, 0 — 371 мс) | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 19 / 15 / 4 | 20 / 20 / 0 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (до старта серии) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (граница вне серии) |
| `restoration` (`+5 633`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Страница №1 (`0 — 371` мс) целиком попала в интервал подтверждённого отсутствия правила и
**успешно** получила `200` с 57 247 байтами; CDN №1 начался на `+7.0` с, уже после возврата.
Ни одна попытка не пересекла границы, поэтому `crossing_requests=0` при `intersecting_requests=1`.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 16/20, 4 TLS-таймаута) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры ответов совпали | `p50 −71.215` / `p95 −117.953` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 −17.398` / `p95 −123.971`;
`delta_by_control_ms` — к `off_before`: `p50 −86.147` / `p95 −241.924`, к `off_after`:
`p50 −68.749` / `p95 −117.953` мс. Отрицательные дельты — CDN в активной серии отвечал быстрее
контроля. Общий результат пары — **`PARTIAL`**; **`LATENCY=UNCOMPARABLE`**: страница неполная.
Контрольные половины полные и сопоставимые, но путь не подтверждён, поэтому вывод о режиме по
задержке этого окна не делается. `COMPARE_PROFILES=NOT_RUN`.

## J. `ARCHIVE_RECOVERY_PROBES` — сводка

| Поле | Значение |
| --- | --- |
| `ARCHIVE_RECOVERY_PROBES` | **OBSERVED** |
| Комплект | серия клиента + `route.jsonl` + `writes.jsonl`, одна загрузка, 68 строк службы / 2 применения |
| Пара | `+677` (`singbox_generation`) → `+8 686` (`zapret2_route`), фазы `route_reconcile +3 461`, `active +9 360` |
| `service_probes` | `{}` — новых проб внутри пары нет |
| `retained_probes` | страница `−16 180…−15 586` (594 мс), CDN `−15 586…−15 369` (217 мс) |
| Вывод | опубликованные успешные пробы до снятия и после возврата совпали по меткам и сохранены как удержанные; ожидаемое поведение нового разбора подтверждено на сохранённых данных |

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.11` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` после серии не возникал, пятого снимка не
требовалось. Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смена поколения sing-box в
этом окне не происходила — `HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`,
`xgw-singbox-green.service`: те же InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 12.26 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`; правило отсутствовало в первом сэмпле серии) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1017`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (43 сэмпла, первое отсутствие `−9` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (2/2) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (снятие до старта серии) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (5 633 мс, 2.06 %, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=1`, страница №1 внутри интервала — успех) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL`, CDN `COMPARABLE_CLIENT_TIMES` |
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

1. **Перестройка попала до старта серии**: снятие `daemon_rebuild/api` на `−2.15` с и возврат
   `zapret2_route/api` на `+5.63` с. Измеренной пары внутри серии нет — `RECOVERY_PHASES` и
   `RECOVERY_PROBES` = `NOT_OBSERVED`, при этом `SERIES_EXPOSURE` даёт открытый слева интервал
   5 633 мс (2.06 %).
2. **Клиентская попытка внутри подтверждённого отсутствия успешна**: страница №1
   (`0 — 371` мс) получила `200` при отсутствии правила в первом сэмпле; страница №2, начавшаяся
   уже после возврата, упала по TLS. Отсутствие правила само по себе не означает отказа клиента.
3. **Снимок «до серии» застал `pending route_reconcile`** → `PROFILE_PATH=SNAPSHOT_UNCONFIRMED`,
   путь профиля не подтверждён (`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`).
4. **CDN полная серия 20/20, страница 16/20**: 4 TLS-таймаута вне интервала отсутствия;
   `LATENCY_TARGETS=PARTIAL`, по CDN — `COMPARABLE_CLIENT_TIMES` (`p50 −71.2` / `p95 −118.0` мс),
   общий `LATENCY=UNCOMPARABLE`.
5. **Пересчёт прошлого окна** (`ARCHIVE_RECOVERY_PROBES=OBSERVED`) подтвердил новую ветку:
   `service_probes={}`, а обе опубликованные пробы сохранены как `retained_probes` (страница
   594 мс, CDN 217 мс) — это ответ на вопрос карточки «совпадают ли опубликованные результаты
   до снятия и после возврата».

## Остаток

- Получить измеренную пару внутри серии, где проба страницы завершается уже после снятия и до
  возврата, чтобы увидеть живой `service_probes`, а не только пересчёт.
- Собрать окно без таймаутов страницы (сейчас 4/20), чтобы `LATENCY_TARGETS` дал живые дельты по
  обеим целям и `LATENCY=OBSERVED`.
- Проверить `RECOVERY_PROBES` на паре с удержанной пробой CDN: нужен свежий снимок `active` до
  снятия (в этом окне снимок «до серии» был `pending route_reconcile`).

## Итог

Окно выполнено: контракты прошли (177 passed; `RECOVERY_PROBES_REPLAY` в обоих вариантах,
`RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`,
`FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS).
Наблюдатель стартовал до фоновых снимков, первое чтение (`−8.27` с) показывало правило; допуск —
46.8 с. Перестройка `daemon_rebuild` сняла правило на `−2.15` с (до старта серии) и вернула его на
`+5.63` с: измеренной пары нет (`RECOVERY_PHASES=NOT_OBSERVED`, `RECOVERY_PROBES=NOT_OBSERVED`),
но `SERIES_EXPOSURE=observed` — 5 633 мс подтверждённого отсутствия (2.06 %). Счётчики серии:
`+1017` пакетов, `+97 218` байт при нулевом фоне; слушатель непрерывен (300/300). Путь не
подтверждён (`SNAPSHOT_UNCONFIRMED`). Клиентские серии: страница 16/20, CDN 20/20 —
`LATENCY_TARGETS=PARTIAL`, по CDN `p50 −71.2` / `p95 −118.0` мс, `LATENCY=UNCOMPARABLE`.
Одна попытка страницы внутри интервала отсутствия успешна. **`ARCHIVE_RECOVERY_PROBES=OBSERVED`**:
пара прошлого окна найдена, `service_probes={}`, `retained_probes` — страница и CDN. Исходное
состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
