# ThinkCentre · P1 · Установка и откат архива с повторным Ctrl+F в поиске серверов Qt

Системная приёмка принятого Linux-архива `308d5ff7…` (2 210 566 байт, ревизия
`47f732c6`) в отдельной Noble VM с вложенным `systemd-nspawn` стендом. Системный тест
взят из принятой ревизии `28afcdc3` без изменений и проверяет установку, пять отказов
неполного архива (веб-панель, Qt-список, карта, основное окно, модуль стран), обновление,
возврат к базе и восстановление локальных юнитов из копии с перезагрузкой контейнера. На
всех десяти этапах сверялись HTTP (`app.js`, `index.html`), шесть Qt-файлов (**новые
`sidebar.py` `af5a994a…` и `window.py` `85a095e0…`**, `main_xgw.py`, Qt-манифест, карта,
`locations.py` `82bb557c…`; на базовых этапах и после отказов `locations.py` отсутствует и
`find_spec("vpn_ui.xgw.locations") is None`, `sidebar.py`/`window.py` — базовые) и отпечаток
запуска Qt; на базовых этапах, при отказах и откате — `LEGACY`, при установке и
обновлении — одинаковый 16-символьный отпечаток **`70946e552909866b`**. Тест
`test_release_archive_install_upgrade_and_restore` прошёл:
**`1 passed in 268.18s`** (4:28), `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`,
`ALL_RC=0`; **20 из 20** совпадений HTTP (10 этапов × 2) и **60 из 60** сверок Qt-файлов
(10 этапов × 6: 52 совпадения SHA-256 и 8 проверок отсутствия `locations.py`).
`TARGET` 10/10 (1,72 с). Наблюдатель очистки: до теста `initial=[]`, `remaining=[]`
(0,10 с), после теста `initial=[]`, `remaining=[]` (0,02 с; ожидание 150 с не
потребовалось), `CLEANUP RC=0`. Фаза D выполнена в той же VM: файловый возврат с тем же
архивом прошёл (`UPDATE`, `ROLLBACK` PASS, `FILES RC=0`). `PIN`, `IMAGE`, `PACKAGES`,
`TARGET`, `SYSTEM`, `PANEL_HTTP`, `SIDEBAR_SYSTEM`, `GUI_ASSETS_SYSTEM`,
`GUI_WINDOW_SYSTEM`, `GUI_LOCATIONS_SYSTEM`, `GUI_STAMP`, `UNIT_TRANSITION`,
`LOCAL_UNIT_ROLLBACK`, `CLEANUP`, `FILES`, `SHUTDOWN` — **PASS**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-shortcut-system-2026-12-19-47f732c6` |
| SHA ТЗ (коммит публикации карточки) | `2e3b4f3e5826ed9a8cacbfd04bed4150311adf4f` |
| Предыдущий отчёт очереди (00:19 UTC) | `10f08635ce2050da15e4965a888d6880bcd2c0f9` — `2026-12-19T0019Z_p1-gui-search-shortcut-release.md`, входит в ТЗ |
| Кандидат со стендом | `47f732c6562f38aca123f61c0ade4152fae52e0d` |
| Принятый системный тест | `28afcdc3c8d21d4d6f7b172627e3c2f85bd4a896`; `tests/stand/test_machine.py`, `tests/test_noble_stand_cleanup.py`, `tests/test_noble_vm_shutdown.py` и `docs/helpers/noble_stand_cleanup.py` равны ему без изменений (сверено `git diff`); `36c90b25` — помощник очистки |
| Коммит со штатным бандлом (источник карточки) | `4c44efed10b31bfaa4aa442937da5e3121f574c7` |
| Родитель и предок бандла | `003fae8db2cbe7265ab993528025012720f6e852` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-search-shortcut-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `ae86b4bd4de557a73df05de0137c125d1abdb49c64f374accb562c2094b507fc` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e53d2ad034fc62b632389c18e503bfc3aeccc35e147a52b9d3a3df38031f440b` — изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`); поставляемые файлы равны `405825e5`; в системном тесте отличий от `28afcdc3` нет; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 210 566 байт**, SHA-256 `308d5ff7958e7d0e8f74a66006c04944e8fc83865a29986c542504e46dd6ba2d` — сверен на хосте и в госте; использована сохранённая сборка из отчёта 00:19 UTC |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 `sidebar.py` архива / базы | **`af5a994a757c7fc0dd09efafb827aefb2b9841b3cef6f48c466e47a0feda2e64`** / `dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588` |
| SHA-256 `locations.py` архива / базы | `82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9` / отсутствует |
| SHA-256 `main_xgw.py` архива / базы | `762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a` / `b3abfab8ae3cb6f5547e0822f38be98c9103ace57a1ace0b3514056b70db20d8` |
| SHA-256 Qt-манифеста архива / базы | `ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369` / `aa0a19855c270caf3464c51b5230cb3f226a11e66d7371c0dc7d7e449c463f41` |
| SHA-256 `map_points.json` (архив и база) | `e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9` |
| SHA-256 `window.py` архива / базы | **`85a095e0c0780972502cb7b6e85dad7bd298d8707a0b7d26962a5dd446deae8b`** / `4bc2104d18502b9e48bb44a413c4a4ece2789c375c31eff80dfa50ed88b12491` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `fb1dc801-c28a-40c7-ad4c-0c71b5af5f82` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `report`, `source_task`, `system_test` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`; `system_test` — предок кандидата, системный тест и помощник очистки побайтно равны `28afcdc3`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`, `index.html`, **`sidebar.py` (`af5a994a…`)**, `locations.py` (`82bb557c…`), `main_xgw.py`, Qt-манифеста, карты и **`window.py` (`85a095e0…`)** для архива и базы совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,50 % после подготовки, 4,99 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены 17 системных пакетов: `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; в измерительном госте проверены 15 пакетов и инструменты (`PACKAGES=PASS`, `TOOLS=PASS`); `unattended-upgrades`/`apt-daily*` замаскированы в одноразовой подготовительной VM (`PREP_UNATTENDED_MASKED=masked`); подготовительный QEMU завершился штатно, ~4 мин 6 с |
| `TARGET` | **PASS** | **10 passed in 1.72s**, RC=0 (`tests/test_noble_stand_cleanup.py` + `tests/test_noble_vm_shutdown.py`) |
| `SYSTEM` | **PASS** | **`1 passed in 268.18s` (4:28)**, 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_INCOMPLETE_GUI_REJECTED`, `RELEASE_INCOMPLETE_GUI_MAP_REJECTED`, `RELEASE_INCOMPLETE_GUI_WINDOW_REJECTED`, `RELEASE_INCOMPLETE_GUI_LOCATIONS_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0` |
| `PANEL_HTTP` | **PASS** | 10 этапов × 2 суммы = **20/20** (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `SIDEBAR_SYSTEM` | **PASS** | 10 из 10 сумм `sidebar.py`: `FRESH`/`UPGRADE` — **`af5a994a…`**, остальные восемь — `dd0cd5ee…`; проверены байты установленного файла и путь, выбранный штатным `import_root`; `find_spec("vpn_ui.xgw.sidebar")` указывает на установленный файл |
| `GUI_ASSETS_SYSTEM` | **PASS** | 10 из 10 сверок трёх файлов: `main_xgw.py` (LAUNCHER), Qt-манифест, `map_points.json`; для каждого этапа проверены байты установленных файлов в дереве Qt и импорт через установленный `import_root` |
| `GUI_WINDOW_SYSTEM` | **PASS** | 10 из 10 сверок `window.py`: `FRESH`/`UPGRADE` — **`85a095e0…`**, остальные восемь — `4bc2104d…`; проверены байты установленного файла, путь, выбранный `find_spec("vpn_ui.xgw.window")` через установленный `import_root`, и импорт модуля запуска |
| `GUI_LOCATIONS_SYSTEM` | **PASS** | 10 из 10: `FRESH`/`UPGRADE` — файл установлен, SHA-256 `82bb557c…`, `find_spec("vpn_ui.xgw.locations")` указывает на установленный файл, импорт из установленного `_desktop`; на восьми базовых этапах (`PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`, `RESTORE`, `LOCAL_RESTORE`) — файла и симлинка нет, `find_spec` возвращает `None`; строки `RELEASE_GUI_LOCATIONS <phase> ABSENT` |
| `GUI_STAMP` | **PASS** | 10 строк `RELEASE_GUI_STAMP`: `FRESH` = `UPGRADE` = **`70946e552909866b`**; `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`, `RESTORE`, `LOCAL_RESTORE` — `LEGACY`; на базе, при отказах и откате установлен базовый `main_xgw.py` без `_instance_stamp` |
| `UNIT_TRANSITION` | **PASS** | локальная модель на базовой установке; отказ неполного архива сохранил unit-файлы побайтно; обновление применило пакетные юниты и действующие защиты; возврат к базе заменил модель пакетными файлами базы |
| `LOCAL_UNIT_ROLLBACK` | **PASS** | приватная копия локальной модели (`0700`, байты + `mode`/`uid`/`gid`); восстановление после возврата к базе; перезагрузка контейнера; байты и метаданные совпали, все службы `active`, `HEALTHY`, LAN через VPN, системный PID sing-box, базовые HTTP и Qt-файлы; `RELEASE_UNITS_LOCAL_RESTORE_OK` |
| `CLEANUP` | **PASS** | наблюдатель без sudo: до теста `RC=0`, `{"elapsed_seconds": 0.10, "initial": [], "remaining": [], "state": "PASS"}`; после pytest с `--wait-seconds 150`: `RC=0`, `{"elapsed_seconds": 0.02, "initial": [], "remaining": [], "state": "PASS"}`; ожидание не потребовалось, `remaining` пуст до `poweroff` |
| `FILES` | **PASS** | фаза D в той же VM от обычного пользователя: `ARCHIVE=PASS SHA256=308d5ff7…`, `MANIFEST=MATCH FILES=631`, `CODE_COMPILE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`, `UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`, `ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`, `FILES RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~7 мин 4 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~6,3 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Десять этапов: `PANEL_HTTP` и Qt-файлы

