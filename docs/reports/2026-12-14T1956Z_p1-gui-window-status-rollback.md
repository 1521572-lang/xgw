# ThinkCentre · P1 · Откат окна GUI при некорректном снимке статуса

Проверка регрессии в помощнике рабочего окна пакета `77877ecd`: синтаксически корректный JSON с
неожиданным типом целого снимка или секций `xray`/`capture` мог приводить к `AttributeError` уже
после замены файлов. Новый помощник использует проверенное чтение снимка и передаёт такой случай в
штатную обработку `XGW_STATUS_UNREADY`; применение проверено на файловой фикстуре. Итог — **`PASS`**:
`BASELINE` воспроизводит `AttributeError`, `TARGET` — 4 из 4 целевых проверок, `WINDOW_CONTRACTS` 23/23,
`SNAPSHOT` 17/17, входная точка архива принимает прежние байты пакета (635 файлов). Рабочий шлюз в
прогоне не участвовал; рабочее окно ждёт свежего `HEALTHY` и согласования владельцем.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-status-rollback-2026-12-14-44ac3e01` |
| SHA ТЗ (коммит публикации карточки) | `cf6c54168d46c98358d645c1445a28068fe46507` |
| Последний отчёт очереди | `cca6f0003b84d398ce4a999e30a1b749a8bcfad0` — предок ТЗ |
| Кандидат, помощник окна | `44ac3e01d2259f1ba81ac36baebfc071d9ef0dca` |
| Родитель и предок бандла | `48377dc895c5ed650b521e1982e05662298877df` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-77877ecd-20261214` — `list-heads` = кандидат |
| SHA-256 бандла | `b48d1697ede626db1730a623acb3c8cf4a2a78cc20aec091be2de8c79c4d6f4e` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 window.tar | `0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb` — сверен на хосте и в госте |
| Исходник принятого пакета | `77877ecde63c46392c739c0f8c4e80df4706f88a`; SHA-256 `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3, pytest 8.4.2; гость — Ubuntu 24.04.5, ядро `6.8.0-155-generic`, без сетевого адаптера (`boot_id` `7e6566d8-371b-440d-8050-b745405ffe1a`) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` и Linux-архив сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BASELINE` | **PASS (дефект воспроизведён)** | код 1: `test_failed_control_restores_exact_installed_code[malformed_status]` — `AttributeError` в `docs/helpers/proton_code_live.py:57`; 1 failed, 16 deselected |
| `TARGET` | **PASS** | 4 passed, 13 deselected: `test_failed_control_restores_exact_installed_code[malformed_status]`, `test_healthy_status_rejects_non_object_sections[root|xray|capture]` |
| `WINDOW_CONTRACTS` | **PASS** | 23 passed, 0 skipped (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 17 passed, 0 skipped (`tests/test_install_code_runtime.py`) |
| `ARCHIVE` | **PASS** | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — входная точка приняла прежние байты пакета, 635 файлов совпадают с исходником поставки |

## Откат файловой фикстуры

Целевые проверки `TARGET` подтверждают требуемый исход на повреждённой фикстуре: вместо
`AttributeError` снимок передаётся в штатную обработку `XGW_STATUS_UNREADY`, при этом выполняется
`ROLLBACK=PASS` — восстанавливаются исходные байты и исходная метка времени, а отклонённое дерево
сохраняется отдельной копией. Отдельных печатных маркеров эти тесты не выводят, поэтому исход
подтверждается прохождением всех четырёх целевых случаев; прежние сценарии отката и чтения снимка
проверены группами `WINDOW_CONTRACTS` и `SNAPSHOT`.

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; архивы передавались локальным диском, гостевые результаты
снимались после остановки; VM выключена штатно, ошибок ввода-вывода нет. Применение выполнялось на
файловой фикстуре во временном каталоге; рабочий шлюз оставался вне прогона. На хосте выполнялась
только закрепительная сверка исходников. Шлюз не менялся: SHA-256 `/etc/xgw/config.toml` и
`/etc/xgw/panel.json` те же, что до проверки; служба `active`, `MainPID=2154`, `NRestarts=0`,
`InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`, `NRestarts=0`). Одноразовые копии и
временные каталоги удалены.

## Вывод

Регрессия устранена: некорректный снимок статуса больше не приводит к `AttributeError` после замены
файлов, а попадает в `XGW_STATUS_UNREADY` с полным откатом на исходные байты и метку времени и
сохранением отклонённого дерева; все целевые и прежние проверки помощника зелёные, входная точка
архива принимает прежние байты пакета. Настоящее рабочее окно ждёт свежего `HEALTHY` (сейчас
`DEGRADED`) и согласования владельцем.
