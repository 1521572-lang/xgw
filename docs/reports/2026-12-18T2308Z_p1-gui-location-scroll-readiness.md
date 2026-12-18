# ThinkCentre · P1 · Готовность рабочего шлюза к выпуску Qt и полнота сверки юнитов

Проверена готовность рабочего ThinkCentre только чтением перед отдельным согласованным
окном выпуска. Системный лаунчер и системный ярлык подтверждены (`launcher=MATCH`,
`desktop_file=MATCH`), дерево установки — `BASELINE` (`expected=631`, `matched_baseline=631`,
`matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`), зарегистрированные
юниты — `expected=10`, `matched=6`, `missing=[]`, изменены четыре; systemd — `checked=5`,
`confirmed=5`. Все четыре отличающихся юнит-фрагмента получили `state=observed` и сравнены с
обеими ревизиями (базой и архивом); неразобранных фрагментов и `null`-сравнений нет,
`SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` не выставлен. Снимок демона `current`, но сам шлюз
`DEGRADED`, `ready=false`, единственный блокировщик — **`XGW_GATEWAY_NOT_HEALTHY`**:
рабочая установка ждёт свежего `HEALTHY` и отдельного согласованного окна владельца.

В одноразовой Noble VM без сети кандидат `90fa7f9a` подтвердил: на родителе с тестом
кандидата — **3 failed, 1 passed** (отказы `installed`, `baseline`, `release`; `none`
проходит), на кандидате — **39 passed**, регрессия — **92 passed**. Изменённый помощник
при неполном сравнении директив (отсутствует установленный, базовый или архивный
фрагмент) добавляет в `blocked_by` причину `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED`; на
рабочем шлюзе такой ситуации нет, все четыре фрагмента прочитаны и классифицированы.

