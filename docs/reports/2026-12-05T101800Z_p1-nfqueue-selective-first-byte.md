# ThinkCentre · таймаут ожидания первого байта в сериях Selective

Окно по карточке таймаута первого байта: наблюдатель применённой конфигурации запускается до
фоновых снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов
на цель), чтение NFQUEUE с шагом 1 с, снимки и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`FIRST_BYTE_REPLAY=PASS`** (`compare-outcome-windows` выводит
`first_byte_timeout` отдельной дельтой, включая относительные контроли и диапазон с нулём). В рабочим
окне страница прошла **все 20 попыток без отказов** (0 TLS, 0 first-byte), CDN — 19/20
(один TLS-таймаут); `CLIENT_OUTCOMES=OBSERVED` (страница `0.0` п.п., CDN `+5.0/+5.0` п.п.).
Окно оказалось насыщенным перестройками: одна точная пара, две пары с запоздавшими снятиями
и одна пара с возвратом после серии — `LATE_LOG_LIVE=OBSERVED` (11 и 2 мс),
`RECOVERY_PHASES=OBSERVED`, `SERIES_EXPOSURE` — 35 096 мс отсутствия (12.84 %), интервал границ
`73 506…75 854` мс; естественная реконсиляция дала 5-й снимок `active` через 13.2 с.
Пересчёт прошлого окна (`ARCHIVE_FIRST_BYTE`) дал **`OBSERVED`**: страница `+15` п.п. отказов,
`+10` TLS, `+5` first-byte (и `+5` к каждой половине контроля), CDN `+5/+5` без поля
`first_byte_timeout`. Исходное состояние возвращено.

