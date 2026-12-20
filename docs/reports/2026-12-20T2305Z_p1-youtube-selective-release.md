# ThinkCentre · P1 · Linux-архив с YouTube через zapret2 и VPN подписок

Собраны две нативные сборки Linux-архива из кандидата `69111242` под разными `umask`:
они побайтно совпали — **2 212 673 байта**, SHA-256
`128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`
(`BUILD=PASS`, `REPRODUCIBLE=PASS`). Относительно принятого архива FreePool
(`eca15d15…`, 2 211 584 байта) изменились ровно **7** членов, относительно
опубликованного v0.2.0 (`ae5c6b30…`, 2 210 773 байта) — ровно **9**; метаданные
изменённых совпали, остальные 759/757 членов, включая `nfqws2` и `bundle.json`,
идентичны (`ARCHIVE_DELTA_FREEPOOL=PASS`, `ARCHIVE_DELTA_V020=PASS`). Из ресурсов
собранного архива прошли сценарий веб-обновления (**`PACKED_NODE` 15/15**, без
пропусков) и временная установка Qt: `TARGET` **68/68**, `REGRESSION` **16/16**,
`BUILD_CONTRACT` **33/33**, `PACKED_GUI` **46 групп / 135 проверок** (offscreen
**68**, X11 **67**), `IMPORTS=INSTALLED_PREFIX` во всех 46 журналах,
`PACKED_YOUTUBE_BYTES=MATCH FILES=7`; код 77 не возникал. `PIN`, `TOOLCHAIN`,
`BUILD`, `REPRODUCIBLE`, `ARCHIVE_DELTA_*`, `PACKED_NODE`, `TARGET`, `REGRESSION`,
`BUILD_CONTRACT`, `PACKED_GUI`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — **PASS**;
рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-youtube-selective-release-2026-12-20-69111242` |
| SHA ТЗ (коммит публикации карточки и бандла) | `3062146cd63728c76048b033e848106c7cd2a912` |
| Отчёт и ТЗ интерфейса | отчёт `f61cb569c653bb3701044bdc99e975ea82eadab2` (`2026-12-20T2210Z_p2-youtube-selective-ui.md`); ТЗ `6ee206be2d8fbdfbfa924566787448ec450b80a6` — оба входят в историю ТЗ |
| Кандидат | `6911124241835b31c2b8ce22f156f4b217a1a977` |
| Родитель и предок бандла | `c4e8f76e3e536b2b32fd5c73147cced8ee62f3c3` — совпал (`candidate^`); принятый код интерфейса |
| Ветка бандла | `refs/heads/codex/youtube-selective-release-20261220` — `list-heads` = кандидат |
| SHA-256 бандла | `f8491187ce9f97542d26428e29abc4b87ab7e16fe9c8be29f123ba969b760a68` — `sha256sum --strict -c` OK, `bundle verify` OK, `FETCH_HEAD` = кандидат |
| SHA-256 candidate.tar | `ede420bca5a56a11c922581f1926867d7c370d6f63d88936a588db3e6b933e3d`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (SHA-256 списка `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`) |
| Архив FreePool | `0a0d892f9feab1a628d5982aa1677cfb23a038fb`, SHA-256 `eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`, 2 211 584 байта |
| Архив v0.2.0 | `30bff0adb238e87b833bdc267fc7cb5741235d5e`, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| Новые сборки | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 212 673 байта**, SHA-256 `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`; сборки `a` (`umask 077`) и `b` (`umask 022`) совпали (`cmp`); `.sha256` сверены |
| Изменённые члены против FreePool (7) | `src/xgw/gui/operations.py`, `src/xgw/gui/zapret2.py`, `src/xgw/ui/zapret2.css`, `src/xgw/ui/zapret2.html`, `src/xgw/ui/zapret2.js`, `src/xgw/watch/zapret2_control.py`, `src/xgw/watch/zapret2_management.py`; их SHA-256 совпали с закреплёнными в карточке |
| Дополнительно против v0.2.0 (2) | `vpn_ui/xgw/catalog.py` (`21c6f3f9…`), `vpn_ui/xgw/sidebar.py` (`09eab1c2…`); всего 9 отличий |
| Неизменные члены | `nfqws2` — SHA-256 `446674549919979c296f6cc6dbb513c810b93442399d4817820672bfb624ad1d`, 242 200 байт; `bundle.json` — SHA-256 `cdda1a17377cd2a5a4589bd59a84e603731bf50143dbc089a1c1aeb4c0e3bb30`, 2 455 байт; у изменённых членов совпали тип, права, uid/gid, mtime и ссылка |
| Тулчейн | cc `13.3.0-6ubuntu2~24.04.2`, gcc-13 той же версии; libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`; make 4.3; pkg-config 1.8.1; Lua 5.4.6; libnetfilter_queue 1.0.5; libnfnetlink 1.0.2; libmnl 1.0.5; libcap 2.66; zlib 1.3; Node.js `v24.22.3` |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены; создан overlay `trial.qcow2` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`docs/helpers/noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| Версии гостя | Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id` `00ff5ac8-89a4-4af2-b35a-11f9e2f0a1af` |
| Окно VM | запуск QEMU 22:37:13Z, старт гостя 22:38:58Z, `POWEROFF_REQUEST` 22:59:02Z, выход QEMU 22:59:17Z |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `report` (`f61cb569`) — предок ТЗ, `ui_task` (`6ee206be`) — предок отчёта, `freepool` (`0a0d892f`) — предок родителя; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = `c4e8f76e`; изменены 2 файла, SHA-256 списка совпал; SHA-256 9 модулей из кандидата совпали с закреплёнными; `candidate.tar` (`ede420bc…`) и `sources.sha256` сверены; кеш Qt и принятый qcow2 сверены; `noble_qt_image overlay` создал `trial.qcow2` |
| `TOOLCHAIN` | **PASS** | до сборки подтверждены cc/gcc-13 `13.3.0-6ubuntu2~24.04.2`, libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`, make 4.3, pkg-config 1.8.1, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; посторонние пакеты не менялись |
| `BUILD` | **PASS** | две сборки в чистых каталогах `packaging/build_release.py --output dist` под `umask 077` и `umask 022`; каждая создала по одному архиву; собственные `.sha256` сверены; архивы `a` и `b` побайтно совпали (`cmp`); `NFQWS2` и `bundle.json` в обоих архивах совпали с эталонами |
| `REPRODUCIBLE` | **PASS** | SHA-256 сборок `a` и `b` равны `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`; размер обеих — 2 212 673 байта |
| `ARCHIVE_DELTA_FREEPOOL` | **PASS** | относительно `eca15d15…` изменились ровно 7 членов (`src/xgw/gui/operations.py`, `gui/zapret2.py`, `ui/zapret2.css`, `ui/zapret2.html`, `ui/zapret2.js`, `watch/zapret2_control.py`, `watch/zapret2_management.py`); остальные 759 членов идентичны, метаданные изменённых совпали |
| `ARCHIVE_DELTA_V020` | **PASS** | относительно `ae5c6b30…` изменились ровно 9 членов (те же 7 + `vpn_ui/xgw/catalog.py`, `vpn_ui/xgw/sidebar.py`); остальные 757 членов идентичны; `nfqws2`, `bundle.json` и метаданные не изменились |
| `PACKED_NODE` | **PASS** | из ресурсов собранного архива: `node --test tests/test_zapret2_web_refresh.cjs` — **15 tests, 15 pass, 0 fail, 0 skipped** (494,05 мс), Node.js `v24.22.3`, `PACKED_NODE RC=0`; сценарий использует только распакованные из архива `zapret2.html/js/css` и `app.css`, а не исходный checkout |
| `TARGET` | **PASS** | `tests/test_release_archive_gui.py`: **68 passed, 0 failed, 0 skipped** (15,09 с), RC=0; все 7 новых модулей и их искажения покрыты |
| `REGRESSION` | **PASS** | `tests/test_gui_dashboard_prefix.py` + `tests/test_noble_vm_shutdown.py`: **16 passed, 0 failed, 0 skipped** (5,55 с), RC=0 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed, 0 failed, 0 skipped** (239,46 с / 3:59), RC=0 |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui` с 13 прежними флагами и `--youtube-selective`: RC=0, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=12868960…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_YOUTUBE_BYTES=MATCH FILES=7`; 46 групп, **135 проверок** (offscreen **68**, X11 **67**), 0 failed/errors/skipped; `IMPORTS=INSTALLED_PREFIX` во всех 46 журналах; код 77 не возникал; новые группы `PACKED_YOUTUBE_PRIMARY` (offscreen/X11), `PACKED_YOUTUBE_PRESETS` (offscreen/X11), `PACKED_YOUTUBE_PREVIEW` (offscreen/X11, темы dark/light) — PASS; байты `PACKED_WINDOW/LAUNCHER/GUI_MANIFEST/SIDEBAR/CATALOG/LOCATIONS` — MATCH; длительность ≈873,3 с (14:33) от `ARCHIVE=PASS` до `PACKED_GUI=PASS` |
| `ENVIRONMENT` | **PASS** | `noble_vm_baseline.sh`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; `noble_qt_environment.sh` до и после совпал с `unit-qt-environment.txt`; `sources.sha256` и `archive.sha256` сверены до и после; `/opt/xgw` и `/usr/local/bin/xgw` отсутствуют |
| `CLEANUP` | **PASS** | перед выключением: XGW не установлен, юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `release_archive_gui`, `pytest`, `test_vpn_ui*`, `test_release_archive_gui*`, `test_zapret2*`, `test_gui_qt*` — по 0; временных каталогов прогона `0`; рабочий каталог гостя удалён (`WORKDIR_REMOVED=1`) |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 1,85 %, fragmented 18,82 %, end offset 399 179 776); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈13,7 с; кеш Qt, принятый образ, архив и входы после выключения сверены |
| `APPLY` | **SKIPPED** | рабочие службы, systemd, установка, маршруты, настройки и шлюз не менялись; реальные сайты, API шлюза, подписки и обработчики пакетов не запускались; проверка только на фикстурах и локальной временной установке |

## Две нативные сборки и состав архива

Обе сборки выполнены из чистых распаковок `candidate.tar` в разных каталогах под
`umask 077` и `umask 022`; `packaging/build_release.py` в каждом случае создал ровно
один архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, его `.sha256` сверен, а `cmp`
подтвердил побайтное совпадение. Размер нового архива — **2 212 673 байта**
(+1 089 байт к FreePool, +1 900 байт к v0.2.0), SHA-256
`128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`.

Сверка tar-снимков (тип, режим, uid/gid, mtime, ссылка и SHA-256 содержимого каждого
члена) показала: против FreePool изменились ровно 7 членов, против v0.2.0 — ровно 9;
все остальные члены, включая `xgw/zapret2/1.0.9/nfqws2` (`44667454…`, 242 200 байт) и
`xgw/zapret2/1.0.9/bundle.json` (`cdda1a17…`, 2 455 байт), совпали, а у изменённых
членов метаданные не изменились. Девять извлечённых из архива изменённых/затронутых
модулей и `app.js` побайтно равны кандидату и закреплённым SHA-256; именно они
использованы в `PACKED_GUI` и `PACKED_NODE`.

## Qt из временной установки: 46 групп и 135 проверок

`PACKED_GUI` устанавливал собранный архив во временный префикс под root гостя и
запускал проверки через установленные из архива модули; `IMPORTS=INSTALLED_PREFIX`
подтверждён во всех 46 журналах, `PACKED_YOUTUBE_BYTES=MATCH FILES=7` — семь
YouTube-модулей из архива равны установленным. Группы прежних 40 сценариев (включая
`PACKED_FREEPOOL_REPLY`) дали 64 offscreen + 63 X11; новые
`PACKED_YOUTUBE_PRIMARY` (1+1), `PACKED_YOUTUBE_PRESETS` (1+1) и
`PACKED_YOUTUBE_PREVIEW` (2+2, темы dark/light) добавили 4+4. Итого **68 offscreen +
67 X11 = 135**, без пропусков, ошибок и отказов; код 77 не возникал.

Новые группы подтвердили на установленном из архива коде: первичная кнопка
«YouTube через zapret2 + VPN» и отдельные действия «весь шлюз без VPN» только после
раскрытия; после подтверждения — один `zapret2/mode` с `mode=selective` и актуальным
`expected`; отмена и смена ревизии в диалоге запросов не отправляют; смешанный набор
доменов получает общую подпись и не выдаётся за YouTube; пресеты меняют только
черновик; обновление открытой встроенной страницы сохраняет её состояние. Проверки
интерфейса выполнены на фикстурах, без обращений к рабочему шлюзу; это не проверка
воспроизведения видео.

## Изоляция, сохранность и выключение

Гость запущен из дочернего overlay принятого кеша Qt с `-nic none` (только `lo`);
диск входов (`candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, собранный
архив и `archive.sha256`) подключён `readonly=on` и смонтирован `ro,noatime`;
`sources.sha256` и `archive.sha256` сверялись до и после. Принятый qcow2 и кеш Qt до
и после не изменились; `qemu-img check` — 0 ошибок. После штатного выключения
временные диски, seed, overlay и pin-каталог удалены; обе совпавшие сборки с
контрольными суммами, журналы и JUnit сохранены локально для следующей системной
репетиции. Рабочий шлюз не изменялся — **`APPLY=SKIPPED`**.

## Вывод

Обе нативные сборки архива `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` совпали
(2 212 673 байта, SHA-256 `12868960…`); отличия от FreePool (7 членов) и v0.2.0
(9 членов) — ровно ожидаемые, метаданные и остальные члены сохранены. Ресурсы
собранного архива прошли `PACKED_NODE` 15/15, `TARGET` 68/68, `REGRESSION` 16/16,
`BUILD_CONTRACT` 33/33 и `PACKED_GUI` 46 групп / 135 проверок (68 offscreen + 67 X11,
`IMPORTS=INSTALLED_PREFIX` во всех 46); `PIN`, `TOOLCHAIN`, `BUILD`, `REPRODUCIBLE`,
`ARCHIVE_DELTA_*`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS; **`APPLY=SKIPPED`**.
Итог — **`PASS`**. Следующий этап — отдельное ТЗ на репетицию установки и отката
объединённого архива в VM; допуск рабочего шлюза по `SYSTEMD_RELOAD_PENDING` остаётся
открытым.
