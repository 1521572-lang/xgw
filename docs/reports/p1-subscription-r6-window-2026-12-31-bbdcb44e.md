# ThinkCentre · P1 · Проверка условий обновления R2 до R6 и копии для возврата в VM (итог: PASS)

**Итог: PASS.** В автономной VM на готовом образе Qt, **без сети и без установки пакетов**,
выполнены строгий режим `--subscription-picker-r6` и `sample_after_r6_window` на временном
дереве. **CONTRACTS=PASS — 661/661** (65,15 с): 602 прежних случая сохранены полностью
(`PRIOR_XML=PASS PREVIOUS=602/602`), добавлено **59** новых — **27** проверок архивов R6,
**10** сценариев окна с тремя участниками и **22** проверки копии. Все 636 файлов и 10
юнитов совпали; R2/R5/R6 сверены; подмены R5↔R6 отклонены; временное дерево прошло
636/635/636 и 628/629/628; синтетическое окно — **31 чтение за 300 с**, 3 участника, 58
запасных; копия — 636 файлов, 10 юнитов, комплект и настройки совпали, перестановка
проходит, замена при том же числе участников отклонена. **Сеть не использовалась ни при
подготовке, ни при проверке; sudo не применялся.** Рабочий шлюз не затронут.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r6-window-2026-12-31-bbdcb44e` |
| task_sha / task_sha256 | `6a36bd74f6cf552eb4e30de2109cafbdaba1e5b6` / `723d63f679e4284d036a82d1b01d9c7eec142e426cd11a9c730442def6d3ef41` |
| candidate / candidate_sha | `bbdcb44eb1d9b9739c7afba3952cd729aea89d83` / `bbdcb44eb1d9b9739c7afba3952cd729aea89d83` |
| parent | `7edb9312eaac94a3d4db1d19305714eceef94e13` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r6-window-20261231` / `7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1` |
| candidate_tar / parent_tar / files | `a312ad9b…` / `0a0eafc1…` / `265ba16b…` |
| helper / backup_helper | `4d12787a…` / `ca8ebefb…` |
| window_tests / tests / backup_tests | `19caff37…` / `63f9135d…` / `d58c6b49…` |
| delta / delta5 / names | `f1fcd3e3…` / `5d86c257…` / `5c363e68…` |
| R2 / R5 / R6 | `2adffdd9…` (2 231 692 Б) / `d2024c2c…` (2 233 002 Б) / `4b76a9de…` (2 233 108 Б) |
| sidecar R5 / R6 | `6cb70bbf…` / `5d480635…` |
| watch/panel.py R2/R5 / R6 | `957bbe00…` / `2c77c5a6…` |
| watch/status.py R2 / R6 | `3bff8ae6…` / `85b7aa26…` |
| sidebar.py R2 / R5,R6 | `0fa5c5ca…` / `a835b2d5…` |
| prior report (стенд R6) | `db505d6da50d2c616f9917d3a39ffb6d2ef80465`; MD `1a74a2d1…`, JSON `a5d6e0ca…` |
| prior contracts (R5 backup) | `bab871aaf1417af77c34c9e191457ca048699471`; XML `9b0dfae5…` |
| ancestry.txt SHA-256 | `1998cc84bb34240a40841c31caa23c1672dc01ef0408671e028cbf5b2f1f9fa0` |
| Время | `started_at_utc=2026-12-31T17:52:50Z`; VM `17:53:43–17:58:33Z` (290 с); гость `17:56:03–17:58:21Z`; `finished_at_utc=2026-12-31T18:01:45Z` |

## PRIOR_REVIEW (без изменения прежней пары)

- **Сеть при подготовке:** в отчёте `db505d6d…` подготовка стенда использовала сеть вопреки
  ТЗ, тестовая VM работала офлайн. Подтверждено; в этой задаче использован только готовый
  образ Qt, сеть отсутствовала на всех этапах, пакеты не устанавливались.
- **`tests/test_subscription_pipeline.py`:** у `12befc2e…` и `7edb9312…` SHA-256 одинаков —
  **`60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751`**. В JSON прежнего
  отчёта ошибочно указан более ранний `4d493d43…` из `a403ef1c…`.
- **`src/xgw/watch/panel.py`:** кандидат стенда `7edb9312…` и его родитель `12befc2e…`
  оба содержат R6-панель **`2c77c5a6…`**; R5-архив (`d2024c2c…`) содержит R5-панель
  **`957bbe00…`**. Родительский коммит — это R6-дерево (R6 panel/status/sidebar), а R5-архив
  собран из исходников R5; поэтому родительский коммит и контрольный R5-архив не совпадают
  по `panel.py`. Значения `watch_panel_sha256`/`parent_watch_panel_sha256` `2c77c5a6…` в
  прежнем отчёте верны; неверно было только поле pipeline.
