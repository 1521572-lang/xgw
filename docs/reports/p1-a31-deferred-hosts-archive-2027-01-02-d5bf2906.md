# ThinkCentre · P1 · Linux-архив A31 с исправлением окна перезапуска Xray (итог: PASS)

**Итог: PASS.** Новый Linux-архив для исходников `d5bf2906…` (A31-P1.1) собран дважды
идентично: `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` — **2 239 371 байт**, SHA-256
`a6ed93e9…`; `cmp` архивов и sidecar, `sha256sum -c` в A и B. Состав: **766 членов =
710 исходных + 15 zapret2 + 41 каталог**; 10 ресурсов панели, 10 юнитов.
**DELTA:** A31→кандидат — **только `src/xgw/apply/applier.py`** (`e4fa31c9…` →
`ae8c1194…`); R2→R6 8, R2→кандидат 72, R6→кандидат 70; 71/69 установленных замен;
README вне 636. **SWITCH:** 636/636, 10/10, 71 замена, возврат байтов и режимов.
Из установленного префикса: **APPLIER 56/56** (43 Applier + 13 Diff, включая три
сценария закрытия окна), **OFFSCREEN 50/50**, **X11 50/50** (ключи/исходы/свойства
совпадают), **ACCESS 58/58**, **QT 63/63**, **QT_HINT=PASS** (`filters=3 toggle=1`),
**PANEL 18/18**. **EXPORT=PASS**: новая пара передана и сверена в новом закрытом
`release-copy` (0700/0400; 2 239 371 Б, `a6ed93e9…`, sidecar 104 Б `8d86d15c…`);
`SHA256SUMS` — 40 строк, SHA `a37d811a…`. **SHUTDOWN=PASS** (1139 с), образ
`56c6af44…` не изменён, сеть только `lo`. `CI=NOT_RUN`. Первый сбой — подготовка
входа (образ 130 МБ мал для 16 файлов); пересобран 160 МБ, в госте все 15 шагов `RC=0`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906` |
| task_sha / task_sha256 | `511d548548d20946520fbe9082af45314553dc78` / `f22499c0933419b9224ce69e9d6e9a94c4165d39064995065f4e8ae4576abe6c` |
| candidate_sha / parent / merge / orig | `d5bf2906…` / `461de23f…` / `07a47c3b…` / `6cd6d8fa…` |
| subscription / source_r2 / target / base | `58b32813…` / `cf36f302…` / `30bff0ad…` / `8bc9b21a…` |
| old_a31 / old_a31_report / old_a31_task | `56da3791…` / `f8b3d824…` / `2da73ab6…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-deferred-hosts-window-20270102` / `c31aec51…` |
| docs_head | `f9365ad1b6fd2007ad52f55a479fb20857796831` |
| previous_report / task | `b9850f71…` (MD `0fcb425d…`, JSON `baa08444…`) / `6f799d1f…` (SHA `aac7311a…`, бандл `c31aec51…`) |
| sub_report / sub_task | `86f77594…` (MD `b8ad87b0…`, JSON `b16a8367…`) / `ee01469d…` |
| Время | VM `09:17:44–09:36:43Z` (1139 с); гость `09:19:20–09:36:33Z` (1033 с); `finished_at_utc=2027-01-02T09:41:20Z` |

## Коммиты и привязки (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `d5bf2906cf01cdb519f75007cd86995753f76988` |
| parent | `461de23fae1d13eeed2f3d6b6ce8a81a2aa6a852` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| subscription | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| source_r2 | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| old_a31 | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| old_a31_report | `f8b3d82460901ef227f5446526d7b7184d4a6b25` |
| old_a31_task | `2da73ab6379dafe2ec94a2f0fe53ee47595e84ef` |
| previous_report | `b9850f711d7337d6d9e9e228a7f41cdf12727564` |
| previous_task | `6f799d1fa48652a2d348ccbf853c75fb67b408ec` |
| sub_report | `86f77594067267fe4b05e19a71a322f342dd5904` |
| sub_task | `ee01469d65526eb323c9ddf1cf658098be683af1` |

## A: привязка, источники, входы, окружение

- **PIN=PASS:** задача `511d5485…` с родителем `b9850f71…`, `task^^`=`f9365ad1…`,
  `task^^^`=`6f799d1f…`; бандл `c31aec51…`; родители/merge/orig/R2/R6/база/цель;
  три прежних отчёта/ТЗ/бандла: A31 `56da3791…`/`f8b3d824…`/`2da73ab6…`,
  deferred hosts `6f799d1f…`, R6 `86f77594…`/`ee01469d…`; поставка от родителя —
  2 пути, из них в ship только `src/xgw/apply/applier.py`.
- **SOURCES=PASS (61 строка, SHA `a09fd3d0…`)**, **INPUTS=PASS (14 входов, SHA `677b706b…`):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 52756480 | `f9178e1d76d0155338e0a411f4b9cb4f9819e556eb995043104d2e6f559ee33f` |
| `subscription.tar` | 52131840 | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | 47 | `6c0304994c8e7f4ecafd0567880f7a4f7e1767539ed531b46965f202629da583` |
| `subscription-files` | 5595 | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| `delta-r2` | 1724 | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| `delta-r6` | 1679 | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| `delta-r2-r6` | 180 | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta-a31` | 25 | `f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3` |
| `baseline.tar.gz` | 2210773 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `r2.tar.gz` | 2231692 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `r6.tar.gz` | 2233108 | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| `r6.sha256` | 104 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `a31.tar.gz` | 2239325 | `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710` |
| `a31.sha256` | 104 | `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb` |
- **ENVIRONMENT=PASS:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2,
  coverage 7.10.7, PyQt6 6.6.1/Qt 6.4.2; манифест `cac36309…`; сеть только `lo`,
  `-nic none`; входной носитель `ro`, результирующий — отдельный `rw`.
