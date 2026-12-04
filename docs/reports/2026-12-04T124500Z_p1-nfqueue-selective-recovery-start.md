# ThinkCentre · возврат правила Selective при снятии до начала серии

Окно по карточке старта серии: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`RECOVERY_START_REPLAY=PASS`** (три варианта: точное снятие до
старта — `before_series` с отрицательной меткой, поздняя запись — `straddles_series_start`, пара
до старта — вне сводки). В рабочем окне перестроек правила **не было вовсе**: `writes=0`,
`no_rule_changes`, наблюдатель всё время видел правило (**`PATH_HOSTFAKESPLIT_MD5=PASS`** впервые
за серию окон), поэтому `RECOVERY_START`/`RECOVERY_PHASES`/`RECOVERY_PROBES` = `NOT_OBSERVED`.
Пересчёт сохранённого предыдущего окна (`ARCHIVE_RECOVERY_START`) дал **`OBSERVED`**: найдена пара
со снятием `withdrawal_window=before_series`, возвратом `within_series` и прежней длительностью
отсутствия внутри серии 5 633 мс. Клиентские серии неполные (3 TLS-таймаута): `LATENCY_TARGETS`
`PARTIAL` по обеим целям, `LATENCY=UNCOMPARABLE`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-START-THINKCENTRE-2026-12-04`, `a6c958cbf0006f099f68163f863761a9ce98fac0` |
| Кандидат | `72c354d4286058452d9b23263cc4adfb4d6e063e` |
| Родитель | `a04423a77a395eb779e75da39809a879345707b0` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `c1697d22ee3d5fec75d82afb327cc5c833fd29e7f09fdb6a3e30377d01a4cc30` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T12:31Z — 12:43Z |
| Согласие на окно | **да** (команда «выполни тз» со ссылкой на карточку; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (180 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** (точные фазы в `paired`; `late_log` — `pairs=[]` + `pairs_with_bounds`) |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** (запоздавшее снятие + возврат после серии) |
| `RECOVERY_PROBES_REPLAY` | **PASS** (оба варианта удержанных/свежих проб) |
| `RECOVERY_START_REPLAY` | **PASS** (3/3 варианта `test_recovery_phases_keep_pairs_crossing_client_series_start`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_RECOVERY_START` | **OBSERVED** (`withdrawal_window=before_series`, `restoration_window=within_series`, отсутствие 5 633 мс) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (правило во всех чтениях, счётчики положительные, фон нулевой, слушатель непрерывен) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1120`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла; отсутствия правила нет) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=58`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии нет) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_START` | **NOT_OBSERVED** (пары, пересекающей старт серии, в этом окне нет) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273191`, подтверждённое отсутствие **0 мс**, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.17` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 18/20, CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-start-20261204` → `72c354d4` |
| Кандидат / родитель | `72c354d4` / `a04423a7` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 180 passed за 12.33 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_recovery_phases_keep_pairs_crossing_client_series_start[100-False-before_series]` | точное снятие до старта серии: пара уходит в `pairs_with_bounds`, метки `[-2000, -2000]`, `withdrawal_window=before_series`, восстановление `[5633, 5633]` `within_series`; отсутствие 5 633 мс | **PASS** |
| тот же тест `[100-True-straddles_series_start]` | поздняя запись снятия: интервал чтений `[-3000, 1000]` пересекает старт → `straddles_series_start`; внутрисерийное отсутствие 0 мс | **PASS** |
| тот же тест `[106-False-None]` | пара завершилась до старта серии — в сводке отсутствует, `attributed_absence_ms=0` | **PASS** |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (2 варианта) | свежие `service_probes`; `retained_probes` только при свежем снимке до снятия | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии в одной паре с границами | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | полный CLI: `stable`, `paired`, `open_start`, `late_log` | **PASS** |
| `test_request_overlap_counts_both_boundary_types_but_only_one_attempt` | одна попытка на двух границах считается один раз | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя и открытый остаток `unmeasured` | **PASS** |
| `test_route_observations_link_fresh_fallback_to_its_failed_service_probe` + `test_failure_closes_gate_before_fallback` (4 кейса) | связка `fallback` ↔ проба, порядок закрытия допуска | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) + `test_compare_window_uses_standard_files_and_reports_incomplete_input` | одиночный таймаут одной цели, несовпадения адреса/размеров/расписания | **PASS** |

## B. Пересчёт предыдущего окна (`ARCHIVE_RECOVERY_START`)

Сохранённый комплект окна предыдущего отчёта (`hostfakesplit_md5.json`, `route.jsonl`,
`writes.jsonl`) пересчитан помощником `docs.helpers.xray_config_writes` с
`--rule-observations --service-journal --boot-id --series`:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-recoveryprobes/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-recoveryprobes/window/detail/active` (приватный каталог наблюдений) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходном журнале (совпал во всех 82 записях; значение приватно) |
| `ARCHIVE_RECOVERY_START` | **OBSERVED** |
| Записей службы / применений | `service_rows=70`, `writes=2` |
| Снятие | `daemon_rebuild/api`, запись `−2 152` мс (до старта серии) |
| Возврат | `zapret2_route/api`, запись `+5 633` мс |
| Длительность отсутствия внутри серии | **5 633 мс** (совпала с прежним отчётом) |

