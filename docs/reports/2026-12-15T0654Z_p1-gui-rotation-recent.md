# ThinkCentre · P1 · Недавние события ротации перед установкой GUI

Проверка, повторяются ли отказы подготовки sing-box в двух соседних 15-минутных интервалах текущего
запуска демона, и сверка со свежим снимком ротации. Итог — **`PASS` по чтениям**: `JOURNAL` 6/6,
`RUNTIME` 24/24, оба интервала содержат повторяющиеся отказы подготовки с причиной
`xray_restart_required` (247 и 200), завершённых замен нет (`rotation_committed=0`,
`last_rotation_age_s=null`), снимок свежий (`1,1 с`), но `DEGRADED` (`XGW_GATEWAY_NOT_HEALTHY`,
2 из 5 участников); `APPLY=SKIPPED`. Гость завершён штатно (`SHUTDOWN=PASS`).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-rotation-recent-2026-12-15-07c4f83c` |
| SHA ТЗ (коммит публикации карточки) | `376d54d857a1d994feb249f09ecf76214867c16f` |
| Последний отчёт очереди | `a46ed9933beee59c1bfac9f6cb2846c2d4847f30` — предок ТЗ |
| Кандидат диагностики | `07c4f83c9005f4d7f68be42510b994b64391934d` — изменены ровно `docs/helpers/rotation_journal.py`, `tests/test_rotation_journal.py` |
| Родитель и предок бандла | `202ffdfcda10d648f1b011205e3a59c641c151f4` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p1-gui-rotation-recent-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `3cd74c037f17ac0be0deb151f19340fd4d299cbabd21e822359644fb1c46bfb4` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `48f3bd90-17a5-4576-8b68-4a1f841c77ec` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/rotation_journal.py`, `tests/test_rotation_journal.py`; `candidate.tar.sha256` сошёлся в госте и на хосте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `JOURNAL` | **PASS** | 6 passed, 0 skipped — включая границы полуоткрытого интервала, отсутствие двойного учёта соседних интервалов, исключение записей без времени, прежний JSON без интервала, код 2 при пустой выборке |
| `RUNTIME` | **PASS** | 24 passed, 0 skipped (`tests/test_install_code_runtime.py`; в карточке указано 19 — в ветке кандидата `202ffdfc` модуль включает 24 проверки, все прошли) |
| `EARLIER` | **PASS** | интервал `end-1800 … end-900`: 3026 записей, `build_started=248`, `generation_prepare_failed=247` (все `xray_restart_required`), `rotation_build_error=246`, `build_discarded=1`, `rotation_committed=0`, исходы применения — 0 |
| `RECENT` | **PASS** | интервал `end-900 … end`: 2458 записей, `build_started=200`, `generation_prepare_failed=200` (все `xray_restart_required`), `rotation_build_error=199`, `rotation_committed=0`, исходы применения — 0 |
| `SNAPSHOT` | **наблюдение** | код 1: `ready=false`, `XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=1.1`; участники 2/3/0; ротация: `assembly_state=building`, `assembly_outcome=null`, `last_rotation_age_s=null`, `watchdog_phase=complete`, `eligible_paths=33`, `eligible_spares=43`, `dead_member_ages_known=3`, возраст мёртвых `333610.5 с` |
| `APPLY` | **SKIPPED** | чтения; рабочее окно не применялось |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` 0; помощник `state=PASS` (ошибок до/после 0/0); от запроса до `reboot: Power down` ~8,0 с; ошибок ввода-вывода нет |

## Два интервала на ThinkCentre

Источник — `journalctl -u xgw.service` в JSON-формате с фильтром `_SYSTEMD_INVOCATION_ID` текущего
запуска; чтение выполнено обычным пользователем (журнал доступен, `sudo -n` не потребовался), объём
выборки 6 049 036 байт, `invalid_json=0`, записей без метки времени нет. `InvocationID`
`98fa4a0b92f3431182e0ec38effe16b4` совпал до и после чтений; запуск демона — `Fri 2026-12-11
13:10:53 MSK`, то есть текущий запуск начался **задолго до** анализируемого периода. Период:
`2026-12-15 06:21:20 UTC … 06:51:20 UTC`, два соседних окна по 900 с; границы полуоткрытые — записи
соседнего окна не учитываются (`outside_records` 2458 и 3026 соответственно).

| Счётчик | EARLIER (06:21:20–06:36:20) | RECENT (06:36:20–06:51:20) |
| --- | --- | --- |
| Записей в окне | 3026 | 2458 |
| `build_started` | 248 | 200 |
| `generation_prepare_failed` | 247 | 200 |
| — причина `xray_restart_required` | 247 | 200 |
| — прочие причины / `other` | 0 | 0 |
| `rotation_build_error` | 246 | 199 |
| `build_discarded` | 1 | 0 |
| `rotation_committed` | 0 | 0 |
| `rotation_apply` (все исходы) | 0 | 0 |
| `generation_changed` / `watchdog_error` | 0 / 0 | 0 / 0 |
| Наблюдаемый охват, с | 897,5 | 898,6 |
| Последнее распознанное событие | `rotation_build_error` | `generation_prepare_failed` |

**Недавние отказы подготовки есть и повторяются** в обоих соседних интервалах с единственной
зарегистрированной причиной `xray_restart_required`; **зарегистрированного завершения замены нет** —
ни `rotation_committed`, ни `rotation_apply` в интервалах не встречаются, `last_rotation_age_s=null`.

## Снимок ротации (при совпавшем `InvocationID`)

`rotation-snapshot` (код 1): `ready=false`, причины `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`,
`snapshot_age_s=1.1`, `snapshot_time_state=fresh`. Участники: `alive=2`, `dead=3`, `unmeasured=0`;
запасные `last_scan_ok_or_slow=45` из `74`. Ротация: `assembly_state=building`,
`assembly_outcome=null`, `watchdog_phase=complete`, `last_rotation_age_s=null`,
`eligible_paths=33`, `eligible_spares=43`, `other_eligible_paths=33`, `dead_member_ages_known=3`,
возраст мёртвых участников `newest_dead_s=oldest_dead_s=333610.5` (~3,86 суток),
`replacement_unavailable_reported=false`. Снимок согласуется с журналом: сборка идёт, завершённой
замены нет, причина неготовности — здоровье шлюза.

## Завершение гостя

Гость запущен без сетевого адаптера с отдельным логом последовательной консоли с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой консоли отправлен один
`sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в 06:52:29 UTC,
`reboot: Power down` в 06:52:37 UTC (~8,0 с), QEMU завершился с кодом 0, `qemu-img check` — без
ошибок, помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера — 0; ошибок
ввода-вывода в журнале нет. Ограничение 120 с не сработало.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; архив передавался локальным диском. На ThinkCentre выполнялись
только чтения журнала и снимка; установка, остановка демона и перезапуск Xray не выполнялись. Шлюз не
менялся: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба
`active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). Исходный журнал, `InvocationID` и параметры шлюза остаются локально; одноразовые диски
и временные каталоги удалены.

## Вывод

В обоих соседних 15-минутных интервалах текущего запуска демона повторяются отказы подготовки
sing-box (`generation_prepare_failed` 247 и 200) с причиной `xray_restart_required`, при этом
`rotation_build_error` 246 и 199, а завершённых замен и исходов применения нет. Свежий снимок
ротации (`1,1 с`) показывает `assembly_state=building`, `last_rotation_age_s=null`,
`watchdog_phase=complete`, `eligible_paths=33` и `DEGRADED` из-за `XGW_GATEWAY_NOT_HEALTHY` (2 из 5
участников, мёртвые ~3,86 суток). `JOURNAL` 6/6 и `RUNTIME` 24/24 прошли; гость завершён штатно и
чисто; `APPLY=SKIPPED`.
