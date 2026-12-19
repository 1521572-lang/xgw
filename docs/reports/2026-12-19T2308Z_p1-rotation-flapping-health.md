# ThinkCentre · P1 · Диагностика колебаний здоровья после восстановления ротации

Выполнено только чтение и наблюдение. Подтверждено, что прежняя причина
`xray_restart_required` устранена, а колебания здоровья связаны с повторными отказами
одного участника и последующей плановой рейтинговой перестановкой, а не с подготовкой
поколения Xray. В окне наблюдения **22:55:27–23:04:01 UTC** (8 мин 34 с) состояние
непрерывно оставалось свежим `HEALTHY`; до 22:57:45 активны M1–M5, затем M3 заменён
плановой рейтинговой перестановкой на нового участника M6; с 22:58:26 все 5 участников
измерены и живы. Стабильный период с полностью измеренным составом до останова —
**5 мин 35 с**, отказов в окне наблюдения нет; итоговая сверка в **23:06:37 UTC** — свежий
**`HEALTHY`** (`alive=5`, `dead=0`, `unmeasured=0`, `blocked_by=[]`). Итог наблюдения —
**`OBSERVATION=PASS`**; **`WD_CYCLES=35`** (дельта `sequence` 168→203);
**`ROTATION_DELTA`**: `build_started +16`, `build_finished +13`, `build_discarded +3`,
`generation_prepare_failed +0`, `generation_changed +0`, `rotation_committed +0`,
`rotation_apply +0` (при этом в журнале — 12 API-применений профиля обхода и одна
рейтинговая перестановка M3→M6, не попавшие в счётчики `rotation_*`).
**`MEMBER_PATTERN`**: сброс возраста + новый участник. **`HOST_HTTPS=PASS`**,
**`HOST_READINESS=PASS`**, **`WORKING_UPDATE=READY`**, **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-flapping-health-2026-12-19` |
| SHA ТЗ наблюдения | `20357d0b5b6213290b03813d468fa56f131ab973` |
| Уточнённый предыдущий отчёт | `b7e3a171f42a4797e7c0827fd04ccd147dbd3a57` — `2026-12-19T2243Z_p1-xray-health-recovery-window-approval.md` |
| Первичная версия отчёта, уточнённая указанным коммитом | `6e11d7ef68ae36cf5cacaaeef92fcc798dce90ba` |
| ТЗ восстановления D–E | `44a21569cf6d150867862b4f5737920ed4531792` |
| Согласование и приёмка восстановления | `c010853c466290eb411304bf69da67814eb64c4d` / `8b5b2f5dcc20c8db25d237b91be50fed17462f72` |
| Действующее ТЗ установки | `dd484753ce3036d98750ca8ee832b25af2a66e8f` |
| Кандидат | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` — совпал (`candidate^`) |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| ТЗ бандла | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| Ветка бандла | `refs/heads/codex/gui-search-return-focus-release-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` |
| SHA-256 candidate.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 списка изменений | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 210 773 байта, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Фактические интервалы | `filters.rotate_after_min=15` (15 мин), `watchdog.interval_s=20` (20 с), `probe.interval=30s` (30 с) |
| Эталон исходников рабочей базы | те же значения по умолчанию: `rotate_after_min=15`, `watchdog.interval_s=20`, `probe.interval=30s` — фактические настройки совпали с базой |
| Процесс демона | `xgw.service` активен со штатным entrypoint (Python 3.12), `MainPID`/`InvocationID`/время запуска не менялись за наблюдение; `NRestarts=0`; установленное дерево — `BASELINE` 631/631, юниты 10/6, `systemd` 5/5 |
| Окно наблюдения | начало 2026-12-19 22:55:27 UTC, останов 23:04:01 UTC (8 мин 34 с; ранний останов после подтверждения стабилизации); итоговая сверка 23:06:37 UTC |
| Хост / ОС | Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, Python 3.12.3; Xray `26.11.9`, sing-box `1.14.9`, активное поколение sing-box — `blue` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка наблюдения `20357d0b…` закреплена; подтверждена цепочка к уточнённому отчёту `b7e3a171…`, ТЗ восстановления `44a21569…`, согласованию `c010853c…`, приёмке `8b5b2f5d…`, рабочему ТЗ `dd484753…`, ТЗ бандла `e6354572…`; повторно закреплены исходники по A прежнего ТЗ: `bundle verify`, `list-heads` = кандидат, `candidate^` = родитель, SHA-256 списка изменений, `candidate.tar`, `baseline.tar`, `release.tar.gz`; `pin_dir` и распакованные `candidate`/`baseline` сохранены |
| `OBSERVATION` | **PASS** | наблюдение 22:55:27–23:04:01 UTC: 15 завершённых снимков (`JSONL`), 14 — `HEALTHY` 5/0/0, один — `HEALTHY` 4/0/1 в момент замены M3→M6; 22:55:09–22:57:45 состав M1–M5 жив; 22:57:44 рейтинговая замена M3→M6; с 22:58:26 M1,M2,M6,M4,M5 измерены и живы; непрерывный `HEALTHY` без переходов в `DEGRADED` с 22:52:28 UTC до останова; стабильный полностью измеренный период до останова — **5 мин 35 с** (22:58:26–23:04:01), что больше прежних двухминутных восстановлений; итог 23:06:37 UTC — свежий `HEALTHY`, 5/0/0, `blocked_by=[]` |
| `WD_CYCLES` | **35** | дельта `sequence` 168→203 (22:56:56–23:04:25 UTC; `watchdog-step.json`, интервал 20 с); за окно наблюдения — 15 завершённых снимков JSONL и 0 смен состояния `HEALTHY↔DEGRADED`; `watchdog.phase` в снимках — `complete`; `watchdog_error` нет |
| `ROTATION_DELTA` | **build_started +16, build_finished +13, build_discarded +3; generation_prepare_failed +0; generation_changed +0; rotation_committed +0; rotation_apply +0** | стартовый сбор: 666 записей, `outside_records=1`; конечный: 1484 записи, `outside_records=0`; старт: `build_started=8`, `build_finished=7`, `build_discarded=1`, `generation_changed=1`, `rotation_committed=2`, `rotation_apply.api=2`; конец: `build_started=24`, `build_finished=20`, `build_discarded=4`, `generation_changed=1`, `rotation_committed=2`, `rotation_apply.api=2`; все `generation_prepare_failures=0`, включая `xray_restart_required=0`; при этом в журнале окна — 12 `xray_config_write`, 12 `apply: профиль обхода`, 1 `rotation: в работу`, 0 `rotation: замена участников`, 0 `apply: замена участника`; новые замены/применения профиля не отражены в `rotation_committed`/`rotation_apply` |
| `MEMBER_PATTERN` | **сброс возраста + новый участник** | до окна тот же M3 дважды отказывал после `HEALTHY`: 22:36:35–22:40:30 (~3 мин 55 с) и 22:43:26–22:52:28 (~9 мин 02 с), оба раза `TIMEOUT`; непрерывный отказ был меньше порога 15 мин, пригодные запасные имелись (не менее 26 запасных, не менее 21 пути), замены M3 по порогу не произошло, `dead_since` сбрасывался успешным измерением (возврат `HEALTHY` без замены; `rotation_committed=2`, `rotation_apply.api=2` не менялись). В окне наблюдения M3 заменён плановой рейтинговой перестановкой (22:56:55 решение, 22:57:44 API-применение) на нового M6; исходный вердикт запасного M6 — `OK`, скан свежий (~51 с до применения), первая проба M6 успешна (`alive` к 22:58:26); после замены отказов не было |
| `HOST_HTTPS` | **PASS** | HTTPS через штатный прокси: `install_code_live.https` — `HTTPS 200 BYTES 57620`, `--probe-window` — `https=confirmed` (в начале и в конце); обычный клиентский HTTPS с атрибуцией маршрута (`vpn_control --live --route`): `http_in` — 200, получено 326→314 байт, `accepted_route.state=observed`, группа `xray`; пинованный Xray-путь — 200, 294→320 байт, `accepted_route.state=observed`, `matches_pinned_outbound=true`, счётчики outbound выросли, `exit_matches_http_in=true`; путь `sing-box` недоступен (`no_applied_member`, 0 участников) — ожидаемо для текущего состава; захват `on`/`lan=true`/`connected`/`loaded=true`, `blocked=false`, `mismatch=""`, `fail_mode=closed`, сохранён до и после |
| `HOST_READINESS` | **PASS** | снимок 23:06:37 UTC свежий (`age=0,5 с`), `HEALTHY`, 5/0/0, `blocked_by=[]`; установленное дерево `BASELINE` 631/631 (`expected=631`, `matched_baseline=631`, `missing=0`, `extra=0`, `drift=0`), юниты 10/6, `systemd` 5/5, ярлык и сеансовый entrypoint `MATCH`, `release_bundle` `VALID`/`ABSENT` 1.0.9; итоговая readiness-сверка 23:05:43 UTC — `READY`, `blocked_by=[]`; `pending_restart=false`, `api_dirty=false`, `pending_config=false`, незавершённых поколений и core-обновлений нет |
| `WORKING_UPDATE` | **READY** | устойчивый свежий `HEALTHY` и пустой `blocked_by` подтверждены за период наблюдения; установка принятого Linux-архива в этой карточке не выполнялась и требует отдельного ТЗ рабочего обновления `dd484753…` с его допуском, резервной копией и проверками |
| `APPLY` | **`SKIPPED`** | рабочий шлюз, конфигурации, правила, подписки, пороги и ядра не изменялись; принудительные ротации, рестарты и установка не запускались; никаких операций изменения, кроме штатной работы watchdog, не было |

