# ThinkCentre · P1 · Диагностика no_plan по сохранённым измерениям R2 (итог: PASS)

**Итог: PASS.** В автономной офлайн-VM подтверждены **498/498** контрактов (18 новых
`NO_PLAN_EVIDENCE`, прежние 480/480; `SUBSCRIPTION_PICKER` 18/18 сохранены), синтетическая
сверка `FIXTURE=PASS` и повторный разбор сохранённого наблюдения `RECORDED=PASS` по
проверенному SHA-256 `58a09aa1…`. **Главный результат: у всех 16 полных решений `no_plan`
запасной был отмечен на другом пути — `reserve={"different_path": 16}`; других категорий
(`shared_paths_only`, `no_spares`, `paths_only`, `unknown`) нет.** При этом **16 завершений
— это 17 показаний недоступных участников** и **1 завершение с двумя недоступными**;
`fully_aged_completions=16`, максимальный полностью измеренный возраст — **287,0 с**
(возраст 6,9 с из отдельного follow-up преддопуска к этим 16 показаниям не добавлялся).
Рабочий шлюз не опрашивался: `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-no-plan-evidence-2026-12-30-f41ca174` |
| task_sha / task_sha256 | `d2c0ed5bbf52182ff6ac0706da324e7fd5624510` / `473f04e448528658a1ec8b163382ef521a318082a071de08fd1222c3ce38493b` |
| candidate / parent | `f41ca174342a0e533ef09ec7cc06c4d6ee4fb2e9` / `aae69cd148c6dd0e71151812dfbb5b9e71209e9d` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/no-plan-evidence-20261230` / `79fdf811814ea7dbd53a6907fb003968ee8e07973fbfdf8e7d0df405bb282bdc` |
| candidate_tar / parent_tar | `11d67191c108a38c54a8d12df7c328eb78311cb9f1b71174b0f66975c559a075` / `d1fc6c9f69221ea4c77bc493f2a135de03cff25b343692727d5a99d0eef872d4` |
| prior_report_sha / MD / JSON | `384df9185ad76326383ab38771785c26cea6ebd6` / `7eed875c6732eaa3c9d1f52073c9939b60f5ca886e3f2a5f9cae82a6ab69ef34` / `a7979594cf4983d95e305956dab25a2e1630881cd3216d41f3e9c9fc76f762f8` |
| Время | `started_at_utc=2026-12-30T02:12:30Z`, VM `02:18:28–02:21:51Z`, `finished_at_utc=2026-12-30T02:23:09Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `f41ca174…`; от цели
  `0←108`, от R2-основы `cf36f302…` — `0←48`. Кандидат меняет только
  `docs/helpers/release_health_watch.py` и `tests/test_release_health_watch.py`; поставка
  R4 (`src`, GUI, планировщик, критерии допуска, пакет) не менялась: `delta` — те же 7
  файлов R2→R4, `names` — 39; бандл, архивы, карточка и прежние отчёты (`384df918…`,
  `a82f3573…`) сверены.
- **INPUTS=PASS:** 5 входов — `candidate.tar` `11d67191…`, `delta` `eee1e64b…`, `names`
  `5c363e68…`, `observation.json` `58a09aa1…`, `prior.xml` `aba0c79c…`; `sources.sha256`
  `4fd8750a…`. Оба сохранённых входа переданы только для чтения; `ready/result.json` не
  использовался.
- **CONTRACTS=PASS 498/498:** группы health_watch 185 (480→498: +18), stable_health 92,
  measured_health 38, systemd_recheck 18, archive_window_readiness 53, rotation_journal 43,
  window_archives 51, backup_window 18. **NO_PLAN_EVIDENCE=PASS** — 18 новых случаев:
  подсчёт общего завершения один раз; удаление статистики при смене демона; различение
  отчётной обеспеченности (`selection0…9`: `unknown`, `no_spares`, `paths_only`,
  `shared_paths_only`, `different_path` и др.); частичное покрытие возраста
  (`2011`, `None`, `True`, `private-value` — без утечки); пропуск иных решений и живых
  участников; только различные завершения. **PRIOR_XML=PASS** 480/480, старые ключи
  совпали с новыми минус 18 добавленных; `SUBSCRIPTION_PICKER=PASS PREVIOUS=18/18`;
  `CLI_REGRESSION=PASS`. `contracts.xml` `f264a47e…`, `contracts.log` `22ecc6c0…`,
  `contract-check.log` `4b58362b…`.

## NO_PLAN_EVIDENCE = PASS (синтетика и сохранённая серия)

- **FIXTURE=PASS:** `completions=16`, `dead_member_readings=17`,
  `multi_dead_completions=1`, `reserve={"different_path":16}`,
  `fully_aged_completions=16`, `max_fully_measured_age_s=6.9` (синтетический максимум).
