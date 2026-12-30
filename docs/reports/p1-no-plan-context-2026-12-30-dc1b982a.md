# ThinkCentre · P1 · Учёт состояния шлюза при разборе no_plan (итог: PASS)

**Итог: PASS.** Контракты **552/552** (534 прежних + 14 новых проверок разбора + 4 проверки
стендового метода демона), `PRIOR_XML` 534/534; `SOURCE_DEFAULT=PASS INTERVAL_S=900`.
**Все 16 завершений `no_plan` сохранённой серии имеют состояние `DEGRADED`**
(`RECORDED_STATES={"DEGRADED":16}`), поэтому обычный интервал 900 с применяется только к
ним: `RECORDED_DELAY@900 = {"below":16}`; ни одно не достигло порога (максимум 287,0 с;
возраст 6,9 с из отдельного контрольного чтения не добавлен). Синтетическая матрица
состояний подтверждает разделение: `DEGRADED` → `below` по возрасту; `ALL_DEAD` и
`RESERVE` после паузы → `emergency` независимо от возраста; `HEALTHY` и `LEAK` → особое
условие входа `exception`; неизвестные состояния → только `unknown`. Четыре вызова
настоящего `_rotate` на стендовой подмене: при настройке 7 мин `DEGRADED` передаёт 7,
`ALL_DEAD` — 0; за секунду до конца `RESERVE_GRACE` вызова нет, ровно на границе `RESERVE`
передаёт 0; после каждого сценария настройка восстановлена в 7. Рабочий шлюз исключён:
`actual_delay=UNKNOWN`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-no-plan-context-2026-12-30-dc1b982a` |
| task_sha / task_sha256 | `07051cbb782ee684aae77ccaf80a756f04170006` / `ee7ef2a9de41397cb5f351ca6e76004978933bac6725ecdcb9d5df25e765aaa5` |
| candidate / parent | `dc1b982a278afc482a0b6ea4a52686a7e8d42138` / `13b6a5e90b50823d39b3284970c9270735dec92f` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/no-plan-context-20261230` / `09e540f4229473db06dfc8a49b738acc44d9f0afbecf172b37cedecb15f7ae34` |
| candidate_tar / parent_tar | `221994fd8f1f16094ef62628313b80bc78179562d1d5fd940304d2317b20f1d1` / `c79345815883c9e1b5e0610e1ddc7c645620883671e13fc821423b76832b0047` |
| prior_report_sha / MD / JSON | `060b95045d6948632d3db1766a67060ffc616a1b` / `a9da06e2dabcf9f99e5daba6230fb7abc092e026ac91013bee6507dd4c5b1f65` / `819ca4f294efe4e018e6680c1b4af14942e96a3832e3e44ea96bfd630f921904` |
| Время | `started_at_utc=2026-12-30T03:23:00Z`, VM `03:24:10–03:27:45Z`, `finished_at_utc=2026-12-30T03:28:40Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `dc1b982a…`; от цели
  `0←110`, от R2-основы `cf36f302…` — `0←50`. Кандидат меняет три файла вне поставки:
  `docs/helpers/release_health_watch.py`, `tests/test_daemon.py`,
  `tests/test_release_health_watch.py`; `src/xgw/apply/rotation.py` и
  `src/xgw/config.py` не изменялись (сверка с R2 в A); `delta` — 7 файлов R2→R4, `names` —
  39; бандл, архивы, карточка и прежние отчёты (`060b9504…`, `719c5c17…`) сверены.
- **INPUTS=PASS:** 5 входов — `candidate.tar` `221994fd…`, `delta` `eee1e64b…`, `names`
  `5c363e68…`, `observation.json` `58a09aa1…`, `prior.xml` `b8e20111…`; `sources.sha256`
  `bfdfc345…`.
- **CONTRACTS=PASS 552/552:** группы health_watch 214 (534→552: +14 разбора +4 демона),
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 43, window_archives 51, backup_window 18, rotation 21, **daemon 4**.
  **CONTEXT=PASS REPORT=14 DAEMON=4**: 14 проверок разбора — классификация обычных чтений
  по состояниям (`DEGRADED`, `ALL_DEAD`, `RESERVE`, `HEALTHY`, `LEAK`, `WAN_DOWN`,
  `XRAY_DOWN`, `PROBE_TARGET_UNREACHABLE`, `fixture-private`, `None`), независимость
  `emergency` от возраста (`RESERVE`, `ALL_DEAD`), неперенос чужого пути, исключение
  `reserve_grace` и неполных чтений; 13 прежних тестов планировщика + 8 новых, 15 новых
  сравнений + 18 прежних `no_plan_evidence` сохранены. **PRIOR_XML=PASS** 534/534;
  `SUBSCRIPTION_PICKER=PASS PREVIOUS=18/18`; `CLI_REGRESSION=PASS`.
  `contracts.xml` `aca0d4ed…`, `contracts.log` `3bd01bc4…`, `contract-check.log`
  `a9b899b4…`.

## STATE_MATRIX и четыре вызова `_rotate`

- **SOURCE_DEFAULT=PASS:** `Config().filters.rotate_after_min * 60 = 900` с; проверены
  настоящие `xgw.config.Config`, `xgw.apply.rotation.plan_rotation` из кандидата.
- **STATE_MATRIX=PASS:** смешанный синтетический набор (7 завершений `no_plan`: по одному
  `DEGRADED`, `ALL_DEAD`, `RESERVE`, `HEALTHY`, `LEAK`, `fixture-private`, `None`;
  `reserve_grace` и неполные чтения не считаются завершениями). Для каждого среза
  240/300/900 с результат одинаков:
  `{"below":1, "emergency":2, "exception":2, "unknown":2}` — `DEGRADED` проверяется по
  возрасту (`below`), `ALL_DEAD`+`RESERVE` → `emergency` (пауза, без сравнения возраста),
  `HEALTHY`+`LEAK` → `exception` (особое условие входа), неизвестные состояния → `unknown`.
- **DAEMON=4 (стендовая подмена служб/часов/планировщика, рабочий сервис не запускался):**

| Сценарий | `_rotate` передаёт планировщику | Проверка |
| --- | --- | --- |
| `DEGRADED`, настройка 7 мин | **7** | передано 7 |
| `ALL_DEAD` | **0** | передано 0 |
| `RESERVE`, за 1 с до конца `RESERVE_GRACE` | **вызова нет** | вызова нет |
| `RESERVE`, ровно на границе `RESERVE_GRACE` | **0** | передано 0 |

  После каждого сценария исходная настройка равна 7; рабочий сервис не запускался, сетевых
  обращений нет. `evidence.log` `6de52607…`, `rc.log` `27ffd270…` (`B_RC=0 C_RC=0`),
  `B.log` `11ae0cef…`.

## RECORDED и FIXTURE

- **RECORDED (серия `58a09aa1…`):** `RECORDED_STATES={"DEGRADED":16}` — все 16 завершений
  `no_plan` относятся к `DEGRADED`; неизвестных, `ALL_DEAD`, `RESERVE`, `HEALTHY`, `LEAK`
  среди них нет. Возраст полностью известен для 16, максимум **287,0 с**; 17 показаний
  участников, 1 одновременный отказ, резерв `different_path=16`. Срезы:
  - **900 с (умолчание R2):** `{"below":16}` — ни одно завершение не достигло порога;
  - 300 с (модель): `{"below":16}`;
  - 240 с (модель): `{"below":14, "reached":2}`.
  Только `DEGRADED` сравнивается с обычным интервалом; возраст 6,9 с из отдельного
  контрольного чтения к серии не добавлялся.
- **FIXTURE (синтетика, максимум 899,9 с):** `FIXTURE_STATES={"DEGRADED":16}`;
  при 240 с — `below:10, boundary:1, reached:5`; при 300 с — `below:13, boundary:1,
  reached:2`; при 900 с — `below:16`.
- **Границы вывода:** по снимку нельзя установить факт смены сервера, причину отсутствия
  замены или фактическую настройку; `actual_delay=UNKNOWN`; 240/300 с — только модель;
  блокировка R4 сохраняется (строгое окно 40,033/300 с, `followup=OBSERVED`,
  `measurement=same`, `blocked_by` включает `XGW_GATEWAY_NOT_HEALTHY`,
  `XGW_MEMBERS_UNAVAILABLE`, `XGW_WATCHDOG_INCOMPLETE`, `reload_pending_only=false`).
  300 с строгой проверки не связаны с интервалом ротации; два окна не объединялись.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`
  (сеть только `lo`), входной носитель только для чтения, отдельный носитель результатов;
  Python 3.12.3, pytest 8.4.2; `B_RC=0`, `C_RC=0`, `GUEST_INNER_RC=0`; демон не
  запускался, таймеры не менялись.