> Примечание о ходе прогона: перед рабочим окном дважды прерывался запуск драйвера
> (`KeyboardInterrupt` — до начала серий и на этапе допуска). Данные этих попыток не
> использовались, шлюз после каждого прерывания был возвращён в `off/off` с совпадением ключа;
> окно выполнено третьим запуском в отдельной сессии с игнорированием `SIGINT`.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-FIRST-BYTE-THINKCENTRE-2026-12-05`, `f894f023cdd2c9b9665d4f2021db728c3e5b1636` |
| Кандидат | `c80341afa4ee8c37c87d248eda0ab10c32b069ea` |
| Родитель | `9873914ce0e619ff75cb75a151dfb7e52255b8f1` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `93cbf9435116c500b622495e75af3e9111c7580c7ae1353713b2bf32040a3e76` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-05T10:05Z — 10:17Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (189 passed) |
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
| `ABSENCE_BOUNDS_REPLAY` / `BOUNDED_OVERLAP_REPLAY` | **PASS** |
| `FIRST_BYTE_REPLAY` | **PASS** (`test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_FIRST_BYTE` | **OBSERVED** (страница `+15` / `+10` / `+5` п.п., `first_byte_timeout +5` к каждой половине; CDN `+5/+5` без поля) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+90.2` с) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +902`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов; первое отсутствие `+90 224` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (8/8; `service_rows=170`, `writes=8`) |
| `LATE_LOG_LIVE` | **OBSERVED** — два снятия `daemon_rebuild/api` с запоздавшей записью (11 и 2 мс) |
| `RECOVERY_PHASES` | **OBSERVED** — одна точная пара `+90 176→+118 311`, две пары с границами снятия (`[181 841…183 068]`, `[222 149…223 270]` → `+202 229`, `+242 519`) и пара с возвратом после серии (`+266 303` → `+286 029`, `after_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}` во всех парах, `retained_probes` — страница 1 240 мс и CDN 364 мс) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273264`, отсутствие **35 096 мс** (12.84 %), `paired_absence_bounds_ms` **`73 506…75 854`**, два `bounded_intervals`, `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=6`; `bounded_groups`: `inside` страница 3 / CDN 2, `possible` страница 1 |
| `REQUEST_BOUNDARIES` | **withdrawal: observed** (страница, успех), **restoration: NOT_OBSERVED**; `crossing_requests=1` |
| `RECONCILE` | **OBSERVED** — 4-й снимок `pending route_reconcile` (`+274.36` с), 5-й `active` через **13.2 с**, покрытие очередью 300/300 |
| `LATENCY` | **UNCOMPARABLE** (CDN 19/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница **`COMPARABLE_CLIENT_TIMES`**, CDN `PARTIAL` (`incomplete_series`) |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`0.0` отказов / `0.0` TLS / `0.0` first-byte), CDN (`+5.0` / `+5.0`; first-byte 0) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-first-byte-20261205` → `c80341af` |
| Кандидат / родитель | `c80341af` / `9873914c` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 189 passed за 11.87 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range` | дельта `first_byte_timeout` в отдельном окне и относительно половин контроля, общий результат двух окон, диапазон с нулём для окна без таких таймаутов | **PASS** |
| `test_request_overlap_uses_guaranteed_and_possible_brackets` | пересечения с гарантированным/возможным интервалами | **PASS** |
| `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets` | границы длительности отсутствия | **PASS** |
| `test_compare_outcome_windows_keeps_unconfirmed_path_separate` (два окна, одно окно, повтор), `…reports_observed_delta_ranges`, `…combines_attempts_and_keeps_target_checks`, `test_outcome_comparison_counts_all_attempts_…` | группы и диапазоны окон, исходы | **PASS** |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `…before_start_extends_into_series`, пары через старт серии (3), удержанные пробы (2), запоздавшее снятие | границы подсчёта и пары | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4), `…counts_both_boundary_types…`, `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4) | пересечения, границы, запоздавшие записи | **PASS** |
| `test_fallback_cli_links_attempts_…` (2), `test_route_observations_link_fresh_fallback_…`, `test_failure_closes_gate_before_fallback` (4) | `fallback` и порядок закрытия допуска | **PASS** |

## B. Пересчёт прошлого окна (`ARCHIVE_FIRST_BYTE`)

Три серии окна с таймаутом первого байта пересчитаны помощником
`selective_https_latency compare-window` без новых запросов:

| Поле | Значение |
| --- | --- |
| `SAVED_WINDOW` | `$HOME/zcod/work-boundedoverlap/window/out` (приватный каталог: `off-before.json`, `hostfakesplit_md5.json`, `off-after.json`) |
| `ARCHIVE_FIRST_BYTE` | **OBSERVED** |
| Общая задержка | **`PARTIAL`** (обе цели `incomplete_series` в активной серии) |

| Цель | `delta_pp` (отказ / TLS / **first-byte**) | `delta_by_control_pp` к `off_before` / `off_after` | Источник |
| --- | --- | --- | --- |
| страница | **`+15.0` / `+10.0` / `+5.0`** п.п. | `+15.0/+10.0/+5.0` и `+15.0/+10.0/+5.0` | 1 таймаут первого байта из 20 в Selective (попытка №14), 0 в контроле |
| CDN | **`+5.0` / `+5.0`** п.п. | `+5.0/+5.0` и `+5.0/+5.0` | поле `first_byte_timeout` отсутствует (таймаутов этого вида нет) |

Ожидаемые по карточке значения совпали: `+15` п.п. отказов, `+10` п.п. TLS и `+5` п.п.
ожидания первого байта у страницы, `+5` п.п. к каждой контрольной половине; у CDN — `+5/+5`
и отсутствие поля `first_byte_timeout`; ошибка совпала с попыткой №14 опубликованного отчёта.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 6.6 с → `preparing/probe_inbound` 23.7 с → `preparing/nfqueue` 42.8 с → `active` (`youtube_transport_ok`) на **60.4 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 1 240 мс; CDN — `204`, 364 мс |
| **Первое чтение наблюдателя** | **`−7 734.8` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 331.139 / 215.628 | 407.298 / 225.023 | 133.51 | 1 |
| `hostfakesplit_md5` | 20 + 20 | **20 / 19** | 1 (`curl_exit_28_tls`, CDN) | 482.616 / 166.830 | 742.441 / 286.130 | 273.55 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 338.321 / 216.690 | 428.409 / 235.806 | 133.57 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 144 940 байт
(20 × 57 247); `off-after` — 572 470 байт; CDN — 0 байт (`204`). Контрольные половины полные,
состав ответов одинаковый: контрольный дрейф A2 − A1 — страница `p50 +7.182` / `p95 +21.111` мс,
CDN `p50 +1.062` / `p95 +10.783` мс; относительный дрейф `p50` — 2.12 % / 0.49 % (порог 35 %) —
половины сопоставимы.

**Таймауты ожидания первого байта:** в этом окне их **нет** — 0 в A1, 0 в активной серии, 0 в A2
по обеим целям; единственный отказ — `curl_exit_28_tls` у CDN (попытка №15).

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.728 / 2.507 | 164.681 / 176.866 | 87.680 / 151.909 | 76.456 / 79.702 |
| `off-before` | CDN | 0.762 / 4.632 | 162.703 / 174.461 | 50.035 / 51.956 | 0.079 / 0.181 |
| `hostfakesplit_md5` | страница | 0.658 / 2.382 | 128.475 / 220.093 | 345.745 / 379.740 | 43.950 / 131.827 |
| `hostfakesplit_md5` | CDN | 0.787 / 1.617 | 118.441 / 238.384 | 47.955 / 53.777 | 0.091 / 0.213 |
| `off-after` | страница | 0.831 / 2.211 | 168.812 / 191.112 | 95.479 / 173.011 | 74.415 / 76.277 |
| `off-after` | CDN | 0.688 / 2.496 | 164.961 / 183.162 | 49.599 / 55.466 | 0.103 / 1.625 |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −7.65 | `active` | 48 / 4 371 | 48 |
| 2 (фон после, +4.13 с) | −3.52 | `active` | 48 / 4 371 | 48 |
| 3 (до серии) | −0.41 | `active` | 48 / 4 371 | 48 |
| 4 (после серии) | **+274.36** | **`pending`** (`route_reconcile`) | 950 / 84 554 | 950 |
| 5 (возврат) | **+287.53** | **`active`** (`youtube_transport_ok`) | 950 / 84 554 | 950 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная, `route_reconciled_ms=13 195`) |
| Дельты серии | `rule_packets +902`, `rule_bytes +80 183`, `packet_ids +902` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +902`, последнее положительное `+273 927` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 10:09:06 — 10:14:06 UTC |
| 4-й снимок | `+274.36` с (`+1.10` с после конца серии), `pending route_reconcile`; 5-й `active` через **13.2 с**, очередь покрывала всё время |
| Наблюдатель маршрута | 48 сэмплов, `ROUTE_RULE_ABSENT_AT_SAMPLE`, первое отсутствие `+90 224` мс |