- **ANCESTRY:** 7 строк (`parent 0/1`, `merge 0/4`, `orig 0/145`, `base 0/156`,
  `target 0/157`, `subscription 0/17`, `source_r2 0/97`), SHA `acc8b685…`.
- **PAYLOAD:** 710 исходных файлов, SHA `143026fc…`; `source-check` 710/710;
  changed_files — 2, subscription_files — 192.

## B/C: сборки, состав, замены

- **REPACK:** A и B из `baseline.tar.gz` (Linux v0.2.0, 2 210 773 Б, `ae5c6b30…`);
  обе — **2 239 371 Б**, SHA `a6ed93e9…`; `cmp` архивов и sidecar, `sha256sum -c`;
  runtime внутри каждого проверен в LAYOUT.
- **PAYLOAD:** `PAYLOAD=PASS FILES=725 SOURCE=710 NATIVE=15 DIRS=41` дважды;
  15 native-файлов совпали с baseline; 10 ресурсов панели и 10 юнитов совпали.
- **DELTA:** четыре сравнения (ARCHIVE_DELTA=PASS, MEMBERS=766):

### A31 → кандидат — 1 путей, SHA-256 `f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3`

```
src/xgw/apply/applier.py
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

- `A31_DELTA=PASS INSTALLED=1 APPLIER=ae8c1194…`; `LAYOUT=PASS R2_TO_R6=8
  R2_TO_CANDIDATE=71 R6_TO_CANDIDATE=69`; README.md — единственный путь последних двух
  списков вне 636; 10 юнитов совпадают.

## D: установка и проверки из префикса

- **SWITCH=PASS:** `START BASELINE` → `UPDATE CANDIDATE` (установленный
  `applier.py` = `ae8c1194…`) → `RETURN BASELINE`; 636/636 файлов, 10/10 юнитов,
  71 замена, возврат байтов и режимов, `missing/extra/drift=0`.
- **PREFIX=PASS:** `MANIFEST=MATCH FILES=636`; `panel.py` SHA `f56f44b9…`;
  импорты из установленного префикса (`IMPORTS=PREFIX`); симлинки и фикстуры — OK.
- **APPLIER:** **56/56** (43 `test_applier` + 13 `test_diff`) за 22,80 с, включая три
  сценария `test_deferred_hosts_rechecks_window_before_restart`; 0 skip/fail.
- **SUBSCRIPTIONS:** OFFSCREEN **50/50** (219,01 с), X11 **50/50** (244,71 с; Xvfb +
  dbus-run-session); ключи, исходы и свойства JUnit совпадают; XML побайтово
  различаются только временем/длительностями; 6 записей visibility в каждом режиме:
| Режим | Вариант | catalog | replies | mobile | all/responding | hidden | selected_second |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OFFSCREEN | `0-live` | [125, 1] | [15, 1] | 0 | 2/2 | 1 | True |
| OFFSCREEN | `0-stale` | [125, 1] | [15, 0] | 0 | 2/2 | 1 | True |
| OFFSCREEN | `0-waiting` | [125, 1] | [15, 0] | 0 | 2/2 | 1 | True |
| OFFSCREEN | `110-live` | [15, 1] | [15, 1] | 110 | 2/2 | 1 | True |
| OFFSCREEN | `110-stale` | [15, 1] | [15, 0] | 110 | 2/2 | 1 | True |
| OFFSCREEN | `110-waiting` | [15, 1] | [15, 0] | 110 | 2/2 | 1 | True |
| X11 | `0-live` | [125, 1] | [15, 1] | 0 | 2/2 | 1 | True |
| X11 | `0-stale` | [125, 1] | [15, 0] | 0 | 2/2 | 1 | True |
| X11 | `0-waiting` | [125, 1] | [15, 0] | 0 | 2/2 | 1 | True |
| X11 | `110-live` | [15, 1] | [15, 1] | 110 | 2/2 | 1 | True |
| X11 | `110-stale` | [15, 1] | [15, 0] | 110 | 2/2 | 1 | True |
| X11 | `110-waiting` | [15, 1] | [15, 0] | 110 | 2/2 | 1 | True |
- **ACCESS:** 58/58 (55+3) за 10,89 с; **QT:** 63/63 (12+9+42) за 134,36 с;
  **QT_HINT:** `QT_HINT=PASS filters=3 toggle=1` (4 кнопки);
  **PANEL:** `PACKED_PANEL=PASS CASES=18` (12+6) за 19,39 с;
  `PACKED_PANEL_BYTES=MATCH FILES=2`.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | ТЗ 511d5485, бандл c31aec51, родители/merge/orig/R2/R6/база/цель, три прежних отчёта/ТЗ/бандла (A31 56da3791, deferred hosts 6f799d1f, R6), 61 источник, 14 входов, 710 файлов поставки (143026fc…) и окружение совпали; changed_files 2, subscription_files 192; ancestry SHA acc8b685… |
| **REPACK** | **PASS** | Две независимые сборки A и B из baseline: обе 2 239 371 Б, SHA a6ed93e9…; cmp архивов и sidecar; sha256sum -c в A и B; REPRODUCIBLE=PASS; runtime внутри каждого проверен (PAYLOAD ×2, MANIFEST=636, UNITS=10, WEB=10, NATIVE=VALID) |
| **PAYLOAD** | **PASS** | 710 исходных (core 209 + proton 431 + upstream 70) + 15 native + 41 каталог = 766 членов; 10 ресурсов панели и 10 юнитов; payload.sha256 143026fc…; source-check 710/710; native-хэши равны baseline |
| **DELTA** | **PASS** | A31→кандидат: только src/xgw/apply/applier.py (1 путь; A31_DELTA=PASS INSTALLED=1 APPLIER=ae8c1194…; старый e4fa31c9…); R2→R6 8, R2→кандидат 72, R6→кандидат 70; 71 и 69 установленных замен; README вне 636; 636 файлов, 10 юнитов; четыре ARCHIVE_DELTA=PASS |
| **SWITCH** | **PASS** | R2→кандидат→R2: 636/636 файлов, 10/10 юнитов, 71 замена, возврат байтов и режимов; на UPDATE установленный applier.py = ae8c1194…; SWITCH=PASS |
| **APPLIER** | **PASS** | 56/56 из временной установки (43 Applier + 13 Diff, 22,80 с), включая три сценария закрытия окна; импорты из установленного префикса (IMPORTS=PREFIX); applier.py в префиксе SHA ae8c1194…; 0 skip/fail |
| **SUBSCRIPTIONS** | **PASS** | OFFSCREEN и X11 по 50/50; все ключи, исходы и свойства совпадают; 6 записей visibility в каждом режиме: hidden=1, catalog [125,1]/[15,1], replies [15,1]/[15,0], responding_groups=2, selected_second=true; порядок main/backup, скрытая запись исключена, «Отвечают» с обеими группами, «Все» 125/15 |
| **ACCESS** | **PASS** | 58/58 (55 test_subscription_access + 3 test_panel, 10,89 с); мобильные узлы отделены, ручной выбор и маршруты без согласия исключены, устаревшие ответы не живые; IMPORTS=PREFIX, panel.py f56f44b9… |
| **QT** | **PASS** | 63/63 (12 window + 9 Qt + 42 dashboard, 134,36 с); QT_HINT=PASS filters=3 toggle=1; X11 через Xvfb+dbus-run-session; импорты из установленного префикса; 0 skip/fail |
| **PANEL** | **PASS** | PACKED_PANEL=PASS CASES=18 (test_panel 12 + test_netcheck 6, 19,39 с) из проверенного архива; целостность снимка, события, pin и бюджет; PACKED_PANEL_BYTES=MATCH FILES=2 |
| **EXPORT** | **PASS** | EXPORT=PASS; пара A передана и скопирована в новый закрытый release-copy (0700/0400): архив 2 239 371 Б SHA a6ed93e9…, sidecar 104 Б SHA 8d86d15c…, строка «a6ed93e9…  xgw-0.2.0-linux-x86_64-zapret2.tar.gz»; cmp и sha256sum -c — OK; SHA256SUMS 40 строк SHA a37d811a… |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (ELAPSED_S=1139), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… до и после не изменён; сеть только lo; SHA256SUMS проверен в VM и на хосте, результаты в закрытом каталоге |

## E: выгрузка, SHA256SUMS и SHUTDOWN

- **EXPORT=PASS:** новая пара A передана из VM и скопирована в **новый закрытый**
  `release-copy` (0700/0400):
  - архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` — **2 239 371 байт**, SHA-256
    `a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa`;
  - sidecar `xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` — **104 байта**, SHA-256
    `8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985`, точная строка:
    `a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa  xgw-0.2.0-linux-x86_64-zapret2.tar.gz`.
  - `cmp` архива и sidecar — OK, `sha256sum -c` — OK; на GitHub пара не публикуется.
