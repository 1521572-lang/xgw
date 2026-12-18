# ThinkCentre · P1 · Установка и откат с моделью локальных юнитов systemd

Системная приёмка принятого Linux-архива `210c3f9b` (SHA-256 `2119d502…`, 2 209 494 байт)
в одноразовой VM с вложенным `systemd-nspawn` стендом и моделью локальных юнитов.
В тесте на базовой установке воспроизведены локальные отличия из отчёта 05:36 UTC:
из установленного `xgw.service` удалены четыре директивы (`MemoryDenyWriteExecute`,
`SystemCallErrorNumber`, `SystemCallFilter`, `UMask`), из `xgw-core-recover@.service` —
три (`CapabilityBoundingSet`, `PrivateNetwork`, `UMask`), а в `xgw-net.service` добавлен
комментарий. Проверено: отказ неполного архива (удалён `index.html`) сохраняет **все**
установленные unit-файлы побайтно (то есть локальную модель), обновление применяет
пакетные юниты и защиты архива, а возврат к базовому пакету заменяет локальную модель
пакетными файлами базы. Тест
`test_release_archive_install_upgrade_and_restore` прошёл: **`1 passed in 327.78s`**
(5:27), все метки, `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA RC=0`, `ALL_RC=0`;
десять совпадений SHA-256 по HTTP (5 этапов × `app.js` + `index.html`) — на месте.
Независимый наблюдатель очистки: до теста `state=PASS`, `initial=[]`, `remaining=[]`; после
теста `initial=["machine:xgwm","scope:machine-xgwm.scope"]`, `remaining=[]`, ожидание
**70,23 с** из разрешённых 150 с, `CLEANUP RC=0` до `poweroff`. `TARGET` 10/10.
`PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `PANEL_HTTP`, `UNIT_TRANSITION`,
`CLEANUP`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-unit-transition-2026-12-18-85ab7c70` |
| SHA ТЗ (коммит публикации карточки) | `aebfaf0da4be0565be98484f9ebe1361f5b93f59` |
| Предыдущий отчёт очереди (05:36 UTC) | `4751a7bd561f3d67e30d386bf1d28114d09cc521` — `2026-12-18T0536Z_p1-release-device-unit-directives.md`, входит в ТЗ |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат со стендом | `85ab7c70b18208799f27d6c447521ccb5a86135e` |
| Родитель и предок бандла | `f2a8294e30a7365772756a69ef6e0e86b1da8a6f` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-device-unit-transition-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `74661ec2153d2018188d887b0c05545ef224fcf26822cea8498132dfa53b0e6a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `83ffff337619b2556fec376907669d19fc8beeffd4eaaea475ef581bccddb1d3` — изменён 1 файл: `tests/stand/test_machine.py` (`d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467`); поставляемые файлы равны `210c3f9b`, помощник `noble_stand_cleanup.py` равен `36c90b25`; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 494 байт**, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` — сверен на хосте и в госте; использована сохранённая локальная сборка |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `e5c5f250-c3ab-46cf-a351-c84b0b25200a` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно `tests/stand/test_machine.py`; поставляемый код кандидата побайтно равен `210c3f9b`, помощник очистки — `36c90b25`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`/`index.html` совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,72 % до прогона, 4,77 % после теста; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, а также `ripgrep 14.1.0-1` и `unzip 6.0-28ubuntu4.1`; в измерительном госте проверены 15 пакетов и инструменты (`TOOLS=PASS`, `PACKAGES=PASS`); подготовительный QEMU завершился штатно, ~3 мин 41 с |
| `TARGET` | **PASS** | **10 passed in 1.65s**, RC=0 (`tests/test_noble_stand_cleanup.py` + `tests/test_noble_vm_shutdown.py`): наблюдение scope и остальных ресурсов, ожидание переходного scope, раздельные `BUSY`/`UNCONFIRMED`, mount/netns/links, завершение VM |
| `SYSTEM` | **PASS** | **`1 passed in 327.78s` (5:27)**, 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA RC=0`, `ALL_RC=0` |
| `PANEL_HTTP` | **PASS** | все пять этапов × 2 суммы MATCH (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `UNIT_TRANSITION` | **PASS** | локальная модель воспроизведена на базовой установке; отказ неполного архива сохранил все unit-файлы побайтно (`RELEASE_UNITS_REJECTED_UNCHANGED`); обновление применило пакетные юниты и действующие защиты (`RELEASE_UNITS_EFFECTIVE_OK`); возврат к базовому пакету заменил модель пакетными файлами базы (`RELEASE_UNITS_BASELINE_OK`); подробности ниже |
| `CLEANUP` | **PASS** | наблюдатель без sudo: до теста `RC=0`, `{"state":"PASS","initial":[],"remaining":[],"elapsed_seconds":0.29}`; после pytest с `--wait-seconds 150`: `RC=0`, `{"state":"PASS","initial":["machine:xgwm","scope:machine-xgwm.scope"],"remaining":[],"elapsed_seconds":70.23}`; оба ресурса освободились за 70,23 с, `remaining` пуст до `poweroff` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~7 мин 28 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~3,4 с |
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

## `UNIT_TRANSITION`: модель локальных юнитов, отказ, обновление, возврат

Последовательность в тесте (все действия — внутри одноразового контейнера, значения
директив с рабочего шлюза не использовались):

1. **Свежая установка архива** → `check_release`: unit-файлы равны `packaging/` архива;
   панель `FRESH`; удаление.
2. **Базовая установка + локальная модель:** установлен базовый пакет `1914cda3`; затем
   в установленных unit-файлах воспроизведены локальные отличия рабочего шлюза:
   - `xgw.service`: удалены `MemoryDenyWriteExecute`, `SystemCallErrorNumber`,
     `SystemCallFilter`, `UMask`;
   - `xgw-core-recover@.service`: удалены `CapabilityBoundingSet`, `PrivateNetwork`,
     `UMask`;
   - `xgw-net.service`: добавлен комментарий;
   - выполнено `daemon-reload`, снят снимок локальных unit-файлов (`local_units`),
     напечатано `RELEASE_UNITS_LOCAL_MODEL_OK`; панель `PREVIOUS`.
3. **Отказ неполного архива:** при установке архива с удалённым `index.html` получен
   отказ; **все управляемые unit-файлы остались побайтно равны локальной модели**
   (`local_units`), то есть отказ не переписал и не удалил ни один фрагмент; настройки,
   `MainPID` и LAN через VPN сохранены; панель `REJECTED`;
   `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_INCOMPLETE_PANEL_REJECTED`.
4. **Обновление до архива:** unit-файлы побайтно равны `packaging/` архива
   `210c3f9b`; эффективные свойства: `xgw.service` — `ActiveState=active`,
   `UMask=0077`, `MemoryDenyWriteExecute=yes`, `NeedDaemonReload=no`;
   `xgw-core-recover@xray.service` и `xgw-core-recover@sing-box.service` —
   `PrivateNetwork=yes`, `UMask=0077`, `NeedDaemonReload=no`, `ReadWritePaths` содержит
   ожидаемый каталог Xray; `RELEASE_UNITS_EFFECTIVE_OK`; панель `UPGRADE`;
   `RELEASE_UPGRADE_OK`. Локальная модель при этом заменена пакетными файлами архива.
5. **Возврат к базовому пакету:** восстановленные unit-файлы побайтно равны
   `packaging/` базового пакета `1914cda3` и отличаются от `local_units`
   (`RELEASE_UNITS_BASELINE_OK`); панель `RESTORE`; LAN через мост sing-box
   (`RELEASE_LAN_SINGBOX_OK`); удаление — `RELEASE_REMOVAL_OK`.

Итог: отказ неполного архива сохраняет локальную модель побайтно; обновление применяет
пакетные юниты и действующие защиты; откат на базовый пакет **заменяет** локальную модель
пакетными файлами базы. Это зафиксировано отдельно от сохранности при отказе.

## `CLEANUP`: отчёт наблюдателя до выключения

Помощник `noble_stand_cleanup.py` (без sudo, от обычного пользователя):

- **До теста:** `RC=0`, `{"elapsed_seconds": 0.29, "initial": [], "remaining": [], "state": "PASS"}`;
  каталог стенда ещё не существовал.
- **После pytest** (`--wait-seconds 150`): `RC=0`,
  `{"elapsed_seconds": 70.23, "initial": ["machine:xgwm", "scope:machine-xgwm.scope"], "remaining": [], "state": "PASS"}`.
  Сразу после теста ещё наблюдались контейнер `machine:xgwm` и его scope; ожидание
  заняло **70,23 с** (в пределах 150 с), после чего оба ресурса освободились; в
  `remaining` — пусто; `CLEANUP RC=0`, `ALL_RC=0` до `poweroff`. Остальные проверяемые
  ресурсы (`netns:xgwm-inet`, `netns:xgwm-lan`, `link:xgwm-wan`, `link:xgwm-lan`,
  `mount:stand`) отсутствовали уже в `initial`.

## Подготовка, изоляция и сохранность

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером (`e1000`, user-mode NAT) установила 17 пакетов (15 стенда +
`ripgrep`/`unzip`), проверила их и выключилась; измерительный гость запущен с `-nic none`
(только `lo`), входы (`candidate.tar`, `baseline.tar`, `sources.sha256`, Linux-архив,
`Xray-linux-64.zip`, `sing-box-1.14.7-linux-amd64.tar.gz`) — на отдельном ext4-диске с
`readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`). В госте SHA-256 входов
сверены до и после (`FINAL_INPUT_SHA=0`); `TARGET.log/xml`, `SYSTEM.log/xml`,
`PACKAGES.log`, `CLEANUP-BEFORE.json` и `CLEANUP-AFTER.json` сохранены локально.
Принятый образ не менялся, финальный `qemu-img check` — 0 ошибок.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, оверлей, распакованные исходники и кандидат удалены.
Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `85ab7c70` меняет только системный тест `tests/stand/test_machine.py` (добавляет
модель локальных unit-фрагментов и проверки перехода), не меняя поставляемый код
`210c3f9b` и помощник очистки. В одноразовой VM пройдены все этапы: свежая установка
архива; базовая установка с воспроизведённой локальной моделью (отсутствующие директивы
`xgw.service` и `xgw-core-recover@.service`, комментарий в `xgw-net.service`); отказ
неполного архива с побайтной сохранностью всех unit-файлов; обновление, применившее
пакетные юниты и подтвердившее действующие защиты (`UMask`, `MemoryDenyWriteExecute`,
`PrivateNetwork`, `ReadWritePaths`, без `NeedDaemonReload`); возврат к базовому пакету,
заменивший локальную модель пакетными файлами базы; панель и LAN проверены на всех
этапах, десять SHA-256 по HTTP совпали. `1 passed in 327.78s`, `SYSTEM RC=0`,
`MARKERS RC=0`, `FINAL_INPUT_SHA=0`; `TARGET` 10/10; наблюдатель очистки до и после
теста — `state=PASS`, `remaining=[]` (после теста ожидание 70,23 с из 150 с). Гость
выключен штатно, принятый образ и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
