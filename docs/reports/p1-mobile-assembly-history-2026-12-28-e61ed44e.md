# ThinkCentre · P1 · Источники и интервалы сборки в окне R2 (итог: PASS)

**Итог: PASS — привязка, контракты (316/316) и чтение журнала за интервал строгой проверки
выполнены; `HISTORY=OBSERVED` (`RC=0`): 20 начатых и 20 завершённых сборок, 0 отброшенных,
все 20 завершённых связаны с `profile_apply`, 20 применений профиля через API; 19 промежутков
между завершением и следующим началом, минимум 22,143 с, максимум 274,653 с, промежутков
≥300 с — 0; неоднозначных применений, непарных границ, открытой сборки и регрессий часов нет.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (306/306 сохранены); `CONTRACTS=PASS` **316/316**;
`HISTORY=PASS` (OBSERVED); `READINESS=SKIPPED`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `install_possible=false`; установка по этому ТЗ не выполнялась;
`OVERALL=PASS`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-assembly-history-2026-12-28-e61ed44e` |
| SHA ТЗ / SHA-256 карточки | `3ca53773a94af04fc3b42bca54126a1eecb1fb47` / `0434d3a2989bff2da4d5ebdbe6a115a2b4c220ba0b9d9303d49a896415d2a5e9` |
| Кандидат | `e61ed44e852ec4f1b7a427391b95b9f26b95d89c` |
| Родитель / основа бандла | `4e197d5bae06dec6986afe0576cffa48a36bd5f0` / `4e197d5bae06dec6986afe0576cffa48a36bd5f0` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-assembly-history-20261228`; `1ea3b6dbd85348396f1aaf3735287531ec3b2903793f63565b080fdb0834dc00` |
| `candidate.tar` / `parent.tar` | `29ddce9ab555582e4ab509374b3c2034bbe25b513bd7359520e700a63353e28f` / `f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f` |
| Отчёт R1 (apply-R8) / его ТЗ | `600034d2b1744e4a750e8273e7d88169acc1862b` / `6a9b70912a60db188d2a55772067584f427558e0`; MD `d3d44516beded28d1033208867103584892d8ede9ecc37f16127610a13fe9c93`, JSON `920b308f08106adb3606d331a16de07debca7df459fda6d01200b9a495834a4b` |
| Отчёт преддопуска R1 (followup-clock) | `102c7f10d3219396a1c547ec81b1c6e4b18eb4f0`; MD `618b815b…`, JSON `9a74805a…` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `20ede2ee8f895abf18b2d601195bb02091bbecfbabbcbf70ea4d985baf1d63a7`, `identity.json` `0a03083599e5554a00cd22453c433f6a2a97a84e61cfb063f236f67d92e69c33`; `TREE=PASS`: `ok=true`, дельта поставки 0, 4 изменённых файла (`files` `fd412640ec91b4fbe86fbf4611569fdc220fcc4a188ccdd486081e7f286ebc7e`: `release_health_watch.py`, `rotation_journal.py`, `tests/test_release_health_watch.py`, `tests/test_rotation_journal.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/71` |
| Ref-строки | `e61ed44e… refs/heads/codex/mobile-assembly-history-20261228`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261211`; `heads` `389f6892…` |
| Входы (7) | `candidate.tar` `29ddce9a…`, `names` `3ece6640…`, `previous.json` `920b308f…`, `health.json` `9a74805a…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `d7258142…`; `sources.sha256` `a7abd4a5…` |
| Время отчёта | `started_at_utc=2026-12-28T03:23:28Z`, `finished_at_utc=2026-12-28T03:24:23Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `03:23:28–03:23:34Z`; `task^=600034d2`, `prev^=102c7f10`, `prev^^=7fedfd06`, `prev^^^=6a9b7091`; карточка, бандл, apply-R8-отчёт, followup-clock-отчёт (`102c7f10`), `health.json` (`9a74805a…`), `previous.json`, `candidate.tar`, `parent.tar`, `files` (4 файла), `names`, `tree` сверены; refs совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=4e197d5b`; дельта поставки 0; изменены счётчики журнала, наблюдатель и два файла тестов; `names` 38; цель `candidate_only=71`; `files` `fd412640…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `e61ed44e…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `a7abd4a5…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `102c7f10` (`d7258142…`), не изменялся |
| `CONTRACTS` | **PASS** | `03:23:50–03:24:00Z`, `RC=0`: **316/316 passed**, 0 failed/error/skipped. Группы: `test_release_health_watch` 68, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 25, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `93758c04…` |
| `PRIOR_XML` | **PASS** | Прежние **306/306** сохранены и проходят; добавлено 10 случаев: `test_release_health_watch` +5, `test_rotation_journal` +5; 0 потерянных |
| `HISTORY` | **PASS (OBSERVED)** | Один запуск, `RC=0`; интервал `02:34:59–03:05:05Z` (1806 с), 9 срезов, 17 запросов; `status=OBSERVED`; оба чтения идентификатора демона подтвердили один процесс, запущенный до начала интервала (проверка наблюдателя пройдена); подробности ниже |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; состояние ThinkCentre не изменялось |

## Журнал за интервал строгой проверки (02:34:59–03:05:05 UTC)

- **Окно:** 1806 с; записей 11 126, все с меткой времени (`timestamped_records=11126`,
  `records_without_timestamp=0`, `invalid_json=0`, `outside_records=0`); диапазон записей
  1779,5 с; последняя запись — `build_finished` (возраст 3,12 с на момент чтения), самая
  старая — 1782,58 с.
- **Сборки:** `build_started=20`, `build_finished=20`, `build_discarded=0`,
  `generation_changed=1`, `generation_prepare_failed=0`, `rotation_build_error=0`,
  `rotation_committed=0`, `watchdog_error=0`; подготовки генерации: все причины 0
  (`bridge_probe_failed`, `config_check_failed`, `core_unready`, `generation_busy`,
  `missing_baseline`, `prepare_cancelled`, `run_changed`, `run_unconfirmed`,
  `wireguard_conflict`, `xray_restart_required`, `other` — по 0); секции
  `xray_restart_required` — все счётчики 0, неклассифицированных 0.
- **Применения:** `apply_sources.profile_apply.api=20`; `related_changes.profile_apply`:
  `api=20`, `failed=0`, `rejected=0`, `restart=0`, `restart_deferred=0`, `rollback=0`,
  `unchanged=0`, `unknown=0`; `rating_rebalance_apply` — все 0, предложений 0;
  `rotation_apply` — все 0. **Все 20 завершённых сборок связаны с `profile_apply`
  (`finished_by_source.profile_apply=20`), и ровно 20 применений профиля прошло через API;
  неоднозначных применений — 0.**
- **Интервалы между сборками:** пар «завершение/отбрасывание → начало следующей» — 19;
  минимум **22 143 473 мкс (22,143 с)**, максимум **274 652 894 мкс (274,653 с)**;
  промежутков ≥300 с — **0**; непарных границ — 0; открытой сборки на конце интервала нет
  (`open_at_end=false`); регрессий часов — 0.
- **Сопоставление со снимками:** в том же интервале строгая проверка `102c7f10` насчитала
  9 сбросов окна и максимальный подтверждённый `idle` 147,377 с из 300. Промежутки журнала
  (до 274,653 с, все <300 с) описывают только события сборки и не подтверждают состояние
  HEALTHY, отсутствие `queued` или длительность непрерывного окна преддопуска; сбросы
  снимков и промежутки журнала — разные величины, и приписывать сброс конкретному серверу
  без подтверждения нельзя.
- **Оценка:** чтение полное, границы сверены с отчётом `102c7f10` (`02:34:59`–`03:05:05`,
  1806 с), процесс демона не менялся; код и входы целостны. Журнал показывает регулярные
  сборки с применениями профиля и отсутствие пауз ≥300 с, что согласуется с таймаутом окна
  готовности, но не заменяет преддопуск и не подтверждает готовность.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `tree.json` / `heads` | `d2e1bb08b4c6335ded41a938c80bc8c6070ff6851e71a4d46cd9f25ca8c841fe` / `0a03083599e5554a00cd22453c433f6a2a97a84e61cfb063f236f67d92e69c33` / `20ede2ee8f895abf18b2d601195bb02091bbecfbabbcbf70ea4d985baf1d63a7` / `389f6892aa09bbb4c34f63ee4aba9067e0b425975a4261b5c93e186dafa4ac44` |
| `files` / `names` / `previous.json` / `health.json` | `fd412640ec91b4fbe86fbf4611569fdc220fcc4a188ccdd486081e7f286ebc7e` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `920b308f08106adb3606d331a16de07debca7df459fda6d01200b9a495834a4b` / `9a74805a821707c00bc69c746ee9dc05b8e513756d6bb34cb6323989f178baa2` |
| `input/sources.sha256` / `prior.xml` | `a7abd4a507c4c218f825e59536b6c6b78563093a6125f60fc75cc4be676d654a` / `d725814263f5ab7cb45cb149a1f338c35eebe98b99118600e1839fb13576f06c` |
| `contracts.xml` / `contracts.log` / `contracts.pass` | `93758c0444ad5c9100bcee8945922b2099e60edd7e3150faa610c7a0e60c55ea` / `7e16aa5cfedee3488df227cf2992543013a1ffb776ffb9f680ac91877018e385` / `9cfbbb22c5db7ebe7a5dc2eb08e02d152c53b666dd4f49a8be2399354cf9c1f4` |
| `history/result.json` / `history/read.log` / `history/rc.log` | `b3662c2691745682435b3cb9600b6096b377b356059db8e1964f653de4ce8194` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `a1d4446a0c2dded997699ada3f5169b5a572a5a01a9cbcae903332163bc0bf8f` |
| `history/history.sha256` | `6e45c3aefa79ba0aa02fe64bc44b586147474df71f44cc040b5a34c7278fad75` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи, `history/result.json` (только агрегаты, без ленты) и
`history.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (306/306), `CONTRACTS=PASS` **316/316**.
Журнал за интервал строгой проверки: `HISTORY=PASS` (`OBSERVED`, `RC=0`) — 20 начатых /
20 завершённых сборок, 0 отброшенных, 20 завершённых связаны с `profile_apply`, 20 применений
профиля через API, 19 промежутков (22,143–274,653 с), ≥300 с — 0; неоднозначных применений,
непарных границ, открытой сборки и регрессий часов нет. Это объясняет, почему окно `idle`
не достигало 300 с, но не подтверждает готовность и не отменяет преддопуск. `READINESS`,
`HOST_READY`, `APPLY`, `HOST_SUDO` — пропущены; `install_possible=false`; итог задания —
**PASS**. Установка R2 не начиналась; рабочая версия и состояние ThinkCentre не изменены.
