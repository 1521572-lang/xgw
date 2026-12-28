# ThinkCentre · P1 · Активность профилей и готовность к установке R2 (итог: BLOCKED)

**Итог: BLOCKED — контракты 326/326 прошли, но наблюдение `--wait-for-profile-quiet`
остановлено на первом же снимке (`RC=3`, 2 с): снимок DEGRADED 4/1/0,
`XGW_GATEWAY_NOT_HEALTHY` / `XGW_MEMBERS_UNAVAILABLE` / `XGW_ASSEMBLY_IDLE_UNCONFIRMED`;
профильная активность не набрала ни одного чтения (0 сэмплов), готовность не подтверждена.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (316/316 сохранены); `CONTRACTS=PASS` **326/326**;
`OBSERVATION=BLOCKED` (RC=3; `start_fresh_check=false`); `READINESS=SKIPPED`;
`HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`;
`HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`;
`DAY_SELECTIVE=NOT_RUN`; `install_possible=false`; `OVERALL=BLOCKED`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-profile-quiet-2026-12-28-2271ca80` |
| SHA ТЗ / SHA-256 карточки | `1d42765342bab302323edb864cb2b56b857c2290` / `2874dfc00232f6a88b699f4bee193bfbf913a0dc84d36e73449fbae7f41d49fc` |
| Кандидат | `2271ca80f81f8b1cc1d25b31c23fd113ce82e152` |
| Родитель / основа бандла | `e61ed44e852ec4f1b7a427391b95b9f26b95d89c` / `e61ed44e852ec4f1b7a427391b95b9f26b95d89c` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-profile-quiet-20261228`; `42795e1356d9e8918bd758b539869f139b144075fc0e6ea5df53d17bb024b525` |
| `candidate.tar` / `parent.tar` | `72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75` / `29ddce9ab555582e4ab509374b3c2034bbe25b513bd7359520e700a63353e28f` |
| Отчёт R1 (apply-R9) / его ТЗ | `0ff2fa8df93aeed2d0b4a4712bbae56e26335e10` / `3ca53773a94af04fc3b42bca54126a1eecb1fb47`; MD `d135e7f5fd3cc4bac9ad3b598b298fd3f02721688b42521bd58efa2df2a802cd`, JSON `e83409f4ba60fc7f1f550b87633850bcefb47b0b8620a7c3add3149d1016227f` |
| Отчёт преддопуска R1 (assembly-history) | `0ff2fa8df93aeed2d0b4a4712bbae56e26335e10`; MD `d135e7f5fd3cc4bac9ad3b598b298fd3f02721688b42521bd58efa2df2a802cd`, JSON `e83409f4ba60fc7f1f550b87633850bcefb47b0b8620a7c3add3149d1016227f` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `ff638838c9b5efa51f54a158838998177f31c4661510ad68acc5b5042193d396`, `identity.json` `6b4ef0064789a510400c3f223eeea1b5dfed2a73e39aeaaee3ac8fedfa4cd6c9`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117`: `release_health_watch.py`, `tests/test_release_health_watch.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/72` |
| Ref-строки | `2271ca80… refs/heads/codex/mobile-profile-quiet-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `c4911894…` |
| Входы (7) | `candidate.tar` `72183b2c…`, `names` `3ece6640…`, `previous.json` `e83409f4…`, `health.json` `9a74805a…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `93758c04…`; `sources.sha256` `9ae122cd…` |
| Время отчёта | `started_at_utc=2026-12-28T05:22:38Z`, `finished_at_utc=2026-12-28T05:23:32Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `05:22:38–05:22:52Z`; `task^=0ff2fa8d`, `prev^=aead0f72`, `prev^^=3ca53773`, `prev^^^=600034d2`, `prev^^^^=102c7f10`; карточка, бандл, assembly-history-отчёт (`0ff2fa8d`), followup-clock-отчёт (`102c7f10`), `health.json` (`9a74805a…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=e61ed44e`; дельта поставки 0; изменены наблюдатель и его тесты; `names` 38; цель `candidate_only=72`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `2271ca80…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `9ae122cd…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `0ff2fa8d` (`93758c04…`), не изменялся |
| `CONTRACTS` | **PASS** | `05:23:09–05:23:17Z`, `RC=0`: **326/326 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 78, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 25, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `826a12ca…` |
| `PRIOR_XML` | **PASS** | Прежние **316/316** сохранены и проходят; добавлено 10 случаев в `test_release_health_watch`; 0 потерянных |
| `OBSERVATION` | **BLOCKED** | Один запуск `--wait-for-profile-quiet`: `05:22:58–05:23:00Z`, `RC=3`, 2 с; `status=BLOCKED`, `profile_quiet_limit_s=1800`, `reason=XGW_GATEWAY_NOT_HEALTHY`, `start_fresh_check=false`; 1 чтение (1 завершённое, 0 промежуточных, 0 повторов); снимок: `DEGRADED`, 4 живых / 1 недоступен / 0 неизмеренных, issues `["XGW_GATEWAY_NOT_HEALTHY","XGW_MEMBERS_UNAVAILABLE","XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`, `elapsed_s=0,01`; `profile_activity`: `builds=0`, `changes={}`, `distinct={"members":0,"spares":0}`, `current_s=0`, `longest_s=0`, `samples=0`, `resets=0`; `checkpoint_failures={"pending":0}`, `events={}`, журнал `SKIPPED` (не читался) |
| `READINESS` | **SKIPPED** | не запускался: `start_fresh_check=false` и `RC=3`; 0 запусков; `READINESS=SKIPPED` |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена: первый же снимок DEGRADED 4/1/0; профильная активность не измерялась (0 сэмплов); установка не разрешена; наблюдение не повторялось |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Причина и оценка

- **Первая ошибка:** нет (`first_error=null`); контракты 326/326, привязка и целостность
  корректны. Наблюдение `--wait-for-profile-quiet` штатно остановилось на первом снимке:
  `DEGRADED` 4/1/0 (`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`,
  `XGW_ASSEMBLY_IDLE_UNCONFIRMED`), `start_fresh_check=false`; профильная активность
  (`members`/`spares`, счётчик сборок) не успела набрать ни одного сэмпла, журнал не
  читался (`SKIPPED`).
- **Оценка:** естественная блокировка готовности из-за недоступности участника на момент
  старта; это не дефект кода и не ошибка целостности. Наблюдение не повторялось; строгий
  преддопуск не запускался. Установка R2 не начиналась; рабочая версия `b5cbbdeb`/v0.2.0 и
  состояние ThinkCentre не изменялись.
- **Чистота:** только Git, чтение входов, контрактные тесты в изолированном окружении и
  одно наблюдение (чтение); `sudo`, службы, сеть, правила, режим, настройки, БД и подписки
  не изменялись. Каталог `pin` сохранён до отчёта о блокировке установки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `748c611bdd93880226a09923c7a690ef732e34f9fb0ed7e5d3d3314e2ec769e0` / `6b4ef0064789a510400c3f223eeea1b5dfed2a73e39aeaaee3ac8fedfa4cd6c9` / `ff638838c9b5efa51f54a158838998177f31c4661510ad68acc5b5042193d396` / `c4911894c0180e0d8ef16733263ab9883e73d4e237c169cbb63cbbcaf5862bd7` |
| `files` / `names` / `previous.json` / `health.json` | `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `e83409f4ba60fc7f1f550b87633850bcefb47b0b8620a7c3add3149d1016227f` / `9a74805a821707c00bc69c746ee9dc05b8e513756d6bb34cb6323989f178baa2` |
| `input/sources.sha256` / `prior.xml` | `9ae122cd0aa5fd955d326aa38cf007d27de863204807421352221a4bd9a0c4e8` / `93758c0444ad5c9100bcee8945922b2099e60edd7e3150faa610c7a0e60c55ea` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `826a12ca5d61ad70f9a7f559f89fa95121cd7cc9c64408afea212af310c28c26` / `00fe105c44ac5dda3521994f420ce63ee26bc751057c64654180cea9a35e1119` / `9cfbbb22c5db7ebe7a5dc2eb08e02d152c53b666dd4f49a8be2399354cf9c1f4` |
| `observe/result.json` / `observe/observe.sha256` | `165907a4836bfe197656ffd977c7981b10ed39e2aa9e402d5d2beca414344937` / `72002601fff4fa8ac3b097c67ee0125a994c688e04c06d842a2f2d428c435694` |
| `observe/start` / `end` / `rc.log` | `c6f84842f7b24f3e2dbbcd40ba0adec8b8f850b191bc2de35224f3be842962b9` / `835a1427dd9e50eb167ffa6eb0063f190263dda1108e5653e7d86aa00f1868b3` / `9b852402ab3d29667d758e68febf3b8c92052b3a3e7ee3389574ed52bb949bc4` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `observe/result.json` (1 чтение), `observe.sha256`,
`sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после отчёта о блокировке следующего ТЗ; код, планы и старые отчёты
не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (316/316), `CONTRACTS=PASS` **326/326**.
Наблюдение `--wait-for-profile-quiet`: `BLOCKED`, `RC=3`, 2 с, `start_fresh_check=false`;
первый снимок DEGRADED 4/1/0 (`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`,
`XGW_ASSEMBLY_IDLE_UNCONFIRMED`), профильная активность — 0 сэмплов, журнал `SKIPPED`.
Поэтому `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `install_possible=false`;
итог задания — **BLOCKED**. Установка R2 не начиналась; рабочая версия и состояние
ThinkCentre не изменены. Для продолжения нужен HEALTHY-состав (5/5) на старте наблюдения,
естественный период ≥300 с без изменений профилей и сборок, затем строгий
`HOST_READY=PASS` и новое окно установки с резервной копией и местной консолью.