| Этап | `/app.js` / `/` (HTML) | `sidebar.py` | `main_xgw.py` | Qt-манифест | `map_points.json` | `window.py` | `locations.py` | `GUI_STAMP` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FRESH` | `57bc6868…` / `cd03f142…` | **`af5a994a…`** | `762a001c…` | `ddbaa857…` | `e63255eb…` | **`85a095e0…`** | `82bb557c…` | `70946e552909866b` |
| `PREVIOUS` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `REJECTED` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `REJECTED_SIDEBAR` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `REJECTED_GUI_MAP` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `REJECTED_GUI_WINDOW` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `REJECTED_GUI_LOCATIONS` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `UPGRADE` | `57bc6868…` / `cd03f142…` | **`af5a994a…`** | `762a001c…` | `ddbaa857…` | `e63255eb…` | **`85a095e0…`** | `82bb557c…` | `70946e552909866b` |
| `RESTORE` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |
| `LOCAL_RESTORE` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `4bc2104d…` | **ABSENT** | `LEGACY` |

HTTP: **20/20**; Qt: **60/60** (`SIDEBAR`, `LAUNCHER`, `GUI_MANIFEST`, `GUI_MAP`,
`GUI_WINDOW`, `GUI_LOCATIONS` по 10). Полные значения: `app.js` нового архива —
`57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.js` базы —
`af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd`; `index.html` нового
архива — `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`,
`index.html` базы — `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed`;
`sidebar.py` на `FRESH`/`UPGRADE` —
`af5a994a757c7fc0dd09efafb827aefb2b9841b3cef6f48c466e47a0feda2e64`; `window.py` —
`85a095e0c0780972502cb7b6e85dad7bd298d8707a0b7d26962a5dd446deae8b`; `locations.py` —
`82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9`. На восьми базовых
этапах `RELEASE_GUI_LOCATIONS <phase> ABSENT`, файл и симлинк отсутствуют, `find_spec`
возвращает `None`. Все 20 HTTP, 60 Qt-строк и 10 отпечатков присутствуют; `MARKERS RC=0`.

## Отказы неполных архивов

`REJECTED` (удалён `index.html`), `REJECTED_SIDEBAR` (удалён `sidebar.py`),
`REJECTED_GUI_MAP` (удалена карта `map_points.json`), `REJECTED_GUI_WINDOW` (удалён
`window.py`) и `REJECTED_GUI_LOCATIONS` (удалён `locations.py`) — все пять отказов
подтверждены: установка возвращает код 1 и называет отсутствующий файл. После каждого
отказа проверено и подтверждено:

- `MainPID` службы `xgw.service` и набор активных служб не изменились;
- все управляемые unit-файлы побайтно равны локальной модели (`local_units`);
- установленные `index.html`, `sidebar.py` (`dd0cd5ee…`), `main_xgw.py`, Qt-манифест,
  карта, `window.py` (`4bc2104d…`), настройки/файл панели не изменились; `locations.py`
  отсутствует (файла и симлинка нет, `find_spec` — `None`);
- тестовый LAN по-прежнему выходит через VPN;
- отпечаток запуска — `LEGACY`;
- напечатаны `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_INCOMPLETE_GUI_REJECTED`,
  `RELEASE_INCOMPLETE_GUI_MAP_REJECTED`, `RELEASE_INCOMPLETE_GUI_WINDOW_REJECTED`,
  `RELEASE_INCOMPLETE_GUI_LOCATIONS_REJECTED`.

## `UNIT_TRANSITION` и `LOCAL_UNIT_ROLLBACK`

Локальная модель на базовой установке: у `xgw.service` удалены
`MemoryDenyWriteExecute`, `SystemCallErrorNumber`, `SystemCallFilter`, `UMask`; у
`xgw-core-recover@.service` — `CapabilityBoundingSet`, `PrivateNetwork`, `UMask`; в
`xgw-net.service` добавлен комментарий; `daemon-reload`. До обновления модель сохранена
в приватной копии `0700` с байтами и метаданными (`mode`/`uid`/`gid`) всех управляемых
unit-файлов (`RELEASE_UNITS_BACKUP_OK`). Обновление применило пакетные юниты архива и
действующие защиты (`RELEASE_UNITS_EFFECTIVE_OK`); возврат к базовому пакету восстановил
его unit-файлы, отличные от локальной модели (`RELEASE_UNITS_BASELINE_OK`). Затем
локальные юниты возвращены из копии с исходными правами/владельцем/группой, контейнер
перезагружен; подтверждены байты и метаданные, активность всех служб, `HEALTHY`, LAN
через VPN, системный PID sing-box, базовые HTTP-ответы и Qt-файлы
(`RELEASE_UNITS_LOCAL_RESTORE_OK`); далее — `RELEASE_RESTORE_OK`,
`RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`.

## Фаза D: файловая репетиция

В той же одноразовой VM от обычного пользователя выполнена `release_archive_rollback` с
тем же архивом и базой (FILES RC=0): `ARCHIVE=PASS SHA256=308d5ff7…`,
`MANIFEST=MATCH FILES=631`, `CODE_COMPILE=PASS`,
`SYSTEMD_SEQUENCE=PASS (simulated)`,
`UNITS_CHANGED=xgw-core-recover@.service,xgw-core.service,xgw-net.service,xgw.service`,
`UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`,
`ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`.
Файловый возврат подтверждает восстановление прежнего комплекта и отсутствие нового
бандла, совпадение настроек и целостность базы.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером установила 17 системных пакетов и выключилась; измерительный гость
запущен с `-nic none` (только `lo`), входы (`candidate.tar`, `baseline.tar`,
`sources.sha256`, Linux-архив, `Xray-linux-64.zip`,
`sing-box-1.14.7-linux-amd64.tar.gz`) — на отдельном ext4-диске с `readonly=on`,
смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после
(`FINAL_INPUT_SHA=0`). В одноразовых VM остановлены и замаскированы `unattended-upgrades`
и `apt-daily*` (`PREP_UNATTENDED_MASKED=masked` в подготовительной, `UNATTENDED_MASKED=masked`
в измерительной), чтобы `dpkg`-lock и остановка службы не задерживали установку и
перезагрузку контейнера; поставляемый код и рабочий шлюз это не затрагивает.
`TARGET.log/xml`, `SYSTEM.log/xml`, `PACKAGES.log`, `CLEANUP-BEFORE/AFTER.json`,
`FILES.log` сохранены локально; принятый образ не менялся, финальный `qemu-img check` —
0 ошибок. Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `47f732c6` — тот же код, из которого собран проверяемый Linux-архив
`308d5ff7…`; системный тест взят из принятой ревизии `28afcdc3` без изменений и проверяет
новые `sidebar.py` (`af5a994a…`) и `window.py` (`85a095e0…`), а также `locations.py`
(`82bb557c…`) через штатный `import_root` на всех десяти этапах. В одноразовой VM пройдены
все этапы: `FRESH` и `UPGRADE` дают новые `app.js`, `index.html`, `sidebar.py`,
`main_xgw.py`, Qt-манифест, карту, `window.py` и `locations.py` с одинаковым отпечатком
`70946e552909866b`; `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`,
`REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`, `RESTORE`, `LOCAL_RESTORE` — базовые
`sidebar.py` и `window.py`, `locations.py` отсутствует (`ABSENT`), отпечаток `LEGACY`.
Все пять неполных архивов отклонены с сохранением процесса, локальных юнитов,
веб-панели, всех проверяемых Qt-файлов, настроек и LAN; обновление применило пакетные
юниты и защиты; возврат к базе и восстановление локальных юнитов из копии с перезагрузкой
подтверждены, состояние `HEALTHY`, LAN через VPN. `TARGET` 10/10; `SYSTEM`
`1 passed in 268.18s`, `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0`;
HTTP 20/20, Qt-файлы 60/60, `GUI_STAMP` 10/10; наблюдатель очистки до и после —
`state=PASS`, `remaining=[]` (0,10 с и 0,02 с, ожидание не потребовалось); файловая
репетиция `UPDATE`/`ROLLBACK` — PASS. Гость выключен штатно, принятый образ и входы не
изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
