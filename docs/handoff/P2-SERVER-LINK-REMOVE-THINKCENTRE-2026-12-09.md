# ThinkCentre · P2 · удаление отдельной ссылки сервера

На `5791f8e2` принято подтверждение удаления подписки. Все 153 проверки прошли без пропусков. Подтверждены повторное предупреждение о последней подписке, отказ от отправки после смены сеанса Qt и одиночный запрос из актуального диалога. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/35dec75aaa225af5bcd89ffb224b1d0b7d9df21e/docs/reports/2026-12-09T2106Z_p2-subscription-remove-confirmation.md)

Веб-панель и Qt сверяют перед отправкой, осталась ли ссылка доступна для удаления. Подтверждение в Qt относится к сеансу, в котором открыт диалог. При запросе прежнего клиента панель выдаёт отдельные сообщения об отсутствующей ссылке, ссылке из `config.toml` и некорректном идентификаторе.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-server-link-remove-2026-12-09-a5dcb323` |
| Кандидат | `a5dcb3239f568a6a7d595d28e1e7978d573e217c` |
| Родитель и предок бандла | `06a90cec859b7bdc3afae4f1759b4948c9d0a15c` |
| Ветка бандла | `refs/heads/test/p2-server-link-remove-20261209` |
| SHA-256 бандла | `eef0b14eb0f2f678ce7063aa800aca98e9a345fb9186102aa3743b5e58bc7806` |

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
parent=06a90cec859b7bdc3afae4f1759b4948c9d0a15c
candidate=a5dcb3239f568a6a7d595d28e1e7978d573e217c
ref=refs/heads/test/p2-server-link-remove-20261209
card=docs/handoff/P2-SERVER-LINK-REMOVE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-server-link-remove.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-server-link-remove.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' eef0b14eb0f2f678ce7063aa800aca98e9a345fb9186102aa3743b5e58bc7806 \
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

## B. Список ссылок, смена сеанса и прежний HTTP-контракт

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

- `WEB`. Откройте подтверждение удаления, затем через фикстуру смените источник ссылки на `config.toml`. Сверьте ноль POST и сообщение об изменившемся списке. Подтверждение для строки, которую снова можно удалить, должно дать один `link/remove` с прежним идентификатором.
- `QT`. Откройте подтверждение и уберите ссылку из снимка. Сверьте ноль POST и сообщение об изменившемся списке. Верните ссылку и повторите со сменой сеанса с тем же cookie. После нового подтверждения в действующем сеансе ожидается один POST с идентификатором ссылки. При отсутствии Qt укажите `QT=NOT_RUN` и продолжите доступные фазы. Для приёмки нужны `WEB`, `QT` и `PANEL`.
- `PANEL`. Сверьте штатное удаление ссылки из панели и отдельные отказы для повторного запроса, ссылки из `config.toml` и неверного идентификатора. Проверьте байты `config.toml` и `panel.json` после отказов.

Оформите один обезличенный отчёт `<UTC>_p2-server-link-remove.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных серверов и сырые сетевые журналы оставьте внутри гостя.
