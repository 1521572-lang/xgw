# ThinkCentre · P1 · Установка и откат архива с исправлением панели в VM

Проведена системная репетиция перехода с установленной v0.2.0 (архив `ae5c6b30…`,
2 210 773 байта) на собранный архив с исправлением панели (`7925cdf1…`,
2 212 910 байт), а также отката на v0.2.0 в одноразовой Noble VM с вложенным
`systemd-nspawn` стендом. Кандидат `908d8683` меняет только стенд, его помощник
и тесты; архив и код поставки не пересобирались. Результаты: **`TARGET` 33/33**,
**`SYSTEM` 1/1** (14 этапов: FRESH, PREVIOUS, 9 отказов неполного архива,
UPGRADE, RESTORE, LOCAL_RESTORE), `CARD_C_RC=0`, **`AUDIT=PASS`** (14 этапов,
9 отказов, 70 HTTP-ответов, 182 хеша кода/ресурсов, 14 маркеров панели),
`FILES` 636/636 на каждом этапе, `DB=OK`, `PANEL_STATE`: EMPTY 1 / PRESERVED 13 /
NEXT_DAY 0, `YOUTUBE_SCOPE=TRUE` только на FRESH и UPGRADE, Qt-отпечатки
`a25bf7a2a0e6be0b` (новый) и `567839ff1b755248` (базовый) с восстановлением
исходного, `LAN_SINGBOX_OK`, `ROLLBACK` — RESTORE и LOCAL_RESTORE, `CLEANUP` и
`SHUTDOWN` — PASS. **Итог — PASS.** В рабочую установку ничего не устанавливалось
и не сливалось: `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; допуск рабочего
шлюза по `SYSTEMD_RELOAD_PENDING` остаётся открытым. Ниже отдельно описаны две
технические заминки нашей обвязки (аудит в первом проходе и пустой каталог корня
стенда), исправленные без повторного запуска `SYSTEM`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-snapshot-rollback-2026-12-21-908d8683` |
| SHA ТЗ (коммит карточки и бандла) | `2b4416ca18b91a4ce8e1c5d1099bbe9d08bfed47` |
| Отчёт и ТЗ приёмки архива | отчёт `43812c80063433bc578274d2d8ac5ba72b51b222` (`2026-12-21T1000Z_p1-panel-snapshot-archive.md`); ТЗ `c3b551e497cf6ebfaadbff23b708bcfb308ee2b3` |
| Предыдущий отчёт по единому снимку | `0bf9e7be5b470ce5f0cf501d8bae0ec7327dcc84` (`2026-12-21T0905Z_p2-panel-state-single-snapshot.md`) — в истории ТЗ |
| База по последнему отчёту установки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`; базовый Qt-отпечаток `567839ff1b755248` |
| Кандидат | `908d8683115d649937ee6997076a9820c1950e3a` |
| Родитель, кандидат архива | `a25e235f6ffe66ff9d935928684194a5c3382c75` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/panel-snapshot-rollback-20261221`; `660c5884bfda8a80916082493d9816290a92f780fde36dddf24c7b9c07db5d79` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `92e8e9c653d9701089fbcbe0e83c1d562844ac9493c6cdf93314c68d2080e253`; изменены ровно 3 файла: `docs/helpers/release_panel_snapshot.py`, `tests/stand/test_machine.py`, `tests/test_release_panel_snapshot.py` |
| SHA-256 изменённых исходников | `tests/stand/test_machine.py` `bfffc06bbadaa265e52da551b68867d3d3abddf20addfa02eafb6d63b6778f3c`; `docs/helpers/release_panel_snapshot.py` `74900a06c679eb0436a82170cecc0303957f5667750a66dc6258480aa9afb13e`; `tests/test_release_panel_snapshot.py` `8878f46c1f53165b9e17cd4efe6a1c57bbe3b1d7400bfa5116a823bf8bc53406` |
| SHA-256 sources.sha256 | `2a89437e74ae196a31e6fc9863d7debf4367139087a1d9c263031a1414f1de40` |
| Базовый архив v0.2.0 | SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, **2 210 773 байта** |
| Архив обновления | SHA-256 `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`, **2 212 910 байт** |
| Xray 26.11.9 | SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`, 35 434 620 байт |
| sing-box 1.14.9 | SHA-256 `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f`, 82 034 917 байт |
| Геоданные | `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены |
| Помощник завершения VM | `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8` (`noble_vm_shutdown.py`, коммит `5644b552…`) |
| SHA-256 JUnit | `TARGET.xml` `cab898b2a6daf4055f8d3054bcfb12ea3816500dd470ce259686bd95b6aab05a`; `SYSTEM.xml` `b9afe797a63ad3618a4da1fd56913e0dbeceb8629cfacf705de396a49369eca6` |
| SHA-256 журналов | `SYSTEM.log` `3c5cd677e29ed0672ef68ced19ec80d8400811e55ab9448350d17aeb8b6b6d0f`; `TARGET.log` `6bbce25274fabc5aa103e1216b9daf682c61a3353105c37a2bd7341120e43439`; исправленный `AUDIT.log` `3cb67d36bd4b762d12808448dfede303b14a1f6a35d0891e5545f1c1031ad4fd` |
| SHA-256 последовательного журнала VM | `319cd5ae014472e5f9b7ccf17f403af2ef4d98e65fd9851ce5bc85add2b15799` (основной прогон); `fea592aff3be679cf6166d83fb5b7e0c97d4f1d58df8e88b8e6b8ef1b424c0d4` (проход очистки/аудита) |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до и после опыта совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | подготовка 10:29:45–10:36:57Z (7 мин 12 с); основной прогон 10:37:38–10:50:31Z (12 мин 53 с), старт гостя 10:38:58Z; проход очистки/аудита 10:52:51–10:54:25Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт приёмки архива (`43812c80…`) и его отчёт (`c3b551e4…`) в истории; отчёт R2 единого снимка (`0bf9e7be…`) — предок; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `a25e235f…`; изменены ровно три файла; SHA-256 `test_machine.py` и `release_panel_snapshot.py`/теста совпали; `candidate.tar`, `sources.sha256`, оба архива, `xray`, `sing-box`, `geoip.dat`, `geosite.dat` сверены (7 сумм); создан оверлей `system.qcow2` от принятого qcow2 |
| `IMAGE` | **PASS** | принятый qcow2 и кеш Qt сверены до запуска и после выключения; гость с `-nic none` (только `lo`), входной диск `readonly=on` и `ro,noatime`; `qemu-img check` после очистки — 0 ошибок (allocated 4,43 %, fragmented 7,37 %, end offset 951 910 400) |
| `PACKAGES` | **PASS** | подготовительный проход в дочернем оверлее: `apt-get update` RC=0, `apt-get install` RC=0, `PACKAGES_SETUP=PASS`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; все требуемые инструменты найдены |
| `OFFLINE_GUEST` | **PASS** | в измерительном госте `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует |
| `TARGET` | **PASS** | `tests/test_noble_stand_cleanup.py` 6/6, `tests/test_noble_vm_shutdown.py` 4/4, `tests/test_release_panel_snapshot.py` 23/23 — всего **33 passed, 0 failed, 0 skipped** (4,75 с), RC=0 |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed, 0 failed, 0 skipped** (646,17 с / 10:46), RC=0; 14 этапов, 9 отказов, 70 HTTP-ответов, 182 хеша кода/ресурсов; первый несовпавший этап отсутствует |
| `AUDIT` | **PASS** | исправленный скрипт сверки на сохранённом `SYSTEM.log` и read-only входах: `AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70 FILE_HASHES=182 PANEL_STATE=14 STAMP=a25bf7a2a0e6be0b`, `AUDIT_RC=0`; см. «Замечания к обвязке» о первой попытке |
| `FILES` | **PASS** | на каждом из 14 этапов: `RELEASE_FILES <PHASE> MATCH=636 BUNDLE=MATCH DB=OK` — 14/14; `zapret2` комплект и `bundle.json` совпали; SQLite `PRAGMA quick_check` — `ok` |
| `PANEL_STATE` | **PASS** | 14 маркеров `RELEASE_PANEL_SNAPSHOT`; распределение: **EMPTY=1** (FRESH), **PRESERVED=13**, **NEXT_DAY=0**; `RELEASE_PANEL_FIXTURE_SEEDED` — ровно один раз (после установки v0.2.0, до PREVIOUS); во всех 14 — `PIN=EMPTY EVENTS=OK`; существующие ключи не перезаписывались. `NEXT_DAY` в этом прогоне не наступил (полночь UTC не пересекалась); логика `NEXT_DAY` отдельно покрыта `test_midnight_resets_display_only` в `TARGET` |
| `REJECTED` | **PASS** | 9 отказов неполного архива: `index.html` панели; `zapret2.html`, `zapret2.css`, `zapret2.js`; `sidebar.py`; `catalog.py`; `map_points.json`; `window.py`; `locations.py`. На каждом: `install.sh` вернул 1, имя отсутствующего ресурса в выводе/сообщении о веб-панели, PID и `ActiveState` служб сохранены, конфигурация/panel.json не изменились, LAN-ответ через VPN сохранён, установленные юниты не изменились; все девять маркеров `RELEASE_INCOMPLETE_*_REJECTED` — по одному разу |
| `GUI` | **PASS** | Qt-отпечатки: новый `a25bf7a2a0e6be0b` на FRESH и UPGRADE; базовый `567839ff1b755248` на PREVIOUS, всех 9 REJECTED, RESTORE и LOCAL_RESTORE; отпечатки различны (и отличны от `d49c2e9cad3037a2`); после отката восстановлен базовый отпечаток. Байты установленных модулей и `app.js` сверены с архивом на каждом этапе; `RELEASE_GUI_STAMP` — 14/14 |
| `WEB` | **PASS** | 70 успешных HTTP-ответов: по 5 на каждый из 14 этапов — `app.js`, `index.html`, `zapret2.js`, `zapret2.css`, `zapret2.html`; `RELEASE_PANEL_JS`, `RELEASE_PANEL_HTML`, `RELEASE_PANEL_ZAPRET2_JS`, `RELEASE_PANEL_ZAPRET2_CSS`, `RELEASE_PANEL_ZAPRET2_HTML` — по 14 совпадений SHA-256; коды 200 и совпадение байтов с установленными/исходными ресурсами |
| `YOUTUBE_SCOPE` | **PASS** | `youtube_scope=true` только на FRESH и UPGRADE (2 этапа); на остальных 12 — поле отсутствует; `mode=off` во всех 14; `RELEASE_YOUTUBE_SCOPE` — 14/14, команды переключения режима не отправлялись |
| `LAN` | **PASS** | `RELEASE_LAN_SINGBOX_OK`; LAN-запрос прошёл через единственный VPN-выход с `sing-box`; `RELEASE_CORE xray 26.11.9` и `sing-box 1.14.9`; проверены SOCKS-вход и hysteria2-выход; правила LAN и профили сохранены |
| `DB` | **PASS** | `DB=OK` на всех 14 этапах; `PRAGMA quick_check` = `ok`; эталонные записи `netcheck=0.125` и `zapret2_probe_budget={day, bytes=123456}` засеяны один раз и на всех этапах совпали с HTTP-представлением; закрепление пустое, события доступны; `bundle.json` и `nfqws2` совпали |
| `ROLLBACK` | **PASS** | `FRESH_OK`, `UPGRADE_OK`, `RESTORE_OK`, `LOCAL_RESTORE` (после перезагрузки контейнера), `REMOVAL_OK`; `UNITS_LOCAL_MODEL_OK`, `UNITS_REJECTED_UNCHANGED`, `UNITS_EFFECTIVE_OK`, `UNITS_BASELINE_OK`, `UNITS_BACKUP_OK`, `UNITS_LOCAL_RESTORE_OK`; после возврата на v0.2.0 восстановлены базовые юниты и их метаданные (режим/uid/gid), конфигурация и `panel.json` не изменились; `uninstall` вернул систему к исходному снимку |
| `CLEANUP` | **PASS** | `CLEANUP-BEFORE` PASS, `CLEANUP-AFTER` PASS (пустые `remaining`); после отдельного прохода очистки: `MACHINE_ROOT_DIRS_AFTER=0`, все процессы (`Xvfb`, `systemd-nspawn`, `machinectl`, `sing-box`, `xray`, `nfqws2`, `dnsmasq`, `pytest`, `test_machine`) — 0, `XGW_UNITS=0`, `MACHINECTL_LIST=0`, `IP_NETNS=0`, tmp-каталогов 0, `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw`, `/var/lib/xgw` отсутствуют. Подробности о пустом каталоге корня стенда — в «Замечаниях» |
| `SHUTDOWN` | **PASS** | основной гость: один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0, `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `POWEROFF_REQUEST` 10:50:26Z, `reboot: Power down` через ≈4,7 с, QEMU вышел в 10:50:31Z; проход очистки выключен штатно (QEMU RC=0, 10:54:25Z) |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные операции — только внутри гостя (подготовка пакетов, вложенный стенд, выключение) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись; `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, БД, журналам, трафику и резервной копии отката на хосте не выполнялись; копии с рабочего шлюза не снимались |
| `APPLY` | **SKIPPED** | установка на хост/рабочий шлюз, слияние, тег, выпуск, перезапуск служб и замена прежних архивов не выполнялись; всё исполнение — только внутри одноразовой VM |

## Коды возврата и длительности

| Фаза / шаг | Код | Длительность / замечание |
| --- | ---: | --- |
| Подготовка пакетов | `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS`, `PREP_QEMU_RC=0` | подготовительный QEMU 10:29:45–10:36:57Z (7 мин 12 с); apt install завершён на 402-й секунде гостя |
| `TARGET` | `0` | 4,75 с; 33 passed |
| `SYSTEM` | `0` | 646,17 с (10 мин 46 с); 1 passed; `CARD_C_RC=0` |
| `AUDIT` | `0` (исправленный), первый обвязочный вызов — `1` | см. «Замечания к обвязке»; `SYSTEM` не перезапускался |
| `CLEANUP` (наблюдатель) | `0` | `CLEANUP-BEFORE`/`AFTER` PASS; `CARD_C` `CLEANUP RC=0` |
| `GUEST_CHECK` (первый проход) | `1` | из-за ошибки обвязки аудита и флага пустого корня стенда; не из-за тестов |
| Очистка/аудит (отдельный проход) | `CLEAN_CHECK_RC=0`, `CLEAN_QEMU_RC=0` | 10:52:51–10:54:25Z; `AUDIT_RC=0`, `MACHINE_ROOT_DIRS_AFTER=0` |
| `SHUTDOWN` | `0` | `POWEROFF_RC=0`, `QEMU_RC=0`, `IMAGE_CHECK_RC=0` |

## 14 этапов и 9 отказов

Этапы в порядке выполнения: `FRESH` → `PREVIOUS` → `REJECTED` →
`REJECTED_ZAPRET2_HTML` → `REJECTED_ZAPRET2_CSS` → `REJECTED_ZAPRET2_JS` →
`REJECTED_SIDEBAR` → `REJECTED_GUI_CATALOG` → `REJECTED_GUI_MAP` →
`REJECTED_GUI_WINDOW` → `REJECTED_GUI_LOCATIONS` → `UPGRADE` → `RESTORE` →
`LOCAL_RESTORE`.

На каждом из них подтверждены: 636/636 файлов, совпадение `bundle.json`,
`nfqws2` и комплекта Zapret2, `DB=OK`, 5 HTTP-ответов с веб-ресурсами, маркер
состояния панели и 13 хешей кода/ресурсов (всего 182 = 13 × 14; пять веб-ресурсов
учтены отдельно в 70 HTTP-ответах). `youtube_scope=true` присутствует только на
`FRESH` и `UPGRADE`; на остальных этапах поле отсутствует, `mode=off` везде.

Девять отказов неполного архива проверены по одному разу: отсутствие
`index.html` (`RELEASE_INCOMPLETE_PANEL_REJECTED`), `zapret2.html`
(`..._ZAPRET2_HTML_REJECTED`), `zapret2.css` (`..._ZAPRET2_CSS_REJECTED`),
`zapret2.js` (`..._ZAPRET2_JS_REJECTED`), `sidebar.py`
(`..._GUI_REJECTED`), `catalog.py` (`..._GUI_CATALOG_REJECTED`),
`map_points.json` (`..._GUI_MAP_REJECTED`), `window.py`
(`..._GUI_WINDOW_REJECTED`), `locations.py` (`..._GUI_LOCATIONS_REJECTED`). Во
всех случаях установка вернула код 1, сообщила об отсутствующем ресурсе (для
веб-ресурсов — с указанием веб-панели), не изменила PID и состояние служб,
конфигурацию, `panel.json`, LAN-доступ через VPN и установленные юниты.

**Qt и восстановление.** Новый отпечаток `a25bf7a2a0e6be0b` появился после
установки архива обновления на `FRESH` и подтверждён на `UPGRADE`. Базовый
отпечаток `567839ff1b755248` сохранялся на `PREVIOUS` и всех девяти отказах, а
после `RESTORE` и `LOCAL_RESTORE` восстановился именно он; оба отпечатка
различны и не совпадают с ранее наблюдавшимся `d49c2e9cad3037a2`. После
`LOCAL_RESTORE` контейнер перезагружен, службы снова активны, состояние
`HEALTHY`, LAN-ответ через VPN восстановлен, локальные юниты и их метаданные
совпали с сохранённой копией.

**LAN, DB и откат.** LAN-проверка прошла через `sing-box 1.14.9`
(`RELEASE_LAN_SINGBOX_OK`), ядро Xray — 26.11.9. `DB=OK` на всех этапах;
`PRAGMA quick_check` — `ok`; записи `netcheck=0.125` и
`zapret2_probe_budget={day, bytes=123456}` засеяны один раз в существующую БД
после установки v0.2.0 и на всех последующих этапах совпали с HTTP-ответом;
существующие ключи не перезаписывались. После `RESTORE` и `LOCAL_RESTORE`
восстановлены базовые версии `panel.py`/`panel_netcheck.py` (SHA-256
`24b8ff03…`/`350d2530…`), базовые юниты, конфигурация и `panel.json`;
`REMOVAL_OK` подтвердил возврат к исходному снимку после `uninstall`.

## Замечания к обвязке

1. **Аудит в первом проходе.** В первом запуске `guest-check` вызвал
   `audit_rollback.py`, из которого при подготовке был случайно исключён блок
   импортов; скрипт завершился `NameError: name 'Path' is not defined`
   (`AUDIT_RC=1`). Это ошибка нашей обвязки, а не `SYSTEM`: сам `SYSTEM`
   завершился `RC=0`, 1 passed. Полный скрипт (импорты + проверки карточки) был
   запущен в том же образе гостя отдельным проходом на сохранённом `SYSTEM.log`
   и тех же read-only входах; он дал `AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70
   FILE_HASHES=182 PANEL_STATE=14 STAMP=a25bf7a2a0e6be0b`, `AUDIT_RC=0`.
   `SYSTEM` повторно не запускался.
2. **Пустой каталог корня стенда.** После `SYSTEM` наблюдатель
   `CLEANUP-AFTER` подтвердил `PASS` (нет machine/scope/netns/links/mounts), но
   первый `guest-check` дополнительно проверял каталог под `/var/lib` и нашёл
   оставшийся пустой каталог корня стенда (`MACHINE_ROOT_LEFTOVERS=1`), из-за
   чего выставил `CLEANUP=FAIL` и вернул `GUEST_CHECK_RC=1`. Отдельный проход
   очистки в том же оверлее удалил пустой каталог и подтвердил
   `MACHINE_ROOT_DIRS_AFTER=0`, отсутствие всех процессов, юнитов, netns,
   ссылок и временных каталогов (`CLEAN_CHECK_RC=0`). `SYSTEM` не
   перезапускался.

Содержательных отказов фаз нет: `TARGET` 33/33, `SYSTEM` 1/1, `AUDIT=PASS`.
Обе заминки относились к нашей обвязке и устранены без повторного исполнения
`SYSTEM`.

## Изоляция, сохранность и выключение

Подготовительный и основной гости запускались из одного дочернего оверлея
принятого кеша Qt; основной измерительный гость — с `-nic none` (только `lo`),
входной диск подключён `readonly=on` и смонтирован `ro,noatime`. Сетевые
обращения были только у подготовительного гостя (штатная установка пакетов);
измерительный гость и вложенный стенд работали на локальных фикстурах, без
запросов к реальным подпискам, сайтам и рабочему шлюзу. Входные суммы сверялись
до и после; принятый qcow2, кеш Qt, архивы, бинарники ядер и геоданные сверены;
`qemu-img check` после очистки — 0 ошибок.

Основной гость выключен одним `sudo -n systemctl poweroff` (`POWEROFF_RC=0`),
QEMU завершился с RC=0; `boot_id` до и после опыта совпал (значение не
публикуется), SHA-256 последовательного журнала — `319cd5ae…`. Отдельный
проход очистки/аудита также выключен штатно (QEMU RC=0,
`fea592af…`). Временные диски, seed, оверлей, pin-каталог и рабочие каталоги
стенда удалены; оба архива с суммами и контрольными файлами сохранены вне
временного каталога для следующего этапа. Логи, JUnit, `SYSTEM.log`,
`CLEANUP-*.json`, `AUDIT.log` и исходники кандидата сохранены локально; в отчёт
не включены тела ответов, URL входа, учётные данные, cookie/токены, локальные
пути и сырые журналы. На хосте `sudo`, `renice`/`chrt`, команды systemd и
обращения к рабочей установке не выполнялись.

## Вывод

Системная репетиция перехода v0.2.0 → архив с исправлением панели → откат на
v0.2.0 прошла: `TARGET` 33/33, `SYSTEM` 1/1 на 14 этапах и 9 отказах,
`AUDIT=PASS`, `FILES` 636/636, `DB=OK`, `PANEL_STATE` 14 (EMPTY 1 / PRESERVED 13
/ NEXT_DAY 0), `YOUTUBE_SCOPE` только FRESH/UPGRADE, Qt-отпечатки
`a25bf7a2a0e6be0b` → `567839ff1b755248` с восстановлением исходного, LAN через
`sing-box`, `ROLLBACK` (RESTORE + LOCAL_RESTORE), `CLEANUP`, `SHUTDOWN` — PASS.
**Итог — PASS**; две заминки обвязки (аудит без импортов и пустой каталог корня
стенда) исправлены отдельным проходом без повторного `SYSTEM` и описаны выше.
`PIN`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `HOST_*` и `APPLY=SKIPPED` — по
границе; рабочая установка и слияние не выполнялись, `SYSTEMD_RELOAD_PENDING`
остаётся открытым. Оба архива и контрольные суммы сохранены для следующего
этапа.
