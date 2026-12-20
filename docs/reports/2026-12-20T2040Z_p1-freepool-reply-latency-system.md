# ThinkCentre · P1 · Установка и откат архива FreePool в VM

Проведена системная репетиция перехода с установленной поставки v0.2.0 (архив
`ae5c6b30…`, **2 210 773 байта**) на принятый архив `eca15d15…` (**2 211 584 байта**)
в одноразовой Ubuntu 24.04 Noble VM с вложенным `systemd-nspawn` стендом. Кандидат
`40531735` добавил в системный тест сверку установленных файлов, Zapret2 и БД на каждом
этапе, а также шестой отказ неполного архива — отсутствие `catalog.py`. Прогон прошёл:
**`TARGET` 10/10** (4,94 с), **`SYSTEM` 1/1** (1 044,45 с, 0:17:24), **`FILES` 636/636
на всех 11 этапах**, **`REJECTED` 6/6**. Все проверки `FRESH`, `PREVIOUS`, `UPGRADE`,
`RESTORE`, `LOCAL_RESTORE` и шести отказов — **PASS**; на каждом этапе `BUNDLE=MATCH`,
`DB=OK`, 22 HTTP SHA-256 и 77 проверок Qt (11 этапов × 7 модулей, 0 отсутствующих).
Отпечаток запуска FRESH и UPGRADE — новый `121790359b5728d5`; на базе, после отказов,
`RESTORE` и `LOCAL_RESTORE` — принятый `567839ff1b755248`. `CLEANUP` и `SHUTDOWN` —
PASS, принятый qcow2 после выключения не изменился.

