# ThinkCentre · P1 · Linux-архив с единым снимком SQLite для панели

Собраны две нативные сборки Linux-архива из кандидата `a25e235f`: они побайтно
совпали — **2 212 910 байт**, SHA-256
`7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`
(`BUILD=PASS`, `REPRODUCIBLE=PASS`). Относительно принятого архива YouTube с VPN
и FreePool (`12868960…`, 2 212 673 байта) изменились ровно **2** члена
(`panel.py`, `panel_netcheck.py`), относительно опубликованного v0.2.0
(`ae5c6b30…`, 2 210 773 байта) — ровно **11**; метаданные и остальные члены
совпали, включая `nfqws2` и `bundle.json`
(`ARCHIVE_DELTA_COMBINED=PASS`, `ARCHIVE_DELTA_V020=PASS`). Из ресурсов архива
прошли `PACKED_NODE` **15/15**, временная установка панели **`PACKED_PANEL`
18/18** (`IMPORTS=INSTALLED_PREFIX`, 12 `test_panel` + 6 `test_netcheck`) и
`PACKED_GUI` **46 групп / 135 проверок** (offscreen **68**, X11 **67**, без
пропусков, ошибок и отказов; код 77 не возникал). Вспомогательные фазы:
`TARGET` **18/18**, `REGRESSION` **84/84** (68 + 12 + 4), `BUILD_CONTRACT`
**33/33**, `OFFLINE_GUEST=PASS`, `ENVIRONMENT=PASS`, `CLEANUP=PASS`,
`SHUTDOWN=PASS`. Итог проверки — **PASS**; установка на рабочий шлюз, слияние,
тег, выпуск и замена прежних архивов не выполнялись (`APPLY=SKIPPED`); допуск
рабочего шлюза по `SYSTEMD_RELOAD_PENDING` остаётся открытым.

