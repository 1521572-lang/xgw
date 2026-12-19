# ThinkCentre · P1 · Linux-архив с повторным Ctrl+F в поиске серверов Qt

Собраны два нативных Linux-архива из закреплённого кандидата `47f732c6` под разными
`umask`: обе сборки побайтно совпали — **2 210 566 байт**, SHA-256
`308d5ff7958e7d0e8f74a66006c04944e8fc83865a29986c542504e46dd6ba2d` (`BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`). Сравнение состава с предыдущим принятым архивом `46a74837…` показало
ровно два изменённых члена — `xgw/vpn_ui/xgw/sidebar.py` и `xgw/vpn_ui/xgw/window.py`
(`ARCHIVE_DELTA=PASS`, `FILES=2`); их метаданные и остальные члены не изменились,
дополнительных изменённых членов нет. `sidebar.py` внутри архива побайтно равен кандидату и
закреплённому SHA-256 `af5a994a…`, `window.py` — `85a095e0…` (`RELEASE_FILES=PASS`);
относительно принятого кода Qt `405825e5` поставляемые файлы не менялись.

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
43/43** (6,72 с), **`REGRESSION` 16/16** (4,43 с), **`BUILD_CONTRACT` 33/33** (2:40) и
**`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во всех двадцати восьми группах;
`PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` 5/5,
`PACKED_SERVER_FOCUS_X11` 5/5, `PACKED_ASSET_HANDOVER` 4/4,
`PACKED_ASSET_HANDOVER_X11` 4/4, `PACKED_COMPACT_FOCUS` 6/6,
`PACKED_COMPACT_FOCUS_X11` 6/6, `PACKED_RECENT_MAP` 4/4, `PACKED_RECENT_MAP_X11` 4/4,
`PACKED_SOURCE_REFRESH` 2/2, `PACKED_SOURCE_REFRESH_X11` 2/2,
`PACKED_SOURCE_STRUCTURE` 2/2, `PACKED_SOURCE_STRUCTURE_X11` 2/2,
`PACKED_COUNTRY_HEADING` 2/2, `PACKED_COUNTRY_HEADING_X11` 2/2,
`PACKED_COUNTRY_EXPANSION` 2/2, `PACKED_COUNTRY_EXPANSION_X11` 2/2,
`PACKED_COUNTRY_SEARCH` 2/2, `PACKED_COUNTRY_SEARCH_X11` 2/2,
`PACKED_COUNTRY_SEARCH_DEFAULTS` 2/2, `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` 2/2,
`PACKED_LOCATION_SCROLL` 3/3, `PACKED_LOCATION_SCROLL_X11` 3/3,
`PACKED_LOCATION_SCROLL_FALLBACK` 2/2, `PACKED_LOCATION_SCROLL_FALLBACK_X11` 2/2,
**`PACKED_SEARCH_SHORTCUT` 3/3**, **`PACKED_SEARCH_SHORTCUT_X11` 3/3**; всего **85 проверок**
из временной установки. По отдельным JUnit: **offscreen — 43**, **X11 — 42**, итого 85;
счётчики каждого из 28 JUnit совпали с ожидаемыми. Код 77 не возникал. В новых группах
подтверждены выделение текущего запроса по повторному Ctrl+F, замена новым вводом и
обновление списка стран в сценариях `wide-shortcut`, `compact-shortcut` и
`compact-button`; ноль действий на шлюзе подтверждён тестовым `Bridge`/фикстурой
`dashboard` (`posts == []`). `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`,
`BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_FILES`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, все
группы Qt, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог —
**`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-shortcut-release-2026-12-18-47f732c6` |
| SHA ТЗ (коммит публикации карточки) | `4c44efed10b31bfaa4aa442937da5e3121f574c7` |
| Предыдущий отчёт очереди (23:48 UTC) | `ff70527c6d27a69520cb92fe8510918019766c8e` — `2026-12-18T2348Z_p2-gui-search-shortcut.md`, входит в ТЗ |
| Принятый код Qt | `405825e583faf9abb9f172b9ed2b89cfdc725344` |
| Предыдущий Linux-архив (ревизия / SHA-256) | `9d6a1d29e6e2d93901bf8c71b58be108c2368bb4` / `46a74837b79588dbfa90f327b0b689a460b0ea8175cb6966f54d0ef9a5c83781` |
| Кандидат | `47f732c6562f38aca123f61c0ade4152fae52e0d` |
| Родитель и предок бандла | `003fae8db2cbe7265ab993528025012720f6e852` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-search-shortcut-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `ae86b4bd4de557a73df05de0137c125d1abdb49c64f374accb562c2094b507fc` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e53d2ad034fc62b632389c18e503bfc3aeccc35e147a52b9d3a3df38031f440b`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`); поставляемые файлы равны `405825e5`; сверен на хосте и в госте |
| SHA-256 `vpn_ui/xgw/sidebar.py` (кандидат и архив) | `af5a994a757c7fc0dd09efafb827aefb2b9841b3cef6f48c466e47a0feda2e64` |
| SHA-256 `vpn_ui/xgw/window.py` (кандидат и архив) | `85a095e0c0780972502cb7b6e85dad7bd298d8707a0b7d26962a5dd446deae8b` |
| SHA-256 обеих сборок Linux-архива | `308d5ff7958e7d0e8f74a66006c04944e8fc83865a29986c542504e46dd6ba2d`; размер каждой — **2 210 566 байт**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2, Xvfb 21.1.12, dbus 1.14.10; `boot_id` `d321bbd7-e839-47aa-a90b-26bbb08c689d` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `git diff --exit-code 405825e5 → 47f732c6` по поставляемым файлам — отличий нет; `git diff 9d6a1d29 → 47f732c6` по поставляемым файлам — только `vpn_ui/xgw/sidebar.py` и `vpn_ui/xgw/window.py`; SHA-256 `candidate.tar`, `sidebar.py`, `window.py`, `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 1,85 % после подготовки, 3,54 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 21.1.12`, `dbus-x11 1.14.10`, `xauth 1.1.2`, `dbus 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `libxkbcommon-x11-0 1.6.0`, `libegl1`/`libgl1 1.7.0`, `libxcb-icccm4 0.4.1`, `libxcb-image0 0.4.0`, `libxcb-keysyms1 0.4.0`, `libxcb-render-util0 0.3.9`, `libxcb-shape0 1.15`, `libxcb-xkb1 1.15`, `libxkbcommon0 1.6.0`, `libxcb-randr0 1.15`, `libxcb-sync1 1.15`, `libxcb-xfixes0 1.15`, `libxcb-glx0 1.15`, `libfontconfig1 2.15.0`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~4 мин 5 с |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` сверены; `sidebar.py` и `window.py` из архива побайтно равны кандидату |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `308d5ff7…`, размер каждой 2 210 566 байт |
| `RELEASE_FILES` | **PASS** | `xgw/vpn_ui/xgw/sidebar.py` — SHA-256 `af5a994a…`, `xgw/vpn_ui/xgw/window.py` — `85a095e0…`; оба совпали с кандидатом и закреплёнными значениями |
| `ARCHIVE_DELTA` | **PASS** | сравнение состава с предыдущим принятым архивом `46a74837…`: набор членов совпал; изменены ровно два члена — `xgw/vpn_ui/xgw/sidebar.py` и `xgw/vpn_ui/xgw/window.py`; их метаданные (тип, права, владелец, группа, `mtime`, ссылка) совпали с прежними; дополнительных изменённых членов нет, различий версий инструментов сборки нет |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **43 passed in 6.72s**, RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 4.43s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 160.00s** (2:40), RC=0; 0 failed/skipped/errors |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search --location-scroll --search-shortcut`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=308d5ff7…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`; все двадцать восемь групп и `IMPORTS=INSTALLED_PREFIX` — в таблице ниже; код 77 не возникал |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~9 мин 46 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~8,5 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 566 | `308d5ff7958e7d0e8f74a66006c04944e8fc83865a29986c542504e46dd6ba2d` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 566 | `308d5ff7958e7d0e8f74a66006c04944e8fc83865a29986c542504e46dd6ba2d` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILES=2 xgw/vpn_ui/xgw/sidebar.py
xgw/vpn_ui/xgw/window.py`: относительно предыдущего архива `46a74837…` изменились только
эти два члена; остальные члены и их метаданные идентичны. Обе копии новых архивов
(`a-…`, `b-…`), журналы сборки, `.sha256`, `sidebar.py` и `window.py` сохранены локально
для следующей системной приёмки; первая копия и её `.sha256` переданы гостю на диске
только для чтения.

