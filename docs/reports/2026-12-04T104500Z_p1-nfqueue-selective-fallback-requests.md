# ThinkCentre · клиентские попытки при штатном fallback Selective

Окно по карточке корреляции попыток: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре независимых снимка и пятый после естественной реконсиляции,
полная выборка журнала `xgw.service` и разбор попыток относительно меток снятия и потери
слушателя. Все контракты фазы A прошли (**`FALLBACK_REQUESTS_REPLAY=PASS`** и остальные replay).
В рабочем окне штатного отказа пробы **не было**: служба сохраняла `active`, слушатель NFQUEUE
непрерывен (300/300 чтений), поэтому `SERVICE_PROBE_FALLBACK=NOT_OBSERVED` и
`FALLBACK_REQUESTS=NOT_OBSERVED`. Зато окно дало две другие ветки: **`LATE_LOG_LIVE=OBSERVED`**
(две записи `daemon_rebuild/api` с задержкой 4 и 22 мс) и **естественную реконсиляцию** —
четвёртый снимок `pending route_reconcile`, пятый `active` через 9.47 с. Активная серия неполная
(страница 19/20), поэтому `LATENCY=UNCOMPARABLE`, `LATENCY_TARGETS` — `PARTIAL` (CDN сопоставим,
страница нет), `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Пересчёт сохранённого предыдущего окна
(`ARCHIVE_FALLBACK`) дал **`OBSERVED`**: зафиксировано живое звено проба → снятие → потеря
слушателя → `fallback` и все четыре списка попыток. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-FALLBACK-REQUESTS-THINKCENTRE-2026-12-04`, `a0be7856995928c6a0e46853ef6459628853f7d5` |
| Кандидат | `d0a339d1d78181d1367695628818c3f3a3c3d851` |
| Родитель | `760cf4c5041b63499abee0a7de976228a56c8462` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `f2c87d22fc223e015ee674ad98d9da793b33fa6c5ab61151630d692982448a66` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T10:29Z — 10:40Z |
| Согласие на окно | **да** (команда «выполни» со ссылкой на карточку; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (174 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI: `stable`, `paired`, `open_start`, `late_log`) |
| `BOUNDARY_REPLAY` | **PASS** (одна попытка считается и на снятии, и на возврате; сквозной CDN-таймаут на границе возврата) |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` связывается с отказом пробы; 4/4 `test_failure_closes_gate_before_fallback`) |
| `LATE_LOG_REPLAY` | **PASS** (4/4: `outside_delay`, `competing_write`, `changed_again`, `last_read`) |
| `RECOVERY_PHASES_REPLAY` | **PASS** (свежие `route_reconcile`/`probe_inbound`/`active`, устаревшие данные отброшены; `late_log` — пустые пары) |
| `LATENCY_TARGETS_REPLAY` | **PASS** (`test_split_control_compares_complete_targets_independently`, `test_compare_window_uses_standard_files_and_reports_incomplete_input`) |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения: `no_listener` и `denied`) |
| `ARCHIVE_FALLBACK` | **OBSERVED** (полный комплект прошлого окна, привязка подтверждена) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+13.2` с; счётчики положительные, слушатель непрерывен) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1092`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов; первое отсутствие `+13 207` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** (штатный отказ пробы в полной серии не зафиксирован) |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** (потери слушателя и снятия правила в серии нет) |
| `WRITE_ATTRIBUTION` | **attributed** (4/4; `service_rows=82`, `writes=4`) |
| `LATE_LOG_LIVE` | **OBSERVED** (2 события `daemon_rebuild/api`, задержки записи 4 и 22 мс) |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (полных измеренных пар внутри серии нет) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273283`, подтверждённого отсутствия **0 мс**, `unpaired_removals=0`, два `untimed_intervals` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; 4 попытки в возможных интервалах отнесены к `unmeasured`) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **RESTORED_ACTIVE** (4-й снимок `pending route_reconcile`, 5-й `active` через 9.47 с) |
| `LATENCY` | **UNCOMPARABLE** (страница 19/20; сравнение `PARTIAL`) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN **`COMPARABLE_CLIENT_TIMES`** |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-fallback-requests-20261204` → `d0a339d1` |
| Кандидат / родитель | `d0a339d1` / `760cf4c5` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 174 passed за 13.27 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (`no_listener`) | подтверждённая потеря слушателя: интервал пробы, пересечение снятия, попытки после первого отсутствующего чтения; открытый остаток — `unmeasured` | **PASS** |
| тот же тест (`denied`) | при отказе чтения временная привязка потери неподтверждена (`listener_loss_unconfirmed`) | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | `stable` — 0 записей и `no_attributed_intervals`; `paired` — 5 000 мс отсутствия, 2 пересечения; `open_start` — `crossing_requests=1`, `intersecting_requests=0`; `late_log` — 36 мс, пустые точные границы, попытки в `unmeasured` | **PASS** |
| `test_request_overlap_counts_both_boundary_types_but_only_one_attempt` | одна попытка, пересёкшая обе границы, считается один раз | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | запись за пределом 100 мс, конкурирующая запись, иной следующий отпечаток, отсутствие следующего чтения | **PASS** |
| `test_route_observations_link_fresh_fallback_to_its_failed_service_probe` | свежий `fallback` связывается со штатной пробой | **PASS** |
| `test_failure_closes_gate_before_fallback` (4 кейса) | порядок «закрыть допуск → снять маршрут → остановить процесс» (`probe`, `worker`, `budget`, `apply`) | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) | одиночный таймаут одной цели: вторая даёт полные дельты, общий результат `PARTIAL`; несовпадение адреса/размеров и расписания | **PASS** |
| `test_compare_window_uses_standard_files_and_reports_incomplete_input` | `compare-window` на трёх стандартных файлах и неполном входе | **PASS** |

Особо проверены ветки разбора: `RECOVERY_PHASES_REPLAY=PASS` — в `paired` учитываются только свежие
`route_reconcile`, `probe_inbound`, `active`, старая запись CDN и устаревший снимок подготовки не
попадают в сводку; в `late_log` список точных пар пуст. `BOUNDARY_REPLAY=PASS` — контракт границ
и сквозной сценарий CDN на границе возврата. `FALLBACK_REQUESTS_REPLAY=PASS` — оба варианта
чтения журнала очереди.

## B. Пересчёт предыдущего окна (`ARCHIVE_FALLBACK`)

Сохранённый комплект окна предыдущего отчёта (`hostfakesplit_md5.json`, `route.jsonl`,
`queue.jsonl`, `writes.jsonl`) пересчитан помощником `docs.helpers.xray_config_writes` с
`--rule-observations --service-journal --boot-id --series --queue-journal`:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-latencytargets/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-latencytargets/window/detail/active` (приватный каталог наблюдений) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходном журнале (совпал во всех 54 записях; значение приватно) |
| Комплект | полный: серия клиента, наблюдения маршрута, чтения очереди, записи службы — одна загрузка, без разрывов |
| `ARCHIVE_FALLBACK` | **OBSERVED** |
| Причина отказа пробы | `youtube_page_probe_failed`, фаза `tls`, вид `timeout` |
| Проба | `+170 649` — `+180 834` мс (10 185 мс) |
| Снятие правила | `zapret2_route/api`, запись `+183 107.5`, наблюдение `+183 126.5` мс |
| Потеря слушателя | последнее положительное `+182 552`, первое отсутствующее `+183 556` мс |
| Первый свежий `fallback` | `+184 756` мс |
| Попытки | страница 20 / CDN 20; страница 19 успехов + 1 TLS-таймаут, CDN 18 успехов + 2 TLS-таймаута |

