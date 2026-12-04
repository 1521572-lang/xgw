# ThinkCentre · доли отказов HTTPS Selective и подтверждение пути

Окно по карточке исходов с учётом подтверждения пути: наблюдатель применённой конфигурации
запускается до фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии
(10 + 20 + 20 запросов на цель), чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка
журнала `xgw.service`. Все контракты фазы A прошли, включая новый **`OUTCOME_PATH_REPLAY=PASS`**
(окно с неподтверждённым путём выводится отдельно, повторное использование одной серии
в двух группах отклоняется). В рабочем окне возник **естественный отказ штатной пробы**:
страница не прошла TLS-проверку за `+185.3…+195.5` с, маршрутное применение сняло правило на
`+196.83` с, слушатель NFQUEUE потерян на `+197.23` с, движок ушёл в `fallback`
(`youtube_page_probe_failed`) на `+197.88` с — **`SERVICE_PROBE_FALLBACK=OBSERVED`**, и по
сохранённым файлам окна восстановлен **`FALLBACK_REQUESTS=OBSERVED`** (проба → снятие → потеря
слушателя → 15 попыток, из них попытка страницы №15 пересекла снятие и упала по TLS).
Страница дала 8 TLS-таймаутов из 20, CDN — 20/20; `CLIENT_OUTCOMES=OBSERVED` (страница
`+40.0` п.п., CDN `0.0` п.п.), `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`.
**`ARCHIVE_OUTCOME_PATH=OBSERVED`**: три подтверждённых окна дали `+15` / `+1.667` п.п.
с диапазонами `+5…+30` / `0…+5`, четвёртое (неподтверждённый путь) — `+5` п.п. по обеим целям.
Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-OUTCOME-PATH-THINKCENTRE-2026-12-04`, `d35995a2baa4bacc5a007325e81d06a5e525f1c6` |
| Кандидат | `4fc6b6ec20d46dd0af07a12d1257ee33dbd04c1e` |
| Родитель | `63ad51fd90a321e568f7a7dcc8fd725d99eaeef0` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `7f08547460e40b562045f9866cfc29078742143e804c1917e1eece2e9bae0361` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T17:13Z — 17:24Z |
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
| `OUTCOME_PATH_REPLAY` | **PASS** (`test_compare_outcome_windows_keeps_unconfirmed_path_separate`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_OUTCOME_PATH` | **OBSERVED** (три подтверждённых окна: `+15` / `+1.667` п.п., диапазоны `+5…+30` / `0…+5`; четвёртое — `unconfirmed_windows`, `+5` п.п. по обеим целям) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`; правило снято на `+196.8` с, слушатель потерян, 4-й снимок `fallback`) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **LISTENER_LOST** (`interruption_ms=197232`, последнее положительное `196231`, 198 сэмплов, `packet_ids +1464`) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (36 сэмплов; первое отсутствие `+196 848` мс) |
| `SERVICE_PROBE_FALLBACK` | **OBSERVED** (`youtube_page_probe_failed`, фаза `tls`, вид `timeout`, проба `+185 328…+195 464` мс, снятие `zapret2_route/api` на `+196 832` мс, потеря слушателя `196 231 → 197 232`, первый свежий `fallback` `+198 574`) |
| `FALLBACK_REQUESTS` | **OBSERVED** (15 попыток после первого отсутствующего чтения; страница №15 `196 000—199 033` пересекла снятие — TLS-таймаут) |
| `WRITE_ATTRIBUTION` | **attributed** (1/1; `service_rows=50`, `writes=1`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** (запись совпала точно) |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (снятие без возврата в серии) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273336`, точного отсутствия **0 мс**, `unpaired_removals=1`, открытый остаток `+196 832…+273 336` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`); 6 + 6 попыток в возможном интервале (`unmeasured`) |
| `REQUEST_BOUNDARIES` | **withdrawal: observed** (страница №15, TLS-таймаут), **restoration: NOT_OBSERVED**; `crossing_requests=1` |
| `RECONCILE` | **SNAPSHOT_UNCONFIRMED** (4-й снимок `fallback` `youtube_page_probe_failed` через `+1.67` с; пятого нет) |
| `LATENCY` | **UNCOMPARABLE** (страница 12/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN **`COMPARABLE_CLIENT_TIMES`** |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+40.0` п.п.), CDN `COMPARABLE_CLIENT_OUTCOMES` (`0.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-outcome-path-20261204` → `4fc6b6ec` |
| Кандидат / родитель | `4fc6b6ec` / `63ad51fd` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 186 passed за 13.41 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` | окно с неподтверждённым путём выводится в `unconfirmed_windows` отдельно; повторное использование одной серии в двух группах отклоняется | **PASS** |
| `test_compare_outcome_windows_reports_observed_delta_ranges` | диапазоны `delta_pp_range` по трём окнам | **PASS** |
| `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks` | суммарные попытки, дельты окон, разный адрес страницы при сопоставимом CDN | **PASS** |
| `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | полные попытки с отказами/TLS и таймаутом процесса | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `test_selective_unpaired_withdrawal_before_start_extends_into_series` | границы подсчёта снятий | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3 варианта) | `before_series`, `straddles_series_start`, пара до старта вне сводки | **PASS** |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (2 варианта) | свежие и удержанные пробы | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | полный CLI по изолированным данным | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя и открытый остаток | **PASS** |