| Поле пары | Значение |
| --- | --- |
| `withdrawal_bounds_ms` | **`[-2 152, -2 152]`** (отрицательная метка — до старта серии) |
| `withdrawal_window` | **`before_series`** |
| `restoration_bounds_ms` | **`[5 633, 5 633]`** |
| `restoration_window` | **`within_series`** |
| `phases` | `route_reconcile −1 043` (свежее чтение ещё до старта), `active +6 271` |
| `service_probes` | `{}` — новых проб внутри пары нет |
| `retained_probes` | страница `−14 394…−13 785` (609 мс), CDN `−13 785…−13 577` (208 мс) |

Отрицательные метки показывают время до начала серии; длительность и список пересечений считаются
в исходных границах клиентской серии, поэтому отсутствие внутри неё — 5 633 мс, а не 5 633 + 2 152.
Пересчёт выполнен по сохранённым данным, без новых запросов.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 8.7 с → `preparing/probe_inbound` 19.7 с → `preparing/nfqueue` 38.8 с → `active` (`youtube_transport_ok`) на **47.3 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 651 мс; CDN — `204`, 281 мс |
| **Первое чтение наблюдателя** | **`−9 591.4` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 370.150 / 237.430 | 448.759 / 333.776 | 133.73 | 1 |
| `hostfakesplit_md5` | 20 + 20 | **18 / 19** | 3 (`curl_exit_28_tls`) | 506.697 / 170.229 | 945.683 / 244.876 | 273.62 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 336.118 / 215.595 | 675.002 / 237.747 | 133.48 | 1 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 030 446 байт
(18 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 −34.032` / `p95 +226.243` мс,
CDN `p50 −21.835` / `p95 −96.029` мс; относительный дрейф `p50` — 9.19 % / 9.20 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.747 / 3.507 | 173.302 / 227.204 | 97.436 / 181.616 | 75.980 / 108.196 |
| `off-before` | CDN | 1.670 / 3.295 | 181.912 / 274.783 | 51.828 / 60.079 | 0.094 / 2.359 |
| `hostfakesplit_md5` | страница | 0.718 / 5.687 | 158.969 / 479.363 | 242.278 / 461.142 | 52.930 / 474.071 |
| `hostfakesplit_md5` | CDN | 1.185 / 3.604 | 122.207 / 197.290 | 46.390 / 51.934 | 0.090 / 0.461 |
| `off-after` | страница | 0.839 / 1.688 | 167.976 / 485.488 | 94.686 / 185.375 | 75.276 / 78.329 |
| `off-after` | CDN | 0.508 / 4.713 | 163.935 / 184.373 | 50.359 / 52.940 | 0.079 / 0.114 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 5 | `curl_exit_28_tls` | 56.001 — 59.046 | перестроек правила в серии нет |
| CDN | 17 | `curl_exit_28_tls` | 231.000 — 234.040 | перестроек правила в серии нет |
| страница | 19 | `curl_exit_28_tls` | 252.003 — 255.022 | перестроек правила в серии нет |

Все таймауты — при неизменном правиле (`writes=0`), то есть не связаны с перестройкой маршрута.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −9.50 | `active` | 60 / 5 393 | 60 |
| 2 (фон после, +5.23 с) | −4.28 | `active` | 60 / 5 393 | 60 |
| 3 (до серии) | −0.60 | `active` | 60 / 5 393 | 60 |
| 4 (после серии) | **+274.36** | **`active`** (`youtube_transport_ok`) | 1 180 / 109 611 | 1 180 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1120`, `rule_bytes +104 218`, `packet_ids +1120` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1120`, последнее положительное `+273 714` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 12:35:50 — 12:40:50 UTC |
| 4-й снимок | `+1.17` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 42 сэмпла, **`ROUTE_PRESENT_AT_SAMPLES`**, отсутствия правила нет |

**`PATH_HOSTFAKESPLIT_MD5=PASS`**: положительные дельты правила и ID ядра в серии, нулевой фон,
неизменный владелец очереди, непрерывность и `active` в четвёртом снимке. Это первое окно за серию
прогонов, где путь подтверждён полностью.

## F. Журнал, атрибуция и отсутствие изменений

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.7 с; строк — 58 |
| Строк службы между первым и последним чтениями | **58** (`service_rows=58`) |
| Записей применения Xray | **0** (`writes=0`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

`WRITE_ATTRIBUTION=no_rule_changes`: при 58 подтверждённых строках службы записей применения в
интервале не было; `attributed`, `attributed_late_log`, `unattributed`, `ambiguous`, `inconclusive`
и `BLOCKED_READ` не возникали. `LATE_LOG_LIVE=NOT_OBSERVED`.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 191** |
| `attributed_absence_ms` / доля | **0** / 0 % |
| `attributed_intervals` / `untimed_intervals` | нет / нет |
| `unpaired_removals` | **0** |
| `absent_at_first_read` | **false** |

Перестроек `daemon_rebuild/api`, `singbox_generation/api` или `zapret2_route/api` в серии не было.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.62 с, 42 сэмпла маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active` (`youtube_transport_ok`); в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует, снятия правила не было |
| Что проверено | журнал службы (58 записей), очередь (300/300 `listener`), снимки (4-й `active`) |

## H. `RECOVERY_PHASES`, `RECOVERY_PROBES`, `RECOVERY_START` (живое окно)

| Поле | Значение |
| --- | --- |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (пар нет: изменений правила в серии нет) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** (нет измеренной пары) |
| `RECOVERY_START` | **NOT_OBSERVED** (нет пары, пересекающей старт серии) |
| `SERIES_EXPOSURE` | **observed**, отсутствие **0 мс**, `unpaired_removals=0` |

Новая ветка «снятие до старта серии» подтверждена контрактами (`RECOVERY_START_REPLAY=PASS`) и
пересчётом сохранённого предыдущего окна (`ARCHIVE_RECOVERY_START=OBSERVED`, раздел B); в этом
живом окне подходящей перестройки естественным образом не произошло.

## I. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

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
| `outside` | 20 / 18 / 2 | 20 / 19 / 1 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |

## J. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 18/20, 2 TLS-таймаута) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20, 1 TLS-таймаут) | — |

Общий результат пары — **`PARTIAL`**; официальные `delta_ms`, `control_drift_ms` и
`delta_by_control_ms` не рассчитывались, потому что обе активные серии неполные. Контрольные
половины полные и сопоставимые (дрейф `p50` 9.19 % / 9.20 %), путь подтверждён
(`PATH_HOSTFAKESPLIT_MD5=PASS`), но для вывода о клиентской задержке нужны полные активные серии.
**`LATENCY=UNCOMPARABLE`**, `COMPARE_PROFILES=NOT_RUN`.

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.17` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box не было —
`HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`: те же
InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 10.93 с |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1120`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (42 сэмпла) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=58`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `RECOVERY_START` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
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

1. **Окно без единой перестройки правила**: `WRITE_ATTRIBUTION=no_rule_changes` (`writes=0` при 58
   строках службы), `ROUTE_PRESENT_AT_SAMPLES`, `SERIES_EXPOSURE=observed` с 0 мс отсутствия.
   Поэтому `RECOVERY_PHASES`, `RECOVERY_PROBES` и `RECOVERY_START` = `NOT_OBSERVED`.
2. **Впервые за серию окон `PATH_HOSTFAKESPLIT_MD5=PASS`**: правило во всех чтениях, `+1120`
   пакетов и `+104 218` байт при нулевом фоне, слушатель непрерывен, 4-й снимок `active`.
3. **Новая ветка «снятие до старта серии» подтверждена пересчётом прошлого окна**
   (`ARCHIVE_RECOVERY_START=OBSERVED`): `withdrawal_window=before_series`, метки
   `[-2 152, -2 152]`, `restoration_window=within_series`, отсутствие внутри серии 5 633 мс,
   `route_reconcile −1 043` (ещё до старта), `active +6 271`, `retained_probes` — страница
   (609 мс) и CDN (208 мс), новых проб внутри пары нет.
4. **Обе активные серии неполные** (страница 18/20, CDN 19/20; 3 TLS-таймаута при неизменном
   правиле): `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE` — живых дельт в окне нет.
5. **Контракты новой ветки прошли все три**: `before_series`, `straddles_series_start` и случай
   «пара до старта» (`RECOVERY_START_REPLAY=PASS`).

## Остаток

- Получить окно одновременно с перестройкой, пересекающей старт серии, и полными сериями, чтобы
  увидеть `RECOVERY_START=OBSERVED` живыми метками вместе с дельтами задержки.
- Дождаться окна без таймаутов клиента (сейчас 3/40 при неизменном правиле) для живых
  `delta_ms`/`delta_by_control_ms` и `LATENCY=OBSERVED` при уже подтверждённом пути.
- Проверить `straddles_series_start` на живом окне (вариант с поздней записью пока только в тесте).

## Итог

Окно выполнено: контракты прошли (180 passed; `RECOVERY_START_REPLAY` 3/3, `RECOVERY_PROBES_REPLAY`,
`RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`,
`FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS).
Наблюдатель стартовал до фоновых снимков, первое чтение (`−9.59` с) показывало правило; допуск —
47.3 с. Перестроек правила в окне не было (`no_rule_changes`, `writes=0`), наблюдатель всё время
видел правило: **`PATH_HOSTFAKESPLIT_MD5=PASS`** (`+1120` пакетов, `+104 218` байт, фон 0,
слушатель непрерывен). Поэтому `RECOVERY_PHASES`/`RECOVERY_PROBES`/`RECOVERY_START` =
`NOT_OBSERVED`, `SERIES_EXPOSURE=observed` с 0 мс отсутствия. Клиентские серии неполные (3/40
таймаутов при неизменном правиле): `LATENCY_TARGETS=PARTIAL` по обеим целям,
`LATENCY=UNCOMPARABLE`. **`ARCHIVE_RECOVERY_START=OBSERVED`**: пересчёт прошлого окна дал пару
`withdrawal_window=before_series` (`[-2 152, -2 152]`), возврат `within_series` (`[5 633, 5 633]`),
отсутствие внутри серии 5 633 мс, фазы `route_reconcile −1 043` / `active +6 271`, удержанные
пробы страницы и CDN. Исходное состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
