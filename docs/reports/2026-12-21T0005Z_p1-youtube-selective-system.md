# ThinkCentre · P1 · Установка и откат общего архива YouTube с VPN и FreePool в VM

Проведена системная репетиция перехода с установленной v0.2.0 (архив `ae5c6b30…`,
2 210 773 байта) на объединённый архив YouTube-selective (`12868960…`,
2 212 673 байта), который дополнительно содержит принятые изменения FreePool; база
`ae5c6b30…`, промежуточный FreePool `eca15d15…` на рабочем шлюзе не устанавливался.
Кандидат `1b08c49c` меняет только `tests/stand/test_machine.py`: системный тест
расширен до **14 этапов** (FRESH, PREVIOUS, **9** отказов неполного архива, UPGRADE,
RESTORE, LOCAL_RESTORE), пяти HTTP-ответов и одиннадцати хешей кода/ресурсов на
этап. В одноразовой Noble VM с вложенным `systemd-nspawn` стендом: **`TARGET`
10/10**, **`SYSTEM` 1/1**, `AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70 FILE_HASHES=154`;
на каждом этапе 636/636 файлов, Zapret2 1.0.9, `DB=OK`, ожидаемые байты новых
YouTube-модулей; `youtube_scope=true` только на FRESH/UPGRADE. **`QT_USER=CONFIRMED`**
(уточнение предыдущего отчёта, повтор не требовался) и **`PACKED_NODE`** уточнён по
фактически читаемым файлам. **`HOST_READY` — BLOCKED**, **`WORKING_UPDATE=BLOCKED`**:
`SYSTEMD_RELOAD_PENDING` (NeedDaemonReload=yes у 5 из 5 проверяемых юнитов); **`APPLY=SKIPPED`**. Итог системной репетиции — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-youtube-selective-system-2026-12-20-1b08c49c` |
| SHA ТЗ (коммит публикации карточки и бандла) | `f1c32be538c12f43ce6621a605b8839b7428cde8` |
| Отчёт приёмки архива | `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` — `2026-12-20T2305Z_p1-youtube-selective-release.md` |
| ТЗ приёмки архива | `3062146cd63728c76048b033e848106c7cd2a912` |
| Кандидат со стендом | `1b08c49c77ef3680c0c64b9ef42a7ba181878669` |
| Родитель, кандидат архива | `6911124241835b31c2b8ce22f156f4b217a1a977` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/youtube-selective-system-20261220`; `da57f2ca0f589c3f99578596394adb74b37d7ee58358aa08525ebc1771393719` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `4d2124e5c841f8c3da91cb593d32751f6ab2b196aeb15a2ba373ecafc050e4ed`; изменён ровно один файл `tests/stand/test_machine.py` (SHA-256 `6e2a26262f3b887df81a85f40154bbfdde8f13b3fe06f3585125803f249205b4`, +65/−15) |
| Архив обновления | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`, **2 212 673 байта**; SHA-256 бандла приёмки архива `f8491187…` сверен |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, **2 210 773 байта**; база последнего отчёта установки — `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Xray 26.11.9 | SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9 | SHA-256 `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`docs/helpers/noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1; `boot_id` `689df419-2b90-4b97-a068-42bbab5c0c44` |
| Окно VM | подготовка 23:24:53–23:36:34 UTC (11 мин 41 с); прогон 23:37:20–23:56:46 UTC (19 мин 26 с), старт гостя 23:38:59 UTC |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт приёмки — предок ТЗ, `3062146c` — предок отчёта, бандл приёмки архива `f8491187…` сверен по SHA-256; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `69111242`; изменён только `tests/stand/test_machine.py`; `candidate.tar`, оба архива, Xray, sing-box и Geo-файлы сверены; `qemu-img create` создал одноразовый оверлей от принятого qcow2 |
| `QT_USER` | **CONFIRMED** | повтор не требовался: в сохранённом сценарии `guest-root` запускает `guest-check` через `runuser -u ubuntu`; `guest-check` и `card-C` требуют `EUID != 0` и вызывают `release_archive_gui`, дочерние pytest и Node без `sudo`; установка шла во временный префикс, а не в системный root; `PACKAGES=PASS`, `ENVIRONMENT=PASS`, `PREFIX=PASS` подтверждают обычного пользователя. Формулировка «под root гостя» в отчёте `3836f890` была неточной; `sudo` использовался только для `systemctl poweroff` после прогона |
| `PACKED_NODE` | **PASS (уточнение)** | сценарий Node из кандидата читает только `src/xgw/ui/zapret2.js`, `src/xgw/ui/zapret2.html` и `src/xgw/ui/app.js`, распакованные из архива; `zapret2.css` и `app.css` Node не читает — они сверены побайтно при сборке/`PACKED_YOUTUBE_BYTES` и системным HTTP-тестом; 15 tests, 15 pass, 0 fail, 0 skipped (494,05 мс). Воспроизведение видео не проверялось |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до/после; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, смонтированы `ro,noatime`; `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью установила тот же набор пакетов; `noble_vm_baseline.sh --prepare-offline-guest` в измерительном госте: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `TARGET` | **PASS** | `tests/test_noble_stand_cleanup.py` (6) + `tests/test_noble_vm_shutdown.py` (4): **10 passed in 3,99 с**, RC=0; JUnit 10, 0 failed/errors/skipped |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed in 980,96 с (16:20)**, RC=0; 14 этапов, 9 отказов, 5 HTTP и 11 хешей кода/ресурсов на этап; `AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70 FILE_HASHES=154 STAMP=d49c2e9cad3037a2`; `TARGET RC=0`, `SYSTEM RC=0`, `CLEANUP RC=0`, `AUDIT RC=0`, `GUEST_CHECK_RC=0` |
| `AUDIT` | **PASS** | `AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70 FILE_HASHES=154 STAMP=d49c2e9cad3037a2`; HTTP-строк 70, хешей кода/ресурсов 154; все маркеры `RELEASE_INCOMPLETE_*`, `RELEASE_UNITS_*`, `RELEASE_FRESH/UPGRADE/RESTORE/LAN/REMOVAL_OK` — по одному разу; `youtube_scope` TRUE только FRESH/UPGRADE, иначе ABSENT; `MODE=off` |
| `FILES` | **PASS** | `RELEASE_FILES` на всех 14 этапах: `MATCH=636 BUNDLE=MATCH DB=OK` — 636/636 установленных файлов совпали с деревом этапа, Zapret2 1.0.9 валиден и равен источнику, `PRAGMA quick_check=ok`; отдельная файловая репетиция не выполнялась |
| `REJECTED` | **PASS** | 9/9 отказов неполного архива: панель (`index.html`), `zapret2.html`, `zapret2.css`, `zapret2.js`, `sidebar.py`, `catalog.py`, `map_points.json`, `window.py`, `locations.py`; код `install.sh` = 1 с именем файла; PID, локальные юниты, веб-панель, Qt-файлы, настройки и LAN сохранялись; после каждого — 636/636, `BUNDLE=MATCH`, `DB=OK`, прежние байты и отпечаток `567839ff1b755248` |
| `GUI` | **PASS** | 14 этапов × 11 хешей кода/ресурсов = **154**: `SIDEBAR`, `GUI_CATALOG`, `GUI_WINDOW`, `GUI_LOCATIONS`, `LAUNCHER`, `GUI_MANIFEST`, `GUI_MAP`, `GUI_OPERATIONS`, `GUI_ZAPRET2`, `ZAPRET2_CONTROL`, `ZAPRET2_MANAGEMENT`; FRESH/UPGRADE — байты нового архива и новый отпечаток `d49c2e9cad3037a2`, остальные — байты базы и `567839ff1b755248`; в каждом этапе ожидаемые модули импортируются из установленного префикса |
| `WEB` | **PASS** | 14 этапов × 5 HTTP-ответов = **70**: `app.js`, `index.html`, `zapret2.js`, `zapret2.css`, `zapret2.html`; на каждом этапе коды 200, тело совпало с источником этапа, один одноразовый вход на панель; одноразовые ссылки в отчёт не включены |
| `YOUTUBE_SCOPE` | **PASS** | `RELEASE_YOUTUBE_SCOPE`: FRESH/UPGRADE — `SCOPE=TRUE MODE=off`; PREVIOUS, все 9 отказов, RESTORE и LOCAL_RESTORE — `SCOPE=ABSENT MODE=off`; `without_vpn=false` на всех этапах |
| `LAN` | **PASS** | `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.9`; `RELEASE_LAN_SINGBOX_OK`: член с `sing-box` и мост на `hysteria2`, LAN-выход через VPN; после RESTORE/LOCAL_RESTORE LAN вновь работает |
| `DB` | **PASS** | `PRAGMA quick_check=ok` на всех 14 этапах (`DB=OK` в каждой строке `RELEASE_FILES`) |
| `ROLLBACK` | **PASS** | PREVIOUS → локальная модель/резервная копия юнитов → 9 отказов без изменений (`RELEASE_UNITS_REJECTED_UNCHANGED`) → UPGRADE с эффективными свойствами (`RELEASE_UNITS_EFFECTIVE_OK`) → RESTORE с базовыми юнитами (`RELEASE_UNITS_BASELINE_OK`) → возврат локальных юнитов с перезагрузкой (`LOCAL_RESTORE`, `RELEASE_UNITS_LOCAL_RESTORE_OK`) → удаление (`RELEASE_REMOVAL_OK`); настройки и БД сохранены |
| `CLEANUP` | **PASS** | observer до/после: `state=PASS`, `initial=[]`, `remaining=[]`; `CLEANUP RC=0`; установленных файлов/юнитов XGW нет; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_noble_stand_cleanup`, `test_release_archive*`, `systemd-nspawn`, `test_machine` — по 0; рабочий каталог удалён, временных каталогов стенда 0; в оверлее остался только каталог корня стенда без ресурсов |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 4,91 %, fragmented 6,82 %, end offset 1 055 129 600); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈11,5 с; принятый qcow2 после выключения совпал |
| `HOST_READY` | **BLOCKED** | чтение RC=0: `ARCHIVE=PASS`; `installed=BASELINE` 636/636, от кандидата отличаются **9** файлов (`matched_candidate=627`, missing/extra/drift 0); `registered_units` 10/10; `release_bundle` VALID/MATCH 1.0.9; снимок свежий `HEALTHY`, 5/5 живых; активная генерация `green` подтверждена; единственный блокировщик — `SYSTEMD_RELOAD_PENDING`: **5 из 5** проверяемых юнитов имеют `NeedDaemonReload=yes`; `ready=false` |
| `WORKING_UPDATE` | **BLOCKED** | причина — `SYSTEMD_RELOAD_PENDING`; рабочая установка и изменение systemd требуют отдельного решения владельца; рабочий шлюз только читался |
| `APPLY` | **SKIPPED** | установка, перезагрузка, восстановление и удаление выполнялись только во вложенном стенде одноразовой VM; рабочий шлюз не менялся |

