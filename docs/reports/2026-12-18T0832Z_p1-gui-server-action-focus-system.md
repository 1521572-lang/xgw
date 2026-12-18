# ThinkCentre · P1 · Установка и откат архива с исправлением фокуса Qt

Системная приёмка принятого Linux-архива `20e87e85…` (2 209 560 байт, собран из ревизии
`c13d02f7`) в отдельной Noble VM с вложенным `systemd-nspawn` стендом. Подтверждены:
чистая установка, отдельные отказы неполной веб-панели (`index.html`) и неполного
Qt-комплекта (`vpn_ui/xgw/sidebar.py`), обновление, возврат к базе, восстановление
локальных юнитов из копии с перезагрузкой контейнера. На каждом этапе сверялись
`sidebar.py` (байты установленного файла и путь, выбранный штатным `import_root`
установленного Qt-комплекта) и оба HTTP-ответа панели. Тест
`test_release_archive_install_upgrade_and_restore` прошёл: **`1 passed in 574.07s`**
(9:34), `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0`; **14 из 14**
совпадений HTTP (7 этапов × `app.js` + `index.html`) и **7 из 7** совпадений `sidebar.py`.
Отказы обоих неполных архивов сохранили рабочий процесс, локальные юниты, веб-панель,
`sidebar.py`, настройки и тестовый LAN. `TARGET` 10/10. Наблюдатель очистки: до теста
`initial=[]`, `remaining=[]` (0,11 с), после теста `initial=[]`, `remaining=[]` (0,05 с;
ожидание 150 с не потребовалось), `CLEANUP RC=0`. Фаза D (файловая репетиция): `UPDATE` и
`ROLLBACK` прошли с тем же архивом. `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`,
`PANEL_HTTP`, `SIDEBAR_SYSTEM`, `UNIT_TRANSITION`, `LOCAL_UNIT_ROLLBACK`, `CLEANUP`,
`SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-server-action-focus-system-2026-12-18-3862be4c` |
| SHA ТЗ (коммит публикации карточки) | `43e39f9f60252418a2b26c90521c982d95184968` |
| Предыдущий отчёт очереди (07:37 UTC) | `0477df34acf621940b5ecd8cf9f24d26d9b0acbb` — `2026-12-18T0737Z_p1-gui-server-action-focus-release.md`, входит в ТЗ |
| Поставляемая ревизия | `c13d02f775c74a4e870a95626b671490941b4ed3` |
| Кандидат со стендом | `3862be4c82ae486b9a46d611fd6647cc0813b569` |
| Родитель и предок бандла | `3a0d919a4233d84bd61698bb744735f63aa14c75` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-server-action-focus-system-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `a49f157efc73d8577cfe93af3867efe22c0ccffc60da96543fb62ce794d5135b` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `3aebd1a4c00b5c10a6a961a0ba702e6dca7b559ab9020bf052cc81ccea1f3f62` — изменён 1 файл: `tests/stand/test_machine.py` (`d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467`); поставляемые файлы равны `c13d02f7`, помощник очистки равен `36c90b25`; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 560 байт**, SHA-256 `20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f` — сверен на хосте и в госте; использована сохранённая сборка из отчёта 07:37 UTC (исходники архива — `891378f1…`) |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 `sidebar.py` архива / базы | `146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2` / `dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `12920f0b-58cf-413c-9ce8-b17e0316ee1d` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно `tests/stand/test_machine.py`; поставляемые файлы и помощник очистки побайтно совпали с принятыми ревизиями; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`, `index.html`, `sidebar.py` архива и базы совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,72 % после подготовки, 6,45 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены 17 пакетов: `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; в измерительном госте проверены 15 пакетов и инструменты (`PACKAGES=PASS`, `TOOLS=PASS`); подготовительный QEMU завершился штатно, ~4 мин 33 с |
| `TARGET` | **PASS** | **10 passed in 3.20s**, RC=0 (`tests/test_noble_stand_cleanup.py` + `tests/test_noble_vm_shutdown.py`): наблюдение ресурсов, ожидание переходного scope, `BUSY`/`UNCONFIRMED`, mount/netns/links, завершение VM |
| `SYSTEM` | **PASS** | **`1 passed in 574.07s` (9:34)**, 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_INCOMPLETE_GUI_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0` |
| `PANEL_HTTP` | **PASS** | все 7 этапов × 2 суммы MATCH — 14 из 14 (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `SIDEBAR_SYSTEM` | **PASS** | 7 из 7 сумм `sidebar.py` совпали: `FRESH`/`UPGRADE` — `146680c0…`, `PREVIOUS`/`REJECTED`/`REJECTED_SIDEBAR`/`RESTORE`/`LOCAL_RESTORE` — `dd0cd5ee…`; на каждом этапе проверены байты установленного `vpn_ui/xgw/sidebar.py` и то, что штатный `import_root` установленного Qt-комплекта выбирает именно этот файл (`spec.origin` указывает на него); значения — в таблице ниже |
| `UNIT_TRANSITION` | **PASS** | локальная модель на базовой установке; отказ неполного архива сохранил unit-файлы побайтно; обновление применило пакетные юниты и действующие защиты; возврат к базовому пакету заменил модель пакетными файлами базы |
| `LOCAL_UNIT_ROLLBACK` | **PASS** | приватная копия локальной модели (`0700`, байты + `mode`/`uid`/`gid`) до обновления; восстановление из копии после возврата к базе; перезагрузка контейнера; байты и метаданные совпали, все службы `active`, состояние `HEALTHY`, LAN через VPN, системный PID sing-box проверен; базовые HTTP и `sidebar.py` совпали; `RELEASE_UNITS_LOCAL_RESTORE_OK` |
| `CLEANUP` | **PASS** | наблюдатель без sudo: до теста `RC=0`, `{"elapsed_seconds": 0.11, "initial": [], "remaining": [], "state": "PASS"}`; после pytest с `--wait-seconds 150`: `RC=0`, `{"elapsed_seconds": 0.05, "initial": [], "remaining": [], "state": "PASS"}`; ожидание не потребовалось, `remaining` пуст до `poweroff` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~13 мин 53 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~6,8 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `PANEL_HTTP`: семь этапов, обе суммы

| Этап | Установленная ревизия | `/app.js` SHA-256 | `/` (HTML) SHA-256 | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | свежая установка архива `20e87e85…` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `PREVIOUS` | база `1914cda3` + локальная модель юнитов | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED` | отказ установке архива с удалённым `index.html` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED_SIDEBAR` | отказ установке архива с удалённым `sidebar.py` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `UPGRADE` | обновление до `20e87e85…` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `RESTORE` | возврат на базу `1914cda3` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `LOCAL_RESTORE` | база + восстановленные из копии локальные юниты после перезагрузки | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |

Полные значения: `app.js` нового архива —
`57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.js` базы —
`af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd`; `index.html` нового
архива — `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`,
`index.html` базы — `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed`.

## `SIDEBAR_SYSTEM`: семь сверок выбранного `sidebar.py`

| Этап | Ожидаемая ревизия | SHA-256 установленного `sidebar.py` | Выбор загрузчиком | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | архив `20e87e85…` | `146680c0…` | файл установленного Qt-комплекта | **MATCH** |
| `PREVIOUS` | база `1914cda3` | `dd0cd5ee…` | тот же установленный файл | **MATCH** |
| `REJECTED` | база (после отказа `index.html`) | `dd0cd5ee…` | тот же установленный файл | **MATCH** |
| `REJECTED_SIDEBAR` | база (после отказа `sidebar.py`) | `dd0cd5ee…` | тот же установленный файл | **MATCH** |
| `UPGRADE` | архив `20e87e85…` | `146680c0…` | файл установленного Qt-комплекта | **MATCH** |
| `RESTORE` | база `1914cda3` | `dd0cd5ee…` | тот же установленный файл | **MATCH** |
| `LOCAL_RESTORE` | база + локальные юниты после перезагрузки | `dd0cd5ee…` | тот же установленный файл | **MATCH** |

Полные значения: `sidebar.py` архива —
`146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2`, базы —
`dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588`.

## Отказы неполных архивов

`REJECTED` (удалён `index.html` из архива) и `REJECTED_SIDEBAR` (удалён `sidebar.py` из
архива) — оба отказа подтверждены: установка возвращает код 1 и называет отсутствующий
файл; после каждого отказа проверено и подтверждено:

- `MainPID` службы `xgw.service` и набор активных служб не изменились;
- все управляемые unit-файлы побайтно равны локальной модели (`local_units`), то есть
  отказ не переписал юниты;
- установленный `index.html`, `sidebar.py`, настройки и файл панели не изменились;
- тестовый LAN по-прежнему выходит через VPN;
- HTTP-панель и `sidebar.py` соответствуют базовой ревизии (`REJECTED` и
  `REJECTED_SIDEBAR` в таблицах выше);
- напечатаны `RELEASE_INCOMPLETE_PANEL_REJECTED` и `RELEASE_INCOMPLETE_GUI_REJECTED`.

## `UNIT_TRANSITION` и `LOCAL_UNIT_ROLLBACK`

Локальная модель на базовой установке: у `xgw.service` удалены
`MemoryDenyWriteExecute`, `SystemCallErrorNumber`, `SystemCallFilter`, `UMask`; у
`xgw-core-recover@.service` — `CapabilityBoundingSet`, `PrivateNetwork`, `UMask`; в
`xgw-net.service` добавлен комментарий; затем `daemon-reload`. До обновления модель
сохранена в приватной копии `0700` с байтами и метаданными (`mode`/`uid`/`gid`) всех
управляемых unit-файлов (`RELEASE_UNITS_BACKUP_OK`). Обновление применило пакетные юниты
архива и действующие защиты (`RELEASE_UNITS_EFFECTIVE_OK`); возврат к базовому пакету
восстановил его unit-файлы, отличные от локальной модели (`RELEASE_UNITS_BASELINE_OK`).
После этого локальные юниты возвращены из копии с исходными правами/владельцем/группой,
контейнер перезагружен; подтверждены байты и метаданные, активность всех служб,
`HEALTHY`, LAN через VPN, системный PID sing-box, базовые HTTP-ответы и `sidebar.py`
(`RELEASE_UNITS_LOCAL_RESTORE_OK`); далее — `RELEASE_RESTORE_OK`,
`RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`.

## Фаза D: файловая репетиция

В той же одноразовой VM от обычного пользователя выполнена `release_archive_rollback` с
тем же архивом и базой (FILES RC=0): `ARCHIVE=PASS SHA256=20e87e85…`,
`MANIFEST=MATCH FILES=631`, `CODE_COMPILE=PASS`,
`SYSTEMD_SEQUENCE=PASS (simulated)`,
`UNITS_CHANGED=xgw-core-recover@.service,xgw-core.service,xgw-net.service,xgw.service`,
`UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`,
`ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`.
Файловый возврат подтверждает восстановление прежнего комплекта и отсутствие нового
бандла, совпадение настроек и целостность базы.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером установила 17 пакетов, проверила их и выключилась; измерительный гость
запущен с `-nic none` (только `lo`), входы (`candidate.tar`, `baseline.tar`,
`sources.sha256`, Linux-архив, `Xray-linux-64.zip`, `sing-box-1.14.7-linux-amd64.tar.gz`)
— на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`). SHA-256 входов сверены до и после (`FINAL_INPUT_SHA=0`).
В одноразовой VM остановлены и замаскированы таймеры `unattended-upgrades` и
`apt-daily*`, чтобы перезагрузка вложенного контейнера не блокировалась длительной
остановкой службы (в первой попытке `unattended-upgrades.service/stop` превысила 120 с);
после этого перезагрузка контейнера прошла штатно, `UNATTENDED_MASKED=masked`. Это
изменение касается только одноразовой VM и не затрагивает поставляемый код или рабочий
шлюз. `TARGET.log/xml`, `SYSTEM.log/xml`, `PACKAGES.log`, `CLEANUP-BEFORE/AFTER.json`,
`FILES.log` сохранены локально; принятый образ не менялся, финальный `qemu-img check` — 0
ошибок. Временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `3862be4c` меняет только системный тест `tests/stand/test_machine.py` (добавляет
отказ неполного Qt-комплекта, сверку `sidebar.py` через штатный `import_root`
установленного Qt на каждом этапе и проверки сохранности при отказах), не меняя
поставляемый код `c13d02f7` и помощник очистки. В одноразовой VM пройдены все семь этапов:
`FRESH` и `UPGRADE` дают новый `app.js`, новый `index.html` и новый `sidebar.py`
(`146680c0…`); `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `RESTORE` и `LOCAL_RESTORE` —
базовые `app.js`, `index.html` и `sidebar.py` (`dd0cd5ee…`); оба неполных архива
отклонены с сохранением процесса, локальных юнитов, веб-панели, `sidebar.py`, настроек и
LAN; обновление применило пакетные юниты и защиты; возврат к базе и восстановление
локальных юнитов из копии с перезагрузкой подтверждены, состояние `HEALTHY`, LAN через
VPN. `TARGET` 10/10; `SYSTEM` `1 passed in 574.07s`, `SYSTEM RC=0`, `MARKERS RC=0`,
`FINAL_INPUT_SHA=0`, `ALL_RC=0`; HTTP 14/14, `sidebar.py` 7/7; наблюдатель очистки до и
после — `state=PASS`, `remaining=[]` (0,11 с и 0,05 с); файловая репетиция `UPDATE` и
`ROLLBACK` — PASS. Гость выключен штатно, принятый образ и входы не изменились, рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