- **Число 131:** это сумма **девяти** групп JSON: `6+4+23+20+10+18+10+6+34=131`; в строке
  суммы MD прежнего отчёта лишний раз добавлено `+20` (151). JSON-разбивка верна, 9 групп.
- Прежняя пара отчётов не изменялась; стенд R6 не повторялся.

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `bbdcb44e…`; от цели `0←138`, от R2-основы — `0←78`; бандл `7554efe2…` проверен, один
  head, родитель подтверждён. Изменены 5 файлов: `release_archive_window_readiness.py`,
  `release_backup_window.py`, `test_release_window_archives.py`,
  `test_release_stable_health.py`, `test_release_backup_window.py`; поставка, `panel.py`,
  `status.py`, `sidebar.py`, `test_subscription_pipeline.py` не менялись.
- **ANCESTRY=PASS:** `transfer 12befc2e… 136 76`; `rollback 7edb9312… 137 77`;
  `window bbdcb44e… 138 78` (SHA-256 `1998cc84…`).
- **INPUTS=PASS (11 строк, 12 файлов):** `baseline.tar.gz` `2adffdd9…`,
  `candidate.tar.gz` `4b76a9de…`, `candidate.sha256` `5d480635…`, `reference.tar.gz`
  `d2024c2c…`, `reference.sha256` `6cb70bbf…`, `candidate.tar` `a312ad9b…`,
  `parent.tar` `0a0eafc1…`, `delta`, `delta5`, `names`, `prior.xml` `9b0dfae5…`;
  `sources.sha256` — 11 строк, SHA-256 `b1fc16a8…`; `prior.xml` взят из отчёта R5-копии
  `bab871aa…` (602 случая).
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест `cac36309…` (38 805 Б) не изменился;
  `-nic none`, только `lo`, вход только для чтения, `-B -P`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`,
  `XGW_ROOT` во временном каталоге; пакеты не устанавливались.

## CONTRACTS 661/661 (65,15 с)

| Модуль | Кейсов |
| --- | --- |
| `test_release_health_watch` | 214 |
| `test_release_stable_health` | 112 |
| `test_release_measured_health` | 38 |
| `test_release_systemd_recheck` | 18 |
| `test_release_archive_window_readiness` | 53 |
| `test_rotation_journal` | 43 |
| `test_release_window_archives` | 102 |
| `test_release_backup_window` | 56 |
| `test_rotation` | 21 |
| `test_daemon` | 4 |

- **PRIOR_XML:** 602/602 прежних случая прошли; ключи прежнего XML совпали с текущими за
  вычетом 59 новых (`old.keys() == cases.keys() - new`).
- **CLI_REGRESSION=PASS:** `test_release_stable_health::test_cli_passes_wait_for_members`.
- **SUBSCRIPTION_PICKER_R4=18**, **SUBSCRIPTION_PICKER_R5=24**, **WINDOW_R5=10**,
  **BACKUP_HANDOFF_R5=16** — сохранены.
- **27 новых проверок архивов R6:** 18 базовых fault-сценариев picker + `r5_for_r6`,
  `r6_for_r5`, `both_pickers`, `base_sidebar`, `r4_sidebar`, `foreign_sidebar`, `base_panel`,
  `foreign_panel`, `foreign_status`.
  - **Неверная пара до наблюдения:** `r5_for_r6` (флаг R6 с SHA R5) → код 2,
    `--subscription-picker-r6 requires the accepted R2 and R6 archives`;
    `r6_for_r5` (флаг R5 с SHA R6) → код 2,
    `--subscription-picker-r5 requires the accepted R2 and R5 archives`; наблюдение не
    начиналось.
  - **Ошибка состава файлов:** `base_panel` и `foreign_panel` → `READINESS=ERROR … unexpected
    subscription panel` (код 2); `foreign_status` → `unexpected subscription status` (код 2).
  - **Блокировка после проверки установки:** `incomplete_install` (matched_baseline 635) →
    код 3, `window_check.state=BLOCKED`, `blocked_by=["SUBSCRIPTION_PICKER_BASELINE_MISMATCH"]`.
  - Остальные отказы: `SUBSCRIPTION_PICKER_BASELINE_MISMATCH`, `MOBILE_INSTALL_LAYOUT_MISMATCH`,
    `MOBILE_REGISTERED_UNITS_MISMATCH`, `MOBILE_RELEASE_BUNDLE_NOT_MATCHED`,
    `MOBILE_STATUS_BASELINE_MISMATCH`, `prior_block`; успешный путь `none` — код 0.
- **10 сценариев окна с 3 участниками и 58 запасными:** `healthy` — успех за 300 с;
  `checking` — 310 с; `unmeasured` — 460 с; `assembly` — 460 с; блокировки: `new_member` —
  `XGW_MEMBERS_CHANGED` (150 с), `unavailable` — `XGW_MEMBERS_UNAVAILABLE` (40 с),
  `daemon` — `SYSTEMD_DAEMON_CHANGED_DURING_READ` (300 с), `mixed_files` —
  `SUBSCRIPTION_PICKER_BASELINE_MISMATCH` (300 с), `missing_unit` —
  `MOBILE_REGISTERED_UNITS_MISMATCH` (300 с), `bundle` — `MOBILE_RELEASE_BUNDLE_NOT_MATCHED`
  (300 с).
- **22 проверки копии R6:** 1 успех перестановки — `test_r6_backup_handoff_reordered[3]`;
  **15 отказов до чтения снимка** (9 gate + 6 drift) и **6 отказов на границе копирования**
  (layout). Точные коды:
  - до чтения: `wrong_pair` → `R6_BACKUP_ARCHIVE_MISMATCH`; `blocked`, `unstable`, `short`,
    `stale`, `missing`, `incomplete` → `R6_BACKUP_WINDOW_UNCONFIRMED`; `empty`, `unmeasured` →
    `R6_BACKUP_MEMBERS_UNCONFIRMED`; `count`, `replacement` → `XGW_MEMBERS_CHANGED`;
    `build` → `XGW_ASSEMBLY_CHANGED_DURING_BACKUP`; `settings` → `XGW_SETTINGS_CHANGED`;
    `daemon` → `SYSTEMD_DAEMON_CHANGED_DURING_BACKUP`; `gap` → `XGW_BACKUP_OBSERVATION_GAP`;
  - граница копирования: `wrong_base` → `R6_BACKUP_ARCHIVE_MISMATCH`; `r6_for_r5` →
    `R5_BACKUP_ARCHIVE_MISMATCH`; `missing_layout`, `overlap`, `units`, `bundle` →
    `R6_BACKUP_LAYOUT_MISMATCH`.

## D: архивы, раскладка, окно и копия

- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8` (R2→R6, 8 замен).
  **DELTA_R5=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (R5→R6, только `panel.py`).
  Три архива распакованы, `ARCHIVE=PASS` для `2adffdd9…`, `d2024c2c…`, `4b76a9de…`.
