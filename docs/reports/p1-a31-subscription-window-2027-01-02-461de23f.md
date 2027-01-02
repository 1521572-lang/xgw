# ThinkCentre · P1 · Проверка условий обновления R2 и возврата из копии в VM (итог: PASS)

**Итог: PASS.** Строгий режим `--a31-subscription` и возврат R2 из копии подтверждены в
автономной VM. **CONTRACTS 719/719** за 50,01 с (0 skip/fail): 661 прежний случай и
**58 новых A31** (`test_release_window_archives` 25, `test_release_stable_health` 10,
`test_release_backup_window` 23), включая запреты подмены, 10 сценариев окна и 23
проверки копии; `CLI_REGRESSION=PASS`. **PAIR:** 766 членов, 710 исходников + 15 native
+ 41 каталог, 636 установленных файлов, 71 и 69 замен, 10 юнитов; `R6_AS_A31=REJECTED`,
`A31_AS_R6=REJECTED`, `WRONG_SIDECAR=REJECTED`. **WINDOW:** 31 чтение за 300 с (оба
параметра времени = 300), 3/0/0 участников, 58 запасных, 10 юнитов, 636 файлов; смешанное
дерево отклонено (`overlap=565`), systemd подтвердил 5 юнитов, обе точки входа MATCH,
перепроверка STABLE. **BACKUP:** обе границы, перестановка участников сохранена,
`A31_BACKUP_ARCHIVE_MISMATCH`, `R6_BACKUP_ARCHIVE_MISMATCH`, `XGW_MEMBERS_CHANGED` —
отклонены, БД цела. **SWITCH/RESTORE:** кандидат 636 → возврат R2 636 с совпадением
режимов, юнитов, комплекта, ярлыка, БД и fingerprint кода. **SHUTDOWN=PASS** (335 с),
образ `56c6af44…` не изменён; `SHA256SUMS` 16 строк (SHA `df3c0e43…`),
`SHA256SUMS.sha256` (SHA `9b550c28…`), результаты скопированы в закрытый `results-copy`.
`CI=NOT_RUN`.

**Первый сбой (подготовка, не продукт).** A остановился на проверке
`wc -l subscription-files == 193`: фактический diff `subscription..candidate` даёт
**192** пути, при этом SHA-256 этого списка `f8f7f652…` **совпадает с ожидаемым в
карточке**. Это опечатка в счётчике карточки; локальная проверка исправлена на 192,
после чего A прошёл. Кроме того, первый образ входа 175 МБ не вместил лишние бандлы,
скопированные из pin; во второй образ включены только 14 нужных файлов (200 МБ).
Код и тесты кандидата не менялись.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-subscription-window-2027-01-02-461de23f` |
| task_sha / task_sha256 | `e126937eb70016dea658fe450e453abeddb3e49c` / `d069d80a7f9f7a997cf3f88fcaa4b7dc029f2ef4b42464e86c137bab1b2047c7` |
| candidate_sha / parent / merge / orig | `461de23f…` / `56da3791…` / `07a47c3b…` / `6cd6d8fa…` |
| subscription / source_r2 / target / base | `58b32813…` / `cf36f302…` / `30bff0ad…` / `8bc9b21a…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-subscription-window-20270102` / `e4af8176…` |
| docs_head | `a9c0d89567fe55956aa0503824ec5a71507dffcd` |
| previous_report / task | `f8b3d824…` (MD `4362955f…`, JSON `bea3865e…`) / `2da73ab6…` (SHA `96d8dccf…`, бандл `43d66331…`) |
| sub_report / sub_task | `86f77594…` (MD `b8ad87b0…`, JSON `b16a8367…`) / `ee01469d…` |
| Время | VM `07:45:53–07:51:28Z` (335 с); гость `07:47:39–07:51:17Z` (218 с); `finished_at_utc=2027-01-02T07:55:52Z` |

## Коммиты и привязки (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `461de23fae1d13eeed2f3d6b6ce8a81a2aa6a852` |
| parent | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| subscription | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| source_r2 | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| theme | `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
| isolation | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
| standalone | `518cf4ceb0066239d0c3421487f363e054651466` |
| accepted | `88c6569f6d673c1a05b81a88452dd84287fb481f` |
| ruff_base | `dff423ce5174162f87b7d5c1a11f3628862491a5` |
| ci_base | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| fix | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| reads | `071472cf0f94203e264b7ef0f201a4662603921c` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| first | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| previous_report | `f8b3d82460901ef227f5446526d7b7184d4a6b25` |
| previous_task | `2da73ab6379dafe2ec94a2f0fe53ee47595e84ef` |
| sub_report | `86f77594067267fe4b05e19a71a322f342dd5904` |
| sub_task | `ee01469d65526eb323c9ddf1cf658098be683af1` |

