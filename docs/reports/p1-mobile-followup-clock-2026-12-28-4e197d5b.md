# ThinkCentre · P1 · Исправление часов follow-up и непрерывное окно готовности (итог: BLOCKED)

**Итог: BLOCKED — контракты исправлены и пройдены (306/306; все 9 follow-up-случаев, включая
семь прежних падений), ожидание свежего `idle`-измерения успешно (`start_fresh_check=true`),
но строгий преддопуск `RC=3` (1806 с): `blocked_by=["XGW_WATCHDOG_INCOMPLETE",
"XGW_ASSEMBLY_IDLE_UNCONFIRMED","XGW_HEALTH_WINDOW_TIMEOUT"]`; сборка оставалась
`ready`/`checks`, максимальное `idle` 147,377 с < 300 с. Установка запрещена; рабочее
состояние ThinkCentre не изменялось.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (297/297 сохранены); `CONTRACTS=PASS` **306/306**;
`OBSERVATION=PASS` (OBSERVED, `start_fresh_check=true`, 5 чтений, 2 завершённых HEALTHY 5/0/0);
`READINESS=BLOCKED` (RC=3, 1806 с); `HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`;
`LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`; `install_possible=false`; `OVERALL=BLOCKED`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-followup-clock-2026-12-28-4e197d5b` |
| SHA ТЗ / SHA-256 карточки | `f7923ab2acac3cc2c29604faabfcdb93dbe7dcad` / `e5696f8eb4614b2b04d9e168921f4955f1173e88c0d7f6e3b47620187585c165` |
| Кандидат | `4e197d5bae06dec6986afe0576cffa48a36bd5f0` |
| Родитель / основа бандла | `0e139eb3b71c5fb7336f2470efbce90b67d9c650` / `0e139eb3b71c5fb7336f2470efbce90b67d9c650` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-followup-clock-20261228`; `79af0b3e6db673569e4fca039ace7d93c3434ccf8b9cd7d09f2509a781cf1afe` |
| `candidate.tar` / `parent.tar` | `f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f` / `ca668460b9aa18f2361dca2742a6e62ee93c28fdae348df8fd424b9988089361` |
| Отчёт R1 (apply-R7) / его ТЗ | `3ecdf66fe052bc6835b8062efa60622950e7954e` / `60fdfdb9b34e3eec3be2417741ecfa5ef6aa40aa`; MD `9eaa8aa2ceff5784fa298326091b7f33eda15a7a9212729d5b11a2ebccaf8544`, JSON `bbebbff717f3ae52dbb10e87038ea75a010c2e33ce6c3b0af2dc27d08c3a92a7` |
| Отчёт преддопуска R1 (failure-followup) | `7758b3f8ed05c60b032060403ded2bf9e5b9160b`; MD `b7d9c5cb…`, JSON `7de151e6…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `218958065ae39d5f03fb5c5671798aab74896c81b1bee2e89dbb126abfccfe6c`, `identity.json` `5ebf6e40f1f3db58170f1446c2f4d1ecc542ea3ffd52a4342e83b7bb333fdb5e`; `TREE=PASS`: `ok=true`, дельта поставки 0, 1 изменённый файл (`files` `aa6dd680195fdc03220d2a800494402ad473ff9ab6521dc8e02c7924237b78d3`: `tests/test_release_stable_health.py` — исправлен общий источник времени), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/70` |
| Ref-строки | `4e197d5b… refs/heads/codex/mobile-followup-clock-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `82669cc9…` |
| Входы (7) | `candidate.tar` `f24dd5a7…`, `names` `3ece6640…`, `previous.json` `bbebbff7…`, `health.json` `7de151e6…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `3fddf3c6…`; `sources.sha256` `7349fe50…` |
| Время отчёта | `started_at_utc=2026-12-28T02:33:30Z`, `finished_at_utc=2026-12-28T03:05:47Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `02:33:30–02:33:36Z`; `task^=3ecdf66f`, `prev^=7758b3f8`, `prev^^=74caeb9b`, `prev^^^=60fdfdb9`; карточка, бандл, apply-R7-отчёт, failure-followup-отчёт (`7758b3f8`), `health.json` (`7de151e6…`), `previous.json`, `candidate.tar`, `parent.tar`, `files` (1 файл), `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=0e139eb3`; дельта поставки 0; изменён только `tests/test_release_stable_health.py`; `names` 38; цель `candidate_only=70`; `files` `aa6dd680…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `4e197d5b…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `7349fe50…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `85b8f3fe` (`3fddf3c6…`), не изменялся |
| `CONTRACTS` | **PASS** | `02:33:56–02:34:07Z`, `RC=0`: **306/306 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 63, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; **9/9 follow-up-случаев прошли** (включая 7 прежних падений: `preserves_blocker_at_next_completion[alive/dead/unmeasured/removed]`, `same_measurement_is_not_new_health_evidence`, `timeout_never_reopens_window`, `discards_comparison_after_daemon_change`); `JUnit` `d7258142…` |
| `PRIOR_XML` | **PASS** | Прежние **297/297** сохранены и проходят; добавлено 9 случаев в `test_release_stable_health`; 0 потерянных |
| `OBSERVATION` | **PASS (OBSERVED)** | `02:34:01–02:34:44Z`, `RC=0`, 43 с; `--wait-for-idle-start`: 5 чтений (2 завершённых + 3 промежуточных + 0 повторов), `idle_start_limit_s=600`, **`start_fresh_check=true`**; завершённые состояния: HEALTHY 2; решения: `changed_config` 1, `state_not_eligible` 1; `checkpoint_failures={"pending":0}`; `events={}`; последний снимок (40,02 с): HEALTHY 5/0/0, issues `[]`, сборка `idle`/`api`, watchdog `complete`; журнал `OBSERVED` |
| `READINESS` | **BLOCKED** | Один запуск, `02:34:59–03:05:05Z`, `RC=3`, **1806 с**: `blocked_by=["XGW_WATCHDOG_INCOMPLETE","XGW_ASSEMBLY_IDLE_UNCONFIRMED","XGW_HEALTH_WINDOW_TIMEOUT"]`, `window_check.state=BLOCKED`, `missing_checks=[]`, `reload_pending_only=false`; `health_window`: `required_s=300`, `observed_s=0,0`, `measurement_span_s=0,0`, `longest_idle_s=147,377`, `busy_reads=46`, `idle_resets=9`, `unmeasured_reads=0`, `measurement_resets=0`, `completed=0`, `checkpoints=122`, `repeated=8`, `stable=false`, причина `XGW_HEALTH_WINDOW_TIMEOUT`; снимок: `HEALTHY`, `ready=false`, 5 живых / 0 недоступных / 0 неизмеренных, причины `XGW_WATCHDOG_INCOMPLETE` и `XGW_ASSEMBLY_IDLE_UNCONFIRMED`, `snapshot_time_state=fresh`, `snapshot_age_s=8,4`; сборка `ready`/`api`, watchdog `checks`, последняя ротация 11456,2 с назад, запасные 120/297, путей 98 (97 прочих); `member_followup` отсутствует (отказов участников в окне не было); дерево `BASELINE` 636/636, 37 отличий, 599 совпадений; 10/10 юнитов; systemd 5/5 дважды (`STABLE`), перечитывание 0/0; комплект `VALID/MATCH` 1.0.9; `daemon=current`; ярлыки и сессия `MATCH` |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена: сборка периодически `ready`/`checks`, максимальное `idle` 147,377 с < 300 с, `completed=0`, `idle_resets=9`, три кода блокировки; установка не разрешена; преддопуск не повторялся |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Причина и оценка

