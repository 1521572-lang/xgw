# ThinkCentre · P1 · Пассивное наблюдение за участниками VPN (итог: FAIL по контрактам)

**Итог: FAIL — дефект кода в кандидате `4274b088`; наблюдение и преддопуск не запускались.**
`PIN=PASS`, `TREE=PASS` (710/710, 0 изменений поставки), `TARGET_HEADS=MATCH`,
`PRIOR_LOCAL=PASS`; но новые контракты `test_release_health_watch` — **24 из 34
провалены** (`CONTRACTS=FAIL`, всего 196/220). Все 24 падения — один и тот же
`AttributeError: 'types.SimpleNamespace' object has no attribute 'sleep'`:
фикстура `replay` подменяет `watch.time` объектом `SimpleNamespace` без метода
`sleep`, а `observe()` вызывает `time.sleep(delay)`. Это дефект новых
helper/тестов кандидата, не окружения. По разделу B к разделу C переходить
запрещено при неуспешных контрактах, поэтому **OBSERVATION=SKIPPED,
WD_CYCLES/MEMBER_PATTERN/ROTATION_DELTA=SKIPPED, READINESS=SKIPPED,
HOST_READY=BLOCKED** (без свежего наблюдения строгий преддопуск не
запускался; прежняя блокировка готовности сохраняется). Рабочее состояние
ThinkCentre не читалось и не изменялось; журнал не запрашивался.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-health-watch-2026-12-27-4274b088` |
| SHA ТЗ / SHA-256 карточки | `44820d9d6e6f6d6ec16b9f4c2c72dbc0133f402b` / `97c9bb4010bcecd4515c6f32c67e89668d8f2c4f574fca3e955ecac6817e8926` |
| Кандидат / родитель | `4274b088a30001a53bb0b4ac60b566487f240b3c` / `bd7bf2e2b0f3ee3201e52077ac29e6179753032f` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-health-watch-20261227`; `232d8e72a3cccacad74b79ccf2eec592857e6d555707e43351c60f17e41d066b` |
| `candidate.tar` SHA-256 | `9c6f98cc739fb2327b12da2531a98ee3aae9924b3a5fd766f4714fb2062f87eb` |
| `parent.tar` SHA-256 | `3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b` |
| Предыдущий отчёт / ТЗ | `5fd1b68faa0b93524a770c14e2676d6b3ce0b9af` / `255abd5d097a3d0221384cc1db368666798ea27d`; MD `350ebc52…`, JSON `f3e4c42e…`; пара этого ТЗ на GitHub до старта отсутствовала |
| Архивы | контроль `ae5c6b30…` (2 210 773 байта); кандидат `b555e481…` (2 223 007 байт); `SOURCE_PIN=PASS` |
| TREE / identity | `TREE.json` `bc4ea817…`, `identity.json` `3fbbe894…`; `TREE=PASS` 710/710, `changed=[]`; история `1/10/54`; helper-файлов 2 (`a9503015…`), поставка/упаковка не менялись |
| Целевые ветки | `main` и `integration/proton-ui-20261211` — `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`); ref кандидата указывает на `4274b088…` |
| Входы (5) | `sources.sha256` `1e1bca3c…`; `candidate.tar` `9c6f98cc…`, `previous.json` `f3e4c42e…`, `names` `d184065e…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `b555e481…` |
| `PRIOR_LOCAL` | **PASS**: сохранённые `ready.sha256` (`3d9d75d8…`) и `result.json` (`7b956f0c…`) от `5fd1b68f` совпали с закреплёнными SHA-256; старые свидетельства не изменялись |
| Время отчёта | `started_at_utc=2026-12-27T08:32:53Z`, `finished_at_utc=2026-12-27T08:35:06Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `08:32:53–08:32:58Z` (5 с); SHA карточки/бандла, tar-суммы, `parent=bd7bf2e2`, 2 helper/тест-файла; `TREE=PASS FILES=710 CHANGED=0`; `TARGET_HEADS=MATCH`; `SOURCE_PIN=PASS`; `PIN=PASS` |
| `TREE` | **PASS** | `TREE.json` `bc4ea817…`; 710/710, 0 изменений; история `1/10/54` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; движения нет; ref кандидата на `4274b088…` |
| `CONTRACTS` | **FAIL** | `08:33:07–08:33:14Z` (7,08 с); **196 passed, 24 failed, 0 skipped/errors** из 220; `CONTRACTS RC=1`. `test_release_health_watch` 34: 10 passed / 24 failed; остальные группы: stable_health 58/58, measured_health 38/38, systemd_recheck 18/18, archive_window_readiness 53/53, rotation_journal 19/19 — PASS. Все 24 падения — `AttributeError: 'types.SimpleNamespace' object has no attribute 'sleep'` в `release_health_watch.observe` (`time.sleep(delay)`); фикстура `replay` создаёт `clock = SimpleNamespace(t=0)` и локальную функцию `sleep`, но не привязывает её к `clock`, после чего подменяет `watch.time` на `clock`. Первый сценарий — `test_observation_counts_natural_recovery_and_recurrence`; из-за падения до проверок особые случаи (исчезновение мёртвого участника, повторный отказ после восстановления, смена процесса, подмена fingerprint, пропуски, отсутствующий журнал) не оценены |
| `OBSERVATION` | **SKIPPED** | раздел C не запускался: контракты не пройдены; 0 запусков; время начала/конца — null; журнал не запрашивался |
| `WD_CYCLES` | **SKIPPED** | нет серии наблюдения; значения null |
| `MEMBER_PATTERN` | **SKIPPED** | нет завершённых измерений; состав/события/возрасты недоступны |
| `ROTATION_DELTA` | **SKIPPED** | нет данных ротации и журнала; `status=NOT_ACCESSED` |
| `READINESS` | **SKIPPED** | строгий преддопуск не запускался: нет успешного C; `RC=null`; прежний результат `5fd1b68f` не перезапускался и не изменялся |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена; свежее наблюдение и строгий преддопуск отсутствуют; прежняя блокировка (DEGRADED 4/5, gateway/members/watchdog) сохраняется; действий с systemd/шлюзом нет |
| `ARCHIVE` / `NATIVE_BUILD` | **SKIPPED** | CI, сборки, VM и архивные проверки не требовались и не выполнялись; архивы только сверены при PIN |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | `sudo` и изменение приоритетов не выполнялись |
| `HOST_RELOAD` / `APPLY` | **SKIPPED** | перечитывания, перезапуска, установки и применения не было |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Причина FAIL и разбор

