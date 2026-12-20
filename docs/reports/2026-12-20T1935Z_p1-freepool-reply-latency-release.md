# ThinkCentre · P1 · Linux-архив с отвечающими серверами FreePool

Собраны два нативных Linux-архива из закреплённого кандидата `0a0d892f` под разными
`umask`: обе сборки побайтно совпали — **2 211 584 байт**, SHA-256
`eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd` (`BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`). Сравнение состава с принятым
архивом v0.2.0 (`30bff0ad`, SHA-256 `ae5c6b30…`) показало ровно два изменённых члена в
ожидаемом порядке: `xgw/vpn_ui/xgw/catalog.py` (SHA-256 `76528cad…` → `21c6f3f9…`,
6 221 → 7 080 байт) и `xgw/vpn_ui/xgw/sidebar.py` (`6f196824…` → `09eab1c2…`,
43 742 → 46 180 байт). Метаданные обоих членов (тип, права `0644`, `uid/gid 0`,
`mtime 0`, ссылка пустая) совпали; остальные 764 члена, включая `xgw/zapret2/1.0.9/nfqws2`
(SHA-256 `44667454…`, 242 200 байт) и `xgw/zapret2/1.0.9/bundle.json`, не изменились
(`ARCHIVE_DELTA=PASS`, `RELEASE_GUI_MODULES=PASS`). Код `catalog.py` и `sidebar.py` в архиве
побайтно равен кандидату и закреплённым SHA-256; поставляемые файлы относительно принятого
кода Qt `870080b6` не менялись. Тулчейн сборки совпал с закреплённым: cc
`13.3.0-6ubuntu2~24.04.2`, libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`.

В одноразовой Noble VM без сети из временной установки архива проверены: **`TARGET`
63/63** (6,94 с), **`REGRESSION` 16/16** (7,51 с), **`BUILD_CONTRACT`
33/33** (234,20 с (3:54)) и **`PACKED_GUI=PASS`**: `ARCHIVE=PASS`, `MANIFEST=MATCH
FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`,
`PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_CATALOG_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`,
`PACKED_WINDOW_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` во всех 40 группах; всего
**127 проверок** (offscreen — **64**, X11 — **63**), счётчики каждого JUnit совпали с
ожидаемыми. Новые группы: **`PACKED_FREEPOOL_REPLY` 1/1** и
**`PACKED_FREEPOOL_REPLY_X11` 1/1**; в логах обеих — `IMPORTS=INSTALLED_PREFIX`. Все прежние
38 групп также прошли. Код 77 не возникал. `PIN`, `TOOLCHAIN`, `BUILD`, `ARCHIVE_DELTA`,
`TARGET`, `REGRESSION`, `BUILD_CONTRACT`, `PACKED_GUI`, `ENVIRONMENT`, `CLEANUP`,
`SHUTDOWN`, `IMAGE`, `PACKAGES` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-reply-latency-release-2026-12-20-0a0d892f` |
| SHA ТЗ (коммит публикации карточки) | `cf09508c3622690c1f66d08f5328f7fa1b3e7c02` |
| Отчёт приёмки Qt | `2ddee460f66cc02f27880071f546414ab8189253` — `2026-12-20T1850Z_p2-freepool-reply-latency.md`, входит в историю ТЗ |
| ТЗ приёмки Qt | `802ff0600791eb9d7e83eeb85d9876b4d3a0907e` |
| Принятый код Qt, родитель и предок бандла | `870080b652dd508b7a074f07496a5fb94d5dea8b` — совпал (`candidate^`) |
| Кандидат проверки архива | `0a0d892f9feab1a628d5982aa1677cfb23a038fb` |
| Ветка бандла | `refs/heads/codex/freepool-reply-latency-release-20261220` — `list-heads` = кандидат |
| SHA-256 бандла | `e5ee8edfd94f343121c8c410e11824b9a4621463869b31d6bac3dc42dd0902fb` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `199923c932149225f9c659b01a48edd21fe12f16542885bad7c4361e35a9ca00`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` |
| SHA-256 sources.sha256 / archive.sha256 | `6c2355759bca37859003fc6cbb51a21e64b5c241eaaabb6b0ab9086d3a97cf03` / `2943fd8dcde73ddf114b440f299252c2ef23bb2d3b2f05aad9df58d6be6d7034` |
| SHA-256 `unit-qt-environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` (38 805 байт) |
| Принятый архив v0.2.0 (ревизия / SHA-256 / размер) | `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` / 2 210 773 байта |
| Обе новые сборки Linux-архива | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 211 584 байт**, SHA-256 `eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`; `cmp` совпал; `.sha256` сверен |
| SHA-256 `vpn_ui/xgw/catalog.py` (кандидат и архив) | `21c6f3f9849363cd0d6bfbb5d0c42f5b942077d509024a50fcac98d13aa7f818`; 7 080 байт |
| SHA-256 `vpn_ui/xgw/sidebar.py` (кандидат и архив) | `09eab1c29cb64512dec4b1da98f006f9d37f6fb055a8f8e41da12fbd416c3cec`; 46 180 байт |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| SHA-256 кеша Qt / инвентаря Qt / записи кеша | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены в PIN и повторно после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`docs/helpers/noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, cc `13.3.0-6ubuntu2~24.04.2`, libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`, make 4.3, pkg-config 1.8.1, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2, Xvfb `2:21.1.12-1ubuntu1.9`, dbus-x11 `1.14.10-4ubuntu4.2`; `boot_id` `b1ec4df0-fcc9-4e13-8972-4dc85a35e1a4` |
| Окно VM | запуск QEMU 19:12:38Z, старт гостя 19:14:19Z, `POWEROFF_REQUEST` 19:31:30Z, выход QEMU 19:31:40Z; всего 19 мин 02 с |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `release`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены 2 файла; SHA-256 `candidate.tar`, `catalog.py`, `sidebar.py`, `sources.sha256` и кеша Qt сверены; `noble_qt_image overlay` создал одноразовый `trial.qcow2` от принятого образа через кеш Qt (`TRIAL.json`) |
| `TOOLCHAIN` | **PASS** | до сборок подтверждены cc `13.3.0-6ubuntu2~24.04.2`, libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`, make 4.3, pkg-config 1.8.1, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; расхождений с закреплённым тулчейном нет |
| `BUILD` | **PASS** | две сборки из чистых каталогов `packaging/build_release.py` под `umask 077` и `umask 022`; каждая создала по одному архиву; собственные `.sha256` сверены; `catalog.py` и `sidebar.py` из архива побайтно равны кандидату и закреплённым SHA-256 |
| `ARCHIVE_DELTA` | **PASS** | относительно принятого v0.2.0 `ae5c6b30…` изменились ровно два члена в порядке `xgw/vpn_ui/xgw/catalog.py`, `xgw/vpn_ui/xgw/sidebar.py`; метаданные совпали; остальные 764 члена, включая `nfqws2` и `bundle.json`, идентичны |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **63 passed in 6,94s**, RC=0 |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` (12) + `tests/test_noble_vm_shutdown.py` (4): **16 passed in 7,51s**, RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed in 234,20 с (3:54)**, RC=0; 0 failed/errors/skipped |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui` с прежними 12 флагами и новым `--freepool-reply-latency`: **RC=0**, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_LAUNCHER_BYTES=MATCH PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_CATALOG_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH`, `PACKED_WINDOW_BYTES=MATCH`; все 40 групп и `IMPORTS=INSTALLED_PREFIX` — в таблице ниже; 127 проверок (offscreen 64, X11 63); код 77 не возникал; длительность ≈717,5 с (11:58) от `ARCHIVE=PASS` до `PACKED_GUI=PASS` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; гость без сети (`-nic none`, только `lo`), входы (`candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, Linux-архив, `archive.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,noatime`); `qemu-img check` — 0 ошибок (1,83 % allocated, 19,06 % fragmented, 0 сжатых кластеров, end offset 393 740 288); принятый образ не изменялся |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh`: `KERNEL_CVE/USN`, `PYTHON_MINIMAL`, `PYTHON_STDLIB`, `SQLITE` — `MEETS`, `RUNTIME=PASS`; зависимости сборки и Qt найдены |
| `ENVIRONMENT` | **PASS** | инвентарь окружения до и после тестов побайтно равен входному `unit-qt-environment.txt` (`cac36309…`, 38 805 байт); SHA-256 входов в госте до и после — OK; пакеты и venv не обновлялись |
| `CLEANUP` | **PASS** | перед выключением: установленных файлов XGW нет (`XGW_OPT_PRESENT=0`, `XGW_BIN_PRESENT=0`), юнитов XGW `0`; оставшихся процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `release_archive_gui`, `pytest`, `test_vpn_ui*`, `test_release_archive_gui*` — по `0`; временных каталогов прогона `0`, рабочий каталог гостя удалён (`WORKDIR_REMOVED=1`) |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` 19:31:30Z до `reboot: Power down` ≈10,6 с; QEMU завершился в пределах 480 с; кеш Qt, принятый образ, принятый архив и входы после выключения сверены — OK |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Две нативные сборки и состав архива

