# ThinkCentre · возврат правила Selective после клиентской серии

Окно по карточке «хвоста» восстановления: наблюдатель применённой конфигурации запускается до
фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на
цель), чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все
контракты фазы A прошли, включая расширенный **`RECOVERY_TAIL_REPLAY=PASS`** (четыре варианта:
свежий `active`, «старый» журнал без монотонного конца, конец раньше последнего чтения и конец
после него). В рабочем окне прошли **три перестройки**, все с точными метками: снятие до старта
серии (`−2 097` мс), затем пары `+38 840→+58 233` и `+80 151→+101 864`; подтверждённое отсутствие
**58 525 мс** (21.42 %), 9 попыток внутри интервалов — все успешны. «Хвостовая» ветка
(`after_series` без свежего `active`) в этом окне не возникла; пересчёт прошлого окна
(`ARCHIVE_RECOVERY_TAIL`) дал **`UNCONFIRMED`**: пара `after_series` `+266 303 → +286 029` найдена,
но в сохранённых данных **есть** свежее `active` (`active_ms=286 811`), поэтому `last_rule_sample_ms`
помощником не рассчитан — ожидание карточки «без свежего `active`» не подтвердилось (первая
несовпавшая метрика). Клиентские исходы сопоставимы (`CLIENT_OUTCOMES=OBSERVED`: страница `0.0` п.п.,
CDN `+5.0/+5.0`), задержка страницы сопоставима (`p50 +154.1` / `p95 +563.3` мс), общий
`LATENCY=UNCOMPARABLE` из-за одного таймаута CDN. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-TAIL-THINKCENTRE-2026-12-05`, `92ecf689514457025826f3ca0d5128d0660203e5` |
| Кандидат | `7e66825c768d1319be16d4bb42e0a5e5a89a5da7` |
| Родитель | `c80341afa4ee8c37c87d248eda0ab10c32b069ea` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `09ab0898b6df74ef2e1d2fb87814b8fe3e15d657249a0aa5ae1be49a8e3c58f2` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T11:04Z — 11:15Z |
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
| `RECOVERY_TAIL_REPLAY` | **PASS** (`test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` — все 4 варианта: `fresh`, `legacy`, `stale`, `bad_end`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_RECOVERY_TAIL` | **UNCONFIRMED** — пара `after_series` `+266 303 → +286 029` найдена, но в сохранённых данных присутствует свежее `active` (`active_ms=286 811`); `last_rule_sample_ms` помощником не выдан, `observer_end_ms` отсутствует (старый журнал) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`; правило отсутствовало уже в первом сэмпле `−50` мс) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +848`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (44 сэмпла; первое отсутствие `−50` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (6/6; `service_rows=137`, `writes=6`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** — две точные пары `+38 840→+58 233` и `+80 151→+101 864` и пара `before_series` (`−2 097 → +17 419`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}` во всех парах, `retained_probes` — страница 708 мс и CDN 297 мс) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273191`, отсутствие **58 525 мс** (21.42 %), интервалы `0…17 419`, `38 840…58 233`, `80 151…101 864`, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=9` (страница 6, CDN 3 — все успешны) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+0.99` с) |
| `LATENCY` | **UNCOMPARABLE** (CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница **`COMPARABLE_CLIENT_TIMES`**, CDN `PARTIAL` (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`0.0` п.п.), CDN (`+5.0` / `+5.0`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-tail-20261205` → `7e66825c` |
| Кандидат / родитель | `7e66825c` / `c80341af` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 192 passed за 12.62 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` — вариант `fresh` | свежий `active` с правилом даёт `active_ms` и границы пробы | **PASS** |
| тот же тест — `legacy` | журнал без монотонного конца: `last_rule_sample_ms` есть, `observer_end_ms` нет | **PASS** |
| тот же тест — `stale` | конец наблюдения раньше последнего чтения: `observer_end_ms` отсутствует | **PASS** |
| тот же тест — `bad_end` | конец после последнего чтения: `observer_end_ms` присутствует | **PASS** |
| `test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range`, `test_request_overlap_uses_guaranteed_and_possible_brackets`, `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets` | прежние ветки | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно, повтор), `…reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_…` | группы и диапазоны окон | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `…before_start_extends_into_series`, пары через старт серии (3), удержанные пробы (2) | границы и пары | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `…counts_both_boundary_types…`, `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения, границы, запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт прошлого окна (`ARCHIVE_RECOVERY_TAIL`)

Использованы приватные файлы окна прошлого отчёта: `route.jsonl`, `writes.jsonl`, `queue.jsonl`,
`hostfakesplit_md5.json` и снимки панели — из `$HOME/zcod/work-firstbyte/window/detail/active`
и `$HOME/zcod/work-firstbyte/window/out` (пути приватные, идентификатор загрузки — единственный
в исходных записях XGW).

| Проверяемое поле | Ожидание карточки | Пересчёт |
| --- | --- | --- |
| Пара `after_series` | `+266 303` → `+286 029` | **найдена**: `withdrawal_bounds_ms=[266303,266303]`, `restoration_bounds_ms=[286029,286029]`, `restoration_window=after_series` |
| Свежий `active` в применённой конфигурации | **отсутствует** | **присутствует**: `phases={"route_reconcile_ms":267304,"active_ms":286811}` (чтение через 782 мс после записи возврата, `status_is_newer=true`) |
| `last_rule_sample_ms` | указать рассчитанное значение | **помощником не выдано** (ветка включается только без свежего `active`); вручную последнее чтение правила — `+288 439` мс |
| `observer_end_ms` | отсутствует (старый журнал) | **отсутствует** — строка `end` не содержит монотонной метки |
| `route_reconciled_ms` из снимков | `13 195` | **`13 195`** (`selective_tls_queue --profile-path`: `COUNTERS_OBSERVED`) |
| Непрерывность очереди | подтверждена | **`CONTINUOUS`** (`packet_ids +902`, 275 сэмплов, сбросы `0/0`) |

**`ARCHIVE_RECOVERY_TAIL=UNCONFIRMED`**: первая несовпавшая метрика —
`recovery_phases.pairs_with_bounds[after_series].phases.active_ms = 286 811` присутствует, тогда
как карточка ожидает отсутствие свежего `active`. Пара и её метки совпали, `observer_end_ms`
отсутствует (как и ожидалось для старого журнала), `route_reconciled_ms=13 195` и непрерывность
очереди подтверждены. Причина расхождения: в сохранённом окне наблюдатель маршрута продолжал
чтения до 300 с и застал `active` после возврата; в опубликованном отчёте прошлого окна эта
фаза пары не была приведена — карточка опиралась на отчёт, а не на сырые чтения.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 6.5 с → `preparing/probe_inbound` 11.1 с → `preparing/nfqueue` 21.8 с → `active` (`youtube_transport_ok`) на **45.2 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 708 мс; CDN — `204`, 297 мс |
| **Первое чтение наблюдателя** | **`−8 372.3` мс** от старта серии, правило присутствует; **первый сэмпл** (`−50` мс) уже без правила |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 341.346 / 216.169 | 413.596 / 318.209 | 133.61 | 4 |
| `hostfakesplit_md5` | 20 + 20 | **20 / 19** | 1 (`curl_exit_28_tls`, CDN) | 498.886 / 161.492 | 976.862 / 266.891 | 273.58 | 5 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 344.809 / 222.691 | 419.830 / 244.451 | 133.57 | 2 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 144 940 байт
(20 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +3.463` / `p95 +6.234` мс,
CDN `p50 +6.522` / `p95 −73.758` мс; относительный дрейф `p50` — 1.00 % / 2.93 % (порог 35 %) —
половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.909 / 1.119 | 168.385 / 208.535 | 91.413 / 115.411 | 76.204 / 119.187 |
| `off-before` | CDN | 0.875 / 6.405 | 165.526 / 261.318 | 49.880 / 56.462 | 0.072 / 0.139 |
| `hostfakesplit_md5` | страница | 0.868 / 2.908 | 151.952 / 468.741 | 349.042 / 388.140 | 73.440 / 118.802 |
| `hostfakesplit_md5` | CDN | 0.804 / 2.806 | 113.271 / 213.625 | 46.848 / 52.569 | 0.125 / 0.897 |
| `off-after` | страница | 0.788 / 5.134 | 172.738 / 220.852 | 92.083 / 164.849 | 76.031 / 85.503 |
| `off-after` | CDN | 0.684 / 3.541 | 172.310 / 189.490 | 50.534 / 62.427 | 0.084 / 4.414 |

### Таймаут клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| CDN | 9 | `curl_exit_28_tls` | 119.000 — 122.075 | вне интервалов отсутствия |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.53 | `active` | 46 / 4 146 | 46 |
| 2 (фон после, +4.39 с) | −4.14 | `active` | 46 / 4 146 | 46 |
| 3 (до серии) | −0.53 | **`pending`** (`route_reconcile`) | 46 / 4 146 | 46 |
| 4 (после серии) | **+274.18** | **`active`** (`youtube_transport_ok`) | 894 / 82 437 | 894 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`SNAPSHOT_UNCONFIRMED`** (третий снимок `pending route_reconcile`) |
| Дельты по снимкам | фон `0/0`; серия `+848` пакетов, `+78 291` байт; ID ядра `+848` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +848`, последнее положительное `+273 297` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 11:07:17 — 11:12:17 UTC |
| 4-й снимок | `+0.99` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 44 сэмпла, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `−50` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — правило отсутствовало уже
в первом сэмпле (`−50` мс), снимок «до серии» застал `pending route_reconcile`. Счётчики
положительные, фон нулевой, слушатель непрерывен.

## F. Журнал, атрибуция и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.5 с; строк — 151 |
| Строк службы между первым и последним чтениями | **137** (`service_rows=137`) |
| Записей применения Xray | **6** (`writes=6`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии (запись) | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +6 323 | +6 275 | **−2 097** (до старта серии) | `daemon_rebuild` | `api` | `attributed` |
| 2 | возвращено | +25 847 | +25 791 | **+17 419** | `zapret2_route` | `api` | `attributed` |
| 3 | снято | +47 287 | +47 212 | **+38 840** | `daemon_rebuild` | `api` | `attributed` |
| 4 | возвращено | +66 690 | +66 605 | **+58 233** | `zapret2_route` | `api` | `attributed` |
| 5 | снято | +88 529 | +88 523 | **+80 151** | `daemon_rebuild` | `api` | `attributed` |
| 6 | возвращено | +110 251 | +110 236 | **+101 864** | `zapret2_route` | `api` | `attributed` |

`LATE_LOG_LIVE=NOT_OBSERVED`: все записи совпали точно; запоздавших, несопоставленных и
неоднозначных записей нет.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 191** |
| `attributed_absence_ms` / доля | **58 525** / **21.42 %** |
| `attributed_intervals` | `0 — +17 419`, `+38 840 — +58 233`, `+80 151 — +101 864` |
| `paired_absence_bounds_ms` / `bounded_intervals` | нет / нет (все пары с точными метками) |
| `unpaired_removals` / вне серии | **0** / **0** |
| `absent_at_first_read` | **false** (первое чтение — за 8.37 с до старта, правило было) |

**`RECOVERY_PHASES=OBSERVED`** — две точные пары и одна пара `before_series`:

| Пара | Снятие | Возврат | Окно | Фазы, мс | `retained_probes` |
| --- | --- | --- | --- | --- | --- |
| 1 | `+38 840` | `+58 233` | `within_series` | `route_reconcile 39 842`, `active 58 735` | страница 708 мс, CDN 297 мс |
| 2 | `+80 151` | `+101 864` | `within_series` | `route_reconcile 82 490`, `active 102 393` | страница 708 мс, CDN 297 мс |
| 3 | `−2 097` (`before_series`) | `+17 419` | `within_series` | `route_reconcile −1 016`, `active 18 092` | страница 708 мс, CDN 297 мс |

**`RECOVERY_PROBES=OBSERVED`**: новых проб внутри пар нет (`service_probes={}`); обе штатные пробы
завершились до старта серии и сохранены как `retained_probes`. Все пары — с точными метками,
поэтому поля `last_rule_sample_ms`/`observer_end_ms` не активируются (это и есть ветка `fresh`);
«хвостовая» ветка в этом окне не возникла.

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.58 с, 44 сэмпла маршрута, 4 снимка) штатный отказ пробы не зафиксирован: снимки 1–2 и 4 `active`, 3-й `pending`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` / `intersecting_requests` | **observed** / **9** |
| Измеренных пар | **3** |
| `crossing_requests` | **0** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | **6 / 6 / 0** | **3 / 3 / 0** |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 14 / 14 / 0 | 17 / 16 / 1 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Девять попыток, целиком попавших в интервалы отсутствия правила, завершились **успешно**; границы
перестроек живыми запросами не пересекались, единственный отказ (CDN №9) — вне интервалов.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 +154.077` / `p95 +563.266` |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Для страницы дополнительно: `control_drift_ms` (A2 − A1) — `p50 +3.463` / `p95 +6.234`;
`delta_by_control_ms` — к `off_before`: `p50 +157.540` / `p95 +563.266`, к `off_after`:
`p50 +154.077` / `p95 +557.032` мс. Положительные дельты — страница в активной серии медленнее
контроля. Общий результат пары — **`PARTIAL`**; **`LATENCY=UNCOMPARABLE`** из-за таймаута CDN.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS | first-byte | `delta_pp` (отказ / TLS) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | **`0.0` / `0.0`** |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | 0 / 1 / 0 | 0 / 1 / 0 | 0 / 0 / 0 | **`+5.0` / `+5.0`** |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы; таймаутов первого байта нет.

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+0.99` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` после серии не возникал, пятого снимка
не требовалось. Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box
не было — `HOST_FIELDS=MATCH`.

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 11.19 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`SNAPSHOT_UNCONFIRMED`) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +848`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (44 сэмпла, первое отсутствие `−50` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (6/6) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **OBSERVED** (2 точные пары + 1 `before_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` во всех парах) |
| `SERIES_EXPOSURE` | **observed** (58 525 мс, 21.42 %, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=9`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `COMPARABLE_CLIENT_TIMES`, CDN `PARTIAL` |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `0.0` п.п., CDN `+5.0` п.п. |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## M. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0,
`youtube_transport_probe` выключена. `nft -j list table inet xgw_guard` — только
`forward/output/pass/transit`; таблица ядра пуста; панель отвечает `200`; служба `HEALTHY`,
`xgw 0.2.0`; поля служб до и после окна совпали. Один прямой контрольный HTTPS сразу после
возврата не ответил (`000`, 3.0 с), повторная проверка — страница `200` (57 247 байт), CDN `204`;
эпизод относится к моменту возврата, а не к состоянию шлюза.

## Первое расхождение

1. **`RECOVERY_TAIL_REPLAY=PASS`** — новая ветка подтверждена всеми четырьмя вариантами: свежий
   `active` даёт фазу и границы пробы; без свежего `active` — `last_rule_sample_ms`, а
   `observer_end_ms` появляется только при корректной монотонной метке конца.
2. **`ARCHIVE_RECOVERY_TAIL=UNCONFIRMED`**: пара `after_series` `+266 303 → +286 029` найдена,
   `observer_end_ms` отсутствует и `route_reconciled_ms=13 195` совпал, но в сохранённых данных
   есть свежее `active` (`active_ms=286 811`) — ожидание карточки «без свежего `active`»
   не воспроизвелось; `last_rule_sample_ms` поэтому не рассчитан (вручную последнее чтение
   правила `+288 439` мс). Причина: наблюдатель маршрута в том окне читал до 300 с и застал
   `active` после возврата, а опубликованный отчёт не приводил эту фазу пары.
3. **Три перестройки, все с точными метками**: снятие до старта серии (`−2 097` мс) и пары
   `+38 840→+58 233`, `+80 151→+101 864`; суммарное отсутствие **58 525 мс** (21.42 %) —
   максимум за наблюдения; живая «хвостовая» ветка (`after_series` без `active`) не возникла.
4. **Девять клиентских попыток внутри интервалов отсутствия успешны**, границы не пересечены;
   единственный отказ — TLS у CDN, вне интервалов.
5. **Страница 20/20 без отказов**: `COMPARABLE_CLIENT_TIMES` (`p50 +154.1`, `p95 +563.3` мс);
   `CLIENT_OUTCOMES=OBSERVED` (`0.0` п.п. у страницы, `+5.0` у CDN).

## Остаток

- Дождаться живой «хвостовой» пары (`after_series` без свежего `active`), чтобы увидеть
  `last_rule_sample_ms`/`observer_end_ms` на реальном окне, а не только в контракте.
- Собрать окно с подтверждённым путём и полными сериями — для `LATENCY=OBSERVED`.
- Перепроверить причину расхождения отчёта прошлого окна (пара `after_series` на самом деле имела
  свежее `active`) и впредь приводить все фазы пары из `RECOVERY_PHASES`.

## Итог

Окно выполнено: контракты прошли (192 passed; `RECOVERY_TAIL_REPLAY` в 4 вариантах,
`FIRST_BYTE_REPLAY`, `BOUNDED_OVERLAP_REPLAY`, `ABSENCE_BOUNDS_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`,
`OUTCOME_PATH/SPREAD/WINDOWS`, `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`,
`RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`,
`OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`,
`FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель стартовал до фоновых снимков, первое чтение
(`−8.37` с) показывало правило; допуск — 45.2 с. В окне — снятие до старта серии и две пары
с точными метками: **`RECOVERY_PHASES=OBSERVED`**, **`RECOVERY_PROBES=OBSERVED`**, отсутствие
58 525 мс (21.42 %); счётчики серии `+848` пакетов, `+78 291` байт при нулевом фоне; слушатель
непрерывен; `RECONCILE=NOT_OBSERVED`. Путь не подтверждён (`UNCONFIRMED`). Клиентские серии:
страница 20/20 без отказов, CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`** (страница `0.0` п.п.,
CDN `+5.0` п.п.), `LATENCY_TARGETS=PARTIAL` (страница `COMPARABLE_CLIENT_TIMES`,
`p50 +154.1` / `p95 +563.3` мс), `LATENCY=UNCOMPARABLE`. **`ARCHIVE_RECOVERY_TAIL=UNCONFIRMED`**:
пара `after_series` найдена, но сохранённые чтения содержат свежее `active`, поэтому
`last_rule_sample_ms` не рассчитан — первая несовпавшая метрика указана. Исходное состояние
возвращено, шлюз `HEALTHY`, поля служб совпали.
