# ThinkCentre · P1 · Повтор ротации после ошибки подготовки sing-box

Проверка исправления частых повторов ротации после ошибки подготовки поколения sing-box: BASELINE на
родителе, TARGET и группы демона/поколений в VM, а также чтение текущего журнала и снимка на
ThinkCentre. Итог — **`PASS`**: BASELINE воспроизводит повторную заявку в `DEGRADED` на 59-й секунде,
на кандидате этот шаг пропускает ротацию, `ALL_DEAD` подаёт срочную заявку, граница 60 секунд
допускает обычный повтор; рабочий конфиг после ошибки подготовки сохраняется. Журнал текущего запуска
показывает доминирующую категорию `xray_restart_required` (531 из 531 ошибок подготовки). Установка,
изменения конфигурации и перезапуски на шлюзе не выполнялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-prepare-retry-2026-12-14-70dc62fb` |
| SHA ТЗ (коммит публикации карточки) | `499114e3dba6dc1cf12953593e21bb75434c8a0d` |
| Кандидат | `70dc62fbe9c6b9268b9a2faa12275a455dbd0f6d` |
| Родитель и предок бандла | `85f942c8ed1fb5d8aa2d95d7e96850968ee9949b` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p1-rotation-prepare-retry-20261214` — `list-heads` = кандидат |
| SHA-256 бандла | `6325733deaf64058746c8eb6a194a6110db56810eed10ffcab1c2b4217b34fa3` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принятый GUI (отдельный выпуск) | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна GUI | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 `candidate.tar` / `parent.tar` | `91ecd4b1…`, `88c2426f…` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на копии принятого qcow2, ядро `6.8.0-155-generic`, без сети |
| Версии | Python 3.12.3, pytest 8.4.2 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `rotation_journal.py`, `src/xgw/daemon.py`, `tests/test_daemon.py`, `tests/test_rotation_journal.py`; архивы сверены по `sources.sha256` |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал; после остановки VM хеш повторно совпал |
| `PACKAGES` | **PASS** | `RUNTIME=PASS`, ядро и sqlite в принятых порогах |
| `BASELINE` (родитель + новый тест) | **PASS (дефект воспроизведён)** | RC=1, 1 падение `test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency` — на родителе повторная заявка в `DEGRADED` подаётся на 59-й секунде |
| `TARGET` | **PASS** | 1 passed, 14,28 с — пауза 60 с выдерживается, `ALL_DEAD` поднимает срочную заявку, граница 60 с допускает обычный повтор, конфиг сохраняется |
| `DAEMON` (группа) | **PASS** | 19 passed, 214 deselected, 85,39 с (`-k 'rotation or background_build or generation'`) |
| `GENERATIONS` | **PASS** | 90 passed, 1:46 |
| `JOURNAL` | **PASS** | 4 passed, 8,16 с — включая разбивку категорий ошибки подготовки |
| `RUNTIME` | **PASS** | 21 passed, 5,62 с |
| `JOURNAL_HOST` | **PASS** | журнал текущего запуска прочитан без sudo: `InvocationID` до/после совпал, обе команды конвейера — код 0; в отчёт идут только счётчики |
| `HOST_ROTATION` | **PASS (код 1 при DEGRADED)** | снимок: `DEGRADED`, `ready=false`, причины `XGW_SNAPSHOT_NOT_FRESH`, `XGW_GATEWAY_NOT_HEALTHY`; `snapshot_age_s=null`; участники 2 alive / 3 dead / 0 unmeasured; `eligible_spares=40` на 29 путях; `assembly_state=ready`, исхода нет; точки `last_rotation_age_s=null` |

## Счётчики журнала текущего запуска (новая разбивка)

| Показатель | Значение |
| --- | --- |
| Прочитано записей / охват | 5 000 (лимит) / 2 489,7 с (~41,5 мин) |
| `invalid_json` | 0 |
| `build_started` / `build_finished` / `build_discarded` | 534 / 0 / 4 |
| `generation_prepare_failed` | **531** |
| `rotation_build_error` | 528 |
| `rotation_committed` | 0 |
| `generation_changed` / `watchdog_error` | 0 / 0 |
| `generation_prepare_failures.xray_restart_required` | **531** |
| `generation_prepare_failures.*` (bridge_probe_failed, config_check_failed, core_unready, generation_busy, missing_baseline, other, prepare_cancelled, run_changed, run_unconfirmed, wireguard_conflict) | 0 у каждой |
| `rotation_apply` (api / restart / restart_deferred / rollback / rejected / failed) | 0 у всех |

Доминирующая категория ошибки подготовки распознана: **`xray_restart_required`** — 531 из 531. Это
согласуется с прежним выводом о повторяющихся неудачных сборках ротации и объясняет их причину на
уровне категории. Окно чтения по-прежнему ограничено 5 000 строк (~41,5 мин), поэтому об отсутствии
событий вне выборки вывод не делается; счётчики общих сборок могут включать работы вне ротации.
Прочитанный журнал относится к рабочей ревизии, установленной до появления проверяемого изменения.

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; на хосте выполнялись только чтения журнала и снимка из сверенной
распаковки кандидата. Команды установки, изменения конфигурации и перезапуска на шлюзе не выполнялись.
Рабочая установка не менялась: `/opt/xgw` без изменений, службы не перезапускались; шлюз после
проверки прежний: SHA-256 `/etc/xgw/config.toml` = `89bf2a67…63a44`, `/etc/xgw/panel.json` =
`b42cd972…2c0d2`, служба `active`, `MainPID=2154`, `NRestarts=0`.

Одноразовая VM удалена; логи шести групп, JUnit, итог анализа журнала и снимок сохранены локально; в
отчёт переданы только сводные счётчики и коды. Рабочее окно установки GUI остаётся отдельным этапом
после свежего `HEALTHY` и согласования владельцем.
