# ThinkCentre · P1 · Готовность выпуска Qt и ярлык текущего графического сеанса

Проверена готовность рабочего ThinkCentre только чтением перед отдельным согласованным
окном выпуска. Системный лаунчер и системный ярлык подтверждены (`launcher=MATCH`,
`desktop_file=MATCH`). В текущем графическом сеансе X11/KDE идентификатор
`xgw-panel.desktop` разрешён по приоритету XDG: `session_desktop_entrypoint` —
**`state=MATCH`, `source=system`** (пользовательского переопределения в XDG-каталогах
сеанса нет; разрешён системный ярлык, его команды и адрес панели совпали). Дерево
установки — `BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`,
`changed=88`, `missing=0`, `extra=0`, `drift=0`), зарегистрированные юниты —
`expected=10`, `matched=6`, `missing=[]`, изменены четыре; systemd — `checked=5`,
`confirmed=5`. Все четыре отличающихся юнит-фрагмента получили `state=observed` и
сравнены с обеими ревизиями (базой и архивом); неразобранных фрагментов и `null`-сравнений
нет, `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` не выставлен. Снимок демона `current`, но сам
шлюз `DEGRADED`, `ready=false`, единственный блокировщик — **`XGW_GATEWAY_NOT_HEALTHY`**:
рабочая установка ждёт свежего `HEALTHY` и отдельного согласованного окна владельца.

В одноразовой Noble VM без сети подтверждена неполнота прежней проверки и новый контракт.
На родителе `6e53fe60` в фикстуре созданы корректный системный ярлык и скрытый
пользовательский ярлык с тем же ID; прежний помощник сообщил `MATCH` для системного файла
(`BASELINE=PASS SYSTEM_MATCH_WITH_HIDDEN_OVERRIDE`). На кандидате `b3f7f908`:
**TARGET 53/53** (10,18 с) — 14 вариантов системных лаунчера/ярлыка, 9 сценариев
наблюдений и 11 сценариев разрешения ID в порядке XDG, включая пользовательский
приоритет, другой адрес, скрытый ярлык, неоднозначность двух имён, отсутствие ID и
совпадающую копию, плюс три варианта каталогов XDG; **REGRESSION 92/92** (48,58 с).
Фикстуры подтверждают отсутствие изменений
файлов; при `state != MATCH` помощник добавляет `XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED`.

