# ThinkCentre · P1 · Репетиция поставки актуального GUI

Репетиция поставки актуального GUI на Noble VM: закрепление кандидата, архивов родителя и установленной
базы `1914cda3`, сравнение помощника графика на родителе и кандидате, отдельные группы pytest, две
сборки архива на ThinkCentre, проверка распакованного архива и точный возврат временной установки.
Итог — **`PASS`**. Рабочая установка на шлюз, службы и настройки не менялись; согласованное окно
установки остаётся отдельным этапом.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-release-fixture-2026-12-14-d5026fb9` |
| SHA ТЗ (коммит публикации карточки) | `d9e24472c4a75108832c9d0d6ab13dbcb65304d0` |
| Кандидат | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Родитель и предок бандла | `2a06acbe97c22d431d40ed494bdaabbd34467d3e` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p1-gui-release-fixture-20261214` — `list-heads` = кандидат |
| SHA-256 бандла | `d05afe4d4d763c26833ead7be1aff5ff6e814f4c49da9f97d918d0353ed64933` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принятый кандидат полного прогона | `fce147bb0eedb5fd643d094c5b5723e7e3691d86` — предок; его исходники совпали с родителем |
| Исходник установленной ревизии | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 `candidate.tar` | `8db528b8b5b8b4cc67aeaa58ecc5e49444298a4de83f9102234381191021e632` |
| SHA-256 `parent.tar` | `2d5efac6dabe2c50cdc02c54a94da5a460bc7c1d5da3e4f998c717c7d671e948` |
| SHA-256 `installed-base.tar` | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 архива поставки | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после прогона |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на копии принятого qcow2, ядро `6.8.0-155-generic`, без сети |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt 6.6.1 / Qt 6.4.2; сборка: gcc 13.3.0, GNU Make 4.3, Lua 5.4.6 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; `fce147bb` — предок, его исходники совпали с родителем; изменены ровно `gui_dashboard_prefix.py`, `gui_dashboard_session.py`, `src/xgw/watch/panel.py`; три архива сверены по `sources.sha256` |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал; после остановки VM хеш повторно совпал |
| `PACKAGES` | **PASS** | `RUNTIME=PASS`, ядро `6.8.0-155.155` и sqlite `3.45.1-1ubuntu2.12` в принятых порогах |
| `BASELINE` (код родителя) | **PASS (дефект воспроизведён)** | RC=1: `TypeError: Panel._wan_sample() missing 1 required positional argument: 'daemon'`, `WAN_FIXTURE=FAIL RC=1`, `TRAY=BLOCKED`, `RESTORE=PASS` |
| `FIXTURE` (код кандидата) | **PASS** | RC=77 (нет рабочей области уведомлений), `WAN_FIXTURE=PASS RC=0`, `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `MANIFEST=MATCH FILES=635`, `PREFIX=PASS`, `RESTORE=PASS` |
| `WAN_HTTP` | **PASS** | 3 passed, 254 deselected, 12,76 с (test_panel `-k wan`) |
| `DASHBOARD` | **PASS** | 23 passed, 50,39 с |
| `WINDOW` | **PASS** | 7 passed, 44,27 с |
| `PACKAGING` | **PASS** | 25 passed, 1:03 (test_build_release.py) |
| `ROLLBACK_CONTRACTS` | **PASS** | 5 passed, 5,57 с (test_proton_code_live.py) |
| `BUILD` | **PASS на ThinkCentre (гость заблокирован)** | в госте `BUILD_GUEST RC=1`: `make …*** could not find lua lib name. Stop.` (нет `liblua5.4-dev`); на ThinkCentre обычным пользователем из закреплённого `candidate.tar` собраны два одинаковых архива: обе `.sha256` сходятся, `cmp` побайтово OK, имя `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` |
| `PACKED` (распакованный архив) | **PASS** | RC=77, `PACKED_SHA=YES`, `WAN_FIXTURE=PASS RC=0`, `RESTORE=PASS` |
| `EXACT_ROLLBACK` | **PASS** | `CODE_INSTALL=PASS FILES=635 VERSION=xgw 0.2.0`; `EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK` |

## Сборки и проверка архива

| Параметр | Значение |
| --- | --- |
| Хост сборки | ThinkCentre, Ubuntu 24.04.5, обычный пользователь, два временных каталога |
| Инструменты | gcc 13.3.0, GNU Make 4.3, Lua 5.4.6, Python 3.12.3 |
| Результат A | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, `sha256sum --strict -c` OK |
| Результат B | тот же файл, `sha256sum --strict -c` OK, `cmp` с A побайтово совпал |
| SHA-256 | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| Гость | сборка заблокирована без библиотек Lua и netfilter; архив передан в гостя и проверен |

## Что подтверждено в помощнике графика

| Проверка | Наблюдение |
| --- | --- |
| Родитель | падение ровно на пропущенном аргументе `daemon`, график не строится, `WAN_FIXTURE=FAIL`, снимок префикса восстанавливается |
| Кандидат | четыре искусственных WAN-отсчёта и три интервала (включая активность) сверяются с графиком установленного окна, `WAN_FIXTURE=PASS RC=0` |
| Возврат | `RESTORE=PASS`: манифест файлов возвращается к исходному (631 файл после 635 при установке) |
| Распакованный архив | тот же график и возврат из файлового архива, контрольная сумма архива сходится |
| Точный возврат базы | `1914cda3` развёрнута и возвращена байт-в-байт: настройки, юнит и SQLite совпали |

## Изоляция и отсутствие изменений

Использовались только временные каталоги, локальный loopback и offscreen-режим; гость запускался без
сетевого адаптера. Рабочая установка не менялась: `/opt/xgw` без изменений, пакет XGW не установлен,
службы не перезапускались; сборка на ThinkCentre выполнялась обычным пользователем в двух временных
каталогах без добавления пакетов в рабочую ОС. Шлюз после работы прежний: SHA-256
`/etc/xgw/config.toml` = `89bf2a67…63a44`, `/etc/xgw/panel.json` = `b42cd972…2c0d2`, служба `active`,
`MainPID=2154`, `NRestarts=0`.

Одноразовая VM удалена; логи фаз, JUnit пяти групп, архив и `.sha256`, журналы сборки и возврата
сохранены локально; в отчёт переданы только обезличенные данные.