| Поле | Закреплённое значение |
| --- | --- |
| ID / UID запуска | `p1-panel-snapshot-archive-2026-12-21-a25e235f`; хост-процесс — UID 1000; проверки в госте — `ubuntu` (`EUID != 0`) |
| SHA ТЗ (коммит карточки и бандла) | `c3b551e497cf6ebfaadbff23b708bcfb308ee2b3` |
| Отчёт и ТЗ единого снимка | отчёт `0bf9e7be5b470ce5f0cf501d8bae0ec7327dcc84` (`2026-12-21T0905Z_p2-panel-state-single-snapshot.md`, SHA-256 `d6e774f4af8cce19fdf426e1b3dc8c9dedcfc91c3479d0d1f86c612d8f5bc0e5`); ТЗ `287d69da01f5ead785e78e77f3c0bc05c09d073d` |
| Отчёт и ТЗ архива сравнения | `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` (`2026-12-20T2305Z_p1-youtube-selective-release.md`) и `3062146cd63728c76048b033e848106c7cd2a912` |
| Кандидат | `a25e235f6ffe66ff9d935928684194a5c3382c75` |
| Принятый код панели, родитель и предок бандла | `75e1cafc06902033b6fc6adad28c3c82676d4881` — совпал (`candidate^`) |
| Ref бандла | `refs/heads/codex/panel-snapshot-archive-20261221` |
| SHA-256 бандла | `73a927e54076358bae5ae1a2f6f91e0cee9c7b0f2fc3063a5a13fe5c4318648d` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `06f72060c07b2f1d0d14b5fdf1cf1fff3b96ce2c18d001d9b68b2288b7ecb974`; изменены 2 файла: `docs/helpers/release_archive_panel.py` и `tests/test_release_archive_panel.py`; SHA-256 списка `233da86851ea10fb693dde1c3af75d59023b255bdbd713218fbb66eb48909da1` |
| Новый код проверки | `release_archive_panel.py` SHA-256 `fb057e33a06e5249db9665d98314b799e8c3cbc02254bbce313dc5c2f6bd5000`; `test_release_archive_panel.py` SHA-256 `3bfb4afc8c24c83fcac79d151d532a4a85c37870b81c8bdf6bec5b327d8526a3` |
| Принятый архив YouTube+VPN+FreePool | коммит `6911124241835b31c2b8ce22f156f4b217a1a977`, SHA-256 `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`, **2 212 673 байта**; сверен до сборки |
| Архив v0.2.0 | коммит `30bff0adb238e87b833bdc267fc7cb5741235d5e`, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, **2 210 773 байта**; сверен до сборки |
| Новые сборки | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 212 910 байт**, SHA-256 `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`; сборки `a` (`umask 077`) и `b` (`umask 022`) совпали (`cmp`), их `.sha256` сверены |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены до/после; создан overlay `trial.qcow2` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| SHA-256 JUnit | `TARGET.xml` `60a4eb0b2bad805599c7016dc104b8e7aece0ffb28a82229ae5e5dca74be99bb`; `REGRESSION.xml` `faf40f576d560a58c741fb6ea33c3938c62c18949439f3cde1e0f86335d41f23`; `BUILD-CONTRACT.xml` `7dd59afaaf95c34d28f0c2b19d5280f4555d909c205259cf185600541d0e837c`; `PACKED_PANEL.xml` `6816c90429ffffc368100c05cdab6d6047cb6bddeebb21226c44a99aabc8dd33` |
| Сводные SHA-256 JUnit | `logs/JUNIT.sha256` (50 XML: 4 основных + 46 `PACKED_GUI`) — `c1758fae5903fda92fef1e6a6ca46fac4ed31342a6fd1aadcb837201331dc7df`; манифест 46 XML `PACKED_GUI` — `0776e85767582422eb23cb183cfef75836a08444253e0b2f9e7bc9b83c66c708` |
| SHA-256 журналов | `PACKED-PANEL.log` `9110015fca2356f427741e932a5909840b46179f791db3a5065c07febf6a9a66`; `packed-panel/PACKED_PANEL.log` `70ed5eb8c9740b3f9777b4a66aa65aa2ecfcb41b368680b8eee85906595b5118`; `PACKED-GUI.log` `d2d373da549f4543ef3a886cd96b8f05b74accfb9bd12b694a1c200a4773e750` |
| SHA-256 последовательного журнала VM | `585e05c657cab77cebac96ab41459e400a6cc72a275b085320ea0b43fbf6130d` |
| Тулчейн | cc/gcc-13 `13.3.0-6ubuntu2~24.04.2`; libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`; make 4.3; pkg-config 1.8.1; Lua 5.4.6; libnetfilter_queue 1.0.5; libnfnetlink 1.0.2; libmnl 1.0.5; libcap 2.66; zlib 1.3; Node.js `v24.22.3` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Node.js v24.22.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` `25fbc1ec-1511-4b44-9c66-d6a5fb053f3f` |
| Окно VM | запуск QEMU 09:38:51Z, старт гостя 09:40:01Z, `GUEST_CHECK_DONE` 09:53:34Z, `POWEROFF_REQUEST` 09:53:35Z, выход QEMU 09:53:41Z; всего 14 мин 50 с |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт R2 единого снимка (`0bf9e7be…`) и его отчёт (`d6e774f4…`) в истории; `snapshot_task` (`287d69da…`) — предок отчёта; принятый архив (`69111242…`) — предок родителя; отчёт сравнения (`3836f890…`) — предок ТЗ, его ТЗ `3062146c…` — предок отчёта; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `75e1cafc…`; изменены ровно два файла, SHA-256 списка совпал; SHA-256 11 модулей из кандидата совпали с закреплёнными; `candidate.tar` и `sources.sha256` сверены; `nfqws2` и `bundle.json` сверены; кеш Qt и принятый qcow2 сверены; `noble_qt_image overlay` создал `trial.qcow2` |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0adb238e87b833bdc267fc7cb5741235d5e`; `TARGET_HEADS=CHANGED` не требовался |
| `TOOLCHAIN` | **PASS** | до сборки подтверждены cc/gcc-13 `13.3.0-6ubuntu2~24.04.2`, libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`, make 4.3, pkg-config 1.8.1, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; версии пакетов не менялись |
| `BUILD` | **PASS** | две сборки из чистых распаковок `candidate.tar` под `umask 077` и `umask 022`; `packaging/build_release.py --output dist`; каждая создала один архив и `.sha256`, контрольные суммы сверены; архивы `a` и `b` побайтно совпали (`cmp`); SHA-256 11 извлечённых модулей и `app.js` равны кандидату и закреплённым |
| `REPRODUCIBLE` | **PASS** | SHA-256 сборок `a` и `b` равны `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`; размер обеих — 2 212 910 байт |
| `ARCHIVE_DELTA_COMBINED` | **PASS** | относительно `12868960…` изменились ровно 2 члена: `xgw/src/xgw/watch/panel.py` и `xgw/src/xgw/watch/panel_netcheck.py`; остальные 764 члена идентичны; тип, права, uid/gid, mtime и ссылка изменённых совпали |
| `ARCHIVE_DELTA_V020` | **PASS** | относительно `ae5c6b30…` изменились ровно 11 членов: `src/xgw/gui/operations.py`, `gui/zapret2.py`, `ui/zapret2.css`, `ui/zapret2.html`, `ui/zapret2.js`, `watch/panel.py`, `watch/panel_netcheck.py`, `watch/zapret2_control.py`, `watch/zapret2_management.py`, `vpn_ui/xgw/catalog.py`, `vpn_ui/xgw/sidebar.py`; остальные 755 членов идентичны; метаданные совпали |
| `PACKED_NODE` | **PASS** | из ресурсов собранного архива: `node --test tests/test_zapret2_web_refresh.cjs` — **15 tests, 15 pass, 0 fail, 0 skipped** (477,63 мс), Node.js `v24.22.3`, `PACKED_NODE RC=0` |
| `TARGET` | **PASS** | `tests/test_release_archive_panel.py`: **18 passed, 0 failed, 0 errors, 0 skipped** (2,40 с), RC=0; проверены изоляция, отказы при неверном SHA-256, подмене каждого модуля (архив/установка/после тестов), неверном составе JUnit, тайм-ауте, запуске от root/на хосте/с сетью |
| `REGRESSION` | **PASS** | 84 passed, 0 failed, 0 errors, 0 skipped (3,53 с), RC=0: `test_release_archive_gui.py` 68 + `test_gui_dashboard_prefix.py` 12 + `test_noble_vm_shutdown.py` 4 |
| `BUILD_CONTRACT` | **PASS** | `tests/test_build_release.py`: **33 passed, 0 failed, 0 errors, 0 skipped** (149,74 с), RC=0 |
| `PACKED_PANEL` | **PASS** | `docs.helpers.release_archive_panel`: RC=0; `PACKED-PANEL.log`: `ARCHIVE=PASS SHA256=7925cdf1…`, `MANIFEST=MATCH FILES=636`, `PACKED_PANEL_BYTES=MATCH FILES=2`, `PACKED_PANEL=PASS CASES=18`; `packed-panel/PACKED_PANEL.log`: `IMPORTS=INSTALLED_PREFIX`, **18 passed** (26,41 с); JUnit — 12 `test_panel` + 6 `test_netcheck`, ровно ожидаемые 18 имён, 0 failed/errors/skipped; после выхода помощника каталог `stage-*` удалён (`STAGE_LEFTOVERS_PANEL=0`), в каталоге результата только `PACKED_PANEL.log` и `PACKED_PANEL.xml`; длительность фазы ≈80,8 с |
| `PACKED_GUI` | **PASS** | `docs.helpers.release_archive_gui` с 13 прежними флагами и `--youtube-selective`: RC=0, `PACKED_GUI=PASS`; `ARCHIVE=PASS SHA256=7925cdf1…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_YOUTUBE_BYTES=MATCH FILES=7`; байты окна, лаунчера, манифеста GUI, боковой панели, каталога и локаций — MATCH; **46 групп / 135 проверок** (offscreen **68**, X11 **67**), 0 failed/errors/skipped; `IMPORTS=INSTALLED_PREFIX` во всех 46 журналах; код 77 не возникал; `STAGE_LEFTOVERS_GUI=0`; длительность ≈519 с (8 мин 39 с) от `ARCHIVE=PASS` до `PACKED_GUI=PASS` |
| `OFFLINE_GUEST` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, обновления остановлены |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до и после совпал с `unit-qt-environment.txt` (`ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`, оба diff пусты); `sources.sha256` и `archive.sha256` сверены до и после (`INPUTS_AFTER_RC=0`); `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `BOOT_ID_SAME=1`; `STAGE_LEFTOVERS_PANEL=0`, `STAGE_LEFTOVERS_GUI=0`; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `release_archive_gui`, `release_archive_panel`, `pytest`, `test_vpn_ui`, `test_release_archive_gui`, `test_release_archive_panel`, `test_build_release`, `test_gui_qt` — по 0; временных каталогов прогона `0`; рабочий каталог гостя удалён; временные диски, seed, overlay и pin-каталог удалены |
| `SHUTDOWN` | **PASS** | из гостя один раз выполнен `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 1,94 %, fragmented 19,83 %, end offset 417 267 712); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈6,2 с; принятый qcow2, кеш Qt и входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (штатный `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, БД, журналам, трафику и резервной копии отката на хосте не выполнялись; копии с рабочего шлюза не снимались |
| `APPLY` | **SKIPPED** | установка в системные каталоги, слияние, тег, выпуск, перезапуск служб, изменение маршрутов/настроек и замена прежних архивов не выполнялись; временная установка была только внутри гостя в одноразовом префиксе |

## Две нативные сборки и состав архива

Обе сборки выполнены из чистых распаковок `candidate.tar` в разных каталогах под
`umask 077` и `umask 022`. `packaging/build_release.py` в каждом случае создал
ровно один архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; собственные `.sha256`
сверены, `cmp` подтвердил побайтное совпадение. Размер нового архива —
**2 212 910 байт** (+237 байт к принятому архиву, +2 137 байт к v0.2.0), SHA-256
`7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`; в архиве
766 членов.

Сверка tar-снимков (тип, режим, uid/gid, mtime, ссылка и SHA-256 содержимого
каждого члена) показала: против принятого архива `12868960…` изменились ровно
2 члена, против v0.2.0 — ровно 11; остальные 764/755 членов совпали. Неизменные
`xgw/zapret2/1.0.9/nfqws2` (SHA-256
`446674549919979c296f6cc6dbb513c810b93442399d4817820672bfb624ad1d`, 242 200
байт) и `xgw/zapret2/1.0.9/bundle.json` (SHA-256
`cdda1a17377cd2a5a4589bd59a84e603731bf50143dbc089a1c1aeb4c0e3bb30`, 2 455 байт)
совпали; у изменённых членов метаданные не изменились. Извлечённые из архива
11 модулей и `app.js` побайтно равны кандидату и закреплённым SHA-256; они
использованы в `PACKED_GUI` и `PACKED_NODE`.

## `PACKED_NODE`, `TARGET`, `REGRESSION`, `BUILD_CONTRACT`

`PACKED_NODE` — **15/15**, 0 fail/skipped (477,63 мс), Node.js `v24.22.3`,
RC=0. Сценарий запускался из распакованных ресурсов собранного архива
(`zapret2.html/js/css`, `app.css`), а из исходников брался только сценарий
`tests/test_zapret2_web_refresh.cjs`; проверены первичная кнопка YouTube+VPN и свёрнутый режим всего шлюза,
подписи смешанных наборов, подтверждение смены режима, скрытие VPN до
подтверждения, форма ALT9, журналы очереди и воркера, backoff, повтор при
ошибке и остановка опроса.

`TARGET` — `tests/test_release_archive_panel.py`: **18 passed** за 2,40 с, RC=0,
JUnit 18/0/0/0. Проверены изоляция установки, отказ при неверном SHA-256 без
установки, подмена каждого из двух модулей на этапах архива, установленного
префикса и после тестов, неверный состав JUnit (лишний/пропавший модуль,
дубликат, skipped/failure/error), сохранение журнала и очистка префикса при
тайм-ауте, а также отказ при запуске от root, на хосте и с сетевым интерфейсом.
`REGRESSION` — **84 passed** за 3,53 с, RC=0, JUnit 84/0/0/0:
`test_release_archive_gui.py` 68, `test_gui_dashboard_prefix.py` 12,
`test_noble_vm_shutdown.py` 4. `BUILD_CONTRACT` — **33 passed** за 149,74 с,
RC=0, JUnit 33/0/0/0 (`tests/test_build_release.py`).

## `PACKED_PANEL`: установленная панель на архиве

`PACKED_PANEL` устанавливал собранный архив во временный префикс гостя и
запускал проверки через установленные из архива модули; установленная пара
`watch/panel.py` и `watch/panel_netcheck.py` сверена с кандидатом до и после
тестов. В `packed-panel/PACKED_PANEL.log` подтверждён
`IMPORTS=INSTALLED_PREFIX`, JUnit 18/0/0: ровно 12 случаев `test_panel` и 6
`test_netcheck`, без новых, пропавших, ошибочных и пропущенных имён. В
`PACKED-PANEL.log`: `ARCHIVE=PASS SHA256=7925cdf1…`,
`MANIFEST=MATCH FILES=636`, `PACKED_PANEL_BYTES=MATCH FILES=2`,
`PACKED_PANEL=PASS CASES=18`. Каталог `stage-*` после выхода помощника удалён,
в каталоге результата остались только `PACKED_PANEL.log` и `PACKED_PANEL.xml`.

Проверки панели на установленном коде подтвердили: оба сценария конкурентной
записи `test_state_keeps_one_snapshot_while_writer_commits[delete]` и `[wal]`
(в DELETE коммит писателя ожидаемо получает `SQLITE_BUSY` и затем успешен; в
WAL запись завершается до конца чтения; первый ответ согласован по старым
событию, серверу и бюджету, следующий видит новые); доступность данных при
следующем запросе; чтение пары `pin` и `budget` одним `SELECT`; отсутствие
второго открытия/повтора метаданных при сбое; работу с отсутствующей и старой
базой; сохранение событий БД при повреждённых событиях снимка; раздельную
проверку `pin` и `probe_budget`. Отдельный `PACKED_PANEL`-прогон нагрузки
`STATE_PROFILE` не повторялся — он уже принят в отчёте единого снимка.

## `PACKED_GUI`: 46 групп и 135 проверок

`PACKED_GUI` устанавливал тот же архив во временный префикс и запускал 46 групп
через установленные модули; `IMPORTS=INSTALLED_PREFIX` подтверждён во всех 46
журналах, `PACKED_YOUTUBE_BYTES=MATCH FILES=7` — семь YouTube-модулей из архива
равны установленным. 40 прежних групп (включая `PACKED_FREEPOOL_REPLY`) дали
64 offscreen + 63 X11; `PACKED_YOUTUBE_PRIMARY` (1+1),
`PACKED_YOUTUBE_PRESETS` (1+1) и `PACKED_YOUTUBE_PREVIEW` (2+2, темы dark/light)
добавили 4+4. Итого **68 offscreen + 67 X11 = 135**, 0 failed/errors/skipped,
код 77 не возникал; длительность ≈519 с от `ARCHIVE=PASS` до `PACKED_GUI=PASS`.

На установленном из архива коде подтверждено: после подтверждения основной
кнопки отправляется один `selective` с актуальным `expected`; отмена и смена
ревизии в диалоге запросов не отправляют; режим всего шлюза виден только после
раскрытия; смешанный список доменов получает общую подпись; пресеты правят
только черновик; обновление открытого раздела сохраняет состояние. Проверки
выполнены на фикстурах без обращений к рабочему шлюзу; результат не
подтверждает воспроизведение видео.

## Изоляция, сохранность и выключение

Гость запущен из дочернего overlay принятого кеша Qt с `-nic none` (только
`lo`); входной диск (`candidate.tar`, `sources.sha256`,
`unit-qt-environment.txt`, собранный архив и `archive.sha256`) подключён
`readonly=on` и смонтирован `ro,noatime`. `sources.sha256` и `archive.sha256`
сверялись до и после; принятый qcow2 и кеш Qt до и после не изменились;
`qemu-img check` — 0 ошибок. `POWEROFF_REQUEST` в 09:53:35Z, `reboot: Power down`
через ≈6,2 с, QEMU вышел в 09:53:41Z; `boot_id`
`25fbc1ec-1511-4b44-9c66-d6a5fb053f3f` совпал при старте и перед выключением,
SHA-256 последовательного журнала — `585e05c6…`.

После штатного выключения и сверки входов временные диски, seed, overlay и
pin-каталог удалены; обе совпавшие сборки с контрольными суммами, журналы,
`PACKED_PANEL` и все JUnit (50 XML) сохранены локально для следующей системной
репетиции. На хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к
рабочему шлюзу не выполнялись (`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_RELOAD=SKIPPED`); установка, слияние, выпуск и замена архивов не
выполнялись (`APPLY=SKIPPED`).

## Вывод

Две нативные сборки из кандидата `a25e235f` побайтно совпали (2 212 910 байт,
SHA-256 `7925cdf1…`); отличия от принятого архива (2 члена) и v0.2.0 (11 членов)
ровно ожидаемые, метаданные и остальные 764/755 членов сохранены. Ресурсы
архива прошли `PACKED_NODE` 15/15, `PACKED_PANEL` 18/18 (`IMPORTS=INSTALLED_PREFIX`,
12+6 случаев), `PACKED_GUI` 46 групп / 135 проверок (68 offscreen + 67 X11,
`IMPORTS=INSTALLED_PREFIX` во всех 46). `TARGET` 18/18, `REGRESSION` 84/84,
`BUILD_CONTRACT` 33/33, `PIN`, `TOOLCHAIN`, `BUILD`, `REPRODUCIBLE`,
`ARCHIVE_DELTA_*`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS;
`APPLY=SKIPPED`. Итог — **PASS**. Следующий этап — отдельное ТЗ на репетицию
установки и отката нового архива с исправлением панели в VM; допуск рабочего
шлюза по `SYSTEMD_RELOAD_PENDING` остаётся открытым.
