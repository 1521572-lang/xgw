# ThinkCentre · P1 · Смена состава участников в окне готовности R2 (итог: PASS)

**Итог: PASS — диагностика выполнена: контракты 364/364 (4 новых случая наблюдения и 2
новых случая журнала, все passed), журнал `xgw.service` за завершившийся интервал
`16:43:19–17:11:22 UTC` прочитан одним срезом (`HISTORY=PASS`, 74 события, 1683 с, без
пропусков времени и внеоконных записей); источник смены состава участников **не
установлен**: подтверждённых замен (`rotation_committed`) — 0, применений перестановки по
рейтингу — 0, изменений подписки и перевода в работу в событиях нет; в строгом окне
зафиксированы 7 применений `profile_apply` через API, одно предложение по рейтингу
(`rating_rebalance_proposed`, +395,1 с от старта строгого окна) и одно отбрасывание сборки
(+400,7 с), но приписывать смену состава им по близости времени нельзя.** Установка
запрещена; `install_possible=false`. `PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `CONTRACTS=PASS` 364/364; `PRIOR_XML=NOT_AVAILABLE`; `HISTORY=PASS`;
`OVERALL=PASS`; `READINESS=SKIPPED`; `HOST_READY=BLOCKED`; `APPLY=SKIPPED`;
`HOST_SUDO=SKIPPED`. Действия на шлюзе не выполнялись; рабочая версия `b5cbbdeb`/v0.2.0 не
изменялась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-member-history-2026-12-28-188de37b` |
| SHA ТЗ / SHA-256 карточки | `0ece08466b06e51a03a0023a275d29c17727918f` / `69535fdc0fe55149d5dbe4cb4494173dd698fb18617f977d7ef238c051c7546f` |
| Кандидат / родитель | `188de37b866c4835dc6ad536f616997a04e618aa` / `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-member-history-20261228`; `18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4` |
| `candidate.tar` / `parent.tar` | `5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09` / `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт установки R11 / его ТЗ | `bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1` / `d65b69c63e1a03f68bf95bf4e1366e8952f68bbd`; MD `a7099977…`, JSON `99013e98…` |
| Отчёт преддопуска R2-WINDOW / его ТЗ | `b83006f86e3ab875247ba818c2c4c99d8a452a4c` / `d848c96ea0af8a67988efffd6593257436999bd0`; MD `7bdffd0c…`, JSON `ced9f55e…` |
| TREE / identity | `identity.json` `6f3c66e4…`; `tree.json` `00f5228a…`; `files` `fd412640…` (4 файла наблюдателя/журнала); `names` 38 (`3ece6640…`); `target...candidate` = `0←76`; `accepted_history` = `0←1`; `release_inputs` 710/710, changed = 0; `reference_r2` `2adffdd9…` |
| Входы (6) | `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `5283479a…`, `candidate.tar.gz` `2adffdd9…`, `health.json` `ced9f55e…`, `names` `3ece6640…`, `previous.json` `99013e98…`; `sources.sha256` `b28117fc…`; `prior.xml` не передан (исходный JUnit преддопуска после очистки pin недоступен) |
| Время отчёта | `started_at_utc=2026-12-28T17:32:26Z`, `finished_at_utc=2026-12-28T17:34:37Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | Фактические данные |
| --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 17:32:26–17:32:45Z (19 с) | `task^=bf5b28a4`, `prev^=b83006f8`, `prev^^=21879049`, `prev^^^=d65b69c6`, `prior^=d848c96e`; карточка, бандл, отчёты `bf5b28a4`/`b83006f8`, `previous.json`, `health.json`, `candidate.tar`, `parent.tar`, `heads` сверены; `tree.json` ok |
| `TREE` | **PASS** | `tree_rc=0` | 4 файла: `docs/helpers/release_health_watch.py`, `tests/test_release_health_watch.py`, `docs/helpers/rotation_journal.py`, `tests/test_rotation_journal.py`; дельта поставки 710/710 нулевая; 38 имён; `target...candidate` = `0←76`; `accepted_history` = `0←1` |
| `TARGET_HEADS` | **MATCH** | — | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `188de37b…` |
| `INPUTS` | **PASS** | — | 6 входов; архивы 2 210 773 / 2 231 692 B; `sources.sha256` `b28117fc…` |
| `CONTRACTS` | **PASS** | `RC=0`; 9,05 с | **364/364 passed**, 0 failed/skipped; группы: `test_release_health_watch` 107, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 34, `test_release_window_archives` 22; 10 mobile; CLI-регрессия; JUnit `99d2b811…`; лог `3ccfb2dd…` |
| `PRIOR_XML` | **NOT_AVAILABLE** | — | исходный JUnit `b83006f8` (`62e0406e…`) в локальном каталоге после очистки pin преддопуска отсутствует; его счётчики из отчёта преддопуска: 358/358 passed. Шесть новых случаев проверены по именам (4 наблюдения + 2 журнала), все passed |
| `HISTORY` | **PASS** | `RC=0`; 17:33:17–17:33:20Z (3 с) | `xgw.service` за `16:43:19–17:11:22Z`, 1 запрос / 1 срез, `status=OBSERVED`, 74 события, 1683 с; проверки пройдены (`HISTORY=PASS`) |
| `OVERALL` | **PASS** | — | диагностика корректна; источник смены состава не установлен |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | — | преддопуск, установка, `sudo` и откат не запускались; `install_possible=false` |

**Шесть новых случаев (все passed):**
`tests.test_release_health_watch::test_profile_history_preserves_independent_limits[--member-history-5201]`,
`::test_member_history_reads_one_past_window`,
`::test_member_history_rejects_live_and_mixed_modes[extra0]`,
`::test_member_history_rejects_live_and_mixed_modes[extra1]`,
`tests.test_rotation_journal::test_timeline_contains_only_classified_events_in_window`,
`::test_timeline_requires_fixed_window`.
Прежние 358 имён и исходов подтверждены отчётом преддопуска (`b83006f8`); локальная сверка
XML с прежним JUnit невозможна (файл отсутствует), поэтому `PRIOR_XML=NOT_AVAILABLE`.

## Границы интервала и чтение журнала

| Граница | UTC | Смещение от старта наблюдения | Смещение от старта строгого окна |
| --- | --- | --- | --- |
| Начало наблюдения | `16:43:19` | 0 с | −1268 с |
| Конец наблюдения (включительно по последней секунде) | `16:58:21` | 900,01 с (по часам наблюдения) | −368 с |
| Граница сегмента observation (исключительно) | `16:58:22` | 903 с | −365 с |
| Начало строгого окна | `17:04:27` | 1268 с | 0 с |
| Конец строгого окна (+1 с, исключительно) | `17:11:22` | 1683 с | 415 с |

- Наблюдение по своим часам длилось **900,01 с**; журнальный сегмент `observation`
  охватывает **903 с** по UTC (16:43:19–16:58:22). В эти дополнительные 3 с событий не
  оказалось: в сегменте те же 10 `build_started`, 11 `build_finished`, 11 `apply`, что и в
  отчёте наблюдения; количество событий не подгонялось. Промежуток между этапами —
  365 с (903–1268 с), строгое окно — 415 с (1268–1683 с).
- Чтение: 1 запрос, 1 срез, 1683 с; `invalid_json=0`, `outside_records=0`,
  `records_without_timestamp=0`, `records=timestamped_records=74`, `clock_regressions=0`;
  процесс на обеих границах один (подтверждено помощником).
- Время остановки строгого окна известно с точностью до секунды (`17:11:21`, конец
  исключительно `17:11:22`); относительные времена ниже даны от `17:04:27`.

## События по сегментам (относительно старта строгого окна `17:04:27`)

| Сегмент | Событий | Состав |
| --- | --- | --- |
| `observation` (16:43:19–16:58:22) | 32 | `build_started` 10, `build_finished` 11, `apply` 11 (все `profile_apply` → `api`) |
| `between` (16:58:22–17:04:27) | 18 | `build_started` 6, `build_finished` 6, `apply` 6 (все `profile_apply` → `api`) |
| `strict` (17:04:27–17:11:22) | 24 | `build_started` 8, `build_finished` 7, `apply` 7 (`profile_apply` → `api`), `rating_rebalance_proposed` 1, `build_discarded` 1 |

**Строгое окно, значимые события (относительно `17:04:27`):**
- Применения `profile_apply` → `api` (7): **+15,690 с**, **+73,834 с**, **+126,025 с**,
  **+169,618 с**, **+230,989 с**, **+267,047 с**, **+411,084 с**.
- `rating_rebalance_proposed` (предложение по рейтингу): **+395,123 с** (только предложение;
  `rating_rebalance_apply` = 0).
- `build_discarded` (отбрасывание сборки): **+400,714 с**.
- **Подтверждённых замен (`rotation_committed`): 0.** Ротаций (`rotation_apply`): 0;
  `generation_changed`: 0; `generation_prepare_failed`: 0; `rotation_build_error`: 0;
  `watchdog_error`: 0; `xray_restart_required`: 0. Изменений подписки и перевода в работу
  среди классифицированных событий нет; неизвестных применений (`other`/`unknown`) — 0.
- **Промежуток между этапами:** применения на −267,506; −220,448; −183,188; −136,738;
  −89,719; −31,639 с.
- **Наблюдение:** 11 применений на −1265,317; −1215,702; −1170,494; −1127,493; −1076,019;
  −967,237; −928,865; −877,906; −823,813; −779,980; −710,663 с.

**Итоговые счётчики интервала:** `build_started=24`, `build_finished=24`,
`build_discarded=1`, `rating_rebalance_proposed=1`, `rotation_committed=0`,
`generation_changed=0`, `rotation_build_error=0`, `watchdog_error=0`;
применения по источнику/исходу: `profile_apply`: `api=24`, failed/rejected/restart/
rollback/unknown = 0; `rating_rebalance_apply`: 0; `rotation_apply`: 0; неизвестные
источники: 0. Сборки: `finished_by_source.profile_apply=23`, `open_at_end=false`,
`unpaired_boundaries=1`, `ambiguous_applies=0`, `clock_regressions=0`, промежутков 23,
из них ≥300 с — 1, максимальный 436,241 с, минимальный 0,856 с.

**Вывод об источнике смены состава:** источник **не установлен**. В строгом окне не было
ни подтверждённой замены (`rotation_committed=0`), ни применения перестановки по рейтингу
(`rating_rebalance_apply=0`), ни изменений подписки/перевода в работу; единственное
предложение по рейтингу (+395,1 с) и отбрасывание сборки (+400,7 с) находятся ближе к
концу окна, но по близости времени смену состава приписывать им нельзя. Последний снимок
окна — HEALTHY, 4 живых / 0 мёртвых / 1 неизмеренный; объяснить эту смену по журналу
нельзя. Различать предложение по рейтингу, успешное применение через API и подтверждённую
замену: здесь есть только предложение и успешные `profile_apply` через API (24 за весь
интервал), подтверждённых замен нет.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `identity.json` / `tree.json` | `209e49d8…` / `0d88881e…` / `6f3c66e4…` / `00f5228a…` |
| `heads` / `files` / `names` / `previous.json` / `health.json` | `69a93a58…` / `fd412640…` / `3ece6640…` / `99013e98…` / `ced9f55e…` |
| `input/sources.sha256` / `source` архивы | `b28117fc…` / `ae5c6b30…`, `2adffdd9…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `99d2b811…` / `3ccfb2dd…` / `13fe81d8…` |
| `history/result.json` / `history/read.log` / `history/rc.log` / `history/history.sha256` | `c14dc50b…` / `e3b0c442…` / `a1d4446a…` / `fe711480…` |
| `segments.json` / `history-check.log` | `b7f18f5e…` / `f20af022…` |

