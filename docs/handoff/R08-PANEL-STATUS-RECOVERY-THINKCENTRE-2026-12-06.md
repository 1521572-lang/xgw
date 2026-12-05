# ThinkCentre · R-08 · восстановление читателя статуса панели

DeepSeek Harness выполняет один непривилегированный проход на ThinkCentre с Ubuntu 24.04 LTS. Проверки поднимают временный читатель статуса и локальное HTTP-реле с синтетическими данными. Для Unix-сокетов используются отдельные временные каталоги.

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r08-panel-status-recovery-2026-12-06-a319f30b` |
| Кандидат | `a319f30bc4c6c4fcb788fc8bad5b76b4c8c29bf6` |
| Родитель | `0c6f69a9b0ae945e65da5b38ef45fd5fe531aa2e` |
| Ветка бандла | `refs/heads/test/r08-panel-status-recovery-20261206` |
| SHA-256 бандла | `bd0eaea709eb451bd214c540c5e780fb8c6eae3ab82fcca8024cf8dbb8c6a8fa` |

[Бандл кандидата](./artifacts/xgw-r08-panel-status-recovery.bundle)

## Закрепление

Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на это ТЗ и `TEST_PY` как абсолютный путь к Python с pytest и тестовыми зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r08.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r08-panel-status-recovery.bundle" >"$work/code.bundle"
printf '%s  %s\n' bd0eaea709eb451bd214c540c5e780fb8c6eae3ab82fcca8024cf8dbb8c6a8fa \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r08-panel-status-recovery-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = a319f30bc4c6c4fcb788fc8bad5b76b4c8c29bf6
test "$(git -C "$work/git" rev-parse "$sha^")" = 0c6f69a9b0ae945e65da5b38ef45fd5fe531aa2e
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## Приёмка

~~~bash
cd "$work/source"
PYTHONPATH="$work/source/src" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v --tb=short --basetemp "$work/pt" --junitxml "$work/results.xml" \
    tests/test_panel_ipc.py tests/test_panel_read_http.py tests/test_zapret2_status_reader.py
~~~

| Фаза | Критерий |
|---|---|
| `RETRY_BACKOFF` | `test_status_runtime_caps_retries_and_resets_after_readiness` проверяет интервалы 0,5 → 1 → 2 → 4 → 8 → 8 секунд и сброс до 0,5 секунды после готовности. |
| `BUSY_SOCKET` | `test_status_runtime_recovers_after_a_busy_listener_is_released` сохраняет inode занятого сокета. До готовности читатель возвращает `unavailable`. |
| `RECOVERED_STATUS` | Тот же тест освобождает сокет и подтверждает возврат ожидаемого статуса через Unix IPC с одноразовым билетом. |
| `STOP_DURING_WAIT` | `test_status_runtime_close_interrupts_retry_wait_and_preserves_a_file` подтверждает завершение потока при остановке во время ожидания и сохранение постороннего файла. |
| `SOCKET_CONTRACTS` | Остальные тесты сверяют обработку устаревшего сокета, проверку локального клиента, изоляцию HTTP-реле и выдачу статуса через CLI. |

## Отчёт

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_r08-panel-status-recovery.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла, ОС, архитектуру, `PIN` и исход каждой фазы. Укажите число прошедших тестов, пропуски, блокировки и первую обезличенную ошибку. Временные пути и полный XML остаются на машине.

ТЗ выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру проверки восстановления читателя на временных Unix-сокетах.
