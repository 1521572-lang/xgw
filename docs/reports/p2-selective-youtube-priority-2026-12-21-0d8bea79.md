# ThinkCentre · P2 · приоритет YouTube через zapret2 при включённом VPN

**Итог — FAIL.** В одноразовой VM на кандидате `0d8bea79` контроль на родителе
воспроизведён как ожидалось (4 отказа `subscription ports shadow selected
HTTPS` + 2 положительных контроля), независимые группы `PRIORITIES` 7/7,
`DAEMON` 4/4, `API` 3/3, `QT` 4/4 прошли, но **`TARGET` — 12/13** и
**`ROUTES` — 214/215**: один и тот же новый случай
`tests/test_zapret2.py::test_selective_priority_preserves_scoped_tcp_rules[scope1]`
падает с `StopIteration` при поиске правила с `outboundTag == z.OUT`. Из-за
этого `AUDIT` завершился RC=1 (ожидались `TARGET RC=0`, `ROUTES RC=0` и
`AUDIT=PASS REPRODUCED=4 CONTROLS=2 TARGET=13 ROUTES=215`), а
`JUNIT-AUDIT=FAIL`. Первый результат сохранён, повтор не выполнялся.
`PIN`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`,
`SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`,
`HOST_RELOAD`, `APPLY` — `SKIPPED`; рабочая установка, шлюз, панель, службы,
журналы и настройки не затрагивались. Проверка не подтверждает воспроизведение
видео или состояние рабочего шлюза; обновление плана остаётся за
разработчиком.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-youtube-priority-2026-12-21-0d8bea79` |
| SHA ТЗ (коммит карточки и бандла) | `df485343b4b55a9903bbd880d53e35d597e5c44d` |
| Кандидат | `0d8bea79fe6a044c37eacc58cd86f59d5e640398` |
| Родитель | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Отчёт и ТЗ родителя | `b49bec2b31d535ef7eed50a63c262e0e3aefed30` (MD `d198b3117b88c55ab486b75f1ed9de06b799080b29b6cdafa1fff806b014feda`, JSON `e62ec8a8ba62f297e3506c93574614588c1ec434b11bcb9c8e8d647b31e3180f`) и `8ff4a20c982add0743b91988db7b7f408465bb63` |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-youtube-priority-20261221`; `e043dd9d1c61b7d3dd0654f5490739039fb911feb61b9e2784b0bfe80aa34e0c` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `74cd56f487d144372e66c88f229ba03a42e476f95e70a06ccea6c8a866e7cbb5`; изменены ровно 3 файла: `src/xgw/zapret2.py`, `tests/test_zapret2.py`, `tests/test_zapret2_management.py` |
| SHA-256 parent.tar | `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425` |
| SHA-256 `sources.sha256` | `4ad49a10a44259dd2ba528b9df78cd1d22daa0c2a18c1157b55ca80a45c4b551` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 21:04:13–21:06:28Z (2 мин 15 с; старт гостя 21:04:55Z); `POWEROFF_REQUEST` 21:06:24Z, QEMU вышел в 21:06:28Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт родителя `b49bec2b…` и его ТЗ, отчёт `8ff4a20c…` в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `16c0e437…`; изменены ровно 3 файла; SHA-256 кандидата/родителя и `sources.sha256` сверены; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, принятый qcow2 и Qt-кеш сверены; оверлей создан из Qt-кеша |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,81 % allocated, 16,88 % fragmented, end offset 175 439 872) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (сравнение в блоке карточки прошло) |
| `BASELINE` | **PASS (ожидаемый контроль)** | на родине с заменённым только `tests/test_zapret2_management.py`: **4 failed, 2 passed** за 6,26 с, RC=1; отказы — `test_selective_youtube_client_priority[single]`, `[inside]`, `[lower]`, `[upper]` с `AssertionError: subscription ports shadow selected HTTPS` (`15 < 14`, `14 < 13`, `15 < 14`, `14 < 13`); положительные контроли `[other-ports]` и `[no-ports]` прошли. Это ожидаемый контроль, не отказ кандидата |
| `TARGET` | **FAIL** | **12 passed, 1 failed, 0 errors, 0 skipped** за 6,65 с, RC=1; первый отказ — `tests/test_zapret2.py::test_selective_priority_preserves_scoped_tcp_rules[scope1]`, `tests/test_zapret2.py:150`: `StopIteration` в `at = next(i for i, rule in enumerate(routed) if rule.get("outboundTag") == z.OUT and rule.get("inboundTag") != [z.PROBE])`; правило с `outboundTag == z.OUT` не найдено. Ожидалось 13/13 |
| `ROUTES` | **FAIL** | **214 passed, 1 failed, 0 errors, 0 skipped** за 15,17 с, RC=1; тот же случай `tests/test_zapret2.py::test_selective_priority_preserves_scoped_tcp_rules[scope1]` и тот же `StopIteration`; ожидалось 215/215 |
| `PRIORITIES` | **PASS** | 7/7 passed (4,02 с), 0 failed/errors/skipped, RC=0 |
| `DAEMON` | **PASS** | 4/4 passed (22,02 с), 0 failed/errors/skipped, RC=0 |
| `API` | **PASS** | 3/3 passed (6,09 с), 0 failed/errors/skipped, RC=0 |
| `QT` | **PASS** | 4/4 passed (6,38 с), 0 failed/errors/skipped, RC=0 |
| `AUDIT` | **FAIL** | RC=1; аудит карточки остановился на проверке списка кодов: `AssertionError: ['BASELINE RC=1', 'TARGET RC=1', 'ROUTES RC=1', 'PRIORITIES RC=0', 'DAEMON RC=0', 'API RC=0', 'QT RC=0']`; ожидались `TARGET=0`, `ROUTES=0`; `JUNIT-AUDIT`: TARGET 12/13 FAIL, ROUTES 214/215 FAIL, остальные PASS; `AUDIT=PASS REPRODUCED=4 CONTROLS=2 TARGET=13 ROUTES=215` не напечатан |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; все проверенные процессы (`pytest`, `test_zapret2`, `test_generator`, `test_freepool_traffic`, `test_daemon`, `test_panel`, `test_gui_qt`, `test_vpn_ui_dashboard`, `Xvfb`, `xvfb-run`, `dbus-run-session`) — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; признаков установки XGW нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `serial.log` SHA-256 `ac153f2654e9d221f025baea6b076fba6f1c05f0c31f151de2c4f6f142df1b90` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, процессам, журналам и настройкам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | перехват не включался, реальные обработчики/Xray/VPN не запускались, XGW не устанавливался; сборка, выпуск, слияние и рабочее обновление не выполнялись |

## Первый отказ и причина

Отказ воспроизводится в одном и том же новом тесте
`tests/test_zapret2.py::test_selective_priority_preserves_scoped_tcp_rules[scope1]`
(модуль `tests.test_zapret2`, имя с параметром `[scope1]`): `StopIteration` на
строке 150 при поиске правила с `outboundTag == z.OUT`. Обезличенная строка
ошибки: `StopIteration` (правило с `outboundTag xgw-zapret2` не найдено).

Наблюдаемая причина: тест вставляет перед общим правилом пару
`scoped`/`ports`; для `scope1` это
`{"type": "field", "network": "tcp", "port": "443", "balancerTag": "auto",
"inboundTag": ["http-in"]}`. `builder.applied_whole(original)` считает
конфигурацию режимом «весь дом через пул», если видит любое правило с
`"http-in"` в `inboundTag` и `balancerTag == auto`; из-за этого условие
`not builder.applied_whole(config)` в `z.patch` ложно, новое правило
`outboundTag == z.OUT` не добавляется, и тест не находит его. Для `scope0`
(`source`) правило не содержит `http-in`, поэтому проходит. Это дефект
нового случая/взаимодействия с проверкой `applied_whole`, а не отказ среды;
`scope1` не является положительным контролем и не должен был падать.
`ROUTES` включает этот же модуль, поэтому падает тем же случаем; результаты
`TARGET` не суммируются с `ROUTES` как независимые.

Остальные проверки независимы и прошли: `PRIORITIES` 7/7 (правила устройств,
выбор медиасервера, режим всего пула, отсутствие подходящего сервера),
`DAEMON` 4/4 (потеря обработчика, истечение допуска, реакции на перезагрузку),
`API` 3/3 (бюджет, ревизия, origin), `QT` 4/4 (основное действие `selective` и
обе темы). `BASELINE` подтвердил ожидаемые 4 отказа на родителе и 2
положительных контроля; это не считается отказом кандидата.

## Замечание об обвязке

В `rc.log` поле `JUNIT_OK=1` напечатано из-за инвертированного инициализатора
нашей обвязки (0/1), а не из-за успеха JUnit: фактический
`JUNIT-AUDIT=FAIL` (TARGET 12/13, ROUTES 214/215), `AUDIT RC=1`,
`GUEST_CHECK_RC=1`. На вердикт это не влияет: аудит уже провален из-за
TARGET/ROUTES; исправление обвязки и повтор не выполнялись, первый результат
сохранён.

## JUnit, журналы и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `BASELINE/junit.xml` | 6 случаев: 2 passed, 4 failed (ожидаемо) | `03c3af2ab3517828a5f0c46824153c460537e6d15aea2157d61c680586aa3129` |
| `TARGET/junit.xml` | 13 случаев: 12 passed, 1 failed | `5e93980eafc77a1f8393509dbffa61b7e45d5c5a2777a8e7aa5739ba76f8917c` |
| `ROUTES/junit.xml` | 215 случаев: 214 passed, 1 failed | `235da6cece35285b6d7d591261a0a337dd24f36efaad316e93d2bcf2cf498c08` |
| `PRIORITIES/junit.xml` | 7/7 passed | `8912c49d747c0225242c6d3f3c34601837515045dce2a2a028af1c5ca4a65aea` |
| `DAEMON/junit.xml` | 4/4 passed | `1cf510fa8f5e2fbfbf95a9ce67dab442eeb61dbbaea89b30c657fb519f1f26e6` |
| `API/junit.xml` | 3/3 passed | `421b4e16dd5af20363a07974972acc0ca84e3167be5951e742d6cdccea01980e` |
| `QT/junit.xml` | 4/4 passed | `e2070b280b5e75cac8d62632152ca736f271dea5d6e054c48cdfa7e5b3d987c2` |
| `BASELINE/run.log` | 4 failed, 2 passed in 6.26s | `2cc931e4ca8f71080542e31f829ffa420c7a9ff60f47f5cd87bf64fff8f5d4d5` |
| `TARGET/run.log` | 1 failed, 12 passed in 6.65s | `509bfa41fb9c9a122913142ea95625348008bd0823f0b04a2535865a35ed26b6` |
| `ROUTES/run.log` | 1 failed, 214 passed in 15.17s | `9e07887a2fa33a9504e335ff6078926316b85f3c13098ba25cd1834b00d5ae8a` |
| `audit.log` | RC=1, `AssertionError` по списку кодов | `35a0bf08f843d77e3f870621e0af811bc5c8381b37e52d1f172d3cb12f225733` |
| `JUNIT-AUDIT.log` | TARGET 12/13 FAIL, ROUTES 214/215 FAIL | `178a799c478eb782a810e0c68a8688d721ba2e8043f7486e46d7904bdb3a3839` |
| `rc.log` | BASELINE=1, TARGET=1, ROUTES=1, PRIORITIES/DAEMON/API/QT=0; AUDIT_RC=1 | `e0d3b1bf6ae6f46104488ea436f5e5ac9195c45ff81b5468654248313aa6e0da` |
| `card-BC.log` / `cleanup.log` | — | `545c72ca28c2bc16938b853dcaca26db24525a0a28e65bc6590f0e3b7117efd8` / `eb90b70c2dbf30c17e441dda5bc041bcfdedf4af2110c0ac6eb421e639875268` |
| `serial.log` | — | `ac153f2654e9d221f025baea6b076fba6f1c05f0c31f151de2c4f6f142df1b90` |
| `SHUTDOWN.json` | `state=PASS` | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; реальные обращения к YouTube, VPN, оператору и внешним сервисам
не выполнялись, реальные обработчики/Xray/VPN не запускались. Входные суммы
сверены после опыта (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы и
сохранённый JUnit `4cc38821…` не изменились; `boot_id` до/после совпал
(значение не публикуется). Рабочий каталог удалён, процессов и временных
каталогов нет, XGW не установлен. JUnit, журналы, `audit.log`, `rc.log` и
исходники сохранены локально; временные диски, seed, оверлей и pin-каталог
удалены. Конфигурации, URL проб, сырые журналы, XML и локальные пути в отчёт
не включены. На хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к
рабочему шлюзу не выполнялись.

## Вывод

**Итог — FAIL.** Ожидаемый контроль на родителе воспроизведён (4 отказа
`subscription ports shadow selected HTTPS` + 2 положительных контроля), но
новый случай `test_selective_priority_preserves_scoped_tcp_rules[scope1]` в
`TARGET` (12/13) и `ROUTES` (214/215) падает с `StopIteration`: правило
`outboundTag=xgw-zapret2` не добавляется, потому что `applied_whole` принимает
scoped-правило с `inboundTag:["http-in"]` и `balancerTag:auto` за режим «весь
дом через пул». `AUDIT` — RC=1, `JUNIT-AUDIT=FAIL`; остальные независимые
группы (PRIORITIES 7/7, DAEMON 4/4, API 3/3, QT 4/4) и
`IMAGE`/`CLEANUP`/`SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`HOST_READY`, `HOST_RELOAD`, `APPLY` — SKIPPED; рабочая установка и слияние не
выполнялись, `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Первый результат
сохранён, повтор не выполнялся.
