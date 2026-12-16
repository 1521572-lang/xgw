# ThinkCentre · P1 · Чтение плоских SOCKS-мостов Xray к sing-box

Проверка чтения уже применённого конфига и перехода между поколениями на подменённых процессах в
одной Ubuntu 24.04 VM: для вложенного и плоского `settings` должны совпадать правила выбора
локального SOCKS-моста, смена поколения — переназначать порт с сохранением учётных данных и
удерживать прежний процесс, пока его порт указан в применённой конфигурации, замеры FreePool — учитывать
поколение моста, а GUI — показывать страну удалённого сервера. Итог — **`PASS`**: родитель `ac319f53`
воспроизводит все 5 ожидаемых отказов по утверждениям; кандидат `b3866232` даёт `TARGET` 7/7 (пять
плоских и два вложенных контрольных случая), `CORE` 186/186 и `POOL_UI` 87/87, без пропусков; генератор
по-прежнему формирует вложенный формат для текущего Xray. Гость завершён штатно (`SHUTDOWN=PASS`);
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-flat-singbox-bridges-2026-12-16-b3866232` |
| SHA ТЗ (коммит публикации карточки) | `6f8742b7910ae98984fb4013a3c026c329b46852` |
| Предыдущий отчёт очереди | `b81d3778c1968195f6f5ec5baa61459111e0c757` — предок ТЗ (`2026-12-16T1620Z_p2-tailscale-ssh-advisory-r2.md`) |
| Кандидат | `b386623269b86e706952031507613fb53eda1699` |
| Родитель и предок бандла | `ac319f535e178c60b487a805ca8f2eb6b6a0e784` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-flat-singbox-bridges-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `18f2e74a5a719015b4ba74cd2455cf18ce87b0e21d88d01b479eda6b46c284b8` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `ba39bec2fc750d3af6ac78fdab9d4b3716092ab48560d5f65eec9de98559b9c8` — сверен в хосте и госте |
| SHA-256 parent.tar | `262e8f83a9a8b66316be96c2818f207297fa6f46348e29a007c6c10f5797ca94` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 13: `docs/helpers/g1_c06_check.py`, `docs/helpers/singbox_generation_check.py`, `docs/helpers/singbox_handover_observe.py`, `src/xgw/apply/singbox_generation.py`, `src/xgw/apply/singbox_process.py`, `src/xgw/generator/builder.py`, `src/xgw/generator/singbox.py`, `src/xgw/watch/server_geo.py`, `tests/test_freepool_traffic.py`, `tests/test_gui_server_data.py`, `tests/test_singbox.py`, `tests/test_singbox_generation_stream.py`, `tests/test_singbox_generations.py` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `ae6ed233-7f7a-4466-8af7-ebee6e63330e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно 13 перечисленных файлов; SHA-256 `candidate.tar` и `parent.tar` сверены на хосте и в госте (`sources.sha256` OK) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `BASELINE` | **PASS (воспроизведение)** | родитель `ac319f53` с тестовыми файлами кандидата: 5 failed, 0 passed, код 1 за 10,82 с; все пять — по утверждениям, без ошибок импорта и фикстур |
| `TARGET` | **PASS** | 7 passed, 0 failed, 0 errors, 0 skipped за 8,57 с — пять плоских и два вложенных контрольных случая (`test_bridge_outbound_is_recognised_by_the_login_it_carries`, `drain[nested]`) |
| `CORE` | **PASS** | 186 passed, 0 failed, 0 errors, 0 skipped за 322,40 с (5:22): `test_singbox` 34, `test_singbox_generations` 97, `test_singbox_generation_stream` 13, `test_dualcore` 42 |
| `POOL_UI` | **PASS** | 87 passed, 0 failed, 0 errors, 0 skipped за 29,17 с: `test_freepool_traffic` 77, `test_gui_server_data` 10 |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~6,8 с |

Штатных пропусков в `BASELINE`, `TARGET`, `CORE` и `POOL_UI` нет (JUnit: skipped 0 во всех группах).

## Причины отказов родителя

На родителе `ac319f53` плоский (`settings` без `servers`) локальный SOCKS-мост не распознаётся, поэтому
все пять сценариев падают на утверждениях:

| Сценарий `BASELINE` | Первая причина отказа |
| --- | --- |
| `test_flat_bridge_outbound_is_recognised_by_the_login_it_carries` (`tests/test_singbox.py:195`) | `assert singbox.bridge_variant({"protocol": "socks", "settings": settings}) == "f"` → `AssertionError: assert '' == 'f'` — плоский мост не опознан по логину |
| `test_remap_flat_xray_bridge_preserves_credentials_and_disjoint_port` (`tests/test_singbox_generations.py:1064`) | `assert routed["outbounds"][0]["settings"] == settings | {"port": port}` → `{'port': 22001} != {'port': 22002}` — порт при переназначении сохраняется старым; учётные данные при этом совпадают |
| `test_reap_keeps_previous_service_until_drain_prerequisites_are_confirmed[flat]` (`tests/test_singbox_generations.py:1094`) | `check(20, "old_bridge_referenced")` → `AssertionError: assert 'awaiting_cleanup' == 'old_bridge_referenced'` — прежнее поколение преждевременно допускается к очистке, хотя его порт ещё указан в применённом плоском конфиге |
| `test_flat_singbox_bridge_needs_its_pool_context` (`tests/test_freepool_traffic.py:1325`) | `assert builder.pool_outbound_keys(applied) == {}` → `AssertionError: assert {'pool-de-aaaa': 'a7273d49…'} == {}` — FreePool строит ключ без контекста моста |
| `test_applied_country_uses_remote_peer_from_flat_singbox_bridge` (`tests/test_gui_server_data.py:88`) | `assert server_geo.applied_countries(paths, {tag}) == {tag: "JP"}` → `AssertionError: assert {'proxy-nl-aabb1122': ''} == {'proxy-nl-aabb1122': 'JP'}` — страна удалённого сервера пропадает |

