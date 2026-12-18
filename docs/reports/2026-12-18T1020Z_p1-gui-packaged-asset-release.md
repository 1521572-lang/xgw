# ThinkCentre · P1 · Linux-архив с заменой Qt-окна после обновления ресурсов

Собраны два нативных Linux-архива из закреплённого кандидата `c11f1c86` под разными
`umask`: обе сборки побайтно совпали — **2 209 904 байт**, SHA-256
`e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf` (`BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`). Сравнение состава с предыдущим принятым архивом `20e87e85…`
показало ровно один изменённый член — `xgw/vpn_ui/main_xgw.py` (`ARCHIVE_DELTA=PASS`);
метаданные (тип, права, владелец, группа, `mtime`, ссылка) у него и у остальных членов не
изменились, дополнительных изменённых членов нет. `main_xgw.py` внутри архива побайтно
равен кандидату и закреплённому SHA-256 `762a001c…` (`RELEASE_LAUNCHER=PASS`).

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
8/8** (6,36 с), **`REGRESSION` 16/16** (2,56 с), **`BUILD_CONTRACT` 33/33** (2:57) и
**`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`,
`IMPORTS=INSTALLED_PREFIX` во всех группах; `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF`
3/3, `PACKED_SERVER_FOCUS` 5/5, `PACKED_SERVER_FOCUS_X11` 5/5,
`PACKED_ASSET_HANDOVER` 4/4, `PACKED_ASSET_HANDOVER_X11` 4/4; код 77 не возникал.
`PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`,
`RELEASE_LAUNCHER`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, все группы Qt, `SHUTDOWN` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-asset-release-2026-12-18-c11f1c86` |
| SHA ТЗ (коммит публикации карточки) | `6ac9a43045deb944a691254621713dee0d588da8` |
| Предыдущий отчёт очереди (09:48 UTC) | `7e393da30a20a522e4afb8f220142dd4c9531211` — `2026-12-18T0948Z_p2-gui-packaged-asset-handover.md`, входит в ТЗ |
| Принятый код Qt | `82b13240e0ce518b46ed8edb978e2914be2f058a` |
| Предыдущий Linux-архив (ревизия / SHA-256) | `c13d02f775c74a4e870a95626b671490941b4ed3` / `20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f` |
| Кандидат | `c11f1c863e5a0efb94cdaff657e3b98171c43156` |
| Родитель и предок бандла | `6331e9a72379617b7fd5f3fd17afb57de467b5ca` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-packaged-asset-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `f693caa183ee753f7afb32418e6acf37c4819586d7c51805aec71b6772ba59e9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `cc6b014e187487ec77fa69a5fdb77ed6a10620b44a8a01713ecd411e3e9cf777`; изменены 3 файла: `docs/helpers/release_archive_asset_session.py`, `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `b0db0fb9011312dab2f4713a9dbd808630dc4b3360da44194d0a418e3ec8c929`); сверен на хосте и в госте |
| SHA-256 `vpn_ui/main_xgw.py` (кандидат и архив) | `762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a` |
| SHA-256 обеих сборок Linux-архива | `e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf`; размер каждой — **2 209 904 байт**; `cmp` совпал; `sha256sum --strict -c` для `archive.sha256` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 `6.6.1`, Qt `6.4.2`, Xvfb `21.1.12`, dbus `1.14.10`; `boot_id` `da1d1790-869a-4329-b982-bb313dfb8200` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 3 ожидаемых файла `docs/helpers/release_archive_asset_session.py`, `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `git diff --exit-code 82b13240 → c11f1c86` по поставляемым файлам — отличий нет; `git diff c13d02f7 → c11f1c86` по поставляемым файлам — только `vpn_ui/main_xgw.py`; SHA-256 `candidate.tar`, `main_xgw.py`, `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 2,25 % после подготовки, 3,83 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | хост сборки: `cc`, `make`, `pkg-config`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 2:21.1.12-1ubuntu1.9`, `dbus-x11 1.14.10-4ubuntu4.2`, `xauth 1:1.1.2-1build1`, `dbus 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `libxkbcommon-x11-0 1.6.0-1build1`, `libegl1 1.7.0-1build1`, `libgl1 1.7.0-1build1`, `libxcb-icccm4 0.4.1-1.1build3`, `libxcb-image0 0.4.0-2build1`, `libxcb-keysyms1 0.4.0-1build4`, `libxcb-render-util0 0.3.9-1build4`, `libxcb-shape0 1.15-1ubuntu2`, `libxcb-xkb1 1.15-1ubuntu2`, `libxkbcommon0 1.6.0-1build1`, `libxcb-randr0 1.15-1ubuntu2`, `libxcb-sync1 1.15-1ubuntu2`, `libxcb-xfixes0 1.15-1ubuntu2`, `libxcb-glx0 1.15-1ubuntu2`, `libfontconfig1 2.15.0-1.1ubuntu2`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~4 мин 22 с |
| `BUILD_NATIVE` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256` сверены; `main_xgw.py` из архива побайтно равен кандидату |
| `REPRODUCIBLE` | **PASS** | имена архивов совпали; `cmp` двух архивов — без различий; SHA-256 обеих сборок `e865aabb…`, размер каждой 2 209 904 байт |
| `RELEASE_LAUNCHER` | **PASS** | `xgw/vpn_ui/main_xgw.py` из архива: SHA-256 `762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a`, совпал с кандидатом и закреплённым значением |
| `ARCHIVE_DELTA` | **PASS** | сравнение состава с предыдущим принятым архивом `20e87e85…`: набор членов совпал; изменён ровно один член — `xgw/vpn_ui/main_xgw.py`; его метаданные (тип, права, владелец, группа, `mtime`, ссылка) совпали с прежними; дополнительных изменённых членов нет, различий версий инструментов сборки нет |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **8 passed in 6.36s**, RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 2.56s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 177.04s** (2:57), RC=0; 0 failed/skipped/errors |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui --server-action-focus --asset-handover`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=e865aabb…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`; все шесть групп и `IMPORTS=INSTALLED_PREFIX` — в таблице ниже; код 77 не возникал |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~6 мин 48 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~8,0 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 209 904 | `e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 209 904 | `e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILE=xgw/vpn_ui/main_xgw.py`:
относительно предыдущего архива `20e87e85…` изменился только `xgw/vpn_ui/main_xgw.py`
(его SHA-256 `762a001c…`); остальные члены и их метаданные идентичны. Обе копии новых
архивов (`a-…`, `b-…`), журналы сборки, `.sha256` и `main_xgw.py` сохранены локально для
следующей системной приёмки; первая копия и её `.sha256` переданы гостю на диске только
для чтения.

## Qt из временной установки

| Группа | Платформа | Случаи | Результат |
| --- | --- | --- | --- |
| `PACKED_DEGRADED` | `offscreen` | 4 (known, pending, no-results, invalid-members) | **4/4 PASS** |
| `PACKED_MOUSE_HANDOFF` | `xcb` (Xvfb + dbus) | 3 (same, other, empty) | **3/3 PASS** |
| `PACKED_SERVER_FOCUS` | `offscreen` | 5 сценариев фокуса действий | **5/5 PASS** |
| `PACKED_SERVER_FOCUS_X11` | `xcb` (Xvfb + dbus) | 5 сценариев фокуса действий | **5/5 PASS** |
| `PACKED_ASSET_HANDOVER` | `offscreen` | 4 (map, icon, illustration, missing-icon) | **4/4 PASS** |
| `PACKED_ASSET_HANDOVER_X11` | `xcb` (Xvfb + dbus) | 4 (map, icon, illustration, missing-icon) | **4/4 PASS** |

Дополнительно подтверждены `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
`PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH` (установленные `main_xgw.py`
и манифест совпадают с архивом), `PACKED_SIDEBAR_BYTES=MATCH`; в логе каждой из шести
групп — `IMPORTS=INSTALLED_PREFIX`. Код 77 (блокировка X11) не возникал.

