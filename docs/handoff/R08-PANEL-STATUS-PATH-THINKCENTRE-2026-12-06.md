# ThinkCentre · R-08 · восстановление после потери пути сокета статуса

DeepSeek Harness выполняет один непривилегированный проход на ThinkCentre с Ubuntu 24.04 LTS. На временных Unix-сокетах проверьте восстановление читателя, если путь исчезает после готовности слушателя или заменяется обычным файлом. Состояние передаётся через локальный IPC с синтетическими данными.

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r08-panel-status-path-2026-12-06-62036bec` |
| Кандидат | `62036bec9a551de3fde268e1abe6265bf30e3cfe` |
| Родитель | `7575f4259d4f722af06ba1ec64ec21830482f03f` |
| Ветка бандла | `refs/heads/test/r08-panel-status-path-r12-20261206` |
| SHA-256 бандла | `9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f` |

[Бандл кандидата](./artifacts/xgw-r08-panel-status-path.bundle)

## Закрепление

Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на ТЗ и `TEST_PY` как абсолютный путь к Python с pytest и тестовыми зависимостями XGW.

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
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r08-panel-status-path.bundle" >"$work/code.bundle"
printf '%s  %s\n' 9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r08-panel-status-path-r12-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 62036bec9a551de3fde268e1abe6265bf30e3cfe
test "$(git -C "$work/git" rev-parse "$sha^")" = 7575f4259d4f722af06ba1ec64ec21830482f03f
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
| `PATH_MISSING` | Вариант `[False]` теста `test_status_runtime_rebinds_after_losing_the_bound_path` удаляет имя временного сокета после готовности. Читатель возобновляет работу и отдаёт ожидаемый статус через вновь привязанный сокет. |
| `PATH_REPLACED` | Вариант `[True]` того же теста подставляет обычный файл в тестовом каталоге. Читатель оставляет содержимое файла на месте, восстанавливает выдачу статуса после освобождения пути и при остановке удаляет только свой новый сокет. |
| `STATUS_REGRESSION` | Остальные 26 тестов повторяют приёмку R-08, включая интервалы повторов, занятый сокет, завершение во время ожидания, HTTP-реле и CLI. |

## Отчёт

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_r08-panel-status-path.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла, ОС, архитектуру, исходы `PIN` и каждой фазы, число прошедших тестов, пропуски, блокировки и первую обезличенную ошибку. Временные пути и полный XML сохраняются на машине.

ТЗ выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру проверки восстановления читателя на временных Unix-сокетах.
