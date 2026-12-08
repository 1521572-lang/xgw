# ThinkCentre · P2 · ошибки обновления подписок в снимке демона

Кандидат `7471578a` добавляет в `read_status` проверку списка подписок и секции ошибок последнего
обновления. `_valid_snapshot_subscription` требует: запись — словарь, `name` — строка (пустая строка
допустима: так бывало в TOML), `limited` — `bool` или `None`, `cache_reason` — строка или `None`,
`last_ok_ts` — отсутствует/`None` либо выводится как дата. Секция `sub_errors` должна быть словарём,
где значения — `None` или словарь с `error` строкой/`None`. Любая повреждённая запись заставляет
`read_status` вернуть штатный ответ для отсутствующего снимка, поэтому интерфейс не показывает
сомнительные данные; неполные старые записи читаются, а причина отказа в CLI и панели по-прежнему
отображается, если в данных есть только её текст. Файл статуса при чтении не меняется. Итог:
**`PIN=PASS`**, `WEB` 26/26, `PANEL` 94/94, `STATUS` 106/106, `SUBS` 13/13, `LAN` 34/34, `CLI` 70/70,
`SCAN` 4/4, `MODEL` 18/18, `QT` 30/30 — **395/395**, все фазы с первого прогона, первой ошибки нет.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-status-subscriptions-2026-12-09-7471578a` |
| SHA ТЗ (коммит публикации) | `086dc198fada8e96e00a10a305d100fb04ba0156` |
| Кандидат | `7471578a024680c40e2dff4b7a63c3b40c5176e4` |
| Родитель и предок бандла | `2e6433afa42c3a5e6fd51e523c74eb8357bc1bf7` |
| Ветка бандла | `refs/heads/test/p2-status-subscriptions-20261209` |
| SHA-256 бандла | `ed0ed654eea6bf9ce789f74decc177be38cf3cae81fe017dbd967c4ad7397802` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU с KVM; load average в период прогона ≈ 6,3–10,6 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image без SSH-входа), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python **3.12.3**, pytest **8.4.2**, Node **18.19.1**, Qt **6.4.2** (PyQt6 6.6.1) |
| Время UTC | 23:11Z — 23:20Z (один чистый гость) |
| Режим | одноразовая VM **без входа по SSH** (cloud-init, последовательная консоль, результаты через отдельный диск); временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `2e6433af…`); кандидат и родитель совпали |
| `WEB` | **PASS** | 26 passed / 0 failed, `RC=0`, 5,6 с |
| `PANEL` | **PASS** | 94 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 104,4 с |
| `STATUS` | **PASS** | 106 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 26,2 с |
| `SUBS` | **PASS** | 13 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 20,0 с |
| `LAN` | **PASS** | 34 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 15,4 с |
| `CLI` | **PASS** | 70 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 132,1 с |
| `SCAN` | **PASS** | 4 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 30,7 с |
| `MODEL` | **PASS** | 18 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 5,3 с |
| `QT` | **PASS** | 30 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 63,7 с (`offscreen`) |

Итого по фазам: **395** тестов, **395 passed / 0 failed / 0 errors / 0 skipped**.

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA` (HTTP/1.1), `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `2e6433af…`) | **PASS** (`ed0ed654…`) |
| `fetch` из бандла, кандидат и родитель | `7471578a…` / `2e6433af…` — **совпали** |
| `candidate^` | равен родителю `2e6433afa42c3a5e6fd51e523c74eb8357bc1bf7` |
| Состав кандидата (5 файлов, +88/−0) | `src/xgw/watch/status.py` (+25: `_valid_snapshot_subscription`, проверки `subscriptions` и `sub_errors` в `read_status`), `tests/test_runtime.py` (+30), `tests/test_cli_commands.py` (+19), `tests/test_panel.py` (+12), `tests/test_notify_page.py` (+2) |

## Снимок демона (`STATUS`)

`pytest tests/test_runtime.py`:

| Показатель | Значение |
| --- | --- |
| Тестов | **106** |
| passed / failed / errors / skipped | **106 / 0 / 0 / 0** |
| Длительность | 26,2 с |
| `STATUS RC` | **0** |

Новый параметрический `test_read_status_checks_subscription_diagnostics` (14 случаев) пройден.
Читаются: отсутствие секций и `null`; старые записи `{"name": "old"}` с `sub_errors={"old": None}`;
пустое имя `{"name": ""}` (было допустимо в TOML); полная запись с `limited`, `cache_reason`,
`last_ok_ts` и ошибкой `{"error": "offline"}`. Отклоняются: `subscriptions` словарём вместо списка,
`None` вместо записи, запись без `name`, `name` списком, `limited="no"`, `cache_reason` списком,
`last_ok_ts=1e30` (вне диапазона даты), `sub_errors` списком, `sub_errors` со строковым значением,
`sub_errors` с `{"error": True}`. Для каждого случая сверены **оба** режима (предел 180 с и `inf`) и
неизменность байтов файла статуса. Прежние проверки (квоты, события, временные окна) — в том же
наборе без пропусков.

## CLI (`CLI`)

`pytest tests/test_cli.py tests/test_cli_commands.py`:

| Показатель | Значение |
| --- | --- |
| Тестов | **70** |
| passed / failed / errors / skipped | **70 / 0 / 0 / 0** |
| Длительность | 132,1 с |
| `CLI RC` | **0** |

- `test_status_falls_back_when_the_daemon_snapshot_is_invalid` дополнен случаем
  `{"subscriptions": [{"name": "main", "cache_reason": "offline", "last_ok_ts": 1e30}]}` — команда
  `status` отдаёт штатный разовый снимок, файл не меняется.
- Новый `test_status_reads_legacy_subscription_errors_without_a_saved_set` пройден: для исправной
  старой записи с причиной и без времени текст содержит
  `Подписка «old»: не обновилась (провайдер недоступен) — сохранённого набора нет`,
  `status --json` возвращает `daemon=true`, секции `subscriptions`/`sub_errors` и исходные байты
  файла статуса сохранены.

## SUBS (`tests/test_subscription_reasons.py`)

| Показатель | Значение |
| --- | --- |
| Тестов | **13** |
| passed / failed / errors / skipped | **13 / 0 / 0 / 0** |
| Длительность | 20,0 с |
| `SUBS RC` | **0** |

Повторены сценарии успешного опроса, отказов (с причиной из текста), сохранённого набора,
истечения подписки и отсутствия ошибки — полный файл, пропусков нет.

## LAN-страница (`LAN`)

`pytest tests/test_notify_page.py`:

| Показатель | Значение |
| --- | --- |
| Тестов | **34** |
| passed / failed / errors / skipped | **34 / 0 / 0 / 0** |
| Длительность | 15,4 с |
| `LAN RC` | **0** |

В параметрический `test_server_reads_optional_runtime_sections` добавлены случаи
`{"subscriptions": [{"limited": True}]}` (без имени → ответ для отсутствующего снимка) и
`{"subscriptions": [{"name": "old"}], "sub_errors": {"old": None}}` (старая действительная запись →
читается). Прежние проверки авторизации, GET/HEAD, `/status.json` и неизменности файла — без
пропусков.

## Панель (`PANEL`)

`pytest tests/test_panel.py tests/test_panel_read_http.py`:

| Показатель | Значение |
| --- | --- |
| Тестов | **94** |
| passed / failed / errors / skipped | **94 / 0 / 0 / 0** |
| Длительность | 104,4 с |
| `PANEL RC` | **0** |

- В `test_state_stays_readable_when_the_daemon_snapshot_is_invalid` добавлен случай
  `{"sub_errors": {"main": "offline"}}` — повреждённая секция ошибок даёт штатный ответ для
  отсутствующего снимка, файл не меняется.
- Новый `test_state_reads_a_subscription_error_without_its_timestamp` пройден: при наличии только
  текста ошибки (`sub_errors={"main": {"error": "провайдер недоступен"}}`) панель отдаёт время
  действительного снимка, ошибку подписки и прежний признак лимита (`limited=True`), байты файла
  статуса не меняются.

## Смежные фазы (`WEB`, `SCAN`, `MODEL`, `QT`)

| Фаза | Тестов | Итог | Длительность | Основание |
| --- | --- | --- | --- | --- |
| `WEB` | 26 | **PASS** | 5,6 с | `node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs`, `RC=0` |
| `SCAN` | 4 | **PASS** | 30,7 с | ожидание WAN и скан на восстановлении, мёртвый `probe.url`, очередь запроса сервера — `RC=0` |
| `MODEL` | 18 | **PASS** | 5,3 с | `tests/test_gui_model.py`, `RC=0` |
| `QT` | 30 | **PASS** | 63,7 с | `tests/test_gui_qt.py`, `QT_QPA_PLATFORM=offscreen`, `RC=0` |

## Отклонения

- Один прогон в одном чистом госте; все фазы прошли с первого раза, повторов не потребовалось.
- Пакеты в гостя — по карточке (Python, Node.js, PyQt6/QtSvg и зависимости Qt для `offscreen`).
- Посторонних прогонов нет: у гостя нет SSH-доступа и сервисов; git-операции по HTTP/1.1, повторы
  fetch не понадобились.

## Очистка

Журналы, JUnit и текстовые логи остались на хосте в `artifacts/` (обезличенные копии; коды входа,
cookies и сырые сетевые журналы в них не попадали). VM, её диск, seed-ISO и диск результатов
удалены. Конфигурация XGW на хосте не менялась: `config.toml` — `89bf2a67…`, `panel.json` —
`b42cd972…`, все юниты (`xgw`, `xgw-xray`, `xgw-singbox-green`, `xgw-dhcp`) активны, `xgw 0.2.0`.
Состояние шлюза сразу после прогона — временно **DEGRADED** («часть серверов недоступна — замена на
запасные», самоисцеляющийся цикл FreePool; sing-box работает в зелёном слоте, к прогону в VM
отношения не имеет); шлюз не трогали.

## Первая ошибка

Первой ошибки нет: PIN и все девять фаз завершились штатно, падений и пропусков нет.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при нагрузке хоста ≈ 6,3–10,6 на 4 ядрах.
Панель и LAN-страница — демонстрационные HTTP-интерфейсы на loopback; реальный шлюз, физический
WAN и рабочий стол пользователя не задействованы. Повреждения подписок и ошибок моделировались
фикстурами с подстановкой значений, а не сбоем реальных данных.

## Итог

`PIN=PASS`, `WEB=PASS` (26/26), `PANEL=PASS` (94/94), `STATUS=PASS` (106/106), `SUBS=PASS` (13/13),
`LAN=PASS` (34/34), `CLI=PASS` (70/70), `SCAN=PASS` (4/4), `MODEL=PASS` (18/18), `QT=PASS` (30/30);
суммарно **395/395** тестов, пропусков и первой ошибки нет. Повреждённые записи подписок и секции
ошибок (тип, имя, `limited`, `cache_reason`, `last_ok_ts`, форма `sub_errors`) дают штатный ответ для
отсутствующего снимка; неполные старые записи и `null` читаются; причина отказа в CLI и панели
отображается, если есть только её текст; файл снимка не меняется; признак лимита сохранён.
Регрессий кандидата нет.
