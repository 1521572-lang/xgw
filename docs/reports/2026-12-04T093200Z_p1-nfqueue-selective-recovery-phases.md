# ThinkCentre · этапы возврата правила Selective после перестройки

Окно по карточке этапов возврата: наблюдатель применённой конфигурации запускается до фоновых
снимков, затем `off` → `hostfakesplit_md5` → `off`, три серии (10 + 20 + 20 запросов на цель),
чтение NFQUEUE с шагом 1 с, четыре снимка счётчиков, полная выборка журнала `xgw.service` и разбор
границ. Сквозные контракты фазы A прошли: **`RECOVERY_PHASES_REPLAY=PASS`**, **`LATE_LOG_REPLAY=PASS`**,
**`OVERLAP_REPLAY=PASS`**, **`BOUNDARY_REPLAY=PASS`**, **`FALLBACK_REPLAY=PASS`**. В рабочем окне
**естественных перестроек конфигурации не было**: за 273-секундную серию ноль записей применения
Xray, правило присутствовало во всех 43 сэмплах, четвёртый снимок `active`. Поэтому
**`RECOVERY_PHASES=NOT_OBSERVED`** (пар нет) и **`SERVICE_PROBE_FALLBACK=NOT_OBSERVED`**; зато путь
профиля в этом окне **подтверждён** (`PASS`): счётчики `+1209`, очередь непрерывна. Единственный
таймаут TLS на CDN не дал штатному сравнению выдать дельты — `LATENCY=UNCOMPARABLE`. Исходное
состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-RECOVERY-PHASES-THINKCENTRE-2026-12-04`, `7c3d8ff6f260fe3c0fff62201c3aa5fbaed1cf80` |
| Кандидат | `18d346b4ff1943d97f7160e9b29d74d5d347e394` |
| Родитель | `19026f440a1989603e65489fa6b6e16d1b038125` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `e86d6d90e36805fdde565a00906428d8668330670c9047ebad7e24713961037d` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-04T09:17Z — 09:29Z |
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
| `FALLBACK_REPLAY` | **PASS** (контракты) |
| `LATE_LOG_REPLAY` | **PASS** |
| `RECOVERY_PHASES_REPLAY` | **PASS** (сценарий `paired` и пустой список в `late_log`) |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH** (A1 и A2) |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** (`ROUTE_PRESENT_AT_SAMPLES`, дельты `+1209` / `+1209`, очередь непрерывна, 4-й снимок `active`) |
| `QUEUE_READER` | **COMPLETE** (300 чтений с шагом 1 с, все `listener`) |
| `QUEUE_CONTINUITY` | **CONTINUOUS** (275 чтений, `packet_ids +1209`, сбросы `0`) |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (43 сэмпла; изменений правила нет) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** (естественного `fallback` нет) |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=53`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (пар нет; контракт `RECOVERY_PHASES_REPLAY` пройден) |
| `SERIES_EXPOSURE` | **observed**: `series_ms=273222`, `attributed_absence_ms=0` (**0.00 %**), пар нет, `unpaired_removals=0`, `absent_at_first_read=false` |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`; все попытки `outside`: страница 20/20, CDN 20/19/1) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** для обеих границ |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active` через +1.09 с после серии) |
| `LATENCY` | **UNCOMPARABLE** (CDN 19/20: один TLS-timeout; сравнение `PARTIAL`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** (набор активных служб не менялся) |

## A. Закрепление и контракты

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`); импорт `refs/heads/test/nfqueue-selective-recovery-phases-20261204` → `18d346b4` |
| Кандидат / родитель | `18d346b4` / `19026f44` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 6/6: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py`, `net/nft.py`, `apply/applier.py` побайтно совпали |
| `CONTRACTS` | 168 passed за 12.47 с (23 кейса `test_desync_route_evidence.py`) |

Контракты карточки (все прошли):

| Кейс | Ожидание | Итог |
| --- | --- | --- |
| `RECOVERY_PHASES_REPLAY` (сценарий `paired`) | для полной атрибутированной пары `withdrawal_ms=2000`, `restoration_ms=7000`, фазы `route_reconcile_ms=2300`, `probe_inbound_ms=4000`, `active_ms=7300`, успешная проба страницы `5000–5400`; старая запись CDN и устаревший снимок подготовки не попадают в сводку | **PASS** |
| `RECOVERY_PHASES_REPLAY` (сценарий `late_log`) | список точных пар для разбора фаз пуст (`state=not_observed`, `pairs=[]`) | **PASS** |
| `LATE_LOG_REPLAY` | сценарий 36 мс + 4 отклоняющих кейса | **PASS** |
| `OVERLAP_REPLAY` / `BOUNDARY_REPLAY` | 4 CLI-сценария / контракт границ | **PASS** |
| `FALLBACK_REPLAY` | связка «`fallback` ↔ проба» + контроллер 4/4 | **PASS** |

## B. Допуск профиля и первое чтение

| Признак | Значение |
| --- | --- |
| Попыток допуска | 1 |
| История | `active` (`youtube_transport_ok`) на 52.0 с от старта попытки |
| Свежесть и политика | `fresh`, `policy_matched`, выбранный = применённый = `hostfakesplit_md5` |
| Очередь | `200`, владелец и ревизия совпали |
| Штатная проба | страница — `200`, 57 247 байт, 597 мс; CDN — `204`, 410 мс |
| **Первое чтение наблюдателя** | **`−8 648.2` мс** от старта серии, правило **присутствует** (`client_rule=true`, `state=active`) |

## C. Клиентские серии

| Серия | Запросов (страница + CDN) | Успешно | Ошибки | `p50` страница / CDN, мс | `p95` страница / CDN, мс | Длительность, с | Стартовая задержка, мс |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off-before` | 10 + 10 | 10 / 10 | 0 | 377.141 / 218.867 | 460.115 / 239.936 | 133.60 | 3 |
| `hostfakesplit_md5` | 20 + 20 | 20 / 19 | 1 (`curl_exit_28_tls`) | 531.169 / 178.969 | 805.162 / 284.703 | 273.63 | 6 |
| `off-after` | 10 + 10 | 10 / 10 | 0 | 336.333 / 226.165 | 435.394 / 290.846 | 133.69 | 3 |

Объёмы: `off-before` — 572 470 байт страницы (10 × 57 247); активная серия — 1 144 940 байт
(20 × 57 247); CDN — 0 байт (`204`). Контрольная серия после окна прошла с первой попытки; дрейф
`p50` между половинами `off`: страница 10.8 %, CDN 3.2 %.

### Разбивка по фазам (`p50` / `p95`, мс)

| Серия | Цель | `connect` | `tls` | `after_tls_to_first_byte` | `body` |
| --- | --- | --- | --- | --- | --- |
| `off-before` | страница | 0.950 / 5.905 | 184.209 / 283.630 | 99.153 / 133.885 | 75.882 / 82.650 |
| `off-before` | CDN | 1.114 / 4.683 | 167.228 / 184.324 | 50.350 / 56.929 | 0.089 / 0.185 |
| `hostfakesplit_md5` | страница | 0.877 / 2.588 | 135.097 / 262.806 | 350.519 / 389.906 | 47.743 / 130.829 |
| `hostfakesplit_md5` | CDN | 1.022 / 4.357 | 132.031 / 236.622 | 46.679 / 53.493 | 0.098 / 1.439 |
| `off-after` | страница | 0.758 / 1.269 | 166.760 / 223.674 | 89.187 / 176.868 | 75.853 / 78.245 |
| `off-after` | CDN | 1.071 / 7.467 | 171.978 / 239.582 | 50.425 / 55.453 | 0.090 / 0.219 |

### Таймауты клиента

| Серия | Цель | Попытка | Код | Интервал в серии, с |
| --- | --- | --- | --- | --- |
| `hostfakesplit_md5` | CDN | 7 | `curl_exit_28_tls` | 91.0 — 94.0 |

Интервалов отсутствия правила в этом окне не было — таймаут вне любых границ.

## D. Счётчики, очередь и путь профиля

| Снимок | Смещение от старта серии, с | Состояние | Правило, пакеты / байты | ID ядра |
| --- | --- | --- | --- | --- |
| 1 (фон до) | −8.88 | `active` | 43 / 3 964 | 43 |
| 2 (фон после, +4.73 с) | −4.15 | `active` | 43 / 3 964 | 43 |
| 3 (до серии) | −0.51 | `active` | 43 / 3 964 | 43 |
| 4 (после серии, +274.31 с) | +274.31 | **`active`** (`youtube_transport_ok`) | 1 252 / 108 708 | 1 252 |

| Проверка | Значение |
| --- | --- |
| `--profile-path` | **`COUNTERS_OBSERVED`**: фон `0/0/0/0/0`, серия `rule_packets +1209`, `packet_ids +1209`, `rule_bytes +104744`, сбросы `0` |
| `--continuity` | **`CONTINUOUS`**: 275 чтений, `packet_ids +1209`, последнее чтение слушателя `+273 324` мс, сбросы `0` |
| `QUEUE_READER` | 300 чтений за 300 с, во всех `listener` |
| Четвёртый снимок | `+1.09` с после конца серии, `active` (`youtube_transport_ok`) → **`RECONCILE=NOT_OBSERVED`** |

Правило присутствовало во всех сэмплах, поэтому **`PATH_HOSTFAKESPLIT_MD5=PASS`**.

## E. Журнал, атрибуция и длительность отсутствия

| Признак | Значение |
| --- | --- |
| Команда журнала | `journalctl --boot --since=@начало --until=@конец --lines=5000 --output=json --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID _SYSTEMD_UNIT=xgw.service _UID=0` |
| Окно выборки | 310.2 с |
| Строк службы между первым и последним чтениями | **53** (`service_rows=53`) |
| Записей применения Xray | **0** (`writes=0`) |
| Ошибки чтения | нет: код 0, stderr пуст, лимит строк не достигнут |
| `fallback` / `probe_failed` в серии | **0** (проверено отдельным запросом) |

Наблюдатель: 48 событий (43 `active_with_rule`, 2 `sample`, 2 `route_reconcile`, `end`), изменений
правила нет. Помощник: `state=no_rule_changes`, `changes=[]` — **`WRITE_ATTRIBUTION=no_rule_changes`**;
`attributed_late_log`, `unattributed`, `ambiguous` и `BLOCKED_READ` не возникали.

| `SERIES_EXPOSURE` | Значение |
| --- | --- |
| `state` | **observed** |
| `series_ms` | **273 222** |
| `attributed_absence_ms` | **0** (пар нет) |
| `attributed_intervals` / `untimed_intervals` | нет |
| `unpaired_removals` | **0** |
| `absent_at_first_read` | **false** |

## F. `RECOVERY_PHASES`

| Поле | Значение |
| --- | --- |
| Состояние | **NOT_OBSERVED** |
| `pairs` | `[]` |
| Полнота серии | полная: наблюдатель 300 с покрыл серию (первое чтение `−8.65` с, последнее `+291` с) |
| `route_reconcile` / `probe_inbound` / `nfqueue` / `active` | недоступны — переходов не было |
| Время штатных проб страницы/CDN внутри пар | недоступно |
| Задержка от снятия до первого этапа; промежуток «конец пробы → возврат» | недоступны |
| `RECOVERY_PHASES_REPLAY` | **PASS** (изолированные сценарии) |

Естественных перестроек в окне не было (0 записей применения за 273 с), поэтому измерять этапы
возврата было не на чем; поля не заполнялись предположениями. Контракт `paired` подтвердил расчёт
фаз (`route_reconcile`, `probe_inbound`, `active`, проба страницы внутри пары) и отсев старой
записи CDN и устаревшего снимка подготовки; контракт `late_log` — пустой список пар.

## G. `SERVICE_PROBE_FALLBACK` и `LATE_LOG_LIVE`

| Поле | Значение |
| --- | --- |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED**: `fallback`/`probe_failed` в полной серии нет; 4-й снимок `active`; слушатель не терялся |
| `LATE_LOG_LIVE` | **NOT_OBSERVED**: записей применения в интервале нет |
| `FALLBACK_REPLAY` | **PASS** (контракты: связка пробы и порядок контроллера) |

## H. `REQUEST_OVERLAP` и `REQUEST_BOUNDARIES`

| Поле | Значение |
| --- | --- |
| `overlap_state` | **not_observed** |
| `intersecting_requests` | **0** |
| `overlap_reason` | **`no_attributed_intervals`** |
| Измеренных пар | **0** |
| `untimed_intervals` | нет → `unmeasured` = 0 |

| Группа | Страница: попыток / успехов / TLS-таймаутов | CDN: попыток / успехов / TLS-таймаутов |
| --- | --- | --- |
| `inside` | 0 / 0 / 0 | 0 / 0 / 0 |
| `overlap` | 0 / 0 / 0 | 0 / 0 / 0 |
| `outside` | **20 / 20 / 0** | **20 / 19 / 1** |
| `unmeasured` | 0 / 0 / 0 | 0 / 0 / 0 |

Пересечений границ нет: `boundary_crossings.withdrawal` и `restoration` — по нулям для обеих целей;
`REQUEST_BOUNDARIES` — `NOT_OBSERVED` для обеих границ.

## I. Сравнение с `off`

Сравнение вернуло `PARTIAL` (активная серия неполная: CDN 19/20), `delta_ms` не рассчитывалась:
**`LATENCY=UNCOMPARABLE`**. Для справки по успешным ответам: `off` — страница `p50 377.1` / CDN
`218.9` мс; активная серия — `p50 531.2` / CDN `179.0` мс; дрейф половин `off` 10.8 % / 3.2 %.

## J. Исходы

| Поле | Итог |
| --- | --- |
| `WINDOW` | **COMPLETED** |
| `PATH_OFF` | **CONFIRMED_NO_PATH**: A1 и A2 — `fresh` `off`, политика совпала, цепочки `zapret2_queue` нет, таблица ядра без слушателя, `no_listener`; A2 — 28.3 с |
| `PATH_HOSTFAKESPLIT_MD5` | **PASS** |
| `QUEUE_READER` | **COMPLETE** |
| `QUEUE_CONTINUITY` | **CONTINUOUS** |
| `ROUTE_OBSERVATION` | **ROUTE_PRESENT_AT_SAMPLES** (43 сэмпла) |
| `SERVICE_PROBE_FALLBACK` | **NOT_OBSERVED** |
| `WRITE_ATTRIBUTION` | **no_rule_changes** (`service_rows=53`, `writes=0`) |
| `LATE_LOG_LIVE` | **NOT_OBSERVED** |
| `RECOVERY_PHASES` | **NOT_OBSERVED** (контракт `RECOVERY_PHASES_REPLAY=PASS`) |
| `SERIES_EXPOSURE` | **observed** (0 мс, 0 %, пар нет) |
| `REQUEST_OVERLAP` | **NOT_OBSERVED** (`no_attributed_intervals`) |
| `REQUEST_BOUNDARIES` | **NOT_OBSERVED** |
| `RECONCILE` | **NOT_OBSERVED** (4-й снимок `active`) |
| `LATENCY` | **UNCOMPARABLE** (CDN 19/20; сравнение `PARTIAL`) |
| `COMPARE_PROFILES` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

Замеры относятся ко времени ответа клиента; время обработки пакетов в ядре отдельно не измеряется.

## K. Возврат настроек и состояние шлюза

После окна: панель `off/off`, `fresh`, политика совпала, выбранный профиль `hostfakesplit_md5`,
ключ конфигурации совпал с исходным (значение не публикуется), доменов 10, проб 0, HTTPS-проверка
выключена. `nft -j list table inet xgw_guard` — только `forward/output/pass/transit`; таблица ядра
пуста; панель отвечает `200`; прямой контрольный HTTPS — страница `200` (57 247 байт, 0.39 с),
CDN `204` (0.21 с); служба `HEALTHY`, `xgw 0.2.0`; поля служб до и после окна совпали, смены
поколения sing-box в окне не было.

## Первое расхождение

1. **Естественных перестроек в окне не было** (0 записей применения за 273 с) — этапы возврата
   измерить не удалось: `RECOVERY_PHASES=NOT_OBSERVED`, `SERVICE_PROBE_FALLBACK=NOT_OBSERVED`,
   `LATE_LOG_LIVE=NOT_OBSERVED`, `SERIES_EXPOSURE` = 0 мс. Все эти ветки подтверждены только
   изолированными контрактами фазы A.
2. **Путь профиля впервые за несколько окон подтверждён без оговорок**: `ROUTE_PRESENT_AT_SAMPLES`,
   дельты `+1209` пакетов и `+1209` ID при нулевом фоне, очередь непрерывна, 4-й снимок `active`.
3. **Один таймаут TLS на CDN** (91.0–94.0 с) сделал активную серию неполной — `LATENCY=UNCOMPARABLE`,
   хотя контроли параллельны и сопоставимы по CDN (3.2 %); дрейф страницы между половинами `off`
   в этом окне 10.8 %.
4. **Страница в активной серии медленнее контроля** (`p50 531` против `377/336` мс) — разница
   устойчива для режима Selective в этих окнах, но штатная дельта не рассчитывалась из-за неполной
   серии.

## Остаток

- Дождаться окна с естественными перестройками, чтобы получить `RECOVERY_PHASES=OBSERVED`
  (этапы `route_reconcile`, `probe_inbound`, `nfqueue`, `active`, времена штатных проб внутри пар)
  и заполнить `SERVICE_PROBE_FALLBACK`/`LATE_LOG_LIVE` живыми данными.
- Полная серия 40/40 без таймаутов TLS — для штатного сравнения `hostfakesplit_md5` с `off`.

## Итог

Окно выполнено: контракты прошли (`RECOVERY_PHASES_REPLAY`, `LATE_LOG_REPLAY`, `OVERLAP_REPLAY`,
`BOUNDARY_REPLAY`, `FALLBACK_REPLAY` — все PASS). Наблюдатель стартовал до фоновых снимков, первое
чтение (`−8.65` с) показывало правило; допуск — 52.0 с; счётчики дали `+1209` пакетов и `+104 744`
байта при нулевом фоне; очередь непрерывна, путь профиля **PASS**. За окно не было ни одной записи
применения Xray (`service_rows=53`, `writes=0`) — правило стабильно, `RECOVERY_PHASES=NOT_OBSERVED`
(0 пар), `SERIES_EXPOSURE` = 0 мс, `REQUEST_OVERLAP`/`REQUEST_BOUNDARIES` — `NOT_OBSERVED`;
`SERVICE_PROBE_FALLBACK` и `LATE_LOG_LIVE` — `NOT_OBSERVED`. Единственный таймаут TLS на CDN дал
`LATENCY=UNCOMPARABLE`; исходное состояние возвращено, шлюз `HEALTHY`, поля служб совпали.
