# ThinkCentre · P2 · повреждённый кеш проверки выпусков ядер

На `c07ad2c5` принят приём заданий на обновление ядер. Все фазы прошли. Из 261 успешного выполнения одна проверка CLI повторена в `CORES`. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d22d143b23a01a5e8cec8e45c7d5797c955ddb27/docs/reports/2026-12-09T1232Z_p2-core-job-admission-r2.md)

Повреждённая или будущая дата в `cores-check.json` снимает отметку о завершённой проверке. После штатной начальной паузы демон может обновить такой кеш. Перечитывание сохраняет исправные строки истории объявлений и предупреждений. Панель показывает действительное предложение и принимает обновление, если версия совпала с предложением в кеше. При повреждении предложения команда возвращает указание проверить выпуски ещё раз.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-release-cache-2026-12-09-bcbf8b62` |
| Кандидат | `bcbf8b62e45748f01b36c73d1720066881aa15e0` |
| Родитель и предок бандла | `f57b4114c5633f66a6bb3ed75f99e91865611a3a` |
| Ветка бандла | `refs/heads/test/p2-core-release-cache-20261209` |
| SHA-256 бандла | `6e67fafd3841ee430326d541b3c63f0bb08167be65d6c9d6ba50041fccbead4c` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, вход через консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуру GitHub и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=f57b4114c5633f66a6bb3ed75f99e91865611a3a
candidate=bcbf8b62e45748f01b36c73d1720066881aa15e0
ref=refs/heads/test/p2-core-release-cache-20261209
card=docs/handoff/P2-CORE-RELEASE-CACHE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-release-cache.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-release-cache.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6e67fafd3841ee430326d541b3c63f0bb08167be65d6c9d6ba50041fccbead4c \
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

## B. Чтение и восстановление кеша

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
phase CACHE 180s tests/test_cores.py \
    -k 'invalid_release_check_time or release_check_keeps_valid_history or daemon_checks_releases_in_the_background or panel_refuses_broken_release_cache'
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `CACHE`. Десять проверок. Пустая, повреждённая или будущая дата даёт немедленную готовность к плановому опросу и отсутствует в карточке. Чтение сохраняет байты кеша. Старая числовая строка сохраняет срок опроса. Демон ждёт штатную начальную паузу, затем обновляет повреждённый кеш в фоновом потоке. Смешанный список истории сохраняет исправные записи, а повтор проверки не дублирует уведомления.
- `CACHE`. Авторизованный запрос `cores/update` при списке вместо предложения или при совпадении с неверной версией получает штатный ответ «Проверить сейчас». Файл запроса и вызов systemd отсутствуют. После восстановления записи панель показывает выпуск и принимает запрос. Сверьте число успешных проверок всей фазы с первым пунктом.
- `CORES`. Повторите полный набор, включая расписание успешной и неуспешной проверки, CLI, очередь, возврат версии и восстановление прерванного обновления. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `PANEL`, `WEB` и `QT`. Повторите регрессию. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-core-release-cache.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Если даёте общий итог, учтите повтор тестов фазы `CACHE` в `CORES`. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
