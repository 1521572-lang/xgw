# ThinkCentre · P2 · совместимость статуса Tailscale

Изолированный проход на Ubuntu 24.04 обычным пользователем: закрепление поставки, сравнение Ruff с
родителем, контракты Tailscale, клиента, DERP, панели, Qt и сборки, а также JS-проверки панели и
Android-отрисовки через `node:test`. Итог — **`PASS`**: PIN, Ruff без новых замечаний, STATUS 16/16,
CLIENT 83/83, DERP 3/3, PANEL 236/236 (один штатный пропуск живой проверки Xray), QT 46/46,
PACKAGE 22/22, WEB 35/35. Рабочий шлюз, реальные CLI и профиль Tailscale, службы, настройки, телефон
и APK не трогались; sudo, установка Tailscale и сетевые пробы в tailnet не выполнялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-status-2026-12-12-d2f5f2a5` |
| SHA ТЗ (коммит публикации карточки) | `5cfaba0cce2b39ba7084e79450a84eb7ce89f9bb` |
| Кандидат | `d2f5f2a5ac05595edd818556a5f2e54c09f40d9c` |
| Родитель и предок бандла | `3359502ec2cb14a2eb3b4c8e988732c2041e1333` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p2-tailscale-status-20261212` — `list-heads` = кандидат |
| SHA-256 бандла | `1459677c29398e2a2a9d7797e247cba2586fa10cddf64a5ae82cbe6266f4abad` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Хост | Ubuntu 24.04.5 LTS, amd64, ядро `7.0.0-44-generic` |
| Версии | Python 3.12.3, pytest 8.4.2, Ruff 0.17.7, PyQt 6.6.1 / Qt 6.4.2, Node.js 24.22.3 |
| Время UTC | 19:31Z — 19:36Z (~6 мин) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; `git diff --check`; изменены ровно 12 заявленных файлов |
| `RUFF` (сравнение) | **PASS (без новых)** | 2 замечания в родителе и 2 в кандидате: `diag.py:13 I001` без изменений, `operations.py E501` строка 484 → 495 (сдвиг +11 из-за добавленных строк), правило и текст те же; новых и исправленных нет |
| `STATUS` | **PASS** | 16 passed, 0 failed, 0 skipped, 8,42 с (103 deselected) |
| `CLIENT` | **PASS** | 83 passed, 0 failed, 0 skipped, 21,13 с |
| `DERP` | **PASS** | 3 passed, 0 failed, 0 skipped, 7,34 с (28 deselected) |
| `PANEL` | **PASS** | 236 passed, 1 штатно пропущен (`нет XGW_XRAY_BIN — проверка живым Xray пропущена`), 127,15 с |
| `QT` | **PASS** | 46 passed, 0 failed, 0 skipped, 40,67 с |
| `PACKAGE` | **PASS** | 22 passed, 0 failed, 0 skipped, 27,76 с |
| `WEB` | **PASS** | `node --test`: 35 tests, 35 pass, 0 fail, 0 skipped, 835 мс; оба новых случая Tailscale выполнены |

Пропуск в `PANEL` — ожидаемый штатный: без `XGW_XRAY_BIN` живая проверка Xray не запускается, это
зафиксировано в JUnit.

## Синтетические статусы: что подтверждено

Источник статусов — локальные фикстуры в схемах `PeerStatus` 1.104.1 и 1.106.5; реальные CLI,
профиль Tailscale и tailnet не использовались.

| Проверка | Наблюдение |
| --- | --- |
| Две схемы ответа | `test_tailscale_status_protocol_history_never_implies_presence[1.104.1]` и `[1.106.5]` PASS |
| Неверные типы `Online` | `null`, `true`, `1`, `0` и произвольные значения трактуются как «неизвестно», не как «на связи» |
| `LastProtocol` | история протокола не подтверждает текущий сеанс и не выдаётся за присутствие |
| Устаревшие статусы | `NeedsLogin`, `Starting`, `Stopped`, пустой Self → пиры не считаются живыми |
| Адреса | некорректные и повторяющиеся IPv4/IPv6 отбрасываются (`ignores_invalid_addresses_and_ambiguous_duplicates`) |
| Забывание присутствия | карточка не сохраняет присутствие между обновлениями (`card_forgets_presence_across_refreshes`) |
| Диагностика | `diag` разделяет плоскость управления и бэкенд (`diag_separates_control_plane_from_backend`) |
| Qt | существующий пир обновляется без утверждения о маршруте (`qt_updates_existing_peer_without_claiming_a_route`) |
| Только `Self.Relay` | предпочтительный регион DERP задаётся только полем Self.Relay (проверено в CLIENT/DERP) |
| API телефона | ключи Tailscale ровно `state`, `route`, `exit`, `peers` (`test_tailscale_t2.py:191`, `set(phone) == {...}`); протокол, ключи устройств и ссылки входа в список устройств не передаются |
| Android/JS | «Android renders the phone API's nullable Tailscale presence without a native bridge» и «Tailscale presence stays separate from the configured exit rule» — обе PASS; три состояния устройства отрисованы, правило VPN независимо, при неизвестном результате одобрение выхода не утверждается |

## Сверка Android и состава изменений

`git diff --stat` по каталогу `android` между родителем и кандидатом: изменены только
`android/app/src/main/assets/app.js` (7+/3−) и `android/app/src/main/assets/index.html` (2 строки).
`AndroidManifest.xml`, `targetSdk`/Gradle, Kotlin-код, APK и путь подключения к шлюзу не менялись.
Проверка JS не закрывает приёмочный этап A4 на телефоне.

## Отсутствие изменений рабочего шлюза

Рабочая система не менялась: службы, настройки, CLI и профиль Tailscale, телефон и APK не
трогались, `/opt/xgw` без изменений, пакет XGW не установлен, sudo не использовался, сетевых проб в
tailnet не было. Шлюз после работы прежний: SHA-256 `/etc/xgw/config.toml` = `89bf2a67…63a44`,
`/etc/xgw/panel.json` = `b42cd972…2c0d2`, служба `active`, `MainPID=2154`, `NRestarts=0`, тот же
`InvocationID`.

Замечание по процедуре: детектор в начале прохода показал `busy=true` из-за живого сокета рабочего
GUI (`/tmp/xgw-gui-1000`, процесс `xgw gui`) — это известное ложное срабатывание, а не идущее ТЗ;
других свежих стендов и процессов проверок не было, поэтому проход выполнен. Временный каталог
удалён, журналы, JUnit и TAP сохранены локально.
