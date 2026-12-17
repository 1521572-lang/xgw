# ThinkCentre · P1 · Установка и откат архива с исправлениями диалогов

Системная приёмка принятого Linux-архива `ec829c6a` (SHA-256 `6aa7e828…`) в одноразовой
VM с вложенным стендом `systemd-nspawn`: чистая установка, переход с базы `1914cda3`,
отказ при неполном архиве (удалён `index.html`), повторное обновление, возврат к базе и
удаление. На пяти этапах проверен `/app.js`, отданный по HTTP из контейнера, и сверен с
файлом установленного префикса: `FRESH` и `UPGRADE` — новый `app.js`
(`b976f17a…`), `PREVIOUS`, `REJECTED` и `RESTORE` — `app.js` базы (`af2bf875…`). Тест
`test_release_archive_install_upgrade_and_restore` прошёл: **`1 passed in 486.48s`**
(8:06), все метки и `CLEANUP=PASS`; `PACKAGES=PASS`, `SYSTEM RC=0`. `PIN`, `IMAGE`,
`PACKAGES`, `SYSTEM`, `PANEL_HTTP`, `CLEANUP`, `SHUTDOWN` — **PASS**; сборка/установка на
рабочий шлюз не выполнялись — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-panel-dialog-system-2026-12-17-597e66a0` |
| SHA ТЗ (коммит публикации карточки) | `1ad1dcdac0308693f7a63216a8e7e69760d54d67` |
| Предыдущий отчёт очереди | `66db58e48e62825051a8ce1ffba2cc8477801d59` — `2026-12-17T2258Z_p1-panel-source-dialog-release.md`, входит в ТЗ |
| Поставляемая ревизия | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` |
| Кандидат со стендом | `597e66a0a4fb322c4bab594904aff8eb5935b6b6` |
| Родитель и предок бандла | `880fb386f6ebf42f64465024e50322a1c4aa8ff1` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-panel-dialog-system-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `67f6fea28130642d54feb05b60698ed96b40df97096e89590c50a36696c05037` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `ce7d5664d3b0c9b79dac8c514e9eccd050896c02449c7f7036eea259a3e566cc` — изменён 1 файл: `tests/stand/test_machine.py` (`d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467`); `git diff --exit-code ec829c6a → 597e66a0` по поставляемым файлам (`README.md`, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`) — отличий нет |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 381 байт, SHA-256 `6aa7e828133676e20c182d67bc4844cb962a496bc858064d70ea88deb8d588e7` — сверен на хосте и в госте |
| SHA-256 исходников Linux-архива | `a9125ab9e96fc45f6ae4c081d5528944671a2e2254ca5d25836f427c508bb807` |
| SHA-256 нового `app.js` / базы | `b976f17a299e2ed34f02feef32e8101c4fcc077f0259eb6ddbb7de0bc5cec8d7` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` — оба подтверждены в репозитории и по HTTP в пяти этапах |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`; сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`; сверен на хосте и в госте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `qemu-img` 8.2.2; `boot_id` `000e0ed7-cf0a-4047-9050-40f2ccbfdd96` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 1 файл `tests/stand/test_machine.py`; поставляемый код кандидата побайтно равен ревизии `ec829c6a`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js` кандидата и базы совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после работы; `qemu-img check` копии — 0 ошибок (3,69 % до прогона, 4,61 % после теста, 4,64 % после служебного извлечения логов) |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; в VM подготовлены `systemd-container`, NetworkManager, iproute2, nftables, ufw, dnsmasq-base, sstp-client, curl, dnsutils, openssl, `liblua5.4-0`, `libnetfilter-queue1`, `libnfnetlink0`, `libmnl0`, `zlib1g`, `ripgrep`, `unzip`; все инструменты и пакеты проверены в госте перед тестом; входы смонтированы `ro,relatime` |
| `SYSTEM` | **PASS** | `1 passed in 486.48s` (8:06), 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`; `SYSTEM_PASSED_LINES=1`, `MARKERS RC=0`, `SYSTEM RC=0`, `FINAL_INPUT_SHA_RC=0` |
| `PANEL_HTTP` | **PASS** | пять этапов `/app.js` по HTTP из контейнера против файла установленного префикса: `FRESH` — `b976f17a…`, `UPGRADE` — `b976f17a…`, `PREVIOUS` — `af2bf875…`, `REJECTED` — `af2bf875…`, `RESTORE` — `af2bf875…`; все пять совпали с ожидаемыми SHA-256 (подробнее ниже) |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`: контейнер `xgwm`, сети `xgwm-inet`/`xgwm-lan`, ссылки veth, оверлей/`/var/lib/xgw-release-panel-dialog-system.*` и временные ресурсы стенда удалены; `clear_stand` после теста подтвердил отсутствие ресурсов |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU измерительного прогона завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (23:30:51Z) до `reboot: Power down` около 10,0 с; от запуска QEMU до выхода около 9 мин 56 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует. Фаза D (файловая
репетиция при недоступном вложенном стенде) не выполнялась: стенд был доступен, `SYSTEM`
прошёл полностью.

## `PANEL_HTTP`: пять этапов и SHA-256 `/app.js`

Для каждого этапа тест запросил `/app.js` по HTTP из работающего контейнера и сравнил его
с файлом `ui/app.js` установленного префикса и с ожидаемым SHA-256:

| Этап | Установленная ревизия | Ожидаемый `/app.js` | Фактический SHA-256 | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | свежая установка архива `ec829c6a` | новый (`b976f17a…`) | `b976f17a299e2ed34f02feef32e8101c4fcc077f0259eb6ddbb7de0bc5cec8d7` | **MATCH** |
| `PREVIOUS` | переход на базу `1914cda3` | базы (`af2bf875…`) | `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` | **MATCH** |
| `REJECTED` | отказ установке архива с удалённым `index.html` при установленной базе | базы (`af2bf875…`) | `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` | **MATCH** |
| `UPGRADE` | повторное штатное обновление до `ec829c6a` | новый (`b976f17a…`) | `b976f17a299e2ed34f02feef32e8101c4fcc077f0259eb6ddbb7de0bc5cec8d7` | **MATCH** |
| `RESTORE` | возврат на базу `1914cda3` | базы (`af2bf875…`) | `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` | **MATCH** |

Отказ `RELEASE_INCOMPLETE_PANEL_REJECTED` подтвердил, что установка архива с удалённым
`index.html` возвращает код 1 с сообщением о файле веб-панели, прежний `MainPID` и службы
сохраняются, байты установленного `index.html` и настройки не меняются, а LAN остаётся
доступна через VPN. После возврата файла штатное обновление установило новый `app.js`;
возврат к базе вернул старый `app.js` и подтвердил доступность LAN через мост sing-box;
удаление прошло `RELEASE_REMOVAL_OK` с `CLEANUP=PASS`.

## Подготовка VM, пакеты и окружение

Принятый qcow2 скопирован в одноразовый оверлей. В подготовительной загрузке с временным
сетевым адаптером (`e1000`, user-mode NAT) под обычным пользователем установлены пакеты
Ubuntu 24.04: `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`,
`nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`,
`sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.16`,
`dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `ripgrep 14.1.0-1`,
`unzip 6.0-28ubuntu4.1` и библиотеки запуска zapret2: `liblua5.4-0 5.4.6-3build2`,
`libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`,
`zlib1g 1:1.3.dfsg-3.1ubuntu2.3`. `apt-get update` и `apt-get install` — RC=0;
`PACKAGES_SETUP=PASS`; подготовительный QEMU завершился штатно (код 0) примерно за
7 мин 17 с; `qemu-img check` — 0 ошибок. После подготовки сеть у измерительного гостя
отсутствовала (`-nic none`, только `lo`).

Измерительный гость запущен на том же оверлее; входы (`candidate.tar`, `baseline.tar`,
`sources.sha256`, Linux-архив, Xray и sing-box) переданы отдельным ext4-диском с
`readonly=on` и смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`). В госте перед тестом
проверены все 15 пакетов стенда и инструменты (`systemd-nspawn`, `machinectl`, `nsenter`,
`ip`, `nft`, `nmcli`, `ufw`, `dnsmasq`, `sstpc`, `curl`, `rg`, `unzip`); `PACKAGES RC=0`.
Стенд `systemd-nspawn` с оверлеем и отдельной сетью поднялся, тест выполнил все пять
этапов; SHA-256 входов сверены до и после (`FINAL_INPUT_SHA_RC=0`). После теста
артефакты (`SYSTEM.log`, `SYSTEM.xml`, `PACKAGES.log`) извлечены служебной загрузкой
оверлея в отдельный диск; принятый образ при этом не менялся, финальный `qemu-img check` —
0 ошибок, SHA-256 принятого qcow2 совпал.

Логи, JUnit, `PACKAGES.log` и последовательные журналы сохранены локально. Рабочий шлюз
не менялся: контрольные суммы его конфигурационных файлов и состояние служб `xgw`,
`xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и после;
таймеры, очереди, unit-файлы и файлы шлюза не изменялись. Временные диски, seed,
оверлей, распакованные исходники и кандидат удалены; для рабочего шлюза —
**`APPLY=SKIPPED`**.

## Вывод

Кандидат `597e66a0` меняет только тест системного стенда `tests/stand/test_machine.py` и
не меняет поставляемый код архива `ec829c6a`. В одноразовой VM с вложенным
`systemd-nspawn` стендом пройдены все пять этапов цикла установки/отката архива:
`FRESH` и `UPGRADE` отдают по HTTP новый `app.js` (`b976f17a…`), `PREVIOUS`, `REJECTED`
и `RESTORE` — `app.js` базы (`af2bf875…`); отказ при неполном архиве сохраняет прежнюю
установку и LAN через VPN, возврат к базе подтверждает мост sing-box, удаление очищает
систему. `1 passed in 486.48s`, `CLEANUP=PASS`, `SYSTEM RC=0`, `MARKERS RC=0`,
`FINAL_INPUT_SHA_RC=0`; `PACKAGES=PASS`, `SHUTDOWN=PASS`, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
