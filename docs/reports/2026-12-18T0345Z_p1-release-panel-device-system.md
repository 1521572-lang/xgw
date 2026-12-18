# ThinkCentre · P1 · Установка и откат архива с исправлением фокуса устройств

Системная приёмка принятого Linux-архива `210c3f9b` (SHA-256 `2119d502…`, 2 209 494 байт)
в одноразовой VM с вложенным стендом `systemd-nspawn`: чистая установка, переход с базы
`1914cda3`, отказ при неполном архиве (удалён `index.html`), обновление, возврат к базе и
удаление. На пяти этапах проверены `/app.js` и авторизованный HTTP-ответ `/` (после входа
тестовой панели): для `FRESH` и `UPGRADE` — новый `app.js` `57bc6868…` и новый
`index.html` `cd03f142…`; для `PREVIOUS`, `REJECTED` и `RESTORE` — `app.js` базы
`af2bf875…` и `index.html` базы `0d1b6381…`. Тест
`test_release_archive_install_upgrade_and_restore` прошёл: **`1 passed in 417.34s`**
(6:57), все метки установки, `SYSTEM RC=0`, `MARKERS RC=0`,
`FINAL_INPUT_SHA_RC=0`. `PIN`, `IMAGE`, `PACKAGES`, `SYSTEM`, `PANEL_HTTP`, `SHUTDOWN` —
**PASS**; `CLEANUP` — **PASS** с оговоркой о моменте проверки (см. ниже: контейнер
`machine-xgwm.scope` ещё останавливался сразу после теста, но завершил остановку до
выключения гостя); рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-panel-device-system-2026-12-18-e7970735` |
| SHA ТЗ (коммит публикации карточки) | `6f9fcd03262d881d0b195519ea401e09cd052712` |
| Предыдущий отчёт очереди (02:59 UTC) | `ef247b91f38cd3edab4fdc6aa31e10d6634d6142` — `2026-12-18T0259Z_p1-panel-device-focus-release.md`, входит в ТЗ |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат со стендом | `e797073531dde4480f358ac6ee2c23f749e49e1d` |
| Родитель и предок бандла | `4641e607ff317d9f92b4dff3ddf05ab9063a7fec` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-panel-device-system-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `bcfa2369e12a87278b942414ad931b0c145d2813c0cf86b3ff7700b002c51778` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `319f4b058ea1cfae5e7caafe1772823fcf4d99eacfb893a6907f01c0089cdde7` — изменён 1 файл: `tests/stand/test_machine.py` (`d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467`); `git diff --exit-code 210c3f9b → e7970735` по поставляемым файлам — отличий нет; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 494 байт**, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` — сверен на хосте и в госте; локальная сборка сохранена, пересборка не потребовалась |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `239b21b1-73f6-4016-884f-2f06626bac50` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}`, `baseline^{commit}`, `release^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно `tests/stand/test_machine.py`; поставляемый код кандидата побайтно равен `210c3f9b`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`/`index.html` кандидата и базы совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,71 % до прогона, 4,86 % после теста; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.16`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, а также `ripgrep 14.1.0-1` и `unzip 6.0-28ubuntu4.1`; в измерительном госте перед тестом проверены 15 пакетов и инструменты, `PACKAGES RC=0` (`PACKAGES=PASS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`); подготовительный QEMU завершился штатно, ~7 мин 53 с |
| `SYSTEM` | **PASS** | **`1 passed in 417.34s` (6:57)**, 0 failed/errors/skips; 1 тест `test_release_archive_install_upgrade_and_restore`; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`; `SYSTEM RC=0`, `SYSTEM_PASSED_LINES=1`, `MARKERS RC=0`, `FINAL_INPUT_SHA_RC=0`; `RELEASE_INCOMPLETE_PANEL_REJECTED` дополнительно подтвердил сохранность прежнего `MainPID`, доступность тестового LAN и неизменность настроек |
| `PANEL_HTTP` | **PASS** | на каждом из пяти этапов `/app.js` и авторизованный HTTP-ответ `/` совпали с установленными файлами и ожидаемыми SHA-256; все 10 проверок (5 этапов × 2 суммы) прошли (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `CLEANUP` | **PASS (с оговоркой о моменте проверки)** | сразу после pytest обёртка `clear_stand` увидела, что `machine-xgwm.scope` ещё останавливается (напечатано «Ресурс стенда уже занят или не удалён»); из-за контекста конвейера строка `CLEANUP=PASS` была выведена и после этого, поэтому она не является независимым доказательством мгновенной очистки. Фактически `Machine.destroy()` размонтировал root/base и удалил netns/veth, а серийный журнал подтверждает `Stopped machine-xgwm.scope - Container xgwm` (остановка заняла ~1 мин 7 с) до `reboot: Power down`; к выключению активных ресурсов стенда не осталось, `qemu-img check` — 0 ошибок. Тест же завершился `RELEASE_REMOVAL_OK` и сохранил настройки |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~9 мин 47 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~71,7 с (ожидание остановки `machine-xgwm.scope` ~1 мин 7 с, в пределах 480 с) |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет. Фаза D (файловая репетиция при недоступном вложенном стенде) не
выполнялась: стенд был доступен, `SYSTEM` прошёл полностью.

## `PANEL_HTTP`: пять этапов, обе суммы

Для каждого этапа тест запросил `/app.js` и авторизованный HTTP-ответ `/` из работающего
контейнера (после входа тестовой панели, чтобы отличить страницу панели от страницы
входа) и сравнил с установленными файлами префикса и ожидаемыми SHA-256:

| Этап | Установленная ревизия | `/app.js` SHA-256 | `/` (HTML) SHA-256 | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | свежая установка архива `210c3f9b` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `PREVIOUS` | переход на базу `1914cda3` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED` | отказ установке архива с удалённым `index.html` при базе | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `UPGRADE` | повторное штатное обновление до `210c3f9b` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `RESTORE` | возврат на базу `1914cda3` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |

