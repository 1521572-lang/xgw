# ThinkCentre · P2 · Общая сессия Qt для тестов GUI

Сравнение общего прогона Qt на Noble VM: закрепление кандидата и архива родителя, три процесса COMBINED
с подробным журналом и `faulthandler`, контрольные DASHBOARD и POLL, изолированные повторы последних
начатых сценариев на обеих ревизиях. Итог — **`PASS`** как диагностическая проверка: общий жизненный
цикл Qt не устраняет зависание COMBINED — процесс останавливается в `apply_theme` **на обеих**
ревизиях, тогда как все модули по отдельности и изолированные сценарии зелёные. Рабочая установка,
службы, настройки и `/opt/xgw` не менялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-shared-qt-session-2026-12-13-1f09e02b` |
| SHA ТЗ (коммит публикации карточки) | `5e6f59ce51ce5bdce1e88ee4090915b00cf4fc96` |
| Кандидат | `1f09e02bf8de43a21349798dc380f04b07fedb78` |
| Родитель и предок бандла | `36a2d47cd81ff15b116526b7a4365828f43cecdd` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p2-gui-shared-qt-session-20261213` — `list-heads` = кандидат |
| SHA-256 бандла | `8b166811d0ed5af236fa2d5d874165c637c95121b417e71698891d981a24c834` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Кандидат из предыдущего отчёта | `531c3b0ccac5355367cdcacd44990e04c85bc107` — предок; его исходники совпали с родителем |
| SHA-256 `candidate.tar` | `58c7184a0579087bdda36ec0cd762f065efd72998a7bfa6e7b85f1e5edfaa019` |
| SHA-256 `parent.tar` | `59fd90026fc01d1640dc69cacd4c96eecbe70c16232087a708adbdfd8529bb2d` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после прогона |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на копии принятого qcow2, ядро `6.8.0-155-generic`, без сети |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt 6.6.1 / Qt 6.4.2, `PYTHONFAULTHANDLER=1`, `ulimit -c 0` |
| Нагрузка гостя | `2,58` на старте, далее `0,93–2,02` после процессов |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; `531c3b0c` — предок, его исходники совпали с родителем; изменены ровно семь тестовых файлов (`conftest.py` и шесть GUI-модулей), код продукта не тронут |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал; после остановки VM хеш повторно совпал |
| `PACKAGES` | **PASS** | ядро `6.8.0-155.155` MEETS, `libsqlite3-0` `3.45.1-1ubuntu2.12` MEETS, `RUNTIME=PASS` |
| `COMBINED_PARENT` | **тайм-аут** | RC=124 (15 мин), JUnit не создан; диалог `faulthandler` показывает зависание в `vpn_ui/xgw/window.py:113 apply_theme` внутри `test_preview_renders_zapret2_on_open_and_refresh`, последний начатый — `test_wan_graph_reset_and_old_panel_fallback` |
| `COMBINED_1` (кандидат) | **тайм-аут** | RC=124 (15 мин), JUnit не создан; та же картина: зависание в `window.py:113 apply_theme` в `test_preview_renders_zapret2_on_open_and_refresh` |
| `COMBINED_2` (кандидат) | **тайм-аут** | RC=124 (15 мин), JUnit не создан; зависание в `vpn_ui/views/main_window.py:258 apply_theme` ← `window.py:106` в `test_preview_renders_zapret2_on_open_and_refresh`, затем в `test_pool_sidebar_discards_previous_selection[on-EU]` |
| `DASHBOARD` (кандидат, отдельно) | **PASS** | 23 passed, 0 failed, 0 skipped |
| `POLL` (кандидат) | **PASS** | 4 passed, 0 failed, 0 skipped |
| Изолированные повторы последних сценариев | **PASS** | `test_preview_renders_zapret2_on_open_and_refresh` (2 случая) и `test_pool_sidebar_discards_previous_selection` (2 случая) — каждый на родителе и на кандидате: **4/4 процесса RC=0, 2/2 passed в каждом**, JUnit создан |

## Что показал подробный журнал

| Наблюдение | Значение |
| --- | --- |
| Место остановки | `apply_theme` (`vpn_ui/xgw/window.py:113` у родителя и кандидата, `vpn_ui/views/main_window.py:258` ← `window.py:106` при повторе) |
| Начатый сценарий | `tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh` (dark/light) |
| Характер | зависание без нативного падения (`SIGSEGV` в этом проходе не повторился), процесс убит тайм-аутом 15 мин, JUnit отсутствует |
| Обе ревизии | одинаково: и родитель, и кандидат останавливаются в `apply_theme` |
| Изоляция | те же сценарии и одиночные модули проходят: 4/4 изолированных процесса и DASHBOARD 23/23, POLL 4/4 |

Общая фикстура Qt (один `QApplication` на pytest-процесс) ожидаемого эффекта не дала: зависание
воспроизводится на обеих ревизиях в одном и том же месте — применение темы при создании окна. Это
указывает на средовую особенность offscreen-Qt при длинной общей сессии, а не на регресс кандидата;
причина исходного `SIGSEGV` по-прежнему не подтверждена (в этом проходе нативного падения не было).

## Изоляция и отсутствие изменений

Использовались фикстуры, локальный loopback и offscreen-режим; гость запускался без сетевого
адаптера. Рабочая установка не менялась: `/opt/xgw` без изменений, пакет XGW не установлен, службы не
перезапускались. Шлюз после работы прежний: SHA-256 `/etc/xgw/config.toml` = `89bf2a67…63a44`,
`/etc/xgw/panel.json` = `b42cd972…2c0d2`, служба `active`, `MainPID=2154`, `NRestarts=0`. Прогон
выполнялся без sudo.

Одноразовые VM удалены; логи трёх COMBINED, DASHBOARD, POLL и изолированных повторов, JUnit успешных
прогонов сохранены локально; в отчёт переданы только обезличенные данные.
