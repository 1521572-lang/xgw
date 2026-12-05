# ThinkCentre · границы длительности отсутствия правила Selective

Окно по карточке границ отсутствия: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`ABSENCE_BOUNDS_REPLAY=PASS`** (`paired_absence_bounds_ms`
суммирует точную пару и две пары с точными снятиями и возвратами в границах чтений).
В рабочем окне прошли **три перестройки** `daemon_rebuild` → `zapret2_route`: две с точными
метками и одна с **запоздавшей записью снятия**; **`LATE_LOG_LIVE=OBSERVED`** (8 и 10 мс),
**`RECOVERY_PHASES=OBSERVED`** (две точные пары и одна с границами), **`SERIES_EXPOSURE`** даёт
суммарное подтверждённое отсутствие **26 451 мс** (9.68 %) и интервал границ
`paired_absence_bounds_ms = [46 903 … 48 227]`. Контрольные серии полные, клиентские исходы
сопоставимы (`CLIENT_OUTCOMES=OBSERVED`: страница `+10.0` п.п., CDN `+5.0` п.п.); задержка
`PARTIAL` по обеим целям из-за трёх таймаутов. Пересчёт прошлого окна
(`ARCHIVE_ABSENCE_BOUNDS`) дал **`OBSERVED`** — все ожидаемые метрики совпали. Исходное состояние
возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-ABSENCE-BOUNDS-THINKCENTRE-2026-12-05`, `2a821804ecb981ffdf799148b781a07a0647aa0d` |
| Кандидат | `abe53ff7766c53b8963657ce600249abda88297b` |
| Родитель | `cbb6221f78d5cbdc66e4d6f2a68b7107a8ffac65` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `05dfb0428faabe84767d08ed29c727fffd4090b460f17f095d2d975be24257e2` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T08:56Z — 09:07Z |
| Согласие на окно | **да** (команда «выпони тз» → «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (187 passed) |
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
| `ABSENCE_BOUNDS_REPLAY` | **PASS** (`test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_ABSENCE_BOUNDS` | **OBSERVED** (`series_ms=273175`, `paired_absence_bounds_ms.min=5222`, `max=14208`, отсутствие 0 мс, `unpaired_removals=0`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+134.9` с) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1899`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов; первое отсутствие `+134 852` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (7/7; `service_rows=144`, `writes=7`) |
| `LATE_LOG_LIVE` | **OBSERVED** — два снятия `daemon_rebuild/api` с задержкой записи 8 и 10 мс |
| `RECOVERY_PHASES` | **OBSERVED** — две точные пары `+134 784→+141 715` и `+243 560→+263 080`; одна пара с границами снятия `[205 097…206 421]` → возврат `+226 873` |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}` во всех парах, `retained_probes` — страница 717 мс и CDN 217 мс) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273225`, подтверждённое отсутствие **26 451 мс** (9.68 %), `paired_absence_bounds_ms` **`46 903…48 227`**, `unpaired_removals=0`, одно снятие вне серии |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=4` (две попытки страницы и две CDN внутри точных интервалов — все успешны) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.17` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 18/20, CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+10.0` п.п.), CDN `COMPARABLE_CLIENT_OUTCOMES` (`+5.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-absence-bounds-20261205` → `abe53ff7` |
| Кандидат / родитель | `abe53ff7` / `cbb6221f` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 187 passed за 11.38 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets` | `paired_absence_bounds_ms` суммирует точную пару и две пары с точными снятиями и возвратами в границах чтений (min/max) | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно окно, повтор) | группы подтверждённых/неподтверждённых окон | **PASS** |
| `test_compare_outcome_windows_reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | диапазоны, суммарные попытки, отказы/TLS | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `test_selective_unpaired_withdrawal_before_start_extends_into_series` | границы подсчёта снятий | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3), `…identify_a_probe_result_retained_across_withdrawal` (2), `…preserve_late_withdrawal_and_post_series_restoration` | пары через старт, пробы, запоздавшее снятие | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `…counts_both_boundary_types…`, `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения, границы, запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт прошлого окна (`ARCHIVE_ABSENCE_BOUNDS`)

Сохранённый комплект прошлого окна (`hostfakesplit_md5.json`, `route.jsonl`, `writes.jsonl`)
пересчитан помощником `docs.helpers.xray_config_writes` с
`--rule-observations --service-journal --boot-id --series`, без новых запросов:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-unconfirmedoutcomes/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-unconfirmedoutcomes/window/detail/active` (приватный каталог) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходных записях XGW (значение приватно) |
| `ARCHIVE_ABSENCE_BOUNDS` | **OBSERVED** |
| `series_ms` | **273 175** |
| `paired_absence_bounds_ms` | **`min=5 222`, `max=14 208`** |
| `attributed_absence_ms` / `unpaired_removals` | **0** / **0** |

