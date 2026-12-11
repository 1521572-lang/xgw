# ThinkCentre · P1 · повтор Unit and Qt для Proton

Полный Unit and Qt-набор на интеграционном снимке `c46a18c3` (кандидат проверки `91d12405`) **завершился
без таймаута**: 4592 проверки, **4522 passed / 5 failed / 65 skipped**, покрытие строк **87,67 %**,
ветвей **81,99 %**. Пять падений при точечном повторе: четыре проходят изолированно (нестабильность
под нагрузкой полного набора), одно — `tests/test_profile_memory.py::test_success_first_and_failure_last_cut_the_attempts`
(`assert (7 + 1) == 7`) — воспроизводится и на принятом снимке `c46a18c3`, то есть **предсуществующее**
и не связано с кандидатом R2. `PIN`, `TREE`, обе маски прав фикстуры (`BACKGROUND_UMASK_0077/0002`)
— PASS. Вердикт: **FAIL** по `UNIT_QT` (5 failed; одно падение детерминированное и не относится к
кандидату, четыре — флаки полного набора). Решение о слиянии в `main` — за владельцем.

| Поле | Значение |
| --- | --- |
| ID | `p1-proton-integration-r2-2026-12-11-91d12405` |
| SHA ТЗ (коммит публикации) | `aa89331d2b4aa06e08a4e5af85e5f3299ee769cf` |
| Кандидат проверки | `91d124058cb23239de38b104aca62a5c8031fd5d` |
| Родитель кандидата | `ba0cbd4aa07fad601f755e419f594dc6c64f594e` — совпал |
| Принятый снимок сборки | `c46a18c3e91b69a6e9ce0d2e14b04da4a6269dff` — предок кандидата |
| Исходник установленной поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива (из R1) | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |
| Гость | Ubuntu 24.04.5 LTS, amd64, 4 vCPU/6 ГиБ; Python **3.12.3**, pytest **8.4.2**, coverage **7.10.7**, PyQt **6.4.2** / Qt **6.4.2** |
| Длительность CI | **~117 мин** (в лимите карточки 180 мин), завершён с `junit.xml` и `coverage.xml` |
| Время UTC | 07:19Z — 07:54Z (гость), разбор и точечные повторы — до 11:19Z |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; `git rev-parse "$code^"` = `ba0cbd4a…`; предки `c46a18c3` и `1914cda3` в истории; diff поставки (без `docs/**`,`tests/**`) — пусто |
| `TREE` | **PASS** | список изменённых `tests`-файлов между `c46a18c3` и `91d12405` совпал с ожидаемым (`tests/run_unit_ci.sh`, `tests/test_background_build_helper.py`) |
| `BACKGROUND_UMASK_0077` | **PASS** | `tests/test_background_build_helper.py` при `umask 0077` — 1 passed |
| `BACKGROUND_UMASK_0002` | **PASS** | тот же файл при `umask 0002` — 1 passed |
| `UNIT_QT` | **FAIL (RC=1)** | полный `tests/run_unit_ci.sh`: **4592** проверки, **4522 passed / 5 failed / 65 skipped**, 0 errors; GUI-группы: `test_gui_qt` 41, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 12, `test_vpn_ui_window` 7 (все успешные); покрытие строк **87,67 %**, ветвей **81,99 %** |

Совпадение с предыдущим отчётом: дерево поставки `c46a18c3` по-прежнему совпадает с `1914cda3`, а SHA-256
принятого архива — `bd32e1d2…` (получен в R1 побайтным сравнением двух пересборок).

## Пять падений полного набора

| Узел | Точечный повтор (кандидат, гость) | Сравнение с `c46a18c3` (хост) |
| --- | --- | --- |
| `tests/test_daemon.py::test_new_config_is_applied_before_the_rules_when_capture_waits_for_it` | PASS | PASS на обоих деревьях |
| `tests/test_daemon.py::test_reserve_that_stops_answering_is_replaced_by_the_next_cheapest` | PASS | PASS на обоих деревьях |
| `tests/test_notify_page.py::test_page_shows_state_servers_and_devices_and_escapes_foreign_text` | PASS | PASS на обоих деревьях |
| `tests/test_path_diversity.py::test_replacement_says_why_in_status_and_events_without_addresses` | PASS | PASS на обоих деревьях |
| `tests/test_profile_memory.py::test_success_first_and_failure_last_cut_the_attempts` | **FAIL** | **FAIL** на кандидате и на принятом `c46a18c3` |

Точная ошибка детерминированного узла:

```
tests/test_profile_memory.py:40: in test_success_first_and_failure_last_cut_the_attempts
    assert LADDER.index(profiles.SB_FRAGMENT) + 1 == 7
E   AssertionError: assert (7 + 1) == 7
```

То есть проверка ожидает позицию `singbox:tls_fragment` = 6, фактически она 7 (порядок лестницы
профилей). Узел не менялся ни в R2-кандидате, ни в снимке; он падает на обоих деревьях в одинаковом
окружении — предсуществующее расхождение теста и порядка профилей, не связанное с интеграцией.

## Отклонения и замечания

- Точечный повтор на **принятом** дереве в том же госте не удался (`RC=4`, дерево не извлечено:
  рабочий каталог `work/source` — распакованный архив без `.git`, `git fetch` недоступен). Поэтому
  сравнение `c46a18c3` выполнено на хосте с теми же версиями pytest (**8.4.2**) и системным PyQt6
  (**6.6.1**; в госте 6.4.2), деревья извлечены `git archive` по SHA. Это указано как вспомогательная
  проверка; основной результат `UNIT_QT` — гостевой.
- Четыре из пяти падений полного набора при изолированном повторе проходят и в госте, и на хосте в
  обоих деревьях — характер нестабильности под нагрузкой/порядком полного прогона, а не дефект снимка.
- Сборка, переустановка и проверка на рабочем шлюзе не выполнялись; шлюз не изменялся.
- Артефакты (`junit.xml`, `coverage.xml`, `ci.log`, журналы масок прав и повторов узлов) оставлены
  локально.

## Итог

**FAIL.** `PIN`, `TREE`, `BACKGROUND_UMASK_0077`, `BACKGROUND_UMASK_0002` — PASS. `UNIT_QT` — **FAIL**
(RC=1): 4592 проверки, 4522 passed / 5 failed / 65 skipped, покрытие строк 87,67 % / ветвей 81,99 %,
GUI-группы 61 проверка — все успешны. Из пяти падений четыре проходят при изолированном повторе
(флаки под полной нагрузкой); одно (`test_profile_memory::test_success_first_and_failure_last_cut_the_attempts`,
`LADDER` позиция `singbox:tls_fragment`) воспроизводится и на принятом снимке `c46a18c3` — не связано с
кандидатом R2. Для полного PASS и решения владельца по `main` нужно устранить предсуществующее
расхождение лестницы профилей (или обновить ожидание теста) и стабилизировать четыре флаки-узла.