## A: привязка, источники, входы, окружение

- **PIN=PASS:** задача `e126937e…` с родителем `f8b3d824…`, `task^^`=`a9c0d895…`,
  `task^^^`=`2da73ab6…`; бандл `e4af8176…`; родители `56da3791…`/`657fc1d5…`, merge
  `07a47c3b…`, orig `6cd6d8fa…`, R6 `58b32813…`, source_r2 `cf36f302…`, база
  `8bc9b21a…`, цель `30bff0ad…`; оба прежних отчёта/ТЗ/бандла сверены; поставка не
  изменилась от родителя (проверка ship-путей).
- **SOURCES=PASS (39 строк, SHA `d4572059…`):** 5 файлов кандидата, отчёты/ТЗ/бандлы
  предыдущих приёмок.
- **INPUTS=PASS (13 входов, SHA `8aa896e1…`):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 52746240 | `3026d5758582a9f122ac8be66397d47f922d1c9b78c987326d604e2808250ce3` |
| `parent.tar` | 52736000 | `e063523b712081a332fbdad53ac5ffaf3f2fa7b6860536292e195675ca71d583` |
| `subscription.tar` | 52131840 | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | 197 | `265ba16b8ea8fca42df6f86b8fd3a8eab83840b08b89d149641c5f2b7419b37e` |
| `subscription-files` | 5595 | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| `delta-r2` | 1724 | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| `delta-r6` | 1679 | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| `delta-r2-r6` | 180 | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `r2.tar.gz` | 2231692 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `r6.tar.gz` | 2233108 | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| `r6.sha256` | 104 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2239325 | `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710` |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | 104 | `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb` |
- **ENVIRONMENT=PASS:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2,
  coverage 7.10.7, PyQt6 6.6.1/Qt 6.4.2; манифест `cac36309…`; сеть только `lo`;
  входной носитель `ro`, результирующий — отдельный `rw`; образ Qt `56c6af44…`.
  Анцестри: 7 строк (`parent 0/1`, `merge 0/3`, `orig 0/144`, `base 0/155`,
  `target 0/156`, `subscription 0/16`, `source_r2 0/96`), SHA `3f15ca4b…`.

## B/C: контракты (719)

- `CONTRACTS RC=0`; **719 passed** за 50,01 с, 0 skipped, 0 failed.
- По модулям: `test_release_health_watch` 214, `test_release_stable_health` 122,
  `test_release_measured_health` 38, `test_release_systemd_recheck` 18,
  `test_release_archive_window_readiness` 53, `test_rotation_journal` 43,
  `test_release_window_archives` 127, `test_release_backup_window` 79,
  `test_rotation` 21, `test_daemon` 4.
- **58 новых A31:** `test_release_window_archives` 25, `test_release_stable_health` 10,
  `test_release_backup_window` 23; 661 прежний случай сохранён; `CLI_REGRESSION=PASS`
  (`test_cli_passes_wait_for_members`).