| Пара (из `recovery_phases.pairs_with_bounds`) | Снятие | Возврат (границы чтений) | Вклад в min / max |
| --- | --- | --- | --- |
| 1 | `+121 602` (точно) | `123 247 — 127 095` | 1 645 / 5 493 |
| 2 | `+157 604` (точно) | `161 181 — 166 319` | 3 577 / 8 715 |
| **сумма** | | | **5 222 / 14 208** |

Все ожидаемые по карточке значения совпали: точные снятия `+121 602` и `+157 604`, границы
возвратов `123 247…127 095` и `161 181…166 319`, сумма границ `5 222…14 208`, точного отсутствия
0 мс и ни одного несвязанного снятия внутри серии. Сумма считается в пределах клиентской серии.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 8.8 с → `preparing/probe_inbound` 15.1 с → `preparing/nfqueue` 19.4 с → `active` (`youtube_transport_ok`) на **28.0 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 717 мс; CDN — `204`, 217 мс |
| **Первое чтение наблюдателя** | **`−7 699.3` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 349.204 / 218.286 | 418.077 / 241.779 | 133.53 | 1 |
| `hostfakesplit_md5` | 20 + 20 | **18 / 19** | 3 (`curl_exit_28_tls`) | 478.823 / 165.651 | 600.121 / 290.572 | 273.49 | 5 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 342.023 / 224.110 | 433.094 / 272.536 | 133.63 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 030 446 байт
(18 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 −7.181` / `p95 +15.017` мс,
CDN `p50 +5.824` / `p95 +30.757` мс; относительный дрейф `p50` — 2.06 % / 2.60 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.831 / 1.678 | 165.214 / 203.957 | 98.019 / 147.975 | 75.675 / 100.667 |
| `off-before` | CDN | 0.866 / 3.642 | 167.927 / 190.083 | 49.958 / 52.849 | 0.077 / 1.356 |
| `hostfakesplit_md5` | страница | 0.682 / 1.522 | 112.060 / 193.746 | 345.183 / 370.124 | 45.053 / 121.877 |
| `hostfakesplit_md5` | CDN | 0.564 / 2.733 | 118.776 / 242.815 | 46.952 / 50.251 | 0.083 / 0.139 |
| `off-after` | страница | 0.470 / 1.117 | 176.673 / 197.634 | 94.780 / 159.112 | 75.662 / 82.543 |
| `off-after` | CDN | 1.105 / 2.663 | 172.000 / 214.584 | 50.347 / 56.408 | 0.088 / 1.247 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 5 | `curl_exit_28_tls` | 56.000 — 59.034 | вне интервалов перестроек |
| CDN | 8 | `curl_exit_28_tls` | 105.000 — 108.030 | вне интервалов |
| страница | 14 | `curl_exit_28_tls` | 182.000 — 185.030 | вне интервалов |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −7.72 | `active` | 57 / 4 676 | 57 |
| 2 (фон после, +4.33 с) | −3.39 | `active` | 57 / 4 676 | 57 |
| 3 (до серии) | −0.33 | `active` | 57 / 4 676 | 57 |
| 4 (после серии) | **+274.39** | **`active`** (`youtube_transport_ok`) | 1 917 / 269 586 | 1 956 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1860`, `rule_bytes +264 910`, `packet_ids +1899` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1899`, последнее положительное `+273 920` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 08:59:25 — 09:04:25 UTC |
| 4-й снимок | `+1.17` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 48 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+134 852` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — правило отсутствовало в чтении
на `+134.9` с (первая перестройка). Счётчики при этом положительные, фон нулевой, слушатель
непрерывен.

## F. Журнал, атрибуция, `LATE_LOG_LIVE` и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.2 с; строк — 160 |
| Строк службы между первым и последним чтениями | **144** (`service_rows=144`) |
| Записей применения Xray | **7** (`writes=7`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (по записи/чтению) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +142 552 | +142 483 | **+134 784** | `daemon_rebuild` | `api` | **`attributed`** |
| 2 | возвращено | +149 483 | +149 414 | **+141 715** | `zapret2_route` | `api` | **`attributed`** |
| 3 | снято | +214 120 | +214 128 | чтения `+205 097…+206 421`, лог `+206 429` | `daemon_rebuild` | `api` | **`attributed_late_log`** (8 мс) |
| 4 | возвращено | +234 590 | +234 572 | **+226 873** | `zapret2_route` | `api` | **`attributed`** |
| 5 | снято | +251 320 | +251 259 | **+243 560** | `daemon_rebuild` | `api` | **`attributed`** |
| 6 | возвращено | +270 794 | +270 779 | **+263 080** | `zapret2_route` | `api` | **`attributed`** |
| 7 | снято | +295 949 | +295 958 | `+288 250` (**после конца серии**) | `daemon_rebuild` | `api` | **`attributed_late_log`** (10 мс) |

**`LATE_LOG_LIVE=OBSERVED`**: оба запоздавших снятия — `daemon_rebuild/api` с задержкой записи
8 и 10 мс; следующее чтение видело тот же отпечаток и состояние, конкурирующих записей нет.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 225** |
| `attributed_absence_ms` / доля | **26 451** / **9.68 %** |
| `attributed_intervals` | `+134 784 — +141 715` (6.93 с) и `+243 560 — +263 080` (19.52 с) |
| `paired_absence_bounds_ms` | **`min=46 903`, `max=48 227`** |
| `untimed_intervals` | `+205 097 — +226 891` (21.79 с, пара с запоздавшим снятием) |
| `unpaired_removals` / вне серии | **0** / **1** (снятие `+288 250` уже после конца серии) |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — три пары:

| Пара | Снятие | Возврат | Фазы, мс | `retained_probes` |
| --- | --- | --- | --- | --- |
| 1 | `+134 784` (точно) | `+141 715` (точно) | `route_reconcile 137 508`, `active 142 297` | страница 717 мс, CDN 217 мс |
| 2 | `+243 560` (точно) | `+263 080` (точно) | `route_reconcile 245 041`, `active 263 710` | страница 717 мс, CDN 217 мс |
| 3 | границы `[205 097…206 421]` | `+226 873` (точно) | `route_reconcile 207 841`, `active 227 638` | страница 717 мс, CDN 217 мс |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пар нет (`service_probes={}`); обе штатные пробы
завершились до старта серии и сохранены как `retained_probes`. Для пары 3 (запоздавшее снятие)
`paired_absence_bounds_ms` даёт вклад `20 452…21 776` мс — именно границы чтений, а не журнальная
метка.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.49 с, 48 сэмплов маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует; снятия/возвраты — штатные `daemon_rebuild` / `zapret2_route` |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **observed** |
| `intersecting_requests` | **4** |
| `overlap_reason` | — |
| Измеренных пар | **2** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | **2 / 2 / 0** (страница №11 и №19 внутри точных интервалов) | **2 / 2 / 0** (CDN №18 и №19) |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 16 / 14 / 2 | 17 / 16 / 1 |
| `unmeasured` | **2 / 2 / 0** (в интервале с запоздавшим снятием) | **1 / 1 / 0** |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+134 784`, `+243 560`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` (`+141 715`, `+226 873`, `+263 080`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Четыре попытки, целиком попавшие в точные интервалы отсутствия правила, завершились **успешно**;
три попытки в интервале с запоздавшим снятием (страница №16, №17, CDN №16) тоже успешны. Границы
перестроек живыми запросами не пересекались.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 18/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Общий результат пары — **`PARTIAL`** (три TLS-таймаута); официальные дельты не рассчитывались.
**`LATENCY=UNCOMPARABLE`**; контрольные половины полные и сопоставимые.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 2 / 0** | **0 / 2 / 0** | **`+10.0` / `+10.0`** | `+10.0/+10.0` и `+10.0/+10.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы. Путь не подтверждён
(перестройки), поэтому окно относится к группе «неподтверждённый путь»; адреса страницы и CDN
совпали с подтверждённой группой.

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.17` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений); все перестройки прошли с сохранением
слушателя. Смены поколения sing-box не было — `HOST_FIELDS=MATCH` (`xgw.service`,
`xgw-xray.service`, `xgw-singbox-green.service`: те же InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 11.54 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+134.9` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1899`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов, первое отсутствие `+134 852` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (7/7) |
| `LATE_LOG_LIVE` | **OBSERVED** (задержки 8 и 10 мс) |
| `RECOVERY_PHASES` | **OBSERVED** (две точные пары + пара с границами снятия) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` во всех парах) |
| `SERIES_EXPOSURE` | **observed** (26 451 мс, 9.68 %, `paired_absence_bounds_ms 46 903…48 227`, `unpaired_removals=0`, одно снятие вне серии) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=4`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+10.0` п.п., CDN `+5.0` п.п., обе цели сопоставимы |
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

1. **`ABSENCE_BOUNDS_REPLAY=PASS`** — новая ветка: `paired_absence_bounds_ms` суммирует точную пару
   и пары с возвратами в границах чтений.
2. **`ARCHIVE_ABSENCE_BOUNDS=OBSERVED`**: `series_ms=273175`, `paired_absence_bounds_ms`
   `5 222…14 208`, отсутствие 0 мс, `unpaired_removals=0`; пары `+121 602→[123 247…127 095]` и
   `+157 604→[161 181…166 319]` совпали с ожидаемыми.
3. **Три перестройки в одном окне, две с запоздавшими записями** (`LATE_LOG_LIVE=OBSERVED`,
   8 и 10 мс): пары `+134 784→+141 715` и `+243 560→+263 080` точные, пара
   `[205 097…206 421]→+226 873` — с границами; суммарное отсутствие 26 451 мс (9.68 %),
   интервал границ `46 903…48 227` мс.
4. **Четыре клиентские попытки внутри точных интервалов отсутствия успешны**, ещё три — в интервале
   с запоздавшим снятием; границы перестроек живыми запросами не пересекались.
5. **Оба контрольных половины полные, но обе активные серии неполные** (три TLS-таймаута):
   `LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`; `CLIENT_OUTCOMES=OBSERVED`
   (страница `+10.0`, CDN `+5.0` п.п.).

## Остаток

- Собрать окно с подтверждённым путём и полными сериями — для `LATENCY=OBSERVED`.
- Проверить `paired_absence_bounds_ms` на паре, где и снятие, и возврат заданы границами чтений
  (сейчас границами задано только снятие).
- Добавить это окно в группу «неподтверждённый путь» и посмотреть, как меняется диапазон при
  суммарном отсутствии 26 с.

## Итог

Окно выполнено: контракты прошли (187 passed; `ABSENCE_BOUNDS_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`,
`OUTCOME_PATH_REPLAY`, `OUTCOME_SPREAD_REPLAY`, `OUTCOME_WINDOWS_REPLAY`, `EXPOSURE_SCOPE_REPLAY`,
`CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`,
`RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`,
`LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых
снимков, первое чтение (`−7.70` с) показывало правило; допуск — 28.0 с. В окне прошли три
перестройки: две с точными метками и одна с запоздавшей записью снятия — **`LATE_LOG_LIVE=OBSERVED`**
(8 и 10 мс), **`RECOVERY_PHASES=OBSERVED`**, подтверждённое отсутствие **26 451 мс** (9.68 %),
интервал границ **`46 903…48 227`** мс; счётчики серии `+1860` пакета, `+264 910` байт при нулевом
фоне; слушатель непрерывен (300/300). Путь не подтверждён (`UNCONFIRMED`). Клиентские серии:
страница 18/20, CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`** (страница `+10.0`, CDN `+5.0` п.п.),
`LATENCY_TARGETS=PARTIAL`, `LATENCY=UNCOMPARABLE`. **`ARCHIVE_ABSENCE_BOUNDS=OBSERVED`**: прошлое
окно дало ровно ожидаемые `5 222…14 208` мс при 0 мс точного отсутствия. Исходное состояние
возвращено, шлюз `HEALTHY`, поля служб совпали.
