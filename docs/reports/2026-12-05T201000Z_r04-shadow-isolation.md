# ThinkCentre · R-04 · изоляция теневого Xray

Ручной прогон по заданию R-04 на ThinkCentre: сначала непривилегированные фазы, затем
привилегированная фаза с systemd в новом сетевом пространстве имён. Закрепление прошло
(`PIN=PASS`), но **контракты R-04 не прошли**: во всех четырёх вариантах
`test_root_probe_uses_an_isolated_unit_and_cleans_credentials` — `AttributeError: module
'xgw.watch.shadow' has no attribute 'os'`, потому что `src/xgw/watch/shadow.py` использует
`os.geteuid()`, но не импортирует `os`. Тот же дефект обрывает обе живые фазы до проверок
изоляции: `LIVE_USER` и `LIVE_SYSTEMD` падают с `NameError: name 'os' is not defined` в
`src/xgw/watch/shadow.py:187`, поэтому UID/GID, capabilities, `NoNewPrivs`, недоступность
конфига постороннему UID и рост счётчика метки не проверены. Рабочий юнит `xgw-xray.service`
использовался только для чтения: поля до и после фазы C совпали (`HOST_FIELDS=MATCH`).

| Поле | Значение |
| --- | --- |
| ID | `p0-r04-shadow-isolation-2026-12-05-9dc129e1` |
| SHA ТЗ (коммит публикации) | `88b774cf0d291653d6a68911956b47216c6d9690` |
| Кандидат | `9dc129e15040cfcb8206643060a03905d0e9e316` |
| Принятый родитель R-32 | `718ac29df1d8f1e6fa343e48c4f54daed55e33c9` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка внутри бандла | `refs/heads/test/r04-shadow-isolation-20261205` |
| SHA-256 бандла | `40633dad94f12a04d4589f7b4ba04acc8949c6394216db9bc0a995e5b9b9df9f` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; pytest 9.1.1 (venv) |
| Ядро / systemd | `7.0.0-44-generic` / systemd 255 (255.4-1ubuntu8.19) |
| Xray | `26.11.9` (`676eaf6`, go 1.27.3, linux/amd64) — проверенный установленный бинарник |
| Время UTC | 2026-12-05T20:02Z — 20:08Z |
| Режим | ручной прогон (подписанная очередь/диспетчер не задействованы); полные логи, JUnit, PID, пути и временные имена unit сохранены локально |
| Задействовано | непривилегированные тесты; отдельное сетевое пространство имён (`unshare --net`), приватная таблица nft внутри него, одноразовый каталог под `/run`; штатный Xray — только чтение полей |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `CONTRACTS` | **FAIL** — 4 failed / 79 passed / 1 skipped |
| `LIVE_USER` | **FAIL** — `NameError: name 'os' is not defined` (`shadow.py:187`) |
| `LIVE_SYSTEMD` | **FAIL** — тот же `NameError` до проверок изоляции; счётчик метки и права конфига не проверены |
| `HOST_FIELDS` | **MATCH** (поля `xgw-xray.service` до и после фазы C совпали) |

## A. Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `git show <TASK>:docs/handoff/artifacts/xgw-r04-shadow-isolation.bundle` | получен |
| SHA-256 бандла | **совпал** (`40633dad…`) |
| `bundle verify` | **PASS** (требуется известный предок `ef0ef9da…`) |
| `fetch` из бандла `refs/heads/test/r04-shadow-isolation-20261205` | **PASS** |
| Кандидат | `9dc129e1…` — **совпал** |
| Родитель кандидата | `718ac29d…` — **совпал** |
| Извлечение дерева | **PASS** (`git archive` → отдельный каталог) |

Подписанная карточка/подписант недоступны, поэтому проверка подписи штатным диспетчером не
выполнялась; прогон ручной.

## B. Контракты и непривилегированный Xray (`CONTRACTS`)

Команда фазы B: `pytest` на `tests/test_shadow.py::test_root_probe_uses_an_isolated_unit_and_cleans_credentials`, `tests/test_tspu.py`, `tests/test_freepool_cancel.py`, `tests/test_desync_jobs.py`
(непривилегированный пользователь, JUnit сохранён локально).

| Показатель | Значение |
| --- | --- |
| Всего случаев | 84 |
| passed | **79** |
| failed | **4** |
| errors | **0** |
| skipped | **1** |
| Длительность | 113.61 с |

Первая ошибка: `AttributeError: module 'xgw.watch.shadow' has no attribute 'os'`
(`tests/test_shadow.py:68`, тест подменяет `shadow.os.geteuid`). Падают все четыре варианта
`test_root_probe_uses_an_isolated_unit_and_cleans_credentials` — `ok`, `start_failed`,
`cancelled`, `stop_failed`; вместе с ними не проверены запуск через `systemd-run`, отказ
запуска, отмена, ошибка остановки и права временного каталога. Причина — в
`src/xgw/watch/shadow.py` используется `os.geteuid()` (строка 187), но модуль `os` не
импортирован. Регрессии `test_tspu.py`, `test_freepool_cancel.py`, `test_desync_jobs.py`
прошли.