Входы (6 файлов), `identity.json`, `tree.json`, `heads`, `files`, `names`,
`previous.json`, `health.json`, JUnit/логи контрактов, `history/*` (результат, лог, RC,
контрольные суммы), `segments.json`, `history-check.log` и `sources.sha256` сохранены
локально; в публикацию не входят. В отчёте нет адресов, имён, идентификаторов, путей,
настроек, ключей, XML, логов, снимков и отдельных замеров; опубликованы только счётчики,
обезличенные метки событий, относительные времена и проверочные данные. Каталог `pin`
удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (наблюдатель, разбор журнала и их тесты; дельта поставки 710/710
нулевая; 38 имён; `TARGET_HEADS=MATCH`), `INPUTS=PASS`, `CONTRACTS=PASS` 364/364 (6 новых
случаев passed), `PRIOR_XML=NOT_AVAILABLE` (локальный прежний JUnit недоступен; 358/358
подтверждены отчётом `b83006f8`), `HISTORY=PASS` (`RC=0`, 1683 с, 74 события, 1 запрос/1
срез, без пропусков и внеоконных записей). В строгом окне: 7 применений `profile_apply` →
`api` (от +15,7 до +411,1 с), одно `rating_rebalance_proposed` (+395,1 с) и один
`build_discarded` (+400,7 с); подтверждённых замен, применений перестановки, изменений
подписки и перевода в работу — 0. **Источник смены состава не установлен**; последний
снимок HEALTHY 4/0/1. `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `install_possible=false`; задания `d848c96e` и `d65b69c6` не
повторялись; действий на шлюзе не было. Итог задания — **PASS** (корректность разбора
подтверждена; причина смены состава не выяснена).
