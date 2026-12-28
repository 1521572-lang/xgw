# ThinkCentre · P1 · Продолжительность сборок и результаты проб профилей (итог: PASS)

**Итог: PASS — привязка, контракты (358/358) и чтение журнала за завершённое наблюдение
выполнены (`HISTORY=OBSERVED`, `RC=0`): 115 начатых, 100 завершённых и 15 отброшенных сборок;
100 применений `profile_apply` через API; 6 смен поколения; 114 пауз между сборками (0,913–223,958 с),
пауз ≥300 с — 0; завершённые сборки длились 5,922–67,659 с (суммарно 1224,439 с), отброшенные —
7,603–45,975 с (суммарно 361,227 с).**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (346/346 сохранены); `CONTRACTS=PASS` **358/358**;
`HISTORY=PASS` (OBSERVED); `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `install_possible=false`; установка по этому ТЗ не выполнялась;
`OVERALL=PASS`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-profile-history-2026-12-28-75272266` |
| SHA ТЗ / SHA-256 карточки | `176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc` / `108998b9255910deac622711396efb3a0de3d650e48e99789e08a09ba9a233c6` |
| Кандидат | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Родитель / основа бандла | `0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae` / `0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-profile-history-20261228`; `bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b` |
| `candidate.tar` / `parent.tar` | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` / `b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7` |
| Отчёт R1 (apply-R10) / его ТЗ | `a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4` / `02afd4f9c5df4a2bb38d5467b35da3be3b687fb6`; MD `869ae868cf6d6dd76acb2fa9cb5b1e5fdce28e93fa27cddd995e680283ac0cd4`, JSON `5acecbfc4f798c010f61baf6d31fb45f8b4009f8814904da39428f3064d89216` |
| Отчёт преддопуска R1 (recovered-quiet) | `787b6c57094b18847d844641aab5a76cd46a8ed2`; MD `09ca3d0a…`, JSON `5fa30e66…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `b8740de1b84d1154388491983464ef56072b85bc8699cd3fe27d27c9e0fc9cbc`, `identity.json` `c1773e0201f544dfa901915cb35e3c6c6a630fccedcf5f9a353c873282d0a8df`; `TREE=PASS`: `ok=true`, дельта поставки 0, 4 изменённых файла (`files` `fd412640ec91b4fbe86fbf4611569fdc220fcc4a188ccdd486081e7f286ebc7e`: `release_health_watch.py`, `rotation_journal.py`, тесты обоих), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/75` |
| Ref-строки | `75272266… refs/heads/codex/mobile-profile-history-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `637b863c…` |
| Входы (7) | `candidate.tar` `d3a4c070…`, `names` `3ece6640…`, `previous.json` `5acecbfc…`, `health.json` `5fa30e66…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `5db50636…`; `sources.sha256` `6dad853d…` |
| Время отчёта | `started_at_utc=2026-12-28T08:12:54Z`, `finished_at_utc=2026-12-28T08:13:44Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `08:12:54–08:13:11Z`; `task^=a4681b41`, `prev^=787b6c57`, `prev^^=5b08a73d`, `prev^^^=02afd4f9`, `prior^=e167d5b2`; карточка, бандл, apply-R10-отчёт (`a4681b41`), recovered-quiet-отчёт (`787b6c57`), `health.json` (`5fa30e66…`), `previous.json`, `candidate.tar`, `parent.tar`, `files` (4 файла), `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=0c0ae155`; дельта поставки 0; изменены счётчики журнала, наблюдатель и два файла тестов; `names` 38; цель `candidate_only=75`; `files` `fd412640…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `75272266…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `6dad853d…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `787b6c57` (`5db50636…`), не изменялся |
| `CONTRACTS` | **PASS** | `08:13:30–08:13:39Z`, `RC=0`: **358/358 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 103, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 32, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `7fbd1fdc…` |
| `PRIOR_XML` | **PASS** | Прежние **346/346** сохранены и проходят; добавлено 12 случаев: `test_release_health_watch` +5, `test_rotation_journal` +7; 0 потерянных |
| `HISTORY` | **PASS (OBSERVED)** | Один запуск, `RC=0`; интервал `06:22:59–07:53:03Z` (5404 с), 3 среза, 5 запросов; `status=OBSERVED`; проверка идентификатора демона до и после пройдена (один процесс); подробности ниже |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; состояние ThinkCentre не изменялось |

## Журнал за завершённое наблюдение (06:22:59–07:53:03 UTC)

- **Окно и полнота:** 5404 с; записей **3955**, все с меткой времени (`timestamped_records=3955`,
  `records_without_timestamp=0`, `invalid_json=0`, `outside_records=0`); диапазон записей
  5392,8 с; последняя запись — `build_finished` (возраст 8,44 с на момент чтения), самая
  старая — 5401,21 с.
- **Сборки и применения:** `build_started=115`, `build_finished=100`, `build_discarded=15`,
  `generation_changed=6`, `generation_prepare_failed=0`, `rotation_build_error=0`,
  `rotation_committed=0`, `watchdog_error=0`; подготовки генерации — все причины 0;
  `apply_sources.profile_apply.api=100`; `related_changes.profile_apply`: api 100, failed/
  rejected/restart/restart_deferred/rollback/unchanged/unknown — 0; `rating_rebalance_apply`
  и `rotation_apply` — 0; предложений 0. **100 завершённых сборок связаны с `profile_apply`
  (`finished_by_source.profile_apply=100`), 100 применений профиля прошло через API; 15
  отброшенных сборок и 6 смен поколения согласуются с опубликованными счётчиками.**
- **Длительности сборок (мкс):** завершённые (`build_finished`, 100): минимум 5 921 743
  (5,922 с), максимум 67 658 578 (67,659 с), сумма 1 224 439 404 (1224,439 с; в среднем
  12,244 с); отброшенные (`build_discarded`, 15): минимум 7 603 286 (7,603 с), максимум
  45 975 142 (45,975 с), сумма 361 226 714 (361,227 с; в среднем 24,082 с). Суммарно по
  парным границам — 1 585 666 118 мкс (1585,666 с).
- **Паузы:** внутренних пауз между завершением/отбрасыванием и началом следующей —
  **114** (115 сборок → 114 пауз); минимум 912 809 мкс (**0,913 с**), максимум 223 958 433 мкс
  (**223,958 с**); ≥300 с — **0**; распределение: <60 с — 108, 60–<300 с — 6, ≥300 с — 0;
  после отбрасывания — 15 пауз, максимум 3 812 163 мкс (3,812 с). Непарных границ — 0,
  открытой сборки на конце нет (`open_at_end=false`), неоднозначных применений — 0,
  регрессий часов — 0.
- **Уведомления проб:** `next_trial=81`, `exhausted=24`, `fragment_return=12`, `kept=1`;
  иных типов (`base_restored`, `failed_recheck`, `member_failure`, `other`) нет.
- **Сопоставление и границы выводов:** 115/100/15 сборок, 100 применений `profile_apply` и
  6 смен поколения совпадают с опубликованными счётчиками `787b6c57`; максимальная пауза
  журнала 223,958 с и отсутствие пауз ≥300 с согласуются с максимальным непрерывным покоем
  160,003 с по снимкам (<300 с). Время между границами событий включает ожидание и
  применение; это не загрузка CPU и не подтверждение готовности шлюза (в окне были отказы
  участника и `queued`/`ready`), поэтому выводы ограничены событиями журнала.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `tree.json` / `heads` | `74b6401c8a209b68a9379b57580146065bcb7829bba61652b979a44eb3f4ebf9` / `c1773e0201f544dfa901915cb35e3c6c6a630fccedcf5f9a353c873282d0a8df` / `b8740de1b84d1154388491983464ef56072b85bc8699cd3fe27d27c9e0fc9cbc` / `637b863cdd599caf5e2487fd5d16a74ac12b74fa89f7a6fa3167e0d353befcc9` |
| `files` / `names` / `previous.json` / `health.json` | `fd412640ec91b4fbe86fbf4611569fdc220fcc4a188ccdd486081e7f286ebc7e` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `5acecbfc4f798c010f61baf6d31fb45f8b4009f8814904da39428f3064d89216` / `5fa30e664373f45f4276a4e0fe2bbcd3e0de2877924d9bad1d3f35e308d49ab7` |
| `input/sources.sha256` / `prior.xml` | `6dad853deade168c6b0306bf348710fe6b85a69d63487cad76f52b0d11529723` / `5db506364d860b3eb2fc4157d129de444ec2f212799062a9af8065e2c6fe0340` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `7fbd1fdc566a3ff3568262564fb55048f5be6901485c2a9401a3a42ca540f0af` / `1c4bcbc065ada3c99a6b4ab5048d2fb6ca75ab2f919196383a9ae94438d4855f` / `9cfbbb22c5db7ebe7a5dc2eb08e02d152c53b666dd4f49a8be2399354cf9c1f4` |
| `history/result.json` / `history/read.log` / `history/rc.log` | `6b1605f9597fa1dbfd1a2f5a517a3974b587ffb3818219b14794648c47d02008` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `a1d4446a0c2dded997699ada3f5169b5a572a5a01a9cbcae903332163bc0bf8f` |
| `history/history.sha256` | `8e7864dcc7d87ad7d3df5e7c666c10b2f9cc4bff8c5b277084881efac278b3d4` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `history/result.json` (только агрегаты, без ленты) и
`history.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (346/346), `CONTRACTS=PASS` **358/358**.
Журнал: `HISTORY=PASS` (`OBSERVED`, `RC=0`) — 115 начатых / 100 завершённых / 15 отброшенных
сборок, 100 применений `profile_apply` через API, 6 смен поколения; завершённые сборки
5,922–67,659 с (сумма 1224,439 с), отброшенные 7,603–45,975 с (сумма 361,227 с); 114 пауз
0,913–223,958 с, ≥300 с — 0; неоднозначных применений, непарных границ, открытой сборки и
регрессий часов нет. Это объясняет отсутствие 300-секундного покоя, но не подтверждает
готовность и не заменяет преддопуск. `READINESS`, `HOST_READY`, `APPLY`, `HOST_SUDO` —
пропущены; `install_possible=false`; итог задания — **PASS**. Установка R2 не начиналась;
рабочая версия и состояние ThinkCentre не изменены.
