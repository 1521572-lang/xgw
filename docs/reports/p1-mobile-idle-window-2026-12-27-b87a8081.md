# ThinkCentre · P1 · Непрерывное окно готовности для архива R2 (итог: PASS)

**Итог: PASS — строгий преддопуск с ожиданием окна покоя выполнен один раз и завершён с RC=0:
непрерывное `idle`-окно 337,966 с (≥300 с), HEALTHY 5/0/0, установленное дерево 636/636,
37 отличий, 599 совпадений с кандидатом, 10/10 юнитов, systemd 5/5 дважды; `HOST_READY=PASS`,
установка разрешена и выполняется отдельным ТЗ `P1-MOBILE-APPLY-R2` в этом же окне.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `CONTRACTS=PASS` 272/272; `PRIOR_XML=PASS` 257/257; `READINESS=PASS` (RC=0,
346 с); `HOST_READY=PASS`; `OVERALL=PASS`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`;
`LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`; `install_possible=false` (установка — только
по следующему ТЗ).

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-idle-window-2026-12-27-b87a8081` |
| SHA ТЗ / SHA-256 карточки | `b1c014e953011d78f31e1afe35519ff0f5dadad6` / `d8abb996bb72b81c23475189bc717e8a9cf5f05bcc77da8170b46b86af310a7c` |
| Кандидат | `b87a8081d8f857e65bad7670f72db63302d22d58` |
| Родитель / основа бандла | `3b33258b71041fbe5ba92128764275b5094577ee` / `3b33258b71041fbe5ba92128764275b5094577ee` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-idle-window-20261227`; `159f94ef91d83aec90c2c4580339e8a6666e0bc65129e6f607c2df9e139c81b4` |
| `candidate.tar` / `parent.tar` | `70debb240f33c1462dfc7c351b0ffd23107a9cd5aa4c0a62c59241738aa6b3cd` / `64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e` |
| Отчёт R1 (apply) / его ТЗ | `78a453db3978ab1951173f173b4f06655652fce3` / `bf88f3524146f70ac1e1f3ed3672cc1da673304b`; MD `de91f91bc1721e2e9e8a51ee73b449b931d284aeb4a8afd67747f11e943e04c4`, JSON `caf4918e3a101ccd1be6e0e88704b2adadb356b070cf737908d35e2dd0ac321e` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `309d5f0701385aac26052d7c2ea135290a3f55ec2fd57a8d828a4c0ba6269420`, `identity.json` `985badc70ad33c1755ac395735eb3852a92404905fb18c49b73147cb2cba9d58`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `348ad0a6172963b06d5d601665aeb47267700d186a3ea4f780df3f53e9499325`: `release_archive_window_readiness.py`, `tests/test_release_stable_health.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/64` |
| Ref-строки | `b87a8081… refs/heads/codex/mobile-idle-window-20261227`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261111`; `heads` `3a7cb7cf…` |
| Входы (7) | `candidate.tar` `70debb24…`, `names` `3ece6640…`, `previous.json` `caf4918e…`, `health.json` `a2f5f760…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `bab29b3d…`; `sources.sha256` `e1c2caf5…` |
| Время отчёта | `started_at_utc=2026-12-27T23:23:35Z`, `finished_at_utc=2026-12-27T23:30:43Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `23:23:35–23:23:42Z` (7 с); `task^=78a453db`, `prev^=5c10e8c7`, `prev^^=321483d6`, `prev^^^=bf88f352`; карточка, бандл, apply-R1, readiness-R1 (`5c10e8c7`), `health.json` (`a2f5f760…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs кандидата и обеих целевых веток совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=3b33258b`; дельта поставки 0; 2 изменённых файла — helper ожидания окна и тесты стабильности; `names` 38; цель `candidate_only=64`; `files` `348ad0a6…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261111` = `30bff0ad…`; ref кандидата = `b87a8081…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `e1c2caf5…`; обе стороны сверены до и после; размеры архивов 2 210 773 и 2 231 692; `prior.xml` — `contracts.xml` отчёта `5c10e8c7` (`bab29b3d…`), не изменялся |
| `CONTRACTS` | **PASS** | `23:23:50–23:24:00Z` (9,18 с), `RC=0`: **272/272 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 48, `test_release_stable_health` 73, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22; 10 mobile-сценариев; `JUnit` `279d9c0d…` |
| `PRIOR_XML` | **PASS** | Прежние **257/257** сохранены и входят в 272; добавлено ровно 15 случаев, все в `test_release_stable_health`; 0 потерянных; `PRIOR_XML=PASS PREVIOUS=257/257` |
| `READINESS` | **PASS** | Один запуск, `23:24:16–23:30:02Z`, `RC=0`, 346 с (`--wait-for-idle-window --strict-window --mobile-group`): `window_check.state=CHECKS_PASSED`, `blocked_by=[]`, `reload_pending_only=false`, `missing_checks=[]`; `health_window`: `required_s=300`, `observed_s=340,519`, `measurement_span_s=337,966`, `longest_idle_s=337,966`, `busy_reads=0`, `idle_resets=0`, `completed=12`, `checkpoints=20`, `repeated=3`, `stable=true`, `reason=null`; обе шкалы времени ≥300 с; непрерывное окно покоя подтверждено |
| `SNAPSHOT` (D) | **PASS** | `HEALTHY`, `ready=true`, `issues=[]`, 5 живых / 0 недоступных / 0 неизмеренных, `snapshot_time_state=fresh`, `snapshot_age_s=11,7`; сборка `idle`/`unchanged`, `watchdog_phase=complete`, `decision=state_not_eligible`, последняя ротация 10 296,8 с назад; запасные 84/234; доступно 83 запасных, 68 путей (67 прочих) |
| `INSTALLED` (D) | **PASS** | `state=BASELINE`; `expected=636`, `matched_baseline=636`, `matched_candidate=599`, `changed=37` (38 файлов архива без `README.md`), `drift=0`, `missing=0`, `extra=0`, `code_only=false`; `registered_units`: 10/10, `missing=[]`, `modified=[]` |
| `SYSTEMD` (D) | **PASS** | Первое чтение: 5/5 confirmed, `reload_pending=[]`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`; повтор: 5/5, `state=STABLE`, `pending_before=0`, `pending_after=0`, `changed_units=[]`; `unit_directives={}`; перечитывания не выполнялось |
| `BUNDLE / ENTRYPOINTS` | **PASS** | `release_bundle`: `source=VALID`, `target=MATCH`, `version=1.0.9`; `daemon_snapshot=current`; `desktop_entrypoints`: `desktop_file=MATCH`, `launcher=MATCH`; `session_desktop_entrypoint`: `source=system`, `state=MATCH`; архивы совпали с `ae5c6b30…` и `2adffdd9…` |
| `HOST_READY` | **PASS** | строгий преддопуск подтверждён: `CHECKS_PASSED`, окно покоя 337,966 с, HEALTHY 5/0/0, дерево 636/636 (37 отличий/599 совпадений), 10/10 юнитов, 5/5 systemd дважды, комплект 1.0.9 VALID/MATCH, ярлыки MATCH; установка разрешена и выполняется отдельным ТЗ `P1-MOBILE-APPLY-R2` |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | в этом задании установка, `sudo`, приоритеты, перечитывание, перезапуск, изменения сети/правил/режима/настроек не выполнялись; установка — только в следующем ТЗ |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Примечания и сохранение

- **Окно покоя:** первый запуск строгого преддопуска (в отчёте `5c10e8c7`) был заблокирован на 120-й секунде из-за `ready`/`XGW_ASSEMBLY_IDLE_UNCONFIRMED`. В этом задании диагностическая 20-минутная серия не повторялась; новый запуск с `--wait-for-idle-window` сразу дал непрерывное `idle`-окно 337,966 с и RC=0; наблюдение не повторялось.
- **Первая ошибка:** нет (`first_error=null`); `OBSERVATION` не требовалось; `READINESS RC=0`.
- **Чистота:** рабочее состояние ThinkCentre, службы, сеть, правила, режим, настройки, пороги и копии не изменялись; `sudo`, перечитывание, перезапуск, установка и откат не выполнялись. Старые отчёты, `prior.xml`, XML и свидетельства не изменялись. Каталог `pin` сохранён для немедленного перехода к установке.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `60012fa36c19bcefa7ad6fd9e6a7fbf5a9af5b3314929ad97ed92afc874f772a` / `985badc70ad33c1755ac395735eb3852a92404905fb18c49b73147cb2cba9d58` / `309d5f0701385aac26052d7c2ea135290a3f55ec2fd57a8d828a4c0ba6269420` / `3a7cb7cfef7c22f6b8aaf759f9e7fd172fd64db4ce35c952827112c14a9baffa` |
| `files` / `names` / `previous.json` / `health.json` | `348ad0a6172963b06d5d601665aeb47267700d186a3ea4f780df3f53e9499325` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `caf4918e3a101ccd1be6e0e88704b2adadb356b070cf737908d35e2dd0ac321e` / `a2f5f760303f1f17af090a277ef128378901fbdddc05056f1d46d90a0dfc70ea` |
| `input/sources.sha256` / `prior.xml` | `e1c2caf5a3024349559079c95a8cf12778c76cc5a67b2dbb592b04183b319b44` / `bab29b3df734d280b9fe8127a276ab0b53ce85fc1f82d312f4116a072dd22ecf` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `279d9c0d…` / `2adbecb3…` / `9cfbbb22…` |
| `ready/result.json` / `ready/ready.sha256` | `8d1d80a7…` / `bf86f31d…` |
| `ready/start` / `ready/end` / `ready/read.log` / `ready/rc.log` | `2fcbd92d…` / `2dc96769…` / `632328bf…` / `ce853f09…` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`, `prior.xml`, `contracts.xml`/логи, `ready/result.json` и `ready.sha256`, `sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров. Временный каталог `pin` не удаляется до завершения установки; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38, `TARGET_HEADS=MATCH`),
`INPUTS=PASS`, `CONTRACTS=PASS` (272/272; 15 новых случаев стабильности, прежние 257/257 сохранены),
`PRIOR_XML=PASS`. Строгий преддопуск с ожиданием окна покоя: `RC=0`, 346 с, `CHECKS_PASSED`,
`blocked_by=[]`; `idle`-окно 337,966 с при требуемых 300 с, `busy_reads=0`, `idle_resets=0`,
`completed=12`, `checkpoints=20`, `repeated=3`; снимок HEALTHY 5/0/0, `ready=true`, свежий;
дерево 636/636, 37 отличий, 599 совпадений, 10/10 юнитов, systemd 5/5 дважды (`STABLE`),
комплект 1.0.9 VALID/MATCH, ярлыки MATCH. Итог задания — **PASS**; `HOST_READY=PASS`;
`APPLY=SKIPPED`, `HOST_SUDO/PRIORITY_CHANGE/HOST_RELOAD=SKIPPED`,
`LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`, `install_possible=false` в этом отчёте.
Установка выполняется немедленно по следующему ТЗ `P1-MOBILE-APPLY-R2` с тем же архивом R2
`2adffdd9…` и отпечатком Qt `567839ff1b755248` → `0ca812dfc4852181`.
