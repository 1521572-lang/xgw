# ThinkCentre · P1 · Linux-архив с фильтром «Отвечают» в Qt и проверка отката

**Итог — PASS.** Две независимые сборки дали один архив `5e1b0a58…`
(2 214 763 байта, 766 членов): против сохранённого Selective-архива
`efb08763…` изменены ровно три файла Qt — `src/xgw/gui/listing.py`,
`src/xgw/gui/pages.py`, `vpn_ui/xgw/catalog.py`; против v0.2.0 — ровно 18
файлов из закреплённого списка. Стенд `systemd-nspawn` прошёл 16 этапов:
`TARGET` — **81/81**, `ARCHIVE_QT` — **53/53** (импорт PyQt6 из распакованной
поставки по точным путям, `ARCHIVE_IMPORTS=PASS`), `SYSTEM` — **1/1**
(390,57 с, 6:30); `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272
PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16
ARCHIVE_QT=53`. Qt-отпечаток `91ea801b12aa92b0` — на FRESH и UPGRADE (2/16),
базовый `567839ff1b755248` — на остальных 14; R2 **2/2** и FRESH_ONLY **2/2**
на FRESH/UPGRADE, V020 **14/14** на PREVIOUS, 11 отказах, RESTORE и
LOCAL_RESTORE; 636 файлов, 272 хеша, 96 HTTP-ответов, 11 отказов неполного
архива, оба варианта отката, восстановление юнитов после перезагрузки
контейнера и удаление стенда подтверждены. **Итог — PASS.**

`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY`,
`DAY_SELECTIVE=NOT_RUN` — `SKIPPED`; рабочая установка, слияние и выпуск не
выполнялись; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Реальное
воспроизведение YouTube и готовность рабочего шлюза по этому прогону не
оцениваются. Сборки и контрольные архивы сохранены для следующего этапа;
принятый ранее архив `efb08763…` и v0.2.0 `ae5c6b30…` не изменялись.

