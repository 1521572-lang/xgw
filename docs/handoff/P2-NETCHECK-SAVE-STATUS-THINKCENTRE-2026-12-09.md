# ThinkCentre · P2 · отказ сохранения результата проверки сети

Чтение каталога FreePool принято на `d12818df`. Все 282 проверки прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b1941b2a6b2329a7d62d81076cd46f1e737f717c/docs/reports/2026-12-09T0555Z_p2-pool-catalog-read.md)

При отказе транзакции `/api/state` сообщает о сбое через `netcheck.save_failed`. Прежний сохранённый результат и событие остаются доступны. Web и Qt показывают предупреждение и позволяют повторить проверку. Флаг хранится в процессе панели и снимается при запуске повтора.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-netcheck-save-status-2026-12-09-aff5128` |
| Кандидат | `aff51284651811b6d229114e9a9884c1642a7a6c` |
| Родитель и предок бандла | `ac9562896eba13f92777c146119e1d32663ca593` |
| Ветка бандла | `refs/heads/test/p2-netcheck-save-status-20261209` |
| SHA-256 бандла | `448f8458c3b12eb153c490a8ef08d3fe6b20cf8f78fe9c232895d31bdaacfa21` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=ac9562896eba13f92777c146119e1d32663ca593
candidate=aff51284651811b6d229114e9a9884c1642a7a6c
ref=refs/heads/test/p2-netcheck-save-status-20261209
card=docs/handoff/P2-NETCHECK-SAVE-STATUS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-netcheck-save-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-netcheck-save-status.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 448f8458c3b12eb153c490a8ef08d3fe6b20cf8f78fe9c232895d31bdaacfa21 \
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

## B. Проверка отказа записи и повтора

Используйте Node.js 18 или новее и Python с pytest, PyQt6 и QtSvg. Для Qt используется демонстрационная панель и режим `offscreen`. Выполните доступные фазы и сохраните первую ошибку.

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
phase NETCHECK 420s tests/test_netcheck.py tests/test_diag.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `NETCHECK`. Имитируйте отказ добавления события посередине транзакции. Проверьте прежний результат, его время и прежнее событие после отката. Флаг `save_failed` виден после завершения фоновой задачи. При повторе флаг отсутствует и виден `running=true`. После успешного повтора появляются новый результат и соответствующее событие.
- `PANEL`. Повторите прежние сценарии чтения, авторизации и сессии, в том числе чтение состояния при задержке фоновой проверки.
- `WEB` и `QT`. Сверьте предупреждение при отказе с сохранёнными строками, доступность повтора в Qt, текст во время проверки и исчезновение предупреждения после успешного ответа. Клиенты должны принимать старый ответ без поля `save_failed`.

Опубликуйте один обезличенный отчёт `<UTC>_p2-netcheck-save-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
