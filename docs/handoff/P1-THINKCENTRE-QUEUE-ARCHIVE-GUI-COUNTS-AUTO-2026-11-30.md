# ThinkCentre · автоматическая публикация счётчиков Qt

Адаптер `d7250852` установлен. На приватном прогоне ThinkCentre подтвердил четыре счётчика Qt и их совпадение с JUnit. Теперь нужно проверить доставку этих чисел в публичный JSON очереди и совместимость прежней фазы watchdog. [Отчёт подключения](https://github.com/1521572-lang/xgw/blob/fa2591abd98bf96429ad7fc0d4bb4549af91c142/docs/reports/2026-11-30T213642Z_p1-queue-archive-gui-evidence.md)

| Поле | Значение |
| --- | --- |
| Задание | `p1-queue-archive-gui-counts-2026-11-30-f889a08e` |
| Кандидат | `f889a08ed66ff1efc5bc39e0f355b8b0b7abf0a7` |
| Рецептура и режим | `xgw-acceptance-v1`, `isolated` |
| План | `[{"type":"archive-gui"},{"type":"pytest","group":"watchdog"}]` |
| Лимит задания | 600 с |
| SHA-256 адаптера | `62b4a981538f24b4448d5e847e51a02fad49f54e2e40322d681db84c4d39c0b6` |
| SHA-256 бандла | `6817825fca8299799516a743ad24d6960c1acc3c39eac5475ac8557dc0328310` |

Используется закреплённый бандл R3 с тем же SHA кандидата. [Бандл](https://github.com/1521572-lang/xgw/blob/d2b52c0047b4fc7e39766132d547eaa7d0b2fd3b/docs/handoff/artifacts/xgw-queue-archive-gui-r3.bundle)

1. Дождись естественного запуска новой подписанной карточки на ThinkCentre с Ubuntu 24.04 LTS. Штатная очередь проверяет подпись, SHA карточки и бандла. Рабочие службы используются только для чтения контрольных полей.
2. Сверь автоматическую пару `docs/reports/p1-queue-archive-gui-counts-2026-11-30-f889a08e.json` и соседний Markdown в одном коммите. В JSON нужны `schema=1`, совпадающие ID и кандидат, `01-archive-gui.rc=0`, `02-pytest-watchdog.rc=0` и `HOST_FIELDS.match=true`. В `01-archive-gui.passed_by_group` должны быть ровно четыре поля с целыми значениями `test_gui_qt=21`, `test_vpn_ui_sidebar=12`, `test_vpn_ui_window=3`, `test_vpn_ui_map_visibility=1`. Фаза watchdog сохраняет обычный код и длительность. Markdown должен показать обе фактические фазы.
3. Подтверди дедупликацию по ближайшему следующему тику. Если автоматическая пара не подтверждает итог отдельного критерия, допустим дополнительный Markdown с тем же ID и точным SHA. При любом исходе сохрани наблюдаемые коды и обезличенный блокер. Архив, JUnit и полный журнал остаются приватными.