- **SHA256SUMS:** 40 строк (40 выходов), SHA-256
  `a37d811af7c634cab1c7a5ca6d45939c2022765c257a0f0f422fa3536bf65b37`; проверен в VM и
  на хосте; содержимое — в таблице ниже. `SHA256SUMS.sha256` в этом ТЗ не создаётся.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1139`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `HSA_INNER_RC=0`, `HSA_END_UTC=09:36:33Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.
- **Первый сбой:** локальная сборка входного образа 130 МБ не смогла записать
  `subscription.tar` (16 файлов ~109 МБ + метаданные ext4); образ пересобран на 160 МБ,
  после чего VM прошла все 15 шагов без отказов. Ошибка подготовки, не продукта.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными,
временными HOME/TMPDIR/XDG_RUNTIME_DIR/XGW_ROOT и Xvfb внутри гостя. Реальные службы,
Xray, sing-box, SSTP, pppd, VPN, шлюз, устройства, конфигурация, БД и журналы не
затрагивались; на хосте не было сборки, распаковки и запуска проверок. Принятая
проверка возврата из копии относится к прежнему A31; для новой пары нужна отдельная
проверка условий и возврата в VM. Для установки требуются отдельное решение владельца,
приёмка конкретного архива, строгая проверка и свежая сверенная копия.
`CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (61), `INPUTS=PASS` (14), `ENVIRONMENT=PASS`,
`REPACK=PASS` (A=B, 2 239 371 Б, `a6ed93e9…`), `PAYLOAD=PASS` (710+15+41=766; 10+10),
`DELTA=PASS` (A31→1 только applier.py; 8/72/70; 71/69; README вне), `SWITCH=PASS`
(636/636, 10/10), `APPLIER=PASS` 56/56, `OFFSCREEN=PASS` 50/50, `X11=PASS` 50/50,
`ACCESS=PASS` 58/58, `QT=PASS` 63/63, `QT_HINT=PASS`, `PANEL=PASS` 18/18,
`CONTRACT=PASS`, `EXPORT=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**; `CI=NOT_RUN`.
Новая пары сохранена; для неё нужна отдельная проверка окна/возврата.