## B. Пересчёт с учётом подтверждения пути (`ARCHIVE_OUTCOME_PATH`)

Три подтверждённых окна и одно неподтверждённое сравнены помощником
`compare-outcome-windows` (без новых запросов):

| Поле | Значение |
| --- | --- |
| `SAVED_FIRST` | `$HOME/zcod/work-recoverystart/window/out` — отчёт `2026-12-04T124500Z`, путь приватный |
| `SAVED_SECOND` | `$HOME/zcod/work-exposurescope/window/out` — отчёт `2026-12-04T155200Z`, путь приватный |
| `SAVED_THIRD` | `$HOME/zcod/work-outcomewindows/window/out` — отчёт `2026-12-04T163800Z`, путь приватный |
| `SAVED_UNCONFIRMED` | `$HOME/zcod/work-outcomespread/window/out` — отчёт `2026-12-04T170000Z`, путь приватный |
| `ARCHIVE_OUTCOME_PATH` | **OBSERVED** |

| Группа | Попытки активные / контрольные | `delta_pp` (отказ / TLS) | `delta_pp_range` |
| --- | --- | --- | --- |
| подтверждённые, страница | 60 / 60 | **`+15.0` / `+15.0`** п.п. | **`+5.0…+30.0`** |
| подтверждённые, CDN | 60 / 60 | **`+1.667` / `+1.667`** п.п. | **`0.0…+5.0`** |
| подтверждённые, контроль | — | 0 / 60 на цель | — |
| неподтверждённое окно, страница | 20 / 20 | **`+5.0` / `+5.0`** п.п. | — |
| неподтверждённое окно, CDN | 20 / 20 | **`+5.0` / `+5.0`** п.п. | — |