| Список `fallback_requests` | Попытки |
| --- | --- |
| `probe_overlap` | CDN №13 (`175 000 — 175 212`, успех) |
| `listener_loss_overlap` | страница №14 (`182 001 — 185 057`, TLS-таймаут) |
| `withdrawal_crossings` | страница №14 (та же) |
| `after_first_absent_read` | CDN №14…№20 (7) и страница №15…№20 (6), все успешны |

Пересчёт не запускал клиентских запросов; проверено число попыток по исходным окнам каждой цели
(20 + 20). `SERIES_EXPOSURE` прошлого окна: `attributed_absence_ms=0`, `unpaired_removals=1`,
открытый остаток от `+183 107` до конца серии. `recovery_phases` прошлого окна — пустые пары
(снятие без возврата). Тем самым ожидаемое поведение нового разбора по попыткам подтверждено на
сохранённых данных: метка снятия, границы потери слушателя и открытый остаток сопоставляются с
каждой попыткой.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` на 6.6 с → `preparing/probe_inbound` 15.8 с → `preparing/nfqueue` 18.0 с → `active` (`youtube_transport_ok`) на **24.5 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 542 мс; CDN — `204`, 208 мс |
| **Первое чтение наблюдателя** | **`−8 217.8` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`, `generation=30`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 367.572 / 229.173 | 498.308 / 291.291 | 133.82 | 6 |
| `hostfakesplit_md5` | 20 + 20 | **19 / 20** | 1 (`curl_exit_28_tls`) | 513.006 / 169.365 | 831.799 / 230.789 | 273.65 | 6 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 337.065 / 219.131 | 362.211 / 224.114 | 133.70 | 1 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 087 693 байта
(19 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый (10 × 57 247 и 10 × 0): контрольный дрейф A2 − A1 — страница
`p50 −30.507` / `p95 −136.097` мс, CDN `p50 −10.042` / `p95 −67.177` мс; относительный дрейф
`p50` — страница 8.3 %, CDN 4.4 % (порог 35 %) — половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 1.615 / 4.318 | 183.717 / 277.523 | 98.238 / 153.219 | 76.692 / 80.074 |
| `off-before` | CDN | 0.725 / 4.955 | 177.960 / 241.687 | 51.029 / 59.395 | 0.113 / 1.769 |
| `hostfakesplit_md5` | страница | 0.903 / 2.870 | 125.869 / 499.656 | 347.703 / 365.581 | 43.503 / 205.939 |
| `hostfakesplit_md5` | CDN | 0.834 / 7.214 | 121.288 / 176.054 | 47.706 / 52.270 | 0.085 / 0.206 |
| `off-after` | страница | 0.779 / 1.136 | 168.517 / 182.164 | 90.004 / 105.047 | 75.388 / 78.182 |
| `off-after` | CDN | 0.919 / 2.274 | 167.840 / 172.900 | 49.844 / 50.715 | 0.090 / 0.146 |

### Таймаут клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 7 | `curl_exit_28_tls` | 84.000 — 87.039 | вне измеренных и возможных интервалов отсутствия правила |

Таймаутов, совпавших с перестройкой правила, в этой серии нет: между `+11.9` и `+23.0` с правило
могло отсутствовать (см. раздел F), но обе попытки того интервала — страница №2 (14.000 — 14.881)
и CDN №2 (21.003 — 21.288) — завершились успешно.

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.27 | `active` | 40 / 3 774 | 40 |
| 2 (фон после, +4.59 с) | −3.85 | `active` | 40 / 3 774 | 40 |
| 3 (до серии) | −0.53 | `active` | 40 / 3 774 | 40 |
| 4 (после серии) | **+274.6** | **`pending`** (`route_reconcile`) | 1 132 / 94 529 | 1 132 |
| 5 (подтверждение возврата) | **+284.1** | **`active`** (`youtube_transport_ok`) | 1 132 / 94 529 | 1 132 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фоновые дельты `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1092`, `rule_bytes +90 755`, `packet_ids +1092` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1092`, последнее положительное `+273 805` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 10:32:17 — 10:37:17 UTC |
| Четвёртый снимок | `+274.6` с, `pending route_reconcile`; пятый `active` через **9.47 с**, покрытие очередью — 300/300 |
| Наблюдатель маршрута | 48 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+13 207` мс; `observer_rc=0` |

Путь профиля **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Счётчики при этом
дальше положительные, фон нулевой и слушатель непрерывен, но наблюдатель зафиксировал отсутствие
правила на `+13.2` с — по контракту этого достаточно, чтобы не подтверждать путь для всей серии.
Дельты серии сохраняются отдельно от этого вывода.

## F. Журнал, атрибуция и длительность отсутствия

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.1 с; строк — 93 |
| Строк службы между первым и последним чтениями | **82** (`service_rows=82`) |
| Записей применения Xray | **4** (`writes=4`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | правило исчезло | +13 207.2 | +13 211.2 | `daemon_rebuild` | `api` | **`attributed_late_log`** (задержка 4 мс) |
| 2 | правило вернулось | +23 041.2 | +23 039.2 | `zapret2_route` | `api` | **`attributed`** |
| 3 | правило исчезло | +267 149.2 | +267 171.2 | `daemon_rebuild` | `api` | **`attributed_late_log`** (задержка 22 мс) |
| 4 | правило вернулось | +281 713.2 | +281 693.2 | `zapret2_route` | `api` | **`attributed`** (после конца серии) |

`LATE_LOG_LIVE=OBSERVED`: оба снятия — `daemon_rebuild/api`, запись попадает в интервал после
чтения (4 и 22 мс), следующее чтение видит тот же отпечаток и состояние, конкурирующих записей
нет. `unattributed`, `ambiguous`, `no_rule_changes`, `inconclusive`, `BLOCKED_READ` не возникали.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** (границы покрывают серию, часы сходятся) |
| `series_ms` | **273 283** |
| `attributed_absence_ms` / доля | **0** / 0 % (полных пар с точными метками нет) |
| `untimed_intervals` | `+11 888 — +23 041` (11.15 с) и `+265 215 — +273 283` (открытый остаток 8.07 с) |
| `unpaired_removals` | **0** |
| `absent_at_first_read` | **false** |
| Точные границы | возврат `+23 039` (запись); снятия с точной границей нет (записи снятий — `attributed_late_log`) |

Первый интервал — возможное отсутствие между последним положительным чтением (`+11 888`) и
возвратом (`+23 041`); второй — остаток до конца серии после второго снятия, возврат по которому
произошёл уже после серии (`+281.7` с). Оба интервала — «возможные»: для вывода о времени
фактического изменения используются границы чтений, а не `logged_ms`.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.65 с, 48 сэмплов маршрута, 5 снимков) штатный отказ пробы не зафиксирован: снимки 1–3 и 5 — `active` (`youtube_transport_ok`), четвёртый — `pending route_reconcile` при естественной перестройке; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события, к которому привязываются попытки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), снятия правила с точной меткой нет, `fallback` отсутствует |
| Что проверено | журнал службы (82 записи, `fallback`/`probe_failed` нет), очередь (300/300 `listener`), снимки (4-й `pending`, 5-й `active`) |

