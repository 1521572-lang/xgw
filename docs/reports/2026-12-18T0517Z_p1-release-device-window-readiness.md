# ThinkCentre · P1 · Готовность шлюза к установке архива с исправлением фокуса

Сверка принятого Linux-архива `210c3f9b` (SHA-256 `2119d502…`, 2 209 494 байт) с рабочей
базой `1914cda3`, пятью эффективными юнитами systemd и свежим снимком шлюза. Новый
помощник подтверждает, что снимок создан после начала текущего процесса демона:
**`daemon_snapshot="current"`** (PID до/после чтения снимка совпал, точное время запуска
взято через D-Bus; снимок свежий, возраст 2,6 с). В одноразовой VM контракты прошли:
**`TARGET` 16/16** (4,30 с) и **`REGRESSION` 92/92** (35,12 с; все тесты прошли, 0
failed/skipped; в дереве кандидата набор `tests/test_install_code_runtime.py` содержит
больше тестов, чем в ожидании карточки 83/83, — накопленные тесты проекции/ротации;
фактический счётчик 92). На рабочем ThinkCentre только чтения:
`blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`, дерево — `BASELINE` без расхождений
(`expected=631`, `changed=88`, `missing=0`, `extra=0`, `drift=0`), `registered_units` —
`expected=10`, `matched=6`, `missing=[]`, четыре отличающихся unit-файла (как и в
предыдущем чтении), `release_bundle` — `VALID`/`ABSENT`/`1.0.9`, systemd — **5 из 5**
юнитов подтверждены (`unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`,
`reload_pending=[]`). Снимок свежий, `DEGRADED`: 2 живых и 3 мёртвых участника,
единственная причина — `XGW_GATEWAY_NOT_HEALTHY`; других технических блокеров нет, но
установка требует согласованного окна владельца. `PIN`, `IMAGE`, `PACKAGES`, `TARGET`,
`REGRESSION`, `READINESS`, `SYSTEMD`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`** (техническая готовность; установка — по решению
владельца в согласованном окне).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-window-readiness-2026-12-18-a3c571c1` |
| SHA ТЗ (коммит публикации карточки) | `35ff4d96a6e7cb2ec32432c057a01e51193ca1cb` |
| Предыдущий отчёт очереди (04:16 UTC) | `f240418934808e55bf1a80e2d588e3ec655561c3` — `2026-12-18T0416Z_p1-noble-stand-cleanup.md`, входит в ТЗ |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат с помощником | `a3c571c15cc2a7f41a51ca60480787dadf6f0c99` |
| Родитель и предок бандла | `1c38803823fe123e63cf0644ee7350ce69b290b6` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-device-window-readiness-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `4149be2b44297a3db1b4087f93eb88f21735ee2cd00af22ebb378d10fb5806c1` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `5a923ccbb1a735e6d285eb08be5b781e312d455c7996bfc4501d55011e979db3` — изменены 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` (`a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700`); `git diff --exit-code 210c3f9b → a3c571c1` по поставляемым файлам — отличий нет; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 494 байт, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` — сверен на хосте и в госте; использована сохранённая локальная сборка |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` гостя `4c474bd6-261b-4119-a5bf-a6bd59f14960` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py`; поставляемый код кандидата побайтно равен `210c3f9b`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива и `sources.sha256` сверены |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,57 % allocated); SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`) |
| `PACKAGES` | **PASS** | `PACKAGES=PASS`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS` (`6.8.0-155.155`), `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`; pytest 8.4.2 в venv гостя |
| `TARGET` | **PASS** | **16 passed in 4.30s**, RC=0 (`tests/test_release_archive_window_readiness.py`): текущий процесс; снимок предыдущего процесса в ту же секунду; смена запуска при неизменном PID; неполный ответ; тайм-аут; истёкший снимок; прежние сценарии юнитов; живой systemd в этой фазе не опрашивался |
| `REGRESSION` | **PASS** | **92 passed in 35.12s**, RC=0: `tests/test_install_code_readiness.py` (7) + `tests/test_install_code_runtime.py` (58) + `tests/test_zapret2_bundle.py` (27), 0 failed, 0 skipped. В карточке указано ожидание 83/83; фактически в дереве кандидата 92 теста (набор `tests/test_install_code_runtime.py` вырос после предыдущего чтения готовности — добавлены тесты проекции/ротации), все 92 прошли; расхождение ожидаемого счётчика зафиксировано, сбоев нет |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника на рабочем ThinkCentre (`ARCHIVE=PASS SHA256=2119d502…`); `daemon_snapshot="current"`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; установленное дерево `BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`; `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; снимок свежий `DEGRADED`, возраст 2,6 с; входы после чтения не менялись |
| `SYSTEMD` | **PASS** | `checked=5, confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]`; пять ответов: `xgw.service`, `xgw-net.service`, `xgw-core.service`, `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`; все `LoadState=loaded`, `FragmentPath` совпал с установленным фрагментом, drop-in отсутствуют, `NeedDaemonReload` не `yes` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 мин 18 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~3,6 с |
| `APPLY` | **`SKIPPED`** | установка и перезапуск в это ТЗ не входят и не выполнялись; рабочий шлюз только читался |

Незавершённых фаз нет; первая причина недоступности отсутствует. Единственный блокер —
`XGW_GATEWAY_NOT_HEALTHY`; техническая готовность на момент чтения подтверждена, установка
согласуется владельцем в отдельном окне.

## `READINESS`: `daemon_snapshot`, блокеры и агрегаты

| Показатель | Значение |
| --- | --- |
| `daemon_snapshot` | **`current`** — снимок создан после начала текущего процесса демона; PID до и после чтения снимка совпал, время запуска взято через D-Bus; снимок свежий (`snapshot_time_state=fresh`, возраст 2,6 с) |
| `blocked_by` | `["XGW_GATEWAY_NOT_HEALTHY"]` (нет `XGW_SNAPSHOT_PREDATES_DAEMON`, `SYSTEMD_DAEMON_CHANGED_DURING_READ`, `SYSTEMD_DAEMON_STATE_UNCONFIRMED`) |
| Установленное дерево | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` |
| `registered_units` | `expected=10`, `matched=6`, `missing=[]`; `modified`: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; происхождение: `matches_baseline=["xgw-core.service"]`, `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`, `baseline_unavailable=[]`, `installed_unreadable=[]` |
| `release_bundle` | `source=VALID`, `target=ABSENT`, `version=1.0.9` |
| Снимок | свежий, `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`; члены: живых 2, мёртвых 3, неизмеренных 0; запасные: всего 74, последнее сканирование 45; `replacement_unavailable_reported=false`; ротация: `assembly_state=idle`, `decision=null`, `watchdog_phase=complete`, `eligible_paths=29`, `eligible_spares=37`, `newest_dead_s=103597.8`, `oldest_dead_s=103597.8` (~28 ч 46 мин), `last_rotation_age_s=null` |
| `systemd` | `checked=5, confirmed=5`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |

