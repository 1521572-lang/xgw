# ThinkCentre · P1 · Снимок ротации перед установкой GUI

Проверка нового обезличенного режима `rotation-snapshot` на Noble VM и чтение готового снимка watchdog
на ThinkCentre. Итог — **`PASS`**: RUNTIME 21/21, WINDOW_CONTRACTS 16/16, а на шлюзе два чтения дали
согласованную сводку при `DEGRADED`: 2 из 5 участников отвечают, 40 запасных признаны пригодными к
замене при 30 путях, известны 3 возраста отказов, последняя замена не зафиксирована, сборка —
`building`/`ready` без исхода. Установка не выполнялась; окно по-прежнему ждёт свежего `HEALTHY` и
согласования владельцем.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-rotation-snapshot-2026-12-14-a2ac4f7c` |
| SHA ТЗ (коммит публикации карточки) | `2972730ea0347a7dd5ff669b5c8b9a1bf1781eaf` |
| Кандидат диагностики | `a2ac4f7cdffc2b32a0513188a3bd7f44ee912bc5` |
| Родитель и предок бандла | `5d9cd3c85525b896bd8bb8cba07d978b4d2507da` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p1-gui-rotation-snapshot-20261214` — `list-heads` = кандидат |
| SHA-256 бандла | `a7a59229995e6be496da90a859d4819c02de598b2fb3c5e82fc4422dcb0397ce` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Исходник принятого выпуска GUI | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` — код поставки совпал |
| ТЗ рабочего окна | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 `candidate.tar` | `ee5313fbbb8ae2306e4314fe286858d8c5a07ffb1e2be04690eb59b170078f12` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на копии принятого qcow2, ядро `6.8.0-155-generic`, без сети |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt 6.6.1 / Qt 6.4.2 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `install_code_runtime.py` и его тест; код поставки `src`/`vpn_ui`/`packaging` совпал с `06fbbf65`; `candidate.tar.sha256` проверен |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал; после остановки VM хеш повторно совпал |
| `PACKAGES` | **PASS** | `RUNTIME=PASS`, ядро и sqlite в принятых порогах |
| `RUNTIME` | **PASS** | **21 passed**, 6,80 с — включая новые случаи ротации: два положительных последних скана допускают одного запасного, отсутствующие данные остаются `null`, произвольные строки в сводке отсутствуют, прежний `gui-snapshot` сохраняет формат и коды выхода |
| `WINDOW_CONTRACTS` | **PASS** | **16 passed**, 12,59 с (`test_proton_code_live.py` + `test_proton_code_backup.py`) |
| `HOST_ROTATION` | **PASS (снимок снят, код 1 при DEGRADED)** | два чтения `rotation-snapshot` обычным пользователем из сверенной распаковки; поля — ниже |

## Показатели снимка ротации (только поля обезличенной команды)

| Показатель | Чтение 1 | Чтение 2 |
| --- | --- | --- |
| `state` / `ready` | `DEGRADED` / `false` | `DEGRADED` / `false` |
| `reasons` | `XGW_GATEWAY_NOT_HEALTHY` | `XGW_GATEWAY_NOT_HEALTHY` |
| `snapshot_age_s` | 0,4 | 0,7 |
| `members` | alive 2 / dead 3 / unmeasured 0 | alive 2 / dead 3 / unmeasured 0 |
| `spares` | last_scan_ok_or_slow 45 / total 74 | last_scan_ok_or_slow 45 / total 74 |
| `rotation.eligible_spares` | **40** | **40** |
| `rotation.eligible_paths` / `other_eligible_paths` | 30 / 30 | 30 / 30 |
| `rotation.dead_member_ages_known` | 3 | 3 |
| `rotation.newest_dead_s` = `oldest_dead_s` | 256 822,0 | 257 004,8 |
| `rotation.last_rotation_age_s` | `null` | `null` |
| `rotation.watchdog_phase` | `complete` | `checks` |
| `rotation.assembly_state` / `assembly_outcome` | `building` / `null` | `ready` / `null` |
| `replacement_unavailable_reported` | `false` | `false` |
| Код выхода CLI | 1 | 1 |

Сводка согласована: при 45 недавних OK/SLOW-сканах демон отдельно оценил **40 пригодных запасных**
(при 30 путях), известны 3 возраста отказов (единственное значение ~71,3 ч), последняя замена не
зафиксирована. Фаза watchdog во втором чтении — `checks`, до `complete`; состояние сборки менялось
`building` → `ready`, но исхода сборки нет, и эта история может относиться к другой операции. Причину
ротации по снимку установить нельзя — она остаётся неизвестной.

## Что подтверждено

| Проверка | Наблюдение |
| --- | --- |
| Новый режим | читает один готовый `status.json`, показывает рассчитанное демоном число пригодных запасных, возраст известных отказов, последнее завершение замены, фазу watchdog и состояние сборки |
| Отсутствующие данные | `null` трактуется как неизвестное значение |
| Прежний режим | `gui-snapshot` сохраняет формат и коды выхода |
| Шлюз (только чтение) | `DEGRADED`, `ready=false`; установка по-прежнему отдельно — при свежем `HEALTHY` и согласовании владельцем |

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; на хосте выполнялись только чтения `status.json` из сверенной
распаковки. Команды установки, перезапуска служб и изменения конфигурации не выполнялись. Рабочая
установка не менялась: `/opt/xgw` без изменений, пакет XGW не установлен, службы не перезапускались;
шлюз после проверки прежний: SHA-256 `/etc/xgw/config.toml` = `89bf2a67…63a44`,
`/etc/xgw/panel.json` = `b42cd972…2c0d2`, служба `active`, `MainPID=2154`, `NRestarts=0`, тот же
`InvocationID`.

Одноразовая VM удалена; логи двух групп, JUnit и оба чтения снимка сохранены локально; в отчёт
переданы только обезличенные поля команды.