Задание предписывает наблюдать естественное состояние службы: в этом окне служба сама отказа пробы
не допустила, и это записано как `NOT_OBSERVED`, а не как сбой. Обе ветки, ради которых заведён
разбор (`SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`), подтверждены на сохранённом предыдущем
окне (раздел B) и контрактами фазы A.

## H. `RECOVERY_PHASES`, `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `RECOVERY_PHASES` | **NOT_OBSERVED**: полных измеренных пар внутри серии нет — первая пара (снятие `+13.2` / возврат `+23.0`) содержит снятие с запоздавшей записью, вторая пара завершилась возвратом после конца серии |
| `overlap_state` | **not_observed** |
| `intersecting_requests` | **0** |
| `overlap_reason` | **`no_attributed_intervals`** |
| Измеренных пар | **0** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 18 / 17 / 1 | 18 / 18 / 0 |
| `unmeasured` | 2 / 2 / 0 | 2 / 2 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (снятия с точной меткой нет) |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (граница `+23 039` есть, но ни одна попытка её не пересекла) |

Попытки в `unmeasured` — те, что попадают только в возможные интервалы по чтениям: страница №2
(14.000 — 14.881) и CDN №2 (21.003 — 21.288) в первом интервале, страница №20 (266.006 — 266.367)
и CDN №20 (273.003 — 273.283) в остатке. Все четыре завершились успешно; клиентских сбоев у
границ перестройки в этом окне нет. Единственный TLS-таймаут (страница №7, 84.000 — 87.039) лежит
вне измеренных и возможных интервалов.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры ответов совпали | `p50 −52.672` / `p95 −19.503` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 −10.042` / `p95 −67.177`;
`delta_by_control_ms` — к `off_before`: `p50 −59.808` / `p95 −60.502`, к `off_after`:
`p50 −49.766` / `p95 +6.675` мс. Отрицательные дельты означают, что в активной серии CDN отвечал
быстрее контроля. Общий результат пары — **`PARTIAL`**; общий **`LATENCY=UNCOMPARABLE`**: страница
неполная. Контрольные половины полные и сопоставимые, но путь не подтверждён
(`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`), поэтому вывод о режиме по задержке этого окна не делается.
`COMPARE_PROFILES=NOT_RUN`.

## J. Реконсиляция и общее состояние

**`RECONCILE=RESTORED_ACTIVE`**: второй `daemon_rebuild` на `+267.1` с снял правило; четвёртый
снимок (через `+274.6` с) — `pending route_reconcile`, пятый — `active` (`youtube_transport_ok`)
через **9.47 с**; `route_reconciled_ms=9473`. Очередь покрывала всё это время (300/300 чтений,
`listener` непрерывен). Штатного возврата в `off` не было — реконсиляция естественная, пятого
снимка в смысле «после возврата в `off`» не требовалось.

## K. `ARCHIVE_FALLBACK` — сводка

| Поле | Значение |
| --- | --- |
| `ARCHIVE_FALLBACK` | **OBSERVED** |
| Комплект | серия клиента + `route.jsonl` + `queue.jsonl` + `writes.jsonl`, одна загрузка |
| Привязка | подтверждена: снятие `zapret2_route/api` (`+183 107.5` запись / `+183 126.5` наблюдение), потеря слушателя `+182 552 → +183 556`, `fallback` `+184 756` |
| Списки попыток | `probe_overlap` 1, `listener_loss_overlap` 1, `withdrawal_crossings` 1, `after_first_absent_read` 13 |
| Вывод | ожидаемая корреляция «проба → снятие → потеря слушателя → `fallback` → попытки» воспроизведена на сохранённых данных без новых запросов |

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 12.07 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+13.2` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1092`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов, первое отсутствие `+13 207` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (4/4) |
| `LATE_LOG_LIVE` | **OBSERVED** (2 события, 4 и 22 мс) |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=0`, два возможных интервала) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **RESTORED_ACTIVE** (пятый снимок `active` через 9.47 с) |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN `COMPARABLE_CLIENT_TIMES` |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## M. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0,
`youtube_transport_probe` выключена. `nft -j list table inet xgw_guard` — только
`forward/output/pass/transit`; таблица ядра пуста; панель отвечает `200`; прямой контрольный
HTTPS — страница `200` (57 247 байт, 0.40 с), CDN `204` (0.26 с); служба `HEALTHY`,
`xgw 0.2.0`; поля служб до и после окна совпали, смены поколения sing-box в окне не было.

