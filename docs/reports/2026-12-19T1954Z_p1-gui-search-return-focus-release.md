# ThinkCentre · P1 · Linux-архив с возвратом фокуса к полю поиска Qt

Собраны два нативных Linux-архива из закреплённого кандидата `b5cbbdeb` под разными
`umask`: обе сборки побайтно совпали — **2 210 773 байта**, SHA-256
`ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`
(`BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`). Сравнение состава с предыдущим принятым
архивом `a8046707` (`c85d1aa9…`) показало ровно один изменённый член —
`xgw/vpn_ui/xgw/sidebar.py`: SHA-256 `af5a7835…` → `6f196824…`, размер 43 229 → 43 742
байта; метаданные (тип, права `0644`, `uid/gid 0`, `mtime 0`, ссылка пустая) совпали,
остальные 765 членов не изменились, дополнительных изменённых членов и различий версий
инструментов сборки нет (`ARCHIVE_DELTA=PASS`, `RELEASE_GUI_MODULES=PASS`). Код `sidebar.py`
в архиве побайтно равен кандидату и закреплённому SHA-256; поставляемые файлы относительно
принятого кода Qt `2530402b` не менялись.

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
58/58** (3,06 с), **`REGRESSION` 16/16** (2,48 с), **`BUILD_CONTRACT` 33/33** (167,43 с /
2:47) и **`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во всех 38 группах; всего
**125 проверок** (offscreen — **63**, X11 — **62**), счётчики каждого JUnit совпали с
ожидаемыми. Новые группы: **`PACKED_SEARCH_RETURN_FOCUS` 5/5** и
**`PACKED_SEARCH_RETURN_FOCUS_X11` 5/5**, **`PACKED_SEARCH_UNFILTERED` 2/2** и
**`PACKED_SEARCH_UNFILTERED_X11` 2/2**, **`PACKED_SEARCH_EMPTY_REFRESH` 4/4** и
**`PACKED_SEARCH_EMPTY_REFRESH_X11` 4/4**. Код 77 не возникал. `PIN`, `IMAGE`, `PACKAGES`,
`TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_GUI_MODULES`,
`ARCHIVE_DELTA`, `BUILD_CONTRACT`, все группы Qt, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-return-focus-release-2026-12-19-b5cbbdeb` |
| SHA ТЗ (коммит публикации карточки) | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| Предыдущий отчёт очереди (19:18 UTC) | `0a81f11b09582d566077bb5b045b89553f352be0` — `2026-12-19T1918Z_p2-gui-search-return-focus.md`, входит в ТЗ |
| Принятый код Qt | `2530402b9a1e35bfc3a978472a55ed730f4c058e` |
| Предыдущий Linux-архив (ревизия / SHA-256) | `a8046707e2c342f6b88f372a8ddee0c4e2516e44` / `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` |
| Кандидат | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-search-return-focus-release-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`); поставляемые файлы равны `2530402b`; сверен на хосте и в госте |
| SHA-256 `vpn_ui/xgw/sidebar.py` (кандидат и архив) | `6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10` |
| SHA-256 `vpn_ui/xgw/window.py` (кандидат и архив) | `30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6` (без изменений) |
| SHA-256 обеих сборок Linux-архива | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`; размер каждой — **2 210 773 байта**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| SHA-256 кеша Qt / инвентаря Qt / записи кеша | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены в PIN и повторно после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`docs/helpers/noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2, Xvfb `2:21.1.12-1ubuntu1.9`, dbus 1.14.10; `boot_id` `43ac5f43-a93b-494d-b07d-17a6bafe02f3` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | RC=0, `PIN=PASS`, ≈1 мин 06 с (от записи бандла до `TRIAL.json`; с fetch — около 1 мин 10 с); карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла; `git diff --exit-code 2530402b → b5cbbdeb` по поставляемым файлам — отличий нет; `git diff a8046707 → b5cbbdeb` по поставляемым файлам — только `vpn_ui/xgw/sidebar.py`; SHA-256 `candidate.tar`, `sidebar.py`, `sources.sha256` и кеша Qt сверены; `noble_qt_image overlay` создал одноразовый `trial.qcow2` от принятого образа через кеш Qt (`TRIAL.json`) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; гость без сети (`-nic none`, только `lo`), входы (`candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, Linux-архив, `archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,noatime`); `qemu-img check` — 0 ошибок: `5711/327680 = 1,74 % allocated`, `18,77 % fragmented`, 0 сжатых кластеров; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: `PACKAGES=PASS` (KERNEL_CVE/USN, PYTHON_MINIMAL, PYTHON_STDLIB, SQLITE — `MEETS`, `RUNTIME=PASS`) |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` сверены; `sidebar.py` из архива побайтно равен кандидату (`RELEASE_GUI_MODULES=PASS`); размер сборки ~50 с |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `ae5c6b30…`, размер каждой 2 210 773 байта |
| `RELEASE_GUI_MODULES` | **PASS** | `xgw/vpn_ui/xgw/sidebar.py` — SHA-256 `6f196824…`, `xgw/vpn_ui/xgw/window.py` — `30750748…`; оба совпали с кандидатом; поставляемые файлы относительно принятого кода Qt `2530402b` не изменились |
| `ARCHIVE_DELTA` | **PASS** | сравнение с предыдущим принятым архивом `c85d1aa9…`: все 766 членов присутствуют; изменён ровно один — `xgw/vpn_ui/xgw/sidebar.py`; его метаданные (тип, права, владелец, группа, `mtime`, ссылка) совпали с прежними; дополнительных изменённых членов и различий версий инструментов сборки нет |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **58 passed in 3.06s**, RC=0 (4 + 4 + 50 параметризованных проверок) |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 2.48s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 167.43s** (2:47), RC=0; 0 failed/skipped/errors |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui` с флагами `--server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search --location-scroll --search-shortcut --search-escape --search-results-focus --search-return-focus`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=ae5c6b30…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`; все 38 групп и `IMPORTS=INSTALLED_PREFIX` — в таблицах ниже; 125 проверок, из них offscreen 63 и X11 62; код 77 не возникал; длительность ≈468 с (7:48) от `ARCHIVE=PASS` до `PACKED_GUI=PASS` |
| `ENVIRONMENT` | **PASS** | `noble_vm_baseline.sh`: `PACKAGES=PASS`; инвентарь окружения до тестов и после тестов побайтно равен входному `unit-qt-environment.txt` (`cac36309…`, 38 805 байт); SHA-256 входов в госте до и после тестов — OK; пакеты и venv не обновлялись |
| `CLEANUP` | **PASS** | перед выключением: установленных файлов XGW нет (`XGW_OPT_PRESENT=0`, `XGW_BIN_PRESENT=0`), юнитов XGW `0`; оставшихся процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `release_archive_gui`, `pytest`, `test_vpn_ui*`, `test_release_archive_gui*` — по `0`; временных каталогов прогона `0`, рабочий каталог гостя удалён (`WORKDIR_REMOVED=1`) |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (`1,74 %` allocated, `18,77 %` fragmented, 0 сжатых кластеров, end offset 375 390 208); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` 19:49:58Z до `reboot: Power down` ≈9,0 с; QEMU завершился через ≈9 с после запроса (в пределах 480 с); полный запуск QEMU от 19:37:27Z до 19:50:07Z — 12 мин 40 с (включая загрузку гостя и все проверки); кеш Qt, принятый образ, предыдущий архив и входы после выключения сверены — OK |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 773 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 773 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILES=xgw/vpn_ui/xgw/sidebar.py`:
относительно предыдущего архива `c85d1aa9…` изменился только `xgw/vpn_ui/xgw/sidebar.py`
(SHA-256 `af5a7835…` → `6f196824…`, размер 43 229 → 43 742 байта, +513 байт);
`xgw/vpn_ui/xgw/window.py` (`30750748…`) и остальные 765 членов с их метаданными
идентичны. Дополнительных изменённых членов архива нет; версии инструментов сборки
(Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66,
zlib 1.3) не изменились. Обе копии новых архивов (`a`, `b`), их `.sha256`, журналы
сборки, `sidebar.py` и `window.py` сохранены локально для следующей системной приёмки
от фактической рабочей базы `1914cda3`; первая копия и её `.sha256` переданы гостю на
диске только для чтения.

## Qt из временной установки

Все 38 групп — `PASS`, суммарно **125 проверок**: offscreen **63**, X11 **62**; счётчики
каждого JUnit совпали с ожидаемыми, `IMPORTS=INSTALLED_PREFIX` подтверждён в каждой
группе. Для X11 использовались `xvfb-run` + `dbus-run-session`; код 77 не возникал.

| Группа | Платформа | Случаи | JUnit | Результат |
| --- | --- | --- | --- | --- |
| `PACKED_DEGRADED` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_MOUSE_HANDOFF` | `xcb` (Xvfb + dbus) | 3 | 3 | **3/3 PASS** |
| `PACKED_SERVER_FOCUS` | `offscreen` | 5 | 5 | **5/5 PASS** |
| `PACKED_SERVER_FOCUS_X11` | `xcb` (Xvfb + dbus) | 5 | 5 | **5/5 PASS** |
| `PACKED_ASSET_HANDOVER` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_ASSET_HANDOVER_X11` | `xcb` (Xvfb + dbus) | 4 | 4 | **4/4 PASS** |
| `PACKED_COMPACT_FOCUS` | `offscreen` | 6 | 6 | **6/6 PASS** |
| `PACKED_COMPACT_FOCUS_X11` | `xcb` (Xvfb + dbus) | 6 | 6 | **6/6 PASS** |
| `PACKED_RECENT_MAP` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_RECENT_MAP_X11` | `xcb` (Xvfb + dbus) | 4 | 4 | **4/4 PASS** |
| `PACKED_SOURCE_REFRESH` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_SOURCE_REFRESH_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_SOURCE_STRUCTURE` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_SOURCE_STRUCTURE_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_HEADING` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_HEADING_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_EXPANSION` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_EXPANSION_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_DEFAULTS` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_LOCATION_SCROLL` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_LOCATION_SCROLL_X11` | `xcb` (Xvfb + dbus) | 3 | 3 | **3/3 PASS** |
| `PACKED_LOCATION_SCROLL_FALLBACK` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_LOCATION_SCROLL_FALLBACK_X11` | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| `PACKED_SEARCH_SHORTCUT` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_SHORTCUT_X11` | `xcb` (Xvfb + dbus) | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_ESCAPE` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_ESCAPE_X11` | `xcb` (Xvfb + dbus) | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_RESULTS_FOCUS` | `offscreen` | 6 | 6 | **6/6 PASS** |
| `PACKED_SEARCH_RESULTS_FOCUS_X11` | `xcb` (Xvfb + dbus) | 6 | 6 | **6/6 PASS** |
| **`PACKED_SEARCH_RETURN_FOCUS`** | `offscreen` | 5 | 5 | **5/5 PASS** |
| **`PACKED_SEARCH_RETURN_FOCUS_X11`** | `xcb` (Xvfb + dbus) | 5 | 5 | **5/5 PASS** |
| **`PACKED_SEARCH_UNFILTERED`** | `offscreen` | 2 | 2 | **2/2 PASS** |
| **`PACKED_SEARCH_UNFILTERED_X11`** | `xcb` (Xvfb + dbus) | 2 | 2 | **2/2 PASS** |
| **`PACKED_SEARCH_EMPTY_REFRESH`** | `offscreen` | 4 | 4 | **4/4 PASS** |
| **`PACKED_SEARCH_EMPTY_REFRESH_X11`** | `xcb` (Xvfb + dbus) | 4 | 4 | **4/4 PASS** |

## Одиннадцать новых сценариев в установленном архиве

Проверки выполнены из установленного префикса архива `ae5c6b30…` в offscreen и X11;
все 22 прогона (11 сценариев × 2 платформы) прошли.

- **Возврат фокуса к запросу (`PACKED_SEARCH_RETURN_FOCUS` 5/5 и `_X11` 5/5):**
  `countries`, `compact`, `collapsed`, `subscriptions`, `recent`. После ↓ к первому
  результату ↑ с верхней строки возвращает фокус в поле поиска; запрос сохраняется,
  выбранная строка/заголовок остаётся прежней, карточка закрыта, активный сервер
  `proxy-nl-a1a1` не меняется. В раскрытой стране переход сервер → заголовок сохраняет
  обычную навигацию (фокус остаётся в дереве), из заголовка ↑ возвращает к поиску; у
  плоских списков (`subscriptions`, `recent`) возврат происходит из первой строки.
  В `compact` панель после Ctrl+F раскрыта (`compact=false`) и остаётся раскрытой;
  Ctrl+↑ в дереве оставляет фокус на текущей строке/заголовке.
- **Пустой запрос (`PACKED_SEARCH_UNFILTERED` 2/2 и `_X11` 2/2):**
  `countries`, `subscriptions`; при пустом запросе ↑ и Ctrl+↑ сохраняют штатную
  навигацию дерева — фокус и выбранный элемент не меняются.
- **Исчезновение результатов при обновлении (`PACKED_SEARCH_EMPTY_REFRESH` 4/4 и
  `_X11` 4/4):** `tree-subscriptions`, `tree-countries`, `outside-subscriptions`,
  `outside-countries`. Если фокус был в дереве и все результаты исчезли, фокус
  переходит в поле поиска, запрос сохраняется, показывается пустое состояние; после
  возвращения списка фокус остаётся в поиске и не перехватывается. Если фокус был на
  внешнем элементе, он остаётся на нём и после исчезновения, и после возврата списка.
  Изменяющих действий на шлюз не отправлялось (`Bridge.sent`/фикстура).
- **Стрелка вниз (прежние группы `PACKED_SEARCH_RESULTS_FOCUS` 6/6 и `_X11` 6/6):**
  подтверждены видимость выбранной строки, сохранение запроса и активного сервера,
  отсутствие открытия карточки и сохранение фокуса в поиске при Ctrl+↓, пустом запросе
  и отсутствии результатов.

Ноль действий на шлюзе подтверждён: фикстура `dashboard` проверяет `posts == []` на
завершении каждого теста; тесты `test_vpn_ui_sidebar.py` используют тестовый `Bridge`
и проверяют `not bridge.sent`; изменяющих запросов не отправлялось.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 не изменялся: измерительный гость запускался на одноразовом оверлее,
построенном от принятого образа через кеш Qt. Гость без сети (`-nic none`, только `lo`);
входы (`candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, Linux-архив,
`archive.sha256`) лежали на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,noatime`); SHA-256 входов сверены в госте до и после тестов.
`unit-qt-environment.txt` до и после тестов побайтно совпал с входным. Логи, JUnit всех
прогонов и все 38 групп packed-GUI сохранены локально. После выключения: `qemu-img check`
— 0 ошибок; кеш Qt, принятый образ, предыдущий Linux-архив и входы сверены повторно;
временные диски, seed, оверлей и pin-каталог удалены; обе совпавшие сборки и `.sha256`
сохранены локально.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов
(`89bf2a67…` для `config.toml`, `b42cd972…` для `panel.json`) и состояние служб `xgw`,
`xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID` 2154 / 1791 / 2940040,
`NRestarts=0`) совпали до и после. Для рабочего шлюза — **`APPLY=SKIPPED`**; рабочее
обновление не выполнялось до системной приёмки.

## Вывод

Архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (`ae5c6b30…`, 2 210 773 байта) воспроизводимо
собран двумя независимыми сборками, содержит единственную дельту относительно принятого
архива — `xgw/vpn_ui/xgw/sidebar.py` (`6f196824…`), и прошёл все проверки временной
установки: `TARGET` 58/58, `REGRESSION` 16/16, `BUILD_CONTRACT` 33/33, 38 групп
packed-GUI (125 проверок, включая 11 новых сценариев возврата фокуса в offscreen и X11).
Окружение и кеш Qt не изменены, рабочий шлюз не затронут. Итог — **`PASS`**.