- **Первая ошибка:** нет (`first_error=null`); исправление часов в тестах подтверждено —
  контракты 306/306, все 9 follow-up-случаев проходят, ожидание idle-измерения успешно
  (`start_fresh_check=true`, сборка `idle`, HEALTHY 5/0/0). Строгий преддопуск штатно вернул
  `RC=3` по таймауту 30-минутного окна: участники всё это время были HEALTHY 5/0/0, но
  сборка циклически переходила в `ready`/`checks`, ни разу не удержав `idle` 300 с
  (`longest_idle_s=147,377`, `idle_resets=9`, `completed=0`); `member_followup` не
  потребовался. Это естественная блокировка готовности, не дефект кода и не ошибка
  целостности.
- **Следствие:** `READINESS=BLOCKED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`; установка R2 не
  начиналась; рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись;
  наблюдение и преддопуск не повторялись ради PASS.
- **Чистота:** только Git, чтение входов, контрактные тесты в изолированном окружении,
  одно наблюдение и один строгий преддопуск (чтение); `sudo`, службы, сеть, правила, режим,
  настройки, БД и подписки не изменялись. Каталог `pin` сохранён до отчёта о блокировке
  установки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `527fb36bfb73eaa72dad4639e7f2376199bb414e0222331dc86bd31c0c07a8eb` / `5ebf6e40f1f3db58170f1446c2f4d1ecc542ea3ffd52a4342e83b7bb333fdb5e` / `218958065ae39d5f03fb5c5671798aab74896c81b1bee2e89dbb126abfccfe6c` / `82669cc94b0a91942c6fd2ecf66c210198e091783bfe2e1d9d6bda64577af034` |