- 5 путей от родителя: `docs/helpers/release_archive_window_readiness.py`,
  `docs/helpers/release_backup_window.py`, `tests/test_release_backup_window.py`,
  `tests/test_release_stable_health.py`, `tests/test_release_window_archives.py`;
  192 пути от R6-ветки (фактический diff; хеш `f8f7f652…` совпадает с ожидаемым).

## D: PAIR — архивы, замена, запреты

- `PAIR=PASS MEMBERS=766 FILES=636 R2_TO_A31=71 R6_TO_A31=69 UNITS=10`.
- 710 исходных файлов (payload `e844c049…`), 15 native, 41 каталог, 766 членов.
- **Три списка замен** (полные списки ниже):

### R2 → R6 — 8 путей, SHA-256 `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22`

```
src/xgw/gui/listing.py
src/xgw/gui/pages.py
src/xgw/watch/panel.py
src/xgw/watch/status.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/catalog.py
vpn_ui/xgw/overview.py
vpn_ui/xgw/sidebar.py
```

### R2 → кандидат — 72 путей, SHA-256 `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552`

```
README.md
packaging/README.md
packaging/verify_release.py
src/xgw/actions.py
src/xgw/apply/applier.py
src/xgw/apply/singbox_generation.py
src/xgw/apply/singbox_process.py
src/xgw/cli.py
src/xgw/config.py
src/xgw/cores.py
src/xgw/cost.py
src/xgw/daemon.py
src/xgw/desync/cache.py
src/xgw/desync/client.py
src/xgw/desync/experiment.py
src/xgw/desync/flowseal.py
src/xgw/desync/monitor_recovery.py
src/xgw/desync/schema.py
src/xgw/desync/vpn_control.py
src/xgw/desync/worker.py
src/xgw/diag.py
src/xgw/engine.py
src/xgw/freepool/pool.py
src/xgw/freepool/probe.py
src/xgw/freepool/stats.py
src/xgw/freepool/store.py
src/xgw/freepool/traffic.py
src/xgw/generator/builder.py
src/xgw/generator/diff.py
src/xgw/generator/phone.py
src/xgw/generator/profiles.py
src/xgw/gui/app.py
src/xgw/gui/listing.py
src/xgw/gui/model.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/theme.py
src/xgw/gui/traffic.py
src/xgw/gui/window.py
src/xgw/gui/zapret2.py
src/xgw/install.py
src/xgw/logs.py
src/xgw/managed.py
src/xgw/net/lan.py
src/xgw/nfqws2.py
src/xgw/parsers/common.py
src/xgw/parsers/convert.py
src/xgw/parsers/sbjson.py
src/xgw/parsers/xray_json.py
src/xgw/paths.py
src/xgw/store.py
src/xgw/uninstall.py
src/xgw/watch/panel.py
src/xgw/watch/panel_status_runtime.py
src/xgw/watch/shadow.py
src/xgw/watch/standalone.py
src/xgw/watch/status.py
src/xgw/watch/status_page.py
src/xgw/watch/status_snapshot.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/xraycore/binary.py
src/xgw/xraycore/service.py
src/xgw/zapret2.py
vpn_ui/main_xgw.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/catalog.py
vpn_ui/xgw/overview.py
vpn_ui/xgw/panels.py
vpn_ui/xgw/sidebar.py
vpn_ui/xgw/tools_window.py
vpn_ui/xgw/window.py
```

### R6 → кандидат — 70 путей, SHA-256 `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f`