- Гость штатно выключен: `QEMU_RC=0`, `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` —
  без ошибок; образ не изменён.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 552/552,
`CLI_REGRESSION=PASS`, `NO_PLAN_EVIDENCE=PASS`, `REFERENCE=PASS`, `PLANNER=PASS`,
`CONTEXT=PASS` (14 новых + 4 демона), `STATE_MATRIX=PASS`, `PRIOR_XML=PASS` 534/534,
`SOURCE_DEFAULT=PASS` (900 с), `FIXTURE=PASS`, `RECORDED=PASS`, `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. Все 16 сохранённых `no_plan` — `DEGRADED`, возраст ниже 900 с
(максимум 287,0 с), поэтому обычный интервал не дал бы замены; `ALL_DEAD`/`RESERVE` идут
в `emergency`, `HEALTHY`/`LEAK` — в `exception`, неизвестные — в `unknown`; `_rotate`
передаёт 7 для `DEGRADED` (настройка 7 мин), 0 для `ALL_DEAD` и на границе `RESERVE`, не
вызывает планировщик за секунду до конца `RESERVE_GRACE`. `actual_delay=UNKNOWN`;
`HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`. Рабочий шлюз не опрашивался и не менялся; после публикации
работа остановлена.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `bfdfc345ce62613b9ecb65ada65f7cd237d88c4a53a637c4830aed0cf950a66d` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `aca0d4edc016cb6bd4d9506444968478e1dc82dde3e6fe90733d1e05436dbaa2` / `3bd01bc4c11341ba626cb8ebbadac64228a1125dac487aa2aff5d53de43a4338` / `a9b899b4847905a78981954f095c2e9ca91dc6fdc1d9f3d349d1072cf10776a3` |
| `evidence.log` / `rc.log` / `B.log` | `6de5260783f2391feca447b02171b4f12ea791a8aa44d83e0c0abddd0aafcb0e` / `27ffd270463a4b8c040a431bdd60e81d68f9636fbe338f1d513e9ed5d3154f56` / `11ae0cef59aee0f92aff99f1789f3750866625b176694214f6db8e26d9a70917` |
| `A.log` / `vm-serial.log` | `370e76542c47850817bdb3f6f91297a2d75b08fbe33f66948455f600e0625101` / `e55b2d1993bbef187aa04e61a9b2a3fbc87f3f861f1b053f6e3b377fe6e5db79` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `73a592f2cee3931c515fc7a1a661e6c68544d1efe5a8284e17b6c651e53d0c9f` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
