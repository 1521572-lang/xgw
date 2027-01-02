# ThinkCentre · P1 · Условия обновления R2 и возврат из копии для архива A31 с исправлением Xray (итог: PASS)

**Итог: PASS.** Для новой пары A31 с исправлением окна перезапуска Xray (`a6ed93e9…`)
подтверждены строгий режим `--a31-deferred-hosts`, обе границы копирования и возврат R2.
**CONTRACTS 761/761** (0 skip/fail): 719 прежних + **42 новых** (30 выбора архива в
`window_archives`, 12 копии в `backup_window`). **PAIR:** 766 членов, 710+15+41; замены
R2→R6 8, R2→A31 72, R6→A31 70, прежний A31→новый A31 **1** (только `applier.py`);
636 установленных, 71/69, 10 юнитов; прежний applier и прежний sidecar, R6 и A31
отклонены как подмена. **WINDOW:** 31 чтение за 300 с, 3/0/0, 58 запасных, 10 юнитов,
636 файлов, 565 совпадений с кандидатом; смешанное дерево отклонено. **BACKUP:** обе
границы, перестановка сохранена; подмены R6, прежнего A31 (пара и sidecar) и участника
отклонены; БД цела. **SWITCH/RESTORE:** кандидат 636 → возврат R2 636 с совпадением
режимов, юнитов, комплекта, ярлыка и БД. **SHUTDOWN=PASS** (349 с), образ `56c6af44…`
не изменён; `SHA256SUMS` — 17 строк (SHA `3072f4c9…`), `SHA256SUMS.sha256` (SHA
`1a765b89…`), результаты в закрытом `results-copy`. `CI=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b` |
| task_sha / task_sha256 | `5153622093ce72974aa9e0332a38013a534f3c93` / `5c8fe158d54360cd49c8ae8abb7d4cf1129590e1f48373ac752b9fd49e8ba3a0` |
| candidate_sha / parent / merge / orig | `4a1c111b…` / `d5bf2906…` / `07a47c3b…` / `6cd6d8fa…` |
| subscription / source_r2 / target / base | `58b32813…` / `cf36f302…` / `30bff0ad…` / `8bc9b21a…` |
| old_a31 / old_a31_report / old_a31_task | `56da3791…` / `f8b3d824…` / `2da73ab6…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-deferred-hosts-readiness-20270102` / `2a043043…` |
| docs_head | `754e75540dfafb07a44b539fa92a23e8fff386e6` |
| previous_report / task | `015a574f…` (MD `3955fcdc…`, JSON `7f07f4ba…`) / `511d5485…` (SHA `f22499c0…`, бандл `c31aec51…`) |
| sub_report / sub_task | `86f77594…` (MD `b8ad87b0…`, JSON `b16a8367…`) / `ee01469d…` |
| Время | VM `10:07:30–10:13:19Z` (349 с); гость `10:09:10–10:13:08Z` (238 с); `finished_at_utc=2027-01-02T10:17:29Z` |

## Коммиты и привязки (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `4a1c111b4fbc7a6a2ada9098f7f3186fa668d6f4` |
| parent | `d5bf2906cf01cdb519f75007cd86995753f76988` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| subscription | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| source_r2 | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| old_a31 | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| old_a31_report | `f8b3d82460901ef227f5446526d7b7184d4a6b25` |
| old_a31_task | `2da73ab6379dafe2ec94a2f0fe53ee47595e84ef` |
| previous_report | `015a574f11745c75aabe522cdc7ab03ba1592165` |
| previous_task | `511d548548d20946520fbe9082af45314553dc78` |
| sub_report | `86f77594067267fe4b05e19a71a322f342dd5904` |
| sub_task | `ee01469d65526eb323c9ddf1cf658098be683af1` |

## A: привязка, источники, входы, окружение

