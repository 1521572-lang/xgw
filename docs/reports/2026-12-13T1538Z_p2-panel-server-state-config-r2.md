# ThinkCentre · P2 · согласованность списка серверов панели · R2

Повторная проверка на Noble VM: закрепление кандидата и архива родителя, воспроизведение четырёх
ошибок на родителе, исправленные подмены на кандидате и регрессии панели, карточки zapret2, телефона,
трея, Qt, главного экрана и Web. Итог — **`PASS`**: на родителе воспроизведены ровно 4 ошибки по
аргументу `cfg`, на кандидате целевые 5/5 и все регрессии зелёные, единственный пропуск — прежняя
живая проверка Xray. Рабочая установка, службы, настройки и `/opt/xgw` не менялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-state-config-r2-2026-12-13-3386b88c` |
| SHA ТЗ (коммит публикации карточки) | `2aef7cbc539542ebe339b841e75af6bf3b2e03d7` |
| Кандидат | `3386b88c4624c88481f1ea0ed0ca2518d075287d` |
| Родитель и предок бандла | `d90c41e26763fbcfaadee4aceb180e31568fb31d` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p2-panel-server-state-config-r2-20261213` — `list-heads` = кандидат |
| SHA-256 бандла | `9c38a1e3f142a5a86652d46f54ca34edd6011aadb6402bd0a42a01d9c9698d5a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Кандидат первого прохода | `3552ac0e8b7b05ba14f4856ce7e20e0e480a5547` — предок; прикладные исходники совпали |
| SHA-256 `candidate.tar` | `0ae6aa09f2e349515a3d3d4c53cda074bd91529e02e066a207c9434d491c3090` |
| SHA-256 `parent.tar` | `0515204becca2b2dcdeed83d569fedf612f41dc38189309f13425644c87e3d44` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после прогона |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на копии принятого qcow2, ядро `6.8.0-155-generic`, без сети |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt 6.6.1 / Qt 6.4.2, Node.js 18.19.1 (гость) |
| Время UTC | 15:21Z — 15:34Z (~13 мин) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; `3552ac0e` — предок; `src`/`android`/`vpn_ui`/`packaging`/`pyproject.toml`/`.github` совпали с первым кандидатом; изменены ровно `tests/test_panel.py` и `tests/test_zapret2_panel.py`; архивы сверены по `sources.sha256` |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал; после остановки VM хеш повторно совпал |
| `PACKAGES` | **PASS** | ядро `6.8.0-155.155` MEETS, `libsqlite3-0` `3.45.1-1ubuntu2.12` MEETS, `RUNTIME=PASS` |
| `BASELINE` (нетронутый родитель) | **PASS (дефект воспроизведён)** | RC=1, **4 ошибки** с `TypeError: ... got an unexpected keyword argument 'cfg'`: три падения `test_panel.py` (`test_state_uses_one_device_config_during_reload`, `test_panel_speed_one_uses_current_state_after_target_lookup[applied/daemon]`) и одно в `test_zapret2_panel.py` (`test_panel_state_wires_card_to_real_response`) |
| `READ` | **PASS** | 5 passed, 0 failed, 0 skipped, 21,81 с: четыре исправленных случая и исходная проверка согласованности |
| `PANEL` | **PASS** | 254 passed, 0 failed, 0 skipped, 4:16 |
| `ZAPRET2` | **PASS** | 80 passed, 0 failed, 0 skipped, 8,53 с — карточка zapret2 на фикстурах |
| `PHONE` | **PASS** | 58 passed, 1 штатный пропуск (живая проверка Xray без `XGW_XRAY_BIN`), 1:21 |
| `TRAY` | **PASS** | 27 passed, 3:03 — принятые `GET`/`HEAD` трея |
| `QT` | **PASS** | 47 passed, 1:43 |
| `DASHBOARD` | **PASS** | 17 passed, 42,73 с |
| `WEB` | **PASS** | `node --test`: 39/39, 0 падений |

## Сравнение с первым проходом

| Параметр | R1 `3552ac0e` | R2 `3386b88c` |
| --- | --- | --- |
| Прикладной код | изменён (`_core(now, *, cfg)`) | **тот же** |
| Подмены `_core` в тестах | старые `(now)` → 3 падения PANEL | **исправлены на `(now, *, cfg)`** |
| Карточка zapret2 | подмена `lambda _now` → падение | **`Mock` + проверка `assert_called_once_with(NOW, cfg=cfg)`** |
| PANEL | 251 passed, 3 failed | **254 passed, 0 failed** |
| ZAPRET2 | не входила в отчёт R1 | **80 passed** |
| READ / PHONE / TRAY / QT / DASHBOARD / WEB | 1 / 58+1 / 27 / 47 / 17 / 39 | **5 / 58+1 / 27 / 47 / 17 / 39** |

Целевое поведение подтверждено прежними утверждениями: признак `main`, участники и каталог используют
один экземпляр настроек на запрос `/api/state`; следующий ответ показывает `sticky.on=false`,
`main=null` и отключённый сервер с `pending=true`, пока он остаётся в снимке демона; выбор Xray и байты
файла статуса сохраняются. Смысловые проверки конфигурации LAN, замены демона и применённого режима при
одиночном замере, а также выдача карточки zapret2 снова зелёные.

## Изоляция и отсутствие изменений

Использовались только временные каталоги и локальный loopback; гость запускался без сетевого
адаптера. Рабочая установка не менялась: `/opt/xgw` без изменений, пакет XGW не установлен, службы не
перезапускались. Шлюз после работы прежний: SHA-256 `/etc/xgw/config.toml` = `89bf2a67…63a44`,
`/etc/xgw/panel.json` = `b42cd972…2c0d2`, служба `active`, `MainPID=2154`, `NRestarts=0`. Прогон
выполнялся без sudo.

Одноразовые VM удалены; журналы всех групп, JUnit и логи сохранены локально, в отчёт переданы только
обезличенные данные.
