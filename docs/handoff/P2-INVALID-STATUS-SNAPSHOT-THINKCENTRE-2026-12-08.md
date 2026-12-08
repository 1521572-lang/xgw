# ThinkCentre · P2 · чтение повреждённого снимка демона

Причина ожидания проверки запасных в CLI принята на `c7a431a9`. В VM прошли 217 тестов без пропусков. Подтверждены текст и JSON со свежим снимком, проверка после остановки службы и чтение файла без изменений. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/63ded2ab9fec9d2e0c42410b9dbb1e0b73478b2e/docs/reports/2026-12-08T1636Z_p2-cli-scan-wait.md)

Новый кандидат обрабатывает неверный UTF-8, неполное содержимое и некорректное значение `updated` через существующий путь отсутствующего статуса. CLI собирает доступный разовый снимок, а панель отвечает по прежнему контракту с данными, которые может прочитать. Чтение сохраняет байты исходного файла. Числовая строка времени и чтение снимка без времени там, где запрошено отсутствие ограничения по возрасту, остаются совместимыми.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-invalid-status-snapshot-2026-12-08-505664cb` |
| Кандидат | `505664cb1c8fe28a45a1b0b9731edc81a6d80428` |
| Родитель и предок бандла | `4a0f3c6187f41d679c871a04498a73977371a7af` |
| Ветка бандла | `refs/heads/test/p2-invalid-status-snapshot-20261208` |
| SHA-256 бандла | `9700e931cd72a5f946006ebede0aedd16649a9b0ef734b8f7471421e6883dd3d` |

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
parent=4a0f3c6187f41d679c871a04498a73977371a7af
candidate=505664cb1c8fe28a45a1b0b9731edc81a6d80428
ref=refs/heads/test/p2-invalid-status-snapshot-20261208
card=docs/handoff/P2-INVALID-STATUS-SNAPSHOT-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-invalid-status-snapshot.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-read.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 9700e931cd72a5f946006ebede0aedd16649a9b0ef734b8f7471421e6883dd3d \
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

## B. Чтение снимка и клиенты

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

- `STATUS`. Проверьте неполный JSON, неверный UTF-8, значение верхнего уровня другого типа и несопоставимые метки `updated`. Для `NaN`, бесконечности и слишком большого целого проверьте отсутствие результата при обычном и неограниченном возрасте. Сверьте байты файла, числовую строку и совместимость со снимком без поля в режиме без ограничения по возрасту.
- `CLI`. При недействительном статусе команда возвращает разовый снимок без старой причины ожидания. Повторите свежий и устаревший снимки, остановленную службу и чтение без записи.
- `PANEL`. В случае неверной метки авторизованный GET возвращает штатный ответ без данных повреждённого снимка. Повторите GET/HEAD, авторизацию и состояние занятости.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите штатные ожидание и восстановление, показ причины в клиентах и совместимость со старым ответом панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-invalid-status-snapshot.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы всех фаз, версии среды, числа тестов и первую ошибку. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