Полные значения: `app.js` нового архива —
`57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.js` базы —
`af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd`; `index.html` нового
архива — `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`,
`index.html` базы — `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed`.
`RELEASE_INCOMPLETE_PANEL_REJECTED` подтвердил, что установка с отсутствующим `index.html`
возвращает ошибку, прежний `MainPID`, настройки и LAN через VPN сохраняются; после
возврата файла штатное обновление установило новый `app.js`/`index.html`; возврат к базе
вернул старые файлы и подтвердил LAN через мост sing-box; удаление завершилось
`RELEASE_REMOVAL_OK`.

## Подготовка, изоляция и сохранность

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером (`e1000`, user-mode NAT) установила 17 пакетов (15 пакетов стенда +
`ripgrep`/`unzip`), проверила их и выключилась; измерительный гость запущен с `-nic none`
(только `lo`), входы (`candidate.tar`, `baseline.tar`, `sources.sha256`, Linux-архив,
`Xray-linux-64.zip`, `sing-box-1.14.7-linux-amd64.tar.gz`) — на отдельном ext4-диске с
`readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`). В госте проверены
`INPUTS`/`XRAY`/`sing-box` SHA-256 до и после теста (`FINAL_INPUT_SHA_RC=0`); `SYSTEM.log`,
`SYSTEM.xml` и `PACKAGES.log` сохранены локально. После теста артефакты извлечены из
диска артефактов; принятый образ не менялся, финальный `qemu-img check` — 0 ошибок.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, оверлей, распакованные исходники и кандидат удалены.
Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `e7970735` меняет только тест системного стенда `tests/stand/test_machine.py`
(дополняет сверку JavaScript побайтной проверкой авторизованного HTML на пяти этапах) и
не меняет поставляемый код архива `210c3f9b`. В одноразовой VM с вложенным
`systemd-nspawn` стендом пройдены все пять этапов цикла установки/отката: `FRESH` и
`UPGRADE` отдают новый `app.js` `57bc6868…` и новый `index.html` `cd03f142…`;
`PREVIOUS`, `REJECTED` и `RESTORE` — `app.js` базы `af2bf875…` и `index.html` базы
`0d1b6381…`; отказ при неполном архиве сохраняет прежний PID, настройки и LAN, возврат к
базе подтверждает мост sing-box, удаление проходит `RELEASE_REMOVAL_OK`. `1 passed in
417.34s`, `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA_RC=0`; контейнер стенда
завершил остановку до выключения гостя (задержка `machine-xgwm.scope` ~1 мин 7 с учтена в
оговорке `CLEANUP`), `SHUTDOWN=PASS`, рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.
