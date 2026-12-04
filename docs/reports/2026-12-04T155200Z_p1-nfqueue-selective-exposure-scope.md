# ThinkCentre · границы подсчёта снятий правила Selective

Окно по карточке границ подсчёта: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка и полная выборка журнала `xgw.service`. Все контракты
фазы A прошли, включая новый **`EXPOSURE_SCOPE_REPLAY=PASS`** (снятие вне серии сохраняет
измеренный интервал; раннее снятие без наблюдаемого возврата даёт возможный интервал от начала).
В рабочем окне перестроек правила **не было** (`writes=0`, `no_rule_changes`), наблюдатель всё
время видел правило — **`PATH_HOSTFAKESPLIT_MD5=PASS`**; поэтому живой `EXPOSURE_SCOPE=OBSERVED`
с нулевым отсутствием (0 мс, `unpaired_removals=0`, вне серии — 0). Пересчёт сохранённого
прошлого окна (`ARCHIVE_EXPOSURE_SCOPE`) дал **`OBSERVED`**: `series_ms=273276`,
`attributed_absence_ms=23940`, `unpaired_removals=0`, `unpaired_removals_outside_series=1`,
`intersecting_requests=3`. Клиентские исходы снова сопоставимы по обеим целям
(`CLIENT_OUTCOMES=OBSERVED`), но задержка страницы осталась неполной из-за таймаута. Исходное
состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-EXPOSURE-SCOPE-THINKCENTRE-2026-12-04`, `dfa899e89fe16fb5cf59ab547d8c4183932278d6` |
| Кандидат | `df3837e4e1189c2ac0e10c4639411822c5dc7585` |
| Родитель | `746e56dbbcc265d57d8126b70ab559d3947a3309` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `2b93f81fe33151c10419117722477c8e557c438b46cc47405892bbe6bc49dd1b` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T15:40Z — 15:51Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series --queue-journal` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (183 passed) |
| `OVERLAP_REPLAY` | **PASS** (4/4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (свежий `fallback` ↔ отказ пробы; 4/4 закрытия допуска) |
| `LATE_LOG_REPLAY` | **PASS** (4/4 кейса) |
| `RECOVERY_PHASES_REPLAY` | **PASS** |
| `RECOVERY_BOUNDS_REPLAY` | **PASS** |
| `RECOVERY_PROBES_REPLAY` | **PASS** (2/2 варианта) |
| `RECOVERY_START_REPLAY` | **PASS** (3/3 варианта) |
| `CLIENT_OUTCOMES_REPLAY` | **PASS** |
| `EXPOSURE_SCOPE_REPLAY` | **PASS** (`test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure`, `test_selective_unpaired_withdrawal_before_start_extends_into_series`) |
| `LATENCY_TARGETS_REPLAY` | **PASS** |
| `FALLBACK_REQUESTS_REPLAY` | **PASS** (2/2 варианта чтения) |
| `ARCHIVE_EXPOSURE_SCOPE` | **OBSERVED** (все пять ожидаемых значений совпали) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (правило во всех чтениях, счётчики положительные, фон нулевой, слушатель непрерывен) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1139`, 275 сэмплов, сбросов 0) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (48 сэмплов; отсутствия правила нет) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=66`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (перестроек в серии нет) |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `EXPOSURE_SCOPE` | **OBSERVED**: `series_ms=273244`, отсутствие **0 мс**, `unpaired_removals=0`, вне серии — 0, `intersecting_requests=0` |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273244`, подтверждённое отсутствие **0 мс** (0 %), `unpaired_removals=0` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (`crossing_requests=0`) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через `+1.19` с) |
| `LATENCY` | **UNCOMPARABLE** (страница 19/20) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN **`COMPARABLE_CLIENT_TIMES`** |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `COMPARABLE_CLIENT_OUTCOMES` (`+5.0` п.п.), CDN `COMPARABLE_CLIENT_OUTCOMES` (`0.0` п.п.) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (службы и InvocationID не менялись) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-exposure-scope-20261204` → `df3837e4` |
| Кандидат / родитель | `df3837e4` / `746e56db` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 183 passed за 12.80 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure` | снятия без пары вне серии попадают в `unpaired_removals_outside_series`, а измеренные пары внутри серии сохраняют `attributed_absence_ms` | **PASS** |
| `test_selective_unpaired_withdrawal_before_start_extends_into_series` | раннее снятие с возвратом внутри серии даёт возможный интервал от начала серии (снятие вне серии, возврат внутри) | **PASS** |
| `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error` | полные попытки с отказами и TLS-таймаутами; потеря попытки делает сравнение частичным | **PASS** |
| `test_split_control_compares_complete_targets_independently` (5 кейсов) | одиночный таймаут, несовпадения адреса/размеров/расписания | **PASS** |
| CLI `compare-window` | стандартные три файла и неполный вход | **PASS** |
| `test_recovery_phases_keep_pairs_crossing_client_series_start` (3 варианта) | `before_series`, `straddles_series_start`, пара до старта вне сводки | **PASS** |
| `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` (2 варианта) | свежие `service_probes` и `retained_probes` | **PASS** |
| `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration` | запоздавшее снятие + возврат после серии | **PASS** |
| `test_request_overlap_cli_replays_stable_and_changed_routes` (4 сценария) | полный CLI по изолированным данным | **PASS** |
| `test_selective_rule_changes_leave_unconfirmed_late_logs_unattributed` (4 кейса) | предел 100 мс, конкурирующая запись, иной отпечаток, отсутствие чтения | **PASS** |
| `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` (2 варианта) | потеря слушателя и открытый остаток | **PASS** |

## B. Пересчёт предыдущего окна (`ARCHIVE_EXPOSURE_SCOPE`)

Сохранённый комплект прошлого окна (`hostfakesplit_md5.json`, `route.jsonl`, `writes.jsonl`)
пересчитан помощником `docs.helpers.xray_config_writes` с
`--rule-observations --service-journal --boot-id --series` без новых запросов:

| Поле | Значение |
| --- | --- |
| `SAVED_SERIES` | `$HOME/zcod/work-clientoutcomes/window/out/hostfakesplit_md5.json` (приватный путь) |
| `SAVED_DETAIL` | `$HOME/zcod/work-clientoutcomes/window/detail/active` (приватный каталог наблюдений) |
| `SAVED_BOOT_ID` | единственный идентификатор загрузки в исходных записях XGW (значение приватно) |
| `ARCHIVE_EXPOSURE_SCOPE` | **OBSERVED** |
| Записей службы / применений | `service_rows=90`, `writes=5` |

| Ожидаемая метрика | Карточка | Пересчёт |
| --- | --- | --- |
| `series_ms` | 273 276 | **273 276** |
| `attributed_absence_ms` | 23 940 | **23 940** |
| `unpaired_removals` | 0 | **0** |
| `unpaired_removals_outside_series` | 1 | **1** |
| `request_overlap.intersecting_requests` | 3 | **3** |

Две прежние точные пары сохранены: `+936 → +12 086` и `+105 256 → +118 046` мс; границы
`withdrawal [936, 105256]`, `restoration [12086, 118046]`. Три успешные попытки пересекли их
интервалы: страница №9 и CDN №1 — внутри, CDN №8 — с пересечением снятия (все успешны).
Третье снятие (`daemon_rebuild`) с относительной меткой **+274 930 мс** остаётся в сводке
записей применения и учитывается как событие вне серии (`unpaired_removals_outside_series=1`),
не увеличивая `unpaired_removals`.

## C. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `selective/off` 6.5 с → `preparing/probe_inbound` 21.1 с → `preparing/nfqueue` 40.2 с → `active` (`youtube_transport_ok`) на **54.3 с** |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 362 мс; CDN — `204`, 218 мс |
| **Первое чтение наблюдателя** | **`−8 240.3` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## D. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 365.142 / 234.387 | 918.660 / 377.179 | 133.72 | 3 |
| `hostfakesplit_md5` | 20 + 20 | **19 / 20** | 1 (`curl_exit_28_tls`) | 471.435 / 175.288 | 1023.362 / 227.315 | 273.56 | 6 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 360.063 / 237.047 | 492.581 / 259.361 | 133.84 | 6 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 087 637 байт
(18 × 57 247 + 1 × 57 191 — один ответ отличался по размеру); `off-after` — 572 470 байт; CDN —
0 байт (`204`). Контрольные половины полные, состав ответов одинаковый: контрольный дрейф
A2 − A1 — CDN `p50 +2.660` / `p95 −117.818` мс (из помощника), страница `p50 −5.079` /
`p95 −426.079` мс (p95 контрольной половины содержит один медленный ответ); относительный дрейф
`p50` — 1.39 % / 1.12 % (порог 35 %) — половины сопоставимы.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.845 / 2.650 | 180.951 / 214.528 | 105.385 / 668.958 | 76.272 / 84.921 |
| `off-before` | CDN | 0.968 / 6.568 | 181.997 / 325.935 | 51.835 / 64.709 | 0.137 / 0.333 |
| `hostfakesplit_md5` | страница | 0.966 / 3.696 | 168.668 / 509.661 | 140.293 / 383.242 | 59.802 / 202.618 |
| `hostfakesplit_md5` | CDN | 0.590 / 2.470 | 126.082 / 176.292 | 47.583 / 50.937 | 0.085 / 0.132 |
| `off-after` | страница | 0.795 / 2.414 | 177.869 / 319.376 | 99.465 / 126.807 | 75.224 / 111.025 |
| `off-after` | CDN | 0.649 / 3.306 | 173.302 / 207.621 | 51.459 / 68.941 | 0.113 / 0.456 |

### Таймаут клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| страница | 1 | `curl_exit_28_tls` | 0.000 — 3.031 | на старте серии; правил перестроек не было |

## E. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.26 | `active` | 40 / 3 778 | 40 |
| 2 (фон после, +4.65 с) | −3.62 | `active` | 40 / 3 778 | 40 |
| 3 (до серии) | −0.41 | `active` | 40 / 3 778 | 40 |
| 4 (после серии) | **+274.43** | **`active`** (`youtube_transport_ok`) | 1 179 / 108 424 | 1 179 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`** (фон `0/0/0`, серия положительная) |
| Дельты серии | `rule_packets +1139`, `rule_bytes +104 646`, `packet_ids +1139` |
| `--continuity` | **`CONTINUOUS`**: 275 сэмплов, `packet_ids +1139`, последнее положительное `+273 878` мс, сбросы `0/0` |
| `QUEUE_READER` | 300 чтений, все `listener`; окно 15:43:28 — 15:48:28 UTC |
| 4-й снимок | `+1.19` с после конца серии, `active`, пятого не потребовалось |
| Наблюдатель маршрута | 48 сэмплов, **`ROUTE_PRESENT_AT_SAMPLES`**, отсутствия правила нет |

**`PATH_HOSTFAKESPLIT_MD5=PASS`**: положительные дельты правила и ID ядра, нулевой фон, неизменный
владелец очереди, непрерывность и `active` в четвёртом снимке.

## F. Журнал, атрибуция и `EXPOSURE_SCOPE` (живое окно)

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 308.6 с; строк — 69 |
| Строк службы между первым и последним чтениями | **66** (`service_rows=66`) |
| Записей применения Xray | **0** (`writes=0`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

`WRITE_ATTRIBUTION=no_rule_changes`: при 66 подтверждённых строках службы записей применения не
было. `LATE_LOG_LIVE=NOT_OBSERVED`; `RECOVERY_PHASES` и `RECOVERY_PROBES` — `NOT_OBSERVED`.

| `SERIES_EXPOSURE` / `EXPOSURE_SCOPE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 244** |
| `attributed_absence_ms` / доля | **0** / 0 % |
| `attributed_intervals` / `untimed_intervals` | нет / нет |
| `unpaired_removals` (с возможным пересечением серии) | **0** |
| `unpaired_removals_outside_series` | поле отсутствует = **0** (снятий вне серии нет) |
| `intersecting_requests` | **0** |
| `absent_at_first_read` | **false** |

Живое окно не содержало ни одного снятия, поэтому ветки границ подсчёта в нём не проявились;
обе новые ветки подтверждены контрактами (`EXPOSURE_SCOPE_REPLAY=PASS`) и пересчётом прошлого
окна (`ARCHIVE_EXPOSURE_SCOPE=OBSERVED`, раздел B).

## G. `SERVICE_PROBE_FALLBACK` и `FALLBACK_REQUESTS`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| Причина | в полной серии (273.56 с, 48 сэмплов маршрута, 4 снимка) штатный отказ пробы не зафиксирован: все снимки `active`; в журнале нет строк `probe_failed`/`fallback` |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| Причина | нет события привязки: потеря слушателя не наблюдалась (`QUEUE_CONTINUITY=CONTINUOUS`), `fallback` отсутствует, снятий правила не было |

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
| `outside` | 20 / 19 / 1 | 20 / 20 / 0 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** (границ нет) |

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |
| CDN | **`COMPARABLE_CLIENT_TIMES`** | серии полные, адрес и размеры совпали | `p50 −59.099` / `p95 −60.048` |

Для CDN дополнительно: `control_drift_ms` (A2 − A1) — `p50 +2.660` / `p95 −117.818`;
`delta_by_control_ms` — к `off_before`: `p50 −59.099` / `p95 −149.864`, к `off_after`:
`p50 −61.759` / `p95 −32.046` мс. Общий результат пары — **`PARTIAL`** из-за неполной страницы;
**`LATENCY=UNCOMPARABLE`**. Заметим: у страницы ещё и один ответ отличался по размеру (57 191
байт), но сравнение и так частичное.

## J. `CLIENT_OUTCOMES` (живое окно)

| Цель | `result` | Попытки `off_before` / `selective` / `off_after` | Отказы | TLS-таймауты | `delta_pp` (отказ / TLS) | `delta_by_control_pp` (before / after) |
| --- | --- | --- | --- | --- | --- | --- |
| страница | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 1 / 0** | **0 / 1 / 0** | **`+5.0` / `+5.0`** | `+5.0/+5.0` и `+5.0/+5.0` |
| CDN | **`COMPARABLE_CLIENT_OUTCOMES`** | 10 / 20 / 10 | **0 / 0 / 0** | **0 / 0 / 0** | **`0.0` / `0.0`** | `0.0/0.0` и `0.0/0.0` |

**`CLIENT_OUTCOMES=OBSERVED`**: расписание полное, поэтому доли отказов и TLS-таймаутов
сопоставимы по обеим целям независимо от неполного сравнения задержки. Дельты относятся к этому
окну и малой выборке; путь подтверждён (`PATH_HOSTFAKESPLIT_MD5=PASS`), но для вывода о режиме
нужны повторные окна.

## K. Реконсиляция и общее состояние

**`RECONCILE=NOT_OBSERVED`**: четвёртый снимок через `+1.19` с после конца серии — `active`
(`youtube_transport_ok`); `pending route_reconcile` не возникал, пятого снимка не требовалось.
Слушатель NFQUEUE непрерывен всё окно (300/300 чтений). Смены поколения sing-box не было —
`HOST_FIELDS=MATCH` (`xgw.service`, `xgw-xray.service`, `xgw-singbox-green.service`: те же
InvocationID, `NRestarts=0`).

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 11.32 с |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (`packet_ids +1139`, 275 сэмплов) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (48 сэмплов) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `FALLBACK_REQUESTS` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=66`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `RECOVERY_PROBES` | **NOT_OBSERVED** |
| `EXPOSURE_SCOPE` | **OBSERVED** (0 мс, `unpaired_removals=0`, вне серии 0, `intersecting_requests=0`) |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal NOT_OBSERVED**, **restoration NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL`, CDN `COMPARABLE_CLIENT_TIMES` |
| `CLIENT_OUTCOMES` | **OBSERVED**: страница `+5.0` п.п., CDN `0.0` п.п., обе цели сопоставимы |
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

1. **Окно снова без перестроек правила**: `WRITE_ATTRIBUTION=no_rule_changes` (`writes=0` при 66
   строках службы), `ROUTE_PRESENT_AT_SAMPLES`, `SERIES_EXPOSURE` с 0 мс отсутствия.
   `RECOVERY_PHASES`/`RECOVERY_PROBES`/живой `EXPOSURE_SCOPE` — без веток границ.
2. **`PATH_HOSTFAKESPLIT_MD5=PASS` второй раз подряд**: `+1139` пакетов и `+104 646` байт при
   нулевом фоне, слушатель непрерывен, 4-й снимок `active`.
3. **`ARCHIVE_EXPOSURE_SCOPE=OBSERVED`**: пересчёт прошлого окна воспроизвёл ровно ожидаемые
   значения — `series_ms=273276`, `attributed_absence_ms=23940`, `unpaired_removals=0`,
   `unpaired_removals_outside_series=1`, `intersecting_requests=3`; третье снятие с меткой
   `+274 930` мс осталось в сводке записей применения и учтено как событие вне серии.
   Тем самым новая ветка «снятие вне серии не увеличивает `unpaired_removals` внутри» подтверждена.
4. **`CLIENT_OUTCOMES=OBSERVED` второй раз**: страница `+5.0` п.п. отказа и TLS (1/20), CDN
   `0.0` п.п. (20/20); обе цели сопоставимы при полном расписании.
5. **Один ответ страницы отличался по размеру** (57 191 вместо 57 247 байт) — состав ответов
   неоднороден, но на сравнение исходов это не влияет, а сравнение задержки и так частичное.

## Остаток

- Получить окно, где измеренная пара и снятие вне серии встречаются одновременно, чтобы увидеть
  `unpaired_removals` и `unpaired_removals_outside_series` живыми, а не только в пересчёте.
- Собрать страницу 20/20 без таймаутов и без различий размера ответа — тогда `LATENCY_TARGETS`
  даст живые дельты по обеим целям при подтверждённом пути.
- Проверить ветку «раннее снятие с возвратом внутри серии» (`straddles_series_start` /
  `before_series`) на живом окне; пока она подтверждена только контрактами.

## Итог

Окно выполнено: контракты прошли (183 passed; `EXPOSURE_SCOPE_REPLAY`, `CLIENT_OUTCOMES_REPLAY`,
`RECOVERY_START_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`,
`RECOVERY_PHASES_REPLAY`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`,
`LATE_LOG_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY` — PASS). Наблюдатель
стартовал до фоновых снимков, первое чтение (`−8.24` с) показывало правило; допуск — 54.3 с.
Перестроек правила не было (`no_rule_changes`, `writes=0`), наблюдатель всё время видел правило:
**`PATH_HOSTFAKESPLIT_MD5=PASS`** (`+1139` пакетов, `+104 646` байт, фон 0, слушатель непрерывен).
Живой **`EXPOSURE_SCOPE=OBSERVED`** с нулевым отсутствием (0 мс, `unpaired_removals=0`,
вне серии 0). Клиентские исходы снова сопоставимы: **`CLIENT_OUTCOMES=OBSERVED`** — страница
`+5.0` п.п., CDN `0.0` п.п. Задержка: `LATENCY_TARGETS=PARTIAL` (CDN `COMPARABLE_CLIENT_TIMES`,
`p50 −59.1` / `p95 −60.0` мс), `LATENCY=UNCOMPARABLE` из-за одного таймаута страницы.
**`ARCHIVE_EXPOSURE_SCOPE=OBSERVED`** — пересчёт прошлого окна дал все пять ожидаемых метрик,
включая `unpaired_removals=0` и `unpaired_removals_outside_series=1`. Исходное состояние
возвращено, шлюз `HEALTHY`, поля служб совпали.