## Настройки, база и процесс

Фактические действующие значения: `filters.rotate_after_min=15` (15 минут),
`watchdog.interval_s=20` (20 секунд), `probe.interval=30s` (30 секунд). В исходниках
рабочей базы значения по умолчанию те же (15 / 20 / 30s), поэтому фактические настройки
соответствуют подтверждённой базе; иных настроек в отчёт не включаем. Текущий процесс
демона запущен через штатный entrypoint под Python 3.12, служба `xgw.service` активна; за всё
наблюдение её `MainPID`, `InvocationID`, время запуска и `NRestarts` не менялись, как и
служб `xgw-xray.service` и активного поколения `xgw-singbox-blue.service`; установленное
дерево и юниты совпали с подтверждённой базой (`BASELINE` 631/631, 10/6, `systemd` 5/5).
Повторная read-only проекция в начале и в конце наблюдения:
`reconcile.state=unchanged`, `remaining_restart_reasons=[]`, `capture_change_required=false`,
`automatic_rotation.reason=null`, `reconciled_restart_reasons=[]`,
`api_outbound_replacements=1`, `INPUTS_CHANGED` отсутствовал; новых
`xray_restart_required` нет, поэтому отдельный разбор preflight не требовался.

## Наблюдение и последовательность состояний

Отдельный процесс карточки читал статусный снимок раз в 10 секунд и вёл обезличенные
псевдонимы участников (M1–M6) по fingerprint; исходные идентификаторы в отчёт не
включены. Наблюдение остановлено досрочно в 23:04:01 UTC после подтверждённой
стабилизации; полный JSONL сохранён (15 завершённых снимков).