Свежая сверка рабочего шлюза только чтением: установленное дерево — **`BASELINE`
636/636**, десять из десяти юнитов совпали, снимок свежий **`HEALTHY`**, отвечают 5 из
5 участников, активная генерация sing-box подтверждена (`blue`, `identity_ok=true`).
Однако у пяти юнитов `NeedDaemonReload=yes`, поэтому единственный блокировщик —
**`SYSTEMD_RELOAD_PENDING`**, `ready=false`; **`WORKING_UPDATE=BLOCKED`**. Установка на
рабочий шлюз не выполнялась — **`APPLY=SKIPPED`**. Итог системной приёмки — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-reply-latency-system-2026-12-20-40531735` |
| SHA ТЗ (коммит публикации карточки и бандла) | `ee1bc6e67db67aa287582daadd30933551e19bcb`; SHA-256 карточки `aaab64e158e22c91c05a6deff475d95475f0ccae813fe6ff599fe8717d3b4eb9` |
| Отчёт приёмки архива | `9625ed31d6a4b9a08c1908adb22d47ca716e9bcb` — `2026-12-20T1935Z_p1-freepool-reply-latency-release.md`, входит в историю ТЗ |
| ТЗ приёмки архива | `cf09508c3622690c1f66d08f5328f7fa1b3e7c02` |
| Кандидат со стендом | `40531735ac6269e694b0eb2d57f9882828d269a2` |
| Родитель кандидата (кандидат архива) | `0a0d892f9feab1a628d5982aa1677cfb23a038fb` |
| Ref и SHA-256 бандла | `refs/heads/codex/freepool-reply-latency-system-20261220`; `5af20519b4c4b7071edccf1b764e4338fabb5304f105103c723c3b54ca80f054` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат, `FETCH_HEAD` = кандидат |
| SHA-256 candidate.tar | `46ca1ef1f4529b544af2716cc7e23046248dcc43ea60f7e053363cddbf58eb08`; изменён ровно один файл — `tests/stand/test_machine.py` (SHA-256 `48969b3b71d173f446c02bb371a88dcc78fb6d57909e8d4493a1956d023c6daa`, +28/−3) |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, **2 210 773 байта**; база последнего отчёта установки — `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Архив обновления | `eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`, **2 211 584 байта** |
| Xray 26.11.9 | SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`, 35 434 620 байт |
| sing-box 1.14.9 | SHA-256 `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f`, 82 034 917 байт |
| SHA-256 `sources.sha256` | `7e76e59782fd599aa5aca06dc3c54300d96f1a00b46aba6b8b6c2e23331ceeeb`; пять закреплённых входов и контрольные суммы сверены до и после прогона |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`, 6 156 124 160 байт — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`docs/helpers/noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1; `boot_id` `b4f1d0c3-e231-497b-acde-298031337d03` |
| Окно VM | подготовка 19:59:21–20:10:32 UTC (11 мин 11 с), прогон 20:11:19–20:32:22 UTC (21 мин 03 с); старт гостя 20:13:23 UTC |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `report` и ТЗ приёмки — предки ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = `0a0d892f`; изменён только `tests/stand/test_machine.py`; `candidate.tar` и пять входов сверены; `sources.sha256`, `candidate.tar`, оба архива, Xray, sing-box, `geoip.dat` и `geosite.dat` сверены до и после; `qemu-img create` создал одноразовый оверлей от принятого qcow2 |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; гость без сети (`-nic none`, только `lo`), входной диск отдельный, `readonly=on`, смонтирован `ro,noatime` (`INPUTS_OPTIONS=ro,noatime`); `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS`; установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.17`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`, `openssl 3.0.13-0ubuntu3.18`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; `unattended-upgrades` и `apt-daily*` остановлены и замаскированы только в одноразовой VM; в измерительном госте `noble_vm_baseline.sh`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `TARGET` | **PASS** | `tests/test_noble_stand_cleanup.py` (6) + `tests/test_noble_vm_shutdown.py` (4): **10 passed in 4.94s**, RC=0; JUnit 10, 0 failed/errors/skipped |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed in 1044.45s (0:17:24)**, RC=0, `MARKERS RC=0`, `AUDIT=PASS`; JUnit 1, 0 failed/errors/skipped; 11 этапов, 22 HTTP SHA-256, 77 Qt SHA-256, 11 `RELEASE_FILES`, 6 отказов |
| `FILES` | **PASS** | `RELEASE_FILES` на всех 11 этапах: `MATCH=636 BUNDLE=MATCH DB=OK` — 636/636 установленных файлов совпали с деревом этапа, Zapret2 1.0.9 валиден и равен источнику, `PRAGMA quick_check` = `ok`. Отдельная файловая репетиция не выполнялась: по карточке её заменяет системная сверка всех этапов |
| `REJECTED` | **PASS** | 6/6 отказов неполного архива: панель, sidebar, **catalog**, карта, окно, модуль стран; код `install.sh` = 1 с именем отсутствующего файла; PID, локальные юниты, веб-панель, Qt-файлы, настройки и LAN сохранялись; после каждого — 636/636, `BUNDLE=MATCH`, `DB=OK`, байты и отпечаток `567839ff1b755248` |
| `CLI` | **PASS** | в `SYSTEM` успешно выполнены `packaging/install.sh --yes`, `xgw status --json`, `xgw panel`, `xgw uninstall --yes` (RC=0 на всех фазах и при удалении); установленная версия — `0.2.0` (`src/xgw/__init__.py` входит в 636/636) |
| `GUI` | **PASS** | 11 этапов × 7 модулей = **77 SHA-256**, 0 `ABSENT`: `SIDEBAR`, `GUI_CATALOG`, `GUI_WINDOW`, `GUI_LOCATIONS`, `LAUNCHER`, `GUI_MANIFEST`, `GUI_MAP`; 11 строк `RELEASE_GUI_STAMP`; FRESH и UPGRADE — `121790359b5728d5`, остальные — `567839ff1b755248`; новые байты `sidebar.py`/`catalog.py` и новый отпечаток отличаются от базы |
| `WEB` | **PASS** | 11 этапов × 2 ассета = **22 SHA-256**: `PANEL_JS` `57bc6868…` и `PANEL_HTML` `cd03f142…` совпали с источником этапа и отданным HTTP-ответом (200); одноразовые ссылки не сохранены |
| `LAN` | **PASS** | `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.9`; `RELEASE_LAN_SINGBOX_OK`: член с `sing-box` и мост на `hysteria2`, LAN-выход через VPN; после `RESTORE`/`LOCAL_RESTORE` LAN вновь работает |
| `DB` | **PASS** | `PRAGMA quick_check` = `ok` на всех 11 этапах (`DB=OK` в каждой строке `RELEASE_FILES`) |
| `ROLLBACK` | **PASS** | `PREVIOUS` → локальная модель юнитов и резервная копия → 6 отказов без изменений (`RELEASE_UNITS_REJECTED_UNCHANGED`) → `UPGRADE` с эффективными свойствами (`RELEASE_UNITS_EFFECTIVE_OK`) → `RESTORE` с базовыми юнитами (`RELEASE_UNITS_BASELINE_OK`) → возврат локальных юнитов с перезагрузкой (`RELEASE_UNITS_LOCAL_RESTORE_OK`, `LOCAL_RESTORE`) → удаление (`RELEASE_REMOVAL_OK`); настройки и БД сохранены |
| `CLEANUP` | **PASS** | observer до: `state=PASS`, `initial=[]`, `remaining=[]`, `elapsed_seconds=0.22`; после: `state=PASS`, `initial=[]`, `remaining=[]`, `elapsed_seconds=0.14`; `CLEANUP RC=0`, ожидание не потребовалось; установленных файлов XGW и юнитов нет; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_noble_stand_cleanup`, `test_release_archive*`, `systemd-nspawn`, `release_archive_rollback` — по 0; рабочий каталог удалён, временных каталогов стенда 0; в одноразовом оверлее остался только каталог корня стенда без ресурсов стенда |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (`15689/327680 = 4,79 %` allocated, `6,98 %` fragmented, 0 сжатых, end offset 1 029 701 632); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` 20:32:10Z до `reboot: Power down` ≈12,9 с; QEMU завершился в 20:32:22Z |
| `HOST_READY` | **BLOCKED** | чтение RC=0: `ARCHIVE=PASS`; `installed=BASELINE` 636/636 (от кандидата отличаются 2 файла, `matched_candidate=634`, missing/extra/drift 0); `registered_units` 10/10; `release_bundle` VALID/MATCH 1.0.9; снимок `HEALTHY`, свежий, 5/5 живых; активная генерация `blue` подтверждена; **единственный блокировщик `SYSTEMD_RELOAD_PENDING`** — `NeedDaemonReload=yes` у 5 юнитов; `ready=false`, `WORKING_UPDATE=BLOCKED` |
| `APPLY` | **SKIPPED** | установка на рабочий шлюз не выполнялась; шлюз только читался; проверка и резервная копия для окна будут повторены отдельно |

Незавершённых фаз нет. Причина блокировки рабочего обновления — состояние systemd на
рабочем шлюзе, а не результат гостевой репетиции.

## `SYSTEM`: 11 этапов, файлы, HTTP и Qt

Общие для всех 11 этапов значения: HTTP `PANEL_JS` = `57bc6868…`, `PANEL_HTML` =
`cd03f142…`; Qt `GUI_WINDOW` = `30750748…`, `GUI_LOCATIONS` = `82bb557c…`, `LAUNCHER` =
`762a001c…`, `GUI_MANIFEST` = `ddbaa857…`, `GUI_MAP` = `e63255eb…`. На каждом этапе —
`RELEASE_FILES MATCH=636 BUNDLE=MATCH DB=OK`. Ниже различающиеся значения:

| Этап | `SIDEBAR` | `GUI_CATALOG` | `GUI_STAMP` | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` | `09eab1c2…` | `21c6f3f9…` | `121790359b5728d5` | **PASS** |
| `PREVIOUS` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `REJECTED` (панель) | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `REJECTED_SIDEBAR` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `REJECTED_GUI_CATALOG` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `REJECTED_GUI_MAP` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `REJECTED_GUI_WINDOW` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `REJECTED_GUI_LOCATIONS` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `UPGRADE` | `09eab1c2…` | `21c6f3f9…` | `121790359b5728d5` | **PASS** |
| `RESTORE` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |
| `LOCAL_RESTORE` | `6f196824…` | `76528cad…` | `567839ff1b755248` | **PASS** |

