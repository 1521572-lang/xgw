# ThinkCentre · P1 · Возврат локальных юнитов из копии после отката

Системная приёмка принятого Linux-архива `210c3f9b` (SHA-256 `2119d502…`, 2 209 494 байт)
в одноразовой VM с вложенным `systemd-nspawn` стендом. На базовой установке
воспроизведена локальная модель юнитов рабочего шлюза, сохранена в приватной копии
(`0700`, байты + права + владелец + группа всех управляемых unit-файлов), затем пройдены
отказ неполного архива, обновление и возврат к базовому пакету. После возврата локальные
unit-файлы восстановлены из копии с исходными правами/владельцем/группой, контейнер
перезагружен; подтверждены побайтное и метаданное совпадение, активность всех служб,
состояние **`HEALTHY`**, трафик тестового LAN через VPN, системный PID sing-box (если
ядро установлено) и оба HTTP-ответа базовой панели (`LOCAL_RESTORE`). Тест
`test_release_archive_install_upgrade_and_restore` прошёл: **`1 passed in 260.73s`**
(4:20), `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0`; двенадцать
совпадений SHA-256 по HTTP (6 этапов × `app.js` + `index.html`) — на месте. Наблюдатель
очистки: до и после теста `state=PASS`, `initial=[]`, `remaining=[]` (0,17 с и 0,02 с;
ожидание не потребовалось), `CLEANUP RC=0` до `poweroff`. `TARGET` 10/10. `PIN`,
`IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `PANEL_HTTP`, `UNIT_TRANSITION`,
`LOCAL_UNIT_ROLLBACK`, `CLEANUP`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-local-unit-rollback-2026-12-18-97183339` |
| SHA ТЗ (коммит публикации карточки) | `3c5b261b0687a56cdd5e6061c8e5f9904f9fd509` |
| Предыдущий отчёт очереди (06:07 UTC) | `462f6e93ffc6ebfaa158ea28ca785242ed127ebe` — `2026-12-18T0607Z_p1-release-device-unit-transition.md`, входит в ТЗ |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат со стендом | `9718333972f14456a670f318071ecafba64e0006` |
| Родитель и предок бандла | `33eea3e02ecad7932d903eb446175ebbd97be676` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-device-local-unit-rollback-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `bc9bcda6ae8d3cc4095b2f8e21df6a79e6a22a91b5d18f141006fc7ef5359559` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `db6febce99dbc29c5bc91daf7e54990b3be22123bf4d83457946a3dafb67780f` — изменён 1 файл: `tests/stand/test_machine.py` (`d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467`); поставляемые файлы равны `210c3f9b`, помощник `noble_stand_cleanup.py` равен `36c90b25`; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 494 байт**, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` — сверен на хосте и в госте; использована сохранённая локальная сборка |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 нового `app.js` / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 архива Xray `26.11.9` amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`, сверен на хосте и в госте |
| SHA-256 архива sing-box `1.14.7` amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`, сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска, после теста и после финальной проверки |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7`; `boot_id` `a33a3e6b-0a30-4c56-9b95-d692c0249e10` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно `tests/stand/test_machine.py`; поставляемый код кандидата побайтно равен `210c3f9b`, помощник очистки — `36c90b25`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray, sing-box и `sources.sha256` сверены; SHA-256 `app.js`/`index.html` совпали с закреплёнными |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после работы; `qemu-img check` — 0 ошибок: 3,39 % до прогона, 4,71 % после теста; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0, `PACKAGES_SETUP=PASS`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, а также `ripgrep 14.1.0-1` и `unzip 6.0-28ubuntu4.1`; в измерительном госте проверены 15 пакетов и инструменты (`TOOLS=PASS`, `PACKAGES=PASS`); подготовительный QEMU завершился штатно, ~3 мин 58 с |
| `TARGET` | **PASS** | **10 passed in 4.02s**, RC=0 (`tests/test_noble_stand_cleanup.py` + `tests/test_noble_vm_shutdown.py`): наблюдение scope и остальных ресурсов, ожидание переходного scope, раздельные `BUSY`/`UNCONFIRMED`, mount/netns/links, завершение VM |
| `SYSTEM` | **PASS** | **`1 passed in 260.73s` (4:20)**, 0 failed/errors/skips; метки: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`; `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0` |
| `PANEL_HTTP` | **PASS** | все шесть этапов × 2 суммы MATCH — 12 из 12 (таблица ниже); одноразовые ссылки и cookies в отчёт не включены |
| `UNIT_TRANSITION` | **PASS** | локальная модель на базовой установке (4 отсутствующие директивы `xgw.service`, 3 — `xgw-core-recover@.service`, комментарий в `xgw-net.service`); отказ неполного архива сохранил unit-файлы побайтно; обновление применило пакетные юниты и действующие защиты; возврат к базовому пакету заменил модель пакетными файлами базы |
| `LOCAL_UNIT_ROLLBACK` | **PASS** | локальная модель до обновления сохранена в приватной копии (`0700`) с байтами и метаданными (`mode`, `uid`, `gid`) всех управляемых unit-файлов; после возврата к базовому пакету копия проверена и локальные юниты восстановлены с исходными правами/владельцем/группой; контейнер перезагружен; байты и метаданные совпали, все службы `active`, состояние `HEALTHY`, LAN через VPN, системный PID sing-box подтверждён при установленном ядре, оба HTTP-ответа базовой панели `LOCAL_RESTORE` совпали; `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK` |
| `CLEANUP` | **PASS** | наблюдатель без sudo: до теста `RC=0`, `{"elapsed_seconds": 0.17, "initial": [], "remaining": [], "state": "PASS"}`; после pytest с `--wait-seconds 150`: `RC=0`, `{"elapsed_seconds": 0.02, "initial": [], "remaining": [], "state": "PASS"}`; оба раза `initial=[]` и `remaining=[]`, ожидание не потребовалось; `CLEANUP RC=0` до `poweroff` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~5 мин 13 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~3,6 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет. Фаза D (файловая репетиция при недоступном вложенном стенде) не
выполнялась: стенд был доступен, `SYSTEM` прошёл полностью.

## `PANEL_HTTP`: шесть этапов, обе суммы

| Этап | Установленная ревизия | `/app.js` SHA-256 | `/` (HTML) SHA-256 | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | свежая установка архива `210c3f9b` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `PREVIOUS` | база `1914cda3` + локальная модель юнитов | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `REJECTED` | отказ установке архива с удалённым `index.html` при локальной модели | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `UPGRADE` | обновление до `210c3f9b` | `57bc6868…` | `cd03f142…` | **MATCH ×2** |
| `RESTORE` | возврат на базу `1914cda3` | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |
| `LOCAL_RESTORE` | база + восстановленные из копии локальные юниты после перезагрузки контейнера | `af2bf875…` | `0d1b6381…` | **MATCH ×2** |

Полные значения: `app.js` нового архива —
`57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.js` базы —
`af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd`; `index.html` нового
архива — `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`,
`index.html` базы — `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed`.
На `LOCAL_RESTORE` тест запросил `/app.js` и авторизованный `/` после входа тестовой
панели; оба ответа совпали с файлами базовой панели и её SHA-256.

## `LOCAL_UNIT_ROLLBACK`: копия, восстановление, перезагрузка, HEALTHY и LAN

Последовательность в тесте (внутри одноразового контейнера; значения директив с рабочего
шлюза не использовались):

1. **Локальная модель и приватная копия.** После базовой установки `1914cda3` в
   unit-файлах воспроизведены локальные отличия (у `xgw.service` удалены
   `MemoryDenyWriteExecute`, `SystemCallErrorNumber`, `SystemCallFilter`, `UMask`; у
   `xgw-core-recover@.service` — `CapabilityBoundingSet`, `PrivateNetwork`, `UMask`; в
   `xgw-net.service` добавлен комментарий; `daemon-reload`), сняты `local_units` и
   `local_metadata` — `mode`, `uid`, `gid` для каждого из управляемых `UNIT_FILES`.
   В приватном каталоге `0700` создана копия `unit_backup`: все unit-файлы записаны с
   сохранением байтов и метаданных; проверено, что `unit_metadata(unit_backup)` равна
   `local_metadata`, а сохранённые байты — `local_units`; напечатано
   `RELEASE_UNITS_BACKUP_OK`. Копия остаётся в стенде до конца теста.
2. **Отказ неполного архива.** Установка архива с удалённым `index.html` отклонена;
   все unit-файлы побайтно равны локальной модели (`RELEASE_UNITS_REJECTED_UNCHANGED`);
   настройки, `MainPID` и LAN сохранены; панель `REJECTED`.
3. **Обновление и возврат к базе.** Обновление применило пакетные юниты и действующие
   защиты (`RELEASE_UNITS_EFFECTIVE_OK`), панель `UPGRADE`. Возврат к базовому пакету
   восстановил его unit-файлы, отличные от локальной модели
   (`RELEASE_UNITS_BASELINE_OK`), панель `RESTORE`.
4. **Восстановление локальных юнитов из копии.** Проверено, что копия по-прежнему равна
   `local_units` и `local_metadata`; все управляемые unit-файлы записаны обратно из
   `unit_backup` с исходными `mode`, `uid` и `gid` (атомарная запись). Контейнер
   перезагружен; после перезагрузки подтверждено: байты unit-файлов равны `local_units`,
   метаданные (`mode`/`uid`/`gid`) равны `local_metadata`; все службы `UNITS` —
   `active`; состояние шлюза — **`HEALTHY`**; исходящий адрес тестового LAN — через VPN;
   при установленном sing-box проверен его системный PID; оба HTTP-ответа базовой панели
   (`LOCAL_RESTORE`) совпали; напечатано `RELEASE_UNITS_LOCAL_RESTORE_OK`.
5. **Завершение штатных проверок.** После восстановления локальных юнитов и перезагрузки
   продолжены обычные проверки: файлы `install.py` базы, настройки, LAN
   (`RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`), удаление — `RELEASE_REMOVAL_OK`.
   `UNIT_TRANSITION` и `LOCAL_UNIT_ROLLBACK` записаны отдельно.

## `UNIT_TRANSITION`: локальная модель, отказ, обновление, возврат

Локальная модель на базовой установке; отказ неполного архива сохраняет все unit-файлы
побайтно; обновление применяет пакетные юниты и действующие защиты (`xgw.service`:
`ActiveState=active`, `UMask=0077`, `MemoryDenyWriteExecute=yes`,
`NeedDaemonReload=no`; `xgw-core-recover@xray`/`@sing-box`: `PrivateNetwork=yes`,
`UMask=0077`, `NeedDaemonReload=no`, `ReadWritePaths` содержит ожидаемый каталог Xray);
возврат к базовому пакету заменяет локальную модель пакетными файлами базы. Подробности
совпадают с принятым прогоном 06:07 UTC; в этом прогоне дополнительно подтверждены
приватная копия и восстановление локальных юнитов с перезагрузкой.

## `CLEANUP`: отчёт наблюдателя до выключения

- **До теста:** `RC=0`, `{"elapsed_seconds": 0.17, "initial": [], "remaining": [], "state": "PASS"}`;
  каталог стенда ещё не существовал.
- **После pytest** (`--wait-seconds 150`): `RC=0`,
  `{"elapsed_seconds": 0.02, "initial": [], "remaining": [], "state": "PASS"}`.
  Ни `machine:xgwm`, ни `scope:machine-xgwm.scope`, ни netns/veth/mount не оставались
  уже в `initial`; ожидание не понадобилось, `remaining` пуст до `poweroff`;
  `CLEANUP RC=0`, `ALL_RC=0`.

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

Кандидат `97183339` меняет только системный тест `tests/stand/test_machine.py` (добавляет
приватную копию локальной модели юнитов, восстановление из неё после возврата к базовому
пакету, перезагрузку контейнера и проверки байтов/прав/владельца/группы, `HEALTHY`, LAN и
HTTP панели), не меняя поставляемый код `210c3f9b` и помощник очистки. В одноразовой VM:
`1 passed in 260.73s`, `SYSTEM RC=0`, `MARKERS RC=0`, `FINAL_INPUT_SHA=0`, `ALL_RC=0`;
`TARGET` 10/10; двенадцать SHA-256 по HTTP на шести этапах (включая `LOCAL_RESTORE`)
совпали. Локальная модель сохранена в приватной копии и после отката восстановлена с
исходными байтами, правами, владельцем и группой; после перезагрузки контейнера службы
активны, шлюз `HEALTHY`, LAN идёт через VPN, HTTP базовой панели отвечает; очистка
подтверждена наблюдателем до выключения (`initial=[]`, `remaining=[]`, 0,02 с). Гость
выключен штатно, принятый образ и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
