# ThinkCentre · P2 · календарные границы отчёта о трафике

Общий отчёт `xgw traffic` и `/api/traffic` должен показывать расход до текущего локального дня включительно. До изменения запрос к SQLite ограничивал период только снизу. Расход с будущей датой мог попасть во все три периода панели. Кандидат задаёт обе границы в общем чтении снимка. Тестовые записи следующего дня остаются в базе и входят в отчёт, когда наступает их день.

Поставка Proton завершила отдельную приёмку на `032eecd6`. Проверяйте этот кандидат для P2 в одноразовой Ubuntu 24.04 amd64 от обычного пользователя. [Отчёт Proton R6](https://github.com/1521572-lang/xgw/blob/a8f28e2903aaa05b730f773f8115710dcc9b7dce/docs/reports/2026-12-11T1935Z_p1-proton-integration-r6.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-traffic-window-2026-12-11-b8b89104` |
| Кандидат | `b8b89104056a0b630cee1fed9a01ccdc022a9905` |
| Родитель и предок бандла | `3e038acde853d375857b18ebde1aedfea920714d` |
| Ссылка внутри бандла | `refs/heads/test/p2-traffic-window-20261211` |
| SHA-256 бандла | `21642bfdbc837c9f6fab764d43f1e03b6e1be5664231757c1674923124db0a4b` |

## A. Закрепление

В клоне с репозиторием XGW задайте `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` существующего окружения CI. Совпадение SHA и контрольной суммы обязательно до запуска тестов.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest}" = /* && -x "$TEST_PY" ]]
code=b8b89104056a0b630cee1fed9a01ccdc022a9905
parent=3e038acde853d375857b18ebde1aedfea920714d
ref=refs/heads/test/p2-traffic-window-20261211
card=docs/handoff/P2-TRAFFIC-WINDOW-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-window.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-traffic-window.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 21642bfdbc837c9f6fab764d43f1e03b6e1be5664231757c1674923124db0a4b \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. SQLite, CLI, панель и Qt

Запустите три фазы независимо. Проверьте согласованность квот при конкурентной записи, чтение старой базы, периоды 1, 7 и 30 дней и отсутствие записи в базу. На следующий локальный день проверьте появление ранее исключённого расхода. В Qt проверьте смену периода и повтор чтения после ошибки панели.

~~~bash
cd "$work/source"
check() {
    local phase=$1
    shift
    if env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 5s 12m "$TEST_PY" -u -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --junitxml="$work/$phase.xml" "$@" >"$work/$phase.log" 2>&1; then
        printf '%s=PASS\n' "$phase"
    else
        printf '%s=FAIL RC=%s\n' "$phase" "$?"
    fi
}
check STORE tests/test_store.py tests/test_usage.py
check PANEL_CLI tests/test_panel.py tests/test_cli_commands.py
check QT tests/test_gui_qt.py::test_traffic_discards_a_late_reply_after_period_changes \
    tests/test_gui_qt.py::test_traffic_retries_the_selected_period_after_a_panel_error
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `STORE`, `PANEL_CLI`, `QT`, уникальные счётчики и причины пропусков. Подтвердите неизменность файла базы, совпадение CLI и панели и возвращение строки после смены дня. При любом сбое приложите короткую обезличенную трассировку. Проверка выполняется только на тестовых данных.
