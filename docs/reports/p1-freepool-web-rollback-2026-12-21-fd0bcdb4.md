# ThinkCentre · P1 · Установка и откат архива с веб-фильтром FreePool в одноразовой VM

Проведена системная репетиция перехода установленной v0.2.0 (архив `ae5c6b30…`,
2 210 773 байта) на новый архив `8d80e276…` (2 213 829 байт) и отката обратно в
одноразовой Noble VM с вложенным `systemd-nspawn` стендом. Кандидат `fd0bcdb4`
меняет только стенд, помощник аудита и его тесты; поставка не пересобиралась.
Результаты: **`TARGET` 53/53**, **`SYSTEM` 1/1** на **16 этапах** (пять
основных состояний и 11 отказов неполного архива), `SYSTEM` — 316,81 с,
**`AUDIT=PASS`**: `PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=208
PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0`; `FILES` — 636/636 на каждом
этапе, `DB=OK`; все три файла FreePool (`app.css`, `app.js`, `index.html`)
выдавались на каждом из 16 этапов; после `RESTORE` и `LOCAL_RESTORE`
восстановлены прежние байты v0.2.0, локальные юниты и их метаданные; Qt-отпечатки
`a25bf7a2a0e6be0b` (новый) на FRESH/UPGRADE и `567839ff1b755248` (базовый) на
остальных, с восстановлением исходного; `CLEANUP` и `SHUTDOWN` — PASS. **Итог
— PASS.** Первый и единственный прогон `SYSTEM`/`TARGET`/`AUDIT` прошёл без
отказов и без отклонений обвязки. `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`; рабочая установка, службы, панель, БД, журналы и резервная
копия не затрагивались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Оба
архива и суммы сохранены вне временного каталога.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-web-rollback-2026-12-21-fd0bcdb4` |
| SHA ТЗ (коммит карточки и бандла) | `5a16402b6bf36d9f3afb5be68c2f2b85a6396f01` |
| Отчёт архива и его ТЗ | `3438f4649edaf3035e18496dcf444c1d7766ef58` (`2026-12-21T1805Z_p1-freepool-web-archive.md`, SHA-256 `d54f8e673a55dfd5ef2130ab43cd7fad80d39c38e2186bbeab15be97829b6848`) и `9ff3e9f790e011c04fe81c125a12bbbb164da36d` |
| Отчёт повтора и его ТЗ | `288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc` (MD SHA-256 `f2636a9133e246c7fee0da3429f39df475846b2876d7a747e5de832c0775baf0`, JSON `ae274bf0bd351f8eefd1139749bd19961cdaab910931e3b079bd9d7d92e82174`) и `c39bd689f81a98f32b2fd6b2cfc9649752d19473` |
| Кандидат | `fd0bcdb4c342b5a33bdc51d48b91e52d881379d3` |
| Родитель и кандидат архива | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-web-rollback-20261221`; `1e84cb9d39be9868a9955a86d4ee1eceb7dc6f2f9355dc2a728535d01bc083a6` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `689221358e2fa1791ce79484d6686b869768dc42049a54cda716453504c0cd0c`; изменены ровно 3 файла: `tests/stand/test_machine.py` `842078d68916f63fac02e4dc525d1536548c726948afed88a86c81dc3117453b`, `docs/helpers/release_web_rollback.py` `69c364ef0b375a63bc05ec305784a7b8ed43fd89c0a7fb2e3bb28cfcd5c2a04f`, `tests/test_release_web_rollback.py` `6787624df94d991d38589c30f915d8b8d6650f90faea3f0cbedce44bb70f39d5`; `src`, `vpn_ui`, `packaging`, `third_party` не менялись |
| Архив обновления | `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`, **2 213 829 байт** |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, **2 210 773 байта** |
| Xray 26.11.9 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9 | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| Геоданные | `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| SHA-256 `sources.sha256` | `d2164206c5908afcfff56ba796e9bcbf42f1c1a3fbd9aea6c51aef40991b4e34` (7 входов + candidate) |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — не менялся |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялся |
| Помощник завершения VM | `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окна VM | подготовка пакетов 18:44:48–18:48:27Z (3 мин 39 с); основной прогон 18:49:54–18:56:12Z (6 мин 18 с; старт гостя 18:50:34Z); `TARGET` 2,66 с, `SYSTEM` 316,81 с |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт архива (`3438f464…`) и его отчёт (`9ff3e9f7…`), отчёт повтора (`288ad6c4…`) и его ТЗ (`c39bd689…`) в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `bcb802ca…`; изменены ровно 3 файла, SHA-256 `test_machine.py`, помощника и теста совпали; `candidate.tar`, `sources.sha256` (`d2164206…`), baseline/upgrade (размеры 2 210 773 / 2 213 829), `xray`, `sing-box`, `geoip.dat`, `geosite.dat` сверены; `shutdown.py`, принятый qcow2, Qt-кеш сверены; создан оверлей `trial.qcow2` из Qt-кеша (`TRIAL.json` `7b0e8ca5…`) |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до и после; основной гость с `-nic none` (только `lo`), входной диск `readonly=on` и `ro,noatime`; `qemu-img check` основного оверлея после выключения — 0 ошибок (4,60 % allocated, 6,81 % fragmented, end offset 990 052 352); оверлей после подготовки пакетов — 0 ошибок (3,58 % / 8,08 % / 770 506 752) |
| `PACKAGES` | **PASS** | подготовительный проход в дочернем оверлее: `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS`, `PREP_RUN_RC=0`, `PREP_QEMU_RC=0`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; все инструменты (`systemd-nspawn`, `machinectl`, `nsenter`, `ip`, `nft`, `nmcli`, `ufw`, `dnsmasq`, `sstpc`, `curl`, `rg`, `unzip`) найдены. Сетевые обращения были только у подготовительного гостя (штатный apt); основной гость и стенд — без сети |
| `OFFLINE_GUEST` | **PASS** | в основном госте `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; сетевого адаптера нет |
| `TARGET` | **PASS** | **53 passed, 0 failed, 0 errors, 0 skipped** (2,66 с), RC=0: `test_noble_stand_cleanup.py` 6, `test_noble_vm_shutdown.py` 4, `test_release_panel_snapshot.py` 23, `test_release_web_rollback.py` 20; JUnit 53/0/0/0 |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed, 0 failed, 0 errors, 0 skipped** (316,81 с / 5:16), RC=0; 16 этапов, 11 отказов неполного архива; первый несовпавший этап отсутствует |
| `AUDIT` | **PASS** | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=208 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0`, `AUDIT RC=0`; `JUNIT_AUDIT=PASS`: TARGET 53/53, SYSTEM 1/1; оригинальный `SYSTEM-raw.xml` прочитан без изменения прав и совпал с `SYSTEM.xml` |
| `FILES` | **PASS** | на каждом из 16 этапов `RELEASE_FILES <PHASE> MATCH=636 BUNDLE=MATCH DB=OK` — 16/16; `bundle.json`, `nfqws2` и комплект Zapret2 совпали; SQLite `quick_check` — `ok`; 636 файлов и `MATCH=636` подтверждены на всех этапах |
| `PANEL_STATE` | **PASS** | `RELEASE_PANEL_SNAPSHOT` на всех 16 этапах: `EMPTY=1` (FRESH), `PRESERVED=15`, `NEXT_DAY=0` (перехода через полночь UTC в этом прогоне не было; логика полуночи покрыта тестами `TARGET`); во всех 16 — `PIN=EMPTY EVENTS=OK`; `RELEASE_PANEL_FIXTURE_SEEDED` — ровно один раз; существующие ключи не перезаписывались |
| `REJECTED` | **PASS** | 11 отказов неполного архива: `REJECTED` (нет `index.html`), `REJECTED_PANEL_CSS`, `REJECTED_PANEL_JS`, `REJECTED_ZAPRET2_HTML`, `REJECTED_ZAPRET2_CSS`, `REJECTED_ZAPRET2_JS`, `REJECTED_SIDEBAR`, `REJECTED_GUI_CATALOG`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`; на каждом `install.sh` вернул 1 с указанием отсутствующего ресурса, PID/состояния служб, конфигурация, `panel.json`, LAN-доступ через VPN и установленные юниты сохранены; все 11 маркеров `RELEASE_INCOMPLETE_*_REJECTED` — по одному разу; `UNITS_REJECTED_UNCHANGED` подтверждён |
| `GUI` | **PASS** | новый Qt-отпечаток `a25bf7a2a0e6be0b` — на FRESH и UPGRADE; базовый `567839ff1b755248` — на PREVIOUS, всех 11 отказах, RESTORE и LOCAL_RESTORE; отпечатки различны; после отката восстановлен базовый; `RELEASE_GUI_STAMP` — 16/16; байты установленных модулей и `app.js` сверены с архивом на каждом этапе |
| `WEB` | **PASS** | 96 успешных HTTP-ответов (6 на каждый из 16 этапов): все три файла FreePool — `app.css`, `app.js`, `index.html` — и `zapret2.css`, `zapret2.html`, `zapret2.js`; `RELEASE_PANEL_CSS`/`RELEASE_PANEL_JS`/`RELEASE_PANEL_HTML` — по 16 совпадений SHA-256. На FRESH и UPGRADE: `app.css` `57af2e0d…`, `app.js` `b780e866…`, `index.html` `c1828d0d…`; на PREVIOUS, 11 отказах, RESTORE и LOCAL_RESTORE — прежние `9b31d20a…`, `57bc6868…`, `cd03f142…`; коды 200 и совпадение байтов с установленными/исходными ресурсами |
| `YOUTUBE_SCOPE` | **PASS** | `youtube_scope=true` только на FRESH и UPGRADE (2 этапа); на остальных 14 поле отсутствует; `mode=off` во всех 16; `RELEASE_YOUTUBE_SCOPE` — 16/16; команды переключения режима не отправлялись |
| `LAN` | **PASS** | `RELEASE_LAN_SINGBOX_OK`; LAN-запрос прошёл через локальный VPN-выход с `sing-box 1.14.9`; Xray 26.11.9; внешних запросов к реальным подпискам и сайтам не выполнялось |
| `DB` | **PASS** | `DB=OK` на всех 16 этапах; `PRAGMA quick_check` = `ok`; синтетические записи `netcheck=0.125` и `zapret2_probe_budget={day, bytes=123456}` засеяны один раз в существующую БД после установки v0.2.0 и на всех этапах совпали с HTTP-ответом; существующие ключи не перезаписывались; закрепление пустое, события доступны |
| `ROLLBACK` | **PASS** | `FRESH_OK`, `UPGRADE_OK`, `RESTORE_OK`, `REMOVAL_OK`; `LOCAL_RESTORE` после перезагрузки контейнера — восстановлены базовые юниты и их метаданные, конфигурация, `panel.json` и прежние байты v0.2.0; `UNITS_LOCAL_MODEL_OK`, `UNITS_EFFECTIVE_OK`, `UNITS_BASELINE_OK`, `UNITS_BACKUP_OK`, `UNITS_LOCAL_RESTORE_OK`; `uninstall` вернул систему к исходному снимку |
| `CLEANUP` | **PASS** | `CLEANUP RC=0`, `CLEANUP_FINAL RC=0`; `CLEANUP-BEFORE`/`CLEANUP-AFTER` PASS (пустые `remaining`); по карточке после успешного наблюдения удалён только оставшийся пустой каталог корня стенда (`rmdir` по точному пути); `MACHINE_ROOT_LEFTOVERS=0`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; `Xvfb`, `systemd-nspawn`, `machinectl`, `sing-box`, `xray`, `nfqws2`, `dnsmasq`, `pytest`, `test_machine`, `test_release_web_rollback` — 0; `XGW_UNITS=0`, `MACHINECTL_LIST=0`, `IP_NETNS=0`; признаков установки XGW нет (все контрольные каталоги отсутствуют) |
| `SHUTDOWN` | **PASS** | подготовительный гость выключен штатно (`POWEROFF_RC=0`), QEMU RC=0; основной гость — один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `POWEROFF_REQUEST` 18:56:10Z, `reboot: Power down` через ≈3,1 с, QEMU вышел в 18:56:12Z; `BOOT_ID_SAME=1`, `INPUTS_AFTER_RC=0`, входы/образы/кеши сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя (подготовка пакетов, вложенный стенд, выключение) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, БД, журналам, трафику и резервной копии отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | установка на хост/рабочий шлюз, перезапуск служб, слияние, тег, выпуск и замена прежних архивов не выполнялись; всё исполнение — только внутри одноразовой VM |

## 16 этапов, 11 отказов и три файла FreePool

Порядок этапов: `FRESH` → `PREVIOUS` → `REJECTED` → `REJECTED_PANEL_CSS` →
`REJECTED_PANEL_JS` → `REJECTED_ZAPRET2_HTML` → `REJECTED_ZAPRET2_CSS` →
`REJECTED_ZAPRET2_JS` → `REJECTED_SIDEBAR` → `REJECTED_GUI_CATALOG` →
`REJECTED_GUI_MAP` → `REJECTED_GUI_WINDOW` → `REJECTED_GUI_LOCATIONS` →
`UPGRADE` → `RESTORE` → `LOCAL_RESTORE`.

На каждом из 16 этапов подтверждены 636/636 файлов, `bundle.json`, `nfqws2`,
комплект Zapret2, `DB=OK`, 6 HTTP-ответов с веб-ресурсами, маркер состояния
панели и 13 хешей кода/ресурсов (всего 208 = 13 × 16). Три файла FreePool —
`app.css`, `app.js`, `index.html` — выдавались и сверялись на **каждом** из 16
этапов: на `FRESH` и `UPGRADE` это новые байты (`57af2e0d…`, `b780e866…`,
`c1828d0d…`), на `PREVIOUS`, 11 отказах, `RESTORE` и `LOCAL_RESTORE` — прежние
(`9b31d20a…`, `57bc6868…`, `cd03f142…`); после отката и локального
восстановления вернулись именно прежние байты.

Одиннадцать отказов неполного архива проверены по одному разу: отсутствие
`index.html`, `app.css`, `app.js`, `zapret2.html`, `zapret2.css`,
`zapret2.js`, `sidebar.py`, `catalog.py`, `map_points.json`, `window.py`,
`locations.py`. В каждом случае установка вернула код 1 и сообщила об
отсутствующем ресурсе, не изменив PID и состояние служб, конфигурацию,
`panel.json`, LAN-доступ через VPN и установленные юниты.

**Qt и откат.** Новый отпечаток `a25bf7a2a0e6be0b` появился на `FRESH` и
подтверждён на `UPGRADE`; базовый `567839ff1b755248` сохранялся на `PREVIOUS`,
всех 11 отказах, `RESTORE` и `LOCAL_RESTORE`. После `RESTORE` и `LOCAL_RESTORE`
(с перезагрузкой контейнера) восстановлены базовые версии `panel.py`/
`panel_netcheck.py`, базовые юниты и их метаданные, конфигурация и `panel.json`;
`REMOVAL_OK` подтвердил возврат к исходному снимку после `uninstall`.

**LAN, DB, YOUTUBE_SCOPE.** LAN-проверка прошла через локальный `sing-box
1.14.9` (`RELEASE_LAN_SINGBOX_OK`), Xray — 26.11.9. `DB=OK` на всех 16 этапах;
`PRAGMA quick_check` — `ok`; записи `netcheck=0.125` и
`zapret2_probe_budget={day, bytes=123456}` засеяны один раз и на всех этапах
совпали с HTTP-ответом; существующие ключи не перезаписывались. Поле
`youtube_scope=true` присутствует только на `FRESH` и `UPGRADE`; на остальных
14 поле отсутствует, `mode=off` везде; переключений режима не было.

## JUnit, журналы и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `TARGET.xml` | 53 passed, 0 failed, 0 errors, 0 skipped | `9748f9347a9fc8732721a9b2ab1b8083ca3fce9498731e17bbdcf5376f259786` |
| `SYSTEM.xml` / `SYSTEM-raw.xml` | 1 passed, 0 failed, 0 errors, 0 skipped | `d2dc32bce3cffe15dcca5b2017d254d57b0fc2151f1a2d1b030494018bf9e812` |
| `TARGET.log` | 53 passed in 2.66s | `32da214b9a4aa0db0c0ee0560ae93bfa129969b7e2b2a6239bf8d46f151f77d7` |
| `SYSTEM.log` | 1 passed in 316.81s | `d63ddafadf6ca08a29abf6c5b793a21faeb0aff679942a76fd488b70db8e7e4a` |
| `AUDIT.log` | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=208 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0` | `2c870b5fa80856a861fb9a7c2d06a2e0cde0355e374adbfbfc939064f377da1c` |
| `JUNIT-AUDIT.log` | `JUNIT_AUDIT=PASS`; TARGET 53/53, SYSTEM 1/1 | `b42393514b6d22026378f4b717e23aa849c69f182f2ea4b6e8f16681415a8c92` |
| `CLEANUP-BEFORE.json` / `CLEANUP-AFTER.json` | оба PASS, `remaining` пуст | `0977f8279d67ab5bc3374bb48176e308251bee9d356b24236aae56d44a9af5b4` / `36919656ab2c040f86b4dc230c4d171838496ea2d35c50c5a3def1881edf9afb` |
| `PACKAGES.log` | `PACKAGES=PASS`, `OFFLINE_GUEST=PASS` | `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| Последовательный журнал основного гостя | — | `94f20d8c89ba24e29549fe2b78179c1a946da2ab5c765f68bb9bfa6161d92894` |
| Последовательный журнал подготовки | — | `f54d7879991a1ea09366cbfba845c3a9bf75fe0c17c6957a07b19a4f1670f8d4` |
| `IMAGE-CHECK` основного / подготовки | 0 ошибок | `0ac14665696397763843a62ee8a682e792cc1b5a559d1b6d750505e3eda61939` / `53e94b750468144c61b932797bac524bd5bcc0fa164821260aef19273395d6a5` |
| `SHUTDOWN.json` | `state=PASS` | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SYSTEM.log`/`TARGET.log`/`PACKAGES.log` подготовки | — | APT-логи: `bdb9db01931deb7840aaf4cb840f4f8f7541b2676f54b4ff4669b6df7dae0112` (install), `b88ff8ad5983f6267aa5f960fd3268e8ebc1e3506241cef4abaab0679503b6a5` (update), `5bd02088df64c6848edf0ce2c48ec3203f6b393e5bd69ace02ac662753b6be7f` (packages) |
| Входы и архивы | — | baseline `ae5c6b30…`; upgrade `8d80e276…`; candidate.tar `68922135…`; sources.sha256 `d2164206…`; xray `e87bce58…`; sing-box `82b7f19e…`; geoip `283119b5…`; geosite `daaae976…`; бандл `1e84cb9d…` |