## Первое расхождение

1. **Окно без штатного отказа пробы** — в отличие от предыдущего прогона, служба сохранила
   `active`; `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS` = `NOT_OBSERVED`. Это не сбой
   выполнения: задание требует наблюдать естественное состояние.
2. **Впервые живое `LATE_LOG_LIVE=OBSERVED`**: две записи `daemon_rebuild/api` с задержкой 4 и
   22 мс после чтения, обе — снятия правила; следующее чтение видело тот же отпечаток и состояние.
3. **Впервые естественная реконсиляция**: 4-й снимок `pending route_reconcile`, 5-й `active`
   через 9.47 с при непрерывном слушателе — сохраняются отдельно дельты серии и результат пятого
   снимка.
4. **Путь не подтверждён**: единственное чтение на `+13.2` с не видело правила (снятие с
   запоздавшей записью), поэтому `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`, хотя счётчики положительные
   и слушатель непрерывен.
5. **Клиентские попытки внутри возможного отсутствия правила успешны** (страница №2, CDN №2),
   а единственный TLS-таймаут (страница №7) лежит вне границ перестройки — в этом окне клиентских
   сбоев, объяснимых снятием правила, нет.
6. **Пересчёт прошлого окна** (`ARCHIVE_FALLBACK=OBSERVED`) подтвердил связку и все четыре списка
   попыток, включая пересечение снятия живым запросом страницы и 13 успешных попыток после
   первого отсутствующего чтения.

