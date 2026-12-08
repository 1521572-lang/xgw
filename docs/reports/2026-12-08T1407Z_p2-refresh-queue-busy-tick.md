# ThinkCentre · P2 · ручное обновление подписок при занятом такте демона

Ручная заявка `refresh` снимается с очереди в момент передачи опросу подписок: если такт занят
применением конфигурации или обработкой завершённого опроса, заявка ждёт; в штатном такте
выполняющийся опрос принимает её без запуска второго потока, а повторные заявки до передачи
объединяются. Итоги: **`PIN=PASS`**, **`WEB=PASS`** (25/25), **`PANEL=PASS`** (81/81),
**`QUEUE=PASS`** (2/2), **`DAEMON=PASS`** (16/16), **`QT=PASS`** (4/4). Первой ошибки нет,
пропусков нет.

| Поле | Значение |
| --- | --- |
| ID | `p2-refresh-queue-busy-tick-2026-12-08-80865b70` |
| SHA ТЗ (коммит публикации) | `6fdb01e92b3c63e3df3233d0cc0df6752574e5d6` |
| Кандидат | `80865b70b02b4be943204047dc1b799ba6e3b445` |
| Родитель и предок бандла | `e0a3836b356745228bb108f11e0f5c30dad62c5c` |
| Ветка бандла | `refs/heads/test/p2-refresh-queue-busy-tick-20261208` |
| SHA-256 бандла | `5d7f9e5c1e26e04ea2f1976625bb14be9f96def2a22a26dce2e67124238e9fca` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU 8.2.2 с KVM; load average в период прогона ≈ 5,4–6,7 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python 3.12.3, pytest 8.4.2, Node.js 18.19.1, **PyQt 6.6.1 / Qt 6.4.2** (`QT_QPA_PLATFORM=offscreen`) |
| Время UTC | 2026-12-08T13:59Z — 14:05Z (все фазы в одном чистом госте) |
| Режим | одноразовая VM **без входа по SSH** (cloud-init + последовательная консоль, результаты через отдельный диск); сценарии демона на фикстурах, демонстрационная панель на loopback; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `e0a3836b…`); кандидат и родитель совпали |
| `WEB` | **PASS** | Node.js `node --test`: 25 passed / 0 failed / 0 skipped, `RC=0`, 3,6 с |
| `PANEL` | **PASS** | 81 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 78,8 с |
| `QUEUE` | **PASS** | 2 passed / 0 failed / 0 skipped, `RC=0`, 14,0 с (отдельный вывод имён, `-v`) |
| `DAEMON` | **PASS** | 16 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 62,7 с |
| `QT` | **PASS** | 4 passed / 0 failed / 0 skipped, `RC=0`, 10,7 с |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA` (HTTP/1.1), `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `e0a3836b…`) | **PASS** (`5d7f9e5c…`) |
| `fetch` из бандла, кандидат и родитель | `80865b70…` / `e0a3836b…` — **совпали** |
| Состав кандидата | `src/xgw/daemon.py` (+15/−11), `tests/test_daemon.py` (+39) — 2 файла, +54/−11 |

## Очередь ручного обновления (`QUEUE`)

`pytest -v` по двум сценариям карточки — 2 случая:

| Сценарий | Последовательность `refresh_pending` | Число запусков опроса |
| --- | --- | --- |
| `test_refresh_waits_through_a_tick_that_applies_a_config` — такт занят применением конфигурации | заявка принята → такт применяет конфиг: `refresh_pending = true`, `collected == []` (опрос не начат) → повторная заявка объединяется → следующий такт выполняет опрос: `collected == [True]`, `refresh_pending = false` | **1** |
| `test_refresh_waits_for_the_previous_completed_poll_to_be_applied` — старый фоновый опрос завершился до такта | фоновый опрос завершён → такт применяет его итог `collected == [True]` и сохраняет новую заявку: `refresh_pending = true` → следующий такт запускает новый опрос: `collected == [True, True]`, `refresh_pending = false` | **2** (фоновый + ручной) |

Первого сбоя нет: оба сценария прошли без падений и пропусков, `RC=0`, 14,0 с.

## Демон (`DAEMON`)

14 запусков, 16 случаев (две параметризации):

