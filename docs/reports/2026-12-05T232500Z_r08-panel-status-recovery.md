# ThinkCentre · R-08 · восстановление читателя статуса панели

Один непривилегированный проход по заданию R-08: проверки поднимают временный читатель
статуса и локальное HTTP-реле с синтетическими данными, Unix-сокеты — в отдельных временных
каталогах. `PIN=PASS`: бандл из коммита публикации, SHA-256 совпал, кандидат `a319f30b` и
родитель `0c6f69a9` сверены, `bundle verify` прошёл. Приёмка — **26 passed / 0 failed /
0 errors / 0 skipped** за 3.86 с (JUnit сохранён локально). Все фазы **PASS**:
**`RETRY_BACKOFF`** — интервалы повторов `0,5 → 1 → 2 → 4 → 8 → 8` с и сброс до `0,5` с после
готовности; **`BUSY_SOCKET`** — inode занятого сокета сохраняется, до готовности читатель
возвращает `unavailable`; **`RECOVERED_STATUS`** — после освобождения сокета ожидаемый статус
возвращается через Unix IPC с одноразовым билетом; **`STOP_DURING_WAIT`** — остановка во время
ожидания завершает поток и сохраняет посторонний файл; **`SOCKET_CONTRACTS`** — остальные
22 теста (устаревший сокет, локальный клиент, изоляция HTTP-реле, выдача статуса через CLI).
Первой ошибки нет, пропусков и блокировок нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-r08-panel-status-recovery-2026-12-06-a319f30b` |
| SHA ТЗ (коммит публикации) | `d49533fcf111ab2c379be7a38dcabb87ff24dd7b` |
| Кандидат | `a319f30bc4c6c4fcb788fc8bad5b76b4c8c29bf6` |
| Родитель | `0c6f69a9b0ae945e65da5b38ef45fd5fe531aa2e` |
| Ветка бандла | `refs/heads/test/r08-panel-status-recovery-20261206` |
| SHA-256 бандла | `bd0eaea709eb451bd214c540c5e780fb8c6eae3ab82fcca8024cf8dbb8c6a8fa` |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; pytest 9.1.1 (venv) |
| Время UTC | 2026-12-05T23:22Z — 23:25Z |
| Режим | непривилегированный, временные каталоги и Unix-сокеты; временные пути и полный JUnit остаются на машине |
| Рабочие службы | вне задания, не изменялись |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `RETRY_BACKOFF` | **PASS** — `test_status_runtime_caps_retries_and_resets_after_readiness` |
| `BUSY_SOCKET` | **PASS** — `test_status_runtime_recovers_after_a_busy_listener_is_released` (inode занятого сокета сохранён, до готовности `unavailable`) |
| `RECOVERED_STATUS` | **PASS** — тот же тест: после освобождения сокета статус получен через Unix IPC с одноразовым билетом |
| `STOP_DURING_WAIT` | **PASS** — `test_status_runtime_close_interrupts_retry_wait_and_preserves_a_file` |
| `SOCKET_CONTRACTS` | **PASS** — остальные 22 теста |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `git fetch origin <TASK>` и `git show …xgw-r08-panel-status-recovery.bundle` | **PASS** |
| SHA-256 бандла | **совпал** (`bd0eaea7…`) |
| `bundle verify` | **PASS** (требуется известный предок `ef0ef9da…`) |
| `fetch` из бандла `refs/heads/test/r08-panel-status-recovery-20261206` | **PASS** |
| Кандидат | `a319f30b…` — **совпал** |
| Родитель кандидата | `0c6f69a9…` — **совпал** |
| Извлечение дерева | **PASS** (`git archive`) |

## Приёмка (`RETRY_BACKOFF`, `BUSY_SOCKET`, `RECOVERED_STATUS`, `STOP_DURING_WAIT`, `SOCKET_CONTRACTS`)

Команда: `pytest -v --tb=short` на `tests/test_panel_ipc.py`, `tests/test_panel_read_http.py`,
`tests/test_zapret2_status_reader.py` с отдельным `--basetemp` и JUnit.

| Показатель | Значение |
| --- | --- |
| Всего тестов | 26 |
| passed | **26** |
| failed / errors | **0 / 0** |
| skipped | **0** |
| Длительность | 3.86 с |
| Разбивка | `test_panel_ipc` 15/15, `test_panel_read_http` 1/1, `test_zapret2_status_reader` 10/10 |

| Критерий фазы | Тест | Результат |
| --- | --- | --- |
| `RETRY_BACKOFF` | `test_status_runtime_caps_retries_and_resets_after_readiness` | **PASSED** — интервалы `0,5 → 1 → 2 → 4 → 8 → 8` с, сброс до `0,5` с после готовности |
| `BUSY_SOCKET` | `test_status_runtime_recovers_after_a_busy_listener_is_released` | **PASSED** — inode занятого сокета сохранён; до готовности читатель отдаёт `unavailable` |
| `RECOVERED_STATUS` | тот же тест | **PASSED** — после освобождения сокета ожидаемый статус получен через Unix IPC с одноразовым билетом |
| `STOP_DURING_WAIT` | `test_status_runtime_close_interrupts_retry_wait_and_preserves_a_file` | **PASSED** — поток завершается при остановке во время ожидания, посторонний файл сохранён |
| `SOCKET_CONTRACTS` | остальные 22 теста | **PASSED** — устаревший сокет, проверка локального клиента, изоляция HTTP-реле, выдача статуса через CLI, ограниченная конкурентность и одноразовые билеты |

## Первая ошибка и пропуски

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** (0 failed, 0 errors) |
| Пропуски | **нет** |
| `BLOCKED` | не применялось: все зависимости и временные сокеты доступны |
| Открытые шаги | нет |

## Итог

Кандидат `a319f30b` (родитель `0c6f69a9`, бандл `bd0eaea7…`) закреплён, **`PIN=PASS`**.
Приёмка — **26 passed / 0 failed / 0 skipped** за 3.86 с: **`RETRY_BACKOFF=PASS`**
(0,5 → 1 → 2 → 4 → 8 → 8 с и сброс), **`BUSY_SOCKET=PASS`** (inode занятого сокета, до
готовности `unavailable`), **`RECOVERED_STATUS=PASS`** (статус через Unix IPC с одноразовым
билетом после освобождения сокета), **`STOP_DURING_WAIT=PASS`** (остановка во время ожидания
не мешает сохранению постороннего файла), **`SOCKET_CONTRACTS=PASS`**. Первой ошибки,
пропусков и блокировок нет; рабочие службы не задействованы.