Пропуск: `test_cancelled_download_stops_real_loopback_socket[xray]` —
«`XGW_TEST_FREEPOOL_XRAY` is required for the installed-core check» (проверка установленного
ядра не входит в критерии R-04).

## C. Отдельный Xray (`LIVE_USER`)

Проверенный бинарник Xray доступен (`26.11.9`), тест запускался от обычного пользователя.

| Проверка | Результат |
| --- | --- |
| Старт отдельного процесса Xray | **не выполнен** — `NameError: name 'os' is not defined` в `src/xgw/watch/shadow.py:187` |
| Тело loopback-ответа | не проверено |
| Очистка временного конфига | не проверена (исключение до запуска процесса) |

Ошибка возникает в `probe()` на выборе ветки `_isolated_core`/`_direct_core` ещё до запуска
Xray, поэтому ни тело ответа, ни очистка временного каталога в этой фазе не подтверждены.

## D. Изолированная служба и метка сокета (`LIVE_SYSTEMD`)

Фаза выполнялась в отдельном сетевом пространстве имён: `unshare --net`, поднят `lo`,
проверенный бинарник скопирован в одноразовый каталог под `/run`, приватная таблица
`inet xgw_test_shadow` создана только внутри этого пространства имён. Штатный юнит в фазе не
изменялся.

| Проверка | Результат |
| --- | --- |
| Отдельное сетевое пространство имён | **да** (проверка теста пройдена) |
| Приватная таблица nft | **создана** в пространстве имён |
| Запуск юнита `systemd-run` с `DynamicUser`, `NoNewPrivileges`, `CapabilityBoundingSet=CAP_NET_RAW`, `AmbientCapabilities=CAP_NET_RAW` | **не выполнен** — тест остановился раньше, на `NameError: name 'os' is not defined` (`src/xgw/watch/shadow.py:187`) |
| Ненулевые UID/GID, только `CAP_NET_RAW` в Effective/Permitted/Bounding/Ambient, `NoNewPrivs=1` | не проверены |
| Недоступность конфига постороннему UID (`nobody`) | не проверена |
| Рост счётчика пакетов с ожидаемой меткой | не проверен |
| Завершение временного процесса и удаление конфига | не проверены |

Одноразовый каталог под `/run` удалён (`trap`), временных юнитов не создавалось, приватная
таблица nft уничтожена вместе с пространством имён.

## E. Поля рабочего юнита (`HOST_FIELDS`)

`systemctl show xgw-xray.service -p ActiveState -p SubState -p MainPID -p InvocationID`
снят до и после фазы C, значения сохранены локально.

| Проверка | Результат |
| --- | --- |
| Совпадение полей до/после | **MATCH** (4/4) |
| Состояние службы | `active` / `running`, без перезапуска |
| Изменения рабочего Xray | **нет** |

## F. Первая ошибка и пропущенные шаги

| Поле | Значение |
| --- | --- |
| Первая ошибка | `AttributeError: module 'xgw.watch.shadow' has no attribute 'os'` (контракты); `NameError: name 'os' is not defined` в `src/xgw/watch/shadow.py:187` (живые фазы) |
| Причина | в `shadow.py` используется `os.geteuid()`, импорт `os` отсутствует |
| Пропущенные шаги | проверки изоляции в `LIVE_USER` и `LIVE_SYSTEMD` не достигнуты; остальные шаги выполнены |
| `BLOCKED`-предпосылки | нет (Xray, systemd, sudo `unshare --net`, nft — доступны) |

## Итог

Закрепление кандидата `9dc129e1` (родитель `718ac29d`, бандл `40633dad…`) прошло:
**`PIN=PASS`**. R-04 **не подтверждён**: `CONTRACTS=FAIL` — 4 failed / 79 passed / 1 skipped,
первая ошибка `AttributeError: module 'xgw.watch.shadow' has no attribute 'os'`
(`tests/test_shadow.py:68`); причина — `src/xgw/watch/shadow.py` использует `os.geteuid()`
без `import os` (строка 187). **`LIVE_USER=FAIL`** и **`LIVE_SYSTEMD=FAIL`** — те же
`NameError`, поэтому изоляция процесса (UID/GID, capabilities, `NoNewPrivs`, недоступность
конфига постороннему UID, рост счётчика метки) не проверена. **`HOST_FIELDS=MATCH`** —
рабочий юнит `xgw-xray.service` не изменялся, приватные правила nft существовали только в
отдельном пространстве имён и уничтожены вместе с ним. Кандидат требует исправления импорта
и повторного прогона фаз B–C.
