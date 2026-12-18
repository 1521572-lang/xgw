# ThinkCentre · P1 · Установка и откат архива с обновлением Qt-ресурсов

Системная приёмка принятого Linux-архива `e865aabb…` (2 209 904 байт, ревизия
`c11f1c86`) в отдельной Noble VM с вложенным `systemd-nspawn` стендом. Подтверждены:
чистая установка, три отдельных отказа неполного архива (веб-панель `index.html`,
Qt-список `sidebar.py`, карта `map_points.json`), обновление, возврат к базе и
восстановление локальных юнитов из копии с перезагрузкой контейнера. На всех восьми
этапах сверялись HTTP (`app.js`, `index.html`), установленные Qt-файлы (`sidebar.py`,
`main_xgw.py`, манифест Qt, карта) и отпечаток запуска Qt; на базовых этапах и при
отказах/откате — `LEGACY`, при установке и обновлении — одинаковый 16-символьный
отпечаток. Тест `test_release_archive_install_upgrade_and_restore` прошёл:
**`1 passed in 407.34s`** (6:47), `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`,
`ALL_RC=0`; **16 из 16** совпадений HTTP (8 этапов × 2) и **32 из 32** сверки Qt-файлов
(8 этапов × 4). `TARGET` 10/10. Наблюдатель очистки: до теста `initial=[]`,
`remaining=[]` (0,24 с), после теста `initial=[]`, `remaining=[]` (0,04 с; ожидание 150 с
не потребовалось), `CLEANUP RC=0`. Фаза D: файловый возврат с тем же архивом прошёл
(`UPDATE`, `ROLLBACK` PASS). `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`,
`PANEL_HTTP`, `SIDEBAR_SYSTEM`, `GUI_ASSETS_SYSTEM`, `GUI_STAMP`, `UNIT_TRANSITION`,
`LOCAL_UNIT_ROLLBACK`, `CLEANUP`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-asset-system-2026-12-18-7dc0eeac` |
| SHA ТЗ (коммит публикации карточки) | `0867a20ce1a91c632dfd06884f3b85a5f359f5b7` |
| Предыдущий отчёт очереди (10:20 UTC) | `1b106c87f9275e695c238f8433d94924e280b2eb` — `2026-12-18T1020Z_p1-gui-packaged-asset-release.md`, входит в ТЗ |
| Поставляемая ревизия | `c11f1c863e5a0efb94cdaff657e3b98171c43156` |
| Кандидат со стендом | `7dc0eeac197bd80dfac1344d35a55571fae339b6` |
| Родитель и предок бандла | `2a3b1ffea7a80e5ed7046a8d9c7963e25a390eb3` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-packaged-asset-system-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `7cff001fece860d4d9eb08ebdaaa9db6aacf083bba958f6cd471173fa576ed57` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `920f772fbc23ca6f484d89fea5797f31b37285ad15b1ed2e3195679fee282308` — изменён 1 файл: `tests/stand/test_machine.py` (`d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467`); поставляемые файлы равны `c11f1c86`, помощник очистки равен `36c90b25`; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 904 байт**, SHA-256 `e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf` — сверен на хосте и в госте; использована сохранённая сборка из отчёта 10:20 UTC (исходники — `cc6b014e…`) |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 `sidebar.py` архива / базы | `146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2` / `dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588` |
| SHA-256 `main_xgw.py` архива / базы | `762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a` / `b3abfab8ae3cb6f5547e0822f38be98c9103ace57a1ace0b3514056b70db20d8` |
| SHA-256 Qt-манифеста архива / базы | `ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369` / `aa0a19855c270caf3464c51b5230cb3f226a11e66d7371c0dc7d7e449c463f41` |
| SHA-256 `map_points.json` (архив и база) | `e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `43980e87-32d0-47d1-b95b-f56c179b6c4c` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно `tests/stand/test_machine.py`; поставляемые файлы равны `c11f1c86`, помощник очистки — `36c90b25`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`, `index.html`, `sidebar.py`, `main_xgw.py`, Qt-манифеста и карты для архива и базы совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,50 % после подготовки, 5,10 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены 17 пакетов: `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; в измерительном госте проверены 15 пакетов и инструменты (`PACKAGES=PASS`, `TOOLS=PASS`); подготовительный QEMU завершился штатно, ~8 мин 23 с (высокая нагрузка хоста) |
| `TARGET` | **PASS** | **10 passed in 5.25s**, RC=0 (`tests/test_noble_stand_cleanup.py` + `tests/test_noble_vm_shutdown.py`) |
| `SYSTEM` | **PASS** | **`1 passed in 407.34s` (6:47)**, 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_INCOMPLETE_GUI_REJECTED`, `RELEASE_INCOMPLETE_GUI_MAP_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0` |
| `PANEL_HTTP` | **PASS** | 8 этапов × 2 суммы = **16/16** (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `SIDEBAR_SYSTEM` | **PASS** | 8 из 8 сумм `sidebar.py`: `FRESH`/`UPGRADE` — `146680c0…`, остальные шесть — `dd0cd5ee…`; проверены байты установленного файла и путь, выбранный штатным `import_root` |
| `GUI_ASSETS_SYSTEM` | **PASS** | **32 из 32** сверки (8 этапов × 4 файла): `sidebar.py`, `main_xgw.py` (LAUNCHER), Qt-манифест, `map_points.json`; для каждого этапа проверены байты установленных файлов в дереве Qt и импорт через установленный `import_root`; значения — в таблице ниже |
| `GUI_STAMP` | **PASS** | 8 строк `RELEASE_GUI_STAMP`: `FRESH` = `UPGRADE` = `b07a6264b2863fe0`; `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`, `RESTORE`, `LOCAL_RESTORE` — `LEGACY`; при отказах и откате установлен базовый `main_xgw.py` без `_instance_stamp` |
| `UNIT_TRANSITION` | **PASS** | локальная модель на базовой установке; отказ неполного архива сохранил unit-файлы побайтно; обновление применило пакетные юниты и действующие защиты; возврат к базе заменил модель пакетными файлами базы |
| `LOCAL_UNIT_ROLLBACK` | **PASS** | приватная копия локальной модели (`0700`, байты + `mode`/`uid`/`gid`); восстановление после возврата к базе; перезагрузка контейнера; байты и метаданные совпали, все службы `active`, `HEALTHY`, LAN через VPN, системный PID sing-box, базовые HTTP и Qt-файлы; `RELEASE_UNITS_LOCAL_RESTORE_OK` |
| `CLEANUP` | **PASS** | наблюдатель без sudo: до теста `RC=0`, `{"elapsed_seconds": 0.24, "initial": [], "remaining": [], "state": "PASS"}`; после pytest с `--wait-seconds 150`: `RC=0`, `{"elapsed_seconds": 0.04, "initial": [], "remaining": [], "state": "PASS"}`; ожидание не потребовалось, `remaining` пуст до `poweroff` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~10 мин 52 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~5,0 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `PANEL_HTTP`: восемь этапов, обе суммы

| Этап | Установленная ревизия | `/app.js` SHA-256 | `/` (HTML) SHA-256 | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | свежая установка архива `e865aabb…` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `PREVIOUS` | база `1914cda3` + локальная модель юнитов | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED` | отказ установке архива с удалённым `index.html` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED_SIDEBAR` | отказ установке архива с удалённым `sidebar.py` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED_GUI_MAP` | отказ установке архива с удалённой картой `map_points.json` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `UPGRADE` | обновление до `e865aabb…` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `RESTORE` | возврат на базу `1914cda3` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `LOCAL_RESTORE` | база + восстановленные из копии локальные юниты после перезагрузки | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |

Полные значения: `app.js` нового архива —
`57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.js` базы —
`af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd`; `index.html` нового
архива — `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`,
`index.html` базы — `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed`.

## `SIDEBAR_SYSTEM` и `GUI_ASSETS_SYSTEM`: 32 сверки Qt-файлов

| Этап | `sidebar.py` | `main_xgw.py` | Qt-манифест | `map_points.json` | `RELEASE_GUI_STAMP` |
| --- | --- | --- | --- | --- | --- |
| `FRESH` | `146680c0…` | `762a001c…` | `ddbaa857…` | `e63255eb…` | `b07a6264b2863fe0` |
| `PREVIOUS` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `LEGACY` |
| `REJECTED` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `LEGACY` |
| `REJECTED_SIDEBAR` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `LEGACY` |
| `REJECTED_GUI_MAP` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `LEGACY` |
| `UPGRADE` | `146680c0…` | `762a001c…` | `ddbaa857…` | `e63255eb…` | `b07a6264b2863fe0` |
| `RESTORE` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `LEGACY` |
| `LOCAL_RESTORE` | `dd0cd5ee…` | `b3abfab8…` | `aa0a1985…` | `e63255eb…` | `LEGACY` |

На каждом из восьми этапов проверены байты установленных файлов в дереве Qt и то, что
штатный `import_root` указывает на это дерево, `main_xgw` импортируется из установленного
`_desktop`, манифест совпадает с установленным, а `_instance_stamp(False)` на архиве даёт
одинаковый 16-символьный отпечаток `b07a6264b2863fe0`, а на базе (после отказов и
отката) атрибут отсутствует (`LEGACY`). Все 32 суммы и 8 строк отпечатка присутствуют;
`MARKERS RC=0`.