## Изоляция, сохранность и выключение

Подготовительный и основной гости работали на одном дочернем оверлее принятого
Qt-кеша. Сетевые обращения были только у подготовительного гостя (штатный apt
для установки пакетов стенда); основной гость запущен с `-nic none` (только
`lo`), входной диск — `readonly=on` и `ro,noatime`, вложенный `systemd-nspawn`
использовал локальные фикстуры; запросов к реальным подпискам, сайтам и
рабочему шлюзу не было. Входные суммы сверены до и после (`INPUTS_AFTER_RC=0`);
принятый qcow2, Qt-кеш, архивы, бинарники ядер и геоданные не изменились;
`boot_id` до/после совпал (значение не публикуется). Информация о состоянии
стенда, `panel.json`, юнитах и БД осталась локально; в отчёт не включены пути,
URL входа, учётные данные, cookie/токены и сырые журналы.

Основной гость выключен одним `sudo -n systemctl poweroff` (`POWEROFF_RC=0`),
QEMU завершился с RC=0; `qemu-img check` — 0 ошибок; помощник завершения —
PASS. Временные диски, seed-ISO, оверлей, pin-каталог, входной диск и рабочие
каталоги стенда удалены; пустой каталог корня стенда удалён по точному пути в
рамках карточки; оба архива (`baseline.tar.gz`, `upgrade.tar.gz`), их суммы,
`candidate.tar`, бинарники/геоданные, JUnit, `SYSTEM.log`, `AUDIT.log`,
`CLEANUP-*.json` и исходники кандидата сохранены вне временного каталога. На
хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочей установке
не выполнялись.

## Вывод

**Итог — PASS.** Системная репетиция v0.2.0 → `8d80e276…` (фильтр «Отвечают»)
→ v0.2.0 прошла в одноразовой VM: `TARGET` 53/53, `SYSTEM` 1/1 на 16 этапах и
11 отказах, `AUDIT=PASS` (`PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=208
PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0`), `FILES` 636/636, `DB=OK`,
все три файла FreePool на каждом этапе, `YOUTUBE_SCOPE` только на FRESH/UPGRADE,
Qt-отпечатки `a25bf7a2a0e6be0b` → `567839ff1b755248` с восстановлением
исходного, LAN через `sing-box`, `ROLLBACK` (RESTORE + LOCAL_RESTORE),
`CLEANUP` и `SHUTDOWN` — PASS. Отклонений обвязки и первых неудачных прогонов
не было. `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; рабочая установка и слияние не
выполнялись, `SYSTEMD_RELOAD_PENDING` остаётся за владельцем.
