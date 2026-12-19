# ThinkCentre · P1 · Установка и откат архива с возвратом фокуса к полю поиска Qt

Системная приёмка принятого Linux-архива `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`
(`ae5c6b30…`, **2 210 773 байта**) в отдельной Noble VM с вложенным `systemd-nspawn`
стендом. Системный тест `28afcdc3` без изменений проверил установку, пять отказов
неполного архива, обновление, откат и возврат локальных юнитов после перезагрузки:
**`SYSTEM` 1/1** (`1 passed in 593.31s`, 0:09:53), `TARGET` **10/10** (2,37 с),
`SYSTEM RC=0`, `MARKERS RC=0`. Все проверки прошли: `FRESH`, `PREVIOUS`, пять отказов
(`REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`,
`REJECTED_GUI_LOCATIONS`), `UPGRADE`, `RESTORE`, `LOCAL_RESTORE`. Сверено **20 SHA-256
HTTP** (`PANEL_JS`, `PANEL_HTML`) и **60 проверок Qt** (52 SHA-256 + 8 `ABSENT` для
`locations.py`). Отпечаток запуска при установке и обновлении один и тот же —
**`567839ff1b755248`**, отличен от отпечатка предыдущего архива `94228b7dc7f33b31`;
на базе, после отказов и после отката — `LEGACY`. При каждом из пяти отказов
сохранялись процесс, локальные юниты, веб-панель, проверяемые Qt-файлы, настройки и
тестовый LAN. `FILES`-репетиция независимо подтвердила обновление и откат:
`MANIFEST=MATCH FILES=631`, `UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`,
`ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`,
`FILES RC=0`. `CLEANUP` — `state=PASS`, `remaining=[]` до и после (код 0, ожидание не
потребовалось); перед выключением установленных файлов XGW и процессов Qt/Xvfb нет.

