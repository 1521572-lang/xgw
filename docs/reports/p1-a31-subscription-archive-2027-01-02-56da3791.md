# ThinkCentre · P1 · Проверка Linux-архива A31 и подписок R6 в VM (итог: PASS)

**Итог: PASS.** Кандидат `56da3791…` проверен из **двух независимо собранных**
Linux-архивов: обе сборки побайтно совпали — `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`
**2 239 325 байт**, SHA-256 `1bfa110c…`; `cmp` архивов и sidecar, `sha256sum -c` в A и B.
Состав: **766 членов = 710 исходных файлов + 15 файлов zapret2 (Linux v0.2.0) + 41 каталог**;
**10 ресурсов панели** и **10 юнитов**; R2→R6 **8** замен, R2→кандидат **72**, R6→кандидат
**70** (после исключения README — 71 и 69 среди 636 устанавливаемых файлов); временный
переход R2→кандидат→R2 восстановил байты и режимы (636/636, 10/10). Из установленного
префикса: **OFFSCREEN 50/50**, **X11 50/50** (ключи, исходы и свойства совпадают; XML
различаются только временем/длительностями), **ACCESS 58/58** (55+3), **QT 63/63**
(12+9+42), **QT_HINT=PASS** (`filters=3 toggle=1`), **PANEL 18/18** (`PACKED_PANEL=PASS
CASES=18`). **EXPORT=PASS**: пара передана из VM и сверена в закрытом `release-copy`
(0400/0700), `SHA256SUMS` — 34 строки, SHA-256 `55173f2f…`; **SHUTDOWN=PASS**, образ
`56c6af44…` до и после не изменён.

