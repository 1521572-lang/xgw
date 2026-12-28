# ThinkCentre · P1 · Исправление CLI и непрерывное окно измеренных участников (итог: BLOCKED)

**Итог: BLOCKED — контракты исправлены и пройдены (282/282), но строгий преддопуск с ожиданием
окна измеренных участников штатно остановлен: `RC=3` (427 с), `blocked_by=["XGW_GATEWAY_NOT_HEALTHY",
"XGW_MEMBERS_UNAVAILABLE", "XGW_WATCHDOG_INCOMPLETE", "XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`;
в снимке DEGRADED, 4 живых / 1 недоступен / 0 неизмеренных, `completed=0`, `idle_resets=4`.
Установка запрещена; рабочее состояние ThinkCentre не изменялось.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `CONTRACTS=PASS` **282/282** (исправленный `test_cli_passes_wait_for_members` прошёл);
`PRIOR_XML=PASS` (282 имена сохранены; прежнее падение 1 → 0); `READINESS=BLOCKED` (RC=3);
`HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`;
`HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`;
`install_possible=false`; `OVERALL=BLOCKED`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-measured-cli-2026-12-28-d1a4b4f8` |
| SHA ТЗ / SHA-256 карточки | `117df8e355074679148cbd1f39717114a591e0c8` / `0a77873000f3e4c3c1648f5d726e5fb3ba45e6afa2c4db19e39713ba3c7dd225` |
| Кандидат | `d1a4b4f89c654f3b0ed5733bb6c558641371fdd5` |
| Родитель / основа бандла | `2f2a97839624a667d8425146b3239665b474e0a9` / `2f2a97839624a667d8425146b3239665b474e0a9` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-measured-cli-20261228`; `5b5d389d8104cc4c8248d25c625d24e36e8176c913440a166b6ae5f00d225b02` |
| `candidate.tar` / `parent.tar` | `da87b1a955428e78398fcf64e9508e5769f182d25db0daf03630b94f9d2a2eed` / `2f0bb23fc66aa3d23dd936328661aa04582f27d8ceef5e1838fa9415017a43b1` |
| Отчёт R1 (apply-R3) / его ТЗ | `e60b7875605b5bdd859ed543cd334fe63ada9789` / `c44bdc5b08ffe7442c46fa4c9555f6844b0becd0`; MD `291cb161d858357950910880e64ef42a3f5914c85cacd96dd40c0f2da761c5e8`, JSON `36a95a0238f344b89eef2c42867d0a3d529616e2571d81a086abf519dcbcbf2b` |
| Отчёт преддопуска R1 (measured-window) | `af6d84fa6499553e8adb9d412332ffa9ce63427f`; MD `f2029978…`, JSON `7cb397a7…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `c0d6b702404be168ce460f60992788aa11daaeb418f1dc7c9d8c4b7868bafd84`, `identity.json` `14c6132dd131775a47c542c2c1685ef7caa40465ca8a1bb7b1f90c9b44e274de`; `TREE=PASS`: `ok=true`, дельта поставки 0, 1 изменённый файл (`files` `aa6dd680195fdc03220d2a800494402ad473ff9ab6521dc8e02c7924237b78d3`: `tests/test_release_stable_health.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/66` |
| Ref-строки | `d1a4b4f8… refs/heads/codex/mobile-measured-cli-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `0ba4f6a2…` |
| Входы (7) | `candidate.tar` `da87b1a9…`, `names` `3ece6640…`, `previous.json` `36a95a02…`, `health.json` `7cb397a7…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `d37d0374…`; `sources.sha256` `9f8b333a…` |
| Время отчёта | `started_at_utc=2026-12-28T00:33:57Z`, `finished_at_utc=2026-12-28T00:42:27Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `00:33:57–00:34:04Z`; `task^=e60b7875`, `prev^=af6d84fa`, `prev^^=2261038d`, `prev^^^=c44bdc5b`; карточка, бандл, apply-R3-отчёт, measured-window-отчёт (`af6d84fa`), `health.json` (`7cb397a7…`), `previous.json`, `candidate.tar`, `parent.tar`, `files` (1 файл), `names`, `tree` сверены; refs кандидата и обеих целевых веток совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=2f2a9783`; дельта поставки 0; изменён только `tests/test_release_stable_health.py`; `names` 38; цель `candidate_only=66`; `files` `aa6dd680…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `d1a4b4f8…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `9f8b333a…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `af6d84fa` (`d37d0374…`), не изменялся |
| `CONTRACTS` | **PASS** | `00:34:25–00:34:35Z`, `RC=0`: **282/282 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 48, `test_release_stable_health` 83, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22; 10 mobile прошли; исправленный `test_cli_passes_wait_for_members` прошёл; `JUnit` `5b5c9ab8…` |
| `PRIOR_XML` | **PASS** | Прежний `prior.xml` (`d37d0374…`) содержит те же 282 имени: 281 passed, 1 failed (`test_cli_passes_wait_for_members`); после исправления все 282 проходят, потерянных имён 0, прежнее падение закрыто |
| `READINESS` | **BLOCKED** | Один запуск, `00:34:40–00:41:47Z`, `RC=3`, 427 с (`--wait-for-idle-window --wait-for-fresh-members --strict-window --mobile-group`): `window_check.state=BLOCKED`, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY", "XGW_MEMBERS_UNAVAILABLE", "XGW_WATCHDOG_INCOMPLETE", "XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`, `reload_pending_only=false`, `missing_checks=[]`; `health_window`: `required_s=300`, `observed_s=0,0`, `measurement_span_s=0,0`, `longest_idle_s=0,0`, `busy_reads=12`, `idle_resets=4`, `unmeasured_reads=0`, `measurement_resets=0`, `completed=0`, `checkpoints=29`, `repeated=2`, `stable=false`, причина `XGW_GATEWAY_NOT_HEALTHY`; снимок: `DEGRADED`, `ready=false`, 4 живых / 1 недоступен / 0 неизмеренных, причины четырёх кодов, `snapshot_time_state=fresh`, `snapshot_age_s=5,2`, сборка `ready`/`api`, `watchdog_phase=checks`, `dead_member_ages_known=1`, возраст отказа 0,6 с, последняя ротация 2 860,8 с назад; запасные 107/297; доступно 106 запасных, 88 путей (87 прочих) |
| `INSTALLED` (в D) | **PASS (данные)** | `state=BASELINE`; `expected=636`, `matched_baseline=636`, `matched_candidate=599`, `changed=37`, `drift=0`, `missing=0`, `extra=0`; `registered_units` 10/10; systemd 5/5 и повтор 5/5 (`STABLE`), перечитывание 0/0; комплект `VALID/MATCH` 1.0.9; `daemon_snapshot=current`; архивы совпали; ярлыки не проверялись в этом прогоне (не требовались для RC=3) |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена: DEGRADED 4/1/0, `completed=0`, `idle_resets=4`, четыре кода блокировки; установка не разрешена; для продолжения нужно восстановление участника и непрерывное `idle` ≥300 с; наблюдение не повторялось |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Первая ошибка, причина и оценка

- **Первая ошибка:** нет (`first_error=null`); контрактный дефект прошлого кандидата исправлен
  и подтверждён (282/282). Строгий преддопуск штатно вернул `RC=3` из-за естественной
  блокировки готовности: один участник стал недоступен (`XGW_GATEWAY_NOT_HEALTHY`,
  `XGW_MEMBERS_UNAVAILABLE`, `XGW_WATCHDOG_INCOMPLETE`, `XGW_ASSEMBLY_IDLE_UNCONFIRMED`),
  сборка `ready`, окно покоя не набрано (`completed=0`, `idle_resets=4`, `longest_idle_s=0`).
- **Оценка:** это не дефект кода и не ошибка целостности; контракты и привязка корректны.
  Установка R2 не начиналась; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не
  изменялись. Наблюдение не повторялось ради PASS.
- **Чистота:** только Git, чтение входов, контрактные тесты в изолированном окружении и
  один строгий преддопуск (чтение); `sudo`, службы, сеть, правила, режим, настройки, БД и
  подписки не изменялись. Каталог `pin` сохранён до отчёта о блокировке установки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `1b08e5f5e36c2b617214a69b9204bc4b4966af52e64150993e77f2dd5fb8427c` / `14c6132dd131775a47c542c2c1685ef7caa40465ca8a1bb7b1f90c9b44e274de` / `c0d6b702404be168ce460f60992788aa11daaeb418f1dc7c9d8c4b7868bafd84` / `0ba4f6a2411665f171da1d17f5d4d556c00842903e6a12e0366d73f80dbfcee4` |
| `files` / `names` / `previous.json` / `health.json` | `aa6dd680195fdc03220d2a800494402ad473ff9ab6521dc8e02c7924237b78d3` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `36a95a0238f344b89eef2c42867d0a3d529616e2571d81a086abf519dcbcbf2b` / `7cb397a71468da57c3a9a9fe7d302d6e33eade9d1c4694f4d491e0f4cb5c7579` |
| `input/sources.sha256` / `prior.xml` | `9f8b333adaf809ae6e93a7ba3062c2f5f49fcbf8be0d2a54eb04323d9e68a3e5` / `d37d037449b56b302bdaa9037c4ab562d253c941408274566f211f386608d391` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `5b5c9ab8…` / `1cc16958…` / `9cfbbb22…` |
| `ready/result.json` / `ready/ready.sha256` | `d0285ea3806b2bf401378b0fcc771b1d7b3a79539ee7311392189dada426b515` / `0e62f9ed7be4cb8c9cce78c826e0b64b7ecb9f78132816be026b6c5168627e0d` |
| `ready/start` / `end` / `read.log` / `rc.log` | `3f6e948753bcd4d2e18e943952bc4d82855271efda5eac6ae107388f82fa6047` / `ddeddd7b6e553e5f6df64135fcaf8b89a150fb8f6d57fb00b2917942acce0060` / `632328bf7b1ef321ef5c1784dba608637396e260c0956a176a9bfd35a8d3d379` / `9bca9a7f7e5b5b1057ac4c3c77918595506a9922c9d3f5b016512d91fd4abbf4` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `ready/result.json` и `ready.sha256`, `sources.sha256`
сохранены локально; в публикацию не входят. В отчёте нет адресов, имён, идентификаторов,
путей, настроек, ключей, XML, логов, снимков и отдельных замеров. Каталог `pin` удаляется
после отчёта о блокировке следующего ТЗ; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (282 имени сохранены, прежнее падение
закрыто), `CONTRACTS=PASS` **282/282**. Строгий преддопуск: `RC=3`, 427 с,
`blocked_by=["XGW_GATEWAY_NOT_HEALTHY", "XGW_MEMBERS_UNAVAILABLE", "XGW_WATCHDOG_INCOMPLETE",
"XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`; DEGRADED 4/1/0, `completed=0`, `idle_resets=4`,
`longest_idle_s=0`. Поэтому `READINESS=BLOCKED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`install_possible=false`; итог задания — **BLOCKED**. Установка R2 не начиналась; рабочая
версия и состояние ThinkCentre не изменены. Для продолжения нужен момент с полностью
измеренным HEALTHY-составом и непрерывным `idle` ≥300 с.