| `files` / `names` / `previous.json` / `health.json` | `aa6dd680195fdc03220d2a800494402ad473ff9ab6521dc8e02c7924237b78d3` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `bbebbff717f3ae52dbb10e87038ea75a010c2e33ce6c3b0af2dc27d08c3a92a7` / `7de151e613c2abb7aecc416965f04906d75d3b5f45b8a2672c2310eea1101076` |
| `input/sources.sha256` / `prior.xml` | `7349fe50b010ce231186e922cb593aa323d398cccd8ee5d8a62dada13fe093f8` / `3fddf3c6e52ee92894f6e39d741eeb4db541899845aa82bfe258b46f65bb7d6d` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `d725814263f5ab7cb45cb149a1f338c35eebe98b99118600e1839fb13576f06c` / `a43f6583bbb633f3af99f50166cb9e9d6cd12def6ee5f54263b7ee2fd183a9d1` / `9cfbbb22c5db7ebe7a5dc2eb08e02d152c53b666dd4f49a8be2399354cf9c1f4` |
| `observe/result.json` / `observe/observe.sha256` | `2d13e521a5ca4fcc0c1c9e9f38790799628a64ddda3e5e63b638913a55539e13` / `c0b3de23716574407340bcf3a38cf202657d1b4e55f0043cb9db1f4b6db7d6fc` |
| `ready/result.json` / `ready/ready.sha256` | `e01b8c0ff66c83fa7fc94873e1d3ca8e2e2a3626fbd482e2360c94416231b55c` / `35a8f9f98438e19b06c7908ea117dffe24c5928a6c4684d9c3eed93b789c7529` |
| `ready/start` / `end` / `read.log` / `rc.log` | `1236fbbd296ca675e3932ac5c15b304ab40e789d070f896a260af5cb5dea30ce` / `27242de43d201d8d3c818d7f63cb6fb09928f2c464019111afc5e403c0d8df73` / `632328bf7b1ef321ef5c1784dba608637396e260c0956a176a9bfd35a8d3d379` / `661f6f04a016120bbe5440dbe55f1ddbea6e4df622d58c98cd324a1f34698a5e` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `observe/result.json` (5 чтений), `ready/result.json`,
`ready.sha256`, `sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет
адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных
замеров. Каталог `pin` удаляется после отчёта о блокировке следующего ТЗ; код, планы и старые
отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (297/297), `CONTRACTS=PASS` **306/306**
(follow-up 9/9, семь прежних падений закрыты). Ожидание idle-измерения: `OBSERVED`, `RC=0`,
`start_fresh_check=true`, 2 завершённых HEALTHY 5/0/0, сборка `idle`. Строгий преддопуск:
`RC=3`, 1806 с, `blocked_by=["XGW_WATCHDOG_INCOMPLETE","XGW_ASSEMBLY_IDLE_UNCONFIRMED",
"XGW_HEALTH_WINDOW_TIMEOUT"]`; HEALTHY 5/0/0, но сборка `ready`/`checks`, `longest_idle_s=147,377`,
`idle_resets=9`, `completed=0`, `member_followup` не потребовался. Поэтому
`READINESS=BLOCKED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `install_possible=false`; итог
задания — **BLOCKED**. Установка R2 не начиналась; рабочая версия и состояние ThinkCentre не
изменены. Для продолжения нужен период, когда сборка остаётся `idle` не менее 300 с при
HEALTHY 5/5, и затем новое окно установки с резервной копией и местной консолью.