## `QT_USER` и уточнение `PACKED_NODE`

В отчёте `3836f890` временная установка была описана как выполненная «под root гостя».
Проверка сохранённого сценария (`guest-root.sh`, `guest-check.sh`, `card-C.sh`) и
журналов показывает иное: `guest-root` запускает `guest-check` как
`runuser -u ubuntu -- env TEST_PY=/home/ubuntu/xgw-venv/bin/python …`; `guest-check`
и `card-C` явно требуют `EUID != 0`; `release_archive_gui`, pytest и Node запускались
от того же обычного пользователя без `sudo`; `PACKAGES=PASS`, `ENVIRONMENT=PASS` и
`PREFIX=PASS` это подтверждают. `sudo` применялся только для `systemctl poweroff`
после завершения прогона. Поэтому **`QT_USER=CONFIRMED`**, повтор `PACKED_GUI` не
выполнялся; формулировка «под root гостя» считается неточной.

Уточнение `PACKED_NODE`: Node-сценарий `tests/test_zapret2_web_refresh.cjs` читает из
распакованного архива `src/xgw/ui/zapret2.js`, `src/xgw/ui/zapret2.html` и
`src/xgw/ui/app.js`; `zapret2.css` и `app.css` им не читаются. CSS-байты проверены
побайтным сравнением архива (`PACKED_YOUTUBE_BYTES=MATCH FILES=7`) и системным
HTTP-тестом в этой задаче (`RELEASE_PANEL_ZAPRET2_CSS`). Node дал 15 tests, 15 pass,
0 fail, 0 skipped (494,05 мс); проверка не включает воспроизведение видео.