Полные SHA-256: `SIDEBAR` нового архива —
`09eab1c29cb64512dec4b1da98f006f9d37f6fb055a8f8e41da12fbd416c3cec`, базы —
`6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10`; `GUI_CATALOG`
нового архива — `21c6f3f9849363cd0d6bfbb5d0c42f5b942077d509024a50fcac98d13aa7f818`,
базы — `76528cad73a8ac20c5a246fd167e9a4d6e573b71bd8ce90d8c3959a5ca96574a`. Остальные
пять модулей на всех этапах: `GUI_WINDOW`
`30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6`, `GUI_LOCATIONS`
`82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9`, `LAUNCHER`
`762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a`, `GUI_MANIFEST`
`ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369`, `GUI_MAP`
`e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9`. HTTP: `app.js`
`57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `index.html`
`cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`. Всего 22 HTTP
SHA-256 и 77 Qt SHA-256; `ABSENT` нет. Отпечаток базы `567839ff1b755248` совпал с
закреплённым, новый отпечаток `121790359b5728d5` одинаков для установки и обновления и
отличен от базы.

### Шесть отказов неполного архива

Перед установкой обновления из архива поочерёдно изымался один файл; установка
завершалась кодом 1 с упоминанием этого файла, после чего файл возвращался.

| Этап | Изъятый файл | Маркер | Сохранено |
| --- | --- | --- | --- |
| `REJECTED` | `src/xgw/ui/index.html` | `RELEASE_INCOMPLETE_PANEL_REJECTED` | процесс, юниты, панель, Qt, настройки, LAN |
| `REJECTED_SIDEBAR` | `vpn_ui/xgw/sidebar.py` | `RELEASE_INCOMPLETE_GUI_REJECTED` | то же |
| `REJECTED_GUI_CATALOG` | `vpn_ui/xgw/catalog.py` | `RELEASE_INCOMPLETE_GUI_CATALOG_REJECTED` | то же |
| `REJECTED_GUI_MAP` | `vpn_ui/assets/map_points.json` | `RELEASE_INCOMPLETE_GUI_MAP_REJECTED` | то же |
| `REJECTED_GUI_WINDOW` | `vpn_ui/xgw/window.py` | `RELEASE_INCOMPLETE_GUI_WINDOW_REJECTED` | то же |
| `REJECTED_GUI_LOCATIONS` | `vpn_ui/xgw/locations.py` | `RELEASE_INCOMPLETE_GUI_LOCATIONS_REJECTED` | то же |

После каждого отказа тест заново подтвердил PID демона, активные юниты, прежнюю
веб-панель, байты всех проверяемых Qt-файлов, настройки и LAN; `RELEASE_FILES` и
`RELEASE_GUI_STAMP` оставались на предыдущем состоянии — 636/636, `BUNDLE=MATCH`,
`DB=OK`, `567839ff1b755248`. Маркер `RELEASE_UNITS_REJECTED_UNCHANGED` подтвердил
неизменность локальной модели юнитов при первом отказе.

## `CLI`, `GUI`, `WEB`, `LAN`, `DB` и откат

- **CLI.** Установка и удаление выполнялись штатными `install.sh --yes` и
  `xgw uninstall --yes`; в ходе теста успешны `xgw status --json` и `xgw panel`.
  Установленная версия — `0.2.0`, её файлы входят в совпавшие 636/636.
- **GUI/Qt.** На каждом этапе сверены байты `sidebar.py` и `catalog.py` (оба изменённых
  Qt-модуля) и ещё пяти Qt-сущностей; проверено, что импортируемые модули разрешаются в
  установленный префикс, а отпечаток запуска соответствует этапу. 77 проверок, 0
  отсутствующих.
- **WEB.** На каждом этапе панель отдала `app.js` и `index.html` с ожидаемыми байтами и
  кодом 200; 22 проверки.
- **LAN.** Стенд поднял `sing-box` 1.14.9 и Xray 26.11.9; проверены член с `sing-box`,
  мост на `hysteria2` и выход LAN через VPN. `RELEASE_LAN_SINGBOX_OK`.
- **DB.** На всех 11 этапах `PRAGMA quick_check` вернул `ok`; БД при откатах, обновлении,
  откате и удалении сохранялась.
- **ROLLBACK.** Подтверждены: установка базы (`PREVIOUS`), локальная модель и резервная
  копия юнитов, неизменность при шести отказах, свойства эффективных юнитов после
  обновления, возврат базовых юнитов при `RESTORE`, восстановление локальных юнитов с
  перезагрузкой (`LOCAL_RESTORE`), сохранение настроек и БД, удаление (`REMOVAL`).
- `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`,
  `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`,
  `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`, `RELEASE_FRESH_OK`,
  `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_REMOVAL_OK` присутствуют; `AUDIT=PASS`.

## `HOST_READY`: свежая сверка рабочего шлюза

После выключения VM выполнена одна свежая проверка только чтением штатным помощником
`release_archive_window_readiness` с распакованным базовым архивом v0.2.0 и новым
архивом `eca15d15…`; `ARCHIVE=PASS`. Значения директив, PID, пути, команды запуска и
приватные данные остались локально.

| Поле | Значение |
| --- | --- |
| `installed` | `state=BASELINE`; `expected=636`, `matched_baseline=636`, `matched_candidate=634`, `changed=2`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` — дерево совпало с базой 636/636 и отличается от кандидата двумя Qt-модулями |
| `registered_units` | `expected=10`, `matched=10`, `missing=[]`, `modified=[]`; все десять установленных юнитов совпали с базой |
| `release_bundle` | `source=VALID`, `target=MATCH`, `version=1.0.9` — Zapret2 1.0.9 валиден и установлен |
| `systemd` | `checked=5`, `confirmed=0`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, **`reload_pending` — все 5 юнитов** (`xgw.service`, `xgw-net.service`, `xgw-core.service`, `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`) |
| `unit_directives` | `{}` — изменённых относительно базы/кандидата юнитов нет |
| `desktop_entrypoints` | `launcher=MATCH`, `desktop_file=MATCH` |
| `session_desktop_entrypoint` | `state=MATCH`, `source=system` |
| `snapshot` | `ready=true`, `state=HEALTHY`, `reasons=[]`, `snapshot_time_state=fresh`, `snapshot_age_s=1.5`; участники: `alive=5`, `dead=0`, `unmeasured=0`; запасные: `total=128`, `last_scan_ok_or_slow=64`; ротация: `assembly_state=idle`, `assembly_outcome=unchanged`, `decision=null`, `dead_member_ages_known=0`, `eligible_paths=53`, `eligible_spares=64`, `last_rotation_age_s=221.9`, `watchdog_phase=checks` |
| `daemon_snapshot` | `current` — снимок создан после запуска текущего демона |
| Активная генерация sing-box | `active=blue`, `pending=null`, `draining=null`, маркер `managed` присутствует, `identity_ok=true`, `switches_24h=9`; служба `blue` активна, `green` неактивна |
| `blocked_by` | `["SYSTEMD_RELOAD_PENDING"]` |
| `WORKING_UPDATE` | **`BLOCKED`** — единственная причина: у пяти юнитов `NeedDaemonReload=yes`; состояние подтверждено повторным чтением |
| `APPLY` | **`SKIPPED`** — рабочий шлюз не изменялся |