**Первый отказ и поправка.** В первом запуске все фазы прошли, кроме **PANEL RC=1**:
`ModuleNotFoundError: No module named 'pytest'` — команда карточки запускала helper через
`системный python3`, а pytest 8.4.2 установлен только в `тестовый интерпретатор `dns-env``; helper
запускает драйвер через `sys.executable`. Это ошибка подготовки/окружения, не продукта.
Повтор с `$test_py` (локальная поправка команды, без изменений кода/тестов) дал
`PANEL RC=0`, `PACKED_PANEL=PASS CASES=18`; все **13 шагов** второго запуска — `RC=0`,
`CONTRACT=PASS`, `EXPORT=PASS`. `CI=NOT_RUN` (по ТЗ отдельный запуск не требуется).

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-subscription-archive-2027-01-02-56da3791` |
| task_sha / task_sha256 | `2da73ab6379dafe2ec94a2f0fe53ee47595e84ef` / `96d8dccf1ea6bea9454048b74acbbbaf3c6e5a7c2935b9a6d2112d5b9d8b224a` |
| candidate_sha / parent / merge / orig | `56da3791…` / `657fc1d5…` / `07a47c3b…` / `6cd6d8fa…` |
| subscription / source_r2 / target / base | `58b32813…` / `cf36f302…` / `30bff0ad…` / `8bc9b21a…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-subscription-card-check-20270102` / `43d66331…` |
| docs_head | `7bf66f458faf3a2b88159fdcf81851d204ead4b8` |
| previous_report / task | `7263df5a…` (MD `295b8d47…`, JSON `5b158c0f…`) / `75758ee3…` (SHA `3c7c913a…`, бандл `43d66331…`) |
| sub_report / sub_task | `86f77594…` (MD `b8ad87b0…`, JSON `b16a8367…`) / `ee01469d…` |
| Время | запуск 1: `06:24:20Z`, гость `06:25:38–06:42:21Z` (1129 с); запуск 2: VM `06:43:12–07:02:20Z`, гость `06:44:45–07:02:08Z` (1148 с = 19 мин 08 с); `finished_at_utc=2027-01-02T07:10:47Z` |

## Коммиты и привязки (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| parent | `657fc1d52e8decbe7e95b926881d4511ddb39444` |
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
| previous_report | `7263df5afc341cfee3274bcbef020e803e4cd382` |
| previous_task | `75758ee3548961fe22bdd7368a5e9325ffd96845` |
| sub_report | `86f77594067267fe4b05e19a71a322f342dd5904` |
| sub_task | `ee01469d65526eb323c9ddf1cf658098be683af1` |

## A: привязка, источники, входы, окружение

- **PIN=PASS:** задача `2da73ab6…` с родителем `7263df5a…`, `task^^`=`7bf66f45…`,
  `task^^^`=`75758ee3…`; бандл `43d66331…` (без нового бандла), родители/merge/orig,
  R2 `cf36f302…`, база `8bc9b21a…`, цель `30bff0ad…`; оба предыдущих отчёта и их JSON;
  ссылки `refs/heads/codex/a31-subscription-card-check-20270102`, R6-ветка, main,
  integration и docs совпали.
- **SOURCES=PASS (53 строки, SHA-256 `a70f97c0…`):** 45 файлов кандидата, отчёты и ТЗ
  предыдущей приёмки (`7263df5a…`, `75758ee3…`), отчёты/ТЗ/бандлы R6-приёмки
  (`86f77594…`, `ee01469d…`).
- **INPUTS=PASS (11 входов, SHA-256 `f8451792…`):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 52736000 | `e063523b712081a332fbdad53ac5ffaf3f2fa7b6860536292e195675ca71d583` |
| `subscription.tar` | 52131840 | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `files` | 36 | `c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38` |
| `subscription-files` | 5508 | `58c0632e423846868c562c7c39ad743a561006c8a5a965bdd687afcb7319c7df` |
| `delta-r2` | 1724 | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| `delta-r6` | 1679 | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| `delta-r2-r6` | 180 | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `baseline.tar.gz` | 2210773 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `r2.tar.gz` | 2231692 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `r6.tar.gz` | 2233108 | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| `r6.sha256` | 104 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
- **ENVIRONMENT=PASS:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2,
  coverage 7.10.7, PyQt6 6.6.1/Qt 6.4.2; Xvfb и dbus-run-session доступны (X11 прошёл);
  сеть — только `lo`, `-nic none` с подготовки; входной носитель `ro`, результирующий —
  отдельный `rw`; манифест `cac36309…`; образ Qt `56c6af44…`.

## B/C: две сборки и состав

- **REPACK=PASS:** сборки A и B из `baseline.tar.gz` (Linux v0.2.0, 2 210 773 Б, SHA
  `ae5c6b30…`); обе — **2 239 325 Б**, SHA `1bfa110c…`; `cmp` архивов и sidecar — OK;
  `sha256sum -c` в обеих; runtime внутри каждого проверен в LAYOUT.
- **PAYLOAD=PASS:** 710 исходных (core 209 + proton-files 431 + upstream 70), 15 native,
  41 каталог, 766 членов; `PAYLOAD=PASS FILES=725 SOURCE=710 NATIVE=15 DIRS=41` дважды;
  `payload.sha256` (710 строк) — `e844c049…`; `source-check` 710/710; native-хэши совпали
  с baseline; 10 ресурсов панели и 10 юнитов совпали с исходниками.
- **DELTA=PASS:** три сравнения архивов (порядок, типы, метаданные, точные списки):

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

- `LAYOUT=PASS R2_TO_R6=8 R2_TO_CANDIDATE=71 R6_TO_CANDIDATE=69`; README.md — единственный
  путь последних двух списков вне 636 устанавливаемых файлов; 10 юнитов совпадают.

## D: временная установка и проверки из архива

- **SWITCH=PASS:** `START BASELINE`, `UPDATE CANDIDATE`, `RETURN BASELINE` — в каждой
  фазе 636/636 файлов, 10/10 юнитов, 71 изменение; `missing/extra/drift=0`;
  возврат к исходным байтам и режимам (`before == after`).
- **PREFIX=PASS:** `MANIFEST=MATCH FILES=636`; фикстуры совпали `cmp`; симлинки
  `checks/xgw` и `checks/vpn_ui` ведут в установленный префикс; `panel.py` SHA
  `f56f44b978e49061dff63627fc9f03e9e3a751bffbceba79995e184ddf5733ba`.
- **OFFSCREEN/X11:** по **50** случаев, 0 skip/fail; 231,10 с и 271,04 с.
  OFFSCREEN и X11 имеют одинаковые ключи, исходы и свойства (50/50); XML побайтово
  различаются только `time`/`timestamp` и длительностями тестов (первое различие —
  символ 150, атрибуты testsuite); `results[OFFSCREEN] == results[X11]` выполнено.
- **ACCESS:** **58/58** (55 `test_subscription_access` + 3 `test_panel`), 14,36 с.
- **QT:** **63/63** (`test_vpn_ui_window` 12, `test_gui_qt` 9, `test_vpn_ui_dashboard` 42),
  137,81 с; импорты из установленного префикса; X11 через Xvfb+dbus-run-session.
- **QT_HINT:** `QT_HINT=PASS filters=3 toggle=1` — 4 кнопки (3 фильтра + переключатель).
- **PANEL:** **PACKED_PANEL=PASS CASES=18** (`test_panel` 12 + `test_netcheck` 6), 27,26 с;
  `PACKED_PANEL_BYTES=MATCH FILES=2`; `PACKED_PANEL.xml` сверен по ключам.

### Шесть записей visibility (оба режима)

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

В каждом варианте: `managed=2`, `list_sources=2`, `popup_sources=2`, `hidden=1`,
`all_groups=2`, `responding_groups=2` (обе группы в «Отвечают» даже без свежего ответа
второго источника), `search_groups=1`, `closed_labels=2`, `selected_second=true`;
`catalog=[125,1]` при mobile=0 и `[15,1]` при mobile=110; `replies=[15,1]` для `live` и
`[15,0]` для `stale`/`waiting`.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | ТЗ 2da73ab6, бандл 43d66331, родители/merge/orig/R2/база/цель, два предыдущих отчёта, 53 источника, 11 входов и окружение сверены; PIN=PASS, SOURCES=PASS, INPUTS=PASS, ENVIRONMENT=PASS; ancestry 7 строк, SHA 5bd3b0b7… |
| **REPACK** | **PASS** | Две независимые сборки A и B из baseline: обе 2 239 325 Б, SHA-256 1bfa110c…; cmp архивов и sidecar — совпадение; sha256sum -c в A и B; REPRODUCIBLE=PASS; runtime внутри каждого проверен в LAYOUT (MANIFEST=636, UNITS=10, WEB=10, NATIVE=VALID, PAYLOAD ×2) |
| **PAYLOAD** | **PASS** | 710 исходных файлов (core 209 + proton-files 431 + upstream 70), 15 файлов zapret2 из Linux v0.2.0 (хэши совпали с baseline), 41 каталог, 766 членов в каждом архиве; 10 ресурсов панели (PANEL_UI_FILES) и 10 юнитов (UNIT_FILES); payload.sha256 e844c049…, source-check 710/710 |
| **DELTA** | **PASS** | R2→R6: 8 замен (ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8); R2→кандидат: 72 (…CHANGED=72); R6→кандидат: 70 (…CHANGED=70); после исключения README.md — 71 и 69 замен среди 636; 10 юнитов совпадают; списки delta-r2-r6/delta-r2/delta-r6 SHA f1fcd3e3/3105fcdb/c6238d2a |
| **SWITCH** | **PASS** | R2→кандидат→R2 в отдельном дереве: 636/636 файлов, 10/10 юнитов в каждой фазе, 71 изменение, возврат к исходным байтам и режимам (before==after); функции readiness: missing/extra/drift=0; BEGIN BASELINE, UPDATE CANDIDATE, RETURN BASELINE; SWITCH=PASS |
| **SUBSCRIPTIONS** | **PASS** | OFFSCREEN и X11: по 50/50, все ключи, исходы и свойства JUnit совпадают; XML побайтово различаются только временем/длительностями; 6 записей visibility в каждом режиме: main/backup видимы, hidden=1 исключён, catalog [125,1]/[15,1], replies [15,1]/[15,0], responding_groups=2, selected_second=true; «Отвечают» с обеими группами; «Все» 125 или 15; выбор второй подписки и сохранение при обновлении |
| **ACCESS** | **PASS** | 58/58: test_subscription_access 55 и test_panel 3; мобильные узлы отделены, ручной выбор и маршруты без согласия исключены, устаревшие ответы не живые; PANEL=PREFIX, IMPORTS=PREFIX; PREFIX 636/636; панель из установленного префикса, panel.py f56f44b9…; 0 skip/fail |
| **QT** | **PASS** | 63/63: test_vpn_ui_window 12, test_gui_qt 9, test_vpn_ui_dashboard 42; темы/предупреждения/смена состояния, 3 фильтра и кнопка; QT_HINT=PASS filters=3 toggle=1 (4 кнопки); X11 через Xvfb+dbus-run-session; 0 skip/fail; импорты из установленного префикса |
| **PANEL** | **PASS** | PACKED_PANEL=PASS CASES=18 (test_panel 12 + test_netcheck 6, 27,26 с) из проверенного архива, целостность снимка, события, pin и бюджет; PACKED_PANEL_BYTES=MATCH FILES=2; PACKED_PANEL.xml сверен по ключам. Первый запуск через системный python3 дал RC=1 (нет pytest в системном Python); повтор с $test_py — PASS; см. первый отказ |
| **EXPORT** | **PASS** | EXPORT=PASS; первая проверенная пара A передана из VM: xgw-0.2.0-linux-x86_64-zapret2.tar.gz 2 239 325 Б SHA 1bfa110c…; sidecar 104 Б SHA 55a80f62…, строка «1bfa110c…  xgw-0.2.0-linux-x86_64-zapret2.tar.gz»; release-copy: cmp OK, sha256sum -c OK, режим 0400/0700; SHA256SUMS 34 строки, SHA 55173f2f…, проверен в VM и на хосте |
| **SHUTDOWN** | **PASS** | Гость выключен штатно (reboot: Power down), QEMU_RC=0; образ-основа 56c6af44… до и после не изменён, qemu-img check exit 0; диск результатов проверен и открыт только для чтения; SHA256SUMS и пара сверены после переноса; disk_io_errors=0/0 |

## GitHub Actions

`CI=NOT_RUN` — по ТЗ этот проход только в автономной VM; выпуск, слияние и установка
исключены. Прежняя приёмка исходников: Actions `53238490080` (Ruff 0.17.5, success);
дублирующий запуск `53255695682` отменён. `gateway_touched=false`,
`prep_network_used=false`, `test_network=none`, `host_repack=false`.

## Выгрузка, проверка на хосте и SHUTDOWN

- **EXPORT=PASS:** из VM получена первая проверенная пара A:
  - архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` — **2 239 325 байт**, SHA-256
    `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710`;
  - sidecar `xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` — **104 байта**, SHA-256
    `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb`, точная строка:
    `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710  xgw-0.2.0-linux-x86_64-zapret2.tar.gz`.
  - `release-copy` — закрытый локальный каталог (0700, файлы 0400); `cmp` архива и
    sidecar — OK, `sha256sum -c` — OK, байты совпали с VM. На GitHub пара не публикуется.
