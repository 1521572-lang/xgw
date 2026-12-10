# ThinkCentre · P2 · повтор выбора ядра сервера

Кандидат `ea72860d` добавляет признак `Outcome.changed` в `actions.set_core` и учёт этого исхода
в панели: повтор уже сохранённого выбора ядра возвращает прежний успешный ответ «уже», но больше не
пишет событие и не будит демон (`_wake(notify=bool(outcome.changed))`), а первое чтение настроек после
внешнего выбора обновляет их и не создаёт эффектов. Сам продуктовый замысел соответствует карточке,
однако **собственные новые проверки кандидата падают детерминированно**: три новых теста используют
`with Store(...) as store:`, а класс `Store` в дереве кандидата не поддерживает протокол контекстного
менеджера — `TypeError: 'Store' object does not support the context manager protocol`. Итог: `PIN` —
PASS, `FOCUSED`/`PANEL`/`APP` — **FAIL**, `CLI`/`MANAGED` — PASS. Вердикт: **FAIL** (нужен R2).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-core-selection-repeat-2026-12-10-ea72860d` |
| SHA ТЗ (коммит публикации) | `0ff9adc711ad3a2c67d4d2bbe74cc0a751de2a07` |
| Кандидат | `ea72860d42e708ccebda809eebb75405a470d7cd` |
| Родитель и предок бандла | `d5b55e399ca242ec7247fab80def92f468937ae9` |
| Ветка бандла | `refs/heads/test/p2-core-selection-repeat-20261210` |
| SHA-256 бандла | `394adf44294bbd601594bc4dad915473247a489c942c8a4c09814722ef74b56c` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU 8.2.2 с KVM |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python **3.12.3**, pytest **8.4.2**, Node **18.19.1**, Qt **6.4.2 (PyQt6 6.6.1)** |
| Время UTC | 14:12Z — 14:17Z (один чистый гость) |
| Режим | одноразовая VM (cloud-init, последовательная консоль, результаты через отдельный диск); локальные HTTP-фикстуры панели и приложения; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `d5b55e39…`); кандидат и родитель совпали |
| `FOCUSED` | **FAIL** | **3 failed** / 0 passed / 0 skipped, 181 deselected по `-k`, `RC=1`, 16,4 с |
| `PANEL` | **FAIL** | 138 passed / **2 failed** / 0 skipped, `RC=1`, 152,1 с |
| `APP` | **FAIL** | 43 passed / **1 failed** / 0 skipped, 1 deselected по `-k`, `RC=1`, 52,6 с |
| `CLI` | **PASS** | 2 passed / 0 failed / 0 skipped, 70 deselected по `-k`, `RC=0`, 11,1 с |
| `MANAGED` | **PASS** | 31 passed / 0 failed / 0 skipped, `RC=0`, 22,0 с |

По фазам выполнено **220** тестов; три проверки `FOCUSED` повторяются в `PANEL` (2) и `APP` (1),
поэтому уникальных — **217**: **214 passed / 3 failed** / 0 errors / 0 skipped. Средовых пропусков
нет; прочие исключения — намеренные отборы `-k` из карточки (181 + 70 + 1 = 252 deselected).

## Первая ошибка

```
tests/test_panel.py:2033: in test_server_core_repeat_refreshes_a_saved_cli_choice_without_waking
    with Store(rig.paths.db_file) as store:
E   TypeError: 'Store' object does not support the context manager protocol
```

Падают все три новые проверки кандидата одной и той же ошибкой:

- `tests/test_panel.py:2033` — `test_server_core_repeat_refreshes_a_saved_cli_choice_without_waking`;
- `tests/test_panel.py:2061` — `test_server_core_can_retry_after_unreadable_saved_settings`;
- `tests/test_appapi.py:425` — `test_phone_core_repeat_leaves_no_event_and_does_not_wake`.

## Разбор

- Кандидат меняет 4 файла: `src/xgw/actions.py` (+7/−3), `src/xgw/watch/panel.py` (+9/−7),
  `tests/test_panel.py` (+45), `tests/test_appapi.py` (+19).
- Новые тесты трижды используют `with Store(<db>) as store:`, но в `src/xgw/store.py` класса `Store`
  нет ни `__enter__`, ни `__exit__` (только `__init__`/`close`); файл `store.py` кандидат не менял,
  и в родителе `d5b55e39` он такой же. То есть новые проверки опираются на API, которого в дереве нет.
- Детерминированность подтверждена: в гостевом прогоне падают 3/3 целевых теста, а на хосте
  (`.venv`, тот же исходник кандидата) повтор того же отбора даёт `3 failed, 181 deselected` с той же
  `TypeError` (лог: `hostcheck/repro/host-repro.log`).
- Продуктовые правки (`Outcome.changed`, отсутствие события и пробуждения при повторе) импортируются
  и работают: `PANEL` 138/138 остальных, `APP` 43/43 остальных, `CLI` 2/2, `MANAGED` 31/31 — но сами
  целевые сценарии из-за падения фикстуры остаются непроверенными.

## Что нужно для приёмки (R2)

1. Либо реализовать контекстный менеджер у `Store` (`__enter__`/`__exit__` с закрытием соединения) в
   `src/xgw/store.py` и включить это изменение в бандл, либо
2. Переписать новые тесты без `with Store(...)` — через `try/finally` с явным `store.close()`,
3. и повторно прогнать `FOCUSED`, `PANEL` и `APP` (остальные фазы — без изменений).

Файл настроек кандидат при этой ошибке не портит: падение происходит до записи (проверки читают
`Store` в тесте, а не в продукте).

## Отклонения и замечания

- Один прогон, чистый гость; перезапуск не потребовался — ошибка детерминированная.
- `FOCUSED`, `APP` и `CLI` выполнялись по фильтрам карточки (181 / 1 / 70 deselected) — предусмотрено
  карточкой; при подсчёте уникальных проверок учтены повторы `FOCUSED` в `PANEL` и `APP`.
- Проверка приложения с настоящим Xray исключена командой карточки (`not
  test_phone_config_passes_live_xray_test`).
- Все ответы панели и приложения подменялись локальными HTTP-фикстурами; настройки писались во
  временные каталоги.
- Гость развёрнут из подготовленного базового образа Ubuntu 24.04.5; фазы выполнялись в одноразовом
  overlay-диске с чистым репозиторием.

## Границы

- Установленный шлюз в прогоне не участвовал.
- Коды входа, cookies, адреса серверов и сырые сетевые журналы остались внутри гостя.

## Итог

**FAIL.** `PIN` — PASS; `CLI` и `MANAGED` — PASS, но `FOCUSED` (`RC=1`, 3 failed), `PANEL` (`RC=1`,
2 failed / 138 passed) и `APP` (`RC=1`, 1 failed / 43 passed): все три новые проверки кандидата
детерминированно падают с `TypeError: 'Store' object does not support the context manager protocol`.
Кандидат `ea72860d42e708ccebda809eebb75405a470d7cd` на родителе
`d5b55e399ca242ec7247fab80def92f468937ae9` не проходит собственные проверки — требуется R2.