Рабочий шлюз до и после чтения не менялся: контрольные суммы конфигурации и панели
совпали, основные службы остались активны, их `MainPID` и `NRestarts=0` не изменились.
`xgw` и `xgw-xray` активны, `xgw-singbox` неактивна при активной генерации `blue`.
`SYSTEMD_RELOAD_PENDING` — состояние systemd рабочего шлюза на момент проверки; в
режиме только чтения `daemon-reload` не выполнялся. Поэтому `HOST_READY` — **BLOCKED**,
`WORKING_UPDATE=BLOCKED`; для окна потребуется отдельное решение и устранение
блокировщика.

## Изоляция, сохранность и выключение

Измерительный гость запущен с `-nic none` (только `lo`), входы — на отдельном диске с
`readonly=on`, смонтированы `ro,noatime`. На диске входов: `candidate.tar`,
`baseline.tar.gz`, `upgrade.tar.gz`, `xray`, `sing-box`, `sources.sha256`; для штатного
копирования Xray рядом дополнительно размещены `geoip.dat` (`283119b5…`) и
`geosite.dat` (`daaae976…`) из принятого пакета Xray — пять закреплённых контрольных
сумм `sources.sha256` не менялись, оба Geo-файла также сверены до и после. Принятый
qcow2 до и после прогона совпал; `qemu-img check` — 0 ошибок. Временные диски, seed,
оверлей, распакованные исходники и pin-каталог удалены; локально сохранены журналы,
JUnit, JSON очистки и готовности, а также оба архива с контрольными суммами.

