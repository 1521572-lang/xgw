# ThinkCentre · сравнение задержки Selective по странице и CDN

Окно по карточке целевых дельт: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка счётчиков, полная выборка журнала `xgw.service` и разбор
границ. Контракты фазы A прошли (**`LATENCY_TARGETS_REPLAY=PASS`** и остальные replay-контракты).
В рабочем окне возник **естественный отказ штатной пробы**: страница не прошла TLS-проверку за
`+170.6…+180.8` с, затем маршрутное применение сняло правило на `+183.1` с, слушатель NFQUEUE
потерян на `+183.6` с, движок ушёл в `fallback` (`youtube_page_probe_failed`) — первое живое
наблюдение `SERVICE_PROBE_FALLBACK=OBSERVED`. Три таймаута клиента (2 CDN + 1 страница) сделали
обе цели неполными: общая `LATENCY=UNCOMPARABLE`, `LATENCY_TARGETS` — `PARTIAL` по каждой цели.
Пересчёт сохранённого предыдущего окна (`ARCHIVE_COMPARE`) дал `OBSERVED`: страница — полные дельты
(`p50 +161.6`, `p95 +369.8` мс), CDN — `PARTIAL` (одиночный таймаут). Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-LATENCY-TARGETS-THINKCENTRE-2026-12-04`, `d9dd868ad0521bfd42d75ec9b69dc47bae30c6fd` |
| Кандидат | `760cf4c5041b63499abee0a7de976228a56c8462` |
| Родитель | `18d346b4ff1943d97f7160e9b29d74d5d347e394` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `c9d9b8112ef37338cd3fe38393dedcffca3dead241e308c0a1b5f42e07f2e92e` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T09:44Z — 09:55Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, три серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (172 passed) |
| `OVERLAP_REPLAY` / `BOUNDARY_REPLAY` / `FALLBACK_REPLAY` / `LATE_LOG_REPLAY` / `RECOVERY_PHASES_REPLAY` | **PASS** |
| `LATENCY_TARGETS_REPLAY` | **PASS** (`test_split_control_compares_complete_targets_independently`, `test_compare_window_uses_standard_files_and_reports_incomplete_input`) |
| `ARCHIVE_COMPARE` | **OBSERVED** (`PARTIAL`: страница `COMPARABLE_CLIENT_TIMES`, CDN `PARTIAL`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (правило снято на `+183.1` с, слушатель потерян, 4-й снимок `fallback`) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с) |
| `QUEUE_CONTINUITY` | **LISTENER_LOST** (`interruption_ms=183556`, последнее положительное `182552`, 184 сэмпла, `packet_ids +793`) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (39 сэмплов; первое отсутствие `+183 128` мс) |
| `SERVICE_PROBE_FALLBACK` | **OBSERVED** (`youtube_page_probe_failed`, фаза `tls`, вид `timeout`, проба `+170 649…+180 834` мс, снятие `zapret2_route/api` на `+183 108` мс, потеря слушателя `182 552 → 183 556` мс, первый свежий `fallback` на `+184 756` мс) |
| `WRITE_ATTRIBUTION` | **attributed** (1/1; `service_rows=54`, `writes=1`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (полных пар нет: единственное снятие осталось без возврата) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273273`, подтверждённого отсутствия **0 мс**, `unpaired_removals=1` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; все попытки `outside`) |
| `REQUEST_BOUNDARIES` | **withdrawal: observed** (страница №14 пересёк снятие и получила TLS-таймаут), **restoration: NOT_OBSERVED** |
| `RECONCILE` | **END_STATE_UNCONFIRMED** (4-й снимок `fallback` `youtube_page_probe_failed` через +1.05 с; пятого нет) |
| `LATENCY` | **UNCOMPARABLE** (страница 19/20, CDN 18/20; сравнение `PARTIAL`) |
| `LATENCY_TARGETS` | **PARTIAL**: страница `PARTIAL` (`incomplete_series`), CDN `PARTIAL` (`incomplete_series`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-latency-targets-20261204` → `760cf4c5` |
| Кандидат / родитель | `760cf4c5` / `18d346b4` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 172 passed за 13.53 с |

Контракты карточки (все прошли):

| Кейс | Что проверяет | Итог |
| --- | --- | --- |
| `test_split_control_compares_complete_targets_independently` | при одиночном таймауте одной цели вторая цель даёт полные дельты `p50/p95`, общий результат — `PARTIAL`; отдельно ловятся несовпадение адреса/размеров и несовместимость расписания | **PASS** |
| `test_compare_window_uses_standard_files_and_reports_incomplete_input` | `compare-window` на трёх стандартных файлах, разбор `target_comparisons` и неполного входа | **PASS** |
| replay-контракты (overlap, boundary, late-log, recovery phases, fallback) | прежние сценарии и порядок контроллера | **PASS** |

**`LATENCY_TARGETS_REPLAY=PASS`**.

## B. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `active` (`youtube_transport_ok`) на 37.0 с от старта попытки |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 573 мс; CDN — `204`, 207 мс |
| **Первое чтение наблюдателя** | **`−9 240.5` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## C. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 342.298 / 234.268 | 364.690 / 268.502 | 133.79 | 3 |
| `hostfakesplit_md5` | 20 + 20 | **19 / 18** | 3 (`curl_exit_28_tls`) | 498.011 / 205.824 | 618.849 / 350.241 | 273.60 | 8 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 339.853 / 223.797 | 435.147 / 238.577 | 133.57 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 087 693 байта
(19 × 57 247); CDN — 0 байт (`204`). Контрольные половины полные, состав ответов одинаковый
(10 × 57 247 и 10 × 0), поэтому `control_drift_ms` (A2 − A1) по успешным ответам:
страница `p50 −2.445` / `p95 +70.457` мс, CDN `p50 −10.471` / `p95 −29.925` мс.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.419 / 1.251 | 175.191 / 185.504 | 88.790 / 100.466 | 75.041 / 87.648 |
| `off-before` | CDN | 1.374 / 9.225 | 179.971 / 215.760 | 51.213 / 54.263 | 0.097 / 2.521 |
| `hostfakesplit_md5` | страница | 1.109 / 6.684 | 135.999 / 200.890 | 343.320 / 374.974 | 50.906 / 87.626 |
| `hostfakesplit_md5` | CDN | 0.981 / 4.963 | 156.250 / 297.197 | 48.025 / 55.904 | 0.096 / 0.487 |
| `off-after` | страница | 1.167 / 5.897 | 168.125 / 281.932 | 89.154 / 108.681 | 74.890 / 82.994 |
| `off-after` | CDN | 0.889 / 8.201 | 170.707 / 179.717 | 51.447 / 53.399 | 0.107 / 0.162 |

### Таймауты клиента

| Цель | Попытка | Код | Интервал в серии, с | Заметка |
| --- | --- | --- | --- | --- |
| CDN | 8 | `curl_exit_28_tls` | 105.000 — 108.048 | вне перестройки |
| CDN | 9 | `curl_exit_28_tls` | 119.000 — 122.036 | вне перестройки |
| страница | 14 | `curl_exit_28_tls` | 182.001 — 185.057 | **пересёк границу снятия** (`183.108`) и границу `fallback` |

## D. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.76 | `active` | 42 / 3 876 | 42 |
| 2 (фон после, +4.59 с) | −4.17 | `active` | 42 / 3 876 | 42 |
| 3 (до серии) | −0.40 | `active` | 42 / 3 876 | 42 |
| 4 (после серии, +274.33 с) | +274.33 | **`fallback`** (`youtube_page_probe_failed`) | 835 / 76 140 | — (слушатель потерян) |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`SNAPSHOT_UNCONFIRMED`** (4-й снимок не `active`) |
| Дельты (доступные) | фон `0/0/0`; серия `rule_packets +793`, `rule_bytes +72264`; ID ядра после потери слушателя недоступен |
| `--continuity` | **`LISTENER_LOST`**: `interruption_ms=183556`, последнее положительное `182552` мс, 184 сэмпла, `packet_ids +793`, сбросы `0` |
| `QUEUE_READER` | 300 чтений, после потери — `no_listener` |
| Четвёртый снимок | `+1.05` с после конца серии, `fallback`, пятого нет |

Путь профиля не подтверждён: **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`**.

## E. Журнал, атрибуция и длительность отсутствия

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.3 с |
| Строк службы между первым и последним чтениями | **54** (`service_rows=54`) |
| Записей применения Xray | **1** (`writes=1`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |

Наблюдатель: 42 события (32 `active_with_rule`, 4 `sample`, 4 `route_reconcile`, `end`). Одно
изменение — снятие правила, `attributed`:

| № | Событие | Наблюдение, мс | Запись, мс | `source` | `method` | Состояние |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | правило исчезло | +183 126.5 | **+183 107.5** | `zapret2_route` | `api` | **attributed** |

Возврата в серии не было (`unpaired_removals=1`). `attributed_late_log`, `unattributed`,
`ambiguous`, `no_rule_changes`, `inconclusive`, `BLOCKED_READ` не возникали.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** (границы наблюдения покрывают серию, часы сходятся) |
| `series_ms` | **273 273** |
| `attributed_absence_ms` | **0** (полных пар нет) |
| `attributed_intervals` / `untimed_intervals` | нет |
| `unpaired_removals` | **1** (снятие `+183 107` без возврата) |
| `absent_at_first_read` | **false** |
| Подтверждённая граница | исчезновение `+183 107` мс; границы возврата нет |

## F. `SERVICE_PROBE_FALLBACK` — первое живое наблюдение

| Поле | Значение |
| --- | --- |
| Состояние | **OBSERVED** |
| Причина | `youtube_page_probe_failed` |
| Фаза / вид ошибки | `tls` / `timeout` |
| Начало и конец штатной пробы | `+170 649` — `+180 834` мс (длительность 10 185 мс) |
| Первый свежий снимок `fallback` | `+184 756` мс (`state=fallback`) |
| Совпавшая запись снятия правила | `zapret2_route/api`, запись `+183 107.5`, наблюдение `+183 126.5` мс |
| Границы потери слушателя | последнее положительное `+182 552`, первое отсутствующее `+183 556` мс |
| Журнал (стенные метки) | запись `12:50:08.455`, строка `zapret2: zapret2: fallback` — `12:50:09.389` (через 0.93 с) |

Связка событий: проба страницы шла 10.2 с и завершилась TLS-таймаутом → через 2.27 с после её
конца маршрутное применение сняло правило → через 0.45 с после записи слушатель NFQUEUE потерян →
через 1.2 с после потери первый свежий статус — `fallback`. Совпавшие клиентские попытки:

| Попытка | Окно, мс | Метки | Исход |
| --- | --- | --- | --- |
| CDN №13 | 175 000 — 175 212 | `probe` | успех (вне интервалов) |
| страница №14 | 182 001 — 185 057 | `fallback_edge`, `removal_edge` | **TLS-таймаут** |
| CDN №14 … CDN №20, страница №15 … №20 (14 попыток) | после 183 556 | `after_listener_loss` | успех (перехват уже снят) |

## G. `RECOVERY_PHASES`, `LATE_LOG_LIVE`

| Поле | Значение |
| --- | --- |
| `RECOVERY_PHASES` | **NOT_OBSERVED**: полных пар нет (единственное снятие без возврата) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED**: запоздавших записей в окне нет |
| `RECOVERY_PHASES_REPLAY` / `LATE_LOG_REPLAY` | **PASS** (контракты) |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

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
| `outside` | 20 / 19 / 1 | 20 / 18 / 2 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | **1 / 0 / 1** (страница №14) | 0 / 0 / 0 | **observed** |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Запрос страницы №14 начался за 1.1 с до снятия правила и закончился через 2.0 с после — таймаутом
TLS. Это второй в серии наблюдений случай пересечения границы снятия живым запросом (первый был
успешным, в окне `open-start`).

## I. `LATENCY_TARGETS` (живое окно)

| Цель | `result` | Причина частичного исхода | `delta_ms` |
| --- | --- | --- | --- |
| страница | **PARTIAL** | `incomplete_series` (`selective`: 19/20) | — |
| CDN | **PARTIAL** | `incomplete_series` (`selective`: 18/20) | — |

Общий результат пары — **`PARTIAL`**; официальные `delta_ms`/`control_drift_ms` не рассчитывались,
потому что активная серия неполная. Для справки: контрольные половины полные и с одинаковым
составом ответов, поэтому `control_drift_ms` (A2 − A1) составил страница `p50 −2.445` / `p95 +70.457`
мс, CDN `p50 −10.471` / `p95 −29.925` мс — контрольные половины сопоставимы. Итог проверки путей:
`PATH_OFF=CONFIRMED_NO_PATH`, `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` — для выводов о режиме по
клиентской задержке этого окна недостаточно.

## J. `ARCHIVE_COMPARE` — пересчёт сохранённого предыдущего окна

`SAVED_WINDOW=$HOME/zcod/work-recoveryphases/window/out` — абсолютный путь к приватному каталогу
на шлюзе (имя домашнего каталога не публикуется); три исходных файла предыдущего окна:
`off-before.json`, `hostfakesplit_md5.json`, `off-after.json`; новые запросы не выполнялись.

| Поле | Значение |
| --- | --- |
| `ARCHIVE_COMPARE` | **OBSERVED** |
| Общий результат | **PARTIAL** |
| Страница | **COMPARABLE_CLIENT_TIMES**: `delta_ms` `p50 +161.599` / `p95 +369.768` мс |
| `control_drift_ms` (A2 − A1, страница) | `p50 −40.808` / `p95 −24.721` мс |
| `delta_by_control_ms` (страница) | к `off_before`: `+154.028` / `+345.047`; к `off_after`: `+194.836` / `+369.768` мс |
| CDN | **PARTIAL** (`incomplete_series`: `selective` 19/20 — одиночный TLS-таймаут) |

Группы пересчёта: `off` страница `p50 369.570` / `p95 435.394`, CDN `223.776` / `239.936`;
`off_before` страница `377.141` / `460.115`, CDN `218.867` / `239.936`; `off_after` страница
`336.333` / `435.394`, CDN `226.165` / `290.846`; `selective` страница `531.169` / `805.162`,
CDN `178.969` / `284.703` мс. Расхождение с полным результатом только по CDN: в сохранённой
активной серии один таймаут, поэтому дельта по CDN не выдана; состав ответов и расписание
совпадают, адрес и размеры страницы — тоже.

## K. Реконсиляция и общая задержка

**`RECONCILE=END_STATE_UNCONFIRMED`**: четвёртый снимок через `+1.05` с после конца серии —
`fallback` (`youtube_page_probe_failed`), штатного возврата в `active` не было, пятого снимка нет;
`fallback` подтверждён журналом. Общий **`LATENCY=UNCOMPARABLE`** по прежнему критерию: обе цели
активной серии неполные; контроли полные.

## L. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 25.6 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **LISTENER_LOST** (`interruption_ms=183556`) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `+183 128` мс) |
| `SERVICE_PROBE_FALLBACK` | **OBSERVED** (`youtube_page_probe_failed`/`tls`/`timeout`, проба `170 649–180 834`, снятие `183 108`, потеря слушателя `182 552→183 556`, `fallback` `184 756`) |
| `WRITE_ATTRIBUTION` | **attributed** (1/1) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (0 мс, `unpaired_removals=1`) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **withdrawal observed** (страница №14 — TLS-таймаут), **restoration NOT_OBSERVED** |
| `RECONCILE` | **END_STATE_UNCONFIRMED** |
| `LATENCY` | **UNCOMPARABLE** |
| `LATENCY_TARGETS` | **PARTIAL** по обеим целям (`incomplete_series`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## M. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0, HTTPS-проверка
выключена. `nft -j list table inet xgw_guard` — только `forward/output/pass/transit`; таблица ядра
пуста; панель отвечает `200`; прямой контрольный HTTPS — страница `200` (57 247 байт, 0.39 с),
CDN `204` (0.21 с); служба `HEALTHY`, `xgw 0.2.0`; поля служб до и после окна совпали, смены
поколения sing-box в окне не было.

## Первое расхождение

1. **Впервые получено живое звено `SERVICE_PROBE_FALLBACK`**: проба страницы (TLS, `timeout`,
   10.2 с) → снятие правила `zapret2_route/api` через 2.27 с → потеря слушателя через 0.45 с →
   `fallback` через 1.2 с. Порядок совпал с контрактом контроллера.
2. **Граница снятия пересечена живым запросом**: страница №14 (182.001–185.057 с) — TLS-таймаут.
   Это подтверждает, что клиентские сбои могут стоять ровно на границе перестройки.
3. **Обе цели активной серии неполные** (страница 19/20, CDN 18/20) — `LATENCY_TARGETS` `PARTIAL`
   по каждой цели, общий `LATENCY=UNCOMPARABLE`; дельт в живом окне нет.
4. **Пересчёт предыдущего окна дал полные дельты по странице**: `p50 +161.6` / `p95 +369.8` мс
   при контролях, различающихся на −40.8/−24.7 мс; CDN остался `PARTIAL` из-за одиночного
   таймаута — это и есть ожидаемое поведение нового разбора по целям.

## Остаток

- Получить окно с полными сериями по обеим целям (40/40), чтобы `LATENCY_TARGETS` дал живые
  `delta_ms` и `delta_by_control_ms` по странице и CDN, а общий `LATENCY` стал `OBSERVED`.
- Поймать `RECOVERY_PHASES` при полной паре (возврат после снятия) и `LATE_LOG_LIVE` — обе ветки
  пока подтверждены только контрактами.
- Сопоставить «клиентские таймауты на границе снятия» с последующим `fallback`: в этом окне
  границу пересёк только один запрос и он же упал по TLS.

## Итог

Окно выполнено: контракты прошли (172 passed; `LATENCY_TARGETS_REPLAY`, `OVERLAP_REPLAY`,
`BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `RECOVERY_PHASES_REPLAY` — все PASS).
Наблюдатель стартовал до фоновых снимков, первое чтение (`−9.24` с) показывало правило; допуск —
37.0 с; счётчики дали `+793` пакета и `+72 264` байта при нулевом фоне. В окне возник естественный
отказ штатной пробы: `SERVICE_PROBE_FALLBACK=OBSERVED` (проба `tls/timeout`, снятие
`zapret2_route/api` на `+183 107`, потеря слушателя `182 552→183 556`, `fallback` на `+184 756`);
слушатель потерян (`QUEUE_CONTINUITY=LISTENER_LOST`), `RECONCILE=END_STATE_UNCONFIRMED`,
`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`. Границу снятия пересёк живой запрос страницы — TLS-таймаут.
`LATENCY_TARGETS=PARTIAL` по обеим целям, `LATENCY=UNCOMPARABLE`; **`ARCHIVE_COMPARE=OBSERVED`**:
пересчёт сохранённого предыдущего окна дал полные дельты по странице (`p50 +161.6`, `p95 +369.8` мс)
и `PARTIAL` по CDN. Исходное состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