Путь **не подтверждён**: `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` (правило отсутствовало в чтении
на `+90.2` с, первая перестройка). Счётчики при этом положительные, фон нулевой, слушатель
непрерывен.

## F. Журнал, атрибуция, `LATE_LOG_LIVE` и `RECOVERY_PHASES`

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.2 с; строк — 182 |
| Строк службы между первым и последним чтениями | **170** (`service_rows=170`) |
| Записей применения Xray | **8** (`writes=8`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

| № | Событие | Наблюдение, мс | Запись, мс | Относительно серии | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | снято | +97 957 | +97 911 | `+90 176` | `daemon_rebuild` | `api` | `attributed` |
| 2 | возвращено | +126 050 | +126 046 | `+118 311` | `zapret2_route` | `api` | `attributed` |
| 3 | снято | +190 803 | +190 814 | чтения `+181 841…+183 068`, лог `+183 079` | `daemon_rebuild` | `api` | **`attributed_late_log`** (11 мс) |
| 4 | возвращено | +210 005 | +209 964 | `+202 229` | `zapret2_route` | `api` | `attributed` |
| 5 | снято | +231 005 | +231 007 | чтения `+222 149…+223 270`, лог `+223 272` | `daemon_rebuild` | `api` | **`attributed_late_log`** (2 мс) |
| 6 | возвращено | +250 271 | +250 254 | `+242 519` | `zapret2_route` | `api` | `attributed` |
| 7 | снято | +274 121 | +274 038 | `+266 303` | `daemon_rebuild` | `api` | `attributed` |
| 8 | возвращено | +293 818 | +293 764 | `+286 029` (**после конца серии**) | `zapret2_route` | `api` | `attributed` |

**`LATE_LOG_LIVE=OBSERVED`**: два снятия `daemon_rebuild/api` с задержкой записи 11 и 2 мс;
следующее чтение видело тот же отпечаток и состояние, конкурирующих записей нет.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 264** |
| `attributed_absence_ms` / доля | **35 096** / **12.84 %** |
| `attributed_intervals` | `+90 176 — +118 311` (28.14 с) и `+266 303 — +273 264` (6.96 с, открытый остаток) |
| `paired_absence_bounds_ms` | **`min=73 506`, `max=75 854`** |
| `bounded_intervals` | `possible 181 841…202 229` / `guaranteed 183 068…202 229`; `possible 222 149…242 519` / `guaranteed 223 270…242 519` |
| `untimed_intervals` | `+181 841 — +202 270`, `+222 149 — +242 536` |
| `unpaired_removals` / вне серии | **0** / **0** |
| `absent_at_first_read` | **false** |

**`RECOVERY_PHASES=OBSERVED`** — четыре пары: одна точная и три с границами чтений:

| Пара | Снятие | Возврат | Окно | Фазы, мс | `retained_probes` |
| --- | --- | --- | --- | --- | --- |
| 1 | `+90 176` (точно) | `+118 311` (точно) | `within_series` | `route_reconcile 93 386`, `active 118 933` | страница 1 240 мс, CDN 364 мс |
| 2 | `181 841…183 068` | `+202 229` | `within_series` | `route_reconcile 184 089`, `active 202 786` | страница 1 240 мс, CDN 364 мс |
| 3 | `222 149…223 270` | `+242 519` | `within_series` | `route_reconcile 224 185`, `active 243 254` | страница 1 240 мс, CDN 364 мс |
| 4 | `+266 303` (точно) | `+286 029` | **`after_series`** | — (возврат после конца чтения серии) | — |

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.55 с, 48 сэмплов маршрута, 5 снимков) штатный отказ пробы не зафиксирован: снимки 1–3 `active`, 4-й `pending route_reconcile`, 5-й `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` / `intersecting_requests` | **observed** / **6** |
| Измеренных пар | **2** |
| `crossing_requests` | **1** |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 2 / 2 / 0 | 3 / 3 / 0 |
| `overlap` | 1 / 1 / 0 | 0 / 0 / 0 |
| `outside` | 13 / 13 / 0 | 15 / 14 / 1 |
| `unmeasured` | 4 / 4 / 0 | 2 / 2 / 0 |

