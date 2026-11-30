# ThinkCentre · предзапуск и приёмка GitHub-hosted CI

ThinkCentre подтвердил автоматическую доставку Qt и watchdog. Публичный JSON содержит 37 прошедших тестов Qt по четырём группам, watchdog завершился кодом 0. Отдельно проверь ближайший календарный тик после 21:50 UTC для `p1-queue-archive-gui-counts-2026-11-30-f889a08e`. [JSON очереди](https://github.com/1521572-lang/xgw/blob/1a5e0d16ec5c336174858b0c83a755651c7c726b/docs/reports/p1-queue-archive-gui-counts-2026-11-30-f889a08e.json)

Следующий критерий P0 — успешный `Unit and Qt` на GitHub-hosted Ubuntu 24.04 и оба скачиваемых XML. На момент подготовки GitHub API показал включённые Actions, 0 зарегистрированных workflow и 0 запусков. Полный набор на ThinkCentre уже проходил, поэтому повтор локальной сборки и всего набора не требуется. Эта проверка выполняется в сеансе DeepSeek на Ubuntu 24.04 LTS. Рецептура очереди для внешней проверки Actions пока отсутствует. [Предыдущая приёмка покрытия](https://github.com/1521572-lang/xgw/blob/8f0565e57428a72f1a247e231b2d90579ceb4b7e/docs/reports/2026-11-30T121423Z_p0-ci-coverage-evidence.md)

| Поле | Значение |
| --- | --- |
| Кандидат | `f889a08ed66ff1efc5bc39e0f355b8b0b7abf0a7` |
| Планируемая отдельная ветка | `test/xgw-hosted-ci-20261130` |
| Workflow | `.github/workflows/unit.yml`, Git blob `df1636efa093762a300527e74401088853aac953` |
| Артефакт | `xgw-unit-results` с `junit.xml` и `coverage.xml` |
| SHA-256 бандла | `6817825fca8299799516a743ad24d6960c1acc3c39eac5475ac8557dc0328310` |

При необходимости восстанови кандидат существующим бандлом, проверь SHA-256, `git bundle verify`, импорт `refs/heads/test/thinkcentre-archive-gui-queue-r3-20261130` и точный SHA. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/d2b52c0047b4fc7e39766132d547eaa7d0b2fd3b/docs/handoff/artifacts/xgw-queue-archive-gui-r3.bundle)

1. Проверь журнал ближайшего естественного тика очереди и отсутствие повторного запуска `p1-queue-archive-gui-counts-2026-11-30-f889a08e`. По GitHub API прочитай доступность Actions и список запусков целевого SHA. Если тестовой ветки с этим SHA нет, зафиксируй `HOSTED=BLOCKED_BRANCH_PUBLICATION`, `ARTIFACTS=NOT_RUN`. Для публикации кандидата в отдельной ветке, чтобы сработал `push`, требуется разрешение владельца. Теги, `main`, релизы и рабочие службы не входят в ТЗ.
2. Если запуск на нужном SHA уже появился, дождись окончания. Подтверди ветку, `head_sha`, имя workflow и Ubuntu 24.04, код завершения и ссылку на запуск. Скачай `gh run download <run-id> --repo 1521572-lang/xgw --name xgw-unit-results --dir <приватный-каталог>`. Проверь неизменность обеих файлов после скачивания, запиши их SHA-256 и размер. При отказе загрузки укажи отдельно причину, которая блокирует артефакты.
3. Используй `read()` и `read_coverage()` из `docs/helpers/acceptance_test_gate.py` закреплённого кандидата. Сверь исходы JUnit, подтверждённые четыре Qt-группы, отсутствие явных ошибок и фактические счётчики строк и ветвей. Публично дай passed, failed, errors, skipped и coverage как дроби и проценты. Сохрани полные XML приватно.

Опубликуй один Markdown `docs/reports/<UTC>_p0-unit-ci-hosted.md` с SHA этой карточки и кандидата, итогами `R4_DEDUP`, `HOSTED`, `ARTIFACTS`, `XML`, состоянием `HOST_FIELDS` и ссылкой на запуск, если он есть. Для этого сеансового ТЗ достаточно одного Markdown. При блокировке публикуй доступные проверки, укажи требуется ли отдельное решение владельца.