## Qt из временной установки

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
| **`PACKED_SEARCH_SHORTCUT`** | `offscreen` | **3** (`wide-shortcut`, `compact-shortcut`, `compact-button`) | **3** | **3/3 PASS** |
| **`PACKED_SEARCH_SHORTCUT_X11`** | `xcb` (Xvfb + dbus) | **3** (`wide-shortcut`, `compact-shortcut`, `compact-button`) | **3** | **3/3 PASS** |

**Итого JUnit: offscreen — 43, X11 — 42, всего 85** (по `packed/<PHASE>.xml`; каждый файл
содержит ровно ожидаемое число `<testcase>`). `JUNIT RC=0`.

Дополнительно подтверждены `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH` (установленные `main_xgw.py`
и манифест совпадают с архивом), `PACKED_SIDEBAR_BYTES=MATCH` (установленный
`sidebar.py` совпадает с архивом), `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH` (установленный `window.py` совпадает с архивом);
в логе каждой из двадцати восьми групп — `IMPORTS=INSTALLED_PREFIX`. Код 77 (блокировка
X11) не возникал.

**Новые группы `PACKED_SEARCH_SHORTCUT` / `_X11`:** из установленного префикса выполняются
три сценария `test_search_shortcut_reselects_current_query`:

- `wide-shortcut` — широкое окно, Ctrl+F с кнопки настроек открывает поиск; курсор в конец
  «DE», повторный Ctrl+F выделяет «DE»; ввод «NL» заменяет запрос, список стран —
  `["NL"]`;