| Сборка | `umask` | Архив | Размер, байт | SHA-256 | Результат |
| --- | --- | --- | --- | --- | --- |
| `a` | `077` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 211 584 | `eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd` | **PASS** |
| `b` | `022` | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 211 584 | `eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd` | **PASS** |

`cmp` архивов — без различий. `ARCHIVE_DELTA=PASS FILES=xgw/vpn_ui/xgw/catalog.py,xgw/vpn_ui/xgw/sidebar.py`:
относительно принятого v0.2.0 архива `ae5c6b30…` (2 210 773 байта) новый архив
(`eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`, 2 211 584 байт, +811 байт) отличается ровно
двумя членами; метаданные (тип, права `0644`, `uid/gid 0`, `mtime 0`, пустая ссылка) у обоих
совпали. Остальные 764 члена, включая `xgw/zapret2/1.0.9/nfqws2` (SHA-256 `44667454…`,
242 200 байт) и `xgw/zapret2/1.0.9/bundle.json`, идентичны; дополнительных изменённых
членов и различий версий инструментов сборки нет. Обе копии новых архивов (`a`, `b`),
их `.sha256`, журналы сборки, `catalog.py` и `sidebar.py` сохранены локально для следующей
системной приёмки от фактической рабочей базы `1914cda3`; первая копия и её `.sha256`
переданы гостю на диске только для чтения.

