# ThinkCentre · P1 · Linux-архив с восстановлением раскрытых стран Qt после очистки поиска

Собраны два нативных Linux-архива из закреплённого кандидата `b485e4b9` под разными
`umask`: обе сборки побайтно совпали — **2 210 319 байт**, SHA-256
`e29521d66da9dd2f6bf9cbe23f30e31b7dbe88553bca6dc1f23d30d2fcf763aa` (`BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`). Сравнение состава с предыдущим принятым архивом `599868dc…` показало
ровно один изменённый член — `xgw/vpn_ui/xgw/locations.py` (`ARCHIVE_DELTA=PASS`); его
метаданные и остальные члены не изменились, дополнительных изменённых членов нет.
`locations.py` внутри архива побайтно равен кандидату и закреплённому SHA-256 `14e442db…`
(`RELEASE_LOCATIONS=PASS`); относительно принятого кода Qt `f2d78ca5` поставляемые файлы не
менялись (в архиве `sidebar.py` `20b053a6…` и новый `locations.py`).

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
33/33** (1,98 с), **`REGRESSION` 16/16** (2,19 с), **`BUILD_CONTRACT` 33/33** (1:07) и
**`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во всех двадцати двух группах;
`PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` 5/5,
`PACKED_SERVER_FOCUS_X11` 5/5, `PACKED_ASSET_HANDOVER` 4/4,
`PACKED_ASSET_HANDOVER_X11` 4/4, `PACKED_COMPACT_FOCUS` 6/6,
`PACKED_COMPACT_FOCUS_X11` 6/6, `PACKED_RECENT_MAP` 4/4, `PACKED_RECENT_MAP_X11` 4/4,
`PACKED_SOURCE_REFRESH` 2/2, `PACKED_SOURCE_REFRESH_X11` 2/2,
`PACKED_SOURCE_STRUCTURE` 2/2, `PACKED_SOURCE_STRUCTURE_X11` 2/2,
`PACKED_COUNTRY_HEADING` 2/2, `PACKED_COUNTRY_HEADING_X11` 2/2,
`PACKED_COUNTRY_EXPANSION` 2/2, `PACKED_COUNTRY_EXPANSION_X11` 2/2,
**`PACKED_COUNTRY_SEARCH` 2/2**, **`PACKED_COUNTRY_SEARCH_X11` 2/2**,
**`PACKED_COUNTRY_SEARCH_DEFAULTS` 2/2**, **`PACKED_COUNTRY_SEARCH_DEFAULTS_X11` 2/2**;
всего **69 проверок** из временной установки. По отдельным JUnit: **offscreen — 35**,
**X11 — 34**, итого 69; счётчики каждого из 22 JUnit совпали с ожидаемыми. Код 77 не
возникал. В новых группах подтверждены восстановление раскрытых стран после двух
последовательных запросов, смена активного сервера во время поиска, начальный поиск и
переход между источниками; ноль действий на шлюзе подтверждён тестовым `Bridge`
(`bridge.sent == []`) и фикстурой `dashboard` (`posts == []`). `PIN`, `IMAGE`, `PACKAGES`,
`TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_LOCATIONS`,
`ARCHIVE_DELTA`, `BUILD_CONTRACT`, все группы Qt, `SHUTDOWN` — **PASS**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-country-search-release-2026-12-18-b485e4b9` |
| SHA ТЗ (коммит публикации карточки) | `05f59a8e2ce96dfee07b8a700591c0adbc7637bc` |
| Предыдущий отчёт очереди (17:59 UTC) | `b147666e71b9376a6285c64b2bbc6202e1dbb21d` — `2026-12-18T1759Z_p2-gui-country-search.md`, входит в ТЗ |
| Принятый код Qt | `f2d78ca50ea81c83757fffd39347adda9bac0509` |
| Предыдущий Linux-архив (ревизия / SHA-256) | `ca34777494e0512f80f4ceb68807dfb0dc743e16` / `599868dc12cac01889a705fda6d44b7361f03f7c7b06cd94e79a69d0bf7c991a` |
| Кандидат | `b485e4b9d456623f23d92cd9f4e4ae63ec860cc4` |
| Родитель и предок бандла | `8073b0f6c1d4cae5d39d6a76d2c776abc4282c93` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-country-search-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `b2cd1235e426093bfcefb4a6d6d0b10001c2668bd891d3aea0fcab08479725eb` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `518f77b1228e1e5a68bf1556850e132ea7b79547bfc045095444b8b8ca5105d9`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`); поставляемые файлы равны `f2d78ca5`; сверен на хосте и в госте |
| SHA-256 `vpn_ui/xgw/locations.py` (кандидат и архив) | `14e442db08580097d13cdbc04577fbdbac01c7a7057d306d7e77edc98cf02dd1` |
| SHA-256 обеих сборок Linux-архива | `e29521d66da9dd2f6bf9cbe23f30e31b7dbe88553bca6dc1f23d30d2fcf763aa`; размер каждой — **2 210 319 байт**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 `6.6.1`, Qt `6.4.2`, Xvfb `21.1.12`, dbus `1.14.10`; `boot_id` `d4fa2169-2c80-42e9-9b4d-2b9ce6661003` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `git diff --exit-code f2d78ca5 → b485e4b9` по поставляемым файлам — отличий нет; `git diff ca347774 → b485e4b9` по поставляемым файлам — только `vpn_ui/xgw/locations.py`; SHA-256 `candidate.tar`, `locations.py`, `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 1,79 % после подготовки, 3,44 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 2:21.1.12-1ubuntu1.9`, `dbus-x11 1.14.10-4ubuntu4.2`, `xauth 1:1.1.2-1build1`, `dbus 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `libxkbcommon-x11-0 1.6.0-1build1`, `libegl1 1.7.0-1build1`, `libgl1 1.7.0-1build1`, `libxcb-icccm4 0.4.1-1.1build3`, `libxcb-image0 0.4.0-2build1`, `libxcb-keysyms1 0.4.0-1build4`, `libxcb-render-util0 0.3.9-1build4`, `libxcb-shape0 1.15-1ubuntu2`, `libxcb-xkb1 1.15-1ubuntu2`, `libxkbcommon0 1.6.0-1build1`, `libxcb-randr0 1.15-1ubuntu2`, `libxcb-sync1 1.15-1ubuntu2`, `libxcb-xfixes0 1.15-1ubuntu2`, `libxcb-glx0 1.15-1ubuntu2`, `libfontconfig1 2.15.0-1.1ubuntu2`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~2 мин 13 с |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` сверены; `locations.py` из архива побайтно равен кандидату |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `e29521d6…`, размер каждой 2 210 319 байт |
| `RELEASE_LOCATIONS` | **PASS** | `xgw/vpn_ui/xgw/locations.py` из архива: SHA-256 `14e442db08580097d13cdbc04577fbdbac01c7a7057d306d7e77edc98cf02dd1`, совпал с кандидатом и закреплённым значением |
| `ARCHIVE_DELTA` | **PASS** | сравнение состава с предыдущим принятым архивом `599868dc…`: набор членов совпал; изменён ровно один член — `xgw/vpn_ui/xgw/locations.py`; его метаданные (тип, права, владелец, группа, `mtime`, ссылка) совпали с прежними; дополнительных изменённых членов нет, различий версий инструментов сборки нет |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **33 passed in 1.98s**, RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 2.19s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 67.39s** (1:07), RC=0; 0 failed/skipped/errors |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=e29521d6…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`; все двадцать две группы и `IMPORTS=INSTALLED_PREFIX` — в таблице ниже; код 77 не возникал |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~4 мин 33 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~2,5 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 319 | `e29521d66da9dd2f6bf9cbe23f30e31b7dbe88553bca6dc1f23d30d2fcf763aa` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 319 | `e29521d66da9dd2f6bf9cbe23f30e31b7dbe88553bca6dc1f23d30d2fcf763aa` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILE=xgw/vpn_ui/xgw/locations.py`:
относительно предыдущего архива `599868dc…` изменился только `xgw/vpn_ui/xgw/locations.py`
(SHA-256 `14e442db…`); остальные члены и их метаданные идентичны. Обе копии новых архивов
(`a-…`, `b-…`), журналы сборки, `.sha256` и `locations.py` сохранены локально для следующей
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
| `PACKED_COUNTRY_HEADING` | `offscreen` | 2 (country, unknown) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_HEADING_X11` | `xcb` (Xvfb + dbus) | 2 (country, unknown) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_EXPANSION` | `offscreen` | 2 (same-active, new-active) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_EXPANSION_X11` | `xcb` (Xvfb + dbus) | 2 (same-active, new-active) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH` | `offscreen` | 2 (same-active, new-active) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_X11` | `xcb` (Xvfb + dbus) | 2 (same-active, new-active) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_DEFAULTS` | `offscreen` | 2 (initial, other-source) | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` | `xcb` (Xvfb + dbus) | 2 (initial, other-source) | 2 | **2/2 PASS** |

