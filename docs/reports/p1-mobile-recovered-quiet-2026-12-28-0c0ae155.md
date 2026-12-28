# ThinkCentre · P1 · Устойчивое состояние после восстановления и готовность к R2 (итог: BLOCKED)

**Итог: BLOCKED — контракты 346/346 прошли, но наблюдение `--wait-for-recovered-quiet`
за 90 минут не набрало непрерывных 300 с: `RC=3`, `XGW_PROFILE_QUIET_TIMEOUT`,
`start_fresh_check=false`; участник дважды отказывал и дважды восстанавливался (повторный
отказ после восстановления — 1), профили запасных менялись 143 раза у 36 разных запасных,
сборок 115; максимальный покой 160,003 с.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (334/334 сохранены); `CONTRACTS=PASS` **346/346**;
`OBSERVATION=BLOCKED` (RC=3, 90 мин); `READINESS=SKIPPED`; `HOST_READY=BLOCKED`;
`APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`;
`LIVE_RUSTDESK=NOT_RUN`; `LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`;
`install_possible=false`; `OVERALL=BLOCKED`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-recovered-quiet-2026-12-28-0c0ae155` |
| SHA ТЗ / SHA-256 карточки | `e167d5b263b3a4af7061a41646d6d3247d753d4b` / `a731f82c0f66be5b9010b2ebb0562aeb08b22398f951b6f25fd11776d6802e5b` |
| Кандидат | `0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae` |
| Родитель / основа бандла | `fd97bd1896cabb908c95a58c513e2a2d38581478` / `fd97bd1896cabb908c95a58c513e2a2d38581478` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-recovered-quiet-20261228`; `b76087cd9f2ad025d46edca8aa7e8b83f379639cf28aa0c1cda563a6f672e24c` |
| `candidate.tar` / `parent.tar` | `b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7` / `9b19ee6e1765c285de9b6872cab5addd9ed7452fe8582e25b2a389b3a9fef14c` |
| Отчёт R1 (apply-R10) / его ТЗ | `c67ce702ee513ebd5a237b3ea353ef133238d056` / `2f591a01d3d38d70a7404a807a63ab805ba5257f`; MD `33e99025ca85c0ba65c011a32fbe59ccc67561434f396bb9ef411955ffc9be7e`, JSON `475dec072a30c15af852d6c8246d80dedd5e604d59428ae7c30a9404288be822` |
| Отчёт преддопуска R1 (profile-trace) | `c67ce702ee513ebd5a237b3ea353ef133238d056`; MD `33e99025ca85c0ba65c011a32fbe59ccc67561434f396bb9ef411955ffc9be7e`, JSON `475dec072a30c15af852d6c8246d80dedd5e604d59428ae7c30a9404288be822` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `b12ae58385b9317c899b58120928fbe11b5efb0f828cf60e943d16941f38a3cf`, `identity.json` `0ead30d0add1c0c887476749d6c2a3591e8fc5a66ee142ba308ae34b518e3fb5`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117`: `release_health_watch.py`, `tests/test_release_health_watch.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/74` |
| Ref-строки | `0c0ae155… refs/heads/codex/mobile-recovered-quiet-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `d94fd2c1…` |
| Входы (7) | `candidate.tar` `b36479e9…`, `names` `3ece6640…`, `previous.json` `475dec07…`, `health.json` `41868559…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `e31e580a…`; `sources.sha256` `23cb8aa2…` |
| Время отчёта | `started_at_utc=2026-12-28T06:22:35Z`, `finished_at_utc=2026-12-28T07:53:46Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `06:22:35–06:22:50Z`; `task^=c67ce702`, `prev^=02a8a94b`, `prev^^=2f591a01`, `prev^^^=61e02799`, `prev^^^^=a3954d2f`; карточка, бандл, profile-trace-отчёт (`c67ce702`), profile-quiet-отчёт (`a3954d2f`), `health.json` (`41868559…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=fd97bd18`; дельта поставки 0; изменены наблюдатель и его тесты; `names` 38; цель `candidate_only=74`; `files` `a9503015…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `0c0ae155…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `23cb8aa2…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `c67ce702` (`e31e580a…`), не изменялся |
| `CONTRACTS` | **PASS** | `06:23:24–06:23:33Z`, `RC=0`: **346/346 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 98, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 25, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `5db50636…` |
| `PRIOR_XML` | **PASS** | Прежние **334/334** сохранены и проходят; добавлено 12 случаев в `test_release_health_watch`; 0 потерянных |
| `OBSERVATION` | **BLOCKED** | Один запуск `--wait-for-recovered-quiet`: `06:22:59–07:53:03Z`, `RC=3`, 5402 с (лимит 5400); `status=BLOCKED`, `reason=XGW_PROFILE_QUIET_TIMEOUT`, `start_fresh_check=false`; 541 чтение (166 завершённых + 312 промежуточных + 63 повтора); подробности ниже |
| `READINESS` | **SKIPPED** | не запускался: `RC=3`, `start_fresh_check=false`; 0 запусков; `READINESS=SKIPPED` |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена: 90 минут без непрерывных 300 с покоя; установка не разрешена; наблюдение не повторялось |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Наблюдение за восстановлением и покоем (90 минут)

- **Снимки:** 541 чтение (166 завершённых + 312 промежуточных + 63 повтора); завершённые
  состояния: HEALTHY 164, DEGRADED 2; решения: `changed_config` 93, `state_not_eligible` 72,
  `no_plan` 1. `checkpoint_failures={"alive":1,"dead":2,"pending":0}`; события:
  `alive_to_dead=2`, `dead_to_alive=2`, `failed_again_after_recovery=1`.
- **Участник:** недоступность на завершённых снимках — 2 чтения, затронут **1 разный
  участник** (`unavailable_distinct=1`); он восстановился дважды и один раз отказал снова
  после восстановления; удалений/замен и разрывов состава нет; последний и последний
  завершённый снимки — HEALTHY 5/0/0, issues `[]`. Профиль участников не менялся
  (`changes.members` отсутствует, `distinct.members=0`); у недоступного участника изменений
  профиля не было (`unavailable_with_profile_changes=0`).
- **Профили запасных:** **143 изменения у 36 разных запасных** (`changes.spares=143`,
  `distinct.spares=36`). Сборки: `builds=115`; непрерывный покой: `longest_s=160,003` с
  (<300), `current_s=0`, `resets=7`, `required_s=300`, `samples=540`.
- **Журнал:** `OBSERVED`, 3955 записей; события: `build_started=115`, `build_finished=100`,
  `build_discarded=15`, `generation_changed=6`, `generation_prepare_failed=0`,
  `rotation_build_error=0`, `rotation_committed=0`, `watchdog_error=0`; источники:
  `profile_apply` через API — **100**; подготовки генерации — все причины 0.
- **Блокеры:** завершённые (166): `assembly_not_idle` 53, `assembly_only` 52,
  `changed_config` 93, `degraded_changed_config` 1, `healthy_with_issues` 52, `unavailable` 2,
  `without_issues` 112; промежуточные (312): `assembly_not_idle` 95, `assembly_only` 89,
  `healthy_with_issues` 89, `unavailable` 8, `without_issues` 215; повторы (63):
  `assembly_not_idle` 1, `assembly_only` 1, `healthy_with_issues` 1, `unavailable` 1,
  `without_issues` 61.
- **Оценка:** чтение полное (541/541), процесс не менялся, время не нарушено; участник
  восстанавливался, но за 90 минут не сложилось 300 с без отказов, занятых сборок и смен
  профилей: сборки шли постоянно (115), профили запасных менялись (143 у 36), максимальный
  покой 160,003 с. Наблюдение штатно завершилось по лимиту 90 минут; преддопуск не
  запускался; наблюдение не повторялось.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `15cfed11342b6ed05667ed7814cfa6132908415091a4cba4d17ea4380e299669` / `0ead30d0add1c0c887476749d6c2a3591e8fc5a66ee142ba308ae34b518e3fb5` / `b12ae58385b9317c899b58120928fbe11b5efb0f828cf60e943d16941f38a3cf` / `d94fd2c16f036bc49a5e5ec6f0485e642476a1451cd4c164de4a3207611be6fb` |
| `files` / `names` / `previous.json` / `health.json` | `a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `475dec072a30c15af852d6c8246d80dedd5e604d59428ae7c30a9404288be822` / `4186855991dfa026410ecb68c5ca1c637e2ac5366c96ab028f149fff9899699b` |
| `input/sources.sha256` / `prior.xml` | `23cb8aa273c351f7fa5ab0ffbbf11cfb9af97b4554ac14549b22ae7624ccf445` / `e31e580ad19c8bfe298d9776fb75bc391980edc4d9b9a54f673b7fdebffb5a7a` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `5db506364d860b3eb2fc4157d129de444ec2f212799062a9af8065e2c6fe0340` / `a6a101381258a8b827a3695905f1a5f4bf66d1f8b3452773ad638b88b83b777b` / `9cfbbb22c5db7ebe7a5dc2eb08e02d152c53b666dd4f49a8be2399354cf9c1f4` |
| `observe/result.json` / `observe/observe.sha256` | `f5d983cb9b5ff50e54fd9c4288505405aa52e370ff72e209a808e675fdb7ae10` / `420c19717c5a2a794e4dcc4bf1b31158291b448536a5ac7e818ec626fa4fb448` |
| `observe/start` / `end` / `rc.log` | `7431cf7169ece39ef5107a44d0803148be9b06a245a3d4f9c67c1f452461483a` / `0c33627cbcfeb0b160114f3d53d7072e9724057ab8fc10e57950d73522eb27bd` / `9b852402ab3d29667d758e68febf3b8c92052b3a3e7ee3389574ed52bb949bc4` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `observe/result.json` (541 чтение), `observe.sha256`,
`sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после отчёта о блокировке установки; код, планы и старые отчёты
не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (334/334), `CONTRACTS=PASS` **346/346**.
Наблюдение `--wait-for-recovered-quiet`: `BLOCKED`, `RC=3`, 5402 с, `XGW_PROFILE_QUIET_TIMEOUT`;
541 чтение; один участник дважды отказывал и дважды восстанавливался (повторный отказ 1 раз);
профили участников не менялись, запасных — 143 изменения у 36 запасных; 115 сборок
(100 завершено, 15 отброшено); 100 применений `profile_apply` через API; максимальный покой
160,003 с (<300), 7 сбросов. Поэтому `READINESS=SKIPPED`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `install_possible=false`; итог задания — **BLOCKED**. Установка R2 не
начиналась; рабочая версия и состояние ThinkCentre не изменены. Для продолжения нужен
устойчивый HEALTHY-состав 5/5 и естественный период ≥300 с без отказов, занятых сборок и
смен профилей, затем строгий `HOST_READY=PASS` и новое окно установки.