| Категория `bounded_groups` (пары с границами) | Страница | CDN |
| --- | --- | --- |
| `inside` (гарантированный интервал) | **3 / 3** успеха | **2 / 2** успеха |
| `overlap` | 0 | 0 |
| `possible` (только возможный интервал) | **1 / 1** успех | 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` (`+90 176`, `+266 303`) | **1 / 1 / 0** | 0 / 0 / 0 | **observed** |
| `restoration` (`+118 311`, `+202 229`, `+242 519`) | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Все шесть попыток в измеренных/гарантированных интервалах и все попытки в возможных интервалах
завершились успешно; единственный отказ (CDN №15) — `curl_exit_28_tls` вне интервалов.

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 +148.646` / `p95 +316.732` |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |

Для страницы дополнительно: `control_drift_ms` (A2 − A1) — `p50 +7.182` / `p95 +21.111`;
`delta_by_control_ms` — к `off_before`: `p50 +151.477` / `p95 +335.143`, к `off_after`:
`p50 +144.295` / `p95 +314.032` мс. Положительные дельты означают, что страница в активной серии
медленнее контроля. Общий результат пары — **`PARTIAL`**; **`LATENCY=UNCOMPARABLE`** из-за
единственного таймаута CDN.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS | **first-byte** | `delta_pp` (отказ / TLS / first-byte) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | 0 / 0 / 0 | 0 / 0 / 0 | **0 / 0 / 0** | **`0.0` / `0.0` / `0.0`** |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | 0 / 1 / 0 | 0 / 1 / 0 | **0 / 0 / 0** | **`+5.0` / `+5.0` / `0.0`** |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, доли сопоставимы. Таймаутов ожидания первого
байта в этом окне нет; единственный отказ — TLS у CDN, поэтому дельта `first_byte_timeout`
нулевая и соответствующее поле у цели фактически не выделяется.

## K. Реконсиляция и общее состояние

