# ThinkCentre · привязка запоздавшей записи к изменению правила Selective

Окно по карточке запоздавших записей: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка счётчиков, полная выборка журнала `xgw.service` и разбор
границ. Сквозные контракты фазы A прошли: **`OVERLAP_REPLAY=PASS`** (четыре сценария CLI, включая
`late_log`), **`LATE_LOG_REPLAY=PASS`**, **`BOUNDARY_REPLAY=PASS`**, **`FALLBACK_REPLAY=PASS`**
(изолированная связка «свежий `fallback` ↔ проба» + 4 варианта контроллера). В рабочем окне
**запоздавших записей не возникло**: все шесть изменений правила (три пары) получили точную
привязку, `LATE_LOG_LIVE=NOT_OBSERVED`; естественного `fallback` тоже не было
(`SERVICE_PROBE_FALLBACK=NOT_OBSERVED`). Зато зафиксирован рекордный для серии наблюдений объём
отсутствия правила: **63 865 мс из 276 034 мс (23.14 %)**, три интервала, `unpaired_removals=0`;
все 9 запросов внутри интервалов успешны, границы не пересечены. В окне было 7 таймаутов TLS
(деградация канала), поэтому `LATENCY=UNCOMPARABLE`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-ROUTE-LATE-LOG-THINKCENTRE-2026-12-04`, `2f6782f692a939b3c1976da393addef6c030ab12` |
| Кандидат | `19026f440a1989603e65489fa6b6e16d1b038125` |
| Родитель | `7e9f179119c58b89e803bd4762d1d866a6d16483` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `70ebf5ff3d388af676be074df514684fa1b4a841567b274aa5d0f14d5006b4b2` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T08:52Z — 09:04Z |
| Согласие на окно | **да** (команда «выполни тз»; один источник, две HTTPS-пробы, `hostfakesplit_md5`, три серии 10 + 20 + 20 на цель, чтение счётчиков, применённой конфигурации и журнала `xgw.service`, возврат настроек) |
| Источник и клиент | шлюз ThinkCentre, `curl 8.5.0`; одна согласованная пара адресов на все серии (адреса остаются на машине) |
| Очередь | `200` (из свежего активного статуса) |
| Наблюдатели | `selective_probe_watch` (`--once`, `--queue-only`), `selective_route_status_watch --write-fingerprints` (300 с, **до фоновых снимков**), `xray_config_writes --rule-observations --service-journal --series` |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (6/6) |
| `CONTRACTS` | **PASS** (168 passed) |
| `OVERLAP_REPLAY` | **PASS** (4 сценария CLI) |
| `BOUNDARY_REPLAY` | **PASS** |
| `FALLBACK_REPLAY` | **PASS** (контракты: связка `fallback`↔проба + 4 варианта контроллера) |
| `LATE_LOG_REPLAY` | **PASS** (сценарий 36 мс + 4 отклоняющих кейса) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** (`ROUTE_RULE_ABSENT_AT_SAMPLE`; дельты положительны, очередь непрерывна) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с, все `listener`) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (278 чтений, `packet_ids +843`, сбросы `0`) |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (42 сэмпла; первое отсутствие `+93 994` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** (нет `fallback`/`probe_failed` в полной серии) |
| `WRITE_ATTRIBUTION` | **attributed** (6/6 точных) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** (запоздавших записей в окне не было) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=276034`, отсутствие **63 865 мс** (**23.14 %**), 3 интервала, `unpaired_removals=0`, `untimed_intervals=[]` |
| `REQUEST_OVERLAP` | **observed**: `intersecting_requests=9` (все успешны), `crossing_requests=0` |
| `REQUEST_BOUNDARIES` | **withdrawal: NOT_OBSERVED**, **restoration: NOT_OBSERVED** (границы между запросами) |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через +1.54 с после серии) |
| `LATENCY` | **UNCOMPARABLE** (страница 18/20, CDN 15/20: семь таймаутов; сравнение `PARTIAL`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (набор активных служб не менялся) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-route-late-log-20261204` → `19026f44` |
| Кандидат / родитель | `19026f44` / `7e9f1791` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 168 passed за 13.12 с (23 кейса `test_desync_route_evidence.py`, включая 4 CLI-сценария и 4 отклоняющих кейса поздней записи) |

Контракты карточки (все прошли):

| Кейс | Ожидание | Итог |
| --- | --- | --- |
| CLI `stable` / `paired` / `open_start` | прежние сводки пересечений и границ | **PASS** |
| CLI `late_log` | `attributed_late_log` с `log_delay_ms=36`, `unpaired_removals=0`, `attributed_absence_ms=0`, `untimed_intervals=[{0, 7200}]`, пустая граница возврата, клиентские попытки в `unmeasured` | **PASS** |
| `outside_delay` (>100 мс), `competing_write`, `changed_again`, `last_read` | поздняя запись остаётся `unattributed` | **PASS (4/4)** |
| `test_route_observations_link_fresh_fallback_to_its_failed_service_probe` | связка свежего `fallback` с неудачной штатной пробой (фаза, вид, начало/конец) | **PASS** |
| `test_failure_closes_gate_before_fallback` (probe, worker, budget, apply) | `gate → снятие маршрута → stop`; `fallback`/`blocked` | **PASS (4/4)** |

**`LATE_LOG_REPLAY=PASS`**, **`OVERLAP_REPLAY=PASS`**, **`BOUNDARY_REPLAY=PASS`**,
**`FALLBACK_REPLAY=PASS`**. Первого расходящегося результата не было.

## B. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `active` (`youtube_transport_ok`) на 68.7 с от старта попытки |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 568 мс; CDN — `204`, 201 мс |
| **Первое чтение наблюдателя** | **`−7 950.8` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## C. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | **9** / 10 | 1 (`curl_exit_28_tls`) | 350.553 / 224.545 | 388.784 / 255.893 | 133.57 | 8 |
| `hostfakesplit_md5` | 20 + 20 | **18 / 15** | 7 (`curl_exit_28_tls`) | 502.255 / 170.299 | 598.032 / 238.378 | 276.32 | 3 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 354.002 / 231.888 | 409.877 / 255.174 | 133.58 | 8 |

Канал в этом окне был нестабилен: 1 таймаут в `off-before`, 7 в активной серии (5 CDN + 2 страницы) —
все вне интервалов отсутствия правила. Контрольная серия после окна прошла с первой попытки,
дрейф `p50` `off-after` относительно `off-before`: страница 0.97 %, CDN 3.17 % (по успешным
ответам). Объёмы: `off-before` — 515 223 байта страницы (9 × 57 247); активная серия —
1 030 446 байт (18 × 57 247); CDN — 0 байт (`204`).

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.829 / 2.101 | 175.040 / 204.101 | 95.134 / 120.743 | 76.287 / 80.961 |
| `off-before` | CDN | 0.865 / 4.641 | 172.901 / 202.952 | 49.922 / 52.460 | 0.089 / 0.167 |
| `hostfakesplit_md5` | страница | 2.041 / 5.143 | 140.505 / 389.977 | 346.412 / 367.690 | 56.166 / 76.244 |
| `hostfakesplit_md5` | CDN | 0.664 / 3.240 | 124.675 / 190.134 | 47.127 / 54.762 | 0.096 / 1.254 |
| `off-after` | страница | 2.183 / 6.547 | 177.288 / 194.684 | 95.385 / 152.233 | 75.795 / 80.892 |
| `off-after` | CDN | 1.137 / 4.028 | 178.777 / 203.042 | 51.231 / 55.339 | 0.092 / 1.615 |

### Таймауты клиента

| Серия | Цель | Попытка | Код | Интервал в серии, с |
| --- | --- | --- | --- | --- |
| `off-before` | страница | — | `curl_exit_28_tls` | (контроль; вне серии) |
| активная | страница | 1 | `curl_exit_28_tls` | 0.0 — 3.0 |
| активная | CDN | 5 | `curl_exit_28_tls` | 63.0 — 66.1 |
| активная | CDN | 9 | `curl_exit_28_tls` | 119.0 — 122.0 |
| активная | страница | 13 | `curl_exit_28_tls` | 168.0 — 171.1 |
| активная | CDN | 14 | `curl_exit_28_tls` | 189.0 — 192.0 |
| активная | CDN | 18 | `curl_exit_28_tls` | 245.0 — 248.0 |
| активная | CDN | 20 | `curl_exit_28_tls` | 273.0 — 276.0 |

Ни один таймаут не попал в интервалы отсутствия (`93.975–114.299`, `136.423–158.178`,
`195.068–216.854` с) и не пришёлся на границы.

## D. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.38 | `active` | 43 / 3 996 | 43 |
| 2 (фон после, +4.70 с) | −3.67 | `active` | 43 / 3 996 | 43 |
| 3 (до серии) | −0.39 | `active` | 43 / 3 996 | 43 |
| 4 (после серии, +277.57 с) | +277.57 | **`active`** (`youtube_transport_ok`) | 888 / 92 631 | 888 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`**: фон `0/0/0/0/0`, серия `rule_packets +845`, `packet_ids +845`, `rule_bytes +88635`, сбросы `0` |
| `--continuity` | **`CONTINUOUS`**: 278 чтений, `packet_ids +843`, последнее чтение слушателя `+276 964` мс, сбросы `0` |
| `QUEUE_READER` | 300 чтений за 300 с, во всех `listener`; потерь нет |
| Четвёртый снимок | `+1.54` с после конца серии, `active` (`youtube_transport_ok`) → **`RECONCILE=NOT_OBSERVED`** |

Правило отсутствовало в сэмплах → **`PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`**.

## E. Журнал, атрибуция и длительность отсутствия

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 309.2 с |
| Строк службы между первым и последним чтениями | **136** (`service_rows=136`) |
| Записей применения Xray | **6** (`writes=6`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |
| `fallback` / `probe_failed` в серии | **0** (проверено отдельным запросом) |

Наблюдатель: 45 событий (32 `active_with_rule`, 6 `sample`, 6 `route_reconcile`, `end`), строк
`fallback` нет. Шесть изменений правила — три полные пары, все **`attributed`** (метки от старта
серии):

| № | Событие | Наблюдение, мс | Запись, мс | `source` | `method` |
| --- | --- | --- | --- | --- | --- |
| 1 | правило исчезло | +93 993.2 | +93 975.2 | `daemon_rebuild` | `api` |
| 2 | правило вернулось | +114 331.2 | +114 299.2 | `zapret2_route` | `api` |
| 3 | правило исчезло | +136 495.2 | +136 423.2 | `daemon_rebuild` | `api` |
| 4 | правило вернулось | +158 221.2 | +158 178.2 | `zapret2_route` | `api` |
| 5 | правило исчезло | +195 133.2 | +195 068.2 | `daemon_rebuild` | `api` |
| 6 | правило вернулось | +216 878.2 | +216 854.2 | `zapret2_route` | `api` |

`attributed_late_log`, `unattributed`, `ambiguous`, `no_rule_changes`, `inconclusive` и
`BLOCKED_READ` не возникали.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **276 034** |
| `attributed_absence_ms` | **63 865** (**23.14 %**) |
| `attributed_intervals` | `93 975–114 299` (20 324 мс), `136 423–158 178` (21 755 мс), `195 068–216 854` (21 786 мс) |
| `untimed_intervals` | нет (все пары с точными метками) |
| `unpaired_removals` | **0** |
| `absent_at_first_read` | **false** |
| Подтверждённые границы | исчезновения — `+93 975`, `+136 423`, `+195 068` мс; возвраты — `+114 299`, `+158 178`, `+216 854` мс |

## F. `SERVICE_PROBE_FALLBACK` и `LATE_LOG_LIVE`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED**: `fallback`/`probe_failed` в полной серии нет; четвёртый снимок `active`; слушатель не терялся |
| `FALLBACK_REPLAY` | **PASS** (контракты: изолированная связка «свежий `fallback` ↔ проба» и 4 варианта контроллера) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED**: все 6 записей применения точные, ни одна не залогирована после чтения |

Живого звена «проба → снятие правила → `fallback` → потеря слушателя» и живого случая запоздавшей
записи в этом окне не возникло; обе ветки подтверждены только изолированными контрактами фазы A
(36 мс в сценарии `late_log`, связка пробы в `test_route_observations_link_fresh_fallback...`).

## G. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **observed** |
| `intersecting_requests` | **9** (страница 6, CDN 3 — все успешны) |
| `crossing_requests` | **0** |
| Измеренных пар | **3** |
| Исчезновения без совпавшей пары | **0** |
| `untimed_intervals` | нет, поэтому `unmeasured` = 0 |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | **6 / 6 / 0** | **3 / 3 / 0** |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | 14 / 12 / 2 | 17 / 12 / 5 |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

| Граница | Страница (попытки/успех/TLS) | CDN (попытки/успех/TLS) | Итог |
| --- | --- | --- | --- |
| `withdrawal` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |
| `restoration` | 0 / 0 / 0 | 0 / 0 / 0 | **NOT_OBSERVED** |

Все 9 попаданий внутрь интервалов — по три на каждый интервал (страница + CDN + страница) — и все
успешны. Ни один запрос не пересёк границу: запросы-попадания целиком внутри интервалов, соседние —
вне их; границы пришлись между запросами 7-секундной сетки.

## H. Сравнение с `off`

Сравнение вернуло `PARTIAL` (неполные серии: `off-before` страница 9/10, активная 18/20 и 15/20),
`delta_ms` не рассчитывалась: **`LATENCY=UNCOMPARABLE`**. Для справки по успешным ответам: `off` —
страница `p50 350.6` / CDN `224.5` мс; активная серия — `p50 502.3` / CDN `170.3` мс.

## I. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 15.9 с |
| `PATH_HOSTFAKESPLIT_MD5` | **UNCONFIRMED** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_RULE_ABSENT_AT_SAMPLE** (первое отсутствие `+93 994` мс) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **attributed** (6/6) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `SERIES_EXPOSURE` | **observed** (63 865 мс, 23.14 %, 3 пары, `unpaired_removals=0`) |
| `REQUEST_OVERLAP` | **observed** (`intersecting_requests=9`, `crossing_requests=0`) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** для обеих границ |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `LATENCY` | **UNCOMPARABLE** (страница 18/20, CDN 15/20; сравнение `PARTIAL`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## J. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0, HTTPS-проверка
выключена. `nft -j list table inet xgw_guard` — только `forward/output/pass/transit`; таблица ядра
пуста; панель отвечает `200`; прямой контрольный HTTPS — страница `200` (57 247 байт, 0.39 с),
CDN `204` (0.21 с); служба `HEALTHY`, `xgw 0.2.0`; поля служб до и после окна совпали, смены
поколения sing-box в окне не было.

## Первое расхождение

1. **Запоздавших записей в окне не было**: все шесть изменений правила получили точную привязку
   (`attributed`), `LATE_LOG_LIVE=NOT_OBSERVED`. Ветка `attributed_late_log` проверена только
   контрактом фазы A (задержка 36 мс, `untimed_intervals`, `unmeasured`).
2. **Естественного `fallback` не было**: `SERVICE_PROBE_FALLBACK=NOT_OBSERVED`;
   `FALLBACK_REPLAY=PASS` получен по изолированным контрактам (связка пробы и порядок контроллера),
   живого звена в окне нет.
3. **Деградация канала**: 7 таймаутов TLS в активной серии и 1 в `off-before` — сравнение `PARTIAL`,
   `LATENCY=UNCOMPARABLE`, хотя контроли параллельны (дрейф 0.97 % / 3.17 %).
4. **Отсутствие правила длилось 63.9 с (23.14 %) — максимум за серию окон**; все 9 запросов внутри
   интервалов успешны, границы не пересечены (7-секундная сетка пришлась между краями).

## Остаток

- Поймать в живом окне запоздавшую запись (≤100 мс между чтением и логом) и естественный
  `fallback`, чтобы опубликовать `LATE_LOG_LIVE=OBSERVED` и заполнить `SERVICE_PROBE_FALLBACK`.
- Проверить, не возрастает ли число таймаутов при длинных интервалах отсутствия правила; в этом
  окне таймауты пришлись вне интервалов.
- Полная серия 40/40 без таймаутов — для штатного сравнения с `off`.

## Итог

Окно выполнено: контракты прошли (`OVERLAP_REPLAY`, `LATE_LOG_REPLAY`, `BOUNDARY_REPLAY`,
`FALLBACK_REPLAY` — все PASS), наблюдатель стартовал до фоновых снимков, первое чтение (`−7.95` с)
показывало правило. Допуск — 68.7 с; счётчики дали `+845` пакетов и `+88 635` байт при нулевом фоне;
очередь непрерывна. Журнал прочитан доверенно (`service_rows=136`, `writes=6`), все 6 изменений
правила точно атрибутированы (`daemon_rebuild/api` → `zapret2_route/api`, три пары); подтверждённое
отсутствие — **63 865 мс (23.14 %)**, `unpaired_removals=0`, `untimed_intervals` пуст.
`REQUEST_OVERLAP=observed`: 9 попаданий внутрь интервалов (все успешны), границы не пересечены —
`REQUEST_BOUNDARIES` обе `NOT_OBSERVED`. `SERVICE_PROBE_FALLBACK=NOT_OBSERVED`,
`LATE_LOG_LIVE=NOT_OBSERVED`; `LATENCY=UNCOMPARABLE` из-за семи таймаутов TLS; исходное состояние
возвращено, шлюз `HEALTHY`, поля служб совпали.
