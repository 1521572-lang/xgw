# ThinkCentre · P1 · Свежесть снимка перед рабочим окном GUI

Проверка исправления порядка чтения времени в команде проверки снимка: демон может записать новый снимок
между началом команды и чтением файла, и прежняя команда сравнивала его со временем, снятым до чтения,
ошибочно сообщая о несвежести. Кандидат сверяет время после чтения и добавляет поле
`snapshot_time_state` (`fresh`, `expired`, `future`, `missing`, `invalid`); прежние причины отказа,
порог 180 с и требование `HEALTHY` сохранены. Итог — **`PASS` на модели**: `BASELINE` воспроизводит
ошибочную `XGW_SNAPSHOT_NOT_FRESH`, на кандидате `SNAPSHOT` 19/19 и `SNAPSHOT_WORKTREE` 24/24,
`WINDOW_CONTRACTS` 26/26, входная точка архива принимает `362c25dd` (635 файлов). На хосте три чтения с
паузой 2 с дали `snapshot_time_state=fresh` и причину только `XGW_GATEWAY_NOT_HEALTHY`; прежняя
несвежесть не повторилась. Проход сохраняет `APPLY=SKIPPED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-snapshot-clock-2026-12-15-7013d984` |
| SHA ТЗ (коммит публикации карточки) | `e6af9f8ffd9c083977e5b22470987fbc6b625a23` |
| Последний отчёт очереди | `11e7aa7c82311cefcddeb9ee68edee4c1ceb779e` — предок ТЗ |
| Помощник и исходник window.tar | `7013d9845e83416bad6e5cfe3f58944b6d2f9b85`; родитель `3a412532…` — совпал (`candidate^`) |
| Рабочая ветка с тем же исправлением | `89c5a4898e7f4294c169bea135e1fdc2d6cbfa57`; её родитель `62e7a2e4…`; изменённые файлы те же (`install_code_runtime.py`, `test_install_code_runtime.py`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-362c25dd-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `72e4a5009ad14c25e5dbebce5fb139b90d0f121586c6a3be9c0d58eb840b5f64` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 window.tar | `b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6` — сверен на хосте и в госте |
| Исходник принятого пакета | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609`; SHA-256 `018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3, pytest 8.4.2; гость — Ubuntu 24.04.5, ядро `6.8.0-155-generic`, без сетевого адаптера (`boot_id` `dfd909df-9420-4108-8245-7f8beea432d1`) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/install_code_runtime.py`, `tests/test_install_code_runtime.py` — и у кандидата, и у рабочей ветки; `window.tar` (`b5284aab…`) и Linux-архив (`018a1a49…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BASELINE` | **PASS (дефект воспроизведён)** | код 1: `test_gui_snapshot_cli_reads_clock_after_loading_status` — `AssertionError` со `reasons=['XGW_SNAPSHOT_NOT_FRESH']` и `assert 1 == 0` |
| `SNAPSHOT` | **PASS** | 19 passed, 0 skipped — новый сценарий даёт `ready=true` и возраст 1 с; прежние отказы для устаревшего, будущего и некорректного времени сохранены |
| `SNAPSHOT_WORKTREE` | **PASS** | 24 passed, 0 skipped — рабочая ветка с тем же исправлением (включая проверки `gui-snapshot` и `rotation-snapshot`) |
| `WINDOW_CONTRACTS` | **PASS** | 26 passed, 0 skipped |
| `ARCHIVE` | **PASS** | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — `proton_code_live.unpack_release` принимает `362c25dd`, 635 файлов совпадают с исходником пакета |
| `SNAPSHOT_HOST` | **наблюдение** | 3 чтения `gui-snapshot` с паузой 2 с: код 1, `snapshot_time_state=fresh`, причина только `XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`; несвежесть не повторилась |
| `APPLY` | **SKIPPED** | по условиям карточки; для окна нужны свежий `HEALTHY` и согласование владельцем |

## Модель и наблюдение на хосте

На модели подтверждено: при опережающем обновлении снимка старая команда ошибочно сообщала
`XGW_SNAPSHOT_NOT_FRESH`, исправленная — читает время после загрузки и сообщает `ready=true`, возраст
1 с, `snapshot_time_state=fresh`; устаревшее, будущее и некорректное время по-прежнему дают отказы,
порог 180 с и требование `HEALTHY` не изменены; та же проверка проходит на рабочей ветке через
`gui-snapshot` и `rotation-snapshot`.

| Чтение хоста | Код | `snapshot_time_state` | Возраст, с | Состояние | Причины |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | `fresh` | 2,4 | `DEGRADED` | `XGW_GATEWAY_NOT_HEALTHY` |
| 2 | 1 | `fresh` | 5,3 | `DEGRADED` | `XGW_GATEWAY_NOT_HEALTHY` |
| 3 | 1 | `fresh` | 3,6 | `DEGRADED` | `XGW_GATEWAY_NOT_HEALTHY` |

Участники: `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=48` из `74`. В
предыдущем отчёте (`11e7aa7c`, около 23:20 UTC) снимок давал `XGW_SNAPSHOT_NOT_FRESH` и
`snapshot_age_s=null`; в нынешнем проходе (около 23:45 UTC) три чтения с паузой 2 с показали
`fresh` — прежняя несвежесть не воспроизвелась. Сопоставление по времени наблюдения: оба случая —
`DEGRADED` (2 из 5 участников), а различие по свежести в нынешних чтениях не повторилось; связь
прошлого случая с порядком чтения на хосте не доказана и на модели подтверждена как исправленная.

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; архивы передавались локальным диском, гостевые результаты
снимались после остановки; VM выключена штатно, ошибок ввода-вывода нет. На хосте выполнялись только
чтения из временной распаковки сверенного `window.tar`; установка, остановка демона и перезапуск Xray
не выполнялись. Шлюз не менялся: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до
проверки; служба `active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий
(`MainPID=1791`, `NRestarts=0`). Одноразовые копии и временные каталоги удалены.

## Вывод

Порядок чтения времени исправлен: на модели кандидат больше не путает опережающее обновление снимка с
несвежестью и возвращает `ready=true`/возраст 1 с, сохраняя прежние отказы, порог 180 с и требование
`HEALTHY`; рабочая ветка с тем же исправлением проходит свои проверки; архив `362c25dd` принимается
входной точкой (635 файлов). На хосте три чтения дали `snapshot_time_state=fresh` и отказ только по
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`); прежняя несвежесть не повторилась. Установка отложена
(`APPLY=SKIPPED`) до свежего `HEALTHY` и согласования владельцем.