Дельты каждого подтверждённого окна: страница `+10.0`, `+5.0`, `+30.0`; CDN `+5.0`, `0.0`, `0.0`.
Исходные данные четвёртого окна сверены по JSON: активные серии страницы и CDN — 19/20 и 19/20
(по одному TLS-таймауту на цель), контроль — 10/10 + 10/10, 0 отказов (0/20). Неподтверждённое
окно **не** попадает в общие дельты и диапазоны, а выводится отдельной сводкой.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 9.7 с → `preparing/probe_inbound` 14.0 с → `preparing/nfqueue` 20.5 с → `active` (`youtube_transport_ok`) на **29.2 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 699 мс; CDN — `204`, 203 мс |
| **Первое чтение наблюдателя** | **`−9 335.6` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 375.962 / 236.072 | 1392.615 / 348.316 | 133.64 | 3 |
| `hostfakesplit_md5` | 20 + 20 | **12 / 20** | 8 (`curl_exit_28_tls`) | 346.933 / 223.603 | 418.045 / 294.471 | 273.90 | 5 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 381.519 / 270.457 | 637.062 / 623.331 | 133.67 | 6 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 686 868 байт
(11 × 57 247 + 1 × 57 151 — один ответ отличался по размеру); `off-after` — 572 470 байт; CDN —
0 байт (`204`). Контрольные половины полные, состав ответов почти одинаковый: контрольный дрейф
A2 − A1 — страница `p50 +5.557` / `p95 −755.553` мс (p95 `off_before` содержит один медленный
ответ на 1 393 мс), CDN `p50 +34.385` / `p95 +275.015` мс; относительный дрейф `p50` —
1.46 % / 12.71 % (порог 35 %) — половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.639 / 2.090 | 180.250 / 1208.161 | 92.745 / 177.786 | 78.859 / 84.259 |
| `off-before` | CDN | 1.222 / 6.395 | 181.775 / 289.927 | 51.312 / 60.339 | 0.075 / 4.338 |
| `hostfakesplit_md5` | страница | 1.670 / 4.494 | 159.793 / 221.921 | 104.983 / 160.869 | 64.392 / 82.335 |
| `hostfakesplit_md5` | CDN | 0.925 / 2.076 | 171.728 / 237.933 | 51.415 / 58.507 | 0.106 / 0.374 |
| `off-after` | страница | 0.768 / 2.297 | 187.560 / 459.033 | 101.870 / 124.391 | 80.706 / 108.417 |
| `off-after` | CDN | 0.402 / 1.266 | 207.036 / 563.156 | 59.726 / 79.439 | 0.087 / 0.641 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 2 | `curl_exit_28_tls` | 14.000 — 17.026 | до перестройки |
| страница | 3 | `curl_exit_28_tls` | 28.001 — 31.038 | до перестройки |
| страница | 5 | `curl_exit_28_tls` | 56.000 — 59.058 | до перестройки |
| страница | 6 | `curl_exit_28_tls` | 70.000 — 73.031 | до перестройки |
| страница | 7 | `curl_exit_28_tls` | 84.000 — 87.047 | до перестройки |
| страница | 10 | `curl_exit_28_tls` | 126.000 — 129.029 | до перестройки |
| страница | 12 | `curl_exit_28_tls` | 154.002 — 157.082 | до перестройки |
| страница | 15 | `curl_exit_28_tls` | 196.000 — 199.033 | **пересёк снятие правила** (`196.832`) и границу `fallback` |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −9.44 | `active` | 45 / 4 082 | 45 |
| 2 (фон после, +4.89 с) | −4.55 | `active` | 45 / 4 082 | 45 |
| 3 (до серии) | −0.66 | `active` | 45 / 4 082 | 45 |
| 4 (после серии) | **+275.01** | **`fallback`** (`youtube_page_probe_failed`) | 1 494 / 203 717 | — (слушателя нет) |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`SNAPSHOT_UNCONFIRMED`** (4-й снимок `fallback`, не `active`) |
| Дельты по снимкам | фон `0/0`; серия `+1449` пакетов, `+199 635` байт; ID ядра после потери слушателя недоступен |
| `--continuity` | **`LISTENER_LOST`**: `interruption_ms=197232`, последнее положительное `196231` мс, 198 сэмплов, `packet_ids +1464`, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений; после потери слушателя — `no_listener` |
| 4-й снимок | `+1.67` с после конца серии, `fallback`, пятого нет |
| Наблюдатель маршрута | 36 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+196 848` мс |

Путь профиля **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` (снятие правила и потеря
слушателя в конце серии, 4-й снимок — `fallback`).