**Итого JUnit: offscreen — 35, X11 — 34, всего 69** (по `packed/<PHASE>.xml`; каждый файл
содержит ровно ожидаемое число `<testcase>`). `JUNIT RC=0`.

Дополнительно подтверждены `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH` (установленные `main_xgw.py`
и манифест совпадают с архивом), `PACKED_SIDEBAR_BYTES=MATCH`,
`PACKED_LOCATIONS_BYTES=MATCH` (установленный `vpn_ui/xgw/locations.py` совпадает с
архивом), `PACKED_WINDOW_BYTES=MATCH`; в логе каждой из двадцати двух групп —
`IMPORTS=INSTALLED_PREFIX`; при импорте проверено, что `locations` загружается из
установленного префикса. Код 77 (блокировка X11) не возникал.

**Новые группы `PACKED_COUNTRY_SEARCH` / `_X11` и `PACKED_COUNTRY_SEARCH_DEFAULTS` / `_X11`:**
из установленного префикса выполняются тесты `test_vpn_ui_sidebar.py`:

- `PACKED_COUNTRY_SEARCH` (`same-active`, `new-active`): два последовательных запроса
  поиска («Австрия», затем «Франция») и очистка; восстанавливается состояние раскрытых
  групп до первого запроса (`DE`), а при смене активного сервера во время поиска
  раскрывается страна нового активного (`AT`) вместе с восстановленной `DE`.