## `SYSTEM`: 14 этапов, 9 отказов

Общие значения: на каждом этапе `RELEASE_FILES MATCH=636 BUNDLE=MATCH DB=OK`;
HTTP `PANEL_JS`, `PANEL_HTML`, `PANEL_ZAPRET2_JS`, `PANEL_ZAPRET2_CSS`,
`PANEL_ZAPRET2_HTML` — 5 ответов; 11 хешей кода/ресурсов. `youtube_scope=true`
(`MODE=off`) только на FRESH и UPGRADE, где установлен новый архив; на PREVIOUS,
девяти отказах, RESTORE и LOCAL_RESTORE — `youtube_scope` отсутствует (`SCOPE=ABSENT`),
отпечаток базы `567839ff1b755248`. Новый отпечаток FRESH и UPGRADE —
`d49c2e9cad3037a2`.

Девять отказов неполного архива: панель (`REJECTED`, `index.html`), затем новое
покрытие `zapret2.html` (`REJECTED_ZAPRET2_HTML`), `zapret2.css`
(`REJECTED_ZAPRET2_CSS`), `zapret2.js` (`REJECTED_ZAPRET2_JS`), далее
`sidebar.py`, `catalog.py`, `map_points.json`, `window.py`, `locations.py`.
В каждом случае `install.sh` возвращал 1 с именем отсутствующего файла; для файлов
веб-панели, включая три новых, проверялось сообщение «веб-панели». До и после отказа
сохранялись PID, юниты, панель, Qt-файлы, настройки и LAN; затем восстанавливались
636/636, `BUNDLE=MATCH`, `DB=OK`, байты и отпечаток базы. Маркеры
`RELEASE_INCOMPLETE_{PANEL,ZAPRET2_HTML,ZAPRET2_CSS,ZAPRET2_JS,GUI,GUI_CATALOG,GUI_MAP,GUI_WINDOW,GUI_LOCATIONS}_REJECTED`
присутствуют.