## Qt из временной установки

Все 40 групп — `PASS`, суммарно **127 проверок**: offscreen **64**, X11 **63**; счётчики
каждого JUnit совпали с ожидаемыми, `IMPORTS=INSTALLED_PREFIX` подтверждён в каждой группе,
включая обе новые (`PACKED_FREEPOOL_REPLY` и `PACKED_FREEPOOL_REPLY_X11`). Для X11
использовались `xvfb-run` + `dbus-run-session`; код 77 не возникал.

| Группа | Платформа | Случаи | JUnit | Результат |
| --- | --- | --- | --- | --- |
| `PACKED_DEGRADED` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_MOUSE_HANDOFF` | `xcb` | 3 | 3 | **3/3 PASS** |
| `PACKED_SERVER_FOCUS` | `offscreen` | 5 | 5 | **5/5 PASS** |
| `PACKED_SERVER_FOCUS_X11` | `xcb` | 5 | 5 | **5/5 PASS** |
| `PACKED_ASSET_HANDOVER` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_ASSET_HANDOVER_X11` | `xcb` | 4 | 4 | **4/4 PASS** |
| `PACKED_COMPACT_FOCUS` | `offscreen` | 6 | 6 | **6/6 PASS** |
| `PACKED_COMPACT_FOCUS_X11` | `xcb` | 6 | 6 | **6/6 PASS** |
| `PACKED_RECENT_MAP` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_RECENT_MAP_X11` | `xcb` | 4 | 4 | **4/4 PASS** |
| `PACKED_SOURCE_REFRESH` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_SOURCE_REFRESH_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_SOURCE_STRUCTURE` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_SOURCE_STRUCTURE_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_HEADING` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_HEADING_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_EXPANSION` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_EXPANSION_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_DEFAULTS` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_LOCATION_SCROLL` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_LOCATION_SCROLL_X11` | `xcb` | 3 | 3 | **3/3 PASS** |
| `PACKED_LOCATION_SCROLL_FALLBACK` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_LOCATION_SCROLL_FALLBACK_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_SEARCH_SHORTCUT` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_SHORTCUT_X11` | `xcb` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_ESCAPE` | `offscreen` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_ESCAPE_X11` | `xcb` | 3 | 3 | **3/3 PASS** |
| `PACKED_SEARCH_RESULTS_FOCUS` | `offscreen` | 6 | 6 | **6/6 PASS** |
| `PACKED_SEARCH_RESULTS_FOCUS_X11` | `xcb` | 6 | 6 | **6/6 PASS** |
| `PACKED_SEARCH_RETURN_FOCUS` | `offscreen` | 5 | 5 | **5/5 PASS** |
| `PACKED_SEARCH_RETURN_FOCUS_X11` | `xcb` | 5 | 5 | **5/5 PASS** |
| `PACKED_SEARCH_UNFILTERED` | `offscreen` | 2 | 2 | **2/2 PASS** |
| `PACKED_SEARCH_UNFILTERED_X11` | `xcb` | 2 | 2 | **2/2 PASS** |
| `PACKED_SEARCH_EMPTY_REFRESH` | `offscreen` | 4 | 4 | **4/4 PASS** |
| `PACKED_SEARCH_EMPTY_REFRESH_X11` | `xcb` | 4 | 4 | **4/4 PASS** |
| `PACKED_FREEPOOL_REPLY` | `offscreen` | 1 | 1 | **1/1 PASS** |
| `PACKED_FREEPOOL_REPLY_X11` | `xcb` | 1 | 1 | **1/1 PASS** |

Итого: **40 групп**, **127 проверок** (offscreen **64**, X11 **63**); все — **PASS**; `IMPORTS=INSTALLED_PREFIX` подтверждён в каждой группе; код 77 не возникал.

## Изоляция, сохранность и выключение

- Гость запущен с `-nic none`; единственный интерфейс — `lo`; `systemd-detect-virt --vm`
  подтвердил VM; входы смонтированы `ro,noatime`; `/opt/xgw` и `/usr/local/bin/xgw`
  отсутствуют; установка XGW не выполнялась.
- Инвентарь окружения до и после тестов побайтно совпал с закреплённым; пакеты и
  виртуальное окружение не менялись. SHA-256 `candidate.tar`, `sources.sha256` и
  `archive.sha256` в госте до/после — OK; принятый образ, кеш Qt, запись кеша и принятый
  архив v0.2.0 после выключения — OK; принятый исходный `qcow2` не менялся.
- Выключение штатное: `POWEROFF_RC=0`, `reboot: Power down` в журнале, QEMU завершился с
  RC=0; `qemu-img check` — 0 ошибок; помощник выключения — `state=PASS`, `reasons=[]`,
  `guest_power_down=true`, дисковых ошибок до/после 0/0. Временные диски, seed, оверлей и
  каталог закрепления на хосте удалены после сбора доказательств; гостевой рабочий каталог
  удалён (`WORKDIR_REMOVED=1`).
- Рабочий шлюз приёмкой не настраивался и не перезапускался; контрольные суммы его
  конфигурационных файлов и снимок служб до и после совпали, перезапусков нет. Итог —
  **`APPLY=SKIPPED`**.

## Вывод

Кандидат `0a0d892f` не меняет поставляемые файлы относительно принятого кода Qt `870080b6`
и добавляет только помощник и тесты проверки архива. Две нативные сборки на принятом
тулчейне побайтно совпали (`eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`, 2 211 584 байт) и отличаются от
принятого v0.2.0 архива ровно двумя ожидаемыми членами — `catalog.py` и `sidebar.py`; все
остальные 764 члена, включая `nfqws2` и `bundle.json`, идентичны. Во временной установке
прошли `TARGET` 63/63, `REGRESSION` 16/16, `BUILD_CONTRACT` 33/33 и все 40 групп Qt
(`PACKED_GUI=PASS`, 127 проверок: 64 offscreen + 63 X11, включая новые
`PACKED_FREEPOOL_REPLY` 1/1 и `PACKED_FREEPOOL_REPLY_X11` 1/1); маркеры
`PACKED_CATALOG_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH` и `IMPORTS=INSTALLED_PREFIX`
подтверждены. VM выключена штатно, её образ и входы не изменились, рабочий шлюз не затронут.
Обе совпавшие сборки и контрольная сумма сохранены для системной репетиции установки и
отката от рабочей базы `1914cda3`; рабочее обновление не выполнялось. Незавершённых фаз и
причин блокировки нет. Итог — **`PASS`**; `PIN`, `TOOLCHAIN`, `BUILD`, `ARCHIVE_DELTA`,
`TARGET`, `REGRESSION`, `BUILD_CONTRACT`, `PACKED_GUI`, `ENVIRONMENT`, `SHUTDOWN` — **PASS**,
`APPLY=SKIPPED`.