`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `REGRESSION`, `READINESS`,
`DESKTOP_ENTRYPOINTS`, `SESSION_DESKTOP`, `SYSTEMD`, `UNIT_DIRECTIVES`, `SHUTDOWN` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`** (готовность к
выпуску не подтверждена по единственной причине — шлюз не `HEALTHY`; это не дефект кода и
не блокер приёмки).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-session-desktop-readiness-2026-12-19-b3f7f908` |
| SHA ТЗ (коммит публикации карточки) | `2df6a5b338e5cb340109fefb37aaaba298ae232f` |
| Предыдущий отчёт очереди | `70a94b6a1de3d9c8e8bd5a66788cc27e55c6b5dd` — `2026-12-19T1201Z_p1-gui-search-results-focus-system.md`, входит в ТЗ |
| Поставляемая ревизия | `a8046707e2c342f6b88f372a8ddee0c4e2516e44`; поставляемые файлы равны (`git diff --exit-code` по README, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`); `locations.py` — SHA-256 `82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9`; `sidebar.py` — `af5a7835c24163c99275258fce3758dfc908d4f0d8c79d6189d4d55c70efe6aa`; SHA-256 исходников Linux-архива (`git archive` ревизии) — `6ccbbaee216bc276471d3494fc5ac972f57bf87b180361a0a95d2bbaa251e182` |
| Кандидат с помощником | `b3f7f908a9753828bc440336496f5bba5505994b`; изменены 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` (список — `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700`) |
| Родитель и предок бандла | `6e53fe603043c8529ccf43b8122fbf3fdf0a232a` — совпал (`candidate^`) |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| Ветка бандла | `refs/heads/codex/gui-session-desktop-readiness-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `a792c8d548270af4219ff4f6a318b612904b8feec4b412aa4015d686785d9f3f` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `0180d7d92847db5d06fe7f2098728c587b401fffd1cd83e55aba6a6ae67d385f` — сверен на хосте и в госте |
| SHA-256 parent.tar | `7d226ec6557c3cb1eb61a1733c0e2d052dd8ea12e55ce365b6c348fd764b4985` — сверен на хосте и в госте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 210 722 байт**, SHA-256 `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` — использована сохранённая сборка из отчёта 02:43 UTC; сумма сверена на хосте и подтверждена чтением (`ARCHIVE=PASS`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; графический сеанс X11/KDE; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, Xvfb 21.1.12, dbus 1.14.10; `boot_id` итогового прогона `2680ed29-1e80-418d-8928-1a38c476e017` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `2df6a5b3`; `parent`, `report` (`70a94b6a`), `release`, `baseline`, `shutdown` достижимы; SHA-256 бандла сверен, `bundle verify` OK, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно 2 ожидаемых файла; `git diff --exit-code a8046707 → b3f7f908` по поставляемым файлам — отличий нет; SHA-256 `candidate.tar`, `parent.tar`, `baseline.tar`, `sources.sha256`, Linux-архива, `locations.py` (`82bb557c…`) и `sidebar.py` (`af5a7835…`) совпали; `sources.sha256` сверен на хосте и в госте до и после |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; `qemu-img check` — 0 ошибок (2,60 % allocated, 9,16 % fragmented); принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0; установлены 21 пакет: `xvfb 21.1.12`, `dbus-x11 1.14.10`, `xauth 1.1.2`, `dbus 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `libxkbcommon-x11-0 1.6.0`, `libegl1`/`libgl1 1.7.0`, `libxcb-icccm4 0.4.1`, `libxcb-image0 0.4.0`, `libxcb-keysyms1 0.4.0`, `libxcb-render-util0 0.3.9`, `libxcb-shape0 1.15`, `libxcb-xkb1 1.15`, `libxkbcommon0 1.6.0`, `libxcb-randr0 1.15`, `libxcb-sync1 1.15`, `libxcb-xfixes0 1.15`, `libxcb-glx0 1.15`, `libfontconfig1 2.15.0`; дымовые проверки Qt `offscreen` и `xcb` прошли (`OFFSCREEN_SMOKE=PASS`, `XCB_SMOKE=PASS`), `PACKAGES_SETUP=PASS`; в измерительном госте `noble_vm_baseline.sh`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; подготовка заняла ~4 мин 38 с |
| `BASELINE` | **PASS (неполнота старой сверки)** | родитель `6e53fe60` в фикстуре: корректный системный ярлык и скрытый пользовательский ярлык с тем же ID; прежний помощник сообщает `MATCH` для системного файла — `BASELINE=PASS SYSTEM_MATCH_WITH_HIDDEN_OVERRIDE`, RC=0; скрытое переопределение прежней проверкой не учитывается |
| `TARGET` | **PASS** | кандидат: **53 passed in 10.18s**, RC=0 — полный `tests/test_release_archive_window_readiness.py`; JUnit: 53 теста, 0 ошибок/сбоев/пропусков; покрыты 9 сценариев наблюдений, 14 вариантов системных лаунчера/ярлыка, 11 сценариев разрешения ID (`system`, `identical-override`, `hidden`, `different-url`, `different-command`, `malformed`, `symlink`, `nested`, `ambiguous`, `system-first`, `missing`), 3 варианта XDG-каталогов, 2 варианта systemd-регистрации, 5 вариантов идентичности демона и 9 вариантов сравнения директив; фикстуры проверяют отсутствие изменений файлов и отсутствие приватных значений в JSON |
| `REGRESSION` | **PASS** | кандидат: **92 passed in 48.58s**, RC=0 — `tests/test_install_code_readiness.py`, `tests/test_install_code_runtime.py`, `tests/test_zapret2_bundle.py`; JUnit: 92 теста, 0 ошибок/сбоев/пропусков |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника: `ARCHIVE=PASS SHA256=c85d1aa9…`; `daemon_snapshot="current"`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; дерево `BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`); снимок свежий `DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`; входы после чтения не менялись (`SOURCES_AFTER_RC=0`) |
| `DESKTOP_ENTRYPOINTS` | **PASS** | `launcher=MATCH`, `desktop_file=MATCH`; других значений (`MISSING`/`UNCONFIRMED`/`DIFFERENT`/`NOT_EXECUTABLE`) нет; блокеры `XGW_LAUNCHER_NOT_CONFIRMED` и `XGW_DESKTOP_ENTRY_NOT_CONFIRMED` отсутствуют |
| `SESSION_DESKTOP` | **PASS** | `SESSION_DESKTOP=AVAILABLE`: текущий графический сеанс X11/KDE доступен (`DISPLAY`, `XDG_RUNTIME_DIR`, сессионный D-Bus, `XDG_DATA_DIRS` задан, `XDG_DATA_HOME` не задан); чтение выполнено с `--session-desktop-entrypoint`; `session_desktop_entrypoint={"state":"MATCH","source":"system"}`; блокер `XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED` отсутствует; пользовательского переопределения `xgw-panel.desktop` в XDG-каталогах нет, разрешён системный ярлык |
| `SYSTEMD` | **PASS** | `checked=5`, `confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |
| `UNIT_DIRECTIVES` | **PASS** | все 4 отличающихся фрагмента `state=observed`; `unclassified` нет, `null`-сравнений нет; `added_locally` пуст во всех сравнениях, `reordered_only=false`; сравнение с обеими ревизиями — в таблице ниже; `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` не выставлен |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~2 мин 49 с; от `POWEROFF_REQUEST` до `reboot: Power down` ~9,6 с |
| `APPLY` | **`SKIPPED`** | рабочий шлюз только читался; установка/сборка/перезапуск не выполнялись |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `READINESS`: классификация на рабочем шлюзе

| Поле | Значение |
| --- | --- |
| `blocked_by` | **`["XGW_GATEWAY_NOT_HEALTHY"]`** — единственный блокировщик; `XGW_LAUNCHER_NOT_CONFIRMED`, `XGW_DESKTOP_ENTRY_NOT_CONFIRMED`, `XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED`, `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED`, `BASELINE_FILES_NOT_MATCHED`, `RELEASE_BUNDLE_BLOCKED`, `REGISTERED_UNITS_INCOMPLETE`, `SYSTEMD_UNIT_OVERRIDES_PRESENT`, `SYSTEMD_RELOAD_PENDING` отсутствуют |
| `daemon_snapshot` | **`current`** — снимок создан после начала текущего процесса демона; время начала взято через D-Bus; идентичность демона до и после чтения совпала |
| `snapshot` | `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`, `snapshot_time_state=fresh`, `snapshot_age_s=1.7`, `replacement_unavailable_reported=false`; члены: `alive=2`, `dead=3`, `unmeasured=0`; запасные: `total=74`, `last_scan_ok_or_slow=36`; ротация: `assembly_state=idle`, `assembly_outcome=null`, `decision=null`, `dead_member_ages_known=3`, `eligible_paths=26`, `eligible_spares=30`, `other_eligible_paths=26`, `newest_dead_s=217144.8`, `oldest_dead_s=217144.8`, `last_rotation_age_s=null`, `watchdog_phase=checks` |
| `installed` | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` |
| `release_bundle` | `source=VALID`, `target=ABSENT`, `version=1.0.9` |
| `registered_units` | `expected=10`, `matched=6`, `missing=[]`; `modified`: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; `matches_baseline=["xgw-core.service"]`, `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`, `baseline_unavailable=[]`, `installed_unreadable=[]` |
| `desktop_entrypoints` | **`launcher=MATCH`**, **`desktop_file=MATCH`** |
| `session_desktop_entrypoint` | **`state=MATCH`, `source=system`** |
| `systemd` | `checked=5`, `confirmed=5`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |

`desktop_entrypoints.launcher=MATCH` подтверждает, что байты команды, созданной установщиком
для системного префикса, совпали и доступ на исполнение есть.
`desktop_entrypoints.desktop_file=MATCH` подтверждает совпадение команд окна, браузера и
повторного входа и одинаковый адрес панели на loopback для окна и браузера. Значений
`MISSING`, `UNCONFIRMED`, `DIFFERENT`, `NOT_EXECUTABLE` нет.

`session_desktop_entrypoint.state=MATCH`, `source=system` подтверждает, что идентификатор
`xgw-panel.desktop` в каталогах XDG текущего графического сеанса разрешается в системный
ярлык с теми же командами и адресом панели; скрытых, неоднозначных или отсутствующих
ярлыков и пользовательского переопределения не обнаружено. Адреса, пути и содержимое
команды в отчёт не переносятся.

## `UNIT_DIRECTIVES`: сравнение с обеими ревизиями

Сравнение выполнено для четырёх изменённых зарегистрированных юнитов; значения директив не
публикуются, приведены только имена и характер различий. Во всех строках
`added_locally=[]`, `reordered_only=false`; `state=observed`; неразобранных фрагментов и
`null`-сравнений нет (для каждого юнита присутствуют оба сравнения — с базой и с архивом).

| Юнит | К базе (`1914cda3`) | К архиву (`a8046707`) |
| --- | --- | --- |
| `xgw-core-recover@.service` | `missing_locally`: `Service.CapabilityBoundingSet`, `Service.PrivateNetwork`, `Service.UMask`; `changed_values`: — | `missing_locally`: те же три; `changed_values`: **`Service.ReadWritePaths`** |
| `xgw-core.service` | `missing_locally`: —; `changed_values`: — | `missing_locally`: —; `changed_values`: **`Service.ReadWritePaths`** |
| `xgw-net.service` | `missing_locally`: —; `changed_values`: — | `missing_locally`: —; `changed_values`: — |
| `xgw.service` | `missing_locally`: `Service.MemoryDenyWriteExecute`, `Service.SystemCallErrorNumber`, `Service.SystemCallFilter`, `Service.UMask`; `changed_values`: — | `missing_locally`: те же четыре; `changed_values`: — |

Неразобранные фрагменты: **отсутствуют**. Все четыре фрагмента прочитаны и сопоставлены с
обеими сторонами; условие `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` не возникло. Сравнение с
предыдущей сверкой от 23:08 UTC: юнит-состав и классификация те же (`expected=10`,
`matched=6`, `modified` — те же четыре, `matches_baseline=[xgw-core.service]`,
`differs_from_both` — остальные три, systemd — 5 из 5; `launcher=MATCH`,
`desktop_file=MATCH`; `blocked_by` — только `XGW_GATEWAY_NOT_HEALTHY`). Новое в этой
сверке — `session_desktop_entrypoint` (`MATCH`, `source=system`); свежие данные снимка:
возраст 1,7 с (было 23,7 с), `eligible_paths=26` и `eligible_spares=30` (было 30 и 35),
возраст мёртвых членов 217 144,8 с (было 167 192,7 с), `last_scan_ok_or_slow=36` (было
44), `watchdog_phase=checks` (было `complete`), `total=74` без изменений;
`daemon_snapshot` по-прежнему `current`.

## `BASELINE`, `TARGET`, `REGRESSION`: контракты XDG и скрытого ярлыка

В одноразовой VM без сети (`-nic none`, только `lo`; входы — на отдельном ext4-диске
`readonly=on`, смонтированы `ro`; `sources.sha256` сверен до и после, `FINAL_INPUT_SHA=0`)
выполнены три проверки:

- **`BASELINE`** — на родителе `6e53fe60` в отдельном временном корне созданы корректные
  системные лаунчер и ярлык, а также скрытый пользовательский ярлык
  `xgw-panel.desktop` (`Hidden=true`) с тем же ID. Прежний помощник вернул
  `{"launcher":"MATCH","desktop_file":"MATCH"}` и напечатал
  `BASELINE=PASS SYSTEM_MATCH_WITH_HIDDEN_OVERRIDE`: старая проверка не учитывает
  XDG-переопределение и скрытый ярлык, что и подтверждает неполноту прежней сверки.
- **`TARGET`** — кандидат `b3f7f908`: **53 passed** (10,18 с). Помощник разрешает
  `xgw-panel.desktop` в порядке XDG (пользовательский каталог, затем `XDG_DATA_DIRS`) и
  сравнивает команды и адрес панели с системным ярлыком. Покрыты 11 сценариев разрешения
  ID (включая пользовательский приоритет, отличающийся адрес, скрытый ярлык,
  неоднозначность двух имён, отсутствие ID, совпадающую копию, вложенный путь, симлинк,
  некорректный файл), три варианта XDG-каталогов (по умолчанию, переопределение,
  относительные/пустые значения), 14 вариантов системных лаунчера/ярлыка и 9 вариантов
  сравнения директив; фикстуры подтверждают отсутствие изменений файлов.
- **`REGRESSION`** — **92 passed** (48,58 с): прежние проверки готовности кода, runtime и
  бандла не затронуты.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Подготовительная загрузка с временным
сетевым адаптером установила 21 системный пакет и выключилась; измерительный гость
запущен с `-nic none` (только `lo`), входы (`candidate.tar`, `parent.tar`, `baseline.tar`,
`sources.sha256`) — на отдельном ext4-диске с `readonly=on`, смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены до и после (`FINAL_INPUT_SHA=0`).
В измерительном госте перед проверкой остановлены `unattended-upgrades` и `apt-daily*`.
`PACKAGES.log`, `BASELINE.log`, `TARGET.log/xml`, `REGRESSION.log/xml`, локальный JSON
чтения готовности и наблюдения сохранены локально; принятый образ не менялся, финальный
`qemu-img check` — 0 ошибок. Временные диски, seed, оверлей, распакованные исходники,
pin-каталог и каталог хост-чтения удалены; сохранённые релизные сборки оставлены для
следующих приёмок.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `b3f7f908` закрывает неполноту проверки ярлыка: помощник разрешает
`xgw-panel.desktop` с учётом XDG-приоритета и скрытых пользовательских переопределений,
сравнивает команды окна, браузера и повторного входа и общий адрес панели на loopback.
На родителе подтверждено, что прежняя проверка сообщает `MATCH` даже при скрытом
переопределении; на кандидате `TARGET` 53/53 и `REGRESSION` 92/92. На рабочем ThinkCentre
чтение прошло без изменений: `launcher=MATCH`, `desktop_file=MATCH`,
`session_desktop_entrypoint` — `MATCH`/`system`, дерево `BASELINE` (631 ожидаемый файл,
88 отличий от кандидата, 0 дрейфа/пропусков/лишних), юниты — 10 ожидаемых, 6 совпали,
4 изменены и все четыре `observed` без неразобранных фрагментов; systemd — 5/5
подтверждены; снимок `current`, но `DEGRADED`, `ready=false`, единственный блокировщик —
`XGW_GATEWAY_NOT_HEALTHY`. Рабочая установка ждёт свежего `HEALTHY` и отдельного
согласованного окна выпуска; **`APPLY=SKIPPED`**. Гость выключен штатно, принятый образ и
входы не изменились, временные ресурсы и pin удалены. Итог — **`PASS`**.