## Что изменено и подтверждено

Кандидат вводит `singbox.bridge_target(outbound)` — единый разбор локального SOCKS-моста: принимаются
оба формата `settings` — вложенный `{"servers": [{...}]}` и плоский `{...}`; запись обязана иметь
`protocol: "socks"`, `address == 127.0.0.1` и логин вида `xgw-<d|f|m>`. `bridge_variant` теперь
обёртка над `bridge_target` и возвращает букву варианта для обоих форматов.

| Контракт | Подтверждение |
| --- | --- |
| Плоский и вложенный мост опознаются одинаково | `TARGET`: `flat`- и `nested`-варианты `test_flat_bridge_outbound…` / `test_bridge_outbound…`; `test_singbox.py` — плоский `{"address": "127.0.0.1", "port": 22005, "user": "xgw-f", "pass": "fixture"}` даёт `"f"` |
| Переназначение порта с сохранением учётных данных | `remap` меняет `port` у записи из `bridge_target`; `xray_ports` собирает порт из той же записи; `test_remap_flat_xray_bridge…` — плоский мост `22001` получает disjoint-порт `22002`, `user`/`pass`/`address` совпадают, `xray_ports(routed) == {port}`, исходный `w.xray` не изменён |
| Неизвестный порт локального моста блокирует очистку | В `[flat]`-сценарии `test_reap…` после `old_bridge_referenced` из плоского `settings` удаляется `port`: `drain_phase` не может собрать `xray_ports` (LookupError/нецелый порт), возвращает `config_unavailable`; `reap` останавливает поколение только при `awaiting_cleanup`, поэтому прежний процесс и `draining` сохраняются. Для валидного пустого `outbounds` — `awaiting_cleanup` и очистка |
| Внешний SOCKS и чужой логин вне учёта мостов | `bridge_target` требует `address == 127.0.0.1` и логин `xgw-([dfm])`: в `test_flat_bridge_outbound…` отбрасываются `{"address": "203.0.113.1"}` (внешний SOCKS), `{"user": "guest"}` и `{"user": "xgw-fake"}` (чужие/неподходящие логины); такие outbound не считаются мостами |
| FreePool учитывает поколение моста | `pool_outbound_keys` использует `bridge_target` и порт записи; в `test_flat_singbox_bridge_needs_its_pool_context` без контекста → `{}`; контекст с чужим префиксом (`"b"*32` для тега `pool-de-aaaa`) → `{}`; с подходящим (`"a"*32`) → ключ `pool-de-aaaa`; смена контекста (`blue` → `green`) меняет ключ |
| GUI показывает страну удалённого сервера | `server_geo.applied_countries` для моста берёт удалённый peer из конфига sing-box по `(port, letter)`; в `test_applied_country_uses_remote_peer_from_flat_singbox_bridge` плоский мост `22001/d` и sing-box outbound `8.8.8.8` дают `{tag: "JP"}` |
| Генератор сохраняет вложенный формат для текущего Xray | `singbox.bridge_outbound` не изменён и по-прежнему выдаёт `{"servers": [{"address": "127.0.0.1", "port": …, "users": [{"user": "xgw-<letter>", "pass": …}]}]}`; плоский формат только читается на входе |
| Вспомогательные скрипты приёмки понимают оба формата | `docs/helpers/g1_c06_check.py`, `singbox_generation_check.py`, `singbox_handover_observe.py` извлекают порт как `(settings.get("servers") or [settings])[0]["port"]`; `test_singbox_generation_stream.py` переведён на плоский мост без monkeypatch `bridge_variant` |

`CORE` (186/186) подтверждает, что генерация, поколения, поток поколений и dual-core не затронуты;
`POOL_UI` (87/87) — что замеры FreePool и данные GUI согласованы с новым чтением мостов. Все тесты
выполнены с подменёнными процессами или loopback внутри VM; внешняя сеть не использовалась.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе есть
Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в offscreen-режиме.
Входные `candidate.tar`, `parent.tar` и `sources.sha256` переданы на отдельном диске; после прогона их
SHA-256 на диске совпали с закреплёнными, `sources.sha256` проверен повторно — входы не изменялись.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 16:50:02 UTC,
`reboot: Power down` примерно через 6,8 с (метки ядра 459,73 → 466,52 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 1,14 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 7200 с не сработал; от запуска QEMU до
выключения — около 7 мин 59 с. Логи и JUnit всех четырёх групп сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `b3866232` читает локальные SOCKS-мосты Xray в обоих форматах `settings` (вложенном и
плоском) по адресу `127.0.0.1` и логину `xgw-<d|f|m>`; внешний SOCKS и чужой логин остаются вне учёта
мостов. Смена поколения переназначает порт плоского моста с сохранением учётных данных; неизвестный
порт локального моста (`config_unavailable`) блокирует очистку прежнего процесса; FreePool требует
контекст поколения моста; GUI получает страну удалённого сервера; генератор продолжает выдавать
вложенный формат. Родитель `ac319f53` воспроизводит все пять ожидаемых отказов; кандидат проходит
`TARGET` 7/7, `CORE` 186/186 и `POOL_UI` 87/87 без пропусков; гость завершён штатно
(`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
