# ThinkCentre · P1 · Рабочее обновление ThinkCentre с проверкой состояния и откатом

Архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (`ae5c6b30…`, 2 210 773 байта) закреплён и
проверен по хешам (PIN=PASS), но **рабочее окно не открывалось**: свежая сверка readiness
от 21:18 UTC показывает **`HOST_READY=BLOCKED`**, единственный блокировщик —
**`XGW_GATEWAY_NOT_HEALTHY`**. Шлюз `DEGRADED`, отвечают **2 из 5** участников, три
отказа продолжаются **247 957,7 с (~68,9 ч)**; снимок свежий (`~20 с`), дерево установки —
`BASELINE` 631/631, ярлык и графический сеанс совпадают. Журнал текущего InvocationID
подтверждает причину отсутствия замены: за 24 ч **99** событий `generation_prepare_failed`,
все — **`xray_restart_required`**, при `generation_changed=0`, `rotation_committed=0` и
отсутствии записанного решения ротации (`decision_status=not_reported`); пригодные
запасные есть (26 из 74, 22 пути), но замена не применяется. Требуется отдельная
согласованная операция восстановления здоровья (контролируемый перезапуск Xray/разбор
условия `xray_restart_required`), а не установка архива на деградировавший шлюз.

Поэтому фазы C–E не начинались: **`WINDOW=BLOCKED`**, `BACKUP=NOT_RUN`,
`DB_BACKUP=NOT_RUN`, **`APPLY=SKIPPED`**, `POST_FILES`/`SERVICES`/`VPN`/`LAN/WAN`/
`DATABASE`/`GUI`/`WEB` не проверялись как постустановочные, `ROLLBACK=NOT_REQUIRED`
(обновление не применялось). Рабочий шлюз не менялся: контрольные суммы `config.toml` и
`panel.json`, состав служб и `MainPID`/`NRestarts` совпали до и после чтений; установка,
резервная копия и перезапуски не выполнялись. Итог — **`PASS`** для A/B и корректный
**`APPLY=SKIPPED`** при сохраняющемся блокировщике; `WORKING_UPDATE=BLOCKED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-working-gateway-update-2026-12-19-b5cbbdeb` |
| SHA ТЗ (коммит публикации карточки) | `dd484753ce3036d98750ca8ee832b25af2a66e8f` |
| Предыдущий отчёт очереди, системная приёмка | `6ada71900e5d6c33074da1773fb65b4da0d981d4` — `2026-12-19T2037Z_p1-gui-search-return-focus-system.md`, входит в ТЗ |
| ТЗ системной приёмки | `29d81ddf12f65433924038f50962ab813d2921bc` |
| Кандидат Linux-архива | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Коммит публикации бандла и ТЗ архива | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-search-return-focus-release-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` — сверен, `bundle verify` OK |
| SHA-256 candidate.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53`; изменены 2 файла: `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` (список — `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a`) |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 210 773 байта, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` — точная сохранённая сборка из отчёта 19:54 UTC; сверена в A и B |
| Рабочая базовая ревизия / SHA-256 baseline.tar | `1914cda32d140b71616a1557dafd83abffc46d3e` / `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| Принятый помощник готовности | `b3f7f908a9753828bc440336496f5bba5505994b` |
| Принятый системный тест | `28afcdc3c8d21d4d6f7b172627e3c2f85bd4a896` |
| SHA-256 `sidebar.py` нового выпуска | `6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10` |
| Отпечаток GUI нового выпуска | `567839ff1b755248` |
| Состав приложения | 631 файл рабочей базы, 636 после установки |
| Юниты | 10 зарегистрированных; к замене по свежей сверке: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, systemd 255; текущий снимок шлюза: Xray `26.11.9` (`ok`), sing-box `1.14.9` (`alive`, `expected`) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | RC=0, `PIN=PASS`, ≈10 с; карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `report`, `system_task`, `source_task`, помощник готовности достижимы; `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей совпал; `git diff --exit-code` помощников готовности/установки — без отличий; SHA-256 `candidate.tar`, `baseline.tar`, `release.tar.gz` и `sources.sha256` сверены; архив распакован в приватном pin-каталоге, baseline и candidate — рядом; полный набор входов и архив сохранены для окна |
| `HOST_READINESS` | **BLOCKED (чтение RC=0, `ready_rc=1`)** | свежий `READINESS.json` получен помощником `b3f7f908` (`ARCHIVE=PASS SHA256=ae5c6b30…`, `daemon_snapshot=current`); `HOST_READY=BLOCKED`, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; `installed=BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`); `registered_units` (`expected=10`, `matched=6`, `missing=[]`, изменены `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`); `systemd` (`checked=5`, `confirmed=5`, без unconfirmed/drop-in/reload-pending); `unit_directives` — 4/4 `observed`, без `null`-сравнений и `added_locally`; `desktop_entrypoints` — `launcher=MATCH`, `desktop_file=MATCH`; `session_desktop_entrypoint` — `state=MATCH`, `source=system`; `release_bundle` — `source=VALID`, `target=ABSENT`, `version=1.0.9`; снимок `fresh`, `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`, `members` — `alive=2`, `dead=3`, `unmeasured=0`, `spares` — `total=74`, `last_scan_ok_or_slow=33`; `replacement_unavailable_reported=false` |
| `ROTATION_DIAG` | **собрано (RC=1 из-за `ready=false`)** | `ROTATION.json` получен по текущему InvocationID `xgw.service` (Journal `-o json`, окно 24 ч, 10 867 записей, все с временными метками, `invalid_json=0`, 2 записи вне окна, `record_span_s=86356.6`); события: `build_started=114`, `build_discarded=34`, `generation_prepare_failed=99`, `build_finished=0`, `generation_changed=0`, `rotation_committed=0`, `rotation_build_error=0`, `watchdog_error=0`; причины подготовки: **`xray_restart_required=99`**, остальные 0; `rotation_apply` — все счётчики 0; `xray_restart_required_sections` — все секции 0, `unclassified_records=99`; последнее событие — `generation_prepare_failed` (возраст ≈661,7 с на момент снимка); `ROTATION_RC=1` — штатный код помощника при `ready=false`, данные собраны полностью. Проекция текущей конфигурации через принятый помощник — `XRAY_PROJECTION_UNAVAILABLE`; в журнале есть сообщения «подготовка поколения sing-box не выполнена: смена поколения потребовала бы перезапуска Xray» |
| `WINDOW` | **BLOCKED (не открывалось)** | C–E не начинались: `HOST_READY=BLOCKED`, `APPROVED_WINDOW=working-b5cbbdeb` не согласовано/не задано; согласование окна с местной консолью не запрашивалось, пока шлюз не HEALTHY; повторный B перед установкой не выполнялся, так как базовый блокер не снят |
| `BACKUP` | **NOT_RUN** | приватный root-owned каталог резервной копии не создавался; архивная копия базы, unit-файлов, сети и SQLite Online Backup не выполнялись; условие C (свежий `HOST_READY=PASS`) не достигнуто |
| `DB_BACKUP` | **NOT_RUN** | SQLite Online Backup и `db-metadata.json` не создавались; БД только читалась косвенно через readiness-помощник (снимок) |
| `APPLY` | **`SKIPPED`** | установка архива не выполнялась; `install.sh`, `--force`, uninstall/disable не запускались; `APPROVED_WINDOW` не открывалось; рабочий шлюз не менялся |
| `POST_FILES` | **NOT_RUN** | постустановочная сверка 636 файлов/10 юнитов не выполнялась, так как установки не было; текущее состояние — `BASELINE` 631/631 |
| `SERVICES` | **NOT_RUN (постустановочно)** | перезапуски/проверка эффективных фрагментов после установки не выполнялись; до чтения службы `xgw`, `xgw-xray`, `xgw-singbox` были `active` с прежними `MainPID` и `NRestarts=0` |
| `VPN` | **NOT_RUN (постустановочно)** | проверка VPN/прокси после установки не выполнялась; в текущем снимке Xray `ok=true`, sing-box `alive=true`, `capture.mode=on`, `lifecycle=connected`, `pending_restart=false` |
| `LAN/WAN` | **NOT_RUN (постустановочно)** | сетевые проверки после установки не выполнялись; текущий снимок: `capture.lan=true`, `loaded=true`, `blocked=false`, `mismatch=""`, `fail_mode=closed`; состояние LAN/WAN отдельно не перепроверялось |
| `DATABASE` | **NOT_RUN (постустановочно)** | миграции/запись БД не выполнялись; `PRAGMA quick_check` после установки не проверялся, так как установки не было |
| `GUI` | **NOT_RUN (постустановочно)** | запуск штатного GUI, проверка семи разделов, тем, Ctrl+F/↓/↑/Esc и отпечатка `567839ff1b755248` после установки не выполнялись; в readiness подтверждены только ярлык и сеансовый entrypoint |
| `WEB` | **NOT_RUN (постустановочно)** | проверка панели `/`, `/zapret2`, `/api/state`, 401/`/login` и отдаваемых `app.js`/`index.html` после установки не выполнялась |
| `ROLLBACK` | **NOT_REQUIRED** | обновление не применялось (`APPLY=SKIPPED`), возврат базы и локальных unit-файлов не требовался; штатный `baseline`-установщик и восстановление unit-файлов не запускались, резервная копия не создавалась |
| `WORKING_UPDATE` | **`BLOCKED`** | единственный блокировщик — **`XGW_GATEWAY_NOT_HEALTHY`** (DEGRADED, 2 из 5 живы); прочие блокировщики readiness отсутствуют; после восстановления здоровья требуется согласованное окно, повтор B и приватная копия C |

Первая неоткрытая фаза — `WINDOW` (C): условие входа `HOST_READY=PASS` не выполнено,
причина — `XGW_GATEWAY_NOT_HEALTHY`; A и B выполнены независимо от состояния.

## Свежий снимок и причина длительного `DEGRADED`

Снимок статуса свежий (`snapshot_age_s≈20,1`, `state=DEGRADED`, `daemon=true`,
`pending_restart=false`). Члены: `alive=2`, `dead=3`, `unmeasured=0`; все три отказа
известны по возрасту: `newest_dead_s = oldest_dead_s = 247957,7` (~68,9 ч);
`replacement_unavailable_reported=false`, `stranded` пуст. Запасные: всего 74,
`last_scan_ok_or_slow=33`; пригодных путей `eligible_paths=22`, пригодных запасных
`eligible_spares=26`, прочих путей 22. Ротация: `assembly_state=idle`,
`assembly_outcome=null`, `watchdog_phase=complete`, `decision=null`,
`decision_status=not_reported`, `last_rotation_age_s=null`. В текущем снимке:
`selection.last=null`, `rotation_decision=null`, действие — «часть серверов недоступна —
замена на запасные»; `sing-box` активен (`1.14.9`, поколение `legacy`, `pending=null`,
`switches_24h=0`), Xray `ok=true` (`26.11.9`), `zapret2` выключен, захват `on`/`connected`.

Журнал текущего InvocationID `xgw.service` за 24 ч объясняет, почему замена не
применяется: **99** попыток подготовки поколения завершились
`generation_prepare_failed` с единственной причиной **`xray_restart_required`**
(остальные причины — 0); при этом `generation_changed=0`, `rotation_committed=0`,
`build_finished=0`, все счётчики `rotation_apply` равны 0. Сообщения демона:
«подготовка поколения sing-box не выполнена: смена поколения потребовала бы перезапуска
Xray». Решение ротации не записано (`decision=null`, `decision_status=not_reported`),
`assembly_state=idle`; пригодные запасные и пути есть, но условие подготовки поколения не
выполняется без перезапуска Xray. Разбивка по секциям Xray в журнале отсутствует
(`xray_restart_required_sections` — все 0, `unclassified_records=99`), а проекция текущей
конфигурации через принятый помощник недоступна (`XRAY_PROJECTION_UNAVAILABLE`), поэтому
конкретная секция/дефект конфигурации по этим данным не идентифицируется — это
недостаточность данных журнала, а не подтверждённый дефект файлов архива.

**Необходимое следующее действие:** отдельная согласованная операция восстановления
здоровья шлюза — разобрать условие `xray_restart_required` (какие изменения требуют
перезапуска Xray) и в согласованном окне с местной консолью выполнить контролируемый
перезапуск Xray/привести конфигурацию к состоянию, допускающему подготовку поколения
sing-box; затем повторить `HOST_READINESS` до свежего `HEALTHY` и только после этого
открывать окно установки архива. Установка архива на деградировавший шлюз не выполнялась.

## Допуск, недостающие условия и сохранность

Для перехода к C–E необходимы одновременно: свежий `HEALTHY` и пустой `blocked_by`,
отсутствие блокировщиков readiness, согласованное владельцем окно с доступом к местной
консоли (`APPROVED_WINDOW=working-b5cbbdeb`), повторная проверка B непосредственно перед
установкой и приватная резервная копия C с проверкой диска/SQLite. Фактически не хватает
главного условия — **свежего `HEALTHY`**: шлюз `DEGRADED`, `XGW_GATEWAY_NOT_HEALTHY`;
остальные проверки readiness (дерево 631/631, юниты, ярлык, сеанс, SQLite/сеть после
установки) либо не применимы без окна, либо не проверялись как постустановочные.
`APPROVED_WINDOW` не задавалось; резервная копия не создавалась; установка и откат не
запускались.

Архив и входы: `candidate.tar`, `baseline.tar`, `release.tar.gz` и `sources.sha256`
сверены на хосте и в госте-независимой проверке readiness; точный архив и его `.sha256`
сохранены локально для рабочего окна. Полные приватные данные (снимок статуса, журнал
InvocationID, readiness/rotation JSON, конфигурации, адреса, токены, PID) остались
локально; в отчёт включены только агрегаты и классификации. Временный pin-каталог и
рабочие копии после сохранения доказательств удалены.

Рабочий шлюз не менялся: контрольные суммы `config.toml` (`89bf2a67…`) и `panel.json`
(`b42cd972…`), состав служб и состояние `xgw`, `xgw-xray`, `xgw-singbox` (`active`,
прежние `MainPID` 2154 / 1791 / 2940040, `NRestarts=0`) совпали до и после всех чтений;
установка, резервное копирование, перезапуски и откат не выполнялись. Для рабочего
шлюза — **`APPLY=SKIPPED`**.

## Вывод

Комплект архива `ae5c6b30…` (2 210 773 байта) закреплён и проверен (PIN=PASS), однако
рабочее обновление **не начиналось**: свежий readiness — `HOST_READY=BLOCKED` по
единственному блокировщику `XGW_GATEWAY_NOT_HEALTHY`; шлюз `DEGRADED`, 2 из 5 участников
живы, три отказа длятся ~68,9 ч. Журнал текущего InvocationID показывает 99 отказов
подготовки поколения по причине `xray_restart_required` при нулевых `rotation_committed`
и `generation_changed`; замена на пригодные запасные не применяется без перезапуска
Xray. Фазы C–E не открывались, резервная копия не создавалась, установка и откат не
выполнялись; `WINDOW=BLOCKED`, `BACKUP=NOT_RUN`, `DB_BACKUP=NOT_RUN`,
`APPLY=SKIPPED`, `ROLLBACK=NOT_REQUIRED`, `WORKING_UPDATE=BLOCKED`. Итог A/B —
**PASS**; для возобновления нужна отдельная согласованная операция восстановления
здоровья шлюза до свежего `HEALTHY`, затем согласованное окно с повторным B и копией C.
