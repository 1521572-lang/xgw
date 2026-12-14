# ThinkCentre · P1 · Репетиция смены поколения sing-box после согласования Xray

Воспроизведение перехода на настоящих Xray и sing-box в одноразовой Noble VM: на стенде один
запасной мост, локальный HTTP для проверки моста и локальный эхо-сервер для пользовательского
CONNECT. CONTROL повторяет прежний переход на тех же бинарниках, SPARE_HANDOFF сначала согласует Xray
(метрики на Unix-сокет) и проверяет, что ручная подготовка поколения закрыта, затем выполняет
автоматическую подготовку и API-переключение при том же процессе Xray. Итог — **`PASS`**: APPLIER
35/35, GENERATIONS 92/92, DIFF 12/12; оба перехода завершены со всеми служебными признаками; процесс
Xray сохраняется, метрики на Unix-сокете, старый поток blue удержан до очистки и данные в нём
передаются, новый поток через green работает, после очистки blue снят и green остаётся рабочим.
Рабочий запуск с реальными мостами остаётся в согласованном окне.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-spare-handoff-2026-12-14-670c21ae` |
| SHA ТЗ (коммит публикации карточки) | `b94a498d2d50519eb9288c750c3a3c4c0d9dcbab` |
| Кандидат | `670c21ae5215c8f45cdb92c4a3972e1c2db3c256` |
| Родитель и предок бандла | `4361e921377ee47281aa80e0efa0421f2e2cfe68` — совпал (`candidate^`) |
| Предыдущий отчёт | `1a3c9361f518be4de8d1a4e9e3066bbdb1466646` — предок ТЗ (`merge-base --is-ancestor` OK) |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-spare-handoff-20261214` — `list-heads` = кандидат |
| SHA-256 бандла | `42d9685e0bcf21231186afbaf982f2c06d8a05797bb99dae9fe4f65446cd0932` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Ядра | Xray `26.11.9` (`676eaf6`, go1.27.3), sing-box `1.14.7` |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на одноразовой копии принятого qcow2, ядро `6.8.0-155-generic`, без сетевого адаптера (только `lo`) |
| Версии гостя | Python 3.12.3, pytest 8.4.2, `boot_id` `e27cfff6-ac9a-4e50-9473-251050e36346` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл найдены в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель, предыдущий отчёт — предок ТЗ; изменён ровно `docs/helpers/singbox_loopback_handoff.py`; `candidate.tar` сверен по `candidate.tar.sha256` в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после штатного выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS` |
| `APPLIER` | **PASS** | 35 passed |
| `GENERATIONS` | **PASS** | 92 passed |
| `DIFF` | **PASS** | 12 passed |
| `CORE_ASSETS` | **PASS** | Xray-linux-64.zip (`b651f7e1…`) и sing-box-1.14.7-linux-amd64.tar.gz (`f75e976e…`) сверены по SHA-256; в госте распакованы и запущены `Xray 26.11.9` и `sing-box 1.14.7` |
| `CONTROL` | **PASS (код 0)** | прежний переход на тех же бинарниках: `HANDOFF_BLUE_PATH`, `HANDOFF_MEASUREMENT_CONTEXT`, `HANDOFF_GREEN_PATH`, `HANDOFF_HELD=RETAINED`, `HANDOFF_CLEANUP`, `HANDOFF_OLD_AFTER_CLEANUP=CLOSED` |
| `SPARE_HANDOFF` | **PASS (код 0)** | `SPARE_BASELINE_RESTART_REQUIRED=PASS`, `SPARE_XRAY_RECONCILED=PASS metrics=unix manual=no_active_bridge`, `SPARE_GENERATION_API=PASS xray_same_process=true metrics=unix`, `HANDOFF_GREEN_PATH=PASS`, `HANDOFF_HELD=RETAINED`, `HANDOFF_CLEANUP=PASS`, `HANDOFF_OLD_AFTER_CLEANUP=CLOSED` |

## Служебные признаки перехода

| Признак | SPARE_HANDOFF |
| --- | --- |
| Ручная подготовка старой конфигурацией Xray | `SPARE_BASELINE_RESTART_REQUIRED=PASS` — отказ по требованию перезапуска Xray |
| Согласование Xray | `SPARE_XRAY_RECONCILED=PASS` — Applier перезапустил Xray, метрики `unix`, исходные байты сохранены, ручной допуск закрыт (`manual=no_active_bridge`) |
| Автоматическая подготовка и API | `SPARE_GENERATION_API=PASS` — мост проверен на новом процессе sing-box, применён через API, процесс Xray тот же (`xray_same_process=true`), метрики `unix` |
| Новый поток | `HANDOFF_GREEN_PATH=PASS` — новые CONNECT через green передают данные |
| Старый поток до очистки | `HANDOFF_HELD=RETAINED` — существующий сеанс blue передаёт данные |
| Очистка | `HANDOFF_CLEANUP=PASS` — blue снят после перевода временного дедлайна, green рабочий |
| Старый поток после очистки | `HANDOFF_OLD_AFTER_CLEANUP=CLOSED` |

CONTROL на тех же бинарниках прошёл те же шаги без spare-согласования; полный пятиминутный срок
очистки измерялся в отдельном стенде, здесь дедлайн переведён ускоренно.

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; кандидат и принятые архивы ядер передавались локальным диском,
гостевые результаты снимались после остановки; VM выключена штатно, ошибок ввода-вывода нет. Переход
выполнялся на loopback-стенде, рабочие службы и рабочая конфигурация шлюза не участвовали. На хосте
выполнялась только закрепительная сверка исходников. Отклонение: архив sing-box 1.14.7 в локальном
кеше отсутствовал, он получен из официального выпуска и сверен по SHA-256 с принятым значением
(`f75e976e…`); архив Xray взят из локального принятого кеша (`b651f7e1…`). Шлюз используется только
для чтения: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба
`active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). Одноразовые копии и временные каталоги удалены; логи групп и JUnit сохранены локально.

## Вывод

Переход на настоящих процессах воспроизведён: после согласования Xray автоматическая подготовка
поколения на одном запасном мосте проходит, применяется через API при том же процессе Xray, старый
поток blue удерживается до штатной очистки и передаёт данные, новый поток через green работает, после
очистки blue снимается и green остаётся рабочим. CONTROL подтверждает, что прежний путь на тех же
бинарниках не изменился. Рабочий запуск с реальными мостами остаётся в согласованном окне.