| Время UTC | Наблюдение |
| --- | --- |
| до 22:36:35 | `HEALTHY`; участник M3 (тот же, что в текущем составе) до этого измерения имел отказы |
| 22:36:35–22:40:30 | `DEGRADED`; M3 `TIMEOUT`, непрерывный отказ ~3 мин 55 с; пригодные запасные были; замены по порогу нет (`rotate_after_min=15` мин не достигнут); возврат `HEALTHY` по успешному измерению, `dead_since` сброшен |
| 22:43:26–22:52:28 | повторный `DEGRADED` того же M3 (`TIMEOUT`), непрерывный отказ ~9 мин 02 с; снова меньше 15 мин; замены нет, возврат `HEALTHY`, `dead_since` сброшен |
| 22:55:09–22:57:45 | окно наблюдения: M1–M5 живы и измерены, `HEALTHY`; в 22:56:55 зафиксировано решение рейтинговой перестановки (`rotation: в работу`), в 22:57:44 — API-применение; M3 выведен, M6 добавлен (unmeasured) |
| 22:58:26–23:04:01 | M1, M2, M6, M4, M5 все живы и измерены; `HEALTHY`; 12 API-применений «профиль обхода» и 12 записей Xray-конфигурации без смены состояния и без отказов участников; стабильный полностью измеренный период — 5 мин 35 с |
| 23:04:01 | наблюдение остановлено; 15 завершённых снимков JSONL, 14 × `HEALTHY` 5/0/0 и 1 × `HEALTHY` 4/0/1 (M6 до первой пробы); переходов `HEALTHY↔DEGRADED` в окне нет |
| 23:04:25–23:06:37 | контрольные сверки: readiness `READY`, `blocked_by=[]`, HEALTHY 5/0/0, свежий снимок (`age=0,5 с` в 23:06:37); `pending_restart=false`, захват `on`/`connected` |

