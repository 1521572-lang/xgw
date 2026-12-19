# ThinkCentre · P1 · Восстановление здоровья шлюза через согласование Xray

Выполнены разделы A–C: закреплены исходники и архив, свежая проекция подтвердила
устранение причин перезапуска Xray при автоматической ротации, приватная пара
экспортирована и проверена нативной командой Xray `26.11.9` в одноразовой Noble VM без
сети. Итог по выполненным фазам — **`PASS`**: **`PIN=PASS`**, **`PROJECTION=PASS`**,
**`HOST_HTTPS=PASS`** (`confirmed`), **`HOST_STABILITY=MATCH`**, **`EXPORT=PASS`**,
**`XRAY_ASSETS=PASS`**, **`VALIDATION=PASS`** (`state=verified`, обе конфигурации
`accepted`), **`FILE_ROLLBACK=PASS`**, **`SHUTDOWN=PASS`**. Раздел D (рабочее окно
восстановления Xray) **не начинался**: для него требуется отдельное явное согласие
владельца на остановку `xgw.service` и перезапуск Xray в согласованное окно с доступной
местной консолью; такого согласия в этом запуске не было. Поэтому
**`WINDOW=WAITING_OWNER`**, **`XRAY_APPLY=SKIPPED`**, **`WINDOW_VERIFY=SKIPPED`**,
**`ROLLBACK=NOT_REQUIRED`**, **`WATCHDOG=NOT_RUN`**. Рабочий Linux-архив в этом окне не
устанавливался: **`APPLY=SKIPPED`**, **`WORKING_UPDATE=BLOCKED`** до свежего `HEALTHY` и
отдельного допуска. Рабочий шлюз только читался; конфигурации, службы и процессы не
изменялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-health-recovery-2026-12-19-b5cbbdeb` |
| SHA ТЗ (коммит публикации карточки) | `44a21569cf6d150867862b4f5737920ed4531792` |
| Предыдущий отчёт очереди (21:21 UTC) | `5bc5a4ff399eff53843d3d6fb2282b23b5b2e0a9` — `2026-12-19T2121Z_p1-working-gateway-b5cbbdeb-update.md`, входит в ТЗ |
| Кандидат | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` — совпал (`candidate^`) |
| ТЗ рабочего обновления | `dd484753ce3036d98750ca8ee832b25af2a66e8f` |
| ТЗ бандла / системной приёмки | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` / `29d81ddf12f65433924038f50962ab813d2921bc` |
| Принятый помощник | `46ef3bb6042e377847852da49a43e7cd11915f88` |
| База рабочего дерева | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Ветка бандла | `refs/heads/codex/gui-search-return-focus-release-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`) |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 210 773 байта, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` — точная сохранённая сборка, сверена в A |
| Xray `26.11.9` amd64 | SHA-256 бинарника `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| Ресурсы Xray | `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения VM |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; `boot_id` гостя `0c5ee30b-f510-4d38-810c-7d61d6c7fb39` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, отчёт, ТЗ рабочего обновления, ТЗ бандла и системной приёмки достижимы; `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей и `sources.sha256` (`candidate.tar`, `baseline.tar`, `release.tar.gz`) сверены; `git diff --exit-code` принятого помощника к кандидату по проверяемым файлам — без отличий; `candidate.tar` распакован в приватном root-owned каталоге и повторно сверен |
| `HOST_READINESS` | **BLOCKED (чтение RC=0, `ready_rc=1`)** | свежий `READINESS.json`: `ARCHIVE=PASS`, `HOST_READY=BLOCKED`, единственный блокировщик — **`XGW_GATEWAY_NOT_HEALTHY`**; дерево установки `BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`, `missing=0`, `extra=0`, `drift=0`); юниты: 10 зарегистрированы, 6 совпали, 4 ожидаемо отличаются; `systemd` 5/5 подтверждены, drop-in и reload-pending отсутствуют; ярлык и сеансовый entrypoint — `MATCH`; `release_bundle` — `source=VALID`, `target=ABSENT`, версия `1.0.9`; снимок свежий (`snapshot_age_s=4,9`), `DEGRADED`, `members` — 2 живых / 3 мёртвых / 0 неизмеренных, `spares` — 74 всего / 33 пригодных; `replacement_unavailable_reported=false` |
| `ROTATION_DIAG` | **собрано (RC=1 из-за `ready=false`)** | `ROTATION.json` по текущему InvocationID `xgw.service`, окно 24 ч: 10 834 записи, все с временными метками, `invalid_json=0`, `outside_records=0`, `record_span_s=86379,8`; события: `build_started=113`, `build_discarded=34`, `generation_prepare_failed=98`, `build_finished=0`, `generation_changed=0`, `rotation_committed=0`, `rotation_build_error=0`, `watchdog_error=0`; причины подготовки: **`xray_restart_required=98`**, остальные 0; все счётчики `rotation_apply` — 0; секции Xray не распознаны (`unclassified_records=98`); последнее событие — `generation_prepare_failed` (возраст ~1812 с); `dead_member_age ≈ 249 108,1 с` (~69,2 ч); `assembly_state=idle`, `assembly_outcome=null`, `watchdog_phase=complete`, `decision=null`, `decision_status=not_reported`; пригодных путей 23, запасных 27 |
| `PROJECTION` | **PASS** | `--automatic-rotation-preflight` на свежих входах: `reconcile.state=staged`, `remaining_restart_reasons=[]`, `capture_change_required=false`; `capture` — `sniffing_staged`, изменены только `tproxy-in` и `tun-in` по `sniffing` (`routeOnly`, `domainsExcluded`), `added=[]`, `removed=[]`, `unmanaged_or_duplicate=false`; `automatic_rotation.reason=null`, `reconciled_restart_reasons=[]`, `candidate_ports_disjoint=true`, `api_outbound_replacements=2`, `bridge_ports=2`; строгий план — `reason=no_active_bridge`; `INPUTS_CHANGED` не возникал, повтор не потребовался |
| `HOST_HTTPS` | **PASS (код 0)** | проба `--probe-window` на рабочем ThinkCentre при работающих службах: `https=confirmed` |
| `HOST_STABILITY` | **PASS (`MATCH`)** | снимки конфигураций и служб до/после проекции и до/после экспорта совпали (`before=after`, `export-before=export-after`); отдельный финальный снимок также совпал; `InvocationID`, `MainPID` и `NRestarts` `xgw`, `xgw-xray`, `xgw-singbox` не менялись |
| `EXPORT` | **PASS** | `--export-rehearsal` → `state=staged`; `--verify-rehearsal` с отдельной суммой → `state=verified`, `reconcile.state=staged`; каталог пары `0700`, файлы `0600`; рабочий Xray-конфиг побайтно совпал с `baseline.json`; манифест пары сверен с отдельной записью до и после экспорта; `INPUTS_CHANGED`/`BASELINE_CHANGED`/`CANDIDATE_CHANGED` не возникали |
| `XRAY_ASSETS` | **PASS** | фактический исполняемый файл активной службы Xray и его ресурсы соответствуют закреплённым SHA-256; версия `Xray 26.11.9` (go1.27.3, amd64); те же хеши сверены в гостя до и после проверки |
| `VALIDATION` | **PASS** | одноразовая Noble VM без сети (`-nic none`, только `lo`), входы и пара — на отдельных read-only дисках; в госте пара скопирована в приватный каталог `0700`/файлы `0600`; манифест сверен с отдельной записью; `--validate-rehearsal` → `state=verified`, `configs.baseline=accepted`, `configs.candidate=accepted`; отдельная JSON-проверка — `PASS`; модульные контракты принятого помощника (78/78 и 6/6) не перезапускались, так как код помощника совпал с принятым |
| `FILE_ROLLBACK` | **PASS** | в гостевом приватном каталоге выполнены `baseline.json → config.json` (`mv -T`), `cmp` с `candidate.json`, затем `baseline.json → config.json` и `cmp` с `baseline.json`; манифест и отдельная сумма повторно сверены; `FILE_ROLLBACK=PASS`; временный каталог возврата и приватные копии удалены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок (0,38 % allocated, 16,16 % fragmented); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~118 с; принятый qcow2 не изменился |
| `WINDOW` | **`WAITING_OWNER`** | раздел D не начинался: нет отдельного явного согласия владельца на остановку `xgw.service` и перезапуск Xray с указанным временем окна и доступной местной консолью; `XGW_XRAY_WINDOW_APPROVED` не задавалось |
| `XRAY_APPLY` | **`SKIPPED`** | `xgw.service` не останавливалась, Xray не перезапускался, рабочая конфигурация и юниты не изменялись; сохранённая проверенная пара и отдельная запись сохранены в приватном root-owned каталоге на хосте |
| `WINDOW_VERIFY` | **`SKIPPED`** | постпроверка окна не выполнялась, так как окно не открывалось |
| `ROLLBACK` | **`NOT_REQUIRED`** | применения не было; штатный и ручной возврат Xray не запускались |
| `WATCHDOG` | **`NOT_RUN`** | наблюдение до 30 минут/двух циклов не начиналось, так как применение не подтверждалось; шлюз продолжал естественную работу без вмешательства |
| `WORKING_UPDATE` | **`BLOCKED`** | единственный блокировщик — `XGW_GATEWAY_NOT_HEALTHY`; до восстановления здоровья и отдельного допуска установка принятого Linux-архива не начиналась |
| `APPLY` | **`SKIPPED`** | рабочий Linux-архив не устанавливался; установка, резервное копирование базы и перезапуски не выполнялись |

Первая незавершённая фаза — **`D`** (рабочее окно восстановления Xray); причина —
отсутствие отдельного явного согласия владельца на остановку демона и перезапуск Xray в
согласованное окно с доступной местной консолью. Раздел E не начинался, поскольку
применение в D не выполнялось.

## Свежая проекция и приватная пара

Проекция на текущих файлах (через `sudo -n`-чтение закрытой конфигурации, как принято
ранее) показала, что до моделируемого согласования автоматический план содержит три
группы причин перезапуска (`секция metrics`, `основные inbounds`, `основные outbounds`),
а после согласования `reconciled_restart_reasons=[]` и `remaining_restart_reasons=[]` —
требующих перезапуска секций не остаётся. Моделируемое согласование переводит `metrics`
с TCP на Unix и staged-мигрирует только `sniffing` существующих capture-входов
(`tproxy-in`, `tun-in`) без изменения портов и состава входов:
`capture_change_required=false`, добавленных/удалённых/неуправляемых/дублированных
входов нет. Автоматический план допускает две замены outbound через API
(`api_outbound_replacements=2`) при непересекающихся портах кандидата
(`candidate_ports_disjoint=true`, 2 порта кандидата против 119 настроенных); строгий
план без автоматического исключения имеет причину `no_active_bridge`. В допуске
моста: `eligible_dual=2`, `prepared=2`, `total=5`, `unresolved=3` (все —
`missing_inventory_match=3`); это известная категория, не создающая противоречия
автоматическому плану (`reason=null`). HTTPS через применённый HTTP-вход подтверждён.

Свежий экспорт из проверенного `candidate.tar` создал приватную пару (каталог `0700`,
файлы `0600`) и отдельную запись суммы манифеста; `baseline.json` побайтно совпал с
рабочим Xray-конфигом, повторная проверка дала `state=verified`. Содержимое пары, её
сумма и сырые конфигурации в отчёт и Git не публикуются; пара и отдельная запись
сохранены локально в приватном root-owned каталоге на хосте.

## Нативная проверка в изолированной VM

Принятый qcow2 сверен до создания оверлея и после выключения. VM запущена без сети
(`-nic none`, в госте только `lo`); точный `candidate.tar`, отдельная запись пина и
Xray-ядро с ресурсами переданы на read-only дисках, пара — на отдельном read-only диске
и в гостя скопирована в приватный каталог `0700` с файлами `0600`. В госте сверены
хеши исходников, Xray-ядра и ресурсов, манифест пары и отдельная запись; затем
выполнена нативная проверка обеих конфигураций: `state=verified`,
`configs.baseline=accepted`, `configs.candidate=accepted`. Файловый возврат
`baseline → candidate → baseline` через `mv -T` и `cmp` прошёл (`FILE_ROLLBACK=PASS`);
после проверки приватные копии, временные каталоги возврата и исходники в госте удалены,
остаточных процессов и каталогов нет. Гость выключен штатно; `qemu-img check` — 0
ошибок; исходный qcow2 не изменился.

## Сохранность рабочего шлюза

На ThinkCentre выполнялись только чтения и запись во временные приватные каталоги.
`xgw.service` не останавливалась, Xray не перезапускался, конфигурации и юниты не
изменялись; установка архива, ротация и принудительное применение не запускались. Все
три службы (`xgw`, `xgw-xray`, `xgw-singbox`) оставались `active` с прежними `MainPID`
(2154 / 1791 / 2940040), `NRestarts=0` и теми же `InvocationID`; контрольные суммы
конфигурационных файлов шлюза совпали до и после. Состояние на момент свежего снимка B (21:37 UTC):
`DEGRADED`, 2 живых / 3 мёртвых / 0 неизмеренных, `pending_restart=false`, Xray
`ok=true` (`26.11.9`), sing-box `1.14.9` (`alive`, поколение `legacy`, `pending=null`),
захват `on`/`connected` (`lan=true`, `loaded=true`, `blocked=false`, `fail_mode=closed`),
сборка `idle`, watchdog `complete`, `zapret2` выключен. Это подтверждает, что для
восстановления блокирует только `XGW_GATEWAY_NOT_HEALTHY`, а работающий Xray и захват
находятся в ожидаемом состоянии; однако без отдельного согласованного окна D
применение не выполнялось.

Временные носители VM, seed, оверлей, pin-каталог и распакованные исходники удалены;
сохранены локальные журналы и доказательства. Приватная пара и отдельная запись пина
оставлены на хосте для возможного согласованного продолжения D; в публикацию не
передаются. Рабочий Linux-архив и точная сборка сохранены локально без изменений.

## Вывод

Разделы A–C выполнены: свежая проекция подтверждает `reconcile.state=staged`,
отсутствие оставшихся причин перезапуска (`remaining_restart_reasons=[]`,
`reconciled_restart_reasons=[]`), `automatic_rotation.reason=null`,
`candidate_ports_disjoint=true`, `api_outbound_replacements=2`,
`capture_change_required=false` и `HTTPS=confirmed`; приватная пара экспортирована,
повторно проверена и успешно провалидирована нативным Xray `26.11.9` в изолированной VM
без сети (`VALIDATION=PASS`, `FILE_ROLLBACK=PASS`). Рабочий шлюз не изменялся.
Раздел D не начинался: **`WINDOW=WAITING_OWNER`**, **`XRAY_APPLY=SKIPPED`**,
**`WINDOW_VERIFY=SKIPPED`**, **`ROLLBACK=NOT_REQUIRED`**, **`WATCHDOG=NOT_RUN`**; для
продолжения нужно отдельное явное согласие владельца на остановку `xgw.service` и
перезапуск Xray с указанным временем окна и доступной местной консолью. Рабочий
Linux-архив не устанавливался: **`APPLY=SKIPPED`**, **`WORKING_UPDATE=BLOCKED`**.