## Отказы неполных архивов

`REJECTED` (удалён `index.html`), `REJECTED_SIDEBAR` (удалён `sidebar.py`) и
`REJECTED_GUI_MAP` (удалена карта `map_points.json`) — все три отказа подтверждены:
установка возвращает код 1 и называет отсутствующий файл. После каждого отказа
проверено и подтверждено:

- `MainPID` службы `xgw.service` и набор активных служб не изменились;
- все управляемые unit-файлы побайтно равны локальной модели (`local_units`);
- установленные `index.html`, `sidebar.py`, `main_xgw.py`, Qt-манифест, карта и
  настройки/файл панели не изменились (суммы на этапах `REJECTED`, `REJECTED_SIDEBAR`,
  `REJECTED_GUI_MAP` — базовые);
- тестовый LAN по-прежнему выходит через VPN;
- отпечаток запуска — `LEGACY`;
- напечатаны `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_INCOMPLETE_GUI_REJECTED`,
  `RELEASE_INCOMPLETE_GUI_MAP_REJECTED`.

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
тем же архивом и базой (FILES RC=0): `ARCHIVE=PASS SHA256=e865aabb…`,
`MANIFEST=MATCH FILES=631`, `CODE_COMPILE=PASS`,
`SYSTEMD_SEQUENCE=PASS (simulated)`,
`UNITS_CHANGED=xgw-core-recover@.service,xgw-core.service,xgw-net.service,xgw.service`,
`UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`,
`ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`.
Файловый возврат подтверждает восстановление прежнего комплекта и отсутствие нового
бандла, совпадение настроек и целостность базы.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером установила 17 пакетов и выключилась; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `baseline.tar`, `sources.sha256`,
Linux-архив, `Xray-linux-64.zip`, `sing-box-1.14.7-linux-amd64.tar.gz`) — на отдельном
ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256
входов сверены до и после (`FINAL_INPUT_SHA=0`). Как предусмотрено карточкой, в
одноразовой VM остановлены и замаскированы `unattended-upgrades` и `apt-daily*`
(`UNATTENDED_MASKED=masked`), чтобы перезагрузка вложенного контейнера не задерживалась
остановкой службы; поставляемый код и рабочий шлюз это не затрагивает. `TARGET.log/xml`,
`SYSTEM.log/xml`, `PACKAGES.log`, `CLEANUP-BEFORE/AFTER.json`, `FILES.log` сохранены
локально; принятый образ не менялся, финальный `qemu-img check` — 0 ошибок. Временные
диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `7dc0eeac` меняет только системный тест `tests/stand/test_machine.py` (добавляет
отказ неполного Qt-комплекта по карте `map_points.json`, сверку установленных Qt-файлов
`sidebar.py`, `main_xgw.py`, манифеста и карты через штатный `import_root` и проверку
отпечатка запуска на всех восьми этапах), не меняя поставляемый код `c11f1c86` и
помощник очистки. В одноразовой VM пройдены все этапы: `FRESH` и `UPGRADE` дают новые
`app.js`, `index.html`, `sidebar.py`, `main_xgw.py`, Qt-манифест и одинаковый отпечаток
`b07a6264b2863fe0`; `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`,
`RESTORE`, `LOCAL_RESTORE` — базовые файлы и отпечаток `LEGACY`. Все три неполных архива
отклонены с сохранением процесса, локальных юнитов, веб-панели, всех проверяемых
Qt-файлов, настроек и LAN; обновление применило пакетные юниты и защиты; возврат к базе и
восстановление локальных юнитов из копии с перезагрузкой подтверждены, состояние
`HEALTHY`, LAN через VPN. `TARGET` 10/10; `SYSTEM` `1 passed in 407.34s`,
`SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0`; HTTP 16/16, Qt-файлы
32/32, `GUI_STAMP` 8/8; наблюдатель очистки до и после — `state=PASS`, `remaining=[]`
(0,24 с и 0,04 с, ожидание не потребовалось); файловая репетиция `UPDATE`/`ROLLBACK` —
PASS. Гость выключен штатно, принятый образ и входы не изменились, рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
