# ThinkCentre · R-32 · восстановление после прерванной пробы

DeepSeek Harness выполняет один изолированный прогон на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи. Проверка использует временные конфигурации и тестовый цикл демона. Для неё достаточно Python с pytest и локального полного клона XGW. Рабочие службы, сетевые правила и файлы шлюза в проверке не используются.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p0-r32-daemon-recovery-2026-12-05-718ac29d` |
| Кандидат | `718ac29df1d8f1e6fa343e48c4f54daed55e33c9` |
| Родитель | `50d9f91b24d4c885d418bfcb6f837adc57b8826d` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка внутри бандла | `refs/heads/test/r32-daemon-recovery-20261205` |
| SHA-256 бандла | `a21f7ca4de433263db4352efcbcf7fdcc6176956147f5b4cf892fbad8cd313f6` |

[Бандл кандидата](./artifacts/xgw-r32-daemon-recovery.bundle) · [Критерии R-32](https://github.com/1521572-lang/xgw/blob/29e8c5d1fbf34818b0252a31f253e1e3593e3000/docs/plans/ROADMAP.md)

## A. Закрепление

Возьмите SHA коммита публикации из ссылки на это задание или из подписанной карточки. С ним прочитайте ТЗ и бандл. В полном клоне выполните команды ниже, подставив SHA публикации в `TASK_SHA`, а путь к проверенному Python с pytest в `TEST_PY`. При доступной подписанной карточке проверьте подпись штатным диспетчером и сверьте хэши ТЗ и бандла до извлечения.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r32.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r32-daemon-recovery.bundle" >"$work/code.bundle"
printf '%s  %s\n' a21f7ca4de433263db4352efcbcf7fdcc6176956147f5b4cf892fbad8cd313f6 \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r32-daemon-recovery-20261205
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 718ac29df1d8f1e6fa343e48c4f54daed55e33c9
test "$(git -C "$work/git" rev-parse "$sha^")" = 50d9f91b24d4c885d418bfcb6f837adc57b8826d
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Восстановление и регрессии

Из `$work/source` запустите `bash tests/run_daemon_contracts.sh "$TEST_PY" "$work/rounds"`. Рецептура `xgw-acceptance-v1` выполняет тот же набор фазой `daemon-contracts` после проверки подписанной карточки. Оба прогона сохраняют отдельные выходы и JUnit. Для каждой фазы запишите фактический исход и только обезличенные счётчики.

| Фаза | Условие PASS |
| --- | --- |
| `PIN` | SHA ТЗ, SHA-256 бандла, кандидат и его родитель сверены |
| `HEADLESS_RECOVERY` | Тесты `test_daemon_recovers_interrupted_job_without_panel` для `False` прошли в состояниях `queued`, `running`, `restoring`. Исход `interrupted`, `restore=pass`, исходная политика восстановлена |
| `PANEL_START_FAILURE` | Те же три состояния для `True`, запуск панели получает отказ порта, а цикл демона восстанавливает политику |
| `RELOAD_OWNERSHIP` | Смена конфигурации оставляет одного владельца задания. Панель при новом подключении получает тот же объект |
| `POLICY_CONFLICT` | Тест `test_recovery_keeps_an_independent_policy_change` показывает сохранение независимого изменения и `restore=unconfirmed` |
| `RESTART_IDEMPOTENCE` | Тест `test_recovery_after_restore_commit_is_idempotent` подтверждает завершение прерванного отката и сохранение уже завершённой записи при повторном входе |
| `CONTRACTS` | Два прогона завершены с кодом 0. Укажите число passed, failed, skipped и errors для каждого |

## C. Публикация результата

При любом исходе опубликуйте обезличенный результат в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, версию ОС, сводный исход, статусы фаз, первую ошибку без приватных данных и пропущенные фазы. Используйте `BLOCKED` для недоступной предпосылки и `NOT_RUN` для пропущенного шага. Сохраните полные логи и JUnit локально.

Для прогона через подписанную очередь штатный публикатор сохраняет пару `<id>.json` и `<id>.md`, JSON по схеме 1 с `job_id`, `candidate`, `status` и `phases`. Если карточка ещё отсутствует, предусмотрен ручной прогон с одним отчётом `<UTC>_r32-daemon-recovery.md` с тем же закреплённым SHA кандидата.