- **PAIR_LAYOUT=PASS:** 636 файлов; неизменных 628; изменённых R2→R6 — 8; R5→R6 — 1.
  **R5_AS_R6=REJECTED** и **R6_AS_R5=REJECTED** — `unexpected subscription change`
  (неверная пара отклонена до наблюдения).
- **BACKUP_R5_AS_R6=REJECTED** (`R6_BACKUP_ARCHIVE_MISMATCH`) и
  **BACKUP_R6_AS_R5=REJECTED** (`R5_BACKUP_ARCHIVE_MISMATCH`).
- **STAGED_LAYOUT=PASS:** baseline 636; после подмены `panel.py` на R6 — 635 совпадений с
  базой и 629 с кандидатом; после возврата — снова 636.
- **SYNTHETIC_WINDOW=PASS:** 31 чтение за 300 с (наблюдение и измерение по 300 с),
  3 участника, 58 запасных, 636 файлов, 10 юнитов; `CHECKS_PASSED`, `blocked_by=[]`,
  systemd confirmed 5, launcher/desktop/session `MATCH`, recheck `STABLE`; приватные
  идентификаторы в gate отсутствуют.
- **COPY_BOUNDARIES=PASS:** копия временного дерева — 636 файлов, 10 юнитов, комплект
  `MATCH`, настройки совпали; два чтения по краям копии (открытие и финал) выполнены
  отдельно от 31 чтения окна; перестановка участников проходит; артефакты сборки (10) и
  настройки не меняются. **SAME_COUNT_REPLACEMENT=REJECTED** — `XGW_MEMBERS_CHANGED`.
