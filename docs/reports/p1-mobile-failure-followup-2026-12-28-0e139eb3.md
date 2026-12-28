# ThinkCentre · P1 · Диагностика отказа участника и непрерывное окно (итог: FAIL)

**Итог: FAIL — контракты не пройдены: 299/306, семь новых случаев диагностики отказа
(`test_followup_*`) падают; помощник выполняет меньше чтений/шагов, чем требуется
(`assert times == [0, 10, 20, 30]` → `[0, 10]`; `[0]` вместо `[0, 10]`; `[0]` вместо
`range(0, 121, 10)`). Наблюдение и строгий преддопуск не запускались; установка запрещена.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (297/297 сохранены); `CONTRACTS=FAIL` (299/306; группы
63/92/38/18/53/20/22); `OBSERVATION=SKIPPED`; `READINESS=SKIPPED`; `HOST_READY=BLOCKED`;
`APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`;
`LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`;
`install_possible=false`; `OVERALL=FAIL`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-failure-followup-2026-12-28-0e139eb3` |
| SHA ТЗ / SHA-256 карточки | `946299e4aa5fdba87d2c13dbcf7dffb5987614cb` / `a3864191ef30f6096384e8bacc414aee3ef237d14e8a5db144268688c329db13` |
| Кандидат | `0e139eb3b71c5fb7336f2470efbce90b67d9c650` |
| Родитель / основа бандла | `c670b639ee108480a9ee038628ef13d511478228` / `c670b639ee108480a9ee038628ef13d511478228` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-failure-followup-20261228`; `a494241ec09ceac9a54505f08f0d1573ec1cd8b87fb6d043dd3a9c54db9b4ec5` |
| `candidate.tar` / `parent.tar` | `ca668460b9aa18f2361dca2742a6e62ee93c28fdae348df8fd424b9988089361` / `737a3040971d585628aa47d247dd50ad62ecc5009a74fc6d753060fe3ea97bef` |
| Отчёт R1 (apply-R6) / его ТЗ | `1e080f62c6270b056bca1ef866baeffe1f9300fe` / `34c9a11d69096119dbfce6c4fb4719e8e58c2ade`; MD `a2fa327cc018113ad5396a8ce69b4277670b486b9a8a8b0e4b7ddb2973fa0a8c`, JSON `872d5ea33f485b600b0ea6623d2ee6beb439f6b77a1efb587d4d0f9352ce7a1d` |
| Отчёт преддопуска R1 (idle-start) | `85b8f3fe8e9bcef6e7bf87084241563f5e6e7767`; MD `5b25ff58…`, JSON `abfeee76…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `3c37b420ee6808ed19cc3a3c6ac089a0146949eb5b8c5925aa6639aa6332fe8e`, `identity.json` `6e7fd5622044a20c2fedb0182ecb6fb948ddfa9cddf0846342b8791c745138bb`; `TREE=PASS`: `ok=true`, дельта поставки 0, 3 изменённых файла (`files` `ae8152ca213d40bd47aadb34878d453c2b1b57dcdcef8fdea6bcb67fa4ed1e1c`: `release_archive_window_readiness.py`, `release_health_watch.py`, `tests/test_release_stable_health.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/69` |
| Ref-строки | `0e139eb3… refs/heads/codex/mobile-failure-followup-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `5761a8f7…` |
| Входы (7) | `candidate.tar` `ca668460…`, `names` `3ece6640…`, `previous.json` `872d5ea3…`, `health.json` `abfeee76…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `3fddf3c6…`; `sources.sha256` `6636b34f…` |
| Время отчёта | `started_at_utc=2026-12-28T02:07:46Z`, `finished_at_utc=2026-12-28T02:08:43Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `02:07:46–02:07:51Z`; `task^=1e080f62`, `prev^=85b8f3fe`, `prev^^=0e999ee8`, `prev^^^=34c9a11d`; карточка, бандл, apply-R6-отчёт, idle-start-отчёт (`85b8f3fe`), `health.json` (`abfeee76…`), `previous.json`, `candidate.tar`, `parent.tar`, `files` (3 файла), `names`, `tree` сверены; refs кандидата и обеих целевых веток совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=c670b639`; дельта поставки 0; изменены два помощника и тесты преддопуска; `names` 38; цель `candidate_only=69`; `files` `ae8152ca…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `0e139eb3…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `6636b34f…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `85b8f3fe` (`3fddf3c6…`), не изменялся |
| `CONTRACTS` | **FAIL** | `02:08:13–02:08:24Z`, `RC=1`: **299 passed, 7 failed** из 306. Группы: `test_release_health_watch` 63, `test_release_stable_health` 92 (85 passed + 7 failed), `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена. Падения — все в новых случаях follow-up: `test_followup_preserves_blocker_at_next_completion[alive/dead/unmeasured/removed]` (`assert times == [0, 10, 20, 30]`, получено `[0, 10]`), `test_followup_same_measurement_is_not_new_health_evidence` (`[0]` вместо `[0, 10]`), `test_followup_timeout_never_reopens_window` (`[0]` вместо `range(0, 121, 10)`), `test_followup_discards_comparison_after_daemon_change` (`[0]` вместо `[0, 10]`): follow-up-цикл выполняет меньше чтений/шагов, чем задано |
| `PRIOR_XML` | **PASS** | Прежние **297/297** сохранены и проходят; добавлено 9 случаев в `test_release_stable_health`; 2 новых прошли, 7 упали; 0 потерянных |
| `OBSERVATION` | **SKIPPED** | не запускалось: контрактный гейт `306/306` не пройден (`CONTRACTS=FAIL`); 0 запусков; `OBSERVATION=SKIPPED` |
| `READINESS` | **SKIPPED** | не запускался: контрактный гейт и наблюдение не пройдены; `READINESS=SKIPPED` |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена из-за дефекта кода кандидата в follow-up; действия с systemd/шлюзом не выполнялись; повтор ради PASS не запускался |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Первая ошибка и оценка

- **Первый отказ:** `tests/test_release_stable_health.py::test_followup_preserves_blocker_at_next_completion[alive]`
  (строка 551): `assert times == [0, 10, 20, 30]`, фактически `[0, 10]`; аналогично падают
  варианты `dead`, `unmeasured`, `removed`, а также `same_measurement` (`[0]` vs `[0,10]`),
  `timeout` (`[0]` vs `range(0,121,10)`) и `daemon_change` (`[0]` vs `[0,10]`). Это дефект
  кода кандидата в новом follow-up-наблюдении за ближайшим завершённым измерением после
  отказа участника (цикл/тайминг выполняется не полностью), а не сбой стенда и не
  естественная блокировка готовности.
- **Следствие:** контрактный гейт не пройден; наблюдение и строгий преддопуск не
  запускались; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись.
  Требуется исправление кандидата и новый контрактный прогон.
- **Чистота:** только Git, чтение входов и контрактные тесты в изолированном окружении;
  `sudo`, службы, сеть, правила, режим, настройки, БД и подписки не затрагивались.
  Каталог `pin` сохранён до отчёта о блокировке установки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `46ed1a404690326542079476c3a0db0103ee456a5ee0369fa6c39fa50b1c36f4` / `6e7fd5622044a20c2fedb0182ecb6fb948ddfa9cddf0846342b8791c745138bb` / `3c37b420ee6808ed19cc3a3c6ac089a0146949eb5b8c5925aa6639aa6332fe8e` / `5761a8f7c1d31cec5a46c8142da88b687ad7ec9e8b872a273912c94b3878eb4a` |
| `files` / `names` / `previous.json` / `health.json` | `ae8152ca213d40bd47aadb34878d453c2b1b57dcdcef8fdea6bcb67fa4ed1e1c` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `872d5ea33f485b600b0ea6623d2ee6beb439f6b77a1efb587d4d0f9352ce7a1d` / `abfeee7648965f70917b0c6cd6af4335a46623cca0b5056c491fb20098b0febf` |
| `input/sources.sha256` / `prior.xml` | `6636b34fe6452ea69f4950a3b4b7bae0f9cb3e6ef432f575fc8edcbe27598855` / `3fddf3c6e52ee92894f6e39d741eeb4db541899845aa82bfe258b46f65bb7d6d` |
| `contracts.xml` / `contracts.log` | `ba3d84cd41a433901d638c17f143bb11f1b260fa85b3640637ce3e1fe15673a3` / `b6147c43618e8b73291e48a4785a128857dcc3319e190b3421b920518eab2aca` |
| `candidate.tar` / `candidate.tar.gz` / `baseline.tar.gz` | `ca668460…` / `2adffdd9…` / `ae5c6b30…` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи и `sources.sha256` сохранены локально; в публикацию не
входят. В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов
и снимков. Каталог `pin` удаляется после отчёта о блокировке следующего ТЗ; код, планы и
старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (297/297). `CONTRACTS=FAIL`: 299/306;
семь новых случаев follow-up падают, цикл выполняет меньше чтений/шагов, чем задано
(`[0,10]` вместо `[0,10,20,30]`, `[0]` вместо `[0,10]`, `[0]` вместо `range(0,121,10)`).
Поэтому `OBSERVATION=SKIPPED`, `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`install_possible=false`; итог задания — **FAIL**. Установка R2 не начиналась; рабочая версия
и состояние ThinkCentre не изменены. Для продолжения нужен исправленный кандидат и успешный
контрактный прогон 306/306.