Отдельно от репетиций выполнена свежая сверка готовности рабочего шлюза только чтением:
`HOST_READINESS` — `installed=BASELINE` (631/631 файл базы), `registered_units=6/10`,
`systemd=5/5`, ярлык и графический сеанс — `MATCH`, `release_bundle` — `VALID`/`ABSENT`
(`1.0.9`), снимок свежий, но шлюз **`DEGRADED`**, `ready=false`, отвечают **2 из 5**
участников; единственный блокировщик — **`XGW_GATEWAY_NOT_HEALTHY`**. Поэтому
**`WORKING_UPDATE=BLOCKED`**; это состояние рабочего шлюза, а не результат системной или
файловой репетиции. Установка на шлюз не выполнялась — **`APPLY=SKIPPED`**. Итог
приёмки — **`PASS`**; `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `PANEL_HTTP`,
`SIDEBAR_SYSTEM`, `GUI_ASSETS_SYSTEM`, `GUI_WINDOW_SYSTEM`, `GUI_LOCATIONS_SYSTEM`,
`GUI_STAMP`, `UNIT_TRANSITION`, `LOCAL_UNIT_ROLLBACK`, `CLEANUP`, `FILES`, `SHUTDOWN` —
**PASS**; `HOST_READINESS` — чтение RC=0, `WORKING_UPDATE=BLOCKED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-return-focus-system-2026-12-19-b5cbbdeb` |
| SHA ТЗ (коммит публикации карточки) | `29d81ddf12f65433924038f50962ab813d2921bc` |
| Предыдущий отчёт очереди (19:54 UTC) | `a9b64caa7be2a783b111f69039359c5defdc095f` — `2026-12-19T1954Z_p1-gui-search-return-focus-release.md`, входит в ТЗ |
| Коммит публикации повторно используемого бандла | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| Кандидат со стендом | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` — совпал (`candidate^`) |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar / baseline.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53` / `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 списка изменённых путей | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` — 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` |
| Принятый системный тест | `28afcdc3c8d21d4d6f7b172627e3c2f85bd4a896` |
| Помощник готовности рабочего окна | `b3f7f908a9753828bc440336496f5bba5505994b` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 210 773 байта**, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` — точная сохранённая сборка из отчёта 19:54 UTC; сверена на хосте, в госте и после выключения |
| Xray 26.11.9 amd64 | `Xray-linux-64.zip`, SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| sing-box 1.14.7 amd64 | `sing-box-1.14.7-linux-amd64.tar.gz`, SHA-256 `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` |
| SHA-256 `sidebar.py` архива / базы | `6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10` / `dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588` |
| SHA-256 `locations.py` архива / базы | `82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9` / отсутствует |
| SHA-256 `window.py` архива / базы | `30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6` / `4bc2104d18502b9e48bb44a413c4a4ece2789c375c31eff80dfa50ed88b12491` |
| SHA-256 `main_xgw.py` архива / базы | `762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a` / `b3abfab8ae3cb6f5547e0822f38be98c9103ace57a1ace0b3514056b70db20d8` |
| SHA-256 Qt-манифеста архива / базы | `ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369` / `aa0a19855c270caf3464c51b5230cb3f226a11e66d7371c0dc7d7e449c463f41` |
| SHA-256 `app.js` архива / базы | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` / `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 `index.html` архива / базы | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` / `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 `map_points.json` архива и базы | `e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2; `boot_id` итогового прогона `01da0b55-07f4-4983-b2ad-448aacba5f41` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | RC=0, `PIN=PASS`, ≈41 с; карточка и бандл закреплены в коммите ТЗ; `parent`, `report`, `source_task`, `system_test`, `readiness`, `baseline`, `shutdown` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла; `git diff --exit-code` для системного теста, помощников готовности и очистки — без отличий; SHA-256 `candidate.tar`, `baseline.tar`, `sources.sha256` и закреплённых файлов архива/базы сверены; принятый qcow2 сверен, `qemu-img create` создал одноразовый оверлей (`IMAGE=PASS`) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; гость без сети (`-nic none`, только `lo`), входы — на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,noatime`); `qemu-img check` — 0 ошибок: `15674/327680 = 4,78 % allocated`, `7,18 % fragmented`, 0 сжатых кластеров |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, `PACKAGES_SETUP=PASS`, `PREP_RUN_RC=0`, QEMU RC=0 (510 с, 8:30); установлены `systemd-container 255.4-1ubuntu8.19`, `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`, `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`, `iproute2`, `curl`, `dnsutils`, `openssl`, `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`, `ripgrep 14.1.0-1`, `unzip 6.0-28ubuntu4.1`; инструменты `systemd-nspawn`, `machinectl`, `nsenter`, `ip`, `nft`, `nmcli`, `ufw`, `dnsmasq`, `sstpc`, `curl`, `rg`, `unzip` на месте; `unattended-upgrades`/`apt-daily*` остановлены и замаскированы только в одноразовой VM; в измерительном госте `noble_vm_baseline.sh`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `TARGET` | **PASS** | `tests/test_noble_stand_cleanup.py` (6) + `tests/test_noble_vm_shutdown.py` (4): **10 passed in 2.37s**, RC=0; JUnit 10, 0 failed/errors/skipped |
| `SYSTEM` | **PASS** | `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`: **1 passed in 593.31s (0:09:53)**, `SYSTEM RC=0`, `MARKERS RC=0`; JUnit 1, 0 failed/errors/skipped; 20 HTTP SHA-256, 52 Qt SHA-256, 8 `ABSENT`; все 18 обязательных маркеров и все этапы — в таблице ниже |
| `PANEL_HTTP` | **PASS** | 20 совпадающих SHA-256: `PANEL_JS` и `PANEL_HTML` по 10 этапам; для `FRESH`/`UPGRADE` — `57bc6868…`/`cd03f142…`, для `PREVIOUS`, пяти `REJECTED*`, `RESTORE`, `LOCAL_RESTORE` — `af2bf875…`/`0d1b6381…`; обе суммы каждого этапа совпали |
| `SIDEBAR_SYSTEM` | **PASS** | 10/10 этапов: `FRESH`/`UPGRADE` — `6f196824…`, `PREVIOUS`/отказы/`RESTORE`/`LOCAL_RESTORE` — `dd0cd5ee…` |
| `GUI_ASSETS_SYSTEM` | **PASS** | 10/10 этапов для `LAUNCHER` (`762a001c…` / `b3abfab8…`), `GUI_MANIFEST` (`ddbaa857…` / `aa0a1985…`), `GUI_MAP` (`e63255eb…` на всех этапах) |
| `GUI_WINDOW_SYSTEM` | **PASS** | 10/10 этапов: `FRESH`/`UPGRADE` — `30750748…`, остальные — `4bc2104d…` |
| `GUI_LOCATIONS_SYSTEM` | **PASS** | 10/10 этапов: `FRESH`/`UPGRADE` — SHA-256 `82bb557c…`; остальные 8 этапов — `ABSENT`; всего 60 проверок Qt = 52 SHA-256 + 8 `ABSENT` |
| `GUI_STAMP` | **PASS** | `FRESH` и `UPGRADE` — один новый отпечаток `567839ff1b755248` (совпал, отличен от `94228b7dc7f33b31`); `PREVIOUS`, пять `REJECTED*`, `RESTORE`, `LOCAL_RESTORE` — `LEGACY`; всего 10 строк `RELEASE_GUI_STAMP` |
| `UNIT_TRANSITION` | **PASS** | `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`; возврат локальных юнитов после перезагрузки подтверждён (`RELEASE_UNITS_LOCAL_RESTORE_OK`), эффективные и базовые юниты совпали |
| `LOCAL_UNIT_ROLLBACK` | **PASS** | локальная модель, резервная копия, неизменность при отказах и восстановление после перезагрузки подтверждены маркерами `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_LOCAL_RESTORE_OK` |
| `CLEANUP` | **PASS** | observer до: `state=PASS`, `initial=[]`, `remaining=[]`, `elapsed_seconds=0.29`; после: `state=PASS`, `initial=[]`, `remaining=[]`, `elapsed_seconds=0.05`; `CLEANUP RC=0`, ожидание не потребовалось; установленных файлов XGW нет (`XGW_OPT_PRESENT=0`, `XGW_BIN_PRESENT=0`), юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_noble_stand_cleanup`, `test_release_archive*`, `systemd-nspawn`, `release_archive_rollback` — по `0`. В одноразовом оверлее остались только пустой каталог корня стенда и рабочий каталог с root-принадлежащим `pytest` (удаление из-под ubuntu не завершилось); ресурсов стенда (machine/scope/netns/links/mount) нет, VM выключена |
| `FILES` | **PASS** | фаза D в той же VM от обычного пользователя (≈141 с): `ARCHIVE=PASS SHA256=ae5c6b30…`, `MANIFEST=MATCH FILES=631`, `CODE_COMPILE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`, `UNITS_CHANGED=xgw-core-recover@.service,xgw-core.service,xgw-net.service,xgw.service`, `UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`, `ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`, `FILES_CARD_RC=0`; контрольные суммы входов после репетиции совпали |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (`4,78 %` allocated, `7,18 %` fragmented, 0 сжатых, end offset 1 028 653 056); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` 20:32:20Z до `reboot: Power down` ≈9,2 с, QEMU завершился через ≈10 с после запроса (в пределах 480 с); полный запуск QEMU от 20:17:57Z до 20:32:30Z — 14 мин 33 с (включая загрузку и все проверки); принятый образ сверен после выключения |
| `HOST_READINESS` | **PASS (чтение, RC=0); шлюз не готов** | один JSON помощника `b3f7f908`: `ARCHIVE=PASS SHA256=ae5c6b30…`, `daemon_snapshot="current"`, `installed=BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`), `registered_units` (`expected=10`, `matched=6`, `missing=[]`, изменены `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`), `systemd` (`checked=5`, `confirmed=5`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]`), `unit_directives` — 4/4 `observed`, без `null`-сравнений и `added_locally`; `desktop_entrypoints` — `launcher=MATCH`, `desktop_file=MATCH`; `session_desktop_entrypoint` — `state=MATCH`, `source=system`; `release_bundle` — `source=VALID`, `target=ABSENT`, `version=1.0.9`; снимок `fresh`, `snapshot_age_s=3.7`, `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`, члены `alive=2`, `dead=3`, `unmeasured=0`, запасные `total=74`, `last_scan_ok_or_slow=34`, ротация `assembly_state=idle`, `assembly_outcome=null`, `decision=null`, `dead_member_ages_known=3`, `newest_dead_s=oldest_dead_s=245352.3`, `last_rotation_age_s=null`, `eligible_paths=24`, `eligible_spares=28`, `watchdog_phase=complete`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]` |
| `WORKING_UPDATE` | **`BLOCKED`** | единственная причина — **`XGW_GATEWAY_NOT_HEALTHY`**: рабочий шлюз `DEGRADED`, `ready=false`, отвечают 2 из 5 участников; остальные блокировщики отсутствуют; системная и файловая репетиции успешны, но рабочее обновление не готово к окну до свежего `HEALTHY` |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; шлюз только читался; проверка и резервная копия будут повторены перед отдельным окном |

Незавершённых фаз нет; первая причина недоступности — `XGW_GATEWAY_NOT_HEALTHY`
(состояние рабочего шлюза, не дефект архива и не результат репетиций).

## `SYSTEM`: этапы, HTTP и Qt

| Этап | HTTP `PANEL_JS` / `PANEL_HTML` | Qt `SIDEBAR` / `LAUNCHER` / `GUI_WINDOW` | `GUI_MANIFEST` / `GUI_MAP` / `GUI_LOCATIONS` | `GUI_STAMP` | Итог |
| --- | --- | --- | --- | --- | --- |
| `FRESH` | `57bc6868…` / `cd03f142…` | `6f196824…` / `762a001c…` / `30750748…` | `ddbaa857…` / `e63255eb…` / `82bb557c…` | `567839ff1b755248` | **PASS** |
| `UPGRADE` | `57bc6868…` / `cd03f142…` | `6f196824…` / `762a001c…` / `30750748…` | `ddbaa857…` / `e63255eb…` / `82bb557c…` | `567839ff1b755248` | **PASS** |
| `PREVIOUS` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `REJECTED` (панель) | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `REJECTED_SIDEBAR` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `REJECTED_GUI_MAP` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `REJECTED_GUI_WINDOW` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `REJECTED_GUI_LOCATIONS` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `RESTORE` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |
| `LOCAL_RESTORE` | `af2bf875…` / `0d1b6381…` | `dd0cd5ee…` / `b3abfab8…` / `4bc2104d…` | `aa0a1985…` / `e63255eb…` / `ABSENT` | `LEGACY` | **PASS** |

Все 10 этапов дают по 2 HTTP SHA-256 (итого 20), по 6 Qt-проверок (итого 60: 52
SHA-256 + 8 `ABSENT`). Маркеры `RELEASE_FRESH_OK`, `RELEASE_INCOMPLETE_PANEL_REJECTED`,
`RELEASE_INCOMPLETE_GUI_REJECTED`, `RELEASE_INCOMPLETE_GUI_MAP_REJECTED`,
`RELEASE_INCOMPLETE_GUI_WINDOW_REJECTED`, `RELEASE_INCOMPLETE_GUI_LOCATIONS_REJECTED`,
`RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`,
`RELEASE_REMOVAL_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`,
`RELEASE_UNITS_EFFECTIVE_OK`, `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_BACKUP_OK`,
`RELEASE_UNITS_LOCAL_RESTORE_OK`, `RELEASE_CORE xray 26.11.9`,
`RELEASE_CORE sing-box 1.14.7` присутствуют; `MARKERS RC=0`.

Пять отказов неполного архива — панель, Qt-список/sidebar, карта, основное окно и модуль
стран — отклонены с сохранением процесса, локальных юнитов, веб-панели, всех проверяемых
Qt-файлов, настроек и тестового LAN; после каждого отказа отпечаток остаётся `LEGACY`, а
суммы совпадают с базой. Обновление и установка дают один новый отпечаток запуска
`567839ff1b755248`, отличный от предыдущего принятого `94228b7dc7f33b31`; после `RESTORE`
и `LOCAL_RESTORE` — вновь `LEGACY`.

## `FILES`: файловая репетиция

Отдельно от `SYSTEM`, от обычного пользователя во временном префиксе на синтетической
копии базы: `ARCHIVE=PASS SHA256=ae5c6b30…`, `MANIFEST=MATCH FILES=631`,
`CODE_COMPILE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`,
`UNITS_CHANGED=xgw-core-recover@.service,xgw-core.service,xgw-net.service,xgw.service`,
`UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`,
`ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`;
`FILES RC=0`, контрольные суммы входов до и после совпали. `SYSTEM` и `FILES` — два
независимых результата, оба **PASS**.

## `HOST_READINESS`: классификация на рабочем шлюзе

| Поле | Значение |
| --- | --- |
| `WORKING_UPDATE` | **`BLOCKED`**; единственная причина — **`XGW_GATEWAY_NOT_HEALTHY`** |
| `blocked_by` | `["XGW_GATEWAY_NOT_HEALTHY"]`; `XGW_LAUNCHER_NOT_CONFIRMED`, `XGW_DESKTOP_ENTRY_NOT_CONFIRMED`, `XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED`, `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED`, `BASELINE_FILES_NOT_MATCHED`, `RELEASE_BUNDLE_BLOCKED`, `REGISTERED_UNITS_INCOMPLETE`, `SYSTEMD_UNIT_OVERRIDES_PRESENT`, `SYSTEMD_RELOAD_PENDING` отсутствуют |
| `installed` | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` (совпадение 631 файла базы) |
| `release_bundle` | `source=VALID`, `target=ABSENT`, `version=1.0.9` |
| `registered_units` | `expected=10`, `matched=6`, `missing=[]`; изменены `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; `matches_baseline=[xgw-core.service]` |
| `systemd` | `checked=5`, `confirmed=5`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |
| `unit_directives` | 4/4 `observed` (`xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`); `null`-сравнений нет, `added_locally=[]`, `reordered_only=false` |
| `desktop_entrypoints` | `launcher=MATCH`, `desktop_file=MATCH` |
| `session_desktop_entrypoint` | `state=MATCH`, `source=system` — системный ярлык графического сеанса подтверждён |
| `snapshot` | `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`, `snapshot_time_state=fresh`, `snapshot_age_s=3.7`, `replacement_unavailable_reported=false`; участники: `alive=2`, `dead=3`, `unmeasured=0` (отвечают 2 из 5); запасные: `total=74`, `last_scan_ok_or_slow=34`; ротация: `assembly_state=idle`, `assembly_outcome=null`, `decision=null`, `dead_member_ages_known=3`, `newest_dead_s=245352.3`, `oldest_dead_s=245352.3`, `last_rotation_age_s=null`, `eligible_paths=24`, `eligible_spares=28`, `other_eligible_paths=24`, `watchdog_phase=complete` |
| `daemon_snapshot` | `current` — снимок создан после начала текущего процесса демона; идентичность демона до и после чтения совпала |

Шлюз `DEGRADED`, `ready=false`, отвечают 2 из 5 участников, возраст незавершённых отказов
— 3 известных, 245 352,3 с (~68,2 ч); это единственный блокировщик. `HOST_READINESS`
выполнен только чтением (`RC=0`), входы не менялись; системная и файловая репетиции
оцениваются отдельно и обе успешны. Для окна рабочего обновления требуется свежий
`HEALTHY`; установка в этой карточке не выполнялась.

## Изоляция, сохранность и рабочий шлюз

Измерительный гость запущен с `-nic none` (только `lo`), входы (`candidate.tar`,
`baseline.tar`, `sources.sha256`, Linux-архив, `Xray-linux-64.zip`,
`sing-box-1.14.7-linux-amd64.tar.gz`) — на отдельном ext4-диске с `readonly=on`,
смонтированы `ro` (`INPUTS_OPTIONS=ro,noatime`); SHA-256 входов сверены в госте до и
после обеих репетиций. Принятый qcow2 не изменялся и сверен повторно после выключения;
`qemu-img check` — 0 ошибок. Временные диски, seed, оверлей, распакованные исходники и
pin-каталог удалены; точный Linux-архив и его `.sha256` сохранены локально для рабочего
окна. Логи, JUnit, `CLEANUP-*.json`, `READINESS.json` и журналы репетиций сохранены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов
(`89bf2a67…` для `config.toml`, `b42cd972…` для `panel.json`) и состояние служб `xgw`,
`xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID` 2154 / 1791 / 2940040,
`NRestarts=0`) совпали до и после всех чтений. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Системная приёмка архива `ae5c6b30…` (2 210 773 байта) пройдена: установка, пять
отказов неполного архива, обновление, откат и возврат локальных юнитов после перезагрузки
подтверждены (`SYSTEM` 1/1, 20 HTTP SHA-256 и 60 проверок Qt, все этапы `PASS`), файловая
репетиция независимо подтвердила обновление и откат (`FILES` PASS). Рабочий шлюз здоров
не полностью: `DEGRADED`, 2 из 5 участников, единственный блокировщик —
`XGW_GATEWAY_NOT_HEALTHY`, поэтому `WORKING_UPDATE=BLOCKED` до свежего `HEALTHY` и
отдельного окна. Итог приёмки — **`PASS`**; `APPLY=SKIPPED`.