- `PACKED_COUNTRY_SEARCH_DEFAULTS` (`initial`, `other-source`): при начальном поиске после
  очистки применяются настройки по умолчанию (`NL`); при переходе между источниками
  поиск очищается и новый список применяет свои настройки раскрытия (`{}`).
- Оба сценария проходят в `offscreen` и `X11` (Xvfb + dbus); ноль действий на шлюзе
  подтверждён тестовым `Bridge` (`bridge.sent == []`); в группах с фикстурой `dashboard`
  проверяется `posts == []`.

**Прежние группы:** `PACKED_DEGRADED`, `PACKED_MOUSE_HANDOFF`, `PACKED_SERVER_FOCUS`/`_X11`,
`PACKED_ASSET_HANDOVER`/`_X11`, `PACKED_COMPACT_FOCUS`/`_X11`,
`PACKED_RECENT_MAP`/`_X11`, `PACKED_SOURCE_REFRESH`/`_X11`,
`PACKED_SOURCE_STRUCTURE`/`_X11`, `PACKED_COUNTRY_HEADING`/`_X11`,
`PACKED_COUNTRY_EXPANSION`/`_X11` прошли без изменений.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `sources.sha256`, Linux-архив и
`archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). Сборка выполнялась на хосте из закреплённого `candidate.tar` из
локальных исходников и системных инструментов. `TARGET.log/xml`, `REGRESSION.log/xml`,
`BUILD-CONTRACT.log/xml`, `PACKAGES.log`, `PACKED-GUI.log` и JUnit/логи всех двадцати двух
групп (`packed/`) сохранены локально; обе копии новых архивов сохранены для следующей
системной приёмки. Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок.
Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `b485e4b9` добавляет проверку восстановления раскрытых стран после очистки поиска
при поставке из Linux-архива, не меняя поставляемый код относительно принятого `f2d78ca5`;
относительно предыдущего архива изменён только `vpn_ui/xgw/locations.py` (SHA-256
`14e442db…`). Две нативные сборки под `umask 077` и `022` побайтно совпали: 2 210 319
байт, SHA-256 `e29521d6…`; `ARCHIVE_DELTA` подтвердил единственный изменённый член
`xgw/vpn_ui/xgw/locations.py` без изменений метаданных и прочих членов. В одноразовой VM
без сети: `TARGET` 33/33, `REGRESSION` 16/16, `BUILD_CONTRACT` 33/33;
`PACKED_GUI=PASS` с `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH`, `PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` и двадцатью двумя группами; JUnit —
offscreen 35, X11 34, всего 69, счётчики совпали. Новые группы
`PACKED_COUNTRY_SEARCH`/`_X11` и `PACKED_COUNTRY_SEARCH_DEFAULTS`/`_X11` по 2/2
подтверждают восстановление раскрытых групп после двух запросов, раскрытие страны нового
активного сервера, настройки по умолчанию при начальном поиске и переход между
источниками; ноль действий на шлюзе подтверждён; код 77 не возникал. Гость выключен
штатно, принятый образ и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