- **Семь выходов:** `environment.txt`, `contracts.xml`, `contracts.log`,
  `contract-check.log`, `DELTA-R2-R6.log`, `DELTA-R5-R6.log`, `pair.log`; `SHA256SUMS`
  (7 строк) проверен, все OK; перенесённые хеши совпали с диском результата.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=290`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R6WIN_INNER_RC=0`,
  `R6WIN_END_UTC=17:58:21Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён. Локальных поправок команд не потребовалось.

## Границы

Только временное дерево, синтетические данные и подменённые часы в автономной VM; рабочий
шлюз остаётся на R2. `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML,
логи, пути и конфигурации не публикуются. Для установки R6 на рабочий шлюз требуется
отдельное решение владельца, новая строгая проверка и свежая сверенная копия.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (136/76, 137/77, 138/78),
`PRIOR_REVIEW=DONE`, `INPUTS=PASS` (11 строк, 12 файлов), `ENVIRONMENT=PASS` (сеть нигде не
использовалась), `CONTRACTS=PASS` 661/661 (602+59), `PRIOR_XML=PASS` 602/602,
`SUBSCRIPTION_PICKER_R6=PASS` 27, `WINDOW_R6=PASS` 10, `BACKUP_HANDOFF_R6=PASS` 22,
`DELTA_R2=PASS` (766/8), `DELTA_R5=PASS` (766/1), `PAIR_LAYOUT=PASS` (636/628/8/1),
`R5_AS_R6=REJECTED`, `R6_AS_R5=REJECTED`, `BACKUP_R5_AS_R6=REJECTED`,
`BACKUP_R6_AS_R5=REJECTED`, `STAGED_LAYOUT=PASS` (636/635/636),
`SYNTHETIC_WINDOW=PASS` (31/300 с, 3/58, 636/10), `COPY_BOUNDARIES=PASS`,
`SAME_COUNT_REPLACEMENT=REJECTED`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Условия обновления
R2→R6 и копии для возврата подтверждены; прежние 602 случая сохранены, 59 новых проверок
прошли; сеть и установка пакетов не использовались.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.sha256` | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `candidate.tar` | `a312ad9bbff51f41650c99b5e32afbf1847d2dd07dc1759d7689c025bc5ac8b8` |
| `candidate.tar.gz` | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24` |
| `prior.xml` | `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` |
| `reference.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `reference.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |

## Семь выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `DELTA-R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| `DELTA-R5-R6.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `contract-check.log` | `613834f5d6c7a1eceaa6948a87e91d109d9fb327625a0f94e25be02a0fb71d8d` |
| `contracts.log` | `ddcdda9adfd0d0e49cf6b2c258500e0921baefb9ee7fcd131cd2fdad68e20058` |
| `contracts.xml` | `241afb94107cf78e9b0d2a9795ed90118a3c0f90c75d4065d2df3b337f5b0b8a` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `pair.log` | `5b89c7c6c1f554b4a894a656d7b649390b25e89bc8db2691a825da9f7d912951` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `controller` `release_archive_window_readiness.py` / `release_backup_window.py` | `4d12787a6df7bdbf610a2d94fe11db46f92c1735ca14e7049245f13da50592ff` / `ca8ebefb23eb127bb32a61c1e139e041e03ac4e9269ceb7243f35483270ea9c9` |
| `test_release_window_archives.py` / `test_release_stable_health.py` / `test_release_backup_window.py` | `19caff37a9117e581fd133cc5433140c605db6353939280e2f58d93cb8cc07fe` / `63f9135d66dc9f7a131c15d0bedca271214b44060fdf0525833f480f1ab7a0be` / `d58c6b49b783903f5796c761eb57e21dca6cd85397ea28a7e77183aa3a851a12` |
| `SHA256SUMS` | `50e6fd0be1028860ceede5e35ec8ca5d984898bac2b5bf41f3887d0a5afde7e4` |
| `sources.sha256` / `ancestry.txt` | `b1fc16a8bc155c14f5572257da673d0bc0fd2cc8e892ffb79e7f57af31d3c92d` / `1998cc84bb34240a40841c31caa23c1672dc01ef0408671e028cbf5b2f1f9fa0` |
| `A.log` / `B.log` / `vm-serial.log` | `a0729d95ceb5e55a94b873b594cc9399e15c1fbb67f631965e4f41fe50234612` / `257ea3c625f3339d244553f4fe74d83f30e5e38d1b92980ee8165de03c01e0d3` / `a255927cf23fdcfddb76eeefc32c0f1c5da611cc5378d56aa312d7006a12ec0d` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `50785814f5fe2796f211c3c002a42fc5e73b6141227940f6cb6d6701167b0cbd` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `panel.py` R2/R5 / R6 | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` / `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| `status.py` R2 / R6 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` / `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| `sidebar.py` R2 / R5,R6 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` / `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| Прежний отчёт MD / JSON | `1a74a2d1b6c3e3fb172254fae6e7b92b3ebe96a23097a51ae7534d508c3ec9fb` / `a5d6e0caa8ec3aa61a4a6bcf12c12c24f93de864ed501fbebf3145e0d8cb8e3b` |
| R5 backup report MD / JSON | `bd6debac14dbd0a6443dd81996de7a741b2c2070ded5a368ad8d2419ef4a5058` / `21fb1cc01d5658e4c20991f712e1eb122f5e74cc6399201638b3123e6ce69380` |
