# ThinkCentre · P2 · очередь серверных задач при возврате VPN

Заявки на обновление подписок и проверку запасных серверов, принятые до перехода в режим без
VPN, остаются в очереди до первого такта со штатным VPN; панель в это время отказывает в приёме
новой заявки с объяснением, а ответ сохраняет поля `ok`, `text` и `notes`. Итоги:
**`PIN=PASS`**, **`WEB=PASS`** (25/25), **`PANEL=PASS`** (81/81), **`TRANSITION=PASS`** (3/3),
**`DAEMON=PASS`** (8/8), **`QT=PASS`** (4/4). Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p2-server-queue-vpn-return-2026-12-08-a6e9295d` |
| SHA ТЗ (коммит публикации) | `0934f31d89c2476061a5dbc30a321ca4d8a9cfd0` |
| Кандидат | `a6e9295dce447b1d40fd857e5426e55a44b0407a` |
| Родитель и предок бандла | `5a4f4f52ee2652df7a7eb9ef8dc2e7671cf884a3` |
| Ветка бандла | `refs/heads/test/p2-server-queue-vpn-return-20261208` |
| SHA-256 бандла | `9febd4086931b7bfc026b7cfb8490c19d293193efcef342b4afefafdd0ce00c1` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU 8.2.2 с KVM; load average в период прогона ≈ 5,3–7,8 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python 3.12.3, pytest 8.4.2, Node.js 18.19.1, **PyQt 6.6.1 / Qt 6.4.2** (`QT_QPA_PLATFORM=offscreen`) |
| Время UTC | 2026-12-08T13:34Z — 13:41Z (все фазы в одном чистом госте) |
| Режим | одноразовая VM **без входа по SSH** (cloud-init + последовательная консоль, результаты через отдельный диск); смена режима моделируется фикстурами watchdog и временным деревом с демонстрационной панелью на loopback; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `5a4f4f52…`); кандидат и родитель совпали |
| `WEB` | **PASS** | Node.js `node --test`: 25 passed / 0 failed / 0 skipped, `RC=0`, 3,7 с |
| `PANEL` | **PASS** | 81 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 79,0 с |
| `TRANSITION` | **PASS** | 3 passed / 0 failed / 0 skipped, `RC=0`, 16,0 с (1 сценарий панели + 2 сценария демона) |
| `DAEMON` | **PASS** | 8 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 37,0 с |
| `QT` | **PASS** | 4 passed / 0 failed / 0 skipped, `RC=0`, 10,7 с |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA` (HTTP/1.1), `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `5a4f4f52…`) | **PASS** (`9febd408…`) |
| `fetch` из бандла, кандидат и родитель | `a6e9295d…` / `5a4f4f52…` — **совпали** |
| Состав кандидата | `src/xgw/daemon.py` (+3/−2), `src/xgw/watch/panel.py` (+9/−6), `tests/test_daemon.py` (+28), `tests/test_panel.py` (+24/−1) — 4 файла, +64/−9 |

## Переход режима (`TRANSITION`)

`pytest -v` по сценариям карточки — 3 случая:

| Случай | Тест | Что проверено |
| --- | --- | --- |
| Панель: два признака режима без VPN | `test_refresh_and_scan_are_refused_until_the_vpn_config_returns` | (1) настройка переключена на `standalone`, новая конфигурация ещё не применена; (2) настройка возвращена, но действует прежняя конфигурация без VPN (`outbounds` = только `DIRECT`). В обоих случаях `refresh` и `scan` получают `ok: false` с текстом «обновление и проверка серверов доступны после возврата VPN», заявки в демон **не уходят** (`asked == []`). После возврата VPN-конфигурации обе заявки приняты (`ok`), демону переданы `refresh`, `scan` |
| Демон: заявка `refresh` | `test_queued_server_request_waits_for_the_vpn_path[refresh]` | см. таблицу заявок ниже |
| Демон: заявка `scan` | `test_queued_server_request_waits_for_the_vpn_path[scan]` | см. таблицу заявок ниже |

| Заявка | Стадия ожидания 1 | Стадия ожидания 2 | Выполнение |
| --- | --- | --- | --- |
| `refresh` | такт в режиме `standalone` (`DEGRADED`), заявка принята ранее — `refresh_pending` = true | такт с `mode=off`, но применённой конфигурацией без VPN (`DIRECT`), `refresh_pending` = true, `collected == []` | первый такт с нормальной VPN-конфигурацией: `refresh_pending` снят, `collected == [True]` |
| `scan` | такт в режиме `standalone` (`DEGRADED`), `scan_pending` = true | такт с `mode=off` и конфигурацией без VPN, `scan_pending` = true, `scanned == []` | первый такт с нормальной VPN-конфигурацией: `scan_pending` снят, `scanned` = все spare-теги серверов |

Сценарий панели из этой фазы входит и в полный набор `PANEL`.

## Панель (`PANEL`)

| Показатель | Значение |
| --- | --- |
| Тестов | **81** |
| passed / failed / errors / skipped | **81 / 0 / 0 / 0** |
| Длительность | 79,0 с |
| `PANEL RC` | **0** |

Повторены авторизация, прежние GET/HEAD и POST, обычное выполнение обновления и проверки,
работа watchdog при медленном обновлении и штатный возврат VPN
(`test_only_authenticated_browser_gets_update_tab_activity`,
`test_only_authenticated_status_reaches_ipc_and_backend_failure_is_bounded`,
`test_changes_are_accepted_only_from_the_panel_page`, набор действий панели).

## Демон (`DAEMON`)

| Тест | Что подтверждает |
| --- | --- |
| `test_standalone_tick_closes_direct_route_until_xray_and_worker_recover[running/stopped/restart_pending]` | такт standalone закрывает прямой маршрут, пока не восстановятся Xray и воркер (3 случая) |
| `test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot` | выход из standalone публикует ожидающий маршрут до следующего обычного снимка |
| `test_refresh_request_is_served_on_the_next_tick` | обновление подписок выполняется на следующем такте |
| `test_slow_subscription_poll_runs_outside_the_step` | медленное обновление подписок не блокирует такт |
| `test_scan_request_checks_the_spares_now` | проверка запасных выполняется демоном |
| `test_scan_does_not_block_watchdog` | проверка запасных не блокирует watchdog |

| Показатель | Значение |
| --- | --- |
| Тестов | **8** |
| passed / failed / skipped | **8 / 0 / 0** |
| Длительность | 37,0 с |
| `DAEMON RC` | **0** |

## Web-логика (`WEB`)

| Показатель | Значение |
| --- | --- |
| Тестов | **25** |
| pass / fail / skipped | **25 / 0 / 0** |
| Длительность | 3,7 с |
| `WEB RC` | **0** |

Повторены ограниченное 15-секундное ожидание подтверждения для `refresh` и `scan`, единственный
POST, новое чтение состояния после таймаута и штатный ответ следующей команды.

## Qt (`QT`)

| Показатель | Значение |
| --- | --- |
| Тестов | **4** |
| passed / failed / skipped | **4 / 0 / 0** |
| Длительность | 10,7 с |
| `QT RC` | **0** |

Повторены защита от повторной команды (`test_client_polls_one_request_at_a_time_and_acts_once`),
поздние ответы из прежнего сеанса (`test_client_keeps_new_login_when_an_old_action_finishes` для
`expired` и `accepted`) и `401` текущего сеанса
(`test_current_action_with_expired_login_asks_to_sign_in`).

## Отклонения

Посторонних прогонов нет: у гостя нет SSH-доступа и сервисов, все фазы запускались из cloud-init
как обычный пользователь (`ubuntu`). Git-операции выполнены по HTTP/1.1 с повторами, как и
предписывает карточка после сетевого обрыва на предыдущем стенде; повторы не понадобились.

## Очистка

Журналы, JUnit и логи остались в закрытом каталоге одноразового гостя; VM, её диск, seed и ключи
удалены. На хосте — только обезличенные JUnit-копии и текстовые логи (`artifacts/`). Конфигурация
XGW на хосте не менялась: `config.toml` — `89bf2a67…`, `panel.json` — `b42cd972…`, состояние
шлюза после прогона — **HEALTHY**, `xgw 0.2.0`, Xray 26.11.9.

## Первая ошибка

Первой ошибки нет: закрепление и все фазы завершились штатно, пропусков нет.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при нагрузке хоста ≈ 5–8 на 4 ядрах.
Смена режима без VPN моделировалась фикстурами демона и временной конфигурацией Xray в
демонстрационном дереве; реальный шлюз, физический WAN и рабочий стол пользователя не
задействованы.

## Итог

`PIN=PASS`, `WEB=PASS` (25/25), `PANEL=PASS` (81/81), `TRANSITION=PASS` (3/3),
`DAEMON=PASS` (8/8), `QT=PASS` (4/4). Заявки `refresh` и `scan`, принятые до перехода, остаются
в очереди и ждут обе стадии режима без VPN (настройка `standalone` до применения конфигурации и
действующая конфигурация без VPN после смены настройки), выполняясь на первом такте со штатным
VPN; в это время новые заявки отклоняются с объяснением, а ответ сохраняет `ok`, `text` и
`notes`. Пропусков нет, первой ошибки нет.
