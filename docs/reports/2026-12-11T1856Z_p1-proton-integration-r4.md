# ThinkCentre · P1 · изоляция Qt в полном CI Proton

Изоляция Qt-модулей сработала: полный набор **завершился без SIGSEGV**, все пять Qt-модулей прошли в
отдельных процессах, сформированы шесть JUnit-групп, общий `junit.xml` (4592 кейса) и `coverage.xml`.
Итог набора — **4526 passed / 1 failed / 65 skipped**, покрытие строк **87,70 %**, ветвей **82,07 %**.
Единственное падение — `tests/test_daemon.py::test_device_server_is_applied_at_once`
(`ValueError: not enough values to unpack`, пустой `second.applied`) — при точечном повторе на хосте
проходит **3/3 на кандидате** и **2/2 на снимке R3**, то есть флак по времени под нагрузкой, а не
дефект снимка. `PIN`, `TREE`, `COLLECTION` (4592 узла, совпадение) и `FOCUSED` — PASS. Вердикт:
**FAIL** по `UNIT_QT` (одно падение), но авария Qt устранена.

| Поле | Значение |
| --- | --- |
| ID | `p1-proton-integration-r4-2026-12-11-2cb0add6` |
| SHA ТЗ (коммит публикации) | `e97c48d5cf752f005c77fde9d946142f7ff4ba7a` |
| Кандидат проверки | `2cb0add6d8ded87579c98f53aa8f545b1013c083` |
| Родитель кандидата | `9faeaafead099492ed6c5911c8e80fadb9b85c35` — совпал |
| Снимок проверки R3 | `33c25f11de2aebbbf9910a1d59b52c0b264461c3` — предок кандидата |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива (R1) | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |
| Гость | Ubuntu 24.04.5 LTS, amd64, 4 vCPU/6 ГиБ; Python **3.12.3**, pytest **8.4.2**, coverage **7.10.7**, PyQt **6.4.2** / Qt **6.4.2** |
| Длительность полного набора | **~99 мин** (в лимите 180 мин), без аварий |
| Время UTC | 17:05Z — 18:51Z (гость), повторы узла на хосте — 18:54Z |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; `git rev-parse "$code^"` = `9faeaafe…`; предки `33c25f11` и `1914cda3`; diff поставки (без `docs/**`,`tests/**`,`.github/workflows/unit.yml`) — пусто |
| `TREE` | **PASS** | изменённые файлы: `.github/workflows/unit.yml`, `tests/run_unit_ci.sh`, `tests/test_daemon.py`, `tests/test_fragment.py`, `tests/test_speed.py`, `tests/test_vpn_ui_window.py` — совпало с карточкой |
| `COLLECTION` | **PASS** | `pytest --collect-only --ignore=tests/stand tests` (4592 nodeid) vs объединение группы `unit` + 5 Qt-модулей — списки идентичны (`cmp`), **NODES=4592** |
| `FOCUSED` | **PASS** | `test_speed.py` + `test_vpn_ui_window.py` + 4 ранее упавших узла одним прогоном — PASS (включая проверку, что поток серверов скорости убран) |
| `CI_SUITE=unit` | **FAIL (RC=1)** | 4527 проверок: **4461 passed / 1 failed / 65 skipped** — единственное падение `test_device_server_is_applied_at_once` |
| `CI_SUITE=test_gui_poll` | **PASS (RC=0)** | 4 passed |
| `CI_SUITE=test_gui_qt` | **PASS (RC=0)** | 41 passed |
| `CI_SUITE=test_vpn_ui_map_visibility` | **PASS (RC=0)** | 1 passed |
| `CI_SUITE=test_vpn_ui_sidebar` | **PASS (RC=0)** | 12 passed |
| `CI_SUITE=test_vpn_ui_window` | **PASS (RC=0)** | 7 passed (в т.ч. ранее падавший `test_sidebar_action_labels_fit_at_default_and_minimum_width`) |
| `UNIT_QT` | **FAIL (RC=1)** | общий `junit.xml`: **4592 кейса = 4526 passed / 1 failed / 65 skipped / 0 errors**; сумма групп 4527+4+41+1+12+7 = 4592 — совпала; покрытие строк **87,70 %**, ветвей **82,07 %** |

## Единственное падение

```
tests/test_daemon.py::test_device_server_is_applied_at_once
tests/test_daemon.py:2658: in test_device_server_is_applied_at_once
    ((config, urgent),) = second.applied
E   ValueError: not enough values to unpack (expected 1, got 0)
```

Журнал показывает, что тест выполняется под нагрузкой общего прогона с coverage; при изолированном
повторе на хосте (pytest 8.4.2, системный PyQt6) узел проходит **3/3 на кандидате** и **2/2 на снимке
R3 `33c25f11`** — это флак по времени (ожидание записи `applied`), а не изменение R4. Кандидат при
этом исправил именно четыре ранее падавших узла, заставив их ждать сборку; этот узел в список
исправлений не входил.

## Что подтверждено сверх счёта

- **SIGSEGV устранён**: в R3 полный набор падал на 90 % в `test_vpn_ui_window`; теперь каждый Qt-модуль
  идёт отдельным процессом (6 групп), аварий нет, все Qt-группы зелёные (65 проверок).
- **Потоки `test_speed` дожидаются уборки** — `FOCUSED` включает `test_speed.py` и проходит.
- Общий `junit.xml` и `coverage.xml` сформированы, число кейсов в общем файле совпало с суммой групп.

## Отклонения и замечания

- `UNIT_QT` формально FAIL из-за одного флак-узла; рекомендация — добавить в
  `test_device_server_is_applied_at_once` то же ожидание сборки, что и в исправленных четырёх тестах
  (или повтор узла в общем прогоне), после чего полный PASS достижим.
- Сборка, переустановка и рабочий шлюз не затрагивались; бандл не требовался, деревья получены из Git.
- XML и полные журналы (шесть `junit-*.xml`, `junit.xml`, `coverage.xml`, `ci.log`) оставлены локально.

## Итог

**FAIL** (одно флак-падение из 4592). `PIN`, `TREE`, `COLLECTION` (4592), `FOCUSED` — PASS;
`CI_SUITE`: `unit` — RC=1 (1 failed), все пять Qt-модулей — RC=0 (65 проверок passed); общий
`junit.xml` — 4526 passed / 1 failed / 65 skipped, покрытие 87,70 % строк и 82,07 % ветвей. Авария Qt
(SIGSEGV) устранена изоляцией модулей; единственное падение — флак `test_device_server_is_applied_at_once`,
воспроизводимо проходящий на кандидате и на R3. После добавления ожидания в этот узел набор станет
полностью зелёным и будет готов к решению владельца по `main`.
