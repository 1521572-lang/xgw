# ThinkCentre · P1 · Архив GUI с паузой между неудачными ротациями

Сборка пакета Linux на базе принятого `f75e21a0` с паузой между неудачными ротациями и проверка
установленного префикса: целевой сценарий паузы, прежние подсказки/фокус/график, очистка отчёта
после 401, опрос, замена открытого окна при обновлении и откате, штатный трей, а также полные
регрессии демона и поколений sing-box. Итог — **`PASS`**: `PIN`, `IMAGE`, `PACKAGES`, `BUILD`,
`DAEMON` 233/233, `GENERATIONS` 90/90, `PAYLOAD` (одно изменение исполнения), `PACKED_BUDGET` 1/1,
`PACKED_AUTH` 1/1, `PACKED_DASHBOARD` 16/16, `PACKED_POLL` 6/6, `CHECKS_RESTORE` PASS,
`HANDOVER` PASS, `PACKED` PASS, `SHUTDOWN` PASS (один штатный `sudo -n systemctl poweroff`, QEMU
код 0, `qemu-img check` без ошибок, ошибок диска до/после 0/0).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-rotation-budget-2026-12-15-a051a30d` |
| SHA ТЗ (коммит публикации карточки) | `20935dd2b7c615b467a5a92490482b4b353ee887` |
| Последний отчёт очереди | `899162249310184884def79e8e9210f389bd63d9` — предок ТЗ |
| Кандидат | `a051a30db9d737076a52cca0b051bd348daa97c9` |
| Родитель, предок бандла и прежняя поставка | `f75e21a0cd8167e9fdd45537c4d70a2297877bef` — совпал (`candidate^`) |
| Принятый исходник паузы ротации | `4775082936e0e4815e6f82318628003c50982b35` — `patch-id` по `src/xgw/daemon.py` совпал (`f171747d6bf7cc086e322dd67e7d5c58c85baf51`) |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| Ветка бандла | `refs/heads/codex/gui-packaged-rotation-budget-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `363f9df50afd6b0833fe6acc37bf87b30645f8359e9156beef9548139ae1663f` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 прежней поставки | `979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f` (2 183 281 байт) — сверен в хосте и госте |
| SHA-256 нового Linux-архива | `0d0238d11d7c3576254a99205eeda4f3b6369c2c94ff82218c97dd32b77f9465` (2 183 400 байт) — обе сборки побайтно совпали |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic` (`linux-image-6.8.0-155-generic 6.8.0-155.155`, подпись `Ubuntu 6.8.0-155.155-generic 6.8.12`), Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth 1:1.1.2-1build1`, D-Bus `1.14.10-4ubuntu4.2`; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `1085b6ae-7142-4d68-881b-29ce92d2631a` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = прежняя поставка; изменены ровно `src/xgw/daemon.py`, `tests/test_daemon.py`; `patch-id` исполнения совпал с принятым `47750829`; `sources.sha256` сошёлся в госте (`INPUT_SHA_RC=0`) |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения гостя |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS` |
| `BUILD` | **PASS** | две сборки из распаковки кандидата (на ThinkCentre, обычным пользователем): 2 183 400 байт, `cmp` побайтно, SHA-256 `0d0238d1…f9465`; оба `.sha256` сверены |
| `DAEMON` | **PASS** | 233 passed, 0 failed, 0 errors, 0 skipped за 637,97 с (10:37); JUnit `DAEMON.xml` |
| `GENERATIONS` | **PASS** | 90 passed, 0 failed, 0 errors, 0 skipped за 50,43 с; JUnit `GENERATIONS.xml` |
| `PAYLOAD` | **PASS** | `PAYLOAD=MATCH FILES=635 DAEMON_DELTA=1`: изменён ровно `xgw/src/xgw/daemon.py`; типы/режимы совпадают; распакованный архив равен закреплённому кандидату; прежний архив сверен по SHA-256 |
| `PACKED_BUDGET` | **PASS** | 1 passed, 0 skipped за 5,35 с — `test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_AUTH` | **PASS** | 1 passed, 0 skipped за 1,33 с — `test_traffic_clears_cached_rows_when_panel_access_is_revoked`; `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_DASHBOARD` | **PASS** | 16 passed, 0 skipped за 21,26 с — девять сценариев подсказок, шесть сценариев фокуса, восстановление графика после сворачивания |
| `PACKED_POLL` | **PASS** | 6 passed, 0 skipped за 0,20 с |
| `CHECKS_RESTORE` | **PASS** | временный префикс возвращён к исходным байтам и режимам (`fingerprint` совпал) |
| `HANDOVER` | **PASS** | BUILTIN и PROTON: обновление, откат и точный возврат при открытом окне |
| `PACKED` | **PASS** | `MANIFEST=631` → `635` → `631`; `BASELINE=PASS`, `PREFIX=PASS`, `WAN_FIXTURE=PASS RC=0`, `STATUS_FIXTURE=PASS RC=0`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~6,1 с |

## Пауза между неудачными ротациями

Кандидат переносит принятую паузу `47750829` в пакетную базу `f75e21a0`: в `daemon.py` добавлена
константа `ROTATION_PREPARE_RETRY = 60.0`, поле `_rotation_prepare_retry_at` (переносится при замене
экземпляра демона), установка срока при ошибке подготовки поколения для заявки с обратным вызовом
`rotation` и сброс срока после успешной подготовки; в `_rotate` для `State.DEGRADED` до наступления
срока заявка не ставится, а для `ALL_DEAD` ограничение не действует. Сценарий проверен из
установленного префикса (`PACKED_BUDGET` 1/1) и в полном наборе демона (`DAEMON` 233/233).

| Момент после отказа подготовки | Состояние | Наблюдение в сценарии |
| --- | --- | --- |
| +59 с | `DEGRADED` | `_rotate` = `False`, очередь сборок пуста; повторная подготовка не заказана |
| +59 с | `ALL_DEAD` | одна срочная заявка на сборку, `urgent=True`; пауза не блокирует аварийную ротацию |
| +60 с | `DEGRADED` | одна обычная заявка на сборку, `urgent=False`; пауза истекла |
| После успешной подготовки | — | срок паузы сброшен в 0 |

На 59-й секунде в `DEGRADED` дополнительных событий отказа не появляется; на 60-й секунде заявка
передаётся штатно. Временный префикс после проверки точно возвращён к исходным байтам и режимам,
`CHECKS_RESTORE=PASS`.

## Сборка, состав и импорты

Две сборки из распакованного `candidate.tar` выполнены одной цепочкой инструментов на ThinkCentre
(`BUILD_A_START` 07:52:47 UTC — `BUILD_B_DONE` 07:53:16 UTC); архивы совпали побайтно, SHA-256
`0d0238d11d7c3576254a99205eeda4f3b6369c2c94ff82218c97dd32b77f9465`, 2 183 400 байт. Прежний архив
`f75e21a0` сверен по SHA-256 `979a2d22…86c9f` и в хосте, и в госте.

В архиве 635 файлов; относительно прежней поставки изменён ровно один файл исполнения
`xgw/src/xgw/daemon.py`, типы и режимы файлов совпадают. Манифест распакованного архива совпал с
манифестом закреплённого кандидата (`PAYLOAD=MATCH`). Тесты копировались отдельно от checkout;
драйвер подтвердил импорты из установленного префикса:

- `xgw.daemon`, `xgw.gui.app`, `xgw.gui.client`, `xgw.gui.traffic` — из `opt/xgw/lib/xgw`;
- `vpn_ui.theme.qss_builder`, `vpn_ui.xgw.window` — из `opt/xgw/lib/xgw/_desktop/vpn_ui`.

`IMPORTS=INSTALLED_PREFIX` подтверждён для всех четырёх запусков `PACKED_*`.

## Замена окна и трей

| Признак | Значение |
| --- | --- |
| BUILTIN обновление / откат | `BUILTIN_UPGRADE=PASS` (PID 1804 → 1839, WINDOW `4194310`), `BUILTIN_ROLLBACK=PASS` (1839 → 1859, WINDOW `2097158`), `BUILTIN_RESTORE=PASS` |
| PROTON обновление / откат | `PROTON_UPGRADE=PASS` (PID 1876 → 1927, WINDOW `4194310`), `PROTON_ROLLBACK=PASS` (1927 → 1945, WINDOW `2097158`), `PROTON_RESTORE=PASS` |
| Установка с базы / префикс | `MANIFEST=MATCH FILES=631`, `BASELINE=PASS` → `MANIFEST=MATCH FILES=635`, `PREFIX=PASS` |
| График и статус | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0`; `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Трей | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED`, `TRAY_CLICK_ATTEMPT=1`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0`; в этом прогоне средний щелчок активировал окно с первой попытки (стенд `eed9659b` допускает повтор) |
| Возврат | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

Стенд трея вывел предупреждение Qt `XDG_RUNTIME_DIR not set` (переменная не задаётся командой
карточки для `PACKED`); на активацию, быстрый доступ и итоговый `TRAY_AUTO=PASS RC=0` это не повлияло.

## Завершение гостя

Гость запущен без сетевого адаптера (в тестовом запуске единственный интерфейс — `lo`), с отдельным
журналом последовательной консоли с начала загрузки; QEMU ожидался тем же Bash, который его
запустил. После тестов в гостевой консоли отправлен один `sudo -n systemctl poweroff`
(`POWEROFF_RC=0`, второго запроса нет): `POWEROFF_REQUEST` в 08:19:58 UTC, `reboot: Power down`
примерно через 6,1 с (метки ядра 1326,47 → 1332,55 с). QEMU завершился с кодом 0; `qemu-img check`
— код 0, «No errors were found on the image»; помощник `noble_vm_shutdown.py` — `state=PASS`,
`reasons=[]`, `guest_power_down=true`, ошибок диска до/после маркера — 0/0; `disk_io_errors_after_power_down=0`.
Ограничение в 120 с не сработало; общий сторож 3000 с не сработал. Измеримый прогон занял около
22 минут (DAEMON 10:37, GENERATIONS 0:50, проверки префикса и стенды — остальное).

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она и зависимости `trayer`, `xdotool`, `libxcb-cursor0`,
`libxcb-xinerama0`, `x11-utils`, `dbus-x11` установлены из подписанных репозиториев Ubuntu только
внутри одноразовой копии с сетевым адаптером (`APT_RC=0`), после чего копия выключена и измеримый
прогон выполнен без адаптера. Установочная копия выключена `poweroff -f` как неизмеряемая; измеримый
гость завершён штатно одним `systemctl poweroff`. Сборка выполнялась на ThinkCentre обычным
пользователем во временном каталоге. Рабочий шлюз в проверке не участвовал и не менялся: SHA-256
`/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; службы `xgw`, `xgw-xray`,
`xgw-singbox` остались `active`, их `MainPID`/`NRestarts`/`InvocationID` не изменились, `/opt/xgw`
не затронут. Одноразовые диски, `seed.iso`, временные каталоги и рабочий префикс удалены; логи и
JUnit сохранены локально.

## Вывод

Архив GUI с паузой между неудачными ротациями собран воспроизводимо (две одинаковые сборки), содержит
ровно один изменённый файл исполнения и побайтно совпадает с закреплённым кандидатом. Целевой
сценарий паузы (`PACKED_BUDGET` 1/1), очистка отчёта после 401 (`PACKED_AUTH` 1/1), прежние
подсказки/фокус/график (`PACKED_DASHBOARD` 16/16) и опрос (`PACKED_POLL` 6/6) проходят из
установленного префикса; полные регрессии демона (233/233) и поколений (90/90) успешны; замена и
возврат открытого окна работают для BUILTIN и PROTON; штатный трей подтверждён; гость штатно
завершён (`SHUTDOWN=PASS`). Кандидат `a051a30d` готов к дальнейшей приёмке.
