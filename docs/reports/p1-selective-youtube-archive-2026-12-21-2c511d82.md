# ThinkCentre · P1 · Linux-архив с выборочной маршрутизацией YouTube и откат в VM

**Итог — PASS.** Две независимые сборки дали один архив `efb08763…`
(2 214 124 байта, 766 членов): против сохранённого FreePool-архива `8d80e276…`
изменены ровно два файла — `src/xgw/generator/builder.py` и `src/xgw/zapret2.py`;
против v0.2.0 — ровно 16 файлов. В одноразовой VM стенд `systemd-nspawn`
прошёл **16 этапов** (пять основных состояний и 11 отказов неполного архива):
`TARGET` — **63/63**, `SYSTEM` — **1/1** (362,32 с), `AUDIT=PASS PHASES=16
REJECTED=11 HTTP=96 FILE_HASHES=240 PANEL_STATE=16 EMPTY=1 PRESERVED=15
NEXT_DAY=0 ROUTE_POLICY=16`; `FILES` 636/636 на каждом этапе, `DB=OK`,
`ROUTE_POLICY` — **R2 2/2** (FRESH, UPGRADE) и **V020 14/14** (PREVIOUS, 11
отказов, RESTORE, LOCAL_RESTORE); Qt-отпечатки `cf5605a30c756242` на
FRESH/UPGRADE и `567839ff1b755248` на остальных 14, с восстановлением базового
после отката; три файла FreePool (`app.css`, `app.js`, `index.html`) выдавались
на каждом этапе, после RESTORE/LOCAL_RESTORE вернулись прежние байты v0.2.0;
`YOUTUBE_SCOPE=true` только на FRESH/UPGRADE; LAN через локальный `sing-box`,
`DB=OK`, локальные юниты и метаданные восстановлены после перезагрузки
контейнера, `REMOVAL_OK`; `CLEANUP` и `SHUTDOWN` — PASS. **Итог — PASS.**
`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` —
`SKIPPED`; рабочая установка и слияние не выполнялись; `SYSTEMD_RELOAD_PENDING`
остаётся за владельцем. Реальное воспроизведение YouTube и готовность рабочего
шлюза по этому прогону не оцениваются; обновление плана — за разработчиком.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-selective-youtube-archive-2026-12-21-2c511d82` |
| SHA ТЗ (коммит карточки и бандла) | `09c0a77d6409939cb3fc130bd97104661bb4278b` |
| Отчёт и ТЗ R2 | `dbfa96850cbcd65b8c57ac51f003c95069e5da2d` (MD `f9744fdeb01296fd0056b15b26bfed7e2d492b294999064b68544a224320630d`, JSON `956292f4bbbd66d2bbb72534b0fc134887c5d387076168d5f29a7c662c22ac26`) и `3d388ead4bc56162145f467f0d3e46968020c2f1` |
| Отчёт FreePool и архив | `bbf9a2a1bc8853f49a8b31d9950990e2e23d7442` (MD `9770a2cf59517a6d181b0da76ca43a6af64e35b83ca650a8cab58592880f9de5`); архив `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`, 2 213 829 байт |
| Кандидат | `2c511d828a6972327407b59480b124e3420a3794` |
| Родитель | `d48d219a000af5a0d30f029aadd88ded966073be` |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-youtube-archive-20261221`; `0719d12d71d0f874eba576728e696aca27cca3ff9eeab25feb55e38234d71264` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `f7f06691f5b21967ccbe2796714e13fd9d8b94cd5d495e9a68ca16d090a0f447`; изменены 5 файлов стенда: `docs/helpers/release_selective_probe.py` `9e28427c…`, `docs/helpers/release_web_rollback.py` `30b9a84c…`, `tests/stand/test_machine.py` `af025ee7…`, `tests/test_release_selective_probe.py` `a84beabc…`, `tests/test_release_web_rollback.py` `d8ffc1ab…`; `src/`, `vpn_ui/`, `packaging/`, `third_party/` не менялись относительно R2 |
| SHA-256 `sources.sha256` | `ab85706e487348df1955f727d602549a7d41667946e3e4cda020af945534a11a` |
| Две сборки | обе — `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` SHA-256 `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, **2 214 124 байта**, 766 членов; SHA-256 `.sha256` обеих `c4eb5adc603531dc1cbe6550e2fe9465931cd8b89e8ea66178449b59a73827e6` |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| Xray 26.11.9 / sing-box 1.14.9 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` / `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| Геоданные | `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| База установки и Qt | установка/откат — v0.2.0 (`b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, Qt `567839ff1b755248`); Qt после обновления — `cf5605a30c756242`; Qt после RESTORE/LOCAL_RESTORE — вновь `567839ff1b755248` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, GCC `13.3.0-6ubuntu2~24.04.2`, glibc `2.39-0ubuntu8.13`; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окна VM | подготовка пакетов 23:33:15–23:36:39Z (3 мин 24 с); основной прогон 23:39:01–23:46:00Z (6 мин 59 с); `POWEROFF_REQUEST` 23:45:57Z, QEMU вышел в 23:46:00Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт R2 `dbfa9685…` (MD/JSON) и отчёт FreePool `bbf9a2a1…` в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `d48d219a…`; изменены ровно 5 файлов стенда, 16 модулей/файлов совпали с `modules.sha256`; SHA-256 `candidate.tar`, `sources.sha256`, `parent.tar`; принятый qcow2 и Qt-кеш сверены; оверлей создан из Qt-кеша |
| `TOOLCHAIN` | **PASS** | Ubuntu 24.04 x86_64; `cc`, `make`, `pkg-config`; GCC `13.3.0-6ubuntu2~24.04.2`; glibc `2.39-0ubuntu8.13`; Lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3 |
| `BUILD_NATIVE` | **PASS** | две независимые сборки из одного проверенного `candidate.tar` в новые каталоги (разные `umask` 077 и 022); каждая сверила свой `.sha256` |
| `REPRODUCIBLE` | **PASS** | архивы двух сборок побайтно совпали (`cmp`), SHA-256 обоих `efb08763…`, размер 2 214 124 байта, `.sha256` совпали |
| `DELTA_FREEPOOL` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=2`; изменены только `src/xgw/generator/builder.py` и `src/xgw/zapret2.py`; порядок, метаданные, `nfqws2`, `bundle.json` и остальные члены совпали |
| `DELTA_V020` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=16` — ровно 16 файлов из списка раздела A (два маршрутных модуля + 14 файлов веб-фильтра/отката); порядок/метаданные/`nfqws2`/`bundle.json` совпали |
| `INPUTS` | **PASS** | `sources.sha256` (`ab85706e…`), `candidate.tar` `f7f06691…`, обе сборки/контрольные архивы и `upgrade.tar.gz` `efb08763…`; `baseline.tar.gz` 2 210 773 байта; `xray`, `sing-box`, `geoip.dat`, `geosite.dat`; дополнительно сверены прежние архивы FreePool `8d80e276…` и v0.2.0 `ae5c6b30…` |
| `PACKAGES` | **PASS** | подготовительный гость: `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS`, `PREP_RUN_RC=0`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; инструменты `systemd-nspawn`, `machinectl`, `nsenter`, `ip`, `nft`, `nmcli`, `ufw`, `dnsmasq`, `sstpc`, `curl`, `rg` найдены. Сеть — только у подготовительного гостя |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш не изменились; основной гость с `-nic none` (только `lo`), входной диск `readonly=on` и `ro,noatime`; `qemu-img check` основного оверлея — 0 ошибок (4,52 % allocated, 6,46 % fragmented, end offset 971 571 200); оверлей после подготовки пакетов — 0 ошибок (3,14 % / 7,51 % / 674 889 728) |
| `OFFLINE_GUEST` | **PASS** | `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `OFFLINE_GUEST=PASS`; сетевого адаптера у основного гостя нет |
| `TARGET` | **PASS** | **63 passed, 0 failed, 0 errors, 0 skipped** за 2,99 с, RC=0: `test_noble_stand_cleanup` 6, `test_noble_vm_shutdown` 4, `test_release_panel_snapshot` 23, `test_release_web_rollback` 20, `test_release_selective_probe` 10; JUnit 63/0/0/0 |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed, 0 failed, 0 errors, 0 skipped** за 362,32 с (6:02), RC=0; 16 этапов, 11 отказов; JUnit 1/0/0/0; первый несовпавший этап отсутствует |
| `AUDIT` | **PASS** | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=240 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16`, `AUDIT RC=0`; `JUNIT-AUDIT`: TARGET 63/63, SYSTEM 1/1; оригинальный `SYSTEM-raw.xml` прочитан без изменения прав и совпал с `SYSTEM.xml`; `--selective-routes` подтвердил порядок маркеров и оба JUnit |
| `FILES` | **PASS** | на каждом из 16 этапов `RELEASE_FILES <PHASE> MATCH=636 BUNDLE=MATCH DB=OK`, 16/16; `bundle.json`, `nfqws2`, комплект Zapret2 совпали; `PRAGMA quick_check` — `ok`; 636 файлов и `MATCH=636` |
| `ROUTE_POLICY` | **PASS** | **16/16**: R2 — **2/2** (FRESH, UPGRADE; установленные `builder.py` `39036839…` и `zapret2.py` `c9661d27…`); V020 — **14/14** (PREVIOUS, все 11 отказов, RESTORE, LOCAL_RESTORE; `builder.py` `7bec2135…`, `zapret2.py` `ad301829…`); синтетическая конфигурация в отдельном процессе: диапазон 440–445, отдельное правило `http-in` и общий выход VPN, сохранение выбора FreePool/блокировки, снятие клиентского правила и служебного входа; смешанной версии и неверного пути импорта нет |
| `PANEL_STATE` | **PASS** | `RELEASE_PANEL_SNAPSHOT` 16/16: `EMPTY=1` (FRESH), `PRESERVED=15`, `NEXT_DAY=0`; во всех 16 — `PIN=EMPTY EVENTS=OK`; `RELEASE_PANEL_FIXTURE_SEEDED` ровно один раз; существующие ключи не перезаписывались |
| `REJECTED` | **PASS** | 11 отказов неполного архива: `REJECTED` (`index.html`), `REJECTED_PANEL_CSS`, `REJECTED_PANEL_JS`, `REJECTED_ZAPRET2_HTML`, `REJECTED_ZAPRET2_CSS`, `REJECTED_ZAPRET2_JS`, `REJECTED_SIDEBAR`, `REJECTED_GUI_CATALOG`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`; на каждом — код 1 с указанием отсутствующего файла, без изменения PID/состояний служб, конфигурации, юнитов, `panel.json` и LAN-доступа; `RELEASE_INCOMPLETE_*_REJECTED` — 11; `UNITS_REJECTED_UNCHANGED` подтверждён |
| `GUI` | **PASS** | новый Qt-отпечаток `cf5605a30c756242` — на FRESH и UPGRADE (2/16); базовый `567839ff1b755248` — на PREVIOUS, 11 отказах, RESTORE, LOCAL_RESTORE (14/16); отпечатки различны; после RESTORE/LOCAL_RESTORE восстановлен базовый; 16/16 `RELEASE_GUI_STAMP`; байты модулей и ресурсов сверены с архивом |
| `WEB` | **PASS** | 96 успешных HTTP-ответов (6 × 16): три файла FreePool — `app.css`, `app.js`, `index.html` — и `zapret2.css`, `zapret2.html`, `zapret2.js`; на FRESH/UPGRADE новые байты, на PREVIOUS, 11 отказах, RESTORE, LOCAL_RESTORE — прежние байты v0.2.0; отказы без `app.css` и без `app.js` подтверждены; `RELEASE_PANEL_CSS/JS/HTML` — по 16 совпадений |
| `YOUTUBE_SCOPE` | **PASS** | `youtube_scope=true` только на FRESH и UPGRADE (2/16); на остальных 14 поле отсутствует; `mode=off` везде; переключений режима не было |
| `LAN` | **PASS** | `RELEASE_LAN_SINGBOX_OK`; LAN-доступ через локальный `sing-box 1.14.9`; Xray 26.11.9; внешних подключений нет |
| `DB` | **PASS** | `DB=OK` на всех 16 этапах; `PRAGMA quick_check=ok`; синтетические `netcheck=0.125` и `zapret2_probe_budget={day, bytes=123456}` засеяны один раз и на всех этапах совпали с HTTP-ответом и метаданными SQLite; существующие ключи не перезаписывались |
| `ROLLBACK` | **PASS** | `FRESH_OK`, `UPGRADE_OK`, `RESTORE_OK`, `REMOVAL_OK`; `LOCAL_RESTORE` после перезагрузки контейнера восстановил базовые юниты и их метаданные, конфигурацию, `panel.json` и прежние байты v0.2.0; `UNITS_LOCAL_MODEL_OK`, `UNITS_EFFECTIVE_OK`, `UNITS_BASELINE_OK`, `UNITS_BACKUP_OK`, `UNITS_LOCAL_RESTORE_OK`; `uninstall` вернул исходный снимок; R2-код после отката заменён на V020 и удалён |
| `CLEANUP` | **PASS** | `CLEANUP RC=0`, `CLEANUP_FINAL RC=0`; `CLEANUP-BEFORE`/`CLEANUP-AFTER` PASS; пустой каталог корня стенда удалён `rmdir` по точному пути; `MACHINE_ROOT_LEFTOVERS=0`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; `Xvfb`, `systemd-nspawn`, `machinectl`, `sing-box`, `xray`, `nfqws2`, `dnsmasq`, `pytest`, `test_machine`, `test_release_selective_probe`, `test_release_web_rollback`, `release_selective_probe`, `release_web_rollback` — 0; `XGW_UNITS=0`, `MACHINECTL_LIST=0`, `IP_NETNS=0`; признаков установки XGW нет |
| `SHUTDOWN` | **PASS** | подготовительный гость выключен штатно (`POWEROFF_RC=0`), QEMU RC=0; основной — один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `INPUTS_AFTER_RC=0`; `serial.log` SHA-256 `6c414371e1a16c40fe3552c054da22462828310bb636efaae332a72e96370f42` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, процессам, журналам и настройкам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | установка на хост/рабочий шлюз, перезапуск служб, слияние, тег, выпуск и замена прежних архивов не выполнялись; всё исполнение — только внутри одноразовой VM |

## 16 этапов, R2/V020, Qt, веб-ресурсы и откат

Порядок этапов: `FRESH` → `PREVIOUS` → `REJECTED` → `REJECTED_PANEL_CSS` →
`REJECTED_PANEL_JS` → `REJECTED_ZAPRET2_HTML` → `REJECTED_ZAPRET2_CSS` →
`REJECTED_ZAPRET2_JS` → `REJECTED_SIDEBAR` → `REJECTED_GUI_CATALOG` →
`REJECTED_GUI_MAP` → `REJECTED_GUI_WINDOW` → `REJECTED_GUI_LOCATIONS` →
`UPGRADE` → `RESTORE` → `LOCAL_RESTORE`.

На каждом этапе подтверждены 636/636 файлов, `bundle.json`, `nfqws2`, комплект
Zapret2, `DB=OK`, шесть HTTP-ответов, состояние панели, 15 хешей модулей и
ресурсов (240 = 15 × 16) и метка поведения установленного кода.

**Маршрутизация (`ROUTE_POLICY=16`).** На FRESH и UPGRADE установленный код
R2: `builder.py` `39036839…`, `zapret2.py` `c9661d27…` — **R2 2/2**; на
PREVIOUS, 11 отказах, RESTORE и LOCAL_RESTORE — V020: `builder.py` `7bec2135…`,
`zapret2.py` `ad301829…` — **V020 14/14**. Синтетическая конфигурация в
отдельном процессе Python подтвердила порядок маршрутов с диапазоном 440–445,
отдельным правилом для `http-in` и общим выходом VPN, сохранение выбора
FreePool или блокировки, снятие клиентского правила и удаление служебного
входа; смешанной версии и чужого пути импорта нет.

**Qt и Web.** Два отпечатка: `cf5605a30c756242` на FRESH/UPGRADE (2/2) и
`567839ff1b755248` на остальных 14/14; после RESTORE/LOCAL_RESTORE вернулся
базовый. Три файла FreePool — `app.css`, `app.js`, `index.html` — выдавались
на **каждом** из 16 этапов; на FRESH/UPGRADE это новые байты, на остальных —
прежние v0.2.0 (`9b31d20a…`, `57bc6868…`, `cd03f142…`); отказ без `app.css` и
без `app.js` отдельно подтверждён. `youtube_scope=true` только на FRESH и
UPGRADE; на остальных 14 поле отсутствует, `mode=off`. LAN прошёл через
локальный `sing-box 1.14.9`; `DB=OK` на всех 16 этапах, `PRAGMA
quick_check=ok`, существующие ключи не перезаписывались.

**Откат и удаление.** `FRESH_OK`, `UPGRADE_OK`, `RESTORE_OK`, `LOCAL_RESTORE`
(после перезагрузки контейнера) и `REMOVAL_OK`; восстановлены базовые юниты и
их метаданные, конфигурация, `panel.json` и прежние байты; после удаления
стенд вернулся к исходному снимку v0.2.0.

## JUnit, журналы и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `TARGET.xml` | 63 passed, 0 failed/errors/skipped | `f7c306a861b05484681cf2813dc388dd6c1f88a733ed6d5a3cf053c4031bb8c4` |
| `SYSTEM.xml` / `SYSTEM-raw.xml` | 1 passed, 0 failed/errors/skipped | `752c65fa4391500b19a0d786cd97175f50e05964e878e859931fee0394ae9845` |
| `TARGET.log` | 63 passed in 2.99s | `1adc31b383d84621b969ff2f6ac3ecac0a917ba1fca14ea332c266b84ef130bd` |
| `SYSTEM.log` | 1 passed in 362.32s | `5d6abed0aeff97bffde59d3445af40ccb7fd59843df6cba8a5c86901fe62d617` |
| `AUDIT.log` | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=240 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16` | `51dfd97998e3044a57b42afb8b8fe42ab063711851e9f621ce15f27a9b14f1cd` |
| `JUNIT-AUDIT.log` | `JUNIT_AUDIT=PASS`; TARGET 63/63, SYSTEM 1/1 | `6d313203b2c2f6af67fb8d798bf4e382004b92e19b79760fea4f9175e03c9879` |
| `CLEANUP-BEFORE.json` / `CLEANUP-AFTER.json` | оба PASS | `1a0da45f07a99e77612ee3a15d486fee3dc4794f6a75e1ebe75647617280f982` / `21d968e6fe0126fb2bbc609a6946781f7c9d14131f5bca63a56f4d8a19024d1a` |
| `PACKAGES.log` | `PACKAGES=PASS`, `OFFLINE_GUEST=PASS` | `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `serial.log` (основной) | — | `6c414371e1a16c40fe3552c054da22462828310bb636efaae332a72e96370f42` |
| `prep-serial.log` | — | `253b94fcdbfd06699cb7cef565b21f1c37df3fe55cefc3e39ae7a4429847f564` |
| `IMAGE-CHECK` основной / подготовки | 0 ошибок | `1337ff965c772499ab26ab22b703dd3d003a8c748f5032e5d6018d4a9a604c45` / `7df7a6c27eb45eb56e0e17242e3a2d938ecdbcf7ffe043e5e5d756613bc350fe` |
| `SHUTDOWN.json` | `state=PASS` | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| Сборки и контрольные архивы | — | новые обе `efb08763…` (2 214 124 байта), `.sha256` `c4eb5adc…`; FreePool `8d80e276…` (2 213 829); v0.2.0 `ae5c6b30…` (2 210 773); `candidate.tar` `f7f06691…`; `parent.tar` `28cf069e…`; `sources.sha256` `ab85706e…`; бандл `0719d12d…` |

## Отклонения обвязки и первый результат

Единственный прогон `TARGET`/`SYSTEM`/`AUDIT` — **PASS с первого раза**;
повторов VM не было. До/после VM обвязка допускала две исправимые заминки,
на результат не повлиявшие:

1. Первый запуск `build-data.sh` не нашёл в каталоге входов `baseline.tar.gz`
   и бинарники/геоданные: они ещё не были установлены по разделу C. Входы
   установлены из сохранённых материалов, `sources.sha256` и размеры сверены;
   основная VM запущена после этого и прошла.
2. Проверка раздела E сначала не нашла `shutdown.py` (он не был скопирован из
   коммита кандидата) и запускала сверку `cache.sha256` не из каталога кеша;
   `shutdown.py` создан и сверен (SHA-256 `c4907f42…`), кеш сверен из своего
   каталога. Это выполнено после штатного выхода QEMU без перезапуска VM;
   `SHUTDOWN.json` — PASS.

Блокировок не было; первый результат каждой фазы сохранён.

## Изоляция, сохранность и выключение

Подготовительный и основной гости работали на одном дочернем оверлее принятого
Qt-кеша. Сетевые обращения были только у подготовительного гостя (штатный apt
для пакетов стенда); основной гость — с `-nic none` (только `lo`), входной диск
`readonly=on` и `ro,noatime`, вложенный стенд использовал локальную имитацию
сети; реальных запросов к YouTube, VPN, оператору и внешним сервисам не было.
Входные суммы сверены после (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш,
прежние архивы и их суммы не изменились; `boot_id` до/после совпал (значение не
публикуется). Временные диски, seed, оверлей, pin-каталог и рабочие каталоги
стенда удалены; обе новые сборки, оба контрольных архива, `candidate.tar`,
`parent.tar`, бинарники/геоданные, JUnit, журналы, `AUDIT.log`, JSON очистки и
исходники сохранены вне временного каталога. На хосте `sudo`, `renice`/`chrt`,
команды systemd и обращения к рабочему шлюзу не выполнялись.

## Вывод

**Итог — PASS.** Обе сборки воспроизводимы (`efb08763…`, 2 214 124 байта,
766 членов), дельты 2/16 верны; `TARGET` 63/63, `SYSTEM` 1/1 на 16 этапах и 11
отказах; `AUDIT=PASS` с `ROUTE_POLICY=16` (R2 2/2, V020 14/14), `FILES`
636/636, `PANEL_STATE` 16 (EMPTY 1 / PRESERVED 15 / NEXT_DAY 0), Qt
`cf5605a30c756242` → `567839ff1b755248`, три файла FreePool на каждом этапе,
`YOUTUBE_SCOPE` только FRESH/UPGRADE, LAN `sing-box`, `DB=OK`, `ROLLBACK`
(RESTORE + LOCAL_RESTORE + REMOVAL), `CLEANUP` и `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — SKIPPED;
рабочая установка и слияние не выполнялись; `SYSTEMD_RELOAD_PENDING` остаётся
за владельцем. Реальное воспроизведение YouTube и готовность рабочего шлюза не
оценивались; обновление плана — за разработчиком.
