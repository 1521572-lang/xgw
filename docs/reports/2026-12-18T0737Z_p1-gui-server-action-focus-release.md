# ThinkCentre · P1 · Linux-архив с исправлением фокуса действий Qt

Собраны два нативных Linux-архива из закреплённого кандидата `c13d02f7` под разными
`umask`: обе сборки побайтно совпали — **2 209 560 байт**, SHA-256
`20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f` (`BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`). `vpn_ui/xgw/sidebar.py` внутри архива побайтно равен кандидату и
закреплённому SHA-256 `146680c0…` (`RELEASE_SIDEBAR=PASS`); среди поставляемых путей
относительно предыдущего архива `210c3f9b` изменён только `sidebar.py`, а относительно
принятого кода Qt `4638226c` поставка не изменилась. В одноразовой Noble VM без сети
архив проверен из временной установки: `TARGET` **4/4** (7,41 с), `REGRESSION` **16/16**
(8,08 с), `PACKED_GUI=PASS` — `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_SIDEBAR_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во всех группах;
`PACKED_DEGRADED` 4/4 (4,59 с), `PACKED_MOUSE_HANDOFF` 3/3 (3,30 с),
`PACKED_SERVER_FOCUS` 5/5 (2,32 с), `PACKED_SERVER_FOCUS_X11` 5/5 (4,31 с); код 77 не
возникал. `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`,
`REPRODUCIBLE`, `RELEASE_SIDEBAR`, все группы Qt, `SHUTDOWN` — **PASS**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-server-action-focus-release-2026-12-18-c13d02f7` |
| SHA ТЗ (коммит публикации карточки) | `f8b9d7c81524b7cf74872e34f280f717b8d81807` |
| Предыдущий отчёт очереди (07:08 UTC) | `c83806a5b879958c5ea65b4ffa7cac3ffeb1f542` — `2026-12-18T0708Z_p2-gui-server-action-focus.md`, входит в ТЗ |
| Принятый код Qt | `4638226c66662869981b149180d3e2a31b2906aa` |
| Предыдущий Linux-архив (ревизия кода) | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат | `c13d02f775c74a4e870a95626b671490941b4ed3` |
| Родитель и предок бандла | `244538f7da1b75aadd8d95d539b5093f061fdb2f` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-server-action-focus-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `27838e5863f062228adaaf1751f14f8baa5fb44d775c2652e36dfd8279cc88a9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `891378f1e3416cc80e8c14553bfa1dab4f2ccc3e88b123c60d1ed50e68d2f625`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`) |
| SHA-256 `sidebar.py` (кандидат и архив) | `146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2` |
| SHA-256 обеих сборок Linux-архива | `20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f`; размер каждой — **2 209 560 байт**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 `6.6.1`, Qt `6.4.2`, Xvfb `21.1.12`, dbus `1.14.10`; `boot_id` `8cbb9ee7-0220-4fdf-9ecd-54687c7fa9c3` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `git diff --exit-code 4638226c → c13d02f7` по поставляемым файлам — отличий нет; `git diff 210c3f9b → c13d02f7` по поставляемым файлам — только `vpn_ui/xgw/sidebar.py`; SHA-256 `candidate.tar`, `sidebar.py`, `sources.sha256` сверены; SHA-256 `app.js`/`index.html` не требовались этой карточкой, поставка Qt подтверждена сравнением ревизий |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 2,07 % после подготовки, 2,92 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3 — все доступны; гость: базовые проверки среды `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 2:21.1.12-1ubuntu1.9`, `dbus-x11 1.14.10-4ubuntu4.2`, `xauth 1:1.1.2-1build1`, `dbus 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `libxkbcommon-x11-0 1.6.0-1build1`, `libegl1 1.7.0-1build1`, `libgl1 1.7.0-1build1`, `libxcb-icccm4 0.4.1-1.1build3`, `libxcb-image0 0.4.0-2build1`, `libxcb-keysyms1 0.4.0-1build4`, `libxcb-render-util0 0.3.9-1build4`, `libxcb-shape0 1.15-1ubuntu2`, `libxcb-xkb1 1.15-1ubuntu2`, `libxkbcommon0 1.6.0-1build1`, `libxcb-randr0 1.15-1ubuntu2`, `libxcb-sync1 1.15-1ubuntu2`, `libxcb-xfixes0 1.15-1ubuntu2`, `libxcb-glx0 1.15-1ubuntu2`, `libfontconfig1 2.15.0-1.1ubuntu2`; дымовые проверки Qt `offscreen` и `xcb` прошли; затем гость перезапущен без адаптера |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; обе создали по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` каждого архива сверены; `tar -xOf` `sidebar.py` из архива побайтно равен кандидату |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `20e87e85…`, размер каждой 2 209 560 байт |
| `RELEASE_SIDEBAR` | **PASS** | `sidebar.py` из архива: SHA-256 `146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2`, совпал с кандидатом и закреплённым значением |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **4 passed in 7.41s**; RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 8.08s**; RC=0 |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui --server-action-focus`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=20e87e85…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_SIDEBAR_BYTES=MATCH`; `IMPORTS=INSTALLED_PREFIX` во всех четырёх группах; `PACKED_DEGRADED=PASS CASES=4`, `PACKED_MOUSE_HANDOFF=PASS CASES=3`, `PACKED_SERVER_FOCUS=PASS CASES=5`, `PACKED_SERVER_FOCUS_X11=PASS CASES=5`; код 77 (блокировка X11) не возникал |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~2 мин 35 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~4,8 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 209 560 | `20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 209 560 | `20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f` | **PASS** |

`cmp` архивов — без различий; `sidebar.py` внутри `a` побайтно равен кандидату и имеет
SHA-256 `146680c0…`; первая копия архива и его `.sha256` переданы гостю на диске только
для чтения. Локально сохранены обе сборки/логи (`BUILD-a.log`, `BUILD-b.log`, архив и
`.sha256`) и извлечённый `sidebar.py`.

## Qt из временной установки

`PACKED_GUI` распаковал переданный архив, сверил его SHA-256, установил префикс
(`MANIFEST=MATCH FILES=636`, `PREFIX=PASS`), проверил побайтное совпадение установленного
`sidebar.py` с архивом (`PACKED_SIDEBAR_BYTES=MATCH`) и прогнал группы из установленного
префикса (`IMPORTS=INSTALLED_PREFIX` в каждой группе):

| Группа | Платформа | Случаи | Результат |
| --- | --- | --- | --- |
| `PACKED_DEGRADED` | `offscreen` | 4 (known, pending, no-results, invalid-members) | **4/4 PASS**, 4,59 с |
| `PACKED_MOUSE_HANDOFF` | `xcb` (Xvfb + dbus) | 3 (same, other, empty) | **3/3 PASS**, 3,30 с |
| `PACKED_SERVER_FOCUS` | `offscreen` | 5 сценариев фокуса действий | **5/5 PASS**, 2,32 с |
| `PACKED_SERVER_FOCUS_X11` | `xcb` (Xvfb + dbus) | 5 сценариев фокуса действий | **5/5 PASS**, 4,31 с |

Проверка предупреждения (деградация шлюза), подсказки/передачи мыши и отсутствия
действий на шлюзе в сценариях фокуса пройдена в составе этих групп; X11-группы
выполнены через `xvfb-run` и `dbus-run-session`, код блокировки 77 не возникал. JUnit и
логи всех групп, `TARGET`, `REGRESSION` и `PACKED_GUI` сохранены локально.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `sources.sha256`, архив и
`archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). Сборка выполнялась на хосте из закреплённого `candidate.tar`; при
сборке использовались только локальные исходники и системные инструменты. Принятый образ
не менялся, финальный `qemu-img check` — 0 ошибок. Временные диски, seed, оверлей,
распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `c13d02f7` добавляет помощник и тесты проверки Qt-поставки из Linux-архива, не
меняя поставляемый код; относительно предыдущего архива `210c3f9b` в поставке изменён
только `vpn_ui/xgw/sidebar.py` (SHA-256 `146680c0…`). Две нативные сборки под `umask 077`
и `022` побайтно совпали: 2 209 560 байт, SHA-256 `20e87e85…`; `sidebar.py` внутри архива
совпал с кандидатом и закреплённым SHA-256. В одноразовой VM без сети `TARGET` 4/4,
`REGRESSION` 16/16; `PACKED_GUI=PASS` с `MANIFEST=MATCH FILES=636`,
`PACKED_SIDEBAR_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX`; `PACKED_DEGRADED` 4/4,
`PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` 5/5 и `PACKED_SERVER_FOCUS_X11` 5/5.
Гость выключен штатно, принятый образ и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
