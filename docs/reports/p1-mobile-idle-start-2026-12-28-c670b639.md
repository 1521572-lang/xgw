# ThinkCentre · P1 · Ожидание свежего idle-измерения и преддопуск (итог: BLOCKED)

**Итог: BLOCKED — контракты 297/297 прошли, ожидание свежего завершённого измерения в `idle`
успешно (`OBSERVED`, `RC=0`, `start_fresh_check=true`), но строгий преддопуск `RC=3` (457 с):
`blocked_by=["XGW_GATEWAY_NOT_HEALTHY","XGW_MEMBERS_UNAVAILABLE","XGW_WATCHDOG_INCOMPLETE"]`;
в снимке DEGRADED 4/1/0, 1 участник недоступен, `completed=0`, `idle_resets=1`. Установка
запрещена; рабочее состояние ThinkCentre не изменялось.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (288/288 сохранены); `CONTRACTS=PASS` **297/297** (9 новых
случаев наблюдения); `OBSERVATION=OBSERVED` (PASS: 4 чтения, 2 завершённых HEALTHY 5/0/0,
`idle_start_limit_s=600`, `start_fresh_check=true`); `READINESS=BLOCKED` (RC=3);
`HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`;
`HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`;
`install_possible=false`; `OVERALL=BLOCKED`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-idle-start-2026-12-28-c670b639` |
| SHA ТЗ / SHA-256 карточки | `197e645dd32c469528c26c2b0c552614e7466352` / `9a3a343c6c204c0bb5a2c3f072c4825c0eddf38eb695ab3b3f0a10eb3332be75` |
| Кандидат | `c670b639ee108480a9ee038628ef13d511478228` |
| Родитель / основа бандла | `4282922220c8cfdcd5c253af286915afb7e23751` / `4282922220c8cfdcd5c253af286915afb7e23751` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-idle-start-20261228`; `d895f442851822d5bb75b1eb9ee4081d8b01c9ffd7b9d75e6fda698b48d13c02` |
| `candidate.tar` / `parent.tar` | `737a3040971d585628aa47d247dd50ad62ecc5009a74fc6d753060fe3ea97bef` / `c414c2d24b1a237d27b96a2a41d3ad02ec3847886cb5a735befc3c97c3852e9d` |
| Отчёт R1 (apply-R5) / его ТЗ | `2166e1ff6661a9ae904e94c03fb9a0d38029ac8a` / `ca6b9a13a0e82be5dac74129c4a0ba2897cf5a0b`; MD `19195579807900e59ca0759dfa7ceb7bd0f66ff5e88702842ddc5acbf43cc711`, JSON `4e27fee7d0b83035f6a9ae7ba7a1ca402917fdcef74d919415856c914aa366ad` |
| Отчёт преддопуска R1 (checkpoint) | `a14503eed164d19f05609b156e66ca79d45f25d8`; MD `a1a4e5cd…`, JSON `979b89f5…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `0a08642e5ec79dd50fd77c1f466cebd30215a70032ee20b25cec843cab529426`, `identity.json` `79e576e3a80c2fc3db6ba8b9b4e886acf08766cf5692cd8898a5d305eaf0f595`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117`: `release_health_watch.py`, `tests/test_release_health_watch.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/68` |
| Ref-строки | `c670b639… refs/heads/codex/mobile-idle-start-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `95bf7769…` |
| Входы (7) | `candidate.tar` `737a3040…`, `names` `3ece6640…`, `previous.json` `4e27fee7…`, `health.json` `979b89f5…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `5e5119b2…`; `sources.sha256` `6859e149…` |
| Время отчёта | `started_at_utc=2026-12-28T01:43:33Z`, `finished_at_utc=2026-12-28T01:53:11Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `01:43:33–01:43:38Z` (5 с); `task^=2166e1ff`, `prev^=a14503ee`, `prev^^=6ab52bbb`, `prev^^^=ca6b9a13`; карточка, бандл, apply-R5-отчёт, checkpoint-отчёт (`a14503ee`), `health.json` (`979b89f5…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=42829222`; дельта поставки 0; изменены только наблюдатель и его тесты; `names` 38; цель `candidate_only=68`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `c670b639…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `6859e149…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `a14503ee` (`5e5119b2…`) |
| `CONTRACTS` | **PASS** | `01:43:57–01:44:07Z`, `RC=0`: **297/297 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 63, `test_release_stable_health` 83, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `3fddf3c6…` |
| `PRIOR_XML` | **PASS** | Прежние **288/288** сохранены и проходят; добавлено 9 случаев в `test_release_health_watch`; 0 потерянных |
| `OBSERVATION` | **PASS (OBSERVED)** | `01:44:01–01:44:34Z`, `RC=0`, 33 с; `--wait-for-idle-start --rotation-journal`: 4 чтения (2 завершённых + 2 промежуточных + 0 повторов), `idle_start_limit_s=600`, **`start_fresh_check=true`**, `status=OBSERVED`, `reason=null`; завершённые состояния: HEALTHY 2; решения: `changed_config` 1, `state_not_eligible` 1; `checkpoint_failures={"pending":0}`; `events={}`; последний снимок (30,02 с): HEALTHY 5/0/0, issues `[]`, сборка `idle`/`api`, watchdog `complete`; запасные 115/297, доступно 114 запасных, 95 путей (94 прочих), последняя ротация 6621,2 с назад; журнал `OBSERVED`, 386 записей |
| `READINESS` | **BLOCKED** | Один запуск, `01:44:57–01:52:34Z`, `RC=3`, 457 с (`--wait-for-idle-window --wait-for-fresh-members --strict-window --mobile-group`): `blocked_by=["XGW_GATEWAY_NOT_HEALTHY","XGW_MEMBERS_UNAVAILABLE","XGW_WATCHDOG_INCOMPLETE"]`, `window_check.state=BLOCKED`, `reload_pending_only=false`, `missing_checks=[]`; `health_window`: `required_s=300`, `observed_s=0,0`, `measurement_span_s=0,0`, `longest_idle_s=0,0`, `busy_reads=16`, `idle_resets=1`, `unmeasured_reads=0`, `measurement_resets=0`, `completed=0`, `checkpoints=30`, `repeated=1`, `stable=false`, причина `XGW_GATEWAY_NOT_HEALTHY`; снимок: `DEGRADED`, `ready=false`, 4 живых / 1 недоступен / 0 неизмеренных, причины трёх кодов, `snapshot_time_state=fresh`, `snapshot_age_s=6,2`; сборка `idle`/`api`, `watchdog_phase=checks`, возраст отказа участника 0,8 с, последняя ротация 7107,5 с назад; дерево `BASELINE` 636/636, 37 отличий, 599 совпадений; 10/10 юнитов; systemd 5/5 дважды (`STABLE`), перечитывание 0/0; комплект `VALID/MATCH` 1.0.9; `daemon_snapshot=current`; ярлыки и сессия `MATCH` |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена: DEGRADED 4/1/0, `completed=0`, `idle_resets=1`, три кода блокировки; установка не разрешена; строгий преддопуск не повторялся |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Причина и оценка

- **Первая ошибка:** нет (`first_error=null`); контракты 297/297, ожидание idle-измерения
  успешно (`start_fresh_check=true`). Строгий преддопуск штатно вернул `RC=3`: во время окна
  один участник стал недоступен (`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`,
  `XGW_WATCHDOG_INCOMPLETE`), `completed=0`, `idle_resets=1`; сборка при этом оставалась
  `idle`. Это естественная блокировка готовности, не дефект кода и не ошибка целостности.
- **Следствие:** `READINESS=BLOCKED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`; установка R2 не
  начиналась; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись;
  наблюдение/преддопуск не повторялись ради PASS.
- **Чистота:** только Git, чтение входов, контрактные тесты в изолированном окружении,
  одно наблюдение и один строгий преддопуск (чтение); `sudo`, службы, сеть, правила, режим,
  настройки, БД и подписки не изменялись. Каталог `pin` сохранён до отчёта о блокировке
  установки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `1fbc67c91ed8e58c507744c507ef579097cef19b88b663ca49ccba8c2101da29` / `79e576e3a80c2fc3db6ba8b9b4e886acf08766cf5692cd8898a5d305eaf0f595` / `0a08642e5ec79dd50fd77c1f466cebd30215a70032ee20b25cec843cab529426` / `95bf77697eb029d3f09210f7367b2a56439dd4544ec22c183aaa127a3dc31788` |
| `files` / `names` / `previous.json` / `health.json` | `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `4e27fee7d0b83035f6a9ae7ba7a1ca402917fdcef74d919415856c914aa366ad` / `979b89f518c1f1b94adcd14d77cce74171375b25808ab8b29602e2a8968df350` |
| `input/sources.sha256` / `prior.xml` | `6859e149c9f9979b5b3185b7698b84d85aab9d45282f58bf35aeeffc5640a531` / `5e5119b2b1ec59e18e0eb685a21467c9b52bd5bc2e786f22e280a6a8aa865827` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `3fddf3c6…` / `b7631fa4…` / `9cfbbb22…` |
| `observe/result.json` / `observe/observe.sha256` | `e9d7af6c1b21d4d028cab6e4ac0094a0585da64c7f80e2ee8c4fd40d5adeebcd` / `666900d4846308628c1f4f5c26be8f7293e3770868a47c115d0ad09a50e9b203` |
| `ready/result.json` / `ready/ready.sha256` | `607bb6f71560fb6ac7fce3e06a5664300fb9169fc01d3227ad6b9183883bf3d4` / `aba7217c4cc6c07d98e43813c13585eea012205a22a189c9f1f71b45bc2a6e76` |
| `ready/start` / `end` / `read.log` / `rc.log` | `28c314b21de0664f62267f3e9b204f056143fbe6718d90fea6d8b04d1a677c81` / `1668a6ed9a50dc72e0be7af9604e500bbd995dc880271fb28fb05a9f967891d7` / `632328bf7b1ef321ef5c1784dba608637396e260c0956a176a9bfd35a8d3d379` / `e4b1dd690fd7fed80b4a44b5157d31cf653d13666d4ba7ee9ebac6d3741f3c07` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `observe/result.json` (4 чтения), `ready/result.json`,
`ready.sha256`, `sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет
адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных
замеров. Каталог `pin` удаляется после отчёта о блокировке следующего ТЗ; код, планы и старые
отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (288/288), `CONTRACTS=PASS` **297/297**.
Ожидание свежего idle-измерения: `OBSERVED`, `RC=0`, `start_fresh_check=true`, 2 завершённых
HEALTHY 5/0/0, сборка `idle`, отказов участников нет. Строгий преддопуск: `RC=3`, 457 с,
`blocked_by=["XGW_GATEWAY_NOT_HEALTHY","XGW_MEMBERS_UNAVAILABLE","XGW_WATCHDOG_INCOMPLETE"]`;
DEGRADED 4/1/0, `completed=0`, `idle_resets=1`, `longest_idle_s=0`. Поэтому
`READINESS=BLOCKED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `install_possible=false`; итог
задания — **BLOCKED**. Установка R2 не начиналась; рабочая версия и состояние ThinkCentre не
изменены. Для продолжения нужен устойчивый HEALTHY-состав 5/5 в течение 300 с в строгом
преддопуске.