## Остаток

- Получить окно с естественным отказом штатной пробы и **одновременной** полной серией по обеим
  целям, чтобы увидеть `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS` в живом окне вместе с дельтами.
- Дождаться `RECOVERY_PHASES=OBSERVED` в живом окне: нужна полная пара «снятие + возврат» с
  точными метками внутри серии (сейчас обе пары выпали из точных измерений — одна по запоздавшей
  записи, вторая по возврату после серии).
- Собрать серию без единого таймаута на странице, чтобы `LATENCY_TARGETS` дал живые дельты и
  `PATH_HOSTFAKESPLIT_MD5=PASS` при отсутствии снятия правила в чтениях.

## Итог

Окно выполнено: контракты прошли (174 passed; `FALLBACK_REQUESTS_REPLAY`, `OVERLAP_REPLAY`,
`BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`LATENCY_TARGETS_REPLAY` — все PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−8.22` с) показывало правило; допуск — 24.5 с; счётчики дали `+1092` пакета и `+90 755` байт
при нулевом фоне; слушатель непрерывен (300/300 чтений). Штатного `fallback` в окне не было —
`SERVICE_PROBE_FALLBACK=NOT_OBSERVED`, `FALLBACK_REQUESTS=NOT_OBSERVED`; зато живыми оказались
`LATE_LOG_LIVE=OBSERVED` (2 записи, 4 и 22 мс) и естественная реконсиляция
(`RECONCILE=RESTORED_ACTIVE`, пятый снимок `active` через 9.47 с). Правило отсутствовало в чтении
на `+13.2` с, поэтому `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`; `LATENCY=UNCOMPARABLE`,
`LATENCY_TARGETS=PARTIAL` (CDN `COMPARABLE_CLIENT_TIMES`, `p50 −52.7` / `p95 −19.5` мс; страница
неполная). **`ARCHIVE_FALLBACK=OBSERVED`**: пересчёт сохранённого предыдущего окна подтвердил
живое звено «проба → снятие → потеря слушателя → `fallback`» и все четыре списка попыток без
новых запросов. Исходное состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