В гостевом оверлее после штатной очистки не осталось ни ресурсов стенда, ни процессов,
ни установленных файлов/юнитов XGW; остался только каталог корня стенда без ресурсов
стенда (аналогично принятому прогону). Рабочий шлюз не изменялся — **`APPLY=SKIPPED`**.

## Вывод

Системная приёмка архива `eca15d15…` (2 211 584 байта) пройдена: установка с нуля,
переход с установленной v0.2.0, шесть отказов неполного архива (включая
`RELEASE_INCOMPLETE_GUI_CATALOG_REJECTED`), обновление, откат, возврат локальных юнитов с
перезагрузкой и удаление подтверждены. На всех 11 этапах — 636/636 файлов, Zapret2 1.0.9,
`DB=OK`, 22 HTTP SHA-256 и 77 проверок Qt; `TARGET` 10/10, `SYSTEM` 1/1, `CLEANUP` и
`SHUTDOWN` — PASS. Свежая сверка рабочего шлюза подтвердила `BASELINE` 636/636, 10/10
юнитов, свежий `HEALTHY` 5/5 и активную генерацию `blue`, но выявила единственный
блокировщик — **`SYSTEMD_RELOAD_PENDING`** у пяти юнитов: `WORKING_UPDATE=BLOCKED`,
**`APPLY=SKIPPED`**. Итог системной приёмки — **`PASS`**; установка на рабочий шлюз не
выполнялась.
