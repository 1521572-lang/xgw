# ThinkCentre · P1 · Подтверждение очистки системного стенда Noble

Повтор системной приёмки принятого Linux-архива `210c3f9b` (SHA-256 `2119d502…`,
2 209 494 байт) в одноразовой VM с вложенным `systemd-nspawn` стендом и новым
наблюдателем очистки `docs/helpers/noble_stand_cleanup.py`. Тест
`test_release_archive_install_upgrade_and_restore` прошёл: **`1 passed in 235.91s`**
(3:55), все метки пяти этапов и десять совпадений SHA-256 (5 этапов × `app.js` +
`index.html`) — на месте; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA_RC=0`.
Наблюдатель очистки до и после теста вернул **`state=PASS`**, `initial=[]`,
`remaining=[]`: перед тестом — за 0,1 с, после теста — за **0,03 с** при разрешённом
ожидании 150 с; `CLEANUP RC=0`, `ALL_RC=0`, остаточных ресурсов стенда нет. `TARGET`
10/10 (в госте 2,04 с; на хосте 1,62 с). Оба старых замечания из отчёта 03:45 UTC
закрыты: `CLEANUP` подтверждён независимым наблюдателем до выключения гостя, а не
строкой-заглушкой; `machine-xgwm.scope` к моменту проверки уже остановлен. `PIN`,
`IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `PANEL_HTTP`, `CLEANUP`, `SHUTDOWN` — **PASS**;
рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-stand-cleanup-2026-12-18-36c90b25` |
| SHA ТЗ (коммит публикации карточки) | `d112c496ed21cc392d8488f616b2865145421f45` |
| Предыдущий отчёт очереди (03:45 UTC) | `f586550e780ce1e102de0ea6f156122a51cd39cd` — `2026-12-18T0345Z_p1-release-panel-device-system.md`, входит в ТЗ |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат со стендом | `36c90b25eafce15b3c78abf6482489c5d3852abb` |
| Родитель и предок бандла | `bd30df76b82a1084dfae122ad31783d0eca8e910` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/noble-stand-cleanup-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `ccd2c9aaf1c67a506d743911e50ed4a492b75269d071c841f604fe8e42a88820` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `da34ff7f72abf709e9ed77353ce339608c645c00bc92bfa30e6be02a5c2a8a08` — изменены 2 файла: `docs/helpers/noble_stand_cleanup.py`, `tests/test_noble_stand_cleanup.py` (`b650b512b3486eef23a3fdaf11f2a91341b28700fbc40561bf3cb92a08ca7d92`); поставляемые файлы и `tests/stand` не изменены относительно `e7970735`; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 494 байт**, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` — сверен на хосте и в госте; локальная сборка сохранена |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `0cafd73a-cae5-411f-b929-0cbaf1012f27` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/noble_stand_cleanup.py`, `tests/test_noble_stand_cleanup.py`; поставляемый код и `tests/stand` побайтно равны `e7970735` (который равен принятому коду `210c3f9b`); SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`/`index.html` совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,58 % до прогона, 5,06 % после теста; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.16`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, а также `ripgrep 14.1.0-1` и `unzip 6.0-28ubuntu4.1`; в измерительном госте проверены 15 пакетов и инструменты (`TOOLS=PASS`, `PACKAGES=PASS`); подготовительный QEMU завершился штатно, ~4 мин 16 с |
| `TARGET` | **PASS** | в госте: **10 passed in 2.04s**, RC=0 (`tests/test_noble_stand_cleanup.py` + `tests/test_noble_vm_shutdown.py`); на хосте дополнительно: **10 passed in 1.62s**, RC=0; покрыты наблюдение scope и остальных ресурсов стенда, ожидание переходного scope, раздельные коды `BUSY`/`UNCONFIRMED`, mount/netns/links и прежние проверки завершения VM |
| `SYSTEM` | **PASS** | **`1 passed in 235.91s` (3:55)**, 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA_RC=0`, `ALL_RC=0` |
| `PANEL_HTTP` | **PASS** | все пять этапов, обе суммы на каждом (`app.js` и авторизованный HTTP-ответ `/` после входа) совпали с установленными файлами и ожидаемыми SHA-256 — 10 из 10 проверок (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `CLEANUP` | **PASS** | независимый наблюдатель `noble_stand_cleanup.py` (без sudo, от обычного пользователя) до теста: `RC=0`, `{"state": "PASS", "initial": [], "remaining": [], "elapsed_seconds": 0.1}`; после pytest с `--wait-seconds 150`: `RC=0`, `{"state": "PASS", "initial": [], "remaining": [], "elapsed_seconds": 0.03}`; ресурсы `machine:xgwm`, `scope:machine-xgwm.scope`, `netns:xgwm-inet`, `netns:xgwm-lan`, `link:xgwm-wan`, `link:xgwm-lan`, `mount:stand` отсутствовали и в `initial`, и в `remaining`; ожидание не потребовалось (0,03 с из разрешённых 150 с); `CLEANUP RC=0` до `poweroff` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~5 мин 16 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~27,1 с (в пределах 480 с) |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет. Фаза D (файловая репетиция при недоступном вложенном стенде) не
выполнялась: стенд был доступен, `SYSTEM` прошёл полностью.

## `PANEL_HTTP`: пять этапов, обе суммы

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

## `CLEANUP`: отчёт наблюдателя до выключения

Помощник `docs/helpers/noble_stand_cleanup.py` (запуск `python3 -I -B`, без sudo, от
обычного пользователя) проверяет `machinectl list`, `systemctl list-units --type=scope
machine-xgwm.scope`, `ip netns list`, `/sys/class/net` и `/proc/self/mountinfo` и
возвращает JSON с `state`, `initial`, `remaining`, `elapsed_seconds`:

- **До теста** (`--root` — именованный каталог стенда под `/var/lib`, без ожидания):
  `{"elapsed_seconds": 0.1, "initial": [], "remaining": [], "state": "PASS"}`,
  `CLEANUP_BEFORE RC=0`; каталог стенда ещё не существовал.
- **После pytest** (тот же `--root`, `--wait-seconds 150`):
  `{"elapsed_seconds": 0.03, "initial": [], "remaining": [], "state": "PASS"}`,
  `CLEANUP RC=0`. Ни одного ресурса из перечня не было уже в `initial`, ожидание не
  понадобилось; `remaining` пуст до вызова `poweroff`. Это отличается от прогона
  03:45 UTC, где немедленная проверка обвязки застала ещё останавливающийся
  `machine-xgwm.scope`: в этом прогоне контейнер и его scope освободили ресурсы раньше
  возврата pytest, и независимый наблюдатель подтвердил очистку до выключения гостя.

## Подготовка, изоляция и сохранность

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером (`e1000`, user-mode NAT) установила 17 пакетов (15 пакетов стенда +
`ripgrep`/`unzip`), проверила их и выключилась; измерительный гость запущен с `-nic none`
(только `lo`), входы (`candidate.tar`, `baseline.tar`, `sources.sha256`, Linux-архив,
`Xray-linux-64.zip`, `sing-box-1.14.7-linux-amd64.tar.gz`) — на отдельном ext4-диске с
`readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`). В госте SHA-256 входов
сверены до и после (`FINAL_INPUT_SHA_RC=0`); `TARGET.log/xml`, `SYSTEM.log/xml`,
`PACKAGES.log`, `CLEANUP-BEFORE.json` и `CLEANUP-AFTER.json` сохранены локально.
`SYSTEM.log/xml` и наблюдательные JSON извлечены из диска артефактов; принятый образ не
менялся, финальный `qemu-img check` — 0 ошибок.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, оверлей, распакованные исходники и кандидат удалены.
Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `36c90b25` добавляет наблюдатель очистки временного `systemd-nspawn` стенда и
его контракты (10/10), не меняя поставляемый код `210c3f9b` и системный тест `tests/stand`.
Повторный системный прогон с тем же архивом прошёл: `1 passed in 235.91s`, десять
совпадений SHA-256 по HTTP на пяти этапах, `SYSTEM RC=0`, `MARKERS RC=0`,
`FINAL_INPUT_SHA_RC=0`; `TARGET` 10/10 в госте и на хосте. Независимый наблюдатель до и
после теста вернул `state=PASS` с пустыми `initial` и `remaining`: до теста за 0,1 с, после
теста за 0,03 с при разрешённом ожидании 150 с, `CLEANUP RC=0`, `ALL_RC=0` — остаточных
ресурсов стенда нет до выключения гостя. `machine-xgwm.scope` и остальные ресурсы
освобождены; `SHUTDOWN=PASS`, принятый образ не изменился, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