В окне наблюдения 12 применений профиля обхода через API меняли Xray-конфигурацию
(`xray_config_write`), но не состав участников и не здоровье; одно рейтинговое применение
в 22:57:44 сменило состав M3→M6. Все эти применения классифицированы в журнале как
`apply: профиль обхода` / `rotation: в работу`, поэтому `rotation_committed` и
`rotation_apply` не увеличились (остались 2 и 2), тогда как `build_started`,
`build_finished`, `build_discarded` выросли на +16/+13/+3. `generation_prepare_failed` и
`xray_restart_required` — 0; смены поколения `blue` в окне не было (`generation_changed=1`
кумулятивно). Это расхождение между наблюдаемыми изменениями состава/конфигурации и
счётчиками `rotation_*` зафиксировано как факт; для вывода о дефекте и изменения кода
данных недостаточно (карточка не требует менять код до подтверждения дефекта).

## HTTPS, маршрут и сохранность захвата

В начале и в конце наблюдения подтверждены оба вида контроля:

- **штатный прокси**: `install_code_live.https` — `HTTPS 200 BYTES 57620`;
  `--probe-window` — `confirmed`;
- **обычный клиентский HTTPS с атрибуцией маршрута** (`vpn_control --live --route`):
  путь `http_in` завершил HTTPS (`200`, 314–326 байт), `accepted_route.state=observed`,
  группа `xray`; пинованный Xray-путь (`xray`) — `200`, 294–320 байт,
  `accepted_route.state=observed`, `matches_pinned_outbound=true`,
  `pinned_outbound_counters_increased=true`, `exit_matches_http_in=true`;
  путь `sing-box` недоступен (`no_applied_member`, 0 участников) — ожидаемо для текущего
  состава, где все пять участников относятся к Xray.

Захват сохраняется: `mode=on`, `lan=true`, `lifecycle=connected`, `loaded=true`,
`blocked=false`, `mismatch=""`, `fail_mode=closed` — одинаково в начале, в наблюдении и в
конце. Пользовательские `config.toml` и `panel.json`, а также конфигурация sing-box
байт-в-байт не изменились; Xray-конфигурация штатно переписывалась watchdog при
применениях профиля/рейтинга; метаданные Xray-файла сохранялись: режим `0640`, владелец
`root`, группа `xray`, ACL без изменений. Службы `xgw`, `xgw-xray`, `xgw-singbox-blue`
активны, `NRestarts=0`; устаревшая `xgw-singbox.service` неактивна после перехода на
поколение `blue` (штатно). `api_dirty=false`, `pending_config=false`,
`pending_restart=false`, `pending_core_updates=[]`, `generation_pending=false`,
`generation_draining=false`.

## Вывод

Причина прежних колебаний — повторные отказы одного участника M3 (`TIMEOUT`): до окна
наблюдения он дважды отказывал после `HEALTHY` на 3 мин 55 с и 9 мин 02 с; оба раза
непрерывный отказ был меньше фактического порога `rotate_after_min=15` мин, пригодные
запасные присутствовали, поэтому замены по порогу не было, а `dead_since` сбрасывался
успешными измерениями. В окне наблюдения 22:55:27–23:04:01 UTC (8 мин 34 с) состояние
непрерывно было `HEALTHY`; M3 был заменён плановой рейтинговой перестановкой на M6
(первая проба M6 успешна), после чего все пять участников измерены и живы; стабильный
полностью измеренный период — 5 мин 35 с, итоговая проверка 23:06:37 UTC — свежий
`HEALTHY` 5/0/0, `blocked_by=[]`. **`OBSERVATION=PASS`**, **`WD_CYCLES=35`**,
**`ROTATION_DELTA`** — `build_started +16`, `build_finished +13`, `build_discarded +3`,
`generation_prepare_failed +0`, `generation_changed +0`, `rotation_committed +0`,
`rotation_apply +0` (12 API-применений профиля и 1 рейтинговая перестановка не отражены
в `rotation_*`); **`MEMBER_PATTERN`** — сброс возраста + новый участник;
**`HOST_HTTPS=PASS`**, **`HOST_READINESS=PASS`**, **`WORKING_UPDATE=READY`**,
**`APPLY=SKIPPED`**. Код, конфигурации, правила, подписки, пороги и ядра не изменялись;
принудительные ротации, рестарты и установка не выполнялись. Для установки принятого
Linux-архива следует перейти к отдельному ТЗ рабочего обновления `dd484753…` с его
допуском и резервной копией.