- **PIN=PASS:** задача `51536220…` с родителем `015a574f…`, `task^^`=`754e7554…`,
  `task^^^`=`511d5485…`; бандл `2a043043…`; родители/merge/orig/R2/R6/база/цель; три
  прежних отчёта/ТЗ/бандла: deferred-hosts archive `015a574f…`/`511d5485…`, A31
  `56da3791…`/`f8b3d824…`/`2da73ab6…`, R6 `86f77594…`/`ee01469d…`; от родителя
  поставка не менялась (changed_files 4: 2 помощника и 2 теста).
- **SOURCES=PASS (44 строки, SHA `6d130cf2…`)**, **INPUTS=PASS (16 входов, SHA `1a8c5b56…`):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 52756480 | `36eac015a3719b564244acf9a640d4dfdc788317fccbd5611544bc21c0d7e354` |
| `parent.tar` | 52756480 | `f9178e1d76d0155338e0a411f4b9cb4f9819e556eb995043104d2e6f559ee33f` |
| `subscription.tar` | 52131840 | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | 161 | `166560337a89735bd8b474bfa254657150a6f53ba4ee94f6348cf6e902ba2a5f` |
| `subscription-files` | 5595 | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| `delta-r2` | 1724 | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| `delta-r6` | 1679 | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| `delta-r2-r6` | 180 | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta-a31` | 25 | `f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3` |
| `a31.tar.gz` | 2239325 | `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710` |
| `a31.sha256` | 104 | `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb` |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2239371 | `a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa` |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | 104 | `8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985` |
| `r2.tar.gz` | 2231692 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `r6.tar.gz` | 2233108 | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| `r6.sha256` | 104 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
- **ENVIRONMENT=PASS:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2,
  coverage 7.10.7, PyQt6 6.6.1/Qt 6.4.2; манифест `cac36309…`; сеть только `lo`,
  `-nic none`; входной носитель `ro`, результирующий — отдельный `rw`.
- **ANCESTRY:** 7 строк (`parent 0/1`, `merge 0/5`, `orig 0/146`, `base 0/157`,
  `target 0/158`, `subscription 0/18`, `source_r2 0/98`), SHA `c226b4e6…`.
- **PAYLOAD:** 710 исходных файлов, SHA `143026fc…`; `source-check` 710/710;
  changed_files — 4, subscription_files — 192.

## B/C: контракты (761)

- `CONTRACTS RC=0`; **761 passed**, 0 skipped, 0 failed.
- По модулям: `test_release_health_watch` 214, `test_release_stable_health` 122,
  `test_release_measured_health` 38, `test_release_systemd_recheck` 18,
  `test_release_archive_window_readiness` 53, `test_rotation_journal` 43,
  `test_release_window_archives` 157, `test_release_backup_window` 91,
  `test_rotation` 21, `test_daemon` 4.
- **42 новых:** 30 выбора архива (`window_archives` 157 = 127 + 30) и 12 копии
  (`backup_window` 91 = 79 + 12); 719 прежних сохранены; `CLI_REGRESSION=PASS`.

## D: PAIR — архивы, замены, запреты

- `PAIR=PASS MEMBERS=766 FILES=636 R2_TO_A31=71 R6_TO_A31=69 PRIOR_TO_NEW=1 UNITS=10`.
- 710 исходных + 15 native + 41 каталог; 636 установленных; 10 юнитов.
- **Четыре списка замен** (полные списки ниже):

### Прежний A31 → новый A31 — 1 путей, SHA-256 `f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3`

```
src/xgw/apply/applier.py
```

### R2 → новый A31 — 72 путей, SHA-256 `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552`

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

### R6 → новый A31 — 70 путей, SHA-256 `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f`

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

- `OLD_APPLIER=REJECTED`, `R6_AS_A31=REJECTED`, `A31_AS_R6=REJECTED`,
  `WRONG_SIDECAR=REJECTED r6.sha256`, `WRONG_SIDECAR=REJECTED a31.sha256`;
  новая пара `a6ed93e9…` и sidecar `8d86d15c…`.

## E: WINDOW, BACKUP, SWITCH, RESTORE

- **WINDOW:** `SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636
  UNITS=10`; `observed_s = measurement_span_s = 300`; 3/0/0; 58 запасных; 10 юнитов;
  полный R2 636, 565 совпадений с кандидатом; `MIXED=REJECTED` (overlap=565,
  `SUBSCRIPTION_PICKER_BASELINE_MISMATCH`); systemd подтвердил 5, обе точки входа MATCH,
  `systemd_recheck=STABLE`; архивы новой пары.
- **BACKUP:** `BACKUP=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH DB=OK`; обе
  границы, перестановка сохранена; `A31_DEFERRED_HOSTS_BACKUP_ARCHIVE_MISMATCH`
  (подмена на R6 и на прежнюю пару/старый sidecar), `R6_BACKUP_ARCHIVE_MISMATCH`,
  `A31_BACKUP_ARCHIVE_MISMATCH`, `XGW_MEMBERS_CHANGED` — `REJECTED`; БД `quick_check=ok`.
- **SWITCH/RESTORE:** `SWITCH=PASS CANDIDATE=636 PROTECTED=MATCH DB=OK` (установленный
  `applier.py` = `ae8c1194…`); `RESTORE=PASS R2=636 MODES=MATCH UNITS=10 BUNDLE=MATCH
  DB=OK`; возврат к 636 R2, режимы, ярлык, 10 юнитов, комплект и БД совпали.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN_GIT** | **PASS** | ТЗ 51536220, бандл 2a043043, родители/merge/orig/R2/R6/база/цель, три прежних отчёта/ТЗ/бандла (deferred-hosts archive 015a574f, A31 f8b3d824, R6), 44 источника, 16 входов, 710 файлов поставки (143026fc…), окружение совпали; поставка от родителя не изменилась; changed_files 4, subscription_files 192; ancestry SHA c226b4e6… |
| **CONTRACTS** | **PASS** | 761/761 passed, 0 skip/fail: 719 прежних + 42 новых (30 выбора архива в window_archives, 12 копии в backup_window); модули: health_watch 214, stable_health 122, measured_health 38, systemd_recheck 18, archive_window_readiness 53, rotation_journal 43, window_archives 157, backup_window 91, rotation 21, daemon 4; CLI_REGRESSION=PASS |
| **PAIR** | **PASS** | 766 членов; 710+15+41; четыре списка: R2→R6 8, R2→A31 72, R6→A31 70, прежний A31→новый A31 1 (только applier.py); 636 файлов, 71/69 установленных замен, 10 юнитов; OLD_APPLIER=REJECTED, R6_AS_A31=REJECTED, A31_AS_R6=REJECTED, WRONG_SIDECAR для r6.sha256 и a31.sha256=REJECTED; PAIR=PASS … PRIOR_TO_NEW=1 |
| **WINDOW** | **PASS** | SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10; observed_s=measurement_span_s=300; 3/0/0; 58 запасных; 10 юнитов; полный R2 (636), 565 совпадений с кандидатом; MIXED=REJECTED (overlap=565); systemd confirmed=5, точки входа MATCH, recheck STABLE; архивы новой пары |
| **BACKUP** | **PASS** | BACKUP=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH DB=OK; обе границы; перестановка сохранена; отклонены: R6, прежний A31 (дважды: подмена пары и sidecar), R6-замена и XGW_MEMBERS_CHANGED; БД quick_check=ok |
| **SWITCH_RESTORE** | **PASS** | SWITCH=PASS CANDIDATE=636 PROTECTED=MATCH DB=OK (установленный applier.py = ae8c1194…; baseline 636/565, changed 71); RESTORE=PASS R2=636 MODES=MATCH UNITS=10 BUNDLE=MATCH DB=OK; защищённые файлы, режимы, ярлык, 10 юнитов, комплект и БД совпали |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (ELAPSED_S=349), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… до и после не изменён; сеть только lo; SHA256SUMS (17 строк, SHA 3072f4c9…) и SHA256SUMS.sha256 (SHA 1a765b89…) проверены в VM и на хосте; results-copy закрыт (0700/0400) |

## F: результаты и SHUTDOWN

- 19 файлов результата: 17 выходов + `SHA256SUMS` (17 строк, SHA `3072f4c9…`) +
  `SHA256SUMS.sha256` (77 байт, SHA `1a765b89…`, строка
  `3072f4c95b9c69587e068b5ea0b1dca2a422240134fac237fa3bd31f3e55205d  SHA256SUMS`).
- Результаты скопированы в закрытый `results-copy` (0700/0400); `sha256sum -c` по
  `SHA256SUMS` и `SHA256SUMS.sha256` — OK. На GitHub публикуется только отчёт.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=349`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `RDN_INNER_RC=0`, `RDN_END_UTC=10:13:08Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.
- **Первый сбой:** локальная сборка входного образа 165 МБ не смогла записать
  `subscription.tar` (18 файлов ~159 МБ + метаданные ext4); образ пересобран на 200 МБ,
  после чего VM прошла все фазы без отказов. Ошибка подготовки, не продукта.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными,
временным префиксом R2 и заглушками systemd/демона. Реальные службы, шлюз, устройства,
конфигурация, БД и журналы не затрагивались; на хосте не было сборки, распаковки и
запуска проверок. Условия в VM разрешения на установку не дают: для неё нужны отдельное
решение владельца, приёмка конкретного архива, строгая проверка и свежая сверенная
копия. `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (44), `INPUTS=PASS` (16), `ENVIRONMENT=PASS`,
`CONTRACTS=PASS` 761/761 (42 новых: 30+12; 719 прежних), `PAIR=PASS` (766; 636;
71/69; prior→new=1; запреты), `WINDOW=PASS` (31/300; 3/0/0; 58; 10; mixed rejected),
`BACKUP=PASS` (обе границы; reorder; запреты), `SWITCH=PASS` (636),
`RESTORE=PASS` (636; modes/units/bundle/DB), `SHUTDOWN=PASS`, `RESULTS=PASS`
(19 файлов, обе ведомости), **`OVERALL=PASS`**; `CI=NOT_RUN`. Новая пара `a6ed93e9…`
подтверждена для условий обновления и возврата в VM; установка на шлюз — отдельное
решение владельца.