> **Задержка публикации.** Все проверки и VM завершены 22.12.2026 в
> 16:32:33Z. При архивации временных материалов на хосте закончилось место
> (ENOSPC); работа возобновлена 25.12.2026 в 18:57Z, временные материалы
> удалены, сборки/артефакты сохранены, результаты не менялись. Отчёт
> опубликован после восстановления места; `finished_at_utc` отражает
> фактическое завершение публикации.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-qt-archive-2026-12-22-f6e5b045` |
| SHA ТЗ | `84d8fbe51c8f0dd14281e851ea75a48441ab52f2` |
| Кандидат (код со стендом) | `f6e5b0455847aafe9669dac2778f59561fb8ae54` |
| Родитель (принятый код Qt) | `1d414302dc31b44a379a5fec536748c02f7b9a9a` |
| Предыдущий отчёт и ТЗ | `d19d9170e8613d21cc89b1c2cae8eb0cace1c930` (MD `6c8d06fe77f204400f67088b38f4cfea3572c4495577e1b0f0be1a3f55a96fb4`, JSON `3ad25447f084f9055fd0fd7e1d2459a735e11bcb6b4798f27e0141091a3d4138`) и `ff7efe3692c5a20f732471a78fc780e3b8bd7afc` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-qt-archive-20261222`; `c47b06154f7d25a327098d711478f1ff1b697ce41c49e07533646becff1a5369` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353`; изменены 5 файлов стенда: `docs/helpers/release_pool_replies_probe.py` `cc87af21…`, `docs/helpers/release_web_rollback.py` `bdbf02ee…`, `tests/stand/test_machine.py` `005f661d…`, `tests/test_release_pool_replies_probe.py` `c531bbc2…`, `tests/test_release_web_rollback.py` `8c6de003…`; дочерние модули/файлы совпали с `modules.sha256` |
| SHA-256 parent.tar | `3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138` |
| SHA-256 `sources.sha256` | `c4fabd1f8329f2dd65aacdbb473a2a90ff0ad3ca949b429be61359ae66092d98`; состав: `candidate.tar`, `baseline.tar.gz`, `xray`, `sing-box`, `geoip.dat`, `geosite.dat` |
| Архив Selective для сравнения | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, 2 214 124 байта (не изменялся) |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта (не изменялся) |
| Xray 26.11.9 / sing-box 1.14.9 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` / `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| Геоданные | `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| База установки и Qt | установка/откат — v0.2.0 (`b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, Qt `567839ff1b755248`); Qt после обновления — `91ea801b12aa92b0`; после RESTORE/LOCAL_RESTORE — вновь `567839ff1b755248` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, GCC `13.3.0-6ubuntu2~24.04.2`, glibc `2.39-0ubuntu8.13`, Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окна VM | подготовка пакетов 15:46:09–15:50:36Z (4 мин 27 с); подготовительный гость выключен штатно; основной прогон 16:24:51–16:32:33Z (7 мин 42 с; 462 с); `POWEROFF_REQUEST` 16:32:27Z, QEMU вышел 16:32:33Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `d19d9170…`, `report^` = `fb0e58c7…`, `report^^` = `ff7efe36…`; `parent^` = `9bbed817…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD`; изменены ровно 5 файлов стенда; хеши базовых файлов `release_web_rollback.py`, `test_machine.py`, `test_release_web_rollback.py` совпали; `stand.sha256` (5/5) и `modules.sha256` (18/18) в `candidate.tar`; `git diff --name-only` от `release`/`accepted` — 18/3 файлов; `candidate.tar` `ec64812b…` |
| `TOOLCHAIN` | **PASS** | Ubuntu 24.04.5 x86_64; `cc`, `make`, `pkg-config`; GCC `13.3.0-6ubuntu2~24.04.2`; glibc `2.39-0ubuntu8.13`; Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3 |
| `BUILD_NATIVE` | **PASS** | две независимые сборки из проверенного `candidate.tar` в новые каталоги (`umask` 077 и 022); `packaging/build_release.py`; `nfqws2` собран штатно, каждая сборка сверила свой `.sha256` |
| `REPRODUCIBLE` | **PASS** | архивы обеих сборок побайтно совпали (`cmp`), SHA-256 `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa`, размер 2 214 763 байта, 766 членов; `.sha256` обеих сборок `9376a93d9e523b41fc9e1922d1dcfcc00dc258738a0e9f64447e68a8dceb08dc` |
| `DELTA_SELECTIVE` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=3`: только `src/xgw/gui/listing.py` `57437058…`, `src/xgw/gui/pages.py` `35187522…`, `vpn_ui/xgw/catalog.py` `12335bd5…`; порядок, метаданные, `nfqws2`, `bundle.json` и остальные члены совпали |
| `DELTA_V020` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=18` — ровно 18 файлов из закреплённого списка; порядок/метаданные/`nfqws2`/`bundle.json` совпали |
| `INPUTS` / `IMAGE` | **PASS** | `PIN` и `PREP` создали `sources.sha256`, `baseline.tar.gz` (2 210 773 байта), `upgrade.tar.gz` `5e1b0a58…`, `xray`, `sing-box`, `geoip.dat`, `geosite.dat`; принятый qcow2 и Qt-кеш не менялись; оверлей собран из Qt-кеша; `qemu-img check` подготовки — 0 ошибок (3,66 % / 6,97 % / 787 087 360), основного — 0 ошибок (5,35 % / 6,14 % / 1 149 765 584); основной гость с `-nic none`, только `lo`, вход `readonly=on`/`ro,noatime` |
| `PACKAGES` / `OFFLINE_GUEST` / `ENVIRONMENT` | **PASS** | подготовительный гость: `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS`, `PREP_RUN_RC=0`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0` `1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; инструменты найдены; `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `OFFLINE_GUEST=PASS`; `ENVIRONMENT` до/после совпал; сеть — только у подготовительного гостя |
| `TARGET` | **PASS** | **81/81 passed**, 0 failed/errors/skipped за 3,71 с, RC=0: `test_noble_stand_cleanup` 6, `test_noble_vm_shutdown` 4, `test_release_panel_snapshot` 23, `test_release_web_rollback` 20, `test_release_selective_probe` 10, `test_release_pool_replies_probe` 18 |
| `ARCHIVE_QT` | **PASS** | `ARCHIVE_IMPORTS=PASS`; PyQt6 offscreen, импорт `listing`, `pages`, `catalog` по точным путям распакованной поставки; **53/53 passed**, 0 failed/errors/skipped за 2,62 с, RC=0; тесты и `conftest.py` — от принятого родителя |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed**, 0 failed/errors/skipped за 390,57 с, RC=0; 16 этапов, 11 отказов; сеть только локальная имитация, установка/перезагрузка/откат — внутри вложенного контейнера |
| `FILES` | **PASS** | на каждом из 16 этапов `MATCH=636`, `BUNDLE=MATCH`, `DB=OK`; 272 хеша файлов, включая три изменённых Qt-модуля, `nfqws2`, `bundle.json`, `panel.py`, `panel_netcheck.py`; `PRAGMA quick_check=ok` |
| `REJECTED` | **PASS** | 11 отказов неполного архива: `REJECTED` (`index.html`), `REJECTED_PANEL_CSS`, `REJECTED_PANEL_JS`, `REJECTED_ZAPRET2_HTML`, `REJECTED_ZAPRET2_CSS`, `REJECTED_ZAPRET2_JS`, `REJECTED_SIDEBAR`, `REJECTED_GUI_CATALOG`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`; на каждом — код 1 с указанием отсутствующего файла, без изменения PID/состояний служб, конфигурации, юнитов, `panel.json` и LAN-доступа; `UNITS_REJECTED_UNCHANGED` |
| `PANEL_STATE` | **PASS** | `EMPTY=1` (FRESH), `PRESERVED=15`, `NEXT_DAY=0`; `PIN=EMPTY`, `EVENTS=OK` на всех 16; засеяно один раз; существующие ключи не перезаписывались; `netcheck=0.125` и `zapret2_probe_budget={day, bytes=123456}` совпали с HTTP-ответом и SQLite |
| `GUI` | **PASS** | `RELEASE_GUI_STAMP`: `91ea801b12aa92b0` на FRESH/UPGRADE (2/16), `567839ff1b755248` на остальных 14; после RESTORE/LOCAL_RESTORE восстановлен базовый; байты `listing.py`, `pages.py`, `catalog.py` и остальных модулей/ресурсов сверены с архивом; Qt-отпечаток после обновления `91ea801b12aa92b0` |
| `WEB` | **PASS** | 96 успешных HTTP-ответов (6 × 16): три файла FreePool (`app.css`, `app.js`, `index.html`) и три `zapret2.*`; на FRESH/UPGRADE новые байты, на остальных 14 — байты v0.2.0; отказы без `app.css` и без `app.js` подтверждены; отказ без `index.html` сохранён |
| `YOUTUBE_SCOPE` | **PASS** | `youtube_scope=true` только на FRESH и UPGRADE (2/16); на остальных 14 поле отсутствует; `mode=off` везде; переключений режима не было |
| `LAN` | **PASS** | `RELEASE_LAN_SINGBOX_OK`; LAN-доступ через локальный `sing-box 1.14.9`; Xray 26.11.9; внешних подключений нет |
| `DB` | **PASS** | `DB=OK` на всех 16 этапах; `PRAGMA quick_check=ok`; синтетические записи `netcheck` и `zapret2_probe_budget` засеяны один раз и на всех этапах совпали с HTTP-ответом и метаданными SQLite |
| `ROUTE_POLICY` | **PASS** | **16/16**: R2 — **2/2** (FRESH, UPGRADE; установленные `builder.py` `39036839…`, `zapret2.py` `c9661d27…`); V020 — **14/14** (PREVIOUS, 11 отказов, RESTORE, LOCAL_RESTORE; `builder.py` `7bec2135…`, `zapret2.py` `ad301829…`); диапазон 440–445, отдельное правило `http-in`, общий выход VPN, сохранение выбора FreePool/блокировки, снятие клиентского правила и служебного входа; смешанной версии/неверного импорта нет |
| `POOL_REPLIES` | **PASS** | **16/16**: FRESH_ONLY — **2/2** (FRESH, UPGRADE; 31, 42 и 120 мс, через секунду все три замера вне 90 с и 3 ч); V020 — **14/14** (PREVIOUS, 11 отказов, RESTORE, LOCAL_RESTORE); проверены явный отказ ядра, ручной выбор и недопущенная строка; на всех 16 этапах сверены хеши `listing.py`, `pages.py`, `catalog.py`; Qt внутри контейнера не требовался |
| `ROLLBACK` | **PASS** | `FRESH_OK`, `UPGRADE_OK`, `RESTORE_OK`, `LOCAL_RESTORE`, `REMOVAL_OK`; после перезагрузки контейнера восстановлены базовые юниты и метаданные (`RELEASE_UNITS_LOCAL_MODEL_OK`, `LOCAL_RESTORE_OK`, `BACKUP_OK`, `EFFECTIVE_OK`, `BASELINE_OK`), `panel.json` и прежние байты v0.2.0; `uninstall` вернул исходный снимок; R2-код после отката заменён на V020 и удалён |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53`; `JUNIT-AUDIT`: `TARGET 81/81`, `ARCHIVE_QT 53/53`, `SYSTEM 1/1`, `JUNIT_AUDIT=PASS`; оригинальный `SYSTEM-raw.xml` прочитан без изменения прав и совпал с `SYSTEM.xml`; `--selective-routes --pool-replies` подтвердил маркеры и JUnit |
| `CLEANUP` | **PASS** | `CLEANUP RC=0`, `CLEANUP_FINAL RC=0`; `CLEANUP-BEFORE/AFTER` PASS; пустой каталог корня стенда удалён `rmdir` по точному пути; `MACHINE_ROOT_LEFTOVERS=0`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; `Xvfb`, `systemd-nspawn`, `machinectl`, `sing-box`, `xray`, `nfqws2`, `dnsmasq`, `pytest`, `test_machine`, `test_release_pool_replies_probe`, `test_release_selective_probe`, `test_release_web_rollback`, `release_pool_replies_probe`, `release_selective_probe`, `release_web_rollback` — 0; `XGW_UNITS=0`, `MACHINECTL_LIST=0`, `IP_NETNS=0`; XGW не установлен |
| `SHUTDOWN` | **PASS** | подготовительный гость выключен штатно (`POWEROFF_RC=0`), QEMU RC=0; основной — один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `INPUTS_AFTER_RC=0`; `serial.log` `bab3390c…` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, процессам, журналам и настройкам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | установка на хост/рабочий шлюз, перезапуск служб, слияние, тег, выпуск и замена прежних архивов не выполнялись; всё исполнение — только внутри одноразовой VM; успешная проверка не даёт разрешения менять рабочий шлюз |

## 16 этапов, R2/V020, Qt, веб-ресурсы и откат

Стенд проверяет пять основных состояний (`FRESH`, `UPGRADE`, `PREVIOUS`,
`RESTORE`, `LOCAL_RESTORE`), 11 отказов неполного архива и удаление
(`REMOVAL`). Во всех 16: `RELEASE_FILES` — 636 совпавших файлов,
`BUNDLE=MATCH`, `DB=OK`; `RELEASE_PANEL_SNAPSHOT` — `META=EMPTY` только на
FRESH (1/16), `PRESERVED` на остальных 15; `RELEASE_GUI_STAMP` —
`91ea801b12aa92b0` на FRESH/UPGRADE и `567839ff1b755248` на остальных 14;
`RELEASE_ROUTE_POLICY` — R2 на FRESH/UPGRADE (2/16), V020 на остальных 14;
`RELEASE_POOL_REPLIES` — FRESH_ONLY на FRESH/UPGRADE (2/16), V020 на
остальных 14; `youtube_scope=true` только на FRESH/UPGRADE, иначе поле
отсутствует; `mode=off` везде.

**Отказы неполного архива (11):** каждый возвращает код 1 с именем
отсутствующего файла, не меняя PID и состояния служб, конфигурацию, юниты,
`panel.json` и LAN-доступ: без `index.html`, `app.css`, `app.js`,
`zapret2.html`, `zapret2.css`, `zapret2.js`, `sidebar.py`, `catalog.py`,
`gui/map`, `gui/window`, `gui/locations`. Дополнительно подтверждены отказы
без `app.css` и без `app.js` и сохранение отказа без `index.html`.

**Qt-архив:** `ARCHIVE_QT` запущен в отдельном каталоге VM на PyQt6
offscreen; импортированы `listing`, `pages`, `catalog` по точным путям
распакованной поставки, проверено тождество `catalog.listing is
pages.listing is listing`, `ARCHIVE_IMPORTS=PASS`; 53/53 тестов прошли.
`ROUTE_POLICY` и `POOL_REPLIES` проверены отдельными процессами внутри
контейнера без Qt.

**Откат и локальное восстановление:** после `RESTORE` и `LOCAL_RESTORE`
восстановлены базовые юниты и их метаданные (`UNITS_*_OK`), `panel.json` и
байты v0.2.0; `uninstall` вернул исходный снимок; стенд удалён
(`REMOVAL_OK`, `CLEANUP_BEFORE/AFTER PASS`, `MACHINE_ROOT_LEFTOVERS=0`).

## Отклонения обвязки и первый результат

1. **Первый основной прогон** (15:50:51–15:58:46Z) прошёл `TARGET` 81/81,
   `ARCHIVE_QT` 53/53 и `SYSTEM` 1/1 (409,51 с), но извлечённый скрипт
   карточки не содержал отдельный блок аудита (он расположен в следующем
   `bash`-блоке карточки), поэтому `AUDIT.log` не был создан и
   `AUDIT_RC=1`; успешным такой прогон не засчитан. Его артефакты сохранены
   (`run1`).
2. **Второй и промежуточный запуски** не начали проверки: cloud-init не
   повторил `runcmd`, так как `instance-id` совпал с первым запуском; VM
   простаивала на экране входа, была остановлена, `qemu-img check` — 0
   ошибок. После смены `instance-id` и повторной сборки seed выполнен
   итоговый прогон.
3. **Первый итоговый прогон** (16:24:51–16:32:33Z) прошёл все проверки,
   включая `AUDIT RC=0` и строку `AUDIT=PASS …`, `JUNIT_AUDIT=PASS`,
   `GUEST_CHECK_DONE RESULT=PASS`. При архивации временных материалов
   закончилось место на диске (ENOSPC); временный каталог стенда был
   удалён, артефакты и обе сборки сохранены. Публикация отчёта выполнена
   25.12.2026 после освобождения места; результаты не пересчитывались и
   VM не перезапускалась.
4. Собственный JUnit-самоконтроль в обвязке проверял `TARGET`, `ARCHIVE_QT`
   и `SYSTEM` по отдельным JUnit, маркер `AUDIT=PASS` и поля
   `PHASES=16`, `REJECTED=11`, `HTTP=96`, `FILE_HASHES=272`,
   `PANEL_STATE=16`, `ROUTE_POLICY=16`, `POOL_REPLIES=16`,
   `ARCHIVE_QT=53`; итог `JUNIT_AUDIT=PASS`, `AUDIT_RC=0`.
5. Стенд и гость не запускались на хосте; применялись только локальные
   фикстуры, `loopback`-имитация сети и вложенный `systemd-nspawn`.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `TARGET.xml` | 81/81 passed | `f8d552879c6614f66c7ece168db8cc203cbe5653c902549eb85e3bcf97fcc831` |
| `ARCHIVE_QT.xml` | 53/53 passed | `f57f0d25eb203ed3a4467d4c1bb0339aa2fbcf7e79c7dd9d0769529711e6d466` |
| `SYSTEM.xml` | 1/1 passed | `6ebe7a0cb79dc95ac9b200a76cf3a4264d9aae4e6cea1d97235433f742521ac6` |
| `TARGET.log` / `ARCHIVE_QT.log` / `SYSTEM.log` | — | `60d408840a40853ed89c1caab43c92ba5dfa131942d44397c23b515e1d925e86` / `0a3d39be5f42712b9495acf8158ae8071060ffbd6c09f6c4cd44e9f45d6fe776` / `aabc770afc13c09c4d3245016a3e0af3221adac902718da5031046f337f27d84` |
| `AUDIT.log` | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53` | `e4095be06bb171ac41b301e31621b32ab64ab646a3124f1d67bbbe02351f4c64` |
| `rc.log` / `JUNIT-AUDIT.log` | PASS / PASS | `174d1522329a219355dba1508ad3044fd86e4174aa83b8e8e1721bf07197e3cb` / `012a3af7975ecbae63fd90e3c16b7d3f8971685c87ac0aecbb61d9f5ae14c939` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `bab3390cdad773c52d36e94122aae6adcb08b71d6a8e1d252c402c6bf560e5ce` / `9532b28df4f5b01f0b5daf3bd58223e4b246de448d3584785995d0306d10162a` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `CLEANUP-BEFORE.json` / `CLEANUP-AFTER.json` | PASS / PASS | `056881592dec9fb649ef8df89a1fcd8c08f972c5f31523d61a3f64b2af404bbf` / `21d968e6fe0126fb2bbc609a6946781f7c9d14131f5bca63a56f4d8a19024d1a` |
| сборка A / сборка B | 2 214 763 байта, 766 членов | `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa` (обе); `.sha256` `9376a93d9e523b41fc9e1922d1dcfcc00dc258738a0e9f64447e68a8dceb08dc` (обе) |
| `sources.sha256` / `previous.sha256` | — | `c4fabd1f8329f2dd65aacdbb473a2a90ff0ad3ca949b429be61359ae66092d98` / `15eb43ee74f41307dc5add1bfb5658e9cc1aa46d9d2b0f122b09e59fe486f844` |
| Подготовка: `PREP-SETUP.log` / `PREP-PACKAGES.log` / `prep-serial.log` | `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS` | `2b9e20b646f1e7b4d8122945a8e337e6ebc782c7575f275aa00a3dcdf89caf0f` / `5bd02088df64c6848edf0ce2c48ec3203f6b393e5bd69ace02ac662753b6be7f` / `a0fcd8be47c62d7cd3243aee84f3c3c9f51021e62cb5a8249f4af6fef71c40e2` |
| `PREP-APT-INSTALL.log` / `IMAGE-CHECK-prep.log` | — | `4f0562e1296bbfe56f7ecb300e54151d5bb763a15f895d3f1a3361280ce06157` / `0192e819e07bae3aebca26c715a0ffeef7f25464726629151a827e5909e9904f` |
| `run1` (первый прогон без аудита) | `TARGET`/`ARCHIVE_QT`/`SYSTEM` | `TARGET.xml` `190e1ac3…`, `ARCHIVE_QT.xml` `d9d589a2…`, `SYSTEM.xml` `ad3b9f79…`, `SYSTEM.log` `8595cc69…` |

Полные суммы артефактов — в `HASHES.txt` рабочего каталога; обе сборки,
`baseline.tar.gz`, `upgrade.tar.gz`, `sources.sha256`, `code.bundle`,
`shutdown.py`, JUnit, логи, `AUDIT.log` и первый прогон сохранены локально
вне временного каталога.

## Изоляция, сохранность и выключение

Сборки выполнены без `sudo` на хосте Ubuntu 24.04.5 x86_64. Подготовительный
гость использовал сеть только для `apt-get update/install`; основной гость
запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`. Установка, перезагрузка контейнера, восстановление и удаление
выполнялись только во вложенном `systemd-nspawn` внутри одноразовой VM;
внешние подключения не использовались, сеть стенда — локальная имитация.
Принятый qcow2, Qt-кеш, оба контрольных архива и сохранённые XML не
изменились; `INPUTS_AFTER_RC=0`; `boot_id` до/после совпал (значение не
публикуется). Временный каталог стенда, диски, seed, оверлей и pin-каталог
удалены; процессов и временных каталогов нет; XGW не установлен. JUnit,
логи, `AUDIT.log`, JSON, сборки и контрольные архивы сохранены локально. На
хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не
выполнялись. Пути, URL, IP, настройки, приватные строки и сырые XML в отчёт не
включены.

## Вывод

**Итог — PASS.** `PIN`, `TOOLCHAIN`, `BUILD_NATIVE`, `REPRODUCIBLE`,
`DELTA_SELECTIVE` (3 файла Qt), `DELTA_V020` (18 файлов), `INPUTS`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `TARGET` 81/81, `ARCHIVE_IMPORTS`,
`ARCHIVE_QT` 53/53, `SYSTEM` 1/1 (16 этапов, 390,57 с), `FILES` 636/636,
`REJECTED` 11, `PANEL_STATE`, `GUI`, `WEB` 96, `YOUTUBE_SCOPE`, `LAN`, `DB`,
`ROUTE_POLICY` (R2 2/2, V020 14/14), `POOL_REPLIES` (FRESH_ONLY 2/2, V020
14/14), `ROLLBACK`, `AUDIT` (`… FILE_HASHES=272 … ROUTE_POLICY=16
POOL_REPLIES=16 ARCHIVE_QT=53`), `CLEANUP` и `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` —
SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Сборки и
контрольные архивы сохранены; фактическая рабочая установка, слияние и выпуск
не выполнялись; реальное воспроизведение YouTube и готовность рабочего шлюза
по этому прогону не оценивались.