```
README.md
packaging/README.md
packaging/verify_release.py
src/xgw/actions.py
src/xgw/apply/applier.py
src/xgw/apply/singbox_generation.py
src/xgw/apply/singbox_process.py
src/xgw/cli.py
src/xgw/config.py
src/xgw/cores.py
src/xgw/cost.py
src/xgw/daemon.py
src/xgw/desync/cache.py
src/xgw/desync/client.py
src/xgw/desync/experiment.py
src/xgw/desync/flowseal.py
src/xgw/desync/monitor_recovery.py
src/xgw/desync/schema.py
src/xgw/desync/vpn_control.py
src/xgw/desync/worker.py
src/xgw/diag.py
src/xgw/engine.py
src/xgw/freepool/pool.py
src/xgw/freepool/probe.py
src/xgw/freepool/stats.py
src/xgw/freepool/store.py
src/xgw/freepool/traffic.py
src/xgw/generator/builder.py
src/xgw/generator/diff.py
src/xgw/generator/phone.py
src/xgw/generator/profiles.py
src/xgw/gui/app.py
src/xgw/gui/listing.py
src/xgw/gui/model.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/theme.py
src/xgw/gui/traffic.py
src/xgw/gui/window.py
src/xgw/gui/zapret2.py
src/xgw/install.py
src/xgw/logs.py
src/xgw/managed.py
src/xgw/net/lan.py
src/xgw/nfqws2.py
src/xgw/parsers/common.py
src/xgw/parsers/convert.py
src/xgw/parsers/sbjson.py
src/xgw/parsers/xray_json.py
src/xgw/paths.py
src/xgw/store.py
src/xgw/uninstall.py
src/xgw/watch/panel.py
src/xgw/watch/panel_status_runtime.py
src/xgw/watch/shadow.py
src/xgw/watch/standalone.py
src/xgw/watch/status.py
src/xgw/watch/status_page.py
src/xgw/watch/status_snapshot.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/xraycore/binary.py
src/xgw/xraycore/service.py
src/xgw/zapret2.py
vpn_ui/main_xgw.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/panels.py
vpn_ui/xgw/sidebar.py
vpn_ui/xgw/tools_window.py
vpn_ui/xgw/window.py
```

- `R6_AS_A31=REJECTED`, `A31_AS_R6=REJECTED`, `WRONG_SIDECAR=REJECTED`;
  10 юнитов совпадают; README.md вне установленного дерева.

## E: WINDOW, BACKUP, SWITCH, RESTORE

- **WINDOW:** `SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636
  UNITS=10`; `observed_s = measurement_span_s = 300`; 3 живых / 0 мёртвых / 0
  неизмеренных; 58 запасных; 10 юнитов; systemd подтвердил 5; обе точки входа MATCH;
  `systemd_recheck=STABLE`; архивы `2adffdd9…/1bfa110c…/55a80f62…`.
- **Смешанное дерево:** `MIXED=REJECTED` (baseline 636, candidate 566, overlap 565);
  gate `BLOCKED` с `SUBSCRIPTION_PICKER_BASELINE_MISMATCH`; на исходном R2 совпало 565
  файлов с кандидатом и 636 с baseline; 71 изменение.
- **BACKUP:** `BACKUP=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH DB=OK`; обе
  границы копирования; перестановка сохранена; `A31_BACKUP_ARCHIVE_MISMATCH`,
  `R6_BACKUP_ARCHIVE_MISMATCH`, `XGW_MEMBERS_CHANGED` — `REJECTED`; код и защищённые
  файлы не изменились; БД `quick_check=ok`, значение сохранено.
- **SWITCH/RESTORE:** `SWITCH=PASS CANDIDATE=636 PROTECTED=MATCH DB=OK`;
  `RESTORE=PASS R2=636 MODES=MATCH UNITS=10 BUNDLE=MATCH DB=OK`; возврат к 636 R2,
  режимы, ярлык, 10 юнитов, комплект и БД совпали; fingerprint кода равен исходному.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN_GIT** | **PASS** | Задача e126937e, бандл e4af8176, родители/merge/orig/R2/база/цель, обе прежние приёмки (f8b3d824 и 86f77594), 39 источников, 13 входов, окружение — совпали; поставка не изменилась от родителя (git diff --exit-code по ship-путям); A PASS, B PASS, ENVIRONMENT=PASS; ancestry 7 строк SHA 3f15ca4b… |