Пять эффективных юнитов systemd: `xgw.service`, `xgw-net.service`, `xgw-core.service`,
`xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service` — все пять ответов
получены и подтверждены; недоступных ответов, несовпадающих фрагментов, drop-in и
ожидающего перечитывания нет.

Сопоставление с предыдущим чтением готовности (23:59 UTC): `blocked_by` по-прежнему
содержит только `XGW_GATEWAY_NOT_HEALTHY`; установленное дерево — тот же `BASELINE` с теми
же счётчиками (`expected=631`, `changed=88`, `matched_baseline=631`,
`matched_candidate=548`, `missing=0`, `extra=0`, `drift=0`); `registered_units` — те же
`expected=10`, `matched=6`, `missing=[]` и те же четыре отличающихся unit-файла с тем же
происхождением; `release_bundle` — тот же `VALID`/`ABSENT`/`1.0.9`; снимок так же свежий
`DEGRADED` с 2 живыми и 3 мёртвыми участниками и единственной причиной
`XGW_GATEWAY_NOT_HEALTHY`; systemd — 5 из 5. Отличия чтения: добавлен `daemon_snapshot`
(текущий процесс подтверждён — `current`), снимок моложе (2,6 с против 18,5 с), возраст
зафиксированного отказа вырос до 103 597,8 с (~28 ч 46 мин), запасных просканировано 45
(было 37), подходящих путей 29 и запасных 37 (было 26 и 35). Замещение по-прежнему не
выполнялось: `decision=null`, `assembly_state=idle`, `last_rotation_age_s=null`,
`rotation_committed` не подтверждался.

## Изоляция, сохранность и рабочий шлюз

Рабочий ThinkCentre только читался: `--systemd`-чтение помощника, `systemctl show` и
D-Bus-запрос времени запуска; установок, перезапусков, правок unit-файлов или
конфигурации не выполнялось. Контрольные суммы конфигурационных файлов шлюза и состояние
служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`)
совпали до и после. `daemon_snapshot="current"` подтверждает, что свежий снимок относится
к текущему процессу демона на момент чтения; PID, `InvocationID`, времена запуска и
приватные данные в отчёт не включены. Временный каталог чтения и pin-каталог с
распакованными исходниками удалены; JSON и журнал чтения сохранены локально. Гость
запущен с `-nic none`, входы — только для чтения; временные диски, seed, оверлей и
кандидат удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `a3c571c1` дополняет помощник readiness проверкой `daemon_snapshot` (PID до/после
снимка и точное время запуска через D-Bus) и контрактами к ней (16/16), не меняя
поставляемый код `210c3f9b`. `TARGET` 16/16; `REGRESSION` 92/92 (все тесты прошли; в
дереве кандидата на 9 тестов больше ожидаемых 83 — накопленные тесты
проекции/ротации). На рабочем ThinkCentre чтение прошло: `daemon_snapshot="current"`,
дерево — `BASELINE` без расхождений, `registered_units` — `expected=10`, `matched=6`,
`missing=[]`, четыре отличающихся unit-файла (как и в предыдущем чтении),
`release_bundle` — `VALID`/`ABSENT`/`1.0.9`, systemd — 5 из 5 юнитов подтверждены, без
drop-in и ожидающего перечитывания. Единственный блокер — `XGW_GATEWAY_NOT_HEALTHY`
(снимок свежий, `DEGRADED`: 2 живых, 3 мёртвых); техническая готовность подтверждена,
установка остаётся за владельцем в согласованном окне. Гость выключен штатно, принятый
образ и входы не изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог —
**`PASS`**.
