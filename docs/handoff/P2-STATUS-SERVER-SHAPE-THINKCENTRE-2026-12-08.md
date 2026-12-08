# ThinkCentre · P2 · данные ядра и серверов в снимке демона

Чтение повреждённого снимка принято на `505664cb` по исправленному ТЗ. В VM прошли 280 тестов без пропусков. Подтверждены штатные ответы при неверной кодировке или метке времени и сохранение байтов файла. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/0b3d2270107b66678d5c7710da222a43ee2c9cce/docs/reports/2026-12-08T1734Z_p2-invalid-status-snapshot.md)

Новый кандидат проверяет тип секции Xray, списков участников и запасных и наличие строкового тега в каждой записи. При повреждении этих данных CLI и панель используют уже проверенный путь отсутствующего снимка. Старые записи с тегом, у которых отсутствуют состояние ядра, результат проверки или её замеры, по-прежнему показываются. Снимок остаётся доступен для чтения без записи.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-server-shape-2026-12-08-ca4420a2` |
| Кандидат | `ca4420a2b0e35ea260fb02fd2365e14937355c7c` |
| Родитель и предок бандла | `823d2bbc0edb5d87b26645c10b6b9a3471597f52` |
| Ветка бандла | `refs/heads/test/p2-status-server-shape-20261208` |
| SHA-256 бандла | `d6d40df9a2ebf9ca7bca65bbc083d1a962425631ef68daff7ee6f8db130b6ec8` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационную панель на loopback гостя.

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
parent=823d2bbc0edb5d87b26645c10b6b9a3471597f52
candidate=ca4420a2b0e35ea260fb02fd2365e14937355c7c
ref=refs/heads/test/p2-status-server-shape-20261208
card=docs/handoff/P2-STATUS-SERVER-SHAPE-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-status-server-shape.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-server-shape.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' d6d40df9a2ebf9ca7bca65bbc083d1a962425631ef68daff7ee6f8db130b6ec8 \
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

- `STATUS`. Проверьте неверные типы `xray`, `members` и `spares`, записи с отсутствующим, пустым и нестроковым тегом. Сверьте отказ при обычном и неограниченном возрасте, неизменность байтов и ранее проверенную обработку времени и кодировки.
- `CLI`. Проверьте разовый снимок вместо повреждённого и вывод записей старого формата без секции ядра и без результатов проверок. Сравните текст, JSON и байты старого снимка до и после чтения. Проверьте результат запасного с вердиктом, у которого отсутствуют объём и время пробы.
- `PANEL`. При плохой метке времени, повреждённой секции ядра или неверной записи запасного авторизованный GET возвращает штатный ответ. Сверьте сохранение байтов, обычный GET/HEAD и авторизацию.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите показ причины ожидания и прочие проверки прежнего ответа.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-server-shape.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы всех фаз, версии среды, числа тестов и первую ошибку. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
