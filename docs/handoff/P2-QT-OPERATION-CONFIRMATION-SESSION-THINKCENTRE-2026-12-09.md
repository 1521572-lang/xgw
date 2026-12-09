# ThinkCentre · P2 · подтверждение операций в сеансе Qt

На `227319ba` принято объединение запросов проверки выпусков ядер. Прошла 231 проверка, четыре системных сценария пропущены по условиям VM, проверка настоящего Xray исключена по ТЗ. Подтверждены один опрос при повторных запросах, снятие занятости после успеха или ошибки и отдельный опрос по новому запросу. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/98446aca9ba4122a3cf9dad4c6898f9f9e4f6cbf/docs/reports/2026-12-09T1919Z_p2-core-check-request-coalescing.md)

В разделе «Ещё» подтверждение относится к сеансу, в котором открыт диалог. При повторном входе старый диалог теряет силу, даже если локальная панель выдала тот же cookie. В действующем сеансе запрос обновления или возврата отправляется после подтверждения выбранной версии.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-qt-operation-confirmation-session-2026-12-09-2984590a` |
| Кандидат | `2984590a903a4d605b1733ed5f5ae99e4df93e89` |
| Родитель и предок бандла | `ef26d725b856788f857f43b0afc834023ff46eab` |
| Ветка бандла | `refs/heads/test/p2-qt-operation-confirmation-session-20261209` |
| SHA-256 бандла | `3466e27c59bfcdd515068e02c2324a7fbaf757e1d42753e857c17ebf0431e764` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и Python с pytest, PyQt6 и QtSvg. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY`. Qt запускается в режиме `offscreen`, панель отвечает локальной фикстурой.

~~~bash
#!/usr/bin/env bash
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
parent=ef26d725b856788f857f43b0afc834023ff46eab
candidate=2984590a903a4d605b1733ed5f5ae99e4df93e89
ref=refs/heads/test/p2-qt-operation-confirmation-session-20261209
card=docs/handoff/P2-QT-OPERATION-CONFIRMATION-SESSION-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-qt-operation-confirmation-session.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-qt-operation-confirmation-session.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 3466e27c59bfcdd515068e02c2324a7fbaf757e1d42753e857c17ebf0431e764 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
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

## B. Подтверждение и повтор после входа

Выполните все фазы и сохраните первую ошибку. Для Python используются отдельные временные каталоги и отчёты JUnit.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        QT_QPA_PLATFORM=offscreen timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
if QT_QPA_PLATFORM=offscreen "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 600s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
phase GUI 240s tests/test_gui_model.py tests/test_gui_poll.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
~~~

- `QT`. Откройте подтверждение обновления, затем возврата версии. В каждом случае смените сеанс во время диалога, дождитесь свежего состояния и завершите старое подтверждение. До нового подтверждения ожидается ноль POST. С новым подтверждением ожидается один POST с прежним именем операции и выбранной версией.
- `QT`. Подтвердите отказ от команды при отмене диалога и при устаревшем состоянии, обычную отправку команд раздела «Ещё» и игнорирование ответа прежнего сеанса. Если Qt недоступен, укажите `QT=NOT_RUN` и продолжите доступные фазы. Для приёмки нужен успешный прогон Qt.
- `GUI` и `PANEL`. Сверьте опрос состояния, обработку отказов сеанса и контракты HTTP со штатными фикстурами, включая запросы прежнего клиента.

Оформите один обезличенный отчёт `<UTC>_p2-qt-operation-confirmation-session.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
