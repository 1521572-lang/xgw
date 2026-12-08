# ThinkCentre · P2 · список серверов FreePool в панели

На `43f30a9c` прошли 16 проверок Web, 26 проверок Qt, 93 проверки HTTP и сверка CLI. Новый кандидат касается `/api/pool`. Список привязан к режиму, региону и времени текущей сводки. После смены режима или региона старые строки убираются. При задержанном ответе актуальный запрос ждёт освобождения текущего. Сводка без `computed_at` тоже позволяет загрузить список. [Отчёт повторного чтения трафика](https://github.com/1521572-lang/xgw/blob/f2b34aaf5a1cbcfe09cb37b960c68947d960fbf2/docs/reports/2026-12-08T0338Z_p2-traffic-client-retry.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-pool-list-selection-2026-12-08-e470fb5d` |
| Кандидат | `e470fb5d9c882e5503930dee215f995b00e8f333` |
| Родитель и предок бандла | `95b3ee510015228eb7f53e90f352cce258b03827` |
| Ветка бандла | `refs/heads/test/p2-pool-list-selection-20261208` |
| SHA-256 бандла | `ebe8c7b5d2cc881b56cef91471d65aad7f84164435fda1e7ee0216b5dc3c0027` |

## A. Закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя, Node.js 18+ и абсолютный `TEST_PY` с pytest, `PyQt6.QtWidgets` и `PyQt6.QtSvg`. Укажите полный `TASK_SHA` из ссылки на карточку. Web исполняется с тестовыми ответами. Qt использует `offscreen` и демонстрационную панель на loopback. Каталоги и конфигурация синтетические.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=95b3ee510015228eb7f53e90f352cce258b03827
candidate=e470fb5d9c882e5503930dee215f995b00e8f333
ref=refs/heads/test/p2-pool-list-selection-20261208
card=docs/handoff/P2-POOL-LIST-SELECTION-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-pool-list-selection.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-pool-list.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ebe8c7b5d2cc881b56cef91471d65aad7f84164435fda1e7ee0216b5dc3c0027 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Web, Qt и HTTP

В той же оболочке прогоните три фазы. После ошибки продолжайте остальные фазы и сохраните первый сбой.

~~~bash
export PYTHONPATH="$PWD/src" QT_QPA_PLATFORM=offscreen
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
pytest_phase() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml "$work/$label.xml" "$@"
}
if command -v node >/dev/null && [[ $(node -p "process.versions.node.split('.')[0]") -ge 18 ]]; then
    node --version
    phase WEB 60s node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs
else
    printf 'WEB=NOT_RUN node_18_required\n'
fi
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    pytest_phase QT 420s tests/test_gui_qt.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
pytest_phase HTTP 420s tests/test_panel.py tests/test_panel_read_http.py tests/test_usage.py \
    tests/test_freepool_traffic.py::test_panel_rows_tell_why_a_pool_server_is_not_admitted
~~~

- `WEB`. Проверьте задержанный ответ после смены режима и региона при неизменном `computed_at`. После переключения отображается только новый список. Ответ неправильного региона пропускается, повтор идёт при следующем опросе. После отключения список пуст, даже если пришёл старый ответ. Таймаут выпускает повторный запрос. Контракты трафика повторяются в этом же наборе.
- `QT`. Проверьте смену региона EU → US во время запроса к демонстрационной панели со сводкой без `computed_at`. До прихода нового ответа список пуст, выбранный текст поиска сохраняется. После ответа список относится к US, следующий опрос той же сводки использует этот результат.
- `HTTP`. Проверьте GET без сессии, авторизованные GET и HEAD с прежней формой данных, безопасное представление причин допуска с синтетическими строками. Повторите базовые контракты панели и отчёта о трафике.

Опубликуйте один обезличенный отчёт `<UTC>_p2-pool-list-selection.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `WEB`, `QT` и `HTTP`, версии среды, числа тестов и первую ошибку. Журналы и каталоги оставьте в закрытой VM. При недоступной фазе укажите причину и результаты доступных фаз.