## `HOST_READY`: свежая сверка рабочего шлюза

После выключения VM выполнена одна свежая проверка только чтением штатным
помощником `release_archive_window_readiness` с распакованным базовым архивом v0.2.0
и новым архивом `12868960…`; `ARCHIVE=PASS`. Директивы, PID, пути и приватные данные
остались локально.

| Поле | Значение |
| --- | --- |
| `installed` | `state=BASELINE`; `expected=636`, `matched_baseline=636`, `matched_candidate=627`, `changed=9`, `missing=0`, `extra=0`, `drift=0` — дерево совпало с базой 636/636 и отличается от кандидата девятью файлами |
| `registered_units` | `expected=10`, `matched=10`, `missing=[]`, `modified=[]` |
| `release_bundle` | `source=VALID`, `target=MATCH`, `version=1.0.9` |
| `systemd` | `checked=5`; **`reload_pending` — 5 из 5** (`xgw.service`, `xgw-net.service`, `xgw-core.service`, `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`); `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]` |
| `desktop_entrypoints` / `session_desktop_entrypoint` | `launcher=MATCH`, `desktop_file=MATCH`, `session=MATCH` (`source=system`) |
| `snapshot` | `ready=true`, `state=HEALTHY`, `snapshot_time_state=fresh`, `snapshot_age_s=3,4`; участники `alive=5`, `dead=0`, `unmeasured=0`; запасные `total=131`, `last_scan_ok_or_slow=48`; ротация `assembly_state=idle`, `assembly_outcome=api`, `decision=state_not_eligible`, `eligible_paths=38`, `eligible_spares=48`, `last_rotation_age_s=981,2`, `watchdog_phase=complete` |
| `daemon_snapshot` | `current` |
| Активная генерация sing-box | `active=green`, `pending=null`, `draining=null`, маркер `managed` присутствует, `identity_ok=true`; служба `green` активна, `blue` неактивна; во время прогона шлюз сам переключил поколение `blue`→`green` (`assembly_outcome=api`, `last_rotation_age_s≈981 с`) |
| `blocked_by` | `["SYSTEMD_RELOAD_PENDING"]` |
| `HOST_READY` / `WORKING_UPDATE` | **BLOCKED** / **BLOCKED** — единственная причина `SYSTEMD_RELOAD_PENDING`; рабочая установка и изменение systemd требуют отдельного решения владельца |

