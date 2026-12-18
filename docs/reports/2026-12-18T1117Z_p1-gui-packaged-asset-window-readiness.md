# ThinkCentre · P1 · Готовность рабочего шлюза к выпуску Qt

Сверка готовности рабочего ThinkCentre к установке Linux-архива `e865aabb…` (2 209 904
байт, ревизия `c11f1c86`) только чтением, без запуска установленного `xgw`/ярлыка и без
изменения шлюза. Новый режим `--desktop-entrypoints` подтвердил:
**`launcher=MATCH`** (байты команды, созданной установщиком для системного префикса,
совпали; доступ на исполнение есть) и **`desktop_file=MATCH`** (команды окна, браузера и
повторного входа совпали; одинаковый адрес панели на loopback для окна и браузера).
`daemon_snapshot="current"`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]` — других
блокеров, включая `XGW_LAUNCHER_NOT_CONFIRMED` и `XGW_DESKTOP_ENTRY_NOT_CONFIRMED`, нет.
Дерево — `BASELINE` без расхождений (`expected=631`, `changed=88`, `missing=0`,
`extra=0`, `drift=0`); `registered_units` — `expected=10`, `matched=6`, `missing=[]`, те
же четыре отличающихся фрагмента; `release_bundle` — `VALID`/`ABSENT`/`1.0.9`; systemd —
**5 из 5**; `unit_directives` — все 4 фрагмента `observed`, неразобранных нет. Снимок
свежий (4,8 с), `DEGRADED`: 2 живых, 3 мёртвых, единственная причина —
`XGW_GATEWAY_NOT_HEALTHY`. В одноразовой VM без сети: `TARGET` **35/35** (5,03 с) и
`REGRESSION` **92/92** (40,53 с). `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`,
`READINESS`, `DESKTOP_ENTRYPOINTS`, `SYSTEMD`, `UNIT_DIRECTIVES`, `SHUTDOWN` — **PASS**;
рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`** (техническая готовность;
рабочая установка ждёт свежего `HEALTHY` и отдельного согласованного окна).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-asset-window-readiness-2026-12-18-67a7c571` |
| SHA ТЗ (коммит публикации карточки) | `51674a06a51449ccf8b02523b8638facb25151b2` |
| Предыдущий отчёт очереди (10:52 UTC) | `605b9ede4eca3c26ca35e2962c0cbc3d88e9f81d` — `2026-12-18T1052Z_p1-gui-packaged-asset-system.md`, входит в ТЗ |
| Поставляемая ревизия | `c11f1c863e5a0efb94cdaff657e3b98171c43156` |
| Кандидат с помощником | `67a7c571e16a30d1773921dc828db2fbe4532bd7` |
| Родитель и предок бандла | `bc4bd4445b85e26f86fb259737cb0e559ad0d318` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-packaged-asset-window-readiness-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `b02c6c4eb44a1c5523c2178ed6d2d2a8cf6033080551f223ad4112ae9f450bd1` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `2324c8b9d11e0dc78efd3c551f76dca602ad1a34c8b569b1426296ed1e1a31d5`; изменены 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` (список — `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700`); поставляемые файлы равны `c11f1c86`; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 904 байт, SHA-256 `e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf` — сверен на хосте; использована сохранённая сборка из отчёта 10:20 UTC (исходники — `cc6b014e…`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; ядра стенда Xray `26.11.9`, sing-box `1.14.7` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py`; поставляемый код кандидата побайтно равен `c11f1c86`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива и `sources.sha256` сверены |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,58 % allocated); SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`) |
| `PACKAGES` | **PASS** | отдельная подготовка пакетов не требовалась: базовая VM уже содержит нужные инструменты; `PACKAGES=PASS` (`KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`); ничего не устанавливалось на рабочий шлюз |
| `TARGET` | **PASS** | `tests/test_release_archive_window_readiness.py`: **35 passed in 5.03s**, RC=0 — штатные файлы запуска, отсутствующий/подменённый файл, права исполнения, скрытый ярлык, отличающийся маршрут браузера, неверный адрес, D-Bus-активация; при подменах помощник читает файлы и добавляет причины блокировки без запуска команды или открытия окна; прежние контракты снимка, дерева и systemd |
| `REGRESSION` | **PASS** | `tests/test_install_code_readiness.py` + `tests/test_install_code_runtime.py` + `tests/test_zapret2_bundle.py`: **92 passed in 40.53s**, RC=0; 0 failed/skipped/errors |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника (`ARCHIVE=PASS SHA256=e865aabb…`); `daemon_snapshot="current"`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; дерево `BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`); `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; снимок свежий `DEGRADED`, возраст 4,8 с; входы после чтения не менялись |
| `DESKTOP_ENTRYPOINTS` | **PASS** | `launcher=MATCH`, `desktop_file=MATCH`; других значений нет (`MISSING`/`UNCONFIRMED`/`DIFFERENT`/`NOT_EXECUTABLE` не встречаются), блокеры `XGW_LAUNCHER_NOT_CONFIRMED` и `XGW_DESKTOP_ENTRY_NOT_CONFIRMED` отсутствуют |
| `SYSTEMD` | **PASS** | `checked=5, confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]`; пять ответов: `xgw.service`, `xgw-net.service`, `xgw-core.service`, `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`; все `LoadState=loaded`, `FragmentPath` совпал с установленным фрагментом, drop-in отсутствуют, `NeedDaemonReload` не `yes` |
| `UNIT_DIRECTIVES` | **PASS** | все 4 отличающихся фрагмента `state=observed`; `unclassified=[]`, `null`-сравнений нет; для каждого — `added_locally`, `missing_locally`, `changed_values`, `reordered_only` к базе и к архиву (таблица ниже); `added_locally` пуст во всех сравнениях; `reordered_only=true` не встречается; значения директив не публикуются |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 мин 43 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~4,8 с |
| `APPLY` | **`SKIPPED`** | установка и перезапуск не выполнялись; рабочий шлюз только читался |

Незавершённых фаз нет; первая причина недоступности отсутствует. Рабочая установка ждёт
свежего `HEALTHY` и отдельного согласованного окна владельца.

## `READINESS`: `daemon_snapshot`, блокеры и агрегаты

| Показатель | Значение |
| --- | --- |
| `daemon_snapshot` | **`current`** — снимок создан после начала текущего процесса демона; PID до и после чтения снимка совпал, время запуска взято через D-Bus; снимок свежий (`snapshot_time_state=fresh`, возраст 4,8 с) |
| `blocked_by` | `["XGW_GATEWAY_NOT_HEALTHY"]`; `XGW_LAUNCHER_NOT_CONFIRMED` и `XGW_DESKTOP_ENTRY_NOT_CONFIRMED` отсутствуют |
| `desktop_entrypoints` | **`launcher=MATCH`**, **`desktop_file=MATCH`** |
| Установленное дерево | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` |
| `registered_units` | `expected=10`, `matched=6`, `missing=[]`; `modified`: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; `matches_baseline=["xgw-core.service"]`, `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`, `baseline_unavailable=[]`, `installed_unreadable=[]` |
| `release_bundle` | `source=VALID`, `target=ABSENT`, `version=1.0.9` |
| Снимок | свежий, `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`; члены: живых 2, мёртвых 3, неизмеренных 0; запасные: всего 74, последнее сканирование 35; `replacement_unavailable_reported=false`; ротация: `assembly_state=idle`, `decision=null`, `watchdog_phase=complete`, `eligible_paths=27`, `eligible_spares=33`, `newest_dead_s=125224.8`, `oldest_dead_s=125224.8` (~34 ч 47 мин), `last_rotation_age_s=null` |
| `systemd` | `checked=5, confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |

`desktop_entrypoints.launcher=MATCH` подтверждает, что байты команды, созданной
установщиком для системного префикса, совпали и доступ на исполнение есть.
`desktop_entrypoints.desktop_file=MATCH` подтверждает совпадение команд окна, браузера и
повторного входа и одинаковый адрес панели на loopback для окна и браузера. Других
значений (`MISSING`, `UNCONFIRMED`, `DIFFERENT`, `NOT_EXECUTABLE`) нет; соответствующие
блокеры не выставлены.

Пять эффективных юнитов systemd: `xgw.service`, `xgw-net.service`, `xgw-core.service`,
`xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service` — все пять ответов
получены и подтверждены; недоступных ответов, несовпадающих фрагментов, drop-in и
ожидающего перечитывания нет.

Сопоставление с предыдущим чтением (05:36 UTC по юнитам, 05:17 UTC по готовности):
`blocked_by` по-прежнему содержит только `XGW_GATEWAY_NOT_HEALTHY`; установленное дерево
— тот же `BASELINE` с теми же счётчиками; `registered_units` — те же `expected=10`,
`matched=6`, `missing=[]` и те же четыре отличающихся unit-файла с тем же происхождением;
`release_bundle` — тот же `VALID`/`ABSENT`/`1.0.9`; `unit_directives` — та же картина по
всем четырём фрагментам; снимок так же свежий `DEGRADED` с 2 живыми и 3 мёртвыми
участниками и единственной причиной `XGW_GATEWAY_NOT_HEALTHY`; systemd — 5 из 5.
Отличия чтения: добавлена проверка `desktop_entrypoints` (`launcher=MATCH`,
`desktop_file=MATCH`), `daemon_snapshot` остаётся `current`; возраст зафиксированного
отказа вырос до 125 224,8 с (~34 ч 47 мин); запасных просканировано 35, подходящих
путей 27 и запасных 33. Замещение по-прежнему не выполнялось (`decision=null`,
`assembly_state=idle`, `last_rotation_age_s=null`).

## `UNIT_DIRECTIVES`: сравнение по обеим ревизиям

Установленные фрагменты прочитаны из системного каталога unit-фрагментов под обычным
пользователем; ссылки — `packaging/<name>` из базы `1914cda3` и архива `e865aabb…`
(ревизия `c11f1c86`). В таблице только имена директив (в формате `Секция.Директива`), без
значений. `reordered_only` означает перестановку строк при совпадающем составе назначений;
`null` означал бы недоступную версию для сравнения (таких нет).

| Фрагмент | Сравнение | `added_locally` | `missing_locally` | `changed_values` | `reordered_only` |
| --- | --- | --- | --- | --- | --- |
| `xgw.service` | к базе | `[]` | `Service.MemoryDenyWriteExecute`, `Service.SystemCallErrorNumber`, `Service.SystemCallFilter`, `Service.UMask` | `[]` | `false` |
| `xgw.service` | к архиву | `[]` | `Service.MemoryDenyWriteExecute`, `Service.SystemCallErrorNumber`, `Service.SystemCallFilter`, `Service.UMask` | `[]` | `false` |
| `xgw-net.service` | к базе | `[]` | `[]` | `[]` | `false` |
| `xgw-net.service` | к архиву | `[]` | `[]` | `[]` | `false` |
| `xgw-core-recover@.service` | к базе | `[]` | `Service.CapabilityBoundingSet`, `Service.PrivateNetwork`, `Service.UMask` | `[]` | `false` |
| `xgw-core-recover@.service` | к архиву | `[]` | `Service.CapabilityBoundingSet`, `Service.PrivateNetwork`, `Service.UMask` | `Service.ReadWritePaths` | `false` |
| `xgw-core.service` | к базе | `[]` | `[]` | `[]` | `false` |
| `xgw-core.service` | к архиву | `[]` | `[]` | `Service.ReadWritePaths` | `false` |

Неразобранных фрагментов нет (`state=observed` у всех четырёх). Наблюдённая картина:

- **`xgw.service`** локально не содержит четырёх директив, присутствующих и в базе, и в
  архиве: `MemoryDenyWriteExecute`, `SystemCallErrorNumber`, `SystemCallFilter`, `UMask`
  (`Service.*`); других отличий назначений нет ни к базе, ни к архиву.
- **`xgw-net.service`** не имеет директивных отличий ни к базе, ни к архиву.
- **`xgw-core-recover@.service`** локально не содержит `CapabilityBoundingSet`,
  `PrivateNetwork`, `UMask` относительно обеих ревизий; относительно архива дополнительно
  отличается значение `ReadWritePaths`; к базе изменённых значений нет.
- **`xgw-core.service`** относительно базы не имеет директивных отличий; относительно
  архива отличается значение `ReadWritePaths`.

Значения директив, содержимое файлов, адрес и порт панели, PID, `InvocationID` и времена
запуска в отчёт не включены.

## Изоляция, сохранность и рабочий шлюз

Рабочий ThinkCentre только читался: `--systemd --unit-directives --desktop-entrypoints`
чтение помощника, `systemctl show` и D-Bus-запрос времени запуска; установок,
перезапусков, правок unit-файлов, ярлыка или конфигурации не выполнялось. Контрольные
суммы конфигурационных файлов шлюза и состояние служб `xgw`, `xgw-xray`, `xgw-singbox`
(`active`, прежние `MainPID`, `NRestarts=0`) совпали до и после. `daemon_snapshot="current"`
подтверждает, что свежий снимок относится к текущему процессу демона на момент чтения.
Временный каталог чтения и pin-каталог с распакованными исходниками удалены; JSON и
журнал чтения сохранены локально. Гость запущен с `-nic none`, входы — только на чтение;
`TARGET.log/xml` и `REGRESSION.log/xml` сохранены; временные диски, seed, оверлей и
кандидат удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `67a7c571` добавляет в помощник readiness проверку `desktop_entrypoints`
(запуск установленного `xgw` и системный `xgw-panel.desktop` вне дерева комплекта) и
контракты к ней: `TARGET` 35/35, `REGRESSION` 92/92; поставляемый код `c11f1c86` не
изменён. На рабочем ThinkCentre `desktop_entrypoints.launcher=MATCH` и
`desktop_entrypoints.desktop_file=MATCH`; `daemon_snapshot="current"`, systemd — 5 из 5
юнитов, дерево — `BASELINE` без расхождений; `blocked_by` — только
`XGW_GATEWAY_NOT_HEALTHY` (снимок свежий, `DEGRADED`: 2 живых, 3 мёртвых; возраст отказа
~34 ч 47 мин). Сравнение директив четырёх отличающихся фрагментов с обеими ревизиями
выполнено: неразобранных нет, локально добавленных директив нет; у `xgw.service`
отсутствуют четыре директивы из обеих ревизий, у `xgw-core-recover@.service` — три плюс
изменён `ReadWritePaths` относительно архива, у `xgw-core.service` изменён
`ReadWritePaths` относительно архива, `xgw-net.service` директивно совпадает с обеими
ревизиями. Гость выключен штатно, принятый образ и входы не изменились, рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**; рабочая установка ждёт свежего
`HEALTHY` и отдельного согласованного окна.