`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `REGRESSION`, `READINESS`,
`DESKTOP_ENTRYPOINTS`, `SYSTEMD`, `UNIT_DIRECTIVES`, `SHUTDOWN` — **PASS**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`** (готовность к выпуску не подтверждена по
единственной причине — шлюз не `HEALTHY`; это не дефект кода и не блокер приёмки).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-location-scroll-readiness-2026-12-18-90fa7f9a` |
| SHA ТЗ (коммит публикации карточки) | `ca2739b3089e429cd4651cd973956ed1c5585f08` |
| Предыдущий отчёт очереди | `cf6f71874705bc9ad85dbf1808efaf66c38f8da8` — `2026-12-18T2234Z_p1-noble-unit-qt-junit.md`, входит в ТЗ |
| Поставляемая ревизия | `9d6a1d29e6e2d93901bf8c71b58be108c2368bb4`; поставляемые файлы равны (`git diff --exit-code` по README, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`); `locations.py` — SHA-256 `82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9` |
| Кандидат с помощником | `90fa7f9a1a7864f9a8c689ac5e19c8d43fd74a0e`; изменены 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` (список — `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700`) |
| Родитель и предок бандла | `bad401126c3ac6392a5ddd85d3981065e88a1fa0` — совпал (`candidate^`) |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| Ветка бандла | `refs/heads/codex/gui-location-scroll-readiness-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `82395e1bbd2d9f5e7e98c6246cbb163912f64b5975fae32eb5b9b910c64c16aa` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `7fc8bd3e986e4e891a270a62edddc38763f470e234bb12815d3af5963660c03b`; сверен на хосте и в госте |
| SHA-256 parent.tar | `22acaca796123819c0b2fb450cc95d932b8383860886885ad7b3b76453d6e881` |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 210 499 байт**, SHA-256 `46a74837b79588dbfa90f327b0b689a460b0ea8175cb6966f54d0ef9a5c83781` — использована сохранённая сборка из отчёта 19:41 UTC; SHA-256 сверен перед чтением; SHA-256 исходников архива — `525cafa534127e152dc251a6da0d8434ef4d882b51c614ee6c4cda595d5c3f10` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2, Xvfb 21.1.12, dbus 1.14.10; `boot_id` итогового прогона `c7b8d9f3-0d7e-43c8-9b66-9716531d8825` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `report`, `shutdown`, `release`, `baseline` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла; `git diff --exit-code 9d6a1d29 → 90fa7f9a` по поставляемым файлам — отличий нет; SHA-256 `candidate.tar`, `parent.tar`, `baseline.tar`, `sources.sha256`, Linux-архива и `locations.py` сверены; входы после чтения готовности не изменились |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания оверлея и после выключения; `qemu-img check` — 0 ошибок: 2,00 % после подготовки, 3,15 % после прогона; принятый образ не изменялся |
| `PACKAGES` | **PASS** | подготовительная VM с временной сетью: `apt-get update`/`install` RC=0; установлены `xvfb 21.1.12`, `dbus-x11 1.14.10`, `xauth 1.1.2`, `dbus 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `libxkbcommon-x11-0 1.6.0`, `libegl1`/`libgl1 1.7.0`, `libxcb-icccm4 0.4.1`, `libxcb-image0 0.4.0`, `libxcb-keysyms1 0.4.0`, `libxcb-render-util0 0.3.9`, `libxcb-shape0 1.15`, `libxcb-xkb1 1.15`, `libxkbcommon0 1.6.0`, `libxcb-randr0 1.15`, `libxcb-sync1 1.15`, `libxcb-xfixes0 1.15`, `libxcb-glx0 1.15`, `libfontconfig1 2.15.0`; дымовые проверки Qt `offscreen` и `xcb` прошли (`OFFSCREEN_SMOKE=PASS`, `XCB_SMOKE=PASS`), `PACKAGES_SETUP=PASS`; в измерительном госте `noble_vm_baseline.sh`: `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; подготовка заняла ~3 мин 53 с |
| `BASELINE` | **PASS (воспроизведение)** | родитель `bad40112` с тестом кандидата: **3 failed, 1 passed** (5,45 с), RC=1; падают `test_readiness_blocks_incomplete_unit_directive_comparison[installed]`, `[baseline]`, `[release]` — `blocked_by=[]` вместо `["SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED"]`; `[none]` проходит |
| `TARGET` | **PASS** | кандидат: **39 passed** (5,68 с), RC=0 — полный `tests/test_release_archive_window_readiness.py` |
| `REGRESSION` | **PASS** | кандидат: **92 passed** (44,84 с), RC=0 — `tests/test_install_code_readiness.py`, `tests/test_install_code_runtime.py`, `tests/test_zapret2_bundle.py` |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника: `ARCHIVE=PASS SHA256=46a74837…`; `daemon_snapshot="current"`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; дерево `BASELINE` (`expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`); снимок свежий `DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`; входы после чтения не менялись |
| `DESKTOP_ENTRYPOINTS` | **PASS** | `launcher=MATCH`, `desktop_file=MATCH`; других значений (`MISSING`/`UNCONFIRMED`/`DIFFERENT`/`NOT_EXECUTABLE`) нет; блокеры `XGW_LAUNCHER_NOT_CONFIRMED` и `XGW_DESKTOP_ENTRY_NOT_CONFIRMED` отсутствуют |
| `SYSTEMD` | **PASS** | `checked=5`, `confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |
| `UNIT_DIRECTIVES` | **PASS** | все 4 отличающихся фрагмента `state=observed`; `unclassified` нет, `null`-сравнений нет; `added_locally` пуст во всех сравнениях, `reordered_only=false`; сравнение с обеими ревизиями — в таблице ниже; `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` не выставлен |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~9,9 с; итоговый чистый запуск от старта QEMU до выхода ~2 мин 44 с |
| `APPLY` | **`SKIPPED`** | рабочий шлюз только читался; установка/сборка/перезапуск не выполнялись |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `READINESS`: классификация на рабочем шлюзе

| Поле | Значение |
| --- | --- |
| `blocked_by` | **`["XGW_GATEWAY_NOT_HEALTHY"]`** — единственный блокировщик; `XGW_LAUNCHER_NOT_CONFIRMED`, `XGW_DESKTOP_ENTRY_NOT_CONFIRMED`, `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED`, `BASELINE_FILES_NOT_MATCHED`, `RELEASE_BUNDLE_BLOCKED`, `REGISTERED_UNITS_INCOMPLETE`, `SYSTEMD_UNIT_OVERRIDES_PRESENT`, `SYSTEMD_RELOAD_PENDING` отсутствуют |
| `daemon_snapshot` | **`current`** — снимок создан после начала текущего процесса демона; время начала взято через D-Bus |
| `snapshot` | `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`, `snapshot_time_state=fresh`, `snapshot_age_s=23.7`, `replacement_unavailable_reported=false`; члены: `alive=2`, `dead=3`, `unmeasured=0`; запасные: `total=74`, `last_scan_ok_or_slow=44`; ротация: `assembly_state=idle`, `assembly_outcome=null`, `decision=null`, `dead_member_ages_known=3`, `eligible_paths=30`, `eligible_spares=35`, `other_eligible_paths=30`, `newest_dead_s=167192.7`, `oldest_dead_s=167192.7`, `last_rotation_age_s=null`, `watchdog_phase=complete` |
| `installed` | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` |
| `release_bundle` | `source=VALID`, `target=ABSENT`, `version=1.0.9` |
| `registered_units` | `expected=10`, `matched=6`, `missing=[]`; `modified`: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; `matches_baseline=["xgw-core.service"]`, `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`, `baseline_unavailable=[]`, `installed_unreadable=[]` |
| `desktop_entrypoints` | **`launcher=MATCH`**, **`desktop_file=MATCH`** |
| `systemd` | `checked=5`, `confirmed=5`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |

`desktop_entrypoints.launcher=MATCH` подтверждает, что байты команды, созданной установщиком
для системного префикса, совпали и доступ на исполнение есть.
`desktop_entrypoints.desktop_file=MATCH` подтверждает совпадение команд окна, браузера и
повторного входа и одинаковый адрес панели на loopback для окна и браузера. Значений
`MISSING`, `UNCONFIRMED`, `DIFFERENT`, `NOT_EXECUTABLE` нет.

## `UNIT_DIRECTIVES`: сравнение с обеими ревизиями

Сравнение выполнено для четырёх изменённых зарегистрированных юнитов; значения директив не
публикуются, приведены только имена и характер различий. Во всех строках
`added_locally=[]`, `reordered_only=false`; `state=observed`; неразобранных фрагментов и
`null`-сравнений нет (для каждого юнита присутствуют оба сравнения — с базой и с архивом).

| Юнит | К базе (`1914cda3`) | К архиву (`9d6a1d29`) |
| --- | --- | --- |
| `xgw-core-recover@.service` | `missing_locally`: `Service.CapabilityBoundingSet`, `Service.PrivateNetwork`, `Service.UMask`; `changed_values`: — | `missing_locally`: те же три; `changed_values`: **`Service.ReadWritePaths`** |
| `xgw-core.service` | `missing_locally`: —; `changed_values`: — | `missing_locally`: —; `changed_values`: **`Service.ReadWritePaths`** |
| `xgw-net.service` | `missing_locally`: —; `changed_values`: — | `missing_locally`: —; `changed_values`: — |
| `xgw.service` | `missing_locally`: `Service.MemoryDenyWriteExecute`, `Service.SystemCallErrorNumber`, `Service.SystemCallFilter`, `Service.UMask`; `changed_values`: — | `missing_locally`: те же четыре; `changed_values`: — |

Неразобранные фрагменты: **отсутствуют**. Все четыре фрагмента прочитаны и сопоставлены с
обеими сторонами; условие `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` не возникло. По сравнению
с предыдущей сверкой от 11:17 UTC юнит-состав и классификация те же (`expected=10`,
`matched=6`, `modified` — те же четыре, `matches_baseline=[xgw-core.service]`,
`differs_from_both` — остальные три, systemd — 5 из 5; `launcher=MATCH`,
`desktop_file=MATCH`; `blocked_by` — только `XGW_GATEWAY_NOT_HEALTHY`). Свежие данные
снимка: возраст 23,7 с (было 4,8 с), `eligible_paths=30` и `eligible_spares=35` (было 27 и
33), возраст мёртвых членов 167 192,7 с (было 125 224,8 с), `total=74` без изменений;
`daemon_snapshot` по-прежнему `current`.

## Вывод

Кандидат `90fa7f9a` закрывает неполноту сверки юнитов: если установленный, базовый или
архивный фрагмент не прочитан, помощник добавляет в `blocked_by` причину
`SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED`; на родителе воспроизведены три отказа
(`installed`, `baseline`, `release`) при проходе `none`, на кандидате `TARGET` 39/39 и
`REGRESSION` 92/92. На рабочем ThinkCentre чтение прошло без изменений: `launcher=MATCH`,
`desktop_file=MATCH`, дерево `BASELINE` (631 ожидаемый файл, 88 отличий от кандидата, 0
дрейфа/пропусков/лишних), юниты — 10 ожидаемых, 6 совпали, 4 изменены и все четыре
`observed` без неразобранных фрагментов; systemd — 5/5 подтверждены; снимок `current`, но
`DEGRADED`, `ready=false`, единственный блокировщик — `XGW_GATEWAY_NOT_HEALTHY`. Рабочая
установка ждёт свежего `HEALTHY` и отдельного согласованного окна выпуска; **`APPLY=SKIPPED`**.
Гость выключен штатно, принятый образ и входы не изменились, временные ресурсы и pin
удалены. Итог — **`PASS`**.