**Проверка `PACKED_ASSET_HANDOVER` / `_X11`:** из установленного префикса вызывается
`xgw gui` (штатный путь CLI/Qt) для четырёх случаев — изменение карты, иконки,
иллюстрации и удаление опциональной иконки:
- при совпадающих байтах первый и повторный запуск поднимают один существующий экземпляр
  (новый не создаётся, `notify_desktop` сообщает о переданном запуске);
- после смены/удаления ресурса отпечаток меняется, новый запуск не перенаправляется в
  старый экземпляр, старый получает замену и **перестаёт слушать сокет**
  (`old.server.isListening()` ложно), новый экземпляр слушает сокет и обрабатывает
  следующий запуск;
- после восстановления байтов ресурса отпечаток возвращается к исходному, новый экземпляр
  заменяется обратно, сокет снова освобождается и принимает следующий запуск (всего пять
  запусков `xgw gui` в каждом случае).

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `sources.sha256`, Linux-архив и
`archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). Сборка выполнялась на хосте из закреплённого `candidate.tar` из
локальных исходников и системных инструментов. `TARGET.log/xml`, `REGRESSION.log/xml`,
`BUILD-CONTRACT.log/xml`, `PACKAGES.log`, `PACKED-GUI.log` и JUnit всех шести групп
сохранены локально; обе копии новых архивов сохранены для следующей системной приёмки.
Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок. Временные диски, seed,
оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `c11f1c86` добавляет проверки поставки Qt-ресурсов из Linux-архива и смену
открытого окна при обновлении ресурсов, не меняя поставляемый код относительно принятого
`82b13240`; относительно предыдущего архива изменён только `vpn_ui/main_xgw.py`
(SHA-256 `762a001c…`). Две нативные сборки под `umask 077` и `022` побайтно совпали:
2 209 904 байт, SHA-256 `e865aabb…`; `ARCHIVE_DELTA` подтвердил единственный изменённый
член `xgw/vpn_ui/main_xgw.py` без изменений метаданных и прочих членов. В одноразовой VM
без сети: `TARGET` 8/8, `REGRESSION` 16/16, `BUILD_CONTRACT` 33/33; `PACKED_GUI=PASS` с
`MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH`,
`PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX`
и группами `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` 5/5,
`PACKED_SERVER_FOCUS_X11` 5/5, `PACKED_ASSET_HANDOVER` 4/4,
`PACKED_ASSET_HANDOVER_X11` 4/4. Одиночный экземпляр при совпадающих байтах, передача
локального сокета после обновления ресурса и повторный запуск после восстановления
подтверждены через штатный протокол Qt; код 77 не возникал. Гость выключен штатно,
принятый образ и входы не изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.