## Выходы и SHA256SUMS (17 строк, SHA-256 `3072f4c9…`)

| # | Файл | SHA-256 |
| --- | --- | --- |
| 1 | `./contract-check.log` | `98bc75a71550101b061ed341e05d92354cb9859c44c8c7896e35d504435a8bf6` |
| 2 | `./contracts.log` | `ea50f7f3a3a03187faf243a6e3afa021a22ebeb7d6e1065210101b2a7bb8debe` |
| 3 | `./contracts.xml` | `41caebfe86de8b9329f7617773dc550c65d058703aca56926296c208311a0aae` |
| 4 | `./delta-a31` | `f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3` |
| 5 | `./delta-r2` | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| 6 | `./delta-r2-r6` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| 7 | `./delta-r6` | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| 8 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 9 | `./files` | `166560337a89735bd8b474bfa254657150a6f53ba4ee94f6348cf6e902ba2a5f` |
| 10 | `./inputs.sha256` | `1a8c5b5690d43acd8dcd35a039f423f02ea2eeb57932e7f14d6ac07d58d072cf` |
| 11 | `./pair.log` | `e00b4ab2514fd1684a6e2b442f3389f599579abc1831bfcbd946edac6e96af04` |
| 12 | `./payload.sha256` | `143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd` |
| 13 | `./source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| 14 | `./sources.sha256` | `6d130cf2c5a047cc61eebdd20ee58d4e15e2a11f3ec459c248796f4ecfdbb57d` |
| 15 | `./steps.log` | `a6c17a71dafa28d622c924c84875d0056adbedc80d95cee7d385f13247646735` |
| 16 | `./subscription-files` | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| 17 | `./window.log` | `423f9d09ea1f128e8f27c4a606086079baeef9bafb31a6464e6979dbeb228f31` |

## changed_files (4 пути от родителя)

```
docs/helpers/release_archive_window_readiness.py
docs/helpers/release_backup_window.py
tests/test_release_backup_window.py
tests/test_release_window_archives.py
```

## subscription_files (192 пути от R6-ветки)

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
