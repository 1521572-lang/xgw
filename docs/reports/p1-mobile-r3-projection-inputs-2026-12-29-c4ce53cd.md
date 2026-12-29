# ThinkCentre · P1 · Доступность входов проекции DNS и восстановление участника (итог: BLOCKED, входы недоступны)

**Итог: BLOCKED — контракты 53/53 (включая 9 новых `DNS_INPUTS`), история 14:20–14:40 UTC
разобрана (интервал 14:23:00–14:24:25 полностью лежал в эпизоде `DEGRADED`
14:21:32,918–14:26:35,424; восстановление — 14:26:35,424), но проверка метаданных показала
`eligible=false`: **все четыре входа проекции — `settings`, `panel`, `xray`,
`probe_fallback` — в состоянии `denied`**. Поэтому сравнение DNS не запускалось:
`HOST_INPUTS=OBSERVED` (`eligible=false`), `HOST_PROJECTION=BLOCKED INPUTS_UNAVAILABLE`,
`OVERALL=BLOCKED`; источник различий текущей конфигурации **не установлен**. Снимок в B —
HEALTHY, 3/58 по спискам против 5/243 в `nodes`. `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`; права не повышались, сравнение не
повторялось.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd` |
| task_sha / task_sha256 | `5345c917d7cac1e81683a7de4c83bdda16e7b787` / `d3138ad0ebedc2e8512d26d018a6ba489f1bfc64580334fd7c46d7414ec851a7` |
| candidate / parent | `c4ce53cd0d967feda7626bb744f495c429bf9d0f` / `12cdc51423719a9c9632a669af03dd3b267cdbe2` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-projection-inputs-20261229` / `bc82de1bc5e3cc7760d57fd8ebf3bb21b2fc78e1c62b4bf465b35bfa6c5a4b14` |
| candidate_tar / parent_tar | `4549add995e2d4d30f85dcdb602575f71a9ae1009d0dd7f2fd8a7da6f1c28fd9` / `3fb0827fcafd0d6c8043903311fb129b7fba2e26a2f0ad04566fd5cdd0beea3c` |
| files / delta / names | `307a531f…` (2 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `c2e94d161459d79554bda32f575b0b25fdfb296a` / `6409c3ae7ce42290aadad1ae0c08f614f1ed8051d494a59e586ae0afb3434b26` / `6d7b53037712b2fafdf8b307fca8cf62408f48c8b35781a0d41581ca26ecdd83` |
| Время | `started_at_utc=2026-12-29T14:51:30Z`, `finished_at_utc=2026-12-29T14:54:59Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `c4ce53cd…`; от цели
  `0←96`, от R2-основы `cf36f302…` — `0←36`. Кандидат меняет
  `docs/helpers/xray_restart_sections.py` и `tests/test_xray_restart_sections.py`; поставка
  относительно R2 не менялась (`status.py`); бандл, `candidate.tar`, `parent.tar`, карточка
  и прежние отчёты (`c2e94d16…`, `0ad335e3…`) сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `4549add9…`,
  `delta`, `names`, `prior.xml` (`c0f24ac0…`, JUnit проверки 12cdc514);
  `sources.sha256` `f56e5de2…`.
- **CONTRACTS=PASS:** **53/53** за 3,32 с (61 deselected), без пропусков; группы:
  `test_xray_restart_sections` 35, `test_diff` 12, `test_singbox_generations` 3,
  `test_generator` 3. **DNS_PROJECTION=PASS** — 9 прежних случаев; **DNS_INPUTS=PASS** —
  9 новых: метаданные без чтения содержимого и без путей; различение `denied`/`unknown`/
  `not_regular`/`missing`; блокировка при недоступном обязательном и дополнительном входе;
  нестандартный тип; несовместимость режимов; три безопасных кода отказа проекции
  (`XRAY_INPUT_ACCESS_DENIED`, `XRAY_SETTINGS_UNREADABLE`/`_LOAD_FAILED`,
  `XRAY_DNS_BUILD_FAILED`). **PRIOR_XML=PASS**: 44/44 прежних случаев, ключи совпали с
  новыми 53 минус 9 `dns_input`. `contracts.xml` `9f0c17cc…`, журнал `52eb594b…`,
  `contract-check.log` `c142d7ca…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** один снимок (14:52 UTC): по спискам **3/58**, в `nodes`
  **5/243**, `match=false`, состояние **HEALTHY**; снимок свежий (`age=14,3 с`),
  `ready=true`, `reasons=[]`, участники 3 живых / 0 мёртвых / 0 неизмеренных; запасные 58,
  из них 48 с последним результатом OK/SLOW; `eligible_spares=48`, `paths=36`,
  `other_paths=35`; `decision=state_not_eligible`; `watchdog_phase=complete`,
  `assembly_state=idle`; `replacement_unavailable=false`; `match=false`. Снимок и журнал
  допуска к установке не дают.

## HISTORY = PASS (14:20:00–14:40:00 UTC; 1200 с; 110 записей)

- Журнал покрывает окно: `outside_records=0`, `records_without_timestamp=0`; 1
  `build_started` (14:22:16,639), 2 `generation_prepare_failed` — оба
  `xray_restart_required`, раздел `dns` (14:20:01,111 и 14:22:22,563);
  `generation_changed=0`, `rotation_committed=0`, `build_discarded=0`,
  `rotation_build_error=0`.
- **Операции подготовки:** 1 `aborted` — `profile_apply` (start 14:22:16,639 → fail
  14:22:22,563 → terminal `preparation_aborted` 14:22:39,590); 1 `unconfirmed` — отказ
  14:20:01,111 без видимого начала сборки в окне (терминал 14:20:12,032 с меткой
  `profile_apply`, но начало отсутствует). `by_source={"profile_apply":1}`;
  подтверждено 1, неопределённых 1. Успешных применений нет (`apply_sources={}`,
  `related_changes` и `rotation_apply` — нули).
- **Переходы состояния:** `HEALTHY→DEGRADED` 14:21:32,918 → `DEGRADED→HEALTHY`
  **14:26:35,424**, длительность **302,506 с**; затем `HEALTHY→DEGRADED` 14:27:22,088 →
  `DEGRADED→HEALTHY` **14:29:54,866**, длительность **152,778 с**. Оба эпизода завершились
  восстановлением; замены/смены поколения не зафиксировано.
- **Интервал прошлой проверки 14:23:00–14:24:25** полностью попадает в первый эпизод
  `DEGRADED` (14:21:32,918–14:26:35,424); снимок 14:23:47 был `DEGRADED` 2/1/0, а
  восстановление наступило в 14:26:35,424. Второй эпизод произошёл уже после прошлой
  проверки. Участников между запусками не сопоставляем; история не показывает замен
  состава (нет смен поколения/ротаций), только переходы состояния.
- `history.json` `6593aef8…` (`history.log` пуст, `e3b0c442…`).

## HOST_INPUTS = OBSERVED (`eligible=false`)

`--dns-input-status` вернул:

| Вход | Состояние |
| --- | --- |
| `settings` | `denied` |
| `panel` | `denied` |
| `xray` | `denied` |
| `probe_fallback` | `denied` |

`eligible=false`, так как ни один обязательный вход не `readable`, а дополнительные входы
`panel`/`probe_fallback` тоже `denied` (штатная подстановка действует для отсутствующих
`missing`, но не для `denied`). Содержимое файлов не читалось; проверка только по
метаданным. `access.json` `65e3f083…` (`access.log` пуст, `e3b0c442…`).

## HOST_PROJECTION = BLOCKED (INPUTS_UNAVAILABLE)

Так как `eligible=false`, сравнение DNS **не запускалось**: `HOST_PROJECTION=BLOCKED
INPUTS_UNAVAILABLE`. Код отказа проекции (`RC=2`) не устанавливался, поскольку сам вызов
`--dns-projection` не выполнялся. Следовательно, источник различий применённой и расчётной
секции DNS **не установлен**; доступность входов на момент проверки не доказывает причину
прежнего отказа `XRAY_PROJECTION_UNAVAILABLE`; с другими правами сравнение не повторялось.
`projection.json`/`projection.log` отсутствуют.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `4495a616…` / `0980bf10…` / `b898559b…` / `4d8c8163…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `9f0c17cc…` / `52eb594b…` / `c142d7ca…` |
| `live-counts.json` / `history.json` / `access.json` | `d7c83df9…` / `6593aef8…` / `65e3f083…` |
| `history.log` / `access.log` | `e3b0c442…` (пуст) / `e3b0c442…` (пуст) |
| `DELTA-R2-R3.log` / `sources.sha256` | `848dd8d5…` / `f56e5de2…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 53/53,
`DNS_PROJECTION=PASS` (9), `DNS_INPUTS=PASS` (9 новых), `PRIOR_XML=PASS` 44/44,
`DELTA_R2=PASS` 766/1, `LIVE_COUNTS=OBSERVED` (3/58 против 5/243, HEALTHY, свежий снимок),
`HISTORY=PASS` (эпизод 14:21:32,918–14:26:35,424, 302,506 с; восстановление 14:26:35,424;
второй эпизод 14:27:22,088–14:29:54,866, 152,778 с; 2 отказа подготовки DNS, 1
подтверждённая операция `profile_apply`, 1 неопределённая, замен нет),
`HOST_INPUTS=OBSERVED` (`eligible=false`; все четыре входа `denied`),
`HOST_PROJECTION=BLOCKED INPUTS_UNAVAILABLE`, `OVERALL=BLOCKED`.
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Для установки R3
нужны отдельное согласование владельца, доступные входы проекции (или иной штатный способ
проверки DNS), свежий строгий преддопуск, проверенная копия и возврат к R2 при отказе.