| **CONTRACTS** | **PASS** | 719/719 passed за 50,01 с, 0 skip/fail; модули: health_watch 214, stable_health 122, measured_health 38, systemd_recheck 18, archive_window_readiness 53, rotation_journal 43, window_archives 127, backup_window 79, rotation 21, daemon 4; A31-новые 58 (window_archives 25, stable_health 10, backup_window 23); CLI_REGRESSION=PASS (test_cli_passes_wait_for_members); 661 прежний случай сохранён |
| **PAIR** | **PASS** | 766 членов, 710 исходников + 15 native + 41 каталог; 3 списка замен: R2→R6 8, R2→A31 72, R6→A31 70 (ARCHIVE_DELTA/HASH PASS); 636 файлов, 71 и 69 установленных замен, 10 юнитов; R6_AS_A31=REJECTED, A31_AS_R6=REJECTED, WRONG_SIDECAR=REJECTED; PAIR=PASS MEMBERS=766 FILES=636 R2_TO_A31=71 R6_TO_A31=69 UNITS=10 |
| **WINDOW** | **PASS** | SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10; observed_s=measurement_span_s=300; 3 alive/0 dead/0 unmeasured; 58 запасных; 10 юнитов; systemd confirmed=5, обе точки входа MATCH, recheck STABLE, архивы точные; MIXED=REJECTED (baseline=636, overlap=565; gate BLOCKED SUBSCRIPTION_PICKER_BASELINE_MISMATCH); 565 совпадений с кандидатом на R2 |
| **BACKUP** | **PASS** | BACKUP=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH DB=OK; обе границы копирования (anchor и end) подтверждены; перестановка участников сохраняет anchors/builds/settings; A31_BACKUP_ARCHIVE_MISMATCH=REJECTED, R6_BACKUP_ARCHIVE_MISMATCH=REJECTED, XGW_MEMBERS_CHANGED=REJECTED; код и защищённые файлы не менялись |
| **SWITCH_RESTORE** | **PASS** | SWITCH=PASS CANDIDATE=636 PROTECTED=MATCH DB=OK (R2→A31: 636/636, matched_baseline=565, changed=71, защищённые файлы и БД целы); RESTORE=PASS R2=636 MODES=MATCH UNITS=10 BUNDLE=MATCH DB=OK (возврат к 636 R2, режимы/ярлык/юниты/комплект/БД совпали, прежний fingerprint кода) |
| **SHUTDOWN** | **PASS** | QEMU_RC=0, ELAPSED_S=335; guest_power_down=true; qemu-img check exit 0; disk_io_errors 0/0; образ-основа 56c6af44… до и после не изменён; SHA256SUMS (16 строк, SHA df3c0e43…) и SHA256SUMS.sha256 (SHA 9b550c28…) проверены в VM и на хосте, результаты скопированы в закрытый results-copy (0700/0400); сеть только lo |

## F: результаты и SHUTDOWN

- 18 файлов результата: 16 выходов + `SHA256SUMS` (16 строк, SHA `df3c0e43…`) +
  `SHA256SUMS.sha256` (77 байт, SHA `9b550c28…`, строка
  `df3c0e4365d28a5af4ce1cdf439daf93446838db9133163adf909d2b965cdc39  SHA256SUMS`).
- Результаты скопированы в закрытый `results-copy` (0700/0400); `sha256sum -c` по
  `SHA256SUMS` и `SHA256SUMS.sha256` — OK. На GitHub публикуется только отчёт.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=335`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `WIN_INNER_RC=0`, `WIN_END_UTC=07:51:17Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.
