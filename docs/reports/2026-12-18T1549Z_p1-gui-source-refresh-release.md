# ThinkCentre · P1 · Linux-архив с сохранением выбора источника в Qt

Собраны два нативных Linux-архива из закреплённого кандидата `8a744c8b` под разными
`umask`: обе сборки побайтно совпали — **2 210 097 байт**, SHA-256
`f1090aaf98c2ef844f30eb9e6cc68808364cf47ee3b2ae9f88c2a722a447f615` (`BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`). Сравнение состава с предыдущим принятым архивом `5ee27d89…`
показало ровно один изменённый член — `xgw/vpn_ui/xgw/sidebar.py` (`ARCHIVE_DELTA=PASS`);
его метаданные и остальные члены не изменились, дополнительных изменённых членов нет.
`sidebar.py` внутри архива побайтно равен кандидату и закреплённому SHA-256 `20b053a6…`
(`RELEASE_SIDEBAR=PASS`); относительно принятого кода Qt `e7504500` поставляемые файлы не
менялись.

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
23/23** (1,75 с), **`REGRESSION` 16/16** (2,29 с), **`BUILD_CONTRACT` 33/33** (1:01) и
**`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во
всех четырнадцати группах; `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3,
`PACKED_SERVER_FOCUS` 5/5, `PACKED_SERVER_FOCUS_X11` 5/5, `PACKED_ASSET_HANDOVER` 4/4,
`PACKED_ASSET_HANDOVER_X11` 4/4, `PACKED_COMPACT_FOCUS` 6/6,
`PACKED_COMPACT_FOCUS_X11` 6/6, `PACKED_RECENT_MAP` 4/4, `PACKED_RECENT_MAP_X11` 4/4,
**`PACKED_SOURCE_REFRESH` 2/2**, **`PACKED_SOURCE_REFRESH_X11` 2/2**,
**`PACKED_SOURCE_STRUCTURE` 2/2**, **`PACKED_SOURCE_STRUCTURE_X11` 2/2**; всего **53
проверки** из временной установки. По отдельным JUnit: **offscreen — 27**, **X11 — 26**,
итого 53; счётчики каждого из 14 JUnit совпали с ожидаемыми. Код 77 не возникал. В новых
группах подтверждены сохранение выбранной строки, подсветки и фильтра при обновлении
имени, квоты и числа серверов, явный выбор через `Enter` и сохранение выбора по ID при
перестановке/удалении; ноль действий на шлюзе подтверждён фикстурой (`posts == []` /
`sent == []`). `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`,
`REPRODUCIBLE`, `RELEASE_SIDEBAR`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, все группы Qt,
`SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-source-refresh-release-2026-12-18-8a744c8b` |
| SHA ТЗ (коммит публикации карточки) | `2e59c5e8c0f3a4ed1942670e09e7af78714e68a0` |
| Предыдущий отчёт очереди (14:41 UTC) | `6da3a19fa8ad7430200a62f0623fbc54e2ad9bfd` — `2026-12-18T1441Z_p2-gui-source-refresh.md`, входит в ТЗ |
| Принятый код Qt | `e7504500e09f357f0959c33e747be9a6f9b5c06f` |
| Предыдущий Linux-архив (ревизия / SHA-256) | `ca212313d45a18235836ce7302040999da24ef22` / `5ee27d89449fe6d561c8f368befb6081c23e12e8fd8b5e9cdd1bcc40b54e6c4e` |
| Кандидат | `8a744c8bc786de83ff5bd8affd712a4a9c93bd8c` |
| Родитель и предок бандла | `0e45be23297645b22e2ad977c4bc12873515db71` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-source-refresh-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `b798cdbe74bbe6bcc33218627cbe2176f2c873721b14f95c33599a587e755f16` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `5b6d3dc230f0924ea2696fdb821c1f8125d2f1d356e99ca43e31a7a44a62558e`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`); поставляемые файлы равны `e7504500`; сверен на хосте и в госте |
| SHA-256 `vpn_ui/xgw/sidebar.py` (кандидат и архив) | `20b053a6be23bd4e4dd34b268ebdf2b911a359b9051abd2cf5ad3e36458d8a8f` |
| SHA-256 обеих сборок Linux-архива | `f1090aaf98c2ef844f30eb9e6cc68808364cf47ee3b2ae9f88c2a722a447f615`; размер каждой — **2 210 097 байт**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 `6.6.1`, Qt `6.4.2`, Xvfb `21.1.12`, dbus `1.14.10`; `boot_id` `6e8af730-a907-4775-a641-4c056d0c61a6` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `git diff --exit-code e7504500 → 8a744c8b` по поставляемым файлам — отличий нет; `git diff ca212313 → 8a744c8b` по поставляемым файлам — только `vpn_ui/xgw/sidebar.py`; SHA-256 `candidate.tar`, `sidebar.py`, `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 1,79 % после подготовки, 3,61 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 2:21.1.12-1ubuntu1.9`, `dbus-x11 1.14.10-4ubuntu4.2`, `xauth 1:1.1.2-1build1`, `dbus 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `libxkbcommon-x11-0 1.6.0-1build1`, `libegl1 1.7.0-1build1`, `libgl1 1.7.0-1build1`, `libxcb-icccm4 0.4.1-1.1build3`, `libxcb-image0 0.4.0-2build1`, `libxcb-keysyms1 0.4.0-1build4`, `libxcb-render-util0 0.3.9-1build4`, `libxcb-shape0 1.15-1ubuntu2`, `libxcb-xkb1 1.15-1ubuntu2`, `libxkbcommon0 1.6.0-1build1`, `libxcb-randr0 1.15-1ubuntu2`, `libxcb-sync1 1.15-1ubuntu2`, `libxcb-xfixes0 1.15-1ubuntu2`, `libxcb-glx0 1.15-1ubuntu2`, `libfontconfig1 2.15.0-1.1ubuntu2`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~2 мин 3 с |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` сверены; `sidebar.py` из архива побайтно равен кандидату |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `f1090aaf…`, размер каждой 2 210 097 байт |
| `RELEASE_SIDEBAR` | **PASS** | `xgw/vpn_ui/xgw/sidebar.py` из архива: SHA-256 `20b053a6be23bd4e4dd34b268ebdf2b911a359b9051abd2cf5ad3e36458d8a8f`, совпал с кандидатом и закреплённым значением |
| `ARCHIVE_DELTA` | **PASS** | сравнение состава с предыдущим принятым архивом `5ee27d89…`: набор членов совпал; изменён ровно один член — `xgw/vpn_ui/xgw/sidebar.py`; его метаданные (тип, права, владелец, группа, `mtime`, ссылка) совпали с прежними; дополнительных изменённых членов нет, различий версий инструментов сборки нет |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **23 passed in 1.75s**, RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 2.29s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 61.65s** (1:01), RC=0; 0 failed/skipped/errors |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=f1090aaf…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`; все четырнадцать групп и `IMPORTS=INSTALLED_PREFIX` — в таблице ниже; код 77 не возникал |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~3 мин 53 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~4,1 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 097 | `f1090aaf98c2ef844f30eb9e6cc68808364cf47ee3b2ae9f88c2a722a447f615` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 097 | `f1090aaf98c2ef844f30eb9e6cc68808364cf47ee3b2ae9f88c2a722a447f615` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILE=xgw/vpn_ui/xgw/sidebar.py`:
относительно предыдущего архива `5ee27d89…` изменился только `xgw/vpn_ui/xgw/sidebar.py`
(SHA-256 `20b053a6…`); остальные члены и их метаданные идентичны. Обе копии новых архивов
(`a-…`, `b-…`), журналы сборки, `.sha256` и `sidebar.py` сохранены локально для следующей
системной приёмки; первая копия и её `.sha256` переданы гостю на диске только для чтения.

## Qt из временной установки

| Группа | Платформа | Случаи | JUnit | Результат |
| --- | --- | --- | --- | --- |
| `PACKED_DEGRADED` | `offscreen` | 4 (known, pending, no-results, invalid-members) | 4 | **4/4 PASS** |
| `PACKED_MOUSE_HANDOFF` | `xcb` (Xvfb + dbus) | 3 (same, other, empty) | 3 | **3/3 PASS** |
| `PACKED_SERVER_FOCUS` | `offscreen` | 5 сценариев фокуса действий | 5 | **5/5 PASS** |
| `PACKED_SERVER_FOCUS_X11` | `xcb` (Xvfb + dbus) | 5 сценариев фокуса действий | 5 | **5/5 PASS** |
| `PACKED_ASSET_HANDOVER` | `offscreen` | 4 (map, icon, illustration, missing-icon) | 4 | **4/4 PASS** |
| `PACKED_ASSET_HANDOVER_X11` | `xcb` (Xvfb + dbus) | 4 (map, icon, illustration, missing-icon) | 4 | **4/4 PASS** |
| `PACKED_COMPACT_FOCUS` | `offscreen` | 6 (expand, search, countries, shortcut, disabled-opener, outside) | 6 | **6/6 PASS** |
| `PACKED_COMPACT_FOCUS_X11` | `xcb` (Xvfb + dbus) | 6 (expand, search, countries, shortcut, disabled-opener, outside) | 6 | **6/6 PASS** |
| `PACKED_RECENT_MAP` | `offscreen` | 4 (history, search, source, new-session) | 4 | **4/4 PASS** |
| `PACKED_RECENT_MAP_X11` | `xcb` (Xvfb + dbus) | 4 (history, search, source, new-session) | 4 | **4/4 PASS** |
| `PACKED_SOURCE_REFRESH` | `offscreen` | 2 (subscriptions, countries) | 2 | **2/2 PASS** |
| `PACKED_SOURCE_REFRESH_X11` | `xcb` (Xvfb + dbus) | 2 (subscriptions, countries) | 2 | **2/2 PASS** |
| `PACKED_SOURCE_STRUCTURE` | `offscreen` | 2 (reorder, remove) | 2 | **2/2 PASS** |
| `PACKED_SOURCE_STRUCTURE_X11` | `xcb` (Xvfb + dbus) | 2 (reorder, remove) | 2 | **2/2 PASS** |

**Итого JUnit: offscreen — 27, X11 — 26, всего 53** (по `packed/<PHASE>.xml`; каждый файл
содержит ровно ожидаемое число `<testcase>`). `JUNIT RC=0`.

Дополнительно подтверждены `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH` (установленные `main_xgw.py`
и манифест совпадают с архивом), `PACKED_SIDEBAR_BYTES=MATCH` (установленный
`vpn_ui/xgw/sidebar.py` совпадает с архивом), `PACKED_WINDOW_BYTES=MATCH`; в логе каждой
из четырнадцати групп — `IMPORTS=INSTALLED_PREFIX`. Код 77 (блокировка X11) не возникал.

**Новые группы `PACKED_SOURCE_REFRESH` / `_X11` и `PACKED_SOURCE_STRUCTURE` / `_X11`:**
из установленного префикса выполняются тесты `test_vpn_ui_sidebar.py`:

- `PACKED_SOURCE_REFRESH` (`subscriptions`, `countries`): при обновлении имени, квоты и
  числа серверов при том же наборе источников сохраняются выбранная строка, подсвеченный
  пункт открытого меню и фильтр поиска, обновляются подпись и подсказка; `Enter` явно
  выбирает подсвеченный источник.
- `PACKED_SOURCE_STRUCTURE` (`reorder`, `remove`): при перестановке сохраняется выбранный
  ID, при удалении выбирается первый доступный источник; фильтр поиска сохраняется.
- Оба сценария проходят в `offscreen` и `X11` (Xvfb + dbus); ноль действий на шлюзе
  подтверждён тестовым `Bridge` (`bridge.sent == []`); в остальных группах, использующих
  фикстуру `dashboard`, проверяется `posts == []`.

**Прежние группы:** `PACKED_DEGRADED`, `PACKED_MOUSE_HANDOFF`, `PACKED_SERVER_FOCUS`/`_X11`,
`PACKED_ASSET_HANDOVER`/`_X11`, `PACKED_COMPACT_FOCUS`/`_X11`,
`PACKED_RECENT_MAP`/`_X11` прошли без изменений.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `sources.sha256`, Linux-архив и
`archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). Сборка выполнялась на хосте из закреплённого `candidate.tar` из
локальных исходников и системных инструментов. `TARGET.log/xml`, `REGRESSION.log/xml`,
`BUILD-CONTRACT.log/xml`, `PACKAGES.log`, `PACKED-GUI.log` и JUnit/логи всех четырнадцати
групп (`packed/`) сохранены локально; обе копии новых архивов сохранены для следующей
системной приёмки. Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок.
Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `8a744c8b` добавляет проверку сохранения выбора источника при обновлении
метаданных при поставке из Linux-архива, не меняя поставляемый код относительно принятого
`e7504500`; относительно предыдущего архива изменён только `vpn_ui/xgw/sidebar.py`
(SHA-256 `20b053a6…`). Две нативные сборки под `umask 077` и `022` побайтно совпали:
2 210 097 байт, SHA-256 `f1090aaf…`; `ARCHIVE_DELTA` подтвердил единственный изменённый
член `xgw/vpn_ui/xgw/sidebar.py` без изменений метаданных и прочих членов. В одноразовой
VM без сети: `TARGET` 23/23, `REGRESSION` 16/16, `BUILD_CONTRACT` 33/33;
`PACKED_GUI=PASS` с `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH`, `PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` и
четырнадцатью группами; JUnit — offscreen 27, X11 26, всего 53, счётчики совпали. Новые
группы `PACKED_SOURCE_REFRESH`/`_X11` и `PACKED_SOURCE_STRUCTURE`/`_X11` по 2/2
подтверждают сохранение строки, подсветки и фильтра при обновлении метаданных, явный
выбор через `Enter` и выбор по ID при перестановке/удалении; ноль действий на шлюзе
подтверждён фикстурой; код 77 не возникал. Гость выключен штатно, принятый образ и входы
не изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