Рабочий шлюз не изменялся нашими действиями: контрольные суммы конфигурации и панели
совпали; `xgw` и `xgw-xray` остались активны с прежними `MainPID` и `NRestarts=0`.
Во время прогона сам шлюз штатно переключил поколение sing-box `blue`→`green`
(`assembly_outcome=api`, `last_rotation_age_s≈981 с`); это его собственная ротация,
а не действие задания. `SYSTEMD_RELOAD_PENDING` — состояние systemd рабочего шлюза на момент проверки; в
режиме только чтения `daemon-reload` не выполнялся. Результат системной репетиции
(`SYSTEM=PASS`) отделён от допуска рабочего шлюза (`HOST_READY=BLOCKED`).

## Изоляция, сохранность и выключение

Измерительный гость запущен с `-nic none` (только `lo`), входы — на отдельном диске
с `readonly=on`, смонтированы `ro,noatime`. На диске входов: `candidate.tar`,
`baseline.tar.gz`, `upgrade.tar.gz`, `xray`, `sing-box`, `sources.sha256`; для штатного
`copy_core_files` рядом с Xray дополнительно размещены `geoip.dat` и `geosite.dat` из
принятого пакета Xray — пять закреплённых контрольных сумм `sources.sha256` не
менялись, оба Geo-файла сверены до и после. Принятый qcow2 до и после прогона совпал;
`qemu-img check` — 0 ошибок. Временные диски, seed, оверлей, распакованные исходники
и pin-каталог удалены; локально сохранены журналы, JUnit, JSON очистки и готовности,
оба архива с контрольными суммами. В гостевом оверлее после штатной очистки не
осталось ресурсов стенда, процессов и установленных файлов/юнитов XGW; остался только
каталог корня стенда без ресурсов. Рабочий шлюз не изменялся — **`APPLY=SKIPPED`**.

## Вывод

Объединённый архив `12868960…` (2 212 673 байта) прошёл системную репетицию в
одноразовой Noble VM: установка с v0.2.0, девять отказов неполного архива (включая
`zapret2.html`, `zapret2.css`, `zapret2.js`), обновление, откат, возврат локальных
юнитов с перезагрузкой и удаление подтверждены. На всех 14 этапах — 636/636 файлов,
Zapret2 1.0.9, `DB=OK`, 5 HTTP-ответов и 11 хешей кода/ресурсов; `youtube_scope=true`
только на FRESH/UPGRADE; `TARGET` 10/10, `SYSTEM` 1/1, `AUDIT`, `CLEANUP` и `SHUTDOWN`
— PASS; `QT_USER=CONFIRMED`. Свежая сверка рабочего шлюза подтвердила `BASELINE`
636/636, 10/10 юнитов, свежий `HEALTHY` 5/5 и активную генерацию `green` (после собственной ротации шлюза `blue`→`green`), но выявила
единственный блокировщик — `SYSTEMD_RELOAD_PENDING` (**5 из 5** юнитов):
`HOST_READY=BLOCKED`, `WORKING_UPDATE=BLOCKED`, **`APPLY=SKIPPED`**. Итог системной
репетиции — **`PASS`**; следующий этап — отдельное решение владельца по рабочему
обновлению и systemd.
