# ThinkCentre · P2 · чтение карточки обновлений ядер

JSON-отчёт о трафике принят на `e90f2299`. Все 172 проверки прошли без пропусков. Подтверждено совпадение разобранных данных JSON CLI и API за 1, 7 и 30 дней. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/45725a840369b23d2592461ecb29540908d4fa66/docs/reports/2026-12-09T1109Z_p2-traffic-json-cli.md)

Карточка берёт прежнюю версию, окно наблюдения и последнее задание из одной записи состояния. Повреждённые даты и поля сообщения убираются из ответа. При известном состоянии `running` и недействительном времени запуска используется время изменения файла с прежним сроком ожидания. Свежее задание сохраняет защиту от повторного запуска.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-cores-card-read-2026-12-09-102e16f` |
| Кандидат | `102e16fddf673db6e3d94fbbaac5aee9965eb4a6` |
| Родитель и предок бандла | `ed4f86c3521b42305b85c773109de6fb003e72ad` |
| Ветка бандла | `refs/heads/test/p2-cores-card-read-20261209` |
| SHA-256 бандла | `ed144ec79422670a34902e3d21ab77f6390bc6faef7d66fd5a91cd0a8c1c8e5a` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=ed4f86c3521b42305b85c773109de6fb003e72ad
candidate=102e16fddf673db6e3d94fbbaac5aee9965eb4a6
ref=refs/heads/test/p2-cores-card-read-20261209
card=docs/handoff/P2-CORES-CARD-READ-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-cores-card-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-cores-card-read.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ed144ec79422670a34902e3d21ab77f6390bc6faef7d66fd5a91cd0a8c1c8e5a \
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

## B. Проверка карточки и признака активного задания

Используйте Node.js 18 или новее и Python с pytest, PyQt6 и QtSvg. Для Qt используется демонстрационная панель и режим `offscreen`. Проверки обновления ядер выполняются на фикстурах. Выполните доступные фазы и сохраните первую ошибку.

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
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `CORES`. Подмените второе чтение файла состояния другой записью. Карточка должна прочитать файл один раз и показать согласованные прежнюю версию, окно наблюдения и активное задание. При повреждении дат и текста задания должны сохраниться действительные версии. Проверьте удержание свежего задания с повреждённой датой запуска и снятие признака по истечении прежнего срока. Сверьте байты файлов до и после чтения.
- `CORES`. Повторите демонстрационные сценарии запуска службы обновления, возврата версии и ожидания демона, включая прежний случай устаревшего задания. Нативный прогон проверки бинарника вынесен из этой фазы.
- `PANEL`, `WEB` и `QT`. Повторите авторизацию, чтение состояния и вывод карточки при действительных предложениях обновления и прежней версии.

Опубликуйте один обезличенный отчёт `<UTC>_p2-cores-card-read.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