| Тест | Что подтверждает |
| --- | --- |
| `test_first_tick_builds_and_starts` | первый запуск собирает и стартует |
| `test_refresh_request_is_served_on_the_next_tick` | ручная заявка выполняется на следующем такте |
| `test_slow_subscription_poll_runs_outside_the_step` | медленный опрос не блокирует такт |
| `test_settings_change_during_a_subscription_poll` | смена настроек во время опроса |
| `test_subscription_change_is_applied_on_refresh` | изменение подписки применяется при обновлении |
| `test_all_dead_refreshes_directly_and_rotates_at_once` | все мёртвые — прямое обновление и ротация |
| `test_brief_reserve_does_not_bring_in_new_members` | краткий резерв не вводит новых участников |
| `test_incomplete_subscription_is_not_applied` | неполная подписка не применяется |
| `test_failed_subscription_is_retried_sooner_but_not_every_tick` | отказ повторяется раньше, но не каждый такт |
| `test_stop_during_a_refresh_does_not_start_an_apply` | остановка во время обновления не запускает применение |
| `test_stop_during_a_subscription_poll_ends_it_at_once[off/auto]` | остановка во время опроса завершает его сразу (2 случая) |
| `test_queued_server_request_waits_for_the_vpn_path[refresh/scan]` | обе стадии возврата VPN: заявка ждёт и выполняется на первом такте со штатным VPN (2 случая) |
| `test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot` | выход из standalone публикует ожидающий маршрут |
| `test_scan_request_checks_the_spares_now` | запрос проверки запасных выполняется |

| Показатель | Значение |
| --- | --- |
| Тестов | **16** |
| passed / failed / errors / skipped | **16 / 0 / 0 / 0** |
| Длительность | 62,7 с |
| `DAEMON RC` | **0** |

Пропусков нативных зависимостей нет: `skipped = 0` во всех фазах, PyQt6/QtSvg доступны.

## Панель (`PANEL`)

| Показатель | Значение |
| --- | --- |
| Тестов | **81** |
| passed / failed / errors / skipped | **81 / 0 / 0 / 0** |
| Длительность | 78,8 с |
| `PANEL RC` | **0** |

Проверены обычный ответ обновления и статус занятости, отказ при возврате VPN, прежние GET/HEAD и
POST, граница допуска (`test_only_authenticated_browser_gets_update_tab_activity`,
`test_only_authenticated_status_reaches_ipc_and_backend_failure_is_bounded`,
`test_changes_are_accepted_only_from_the_panel_page`,
`test_refresh_and_scan_are_refused_until_the_vpn_config_returns`).

## Web-логика (`WEB`)

| Показатель | Значение |
| --- | --- |
| Тестов | **25** |
| pass / fail / skipped | **25 / 0 / 0** |
| Длительность | 3,6 с |
| `WEB RC` | **0** |

Повторены прежний клиентский таймаут подтверждения (15 секунд, один POST, новое чтение
состояния) и обработка успешного ответа/истёкшего сеанса.

## Qt (`QT`)

| Показатель | Значение |
| --- | --- |
| Тестов | **4** |
| passed / failed / skipped | **4 / 0 / 0** |
| Длительность | 10,7 с |
| `QT RC` | **0** |

Повторены защита от повторной команды, поздние ответы прежнего сеанса (`expired`/`accepted`) и
`401` текущего сеанса.

## Отклонения

Посторонних прогонов нет: у гостя нет SSH-доступа и сервисов, все фазы запускались из cloud-init
как обычный пользователь (`ubuntu`). Git-операции выполнены по HTTP/1.1 с повторами (повторы не
понадобились).

## Очистка

Журналы, JUnit и логи остались в закрытом каталоге одноразового гостя; VM, её диск, seed и ключи
удалены. На хосте — только обезличенные JUnit-копии и текстовые логи (`artifacts/`). Конфигурация
XGW на хосте не менялась: `config.toml` — `89bf2a67…`, `panel.json` — `b42cd972…`, состояние
шлюза после прогона — **HEALTHY**, `xgw 0.2.0`, Xray 26.11.9.

## Первая ошибка

Первой ошибки нет: закрепление и все фазы завершились штатно, пропусков нет.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при нагрузке хоста ≈ 5–7 на 4 ядрах.
Сценарии демона — на фикстурах, панель — демонстрационная на loopback; реальный шлюз, физический
WAN и рабочий стол пользователя не задействованы.

## Итог

`PIN=PASS`, `WEB=PASS` (25/25), `PANEL=PASS` (81/81), `QUEUE=PASS` (2/2),
`DAEMON=PASS` (16/16), `QT=PASS` (4/4). Ручная заявка обновления ждёт занятый такт и
объединяется с повторами, снимаясь с очереди только при передаче опросу; в штатном такте её
принимает уже выполняющийся опрос без второго потока, а итог старого фонового опроса применяется
до нового чтения. Пропусков нет, первой ошибки нет.