- **RECORDED=PASS** (повторный разбор `observe/result.json` преддопуска, SHA-256
  `58a09aa1…`; `status=OBSERVED`, 45 complete / 13 checkpoint / 51 repeat, 109 samples,
  эпизоды с `dead_reads` 4 и 13, сумма 17):

| Поле | Значение |
| --- | --- |
| `completions` | **16** |
| `dead_member_readings` | **17** |
| `multi_dead_completions` | **1** |
| `reserve` | **`{"different_path": 16}`** |
| `fully_aged_completions` | **16** |
| `max_fully_measured_age_s` | **287.0** |

- **Выводы по серии:** 16 полных решений `no_plan` — это 16 завершений, а не 16 показаний:
  в одном завершении недоступны два участника, поэтому показаний 17 (4 + 13 по эпизодам),
  одновременных отказов — 1. **Все 16 раз** при `no_plan` запасные были отмечены на другом
  пути (`different_path=16`); категорий `shared_paths_only` (явный ноль других путей),
  `no_spares`, `paths_only` и `unknown` нет. Возраст известен для всех недоступных во всех
  16 завершениях; максимум полностью измеренного возраста — **287,0 с**. Возраст **6,9 с**
  относится к отдельному follow-up преддопуска и к этим 16 показаниям не прибавлялся.
- **Границы:** счётчики относятся к моменту публикации снимка; из них не выводится причина
  `no_plan`, параметры таймера, доступность конкретного сервера или готовность. Текущая
  блокировка отдельно: `followup=OBSERVED`, `measurement=same`, строгое окно `BLOCKED`
  (`40,033/300 с`, `blocked_by=[XGW_GATEWAY_NOT_HEALTHY, XGW_MEMBERS_UNAVAILABLE,
  XGW_WATCHDOG_INCOMPLETE]`, `reload_pending_only=false`); два окна не объединялись.
  `RECORDED` доступен и проверен, `NOT_AVAILABLE` не применялся.
- `evidence.log` `02d941e6…`, `sources.sha256` `4fd8750a…`, `rc.log` `325e8e55…`
  (`B_RC=0 C_RC=0`), `B.log` `c5c90919…`.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`
  (сеть только `lo`), входной носитель только для чтения, отдельный носитель результатов;
  Python 3.12.3, pytest 8.4.2; `B_RC=0`, `C_RC=0`, `GUEST_INNER_RC=0`. Оба входных файла
  переданы через носитель только для чтения; оригиналы не изменялись.
- Гость штатно выключен: `QEMU_RC=0`, `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` —
  без ошибок; принятый образ не изменён. `vm-serial.log` `4c17cffd…`,
  `IMAGE-CHECK.log` `e7fce286…`.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 498/498,
`NO_PLAN_EVIDENCE=PASS` (18 новых), `PRIOR_XML=PASS` 480/480, `FIXTURE=PASS`,
`RECORDED=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**. По сохранённой серии: **16 решений
`no_plan` = 16 завершений; 17 показаний недоступных участников; 1 завершение с двумя
недоступными; во всех 16 случаях запасные отмечены на другом пути (`different_path=16`);
`fully_aged_completions=16`, максимум полностью измеренного возраста 287,0 с**; возраст
6,9 с из follow-up не добавлялся. `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`. Рабочий шлюз не опрашивался и не
менялся; после отчёта работа завершена.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `4fd8750ae40fea447ba9b4bf36f68de1c06c5633554b8cf39a91f9dcae7327b9` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `f264a47ef414a46705479b920833abebf836ec084ec67a3adcf7cd2e664b4b28` / `22ecc6c01b988c7624c83cd9743ca662a2bddde0f792d560559c743b73ce1c4b` / `4b58362b70d2f394f00685b2b31b51a9c01843dfe73ffaf051c40cbfc2fc66ec` |
| `evidence.log` / `rc.log` / `B.log` | `02d941e6c2d5f654206e1661aed9f00435ccfb140c46db7ac8331f5c1d10f5a5` / `325e8e55eee17e87479d421bafee4c3f5ef7640867eba3e5db0735d9fc5df0c4` / `c5c9091995cf64c62d4f0b480f3a265684f8c6ec1a53727805bf59c6cf50154a` |
| `A.log` / `vm-serial.log` | `030ae318fb2673602ba05598d6812c4c56b506b56b5b84f760115bf6ceb95379` / `4c17cffd4f49ceff1f09ee5ff33aa47060a27b37907e634f68c13f16eb3cd395` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `e7fce286e5ab789a1fa707eb555b4e83001b80770d797d9c03a1b4ca2d6023ba` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