**`RECONCILE=OBSERVED`**: четвёртый снимок через `+1.10` с после конца серии — `pending
route_reconcile`; пятый снимок через **13.2 с** — `active` (`youtube_transport_ok`),
`route_reconciled_ms=13 195`; очередь покрывала весь интервал (300/300 чтений, слушатель
непрерывен), счётчики после серии не росли (`950 / 84 554` в обоих снимках). Смены поколения
sing-box не было — `HOST_FIELDS=MATCH`.

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 25.51 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило отсутствовало в чтении на `+90.2` с) |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +902`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (48 сэмплов) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (8/8) |
| `LATE_LOG_LIVE` | **OBSERVED** (11 и 2 мс) |
| `RECOVERY_PHASES` | **OBSERVED** (1 точная + 3 пары с границами, одна `after_series`) |
| `RECOVERY_PROBES` | **OBSERVED** (`service_probes={}`, `retained_probes` во всех парах) |
| `SERIES_EXPOSURE` | **observed** (35 096 мс, 12.84 %, `73 506…75 854`, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=6`; `bounded_groups` inside 3+2, possible 1+0) |
| `REQUEST_BOUNDARIES` | **withdrawal observed**, **restoration NOT_OBSERVED**; `crossing_requests=1` |
| `RECONCILE` | **OBSERVED** (5-й снимок `active` через 13.2 с) |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `COMPARABLE_CLIENT_TIMES`, CDN `PARTIAL` |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `0.0` п.п., CDN `+5.0` п.п.; first-byte 0 |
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

1. **`FIRST_BYTE_REPLAY=PASS`** — новая ветка: `first_byte_timeout` выводится отдельной дельтой
   в одном и в нескольких окнах, включая относительные контроли и диапазон с нулём.
2. **`ARCHIVE_FIRST_BYTE=OBSERVED`**: страница `+15` п.п. отказов, `+10` TLS, `+5` first-byte
   (`+5` к каждой половине контроля; источник — 1 таймаут из 20, попытка №14); CDN `+5/+5`,
   поле `first_byte_timeout` отсутствует.
3. **В рабочем окне таймаутов первого байта нет**: страница 20/20 без отказов (`p50` дельта
   `+148.6`, `p95 +316.7` мс — `COMPARABLE_CLIENT_TIMES`), единственный отказ — TLS у CDN;
   `CLIENT_OUTCOMES=OBSERVED` (страница `0.0`, CDN `+5.0`).
4. **Насыщенное окно перестроек**: 8 записей применения — точная пара, две пары с запоздавшими
   снятиями (`LATE_LOG_LIVE=OBSERVED`, 11 и 2 мс), пара с возвратом после серии; суммарное
   отсутствие 35 096 мс (12.84 %), интервал границ `73 506…75 854` мс.
5. **Живая реконсиляция**: 4-й снимок `pending route_reconcile`, 5-й `active` через 13.2 с —
   `RECONCILE=OBSERVED`, очередь покрывала всё время.

## Остаток

- Собрать окно с подтверждённым путём и полностью полными сериями — для `LATENCY=OBSERVED`.
- Проверить живую дельту `first_byte_timeout` (нужно окно, где этот вид отказа встречается
  в активной серии; в прошлом окне он был один).
- Проверить восстановление после серии (`restoration_window=after_series`) совместно с пятым
  снимком — на живых данных этот случай пока не сочетался.

## Итог

Окно выполнено: контракты прошли (189 passed; `FIRST_BYTE_REPLAY`, `BOUNDED_OVERLAP_REPLAY`,
`ABSENCE_BOUNDS_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`, `OUTCOME_PATH/SPREAD/WINDOWS`,
`EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`, `RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`,
`RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`,
`FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS).
Наблюдатель стартовал до фоновых снимков, первое чтение (`−7.73` с) показывало правило; допуск —
60.4 с. В окне — точная пара `+90 176→+118 311`, две пары с запоздавшими снятиями (11 и 2 мс)
и пара с возвратом после серии: **`LATE_LOG_LIVE=OBSERVED`**, **`RECOVERY_PHASES=OBSERVED`**,
отсутствие 35 096 мс (12.84 %), интервал границ `73 506…75 854` мс; **`RECONCILE=OBSERVED`**
(5-й снимок `active` через 13.2 с); счётчики серии `+902` пакета, `+80 183` байта при нулевом
фоне; слушатель непрерывен. Путь не подтверждён (`UNCONFIRMED`). Клиентские серии: страница 20/20
без отказов, CDN 19/20 — **`CLIENT_OUTCOMES=OBSERVED`** (страница `0.0` п.п., CDN `+5.0` п.п.;
first-byte 0), `LATENCY_TARGETS=PARTIAL` (страница `COMPARABLE_CLIENT_TIMES`,
`p50 +148.6` / `p95 +316.7` мс), `LATENCY=UNCOMPARABLE`. **`ARCHIVE_FIRST_BYTE=OBSERVED`**:
прошлое окно дало ровно ожидаемые `+15`/`+10`/`+5` п.п. и `+5` к каждой контрольной половине.
Исходное состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