- **SHA256SUMS:** 34 строки (все 34 выхода), SHA-256 `55173f2f…`; проверен в VM и на
  хосте; содержимое — в таблице ниже.
- **SHUTDOWN=PASS:** `QEMU_RC=0`, `ELAPSED_S=1148`, `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`; `ARC_INNER_RC=0`,
  `ARC_END_UTC=07:02:08Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Первый запуск:** 1129 с; 12 фаз RC=0; PANEL RC=1; контракт остановлен на PANEL
  (`contract.log`: ACCESS PASS 58, QT PASS 63); EXPORT=SKIPPED; гость выключен штатно,
  образ не изменён. Второй запуск — 1148 с, все 13 шагов RC=0, CONTRACT/EXPORT PASS.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными,
временными HOME/TMPDIR/XDG_RUNTIME_DIR/XGW_ROOT и Xvfb внутри гостя. Реальные службы,
Xray, sing-box, SSTP, pppd, VPN, шлюз, устройства, конфигурация, БД и журналы не
затрагивались; на хосте не было сборки, распаковки и запуска проверок. Временный возврат
R2→кандидат→R2 в VM не заменяет проверку копии рабочего шлюза; установка требует
отдельного решения владельца, приёмки архива, строгой проверки и свежей сверенной копии.
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `LIVE_SYSTEMD=NOT_RUN`,
`LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (53), `INPUTS=PASS` (11), `ENVIRONMENT=PASS`,
`REPACK=PASS` (A=B, 2 239 325 Б, `1bfa110c…`), `PAYLOAD=PASS` (710+15+41=766; 10+10),
`DELTA=PASS` (8/72/70; 636; README вне), `SWITCH=PASS` (636/636, 10/10, возврат),
`OFFSCREEN=PASS` 50/50, `X11=PASS` 50/50, `ACCESS=PASS` 58/58, `QT=PASS` 63/63,
`QT_HINT=PASS`, `PANEL=PASS` 18/18 (после поправки интерпретатора; первый отказ —
ошибка подготовки), `CONTRACT=PASS`, `EXPORT=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**;
`CI=NOT_RUN`.

## Выходы и SHA256SUMS (34 строки, SHA-256 `55173f2f…`)

| Файл результата | SHA-256 |
| --- | --- |
| `./ACCESS.log` | `3132fcf87af062f22e334062279ec9371d82595db86c86147abb0badf131abbf` |
| `./ACCESS.xml` | `60a838bd60c61f60f20ad40f6084a8a984a10c489d7eaac5c27e06a140f4b2ba` |
| `./OFFSCREEN.log` | `8f4b6ddc1048039c2f10f64f81258d1a72115d89d22fa19345d80380f0e27f67` |
| `./OFFSCREEN.xml` | `8336ebf4c972d16b13e9fd69fcf4b5ca81f93d685cc2d989fbe9a6fef2e35d42` |
| `./PANEL.log` | `d956c2e22b8fcc14aa1f38070cc713726914be2a6d7cd58d993556d043b02406` |
| `./PREFIX.log` | `c589abd12b2713581b1402214e34a8c31ff16043ed0aa9841f57fd4bc4c4a58b` |
| `./QT.log` | `2ec6ce1abd20dfb302d8831f8585f47120807d3776269d7f4faec3bde1438d57` |
| `./QT.xml` | `03efa640197a72e28fec0e3a2e7fe538c6f935b2b521bb472ac88bffb85b54f0` |
| `./QT_HINT.log` | `e8ec902df2ffe03936b1a6d4f276e7a090d03b612658d6c1eb9fddfd55e76e75` |
| `./R2-CANDIDATE.log` | `9cd2b811b0b5eb3b70bc0500979802019500ce1533739faa49a81aa319fc1f6f` |
| `./R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| `./R6-CANDIDATE.log` | `2631b0fe7716febaf6173cfe6a101957ebd95227b7cc9695ec6ef6f135333d2c` |
| `./REPACK-A.log` | `35bac46aaaa31905bc5533dd23601fc839243d8ef19cf4129d6ce28a53a6b7f8` |
| `./REPACK-B.log` | `2cdf4990b9b51bea2ebb2cd35a92b4692f8d3f387b301383c8a8655271c72a36` |
| `./X11.log` | `1b33808d1f1470568c309c774db3089ca66db2f5e1058007af6d3d67e7c18050` |
| `./X11.xml` | `2d6720299e44b1b032bf8823c56ad5172f322309e09d55d0192a36ee43d785d7` |
| `./contract.log` | `99e6ca82b102f81c2757a230e17711d6ad5065d70841d802c11f5810181b8eab` |
| `./delta-r2` | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| `./delta-r2-r6` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `./delta-r6` | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `./export.log` | `5f9c62de41831c0a88c56475300c7997657ce78d22e3565ead416307cb4e48b4` |
| `./inputs.sha256` | `f845179223f236103fd962870ed4219f4b64bdbc0dd0e8f0737f202f6d8c1b96` |
| `./layout.log` | `2fb711648d221a2e7d937cba4bdfc5518f73888d052f95f98e1295ff5972b400` |
| `./panel/PACKED_PANEL.log` | `28dd508a0a916972e13320316045dbf1a294d0a5cbaf24b886a4d47edb84ab2c` |
| `./panel/PACKED_PANEL.xml` | `0e67f4acd9692be2850b2bad2a19c932f26825561c4c00b7d50d6b7990909513` |
| `./payload.sha256` | `e844c049a85567da157226d5f359519832da7d47e38b05349c913577b5ad6b08` |
| `./release/xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710` |
| `./release/xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb` |
| `./reproducible.log` | `fe139db1e0c7aee73aa044a9a532a90cae4ce0ad33f65328b7bbac971322b014` |
| `./source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| `./sources.sha256` | `a70f97c01d62e64e212c71042502f6bd55c99c99b105bbfbe2e7324bac5f19ab` |
| `./steps.log` | `73fab8f99e762cb2f38caefe2d5686f11ae5b31e2f75b890b6ada96890d1f2ea` |
| `./switch.log` | `c7b28b1d248858a73bbb6459f79dfe5b9e9a1bfc1e9122382729766b3e34d451` |
| `SHA256SUMS` | `55173f2fde34506d559ba75a3ed8653c14ee01d6740ad22cfa689503ef70e240` |

## Порядок строк SHA256SUMS (34 выхода, префикс `./`)

| # | Строка SHA256SUMS | SHA-256 |
| --- | --- | --- |
| 1 | `./ACCESS.log` | `3132fcf87af062f22e334062279ec9371d82595db86c86147abb0badf131abbf` |
| 2 | `./ACCESS.xml` | `60a838bd60c61f60f20ad40f6084a8a984a10c489d7eaac5c27e06a140f4b2ba` |
| 3 | `./OFFSCREEN.log` | `8f4b6ddc1048039c2f10f64f81258d1a72115d89d22fa19345d80380f0e27f67` |
| 4 | `./OFFSCREEN.xml` | `8336ebf4c972d16b13e9fd69fcf4b5ca81f93d685cc2d989fbe9a6fef2e35d42` |
| 5 | `./PANEL.log` | `d956c2e22b8fcc14aa1f38070cc713726914be2a6d7cd58d993556d043b02406` |
| 6 | `./PREFIX.log` | `c589abd12b2713581b1402214e34a8c31ff16043ed0aa9841f57fd4bc4c4a58b` |
| 7 | `./QT.log` | `2ec6ce1abd20dfb302d8831f8585f47120807d3776269d7f4faec3bde1438d57` |
| 8 | `./QT.xml` | `03efa640197a72e28fec0e3a2e7fe538c6f935b2b521bb472ac88bffb85b54f0` |
| 9 | `./QT_HINT.log` | `e8ec902df2ffe03936b1a6d4f276e7a090d03b612658d6c1eb9fddfd55e76e75` |
| 10 | `./R2-CANDIDATE.log` | `9cd2b811b0b5eb3b70bc0500979802019500ce1533739faa49a81aa319fc1f6f` |
| 11 | `./R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| 12 | `./R6-CANDIDATE.log` | `2631b0fe7716febaf6173cfe6a101957ebd95227b7cc9695ec6ef6f135333d2c` |
| 13 | `./REPACK-A.log` | `35bac46aaaa31905bc5533dd23601fc839243d8ef19cf4129d6ce28a53a6b7f8` |
| 14 | `./REPACK-B.log` | `2cdf4990b9b51bea2ebb2cd35a92b4692f8d3f387b301383c8a8655271c72a36` |
| 15 | `./X11.log` | `1b33808d1f1470568c309c774db3089ca66db2f5e1058007af6d3d67e7c18050` |
| 16 | `./X11.xml` | `2d6720299e44b1b032bf8823c56ad5172f322309e09d55d0192a36ee43d785d7` |
| 17 | `./contract.log` | `99e6ca82b102f81c2757a230e17711d6ad5065d70841d802c11f5810181b8eab` |
| 18 | `./delta-r2` | `3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552` |
| 19 | `./delta-r2-r6` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| 20 | `./delta-r6` | `c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f` |
| 21 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 22 | `./export.log` | `5f9c62de41831c0a88c56475300c7997657ce78d22e3565ead416307cb4e48b4` |
| 23 | `./inputs.sha256` | `f845179223f236103fd962870ed4219f4b64bdbc0dd0e8f0737f202f6d8c1b96` |
| 24 | `./layout.log` | `2fb711648d221a2e7d937cba4bdfc5518f73888d052f95f98e1295ff5972b400` |
| 25 | `./panel/PACKED_PANEL.log` | `28dd508a0a916972e13320316045dbf1a294d0a5cbaf24b886a4d47edb84ab2c` |
| 26 | `./panel/PACKED_PANEL.xml` | `0e67f4acd9692be2850b2bad2a19c932f26825561c4c00b7d50d6b7990909513` |
| 27 | `./payload.sha256` | `e844c049a85567da157226d5f359519832da7d47e38b05349c913577b5ad6b08` |
| 28 | `./release/xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710` |
| 29 | `./release/xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb` |
| 30 | `./reproducible.log` | `fe139db1e0c7aee73aa044a9a532a90cae4ce0ad33f65328b7bbac971322b014` |
| 31 | `./source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| 32 | `./sources.sha256` | `a70f97c01d62e64e212c71042502f6bd55c99c99b105bbfbe2e7324bac5f19ab` |
| 33 | `./steps.log` | `73fab8f99e762cb2f38caefe2d5686f11ae5b31e2f75b890b6ada96890d1f2ea` |
| 34 | `./switch.log` | `c7b28b1d248858a73bbb6459f79dfe5b9e9a1bfc1e9122382729766b3e34d451` |

## changed_files (1 путь от родителя)

```
tests/test_subscription_pipeline.py
```

## subscription_files (190 путей от R6-ветки)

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