- `compact-shortcut` — компактная панель, Ctrl+F раскрывает её и переводит фокус в поиск;
  далее то же выделение и замена;
- `compact-button` — компактная панель, кнопка поиска открывает поле; далее то же
  выделение и замена.
- Все три сценария проходят в `offscreen` и `X11` (Xvfb + dbus); ноль действий на шлюзе
  подтверждён фикстурой `dashboard` (`posts == []`) и тестовым `Bridge`.

**Прежние группы:** `PACKED_DEGRADED`, `PACKED_MOUSE_HANDOFF`, `PACKED_SERVER_FOCUS`/`_X11`,
`PACKED_ASSET_HANDOVER`/`_X11`, `PACKED_COMPACT_FOCUS`/`_X11`,
`PACKED_RECENT_MAP`/`_X11`, `PACKED_SOURCE_REFRESH`/`_X11`,
`PACKED_SOURCE_STRUCTURE`/`_X11`, `PACKED_COUNTRY_HEADING`/`_X11`,
`PACKED_COUNTRY_EXPANSION`/`_X11`, `PACKED_COUNTRY_SEARCH`/`_X11`,
`PACKED_COUNTRY_SEARCH_DEFAULTS`/`_X11`, `PACKED_LOCATION_SCROLL`/`_X11`,
`PACKED_LOCATION_SCROLL_FALLBACK`/`_X11` прошли без изменений.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `sources.sha256`, Linux-архив и
`archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). Сборка выполнялась на хосте из закреплённого `candidate.tar` из
локальных исходников и системных инструментов. `TARGET.log/xml`, `REGRESSION.log/xml`,
`BUILD-CONTRACT.log/xml`, `PACKAGES.log`, `PACKED-GUI.log` и JUnit/логи всех двадцати
восьми групп (`packed/`) сохранены локально; обе копии новых архивов сохранены для
следующей системной приёмки. Принятый образ не менялся, финальный `qemu-img check` —
0 ошибок. Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `47f732c6` добавляет проверку повторного Ctrl+F в поиске серверов при поставке из
Linux-архива, не меняя поставляемый код относительно принятого `405825e5`; относительно
предыдущего архива изменены два файла — `vpn_ui/xgw/sidebar.py` (SHA-256 `af5a994a…`) и
`vpn_ui/xgw/window.py` (`85a095e0…`). Две нативные сборки под `umask 077` и `022` побайтно
совпали: 2 210 566 байт, SHA-256 `308d5ff7…`; `ARCHIVE_DELTA` подтвердил ровно два
изменённых члена без изменений метаданных и прочих членов. В одноразовой VM без сети:
`TARGET` 43/43, `REGRESSION` 16/16, `BUILD_CONTRACT` 33/33; `PACKED_GUI=PASS` с
`MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH`,
`PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`,
`PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` и
двадцатью восемью группами; JUnit — offscreen 43, X11 42, всего 85, счётчики совпали. Новые
группы `PACKED_SEARCH_SHORTCUT`/`_X11` по 3/3 подтверждают выделение текущего запроса по
Ctrl+F, замену новым вводом и обновление списка стран в трёх точках входа; ноль действий
на шлюзе подтверждён; код 77 не возникал. Гость выключен штатно, принятый образ и входы не
изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
