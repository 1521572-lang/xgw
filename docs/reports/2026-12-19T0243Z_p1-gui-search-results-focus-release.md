# ThinkCentre · P1 · Linux-архив с переходом из поиска Qt к результатам

Собраны два нативных Linux-архива из закреплённого кандидата `a8046707` под разными
`umask`: обе сборки побайтно совпали — **2 210 722 байта**, SHA-256
`c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` (`BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`). Сравнение состава с предыдущим принятым архивом `99988d9c…` показало
ровно один изменённый член — `xgw/vpn_ui/xgw/sidebar.py` (`ARCHIVE_DELTA=PASS`); его
метаданные и остальные члены не изменились, дополнительных изменённых членов нет.
`sidebar.py` внутри архива побайтно равен кандидату и закреплённому SHA-256 `af5a7835…`,
`window.py` — прежний `30750748…` (`RELEASE_FILES=PASS`); относительно принятого кода Qt
`b455722c` поставляемые файлы не менялись.

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
53/53** (2,49 с), **`REGRESSION` 16/16** (2,09 с), **`BUILD_CONTRACT` 33/33** (1:16) и
**`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во всех тридцати двух группах;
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
`PACKED_SEARCH_SHORTCUT` 3/3, `PACKED_SEARCH_SHORTCUT_X11` 3/3,
`PACKED_SEARCH_ESCAPE` 3/3, `PACKED_SEARCH_ESCAPE_X11` 3/3,
**`PACKED_SEARCH_RESULTS_FOCUS` 6/6**, **`PACKED_SEARCH_RESULTS_FOCUS_X11` 6/6**; всего
**103 проверки** из временной установки. По отдельным JUnit: **offscreen — 52**, **X11 —
51**, итого 103; счётчики каждого из 32 JUnit совпали с ожидаемыми. Код 77 не возникал.
В новых группах подтверждены переход к первому результату по ↓, видимость выбранной
строки, сохранение запроса и активного сервера, отсутствие открытия карточки, а также
сохранение фокуса в поиске при Ctrl+↓, пустом запросе и отсутствии результатов; ноль
действий на шлюзе подтверждён тестовым `Bridge`/фикстурой `dashboard` (`posts == []`).
`PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`,
`RELEASE_FILES`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, все группы Qt, `SHUTDOWN` — **PASS**;
рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-results-focus-release-2026-12-19-a8046707` |
| SHA ТЗ (коммит публикации карточки) | `c71b13a4be99d89315f0707737a9bca7a6cc68ca` |
| Предыдущий отчёт очереди (02:22 UTC) | `e1aab501fcf1cc97cb3648211265c25c5885b47b` — `2026-12-19T0222Z_p2-gui-search-results-focus.md`, входит в ТЗ |
| Принятый код Qt | `b455722c8978dc38da96d0fa3067265c42e676f1` |
| Предыдущий Linux-архив (ревизия / SHA-256) | `bbba4edee2d970704a99b2c3932f7472532212e8` / `99988d9ce868480ab6462edb9ccfc9b7f26683dc5cb2b9e41bd7efa01355e3cd` |
| Кандидат | `a8046707e2c342f6b88f372a8ddee0c4e2516e44` |
| Родитель и предок бандла | `95861a4a5ae0ebdd524f086982c6f7c8e3b50dc8` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-search-results-focus-release-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `58a8939bc9c87c5b623ca955a0b3fe6c5757a576dc8cc2bede3933e94ae6e441` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `6ccbbaee216bc276471d3494fc5ac972f57bf87b180361a0a95d2bbaa251e182`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`); поставляемые файлы равны `b455722c`; сверен на хосте и в госте |
| SHA-256 `vpn_ui/xgw/sidebar.py` (кандидат и архив) | **`af5a7835c24163c99275258fce3758dfc908d4f0d8c79d6189d4d55c70efe6aa`** |
| SHA-256 `vpn_ui/xgw/window.py` (кандидат и архив) | `30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6` (без изменений) |
| SHA-256 обеих сборок Linux-архива | `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3`; размер каждой — **2 210 722 байта**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2, Xvfb 21.1.12, dbus 1.14.10; `boot_id` `6008bb6c-0a9b-476a-87ab-fe2732bd9549` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `git diff --exit-code b455722c → a8046707` по поставляемым файлам — отличий нет; `git diff bbba4ede → a8046707` по поставляемым файлам — только `vpn_ui/xgw/sidebar.py`; SHA-256 `candidate.tar`, `sidebar.py`, `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 2,11 % после подготовки, 3,70 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 21.1.12`, `dbus-x11 1.14.10`, `xauth 1.1.2`, `dbus 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `libxkbcommon-x11-0 1.6.0`, `libegl1`/`libgl1 1.7.0`, `libxcb-icccm4 0.4.1`, `libxcb-image0 0.4.0`, `libxcb-keysyms1 0.4.0`, `libxcb-render-util0 0.3.9`, `libxcb-shape0 1.15`, `libxcb-xkb1 1.15`, `libxkbcommon0 1.6.0`, `libxcb-randr0 1.15`, `libxcb-sync1 1.15`, `libxcb-xfixes0 1.15`, `libxcb-glx0 1.15`, `libfontconfig1 2.15.0`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~2 мин 20 с |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` сверены; `sidebar.py` и `window.py` из архива побайтно равны кандидату |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `c85d1aa9…`, размер каждой 2 210 722 байта |
| `RELEASE_FILES` | **PASS** | `xgw/vpn_ui/xgw/sidebar.py` — SHA-256 `af5a7835…`, `xgw/vpn_ui/xgw/window.py` — `30750748…`; оба совпали с кандидатом и закреплёнными значениями |
| `ARCHIVE_DELTA` | **PASS** | сравнение состава с предыдущим принятым архивом `99988d9c…`: набор членов совпал; изменён ровно один член — `xgw/vpn_ui/xgw/sidebar.py`; его метаданные (тип, права, владелец, группа, `mtime`, ссылка) совпали с прежними; дополнительных изменённых членов нет, различий версий инструментов сборки нет |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **53 passed in 2.49s**, RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 2.09s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 76.56s** (1:16), RC=0; 0 failed/skipped/errors |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search --location-scroll --search-shortcut --search-escape --search-results-focus`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=c85d1aa9…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`; все тридцать две группы и `IMPORTS=INSTALLED_PREFIX` — в таблице ниже; код 77 не возникал |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~5 мин 43 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~3,3 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 722 | `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 722 | `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILE=xgw/vpn_ui/xgw/sidebar.py`:
относительно предыдущего архива `99988d9c…` изменился только `xgw/vpn_ui/xgw/sidebar.py`
(SHA-256 `af5a7835…`); `window.py` (`30750748…`) и остальные члены с их метаданными
идентичны. Обе копии новых архивов (`a-…`, `b-…`), журналы сборки, `.sha256`, `sidebar.py`
и `window.py` сохранены локально для следующей системной приёмки; первая копия и её
`.sha256` переданы гостю на диске только для чтения.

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
| `PACKED_SEARCH_SHORTCUT` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_SHORTCUT_X11` | `xcb` (Xvfb + dbus) | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_ESCAPE` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_ESCAPE_X11` | `xcb` (Xvfb + dbus) | 3 | 3 | **3/3 PASS** |
| **`PACKED_SEARCH_RESULTS_FOCUS`** | `offscreen` | **6** (`countries`, `compact`, `subscriptions`, `recent`, `no-match`, `empty`) | **6** | **6/6 PASS** |
| **`PACKED_SEARCH_RESULTS_FOCUS_X11`** | `xcb` (Xvfb + dbus) | **6** (`countries`, `compact`, `subscriptions`, `recent`, `no-match`, `empty`) | **6** | **6/6 PASS** |

**Итого JUnit: offscreen — 52, X11 — 51, всего 103** (по `packed/<PHASE>.xml`; каждый файл
содержит ровно ожидаемое число `<testcase>`). `JUNIT RC=0`.

Дополнительно подтверждены `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH` (установленные `main_xgw.py`
и манифест совпадают с архивом), `PACKED_LOCATIONS_BYTES=MATCH`,
**`PACKED_SIDEBAR_BYTES=MATCH`** (установленный `sidebar.py` совпадает с архивом),
`PACKED_WINDOW_BYTES=MATCH`; в логе каждой из тридцати двух групп —
`IMPORTS=INSTALLED_PREFIX`. Код 77 (блокировка X11) не возникал.

**Новые группы `PACKED_SEARCH_RESULTS_FOCUS` / `_X11`:** из установленного префикса
выполняются шесть сценариев `test_search_down_focuses_first_result`:

- `countries` (980, страны, «DE»), `compact` (720, страны, «DE»), `subscriptions` (980,
  подписки, «DE»), `recent` (980, недавние, «NL») — после ↓ фокус переходит в дерево,
  выбран первый результат (для раскрытых стран — первая строка сервера `proxy-de-b2b2`,
  для подписок — первый результат «Германия · Франкфурт» с `proxy-de-b2b2`, для недавних —
  `proxy-nl-a1a1`); строка видима, текст запроса и активный сервер `proxy-nl-a1a1` не
  изменились, карточка закрыта;
- `no-match` («no-matching-server») и `empty` («») — фокус остаётся в поиске, выбранная
  строка и текст не меняются; Ctrl+↓ во всех шести случаях оставляет фокус в поиске.
- Все шесть сценариев проходят в `offscreen` и `X11` (Xvfb + dbus); ноль действий на шлюзе
  подтверждён фикстурой `dashboard` (`posts == []`) и тестовым `Bridge`.

**Прежние группы:** `PACKED_DEGRADED`, `PACKED_MOUSE_HANDOFF`, `PACKED_SERVER_FOCUS`/`_X11`,
`PACKED_ASSET_HANDOVER`/`_X11`, `PACKED_COMPACT_FOCUS`/`_X11`,
`PACKED_RECENT_MAP`/`_X11`, `PACKED_SOURCE_REFRESH`/`_X11`,
`PACKED_SOURCE_STRUCTURE`/`_X11`, `PACKED_COUNTRY_HEADING`/`_X11`,
`PACKED_COUNTRY_EXPANSION`/`_X11`, `PACKED_COUNTRY_SEARCH`/`_X11`,
`PACKED_COUNTRY_SEARCH_DEFAULTS`/`_X11`, `PACKED_LOCATION_SCROLL`/`_X11`,
`PACKED_LOCATION_SCROLL_FALLBACK`/`_X11`, `PACKED_SEARCH_SHORTCUT`/`_X11`,
`PACKED_SEARCH_ESCAPE`/`_X11` прошли без изменений.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `sources.sha256`, Linux-архив и
`archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). Сборка выполнялась на хосте из закреплённого `candidate.tar` из
локальных исходников и системных инструментов. `TARGET.log/xml`, `REGRESSION.log/xml`,
`BUILD-CONTRACT.log/xml`, `PACKAGES.log`, `PACKED-GUI.log` и JUnit/логи всех тридцати двух
групп (`packed/`) сохранены локально; обе копии новых архивов сохранены для следующей
системной приёмки. Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок.
Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `a8046707` добавляет проверку перехода из поиска к результатам по стрелке вниз
при поставке из Linux-архива, не меняя поставляемый код относительно принятого
`b455722c`; относительно предыдущего архива изменён только `vpn_ui/xgw/sidebar.py`
(SHA-256 `af5a7835…`). Две нативные сборки под `umask 077` и `022` побайтно совпали:
2 210 722 байта, SHA-256 `c85d1aa9…`; `ARCHIVE_DELTA` подтвердил единственный изменённый
член без изменений метаданных и прочих членов. В одноразовой VM без сети: `TARGET` 53/53,
`REGRESSION` 16/16, `BUILD_CONTRACT` 33/33; `PACKED_GUI=PASS` с
`MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH`,
`PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`,
`PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` и
тридцатью двумя группами; JUnit — offscreen 52, X11 51, всего 103, счётчики совпали.
Новые группы `PACKED_SEARCH_RESULTS_FOCUS`/`_X11` по 6/6 подтверждают переход к первому
результату по ↓, видимость выбранной строки, сохранение запроса и активного сервера,
отсутствие открытия карточки, а также сохранение фокуса в поиске при Ctrl+↓, пустом
запросе и отсутствии результатов; ноль действий на шлюзе подтверждён; код 77 не возникал.
Гость выключен штатно, принятый образ и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