## Выходы и SHA256SUMS (40 строк, SHA-256 `a37d811a…`)

| # | Файл | SHA-256 |
| --- | --- | --- |
| 1 | `./A31-CANDIDATE.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| 2 | `./ACCESS.log` | `15e13727c31e2d960245e4ba7207997f3fa6247c7d19da2d18c0a9a2b3dfcc31` |
| 3 | `./ACCESS.xml` | `9d0ca7cfa61cb3dd9ff68a9f547385026c1dcff0a56fae14d445409214e9b0f6` |
| 4 | `./APPLIER.log` | `9b51ea047492e8b213ae130c4f1326a2d35201532dffd6b157214063b589659c` |
| 5 | `./APPLIER.xml` | `c5f223690a77281b77730daffe790e3b477ae88fbcda323ec80a938ca552c7f0` |
| 6 | `./OFFSCREEN.log` | `b102eb562f43344beb2a169d0d7eed461ae18f25585ea6dc6d74588f2ad1ed24` |
| 7 | `./OFFSCREEN.xml` | `b119f4b1c86434802f32fb770cf0fe6ece6aa1be838cfa38f901b4ad28f83533` |
| 8 | `./PANEL.log` | `a6014abe3fc5e04460ec5234168532ba20580df2b79b458736e7c92948152f62` |
| 9 | `./PREFIX.log` | `819734ef1b0ac577bbbb1a37a95891ad8d047b6f9aadd0f83336350f3887bc84` |
| 10 | `./QT.log` | `de5d460c001f4819249c896fae43e4bf8490895f552fd4a44d79313d172ce9b0` |
| 11 | `./QT.xml` | `7868040f363cbad04fc35bdaab42f47a7b64c03bde41ac22fcb961b73e5e5ae9` |
| 12 | `./QT_HINT.log` | `e8ec902df2ffe03936b1a6d4f276e7a090d03b612658d6c1eb9fddfd55e76e75` |
| 13 | `./R2-CANDIDATE.log` | `9cd2b811b0b5eb3b70bc0500979802019500ce1533739faa49a81aa319fc1f6f` |
| 14 | `./R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| 15 | `./R6-CANDIDATE.log` | `2631b0fe7716febaf6173cfe6a101957ebd95227b7cc9695ec6ef6f135333d2c` |
| 16 | `./REPACK-A.log` | `9d6fbe4bf24c96b6a526788c2b246199e0d750d893ab1ad633a90b3b83470096` |
| 17 | `./REPACK-B.log` | `ed0a081fa3750af291723ce23de7f544d2ea66e32947d3832fee5a9516ea1104` |
| 18 | `./X11.log` | `3087085ef3c65c58987455609adc534e63e01ce666dc2519cd51e9776ca6e6a3` |
| 19 | `./X11.xml` | `cdbb4675d0a9979df10b3d6286907a5d910c040f161195465f1a3baf9451abcb` |
| 20 | `./contract.log` | `448c805b50b53f5f584e31d7b86248598bbaa50692bbae848b106a00320ddf49` |
| 21 | `./delta-a31` | `f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3` |
| 22 | `./delta-r2` | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| 23 | `./delta-r2-r6` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| 24 | `./delta-r6` | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| 25 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 26 | `./export.log` | `ff97406a8cb8d54eac2284c8c0a5992a97b55dc8d0e843bc2b07699d45ac4914` |
| 27 | `./files` | `6c0304994c8e7f4ecafd0567880f7a4f7e1767539ed531b46965f202629da583` |
| 28 | `./inputs.sha256` | `677b706b8d844ed8657f59500dedfcea4aea2c8b19504e8846640185dc305712` |
| 29 | `./layout.log` | `a8c9c70ea561c7ac1f4c16d27c63596b5f29e5def7284710c5cc2e5a986229fe` |
| 30 | `./panel/PACKED_PANEL.log` | `61530aaf61cd631272e7d947f16eb7770b01ed6280a06daa9a0086329463020d` |
| 31 | `./panel/PACKED_PANEL.xml` | `48e9f741ebc86de28d248e3becdeead6b7d19000ca09444b7e537f4b9f9bb125` |
| 32 | `./payload.sha256` | `143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd` |
| 33 | `./release/xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | `a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa` |
| 34 | `./release/xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | `8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985` |
| 35 | `./reproducible.log` | `6df1378280131728811865d6f9507174c856360bf648bea3722bee41e75ba3e5` |
| 36 | `./source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| 37 | `./sources.sha256` | `a09fd3d057954ff574a2bd9cc07b7d554dec4d6018bb78d0bfd1fa36bd644625` |
| 38 | `./steps.log` | `7157023d0a45be99e20d15bc068619a6e009237a6529d11978380596683435d4` |
| 39 | `./subscription-files` | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| 40 | `./switch.log` | `c7b28b1d248858a73bbb6459f79dfe5b9e9a1bfc1e9122382729766b3e34d451` |

## changed_files (2 пути от родителя)

```
src/xgw/apply/applier.py
tests/test_applier.py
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
