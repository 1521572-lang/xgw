# ThinkCentre · P2 · срок актуальности снимка демона

Повтор LAN и панели принят на `cdcab9c0`. В VM с первого прогона прошли LAN 27/27 и панель 88/88. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/7e40a47fac0efa535c9ab1674c37da15b9689b26/docs/reports/2026-12-08T1924Z_p2-status-runtime-lan-r2.md)

Общий читатель принимает снимок с возрастом от нуля до заданного предела включительно. После перевода часов назад время старого снимка может оказаться в будущем. Для такого снимка CLI, панель и LAN-страница используют свой ответ для отсутствующего снимка и снова читают статус при следующей корректной записи. Предел возраста по-прежнему можно отключить для чтения последнего снимка. Тесты подставляют метки времени в фикстурах.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-timestamp-window-2026-12-08-3da21268` |
| Кандидат | `3da212682f4ed81669e93861352b5b0dd9b4706b` |
| Родитель и предок бандла | `b1e5fadbad8a7b05d0eed0ea8ff04948db0388ba` |
| Ветка бандла | `refs/heads/test/p2-status-timestamp-window-20261208` |
| SHA-256 бандла | `91e6a6287684d33700d9c8a02654cd15ff384497da93f721f9d9a0fdfae5eda7` |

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
parent=b1e5fadbad8a7b05d0eed0ea8ff04948db0388ba
candidate=3da212682f4ed81669e93861352b5b0dd9b4706b
ref=refs/heads/test/p2-status-timestamp-window-20261208
card=docs/handoff/P2-STATUS-TIMESTAMP-WINDOW-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-status-timestamp-window.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-timestamp-window.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 91e6a6287684d33700d9c8a02654cd15ff384497da93f721f9d9a0fdfae5eda7 \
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

## B. Чтение и совместимость снимка

Используйте Node.js 18 или новее. Выполните доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и режим `offscreen`.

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
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
phase STATUS 420s tests/test_runtime.py
phase LAN 180s tests/test_notify_page.py
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
phase SCAN 180s -v \
    tests/test_daemon.py::test_scan_request_waits_for_wan_and_runs_on_recovery \
    tests/test_daemon.py::test_dead_probe_url_is_told_apart_from_dead_servers \
    tests/test_daemon.py::test_queued_server_request_waits_for_the_vpn_path
phase MODEL 120s tests/test_gui_model.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `STATUS`. Сверьте возраста −1, 0, 180 и 181 с при пределе 180 с и при неограниченном возрасте. Ожидается отказ для будущей метки в обоих режимах, чтение на обеих границах и чтение возраста 181 с при снятом пределе. Повторите старые форматы и проверку неизменности файла.
- `CLI`. Проверьте текст и JSON команды `status` для будущей, устаревшей и корректной метки. Причина ожидания скана берётся из действительного снимка. Сравните признак `daemon` и байты файла.
- `PANEL` и `LAN`. Проверьте штатный авторизованный ответ при будущей метке и возврат корректных данных в том же сеансе после записи нового снимка. Сверьте время и состояние Xray в панели, HTML и `/status.json` на LAN-странице. Повторите GET/HEAD, авторизацию и контроль байтов.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите смежные проверки причины ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-timestamp-window.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