## F. Журнал, атрибуция и отсутствие возврата

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.1 с; строк — 52 |
| Строк службы между первым и последним чтениями | **50** (`service_rows=50`) |
| Записей применения Xray | **1** (`writes=1`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | правило исчезло | +206 183 | +206 168 | **+196 832** | `zapret2_route` | `api` | **`attributed`** |

`LATE_LOG_LIVE=NOT_OBSERVED`: запись однозначно совпала с отпечатком новой конфигурации.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 336** |
| `attributed_absence_ms` / доля | **0** / 0 % (пары нет) |
| `attributed_intervals` / `untimed_intervals` | нет / `+196 832 — +273 336` (открытый остаток) |
| `unpaired_removals` / вне серии | **1** (снятие без возврата в серии) / **0** |
| `absent_at_first_read` | **false** |

`RECOVERY_PHASES=NOT_OBSERVED`, `RECOVERY_PROBES=NOT_OBSERVED`: возврата правила в серии не было,
измеренной пары нет.

## G. `SERVICE_PROBE_FALLBACK` — второе живое наблюдение

| Поле | Значение |
| --- | --- |
| Состояние | **OBSERVED** |
| Причина | `youtube_page_probe_failed` |
| Фаза / вид ошибки | `tls` / `timeout` |
| Начало и конец штатной пробы | `+185 328` — `+195 464` мс (10 136 мс) |
| Первый свежий снимок `fallback` | `+198 574` мс (`state=fallback`) |
| Совпавшая запись снятия правила | `zapret2_route/api`, запись `+196 832.4`, наблюдение `+196 847.4` мс |
| Границы потери слушателя | последнее положительное `+196 231`, первое отсутствующее `+197 232` мс |
| Журнал (стенные метки) | запись применения `20:19:30.558`, строка `zapret2: zapret2: fallback` — `20:19:31.611` (через 1.05 с) |

Связка событий: проба страницы шла 10.1 с и завершилась TLS-таймаутом → через 1.37 с после её
конца маршрутное применение сняло правило → через 0.40 с после записи слушатель NFQUEUE потерян →
через 1.34 с после потери первый свежий статус — `fallback`. Журнал также показывает серию
таймаутов проверок бесплатного пула в этом интервале; исходные сообщения остаются приватными.

## H. `FALLBACK_REQUESTS` — связка с клиентскими попытками

В прогоне драйвер вызвал помощник без `--queue-journal`, поэтому `FALLBACK_REQUESTS` восстановлен
**повторным вызовом того же помощника на сохранённых файлах окна** (`route.jsonl`, `queue.jsonl`,
`writes.jsonl`, `hostfakesplit_md5.json`); новых запросов не выполнялось.

| Поле | Значение |
| --- | --- |
| Состояние | **OBSERVED** |
| Проба | `+185 328` — `+195 464` мс |
| Снятие (`withdrawal_ms`) | **+196 832** мс |
| Потеря слушателя | последнее положительное `+196 231`, первое отсутствующее `+197 232` мс |
| Первый свежий `fallback` | `+198 574` мс |

| Список | Попытки |
| --- | --- |
| `probe_overlap` | CDN №14 (`189 001 — 189 197`, успех) |
| `listener_loss_overlap` | страница №15 (`196 000 — 199 033`, **TLS-таймаут**) |
| `withdrawal_crossings` | страница №15 (та же) |
| `after_first_absent_read` | CDN №15…№20 (6) и страница №16…№20 (5), все успешны |

Одна попытка (страница №15) перекрыла саму потерю слушателя и пересекла снятие правила — она
и упала по TLS; 11 попыток после первого отсутствующего чтения прошли успешно (перехват уже снят).

## I. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **not_observed** |
| `intersecting_requests` | **0** |
| `overlap_reason` | **`no_attributed_intervals`** |
| Измеренных пар | **0** |
| `crossing_requests` | **1** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 14 / 7 / 7 | 14 / 14 / 0 |
| `unmeasured` | **6 / 5 / 1** (в открытом остатке) | **6 / 6 / 0** |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+196 832`) | **1 / 0 / 1** (страница №15) | 0 / 0 / 0 | **observed** |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

## J. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 12/20, 8 TLS-таймаутов) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 −18.021` / `p95 −53.845` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 +34.385` / `p95 +275.015`;
`delta_by_control_ms` — к `off_before`: `p50 −12.469` / `p95 −53.845`, к `off_after`:
`p50 −46.854` / `p95 −328.860` мс. Общий результат пары — **`PARTIAL`**;
**`LATENCY=UNCOMPARABLE`** из-за неполной страницы.

## K. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 8 / 0** | **0 / 8 / 0** | **`+40.0` / `+40.0`** | `+40.0/+40.0` и `+40.0/+40.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 0 / 0** | **0 / 0 / 0** | **`0.0` / `0.0`** | `0.0/0.0` и `0.0/0.0` |

**`CLIENT_OUTCOMES=OBSERVED`**: страница дала 40 % отказов — худшее из наблюдавшихся окон
(10 %, 5 %, 30 %, 40 %), CDN снова 20/20. Семь из восьми таймаутов страницы произошли до
перестройки — на фоне частых таймаутов проверок бесплатного пула; восьмой (№15) совпал со снятием
правила. Это окно — пятое для будущего объединения, но с неподтверждённым путём оно пойдёт
в отдельную группу.

## L. Реконсиляция и общее состояние

**`RECONCILE=SNAPSHOT_UNCONFIRMED`**: четвёртый снимок через `+1.67` с после конца серии —
`fallback` (`youtube_page_probe_failed`), штатного возврата в `active` в пределах чтения очереди
не было, пятого снимка нет; `fallback` подтверждён журналом. Слушатель NFQUEUE потерян
(`QUEUE_CONTINUITY=LISTENER_LOST`). Смены поколения sing-box не было — `HOST_FIELDS=MATCH`
(`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`: те же InvocationID, `NRestarts=0`).

## M. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 11.51 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **LISTENER_LOST** (`interruption_ms=197232`) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `+196 848` мс) |
| `SERVICE_PROBE_FALLBACK` | **OBSERVED** (`youtube_page_probe_failed`/`tls`/`timeout`, проба `185 328–195 464`, снятие `196 832`, потеря слушателя `196 231→197 232`, `fallback` `198 574`) |
| `FALLBACK_REQUESTS` | **OBSERVED** (15 попыток; страница №15 пересекла снятие — TLS-таймаут) |
| `WRITE_ATTRIBUTION` | **attributed** (1/1) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=1`, открытый остаток с `+196 832`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; 6 + 6 в `unmeasured`) |
| `REQUEST_BOUNDARIES` | **withdrawal observed** (страница №15 — TLS-таймаут), **restoration NOT_OBSERVED** |
| `RECONCILE` | **SNAPSHOT_UNCONFIRMED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL`, CDN `COMPARABLE_CLIENT_TIMES` |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+40.0` п.п., CDN `0.0` п.п., обе цели сопоставимы |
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

1. **Второе живое `SERVICE_PROBE_FALLBACK`**: проба страницы (TLS, `timeout`, 10.1 с) → снятие
   `zapret2_route/api` через 1.37 с → потеря слушателя через 0.40 с → `fallback` через 1.34 с;
   порядок совпал с контрактом контроллера.
2. **`FALLBACK_REQUESTS=OBSERVED` впервые живым окном** (по сохранённым файлам): страница №15
   (`196 000—199 033`) перекрыла потерю слушателя и пересекла снятие — TLS-таймаут; 11 попыток
   после первого отсутствующего чтения успешны, CDN №14 попала в интервал пробы и успешна.
3. **`OUTCOME_PATH_REPLAY=PASS`** — новая ветка: окно с неподтверждённым путём выводится отдельно
   (`unconfirmed_windows`), повторное использование серии отклоняется.
4. **`ARCHIVE_OUTCOME_PATH=OBSERVED`**: три подтверждённых окна дали `+15` / `+1.667` п.п.
   с диапазонами `+5…+30` / `0…+5`; четвёртое окно в отдельной группе дало `+5` п.п. по обеим
   целям при исходных 19/20 и 19/20 и контроле 0/20.
5. **Страница 12/20 (40 % отказов)** — худшее окно за серию; семь таймаутов пришлись на фон
   частых таймаутов бесплатного пула, один — на границу снятия. Путь не подтверждён,
   `RECONCILE=SNAPSHOT_UNCONFIRMED`.

## Остаток

- Собрать окно с подтверждённым путём и полными сериями по обеим целям — для `LATENCY=OBSERVED`.
- Дождаться окна, где после `fallback` слушатель восстанавливается в пределах чтения очереди
  (пятый снимок `active`), чтобы `RECOVERY_PHASES`/`RECONCILE` дали полную пару.
- В следующем объединении добавить это окно в группу «неподтверждённый путь» и проверить,
  как меняется диапазон при `+40` п.п. у страницы.

## Итог

Окно выполнено: контракты прошли (186 passed; `OUTCOME_PATH_REPLAY`, `OUTCOME_SPREAD_REPLAY`,
`OUTCOME_WINDOWS_REPLAY`, `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`,
`RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`,
`BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−9.34` с) показывало правило; допуск — 29.2 с. В окне возник естественный отказ штатной пробы:
**`SERVICE_PROBE_FALLBACK=OBSERVED`** (проба `tls/timeout` `185.3–195.5` с, снятие
`zapret2_route/api` на `+196 832`, потеря слушателя `196 231→197 232`, `fallback` на `+198 574`),
**`FALLBACK_REQUESTS=OBSERVED`** (страница №15 пересекла снятие — TLS-таймаут; 11 успешных попыток
после первого отсутствующего чтения); `QUEUE_CONTINUITY=LISTENER_LOST`,
`RECONCILE=SNAPSHOT_UNCONFIRMED`, `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Клиентские серии:
страница 12/20 (8 TLS), CDN 20/20 — **`CLIENT_OUTCOMES=OBSERVED`** (страница `+40.0` п.п.,
CDN `0.0` п.п.), `LATENCY_TARGETS=PARTIAL` (CDN `COMPARABLE_CLIENT_TIMES`,
`p50 −18.0` / `p95 −53.8` мс), `LATENCY=UNCOMPARABLE`. **`ARCHIVE_OUTCOME_PATH=OBSERVED`**:
три подтверждённых окна — `+15` / `+1.667` п.п. с диапазонами `+5…+30` / `0…+5`, четвёртое
(неподтверждённый путь) — `+5` п.п. по обеим целям. Исходное состояние возвращено, шлюз
`HEALTHY`, поля служб совпали.
