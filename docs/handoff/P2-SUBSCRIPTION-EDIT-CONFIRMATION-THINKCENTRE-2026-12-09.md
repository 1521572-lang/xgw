# ThinkCentre · P2 · подтверждение сохранения настроек подписки

На `36b0ca12` принят черновик добавления подписки в веб-панели. Все 149 проверок прошли без пропусков. Подтверждены отдельное разрешение HTTP для текущего черновика, отмена через Esc и сохранение нового адреса при ответе на прежний запрос. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/6a22be5234891271b2773c7237ab8d0ef44363cb/docs/reports/2026-12-09T2021Z_p2-web-subscription-add-draft.md)

Изменения настроек подписки в веб-панели сохраняются только после команды «Сохранить» в текущем диалоге. В Qt подтверждение относится к сеансу, в котором открыт диалог. При повторном входе старый диалог теряет силу, даже если локальная панель выдала тот же cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-subscription-edit-confirmation-2026-12-09-b8a9da26` |
| Кандидат | `b8a9da264223cfaf73d8e0ee76605e43228d8c23` |
| Родитель и предок бандла | `b94c93336ae0cac9c926c372d573211b126091c2` |
| Ветка бандла | `refs/heads/test/p2-subscription-edit-confirmation-20261209` |
| SHA-256 бандла | `874bfb6e2216a3fb144af38c3e0d8bb2c92c0953d474165864e4c1ff55e9931e` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя, Node.js 18 или новее и Python с pytest, PyQt6 и QtSvg. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY`. Qt запускается в режиме `offscreen`, панель отвечает локальной фикстурой.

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
parent=b94c93336ae0cac9c926c372d573211b126091c2
candidate=b8a9da264223cfaf73d8e0ee76605e43228d8c23
ref=refs/heads/test/p2-subscription-edit-confirmation-20261209
card=docs/handoff/P2-SUBSCRIPTION-EDIT-CONFIRMATION-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-subscription-edit-confirmation.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-subscription-edit-confirmation.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 874bfb6e2216a3fb144af38c3e0d8bb2c92c0953d474165864e4c1ff55e9931e \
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

## B. Отмена, смена сеанса и сохранение

Выполните все фазы и сохраните первую ошибку. Для Python используются отдельные временные каталоги и отчёты JUnit.

~~~bash
web_rc=0
node --version
timeout -k 5s 120s node --test \
    tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
    >"$work/WEB.log" 2>&1 || web_rc=$?
cat "$work/WEB.log"
printf 'WEB RC=%s\n' "$web_rc"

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
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if QT_QPA_PLATFORM=offscreen "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s tests/test_gui_qt.py -k subscription
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `WEB`. Сохраните параметры подписки. Снова откройте редактор, измените User-Agent и закройте диалог через Esc. Сверьте один POST после кнопки «Сохранить» и отсутствие нового POST при отмене. Проверьте имя подписки, User-Agent, заголовок с двоеточием в значении и флаг разрешения HTTP.
- `QT`. Проверьте отмену диалога и смену сеанса с тем же cookie до подтверждения. В обоих случаях ожидается ноль POST. Сохранение из вновь открытого актуального диалога должно отправить один запрос `subscription/edit` с теми же полями. Если Qt недоступен, укажите `QT=NOT_RUN` и продолжите доступные фазы. Для приёмки нужны `WEB` и `QT`.
- `PANEL`. Сверьте контракт сохранения User-Agent, заголовков, профиля Happ и разрешения HTTP, включая запросы прежнего клиента и отказ редактирования подписки из `config.toml`.

Оформите один обезличенный отчёт `<UTC>_p2-subscription-edit-confirmation.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
