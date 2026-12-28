# ThinkCentre · P1 · Профили и состояние участников при DEGRADED (итог: PASS)

**Итог: PASS — привязка, контракты (334/334) и пассивное 20-минутное наблюдение
`--profile-trace` выполнены (`OBSERVED`, `RC=0`, 121 чтение): один участник однократно стал
недоступен и восстановился; состав группы не менялся; профили участников не менялись;
профили запасных менялись 19 раз у 7 разных запасных; 19 сборок (17 завершено, 1 отброшена,
последним событием — `build_started`); непрерывный покой не превысил 199,797 с.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (326/326 сохранены); `CONTRACTS=PASS` **334/334**;
`OBSERVATION=PASS` (OBSERVED); `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `install_possible=false`; установка по этому ТЗ не выполнялась;
`OVERALL=PASS`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-profile-trace-2026-12-28-fd97bd18` |
| SHA ТЗ / SHA-256 карточки | `2f591a01d3d38d70a7404a807a63ab805ba5257f` / `d4c9cb13e1417d4901d66c6978e31d952fcef4c914911cec1260d0a52e1fed90` |
| Кандидат | `fd97bd1896cabb908c95a58c513e2a2d38581478` |
| Родитель / основа бандла | `2271ca80f81f8b1cc1d25b31c23fd113ce82e152` / `2271ca80f81f8b1cc1d25b31c23fd113ce82e152` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-profile-trace-20261228`; `629a9771588d93b9928a3914fd8bb949eab4d4f16917c68508339f5aed5a2d24` |
| `candidate.tar` / `parent.tar` | `9b19ee6e1765c285de9b6872cab5addd9ed7452fe8582e25b2a389b3a9fef14c` / `72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75` |
| Отчёт R1 (apply-R9) / его ТЗ | `61e0279953a2bc3254efc12e5f437ba89714db99` / `1432d2aa7bd0c2a462cc1f5c4ac9b37093cb1fc9`; MD `6f75f8bc483471163b095939cafb805105cc9e4b38c2a921fbc9ad2ff9722a76`, JSON `ed8b4350d9ce14d0271aa37810e6f6113692a8d2d037b6a788412b8d52216b19` |
| Отчёт преддопуска R1 (profile-quiet) | `a3954d2f3808608d879abaaec3987733e9352337`; MD `e9f9b44b…`, JSON `41868559…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `2ce15a0ec3a6faf6e4e026b00824c5e851d32633c4b9d491c4b83e154f65ca90`, `identity.json` `18d3b895ba19d28409e5edcec00b13ef901bdc7c2e0b7cb03cfaea39d57ef0ce`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117`: `release_health_watch.py`, `tests/test_release_health_watch.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/73` |
| Ref-строки | `fd97bd18… refs/heads/codex/mobile-profile-trace-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `f6b3d26d…` |
| Входы (7) | `candidate.tar` `9b19ee6e…`, `names` `3ece6640…`, `previous.json` `ed8b4350…`, `health.json` `41868559…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `826a12ca…`; `sources.sha256` `6910be68…` |
| Время отчёта | `started_at_utc=2026-12-28T05:42:32Z`, `finished_at_utc=2026-12-28T06:03:40Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `05:42:32–05:42:47Z`; `task^=61e02799`, `prev^=a3954d2f`, `prev^^=149e949a`, `prev^^^=1432d2aa`, `prior^=1d427653`; карточка, бандл, apply-R9-отчёт (`61e02799`), profile-quiet-отчёт (`a3954d2f`), `health.json` (`41868559…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=2271ca80`; дельта поставки 0; изменены наблюдатель и его тесты; `names` 38; цель `candidate_only=73`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `fd97bd18…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `6910be68…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `a3954d2f` (`826a12ca…`), не изменялся |
| `CONTRACTS` | **PASS** | `05:43:02–05:43:11Z`, `RC=0`: **334/334 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 86, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 25, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `e31e580a…` |
| `PRIOR_XML` | **PASS** | Прежние **326/326** сохранены и проходят; добавлено 8 случаев в `test_release_health_watch`; 0 потерянных |
| `OBSERVATION` | **PASS (OBSERVED)** | Один запуск `--rotation-journal --profile-trace`: `05:42:53–06:02:55Z`, `RC=0`, 1202 с; `status=OBSERVED`, `start_fresh_check=false`, `profile_trace_limit_s=1200`, 121 чтение (35 завершённых + 68 промежуточных + 18 повторов); подробности ниже |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; состояние ThinkCentre не изменялось |

## Наблюдение за участниками, профилями и сборками

- **Снимки:** завершённые — 35 (HEALTHY 34, DEGRADED 1); решения: `changed_config` 16,
  `state_not_eligible` 18, `no_plan` 1; промежуточные — 68, повторы — 18.
  `checkpoint_failures={"dead":1,"pending":0}`; события: `alive_to_dead=1`, `dead_to_alive=1`;
  `events` иных типов нет.
- **Отказ участника:** на завершённых снимках недоступность зафиксирована **1 раз**
  (`unavailable_complete_reads=1`), затронут **1 разный участник**
  (`unavailable_distinct=1`); затем тот же участник восстановился (`dead_to_alive=1`);
  удалений/замен и разрывов состава не зафиксировано (`removed=0`, `gap=0`; `distinct.members=0`
  по сменам профиля; 5/0/0 на последнем и последнем завершённом снимках).
- **Профили по ролям:** у **участников** изменений профиля нет (`changes.members` отсутствует,
  `distinct.members=0`); у **запасных** — **19 изменений у 7 разных запасных**
  (`changes.spares=19`, `distinct.spares=7`); `unavailable_with_profile_changes=0` — у
  недоступного участника изменений профиля не было. Смена профиля запасного и отказ
  участника — совпадение в периоде, а не доказанная причина.
- **Сборки и покой:** `profile_activity.builds=19`; непрерывный покой: `longest_s=199,797` с
  (<300), `current_s=0`, `resets=4`, `required_s=300`, `samples=121`. Последний завершённый
  снимок (1130,01 с) — HEALTHY 5/0/0, issues `[]`; последний снимок (1200,02 с,
  промежуточный) — HEALTHY 5/0/0, issues `["XGW_ASSEMBLY_IDLE_UNCONFIRMED"]`.
- **Журнал:** `OBSERVED`, 568 записей; события: `build_started=19`, `build_finished=17`,
  `build_discarded=1`, `generation_changed=1`, `generation_prepare_failed=0`,
  `rotation_build_error=0`, `rotation_committed=0`, `watchdog_error=0`; источники:
  `profile_apply` через API — **17** (`related_changes.profile_apply`: api 17, failed/rejected/
  restart/rollback/unchanged/unknown — 0; `rating_rebalance_apply` и `rotation_apply` — 0;
  предложений 0); подготовки генерации — все причины 0. Из 19 начатых сборок 17 завершены и
  1 отброшена; последним распознанным событием был `build_started`, т.е. одна сборка на конце
  интервала оставалась незавершённой.
- **Оценка:** чтение полное (121/121), процесс не менялся, время не нарушено; отказ участника
  однократный и с восстановлением, состав не менялся; профили участников стабильны, менялись
  только запасные; сборки идут регулярно, покой <300 с. Наблюдение не заменяет преддопуск и
  не подтверждает готовность.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `a9daa685851c0fca1d2aed1c5ba5c459de8a6d6504cd4c1514c100154baa2083` / `18d3b895ba19d28409e5edcec00b13ef901bdc7c2e0b7cb03cfaea39d57ef0ce` / `2ce15a0ec3a6faf6e4e026b00824c5e851d32633c4b9d491c4b83e154f65ca90` / `f6b3d26d1fcd7b5358ab47dcdb4872101bab1d513f852061f765e1420be0c882` |
| `files` / `names` / `previous.json` / `health.json` | `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `ed8b4350d9ce14d0271aa37810e6f6113692a8d2d037b6a788412b8d52216b19` / `4186855991dfa026410ecb68c5ca1c637e2ac5366c96ab028f149fff9899699b` |
| `input/sources.sha256` / `prior.xml` | `6910be68278f7c25c1535c7639e18f0c85a5d301ff4cda89e5ef6d2d4770933d` / `826a12ca5d61ad70f9a7f559f89fa95121cd7cc9c64408afea212af310c28c26` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `e31e580ad19c8bfe298d9776fb75bc391980edc4d9b9a54f673b7fdebffb5a7a` / `5af4227b4247c88135dd51eb8a6ddef9592dbe89f68c91e72159a55244d59294` / `9cfbbb22c5db7ebe7a5dc2eb08e02d152c53b666dd4f49a8be2399354cf9c1f4` |
| `observe/result.json` / `observe/observe.sha256` | `55fb4012d1adbca85e7ae0ae36dd6b323f389f5db58f21438922aab88a748292` / `d94e652b0a8563da944455e1bbe76ab57108e914b390dffaccf8d44379cc9516` |
| `observe/start` / `end` / `rc.log` | `9ad50693fae2be7a07cd679fa687fe1b8d662345344a4be17fbd671fb2e6a656` / `afcee860dac95791c2eba4bbec247756d694358a36921c8dcc18f879ca3e2f96` / `1e7da17883205d99a696ae62b9919aac436257fd6cdb27953134d89bd5257a14` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `observe/result.json` (121 чтение), `observe.sha256` и
`sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (326/326), `CONTRACTS=PASS` **334/334**.
Наблюдение `--profile-trace`: `OBSERVED`, `RC=0`, 121 чтение; 35 завершённых снимков
(34 HEALTHY, 1 DEGRADED); один участник однократно недоступен и восстановился, состав не
менялся; профили участников не менялись, у запасных 19 изменений у 7 разных запасных;
19 сборок (17 завершено, 1 отброшена, 1 оставалась открытой на конце), 17 применений
`profile_apply` через API; непрерывный покой максимум 199,797 с (<300), 4 сброса.
`READINESS`, `HOST_READY`, `APPLY`, `HOST_SUDO` — пропущены; `install_possible=false`; итог
задания — **PASS**. Установка R2 не начиналась; рабочая версия и состояние ThinkCentre не
изменены. Для продолжения нужен HEALTHY-состав 5/5 и естественный период ≥300 с без
изменений профилей и сборок, затем строгий `HOST_READY=PASS` и новое окно установки.
