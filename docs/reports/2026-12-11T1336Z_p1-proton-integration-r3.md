# ThinkCentre · P1 · стабилизация Unit and Qt для Proton

Кандидат R3 закрыл заявленные точки: `FOCUSED_1..3` на снимке `33c25f11` — **PASS** (пять ранее
упавших узлов, два контроля фоновой сборки и весь `test_background_build_helper.py` под
`umask 0002`), тест памяти профилей на исходнике R2 (`BASELINE_PROFILE`) — **FAIL**, как и ожидалось.
Полный Unit and Qt, однако, **не завершился**: на 90 % набора произошёл **SIGSEGV** в Qt-узле
`tests/test_vpn_ui_window.py::test_sidebar_action_labels_fit_at_default_and_minimum_width`
(`apply_theme`, 89 живых потоков), `junit.xml`/`coverage.xml` не сформированы; до падения в журнале
**3507 PASSED и 4 FAILED**. Все пять «проблемных» узлов при точечном повторе в том же госте проходят
и на R3, и на R2, то есть падения полного набора — нестабильность/утечка потоков под нагрузкой, а не
дефект снимка. Вердикт: **FAIL** по `UNIT_QT`; `PIN`, `TREE`, `BASELINE_PROFILE`, `FOCUSED_1..3` — в
порядке.

| Поле | Значение |
| --- | --- |
| ID | `p1-proton-integration-r3-2026-12-11-33c25f11` |
| SHA ТЗ (коммит публикации) | `29990ec7bf31a24635dcc918a8e959813dec36f3` |
| Кандидат проверки | `33c25f11de2aebbbf9910a1d59b52c0b264461c3` |
| Родитель кандидата | `6475582c5a22f9b550f04a9b1831b0bb9f9404ec` — совпал |
| Снимок проверки R2 | `91d124058cb23239de38b104aca62a5c8031fd5d` — предок кандидата |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива (R1) | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |
| Гость | Ubuntu 24.04.5 LTS, amd64, 4 vCPU/6 ГиБ; Python **3.12.3**, pytest **8.4.2**, coverage **7.10.7**, PyQt **6.4.2** / Qt **6.4.2** |
| Длительность полного набора | ~89 мин до SIGSEGV (лимит 180 мин не исчерпан) |
| Время UTC | 11:45Z — 13:19Z (гость), точечные повторы — 13:20Z — 13:30Z |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; `git rev-parse "$code^"` = `6475582c…`; предки `91d12405` и `1914cda3` в истории; diff поставки (без `docs/**`,`tests/**`) — пусто |
| `TREE` | **PASS** | изменённые `tests`-файлы ровно `tests/test_daemon.py`, `tests/test_notify_page.py`, `tests/test_path_diversity.py`, `tests/test_profile_memory.py` — совпало со списком карточки |
| `BASELINE_PROFILE` | **FAIL (ожидаемо)** | тест памяти профилей на снимке R2 `91d12405` — `RC=1` (прежнее падение на жёстко заданной позиции `LADDER` сохраняется) |
| `FOCUSED_1` | **PASS** | 5 узлов + 2 контроля фоновой сборки + весь `tests/test_background_build_helper.py`, `umask 0002`; JUnit: 8 проверок файла, все успешны |
| `FOCUSED_2` | **PASS** | то же, повтор 2 |
| `FOCUSED_3` | **PASS** | то же, повтор 3 |
| `UNIT_QT` | **FAIL (RC=139)** | SIGSEGV на 90 % полного набора; `junit.xml` и `coverage.xml` не сформированы («No data to report», «JUnit or coverage XML is missing»); до падения 3507 PASSED / 4 FAILED |

## Падение полного набора

```
tests/test_vpn_ui_window.py::test_sidebar_action_labels_fit_at_default_and_minimum_width
Fatal Python error: Segmentation fault

Current thread (main):
  vpn_ui/views/main_window.py:258 apply_theme
  vpn_ui/xgw/window.py:52 apply_theme
  vpn_ui/views/main_window.py:195 __init__
  tests/test_vpn_ui_window.py:161 test_sidebar_action_labels_fit_at_default_and_minimum_width
```

К моменту падения в процессе было **89 потоков**; среди них незавершённые `socket.accept` из
`tests/test_speed.py:36` — похоже на утёкшие потоки предыдущих тестов и исчерпание ресурсов
Qt/offscreen в длинном прогоне под coverage. Четыре падения до краха:

- `tests/test_daemon.py::test_disabled_server_leaves_the_core_without_asking_subscriptions_again`
- `tests/test_daemon.py::test_switched_capture_is_reported_as_turned_on_not_as_lost_rules`
- `tests/test_daemon.py::test_dead_high_member_is_replaced_by_a_medium_spare`
- `tests/test_fragment.py::test_spare_that_answers_only_with_fragmenting_gets_it_and_keeps_it`

## Точечные повторы в том же госте

| Узел | R3 `33c25f11` | R2 `91d12405` |
| --- | --- | --- |
| `test_sidebar_action_labels_fit_at_default_and_minimum_width` (краш-узел) | **3/3 PASS** | **2/2 PASS** |
| `test_disabled_server_leaves_the_core_without_asking_subscriptions_again` | PASS | PASS |
| `test_switched_capture_is_reported_as_turned_on_not_as_lost_rules` | PASS | PASS |
| `test_dead_high_member_is_replaced_by_a_medium_spare` | PASS | PASS |
| `test_spare_that_answers_only_with_fragmenting_gets_it_and_keeps_it` | PASS | PASS |

То есть все падения полного набора не воспроизводятся изолированно ни на R3, ни на R2 — источник —
нестабильность длинного общего прогона (утечка потоков `test_speed`, Qt offscreen), а не изменение
кандидата. Покрытие измерить не удалось: `coverage.xml` не записан из-за SIGSEGV.

## Отклонения и замечания

- `UNIT_QT` завершился не таймаутом, а SIGSEGV — итоговые счётчики JUnit и покрытие отсутствуют;
  приведены только наблюдавшиеся до краха 3507 PASSED / 4 FAILED и точный узел падения.
- Сравнительные повторы выполнены в том же госте после перезагрузки (рабочий каталог `/var/tmp`
  сохранился), на R3 (`source`) и R2 (`baseline`) с одинаковым окружением.
- Поставка и рабочий шлюз не изменялись; сборка/переустановка не выполнялись.

## Итог

**FAIL.** `PIN`, `TREE`, `BASELINE_PROFILE` (ожидаемый FAIL на R2), `FOCUSED_1..3` — PASS: кандидат
`33c25f11` действительно стабилизирует пять заявленных узлов и сохраняет прежнее поведение на R2.
`UNIT_QT` — **FAIL (RC=139)**: полный набор упал с SIGSEGV на 90 % на
`test_sidebar_action_labels_fit_at_default_and_minimum_width` (89 потоков, утёкшие `socket.accept` из
`test_speed.py`), до краха 3507 PASSED / 4 FAILED, JUnit и coverage не сформированы. Все пять
проблемных узлов при точечном повторе проходят на R3 и R2 — для PASS нужно устранить нестабильность
полного прогона (изоляция Qt-групп/потоков `test_speed`, повторные попытки), затем повторить набор.