- **Первый запуск:** mkfs входного образа 175 МБ не смог записать `subscription.tar`
  из-за лишних бандлов в staging; образ пересобран с 14 нужными файлами (200 МБ), после
  чего VM прошла полностью. A: 193→192 (см. выше).

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными,
временным префиксом R2 и заглушками systemd/демона. Реальные службы, шлюз, устройства,
конфигурация, БД и журналы не затрагивались; на хосте не было сборки, распаковки и
запуска проверок. Условия в VM не дают разрешения на установку: для неё нужны отдельное
решение владельца, приёмка конкретного архива, строгая проверка и свежая сверенная копия.
`CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (39), `INPUTS=PASS` (13), `ENVIRONMENT=PASS`,
`CONTRACTS=PASS` 719/719 (58 новых A31, 661 прежний), `PAIR=PASS` (766; 636; 71/69;
10; три отказа), `WINDOW=PASS` (31/300; 3/0/0; 58; 10; mixed rejected),
`BACKUP=PASS` (обе границы; reorder; три отказа), `SWITCH=PASS` (636),
`RESTORE=PASS` (636; modes/units/bundle/DB), `SHUTDOWN=PASS`,
`RESULTS=PASS` (18 файлов, `SHA256SUMS`/`SHA256SUMS.sha256`), **`OVERALL=PASS`**;
`CI=NOT_RUN`. Первый сбой — расхождение счётчика карточки 193/192 при совпадающем
ожидаемом хеше и подготовка входа; продукт не затронут.

## Выходы и SHA256SUMS (16 строк, SHA-256 `df3c0e43…`)

| # | Файл | SHA-256 |
| --- | --- | --- |
| 1 | `contract-check.log` | `5cbed10defe6c7118974cd0efde20fc31cb9f9d8062abe4ee20178873f223b0d` |
| 2 | `contracts.log` | `b7ac12776382bd1ce6d5ae150fe2303dbbeddc418bfbb11576e30f6314476873` |
| 3 | `contracts.xml` | `5028c98b2a3fb96d8d8c1936f4a8f051f653a273f36d814adaa7af4d198cc8d5` |
| 4 | `delta-r2` | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| 5 | `delta-r2-r6` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| 6 | `delta-r6` | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| 7 | `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 8 | `files` | `265ba16b8ea8fca42df6f86b8fd3a8eab83840b08b89d149641c5f2b7419b37e` |
| 9 | `inputs.sha256` | `8aa896e1fbd42ebef4c16667fc617a4a3f9d04ed38ad36b42da9a2e0d1a3383f` |
| 10 | `pair.log` | `e375e96b479ba1fa5414ab23d7fc60dab270a0266bc2b76bd9207f61594497ef` |
| 11 | `payload.sha256` | `e844c049a85567da157226d5f359519832da7d47e38b05349c913577b5ad6b08` |
| 12 | `source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| 13 | `sources.sha256` | `d4572059d8696c93b18cf36316319eaabd0a4f4ccfc778e9ebdace17815a8c86` |
| 14 | `steps.log` | `a6c17a71dafa28d622c924c84875d0056adbedc80d95cee7d385f13247646735` |
| 15 | `subscription-files` | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| 16 | `window.log` | `0bb8b3d5d1921e2e741bda3c5ae6f2b0df48c236ed2d7e49a3ba454f93b14fc0` |

## Порядок строк SHA256SUMS (16 выходов, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./contract-check.log` | `5cbed10defe6c7118974cd0efde20fc31cb9f9d8062abe4ee20178873f223b0d` |
| 2 | `./contracts.log` | `b7ac12776382bd1ce6d5ae150fe2303dbbeddc418bfbb11576e30f6314476873` |
| 3 | `./contracts.xml` | `5028c98b2a3fb96d8d8c1936f4a8f051f653a273f36d814adaa7af4d198cc8d5` |
| 4 | `./delta-r2` | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| 5 | `./delta-r2-r6` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| 6 | `./delta-r6` | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| 7 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 8 | `./files` | `265ba16b8ea8fca42df6f86b8fd3a8eab83840b08b89d149641c5f2b7419b37e` |
| 9 | `./inputs.sha256` | `8aa896e1fbd42ebef4c16667fc617a4a3f9d04ed38ad36b42da9a2e0d1a3383f` |
| 10 | `./pair.log` | `e375e96b479ba1fa5414ab23d7fc60dab270a0266bc2b76bd9207f61594497ef` |
| 11 | `./payload.sha256` | `e844c049a85567da157226d5f359519832da7d47e38b05349c913577b5ad6b08` |
| 12 | `./source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| 13 | `./sources.sha256` | `d4572059d8696c93b18cf36316319eaabd0a4f4ccfc778e9ebdace17815a8c86` |
| 14 | `./steps.log` | `a6c17a71dafa28d622c924c84875d0056adbedc80d95cee7d385f13247646735` |
| 15 | `./subscription-files` | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| 16 | `./window.log` | `0bb8b3d5d1921e2e741bda3c5ae6f2b0df48c236ed2d7e49a3ba454f93b14fc0` |

## changed_files (5 путей от родителя)

```
docs/helpers/release_archive_window_readiness.py
docs/helpers/release_backup_window.py
tests/test_release_backup_window.py
tests/test_release_stable_health.py
tests/test_release_window_archives.py
```

## subscription_files (192 пути от R6-ветки; карточка указывает 193 — см. первый сбой)

```
.github/workflows/unit.yml
README.md
REPO_DIGEST.md
VPN_IMPROVEMENT_PLAN.md
android/RELEASE-SIGNING.md
android/app/build.gradle.kts
android/app/src/main/assets/index.html
android/app/src/main/java/net/xgw/android/ConfigCheck.kt
android/app/src/main/java/net/xgw/android/MainActivity.kt
android/app/src/main/java/net/xgw/android/PanelPolicy.kt
android/app/src/main/java/net/xgw/android/PhoneXray.kt
android/app/src/main/java/net/xgw/android/VpnSession.kt
android/app/src/main/java/net/xgw/android/XgwVpn.kt
android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
android/gradle.properties
android/gradle/wrapper/gradle-wrapper.properties
docs/handoff/NEXT_STEP.md
docs/helpers/acceptance_test_gate.py
docs/helpers/release_archive_window_readiness.py
docs/helpers/release_backup_window.py
docs/plans/MECHANISMS-2026-12-31.md
docs/plans/ROADMAP.md
docs/plans/STATUS-INDEX.md
packaging/README.md
packaging/verify_release.py
src/xgw/actions.py
src/xgw/apply/applier.py
src/xgw/apply/singbox_generation.py
src/xgw/apply/singbox_process.py
src/xgw/cli.py
src/xgw/config.py
src/xgw/cores.py
src/xgw/cost.py
src/xgw/daemon.py
src/xgw/desync/cache.py
src/xgw/desync/client.py
src/xgw/desync/experiment.py
src/xgw/desync/flowseal.py
src/xgw/desync/monitor_recovery.py
src/xgw/desync/schema.py
src/xgw/desync/vpn_control.py
src/xgw/desync/worker.py
src/xgw/diag.py
src/xgw/engine.py
src/xgw/freepool/pool.py
src/xgw/freepool/probe.py
src/xgw/freepool/stats.py
src/xgw/freepool/store.py
src/xgw/freepool/traffic.py
src/xgw/generator/builder.py
src/xgw/generator/diff.py
src/xgw/generator/phone.py
src/xgw/generator/profiles.py
src/xgw/gui/app.py
src/xgw/gui/listing.py
src/xgw/gui/model.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/theme.py
src/xgw/gui/traffic.py
src/xgw/gui/window.py
src/xgw/gui/zapret2.py
src/xgw/install.py
src/xgw/logs.py
src/xgw/managed.py
src/xgw/net/lan.py
src/xgw/nfqws2.py
src/xgw/parsers/common.py
src/xgw/parsers/convert.py
src/xgw/parsers/sbjson.py
src/xgw/parsers/xray_json.py
src/xgw/paths.py
src/xgw/store.py
src/xgw/uninstall.py
src/xgw/watch/panel.py
src/xgw/watch/panel_status_runtime.py
src/xgw/watch/shadow.py
src/xgw/watch/standalone.py
src/xgw/watch/status.py
src/xgw/watch/status_page.py
src/xgw/watch/status_snapshot.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/xraycore/binary.py
src/xgw/xraycore/service.py
src/xgw/zapret2.py
tests/requirements-ci.txt
tests/run_unit_ci.sh
tests/stand/lan_client.py
tests/stand/test_machine.py
tests/stand/test_stand_parts.py
tests/stand/test_stand_tailscale.py
tests/test_acceptance_gate.py
tests/test_api_integration.py
tests/test_appapi.py
tests/test_applier.py
tests/test_apply_live.py
tests/test_cli_commands.py
tests/test_convert.py
tests/test_cores.py
tests/test_daemon.py
tests/test_daemon_main.py
tests/test_desync_cache.py
tests/test_desync_event_socket.py
tests/test_desync_flowseal.py
tests/test_desync_monitor_policy.py
tests/test_desync_vpn_control.py
tests/test_desync_worker.py
tests/test_diag.py
tests/test_diff.py
tests/test_dns_protection.py
tests/test_dualcore.py
tests/test_engine.py
tests/test_events.py
tests/test_fq_codel_guarded_rollback.py
tests/test_fragment.py
tests/test_freepool.py
tests/test_freepool_backend.py
tests/test_freepool_cancel.py
tests/test_freepool_candidates.py
tests/test_freepool_diary_window.py
tests/test_freepool_sources.py
tests/test_freepool_traffic.py
tests/test_generator.py
tests/test_gui_map_https.py
tests/test_gui_poll.py
tests/test_gui_qt.py
tests/test_install.py
tests/test_install_code_readiness.py
tests/test_leak_incident.py
tests/test_masking.py
tests/test_nfqws2.py
tests/test_noble_qt_image.py
tests/test_noble_stand_cleanup.py
tests/test_noble_xray_inventory.py
tests/test_notify_page.py
tests/test_ops.py
tests/test_panel.py
tests/test_panel_installed_trial.py
tests/test_parsers.py
tests/test_paths.py
tests/test_playback_seek_flow.py
tests/test_proton_code_backup.py
tests/test_proton_code_live.py
tests/test_release_archive_gui.py
tests/test_release_archive_window_readiness.py
tests/test_release_backup_window.py
tests/test_release_health_watch.py
tests/test_release_provenance.py
tests/test_release_stable_health.py
tests/test_release_status_rollback.py
tests/test_release_subscription_rollback.py
tests/test_release_window_archives.py
tests/test_rotation_journal.py
tests/test_rustdesk_session_evidence.py
tests/test_selective_admission.py
tests/test_selective_vpn_range.py
tests/test_shutdown_invocation_acceptance.py
tests/test_singbox_attestation.py
tests/test_singbox_generations.py
tests/test_singbox_live.py
tests/test_standalone_cdn_compare.py
tests/test_standalone_exit_evidence.py
tests/test_state_db_live_audit.py
tests/test_store.py
tests/test_subscription_pipeline.py
tests/test_t11_panel_login_check.py
tests/test_tailscale_t2.py
tests/test_thinkcentre_acceptance_plan.py
tests/test_usage.py
tests/test_verify_apk_update.py
tests/test_vpn_ui_dashboard.py
tests/test_vpn_ui_map_visibility.py
tests/test_vpn_ui_sidebar.py
tests/test_vpn_ui_window.py
tests/test_watchdog_progress_gate.py
tests/test_xray_outbound_layout.py
tests/test_xray_restart_sections.py
tests/test_xray_traffic_rpc.py
tests/test_xray_transition.py
tests/test_zapret2.py
tests/test_zapret2_panel.py
tests/test_zapret2_redirect.py
tests/test_zapret2_status_reader.py
vpn_ui/main_xgw.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/panels.py
vpn_ui/xgw/sidebar.py
vpn_ui/xgw/tools_window.py
vpn_ui/xgw/window.py
```
