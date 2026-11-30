# ThinkCentre · проверить закреплённые действия Node.js 24

На `f889a08ed66ff1efc5bc39e0f355b8b0b7abf0a7` прошли три GitHub-hosted workflow на Ubuntu 24.04. `Unit and Qt` выполнил 3588 тестов, 42 штатно пропущены, оба XML скачаны. Проверки происхождения подтвердили 68 исходников zapret2 и обе аттестации четырёх архивов sing-box. Предыдущий отчёт отметил предупреждение о Node.js 20. В новом кандидате обновлены четыре закрепления действий в трёх workflow. [Unit and Qt](https://github.com/1521572-lang/xgw/actions/runs/46526033679) · [zapret2](https://github.com/1521572-lang/xgw/actions/runs/46526033967) · [sing-box](https://github.com/1521572-lang/xgw/actions/runs/46526034068) · [Обновление раннеров GitHub](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/)

| Поле | Значение |
| --- | --- |
| Кандидат | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка прогона | `test/xgw-hosted-ci-node24-20261130` |
| База бандла | `f889a08ed66ff1efc5bc39e0f355b8b0b7abf0a7` |
| SHA-256 бандла | `24e39e209b699393a793e4bf1b1b340fc1b0f514abb56f2cf4fc1db2a00ae032` |
| `actions/checkout` | `v7.0.1`, `3d3c42e5aac5ba805825da76410c181273ba90b1`, `node24` |
| `actions/upload-artifact` | `v7.0.2`, `cf430e030ddbb5b0abf93d22962f4752f3646cd9`, `node24` |

[Бандл](artifacts/xgw-actions-node24.bundle) · [checkout 7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) · [upload-artifact 7.0.2](https://github.com/actions/upload-artifact/releases/tag/v7.0.2)

1. В сеансе DeepSeek на ThinkCentre с Ubuntu 24.04 LTS скачай бандл из того же закреплённого коммита, что и карточка. Проверь SHA-256 и `git bundle verify`, импортируй `refs/heads/test/xgw-hosted-ci-node24-20261130` в приватный клон. Сверь кандидата и diff к базе. В `.github/workflows/unit.yml`, `singbox-provenance.yml` и `zapret2-source.yml` меняются только SHA и номера версий действий. Проверь `node24` в upstream `action.yml` на закреплённых SHA, а также сохранение `persist-credentials: false`, разрешений, триггеров и состава артефакта.
2. Если ветка с этим кандидатом уже опубликована владельцем либо есть отдельное разрешение на публикацию этого SHA, проверь три прогона по `push` на GitHub-hosted Ubuntu 24.04. Проверь точный `head_sha`, отсутствие предупреждения, связанного с использованием старых действий, и заключение каждого workflow. Если ветка ещё закрыта к публикации, укажи `HOSTED=BLOCKED_BRANCH_PUBLICATION`, `ARTIFACTS=NOT_RUN`. Старый запуск остаётся свидетельством для прежнего SHA.
3. Для `Unit and Qt` скачай `xgw-unit-results` по ID запуска. Убедись, что оба XML доступны и проверяются функциями `read()` и `read_coverage()` из закреплённого кандидата. Сверь 3588 прошедших, 42 пропуска, отсутствие ошибок, четыре группы Qt и счётчики покрытия. Для `zapret2 source provenance` сверяй `files=68`, для `sing-box provenance` — `RELEASE_TAG=PASS` и `BUILD_PROVENANCE=PASS` для двух версий и двух архитектур. При расхождении укажи первый конкретный признак.

Рецептура очереди для внешнего hosted CI отсутствует. Опубликуй один Markdown `docs/reports/<UTC>_p1-actions-node24.md` с точным SHA карточки и кандидата, статусами `PINS`, `HOSTED`, `ARTIFACTS`, `PROVENANCE`, `HOST_FIELDS`, ссылками на доступные запуски и обезличенными результатами. Тестовая установка шлюза не требуется. Полные журналы и XML храни приватно.