- **Дефект кандидата, не стенда.** Фикстура `replay` в
  `tests/test_release_health_watch.py` определяет `clock = SimpleNamespace(t=0)`,
  `clock.time`, `clock.monotonic` и отдельную функцию `sleep(seconds)`, но не
  добавляет `sleep` в `clock`; затем `monkeypatch.setattr(watch, "time", clock)`.
  `docs/helpers/release_health_watch.py` в `observe()` вызывает
  `time.sleep(delay)` (строка 193), получая `AttributeError` до первого
  чтения снимка. 24 из 34 новых сценариев падают одинаково; это
  воспроизводится на закреплённом Python 3.12/pytest 7.4.4 без сети и без
  рабочего состояния.
- **Следствие для задания.** Раздел B требует успешных контрактов до C;
  первый сбой не перезаписывался, повторных запусков и обходов не было.
  Разделы C и D не выполнялись, поэтому нет ни полной 20-минутной серии,
  ни новых данных о восстановлении участника/ротации/журнале, ни права на
  строгий `HOST_READY`. Проверка готовности остаётся невыполненной, установка
  не разрешена.
- **Первая ошибка:** `AttributeError: 'types.SimpleNamespace' object has no
  attribute 'sleep'` (`release_health_watch.observe`, вызов `time.sleep`),
  первый тест `test_observation_counts_natural_recovery_and_recurrence`;
  всего 24 падения с той же ошибкой; иных типов ошибок нет.
- **Журнал:** не запрашивался (`NOT_ACCESSED`): раздел C не начинался;
  отсутствие запроса не подтверждает нулевое число событий.
- **Свидетельства:** сырые `contracts.xml`/`contracts.log` и `pin.log`
  сохранены приватно; в публикацию не входят. Прежние `ready.sha256` и
  `result.json` не изменялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | `744b1081…` / `3fbbe894…` / `bc4ea817…` / `80eafaf3…` |
| `contracts.xml` / `contracts.log` / сводка контрактов | `01be15a7…` / `aa81f3c6…` / `418a3f58…` |
| `sources.sha256` (5 входов) | `1e1bca3c…` |
| прежние `ready.sha256` / `result.json` | `3d9d75d8…` / `7b956f0c…` |
| `prior-local.txt` (сравнение) | `8793282c…` |

Входы, карточка, `identity.json`, `TREE.json`, контракты, прежние
readiness-свидетельства и отчёт сохранены локально; временный каталог PIN
удалён после публикации. В публикацию не включены XML, сырые журналы, пути,
снимки статуса, отдельные замеры, имена, идентификаторы, адреса, настройки
и ключи. Код, планы и старые отчёты не изменялись.

## Вывод

`PIN/TREE/TARGET_HEADS/PRIOR_LOCAL` — PASS, но **CONTRACTS=FAIL** из-за
дефекта нового helper/фикстуры кандидата (24/34 сценария падают на
`SimpleNamespace.sleep`). По правилу B раздел C не запускался:
`OBSERVATION=SKIPPED`, `WD_CYCLES/MEMBER_PATTERN/ROTATION_DELTA=SKIPPED`,
`READINESS=SKIPPED`, `HOST_READY=BLOCKED`. Итог задания — **FAIL**;
установка не разрешена, рабочее состояние ThinkCentre не затрагивалось.
