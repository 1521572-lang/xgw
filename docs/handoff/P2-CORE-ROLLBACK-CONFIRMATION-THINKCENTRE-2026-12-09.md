# ThinkCentre · P2 · подтверждённая версия при возврате ядра

На `a4806073` принято отображение ожидания службы обновления ядер. Все 272 выполненные проверки прошли. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/4083082f9cb9d1c3dc1cb610d447ea9d73df2a57/docs/reports/2026-12-09T1318Z_p2-core-job-queue-status.md)

Web и Qt передают версию, которую пользователь подтвердил для возврата. Панель проверяет версию под блокировкой постановки. Служба ещё раз сверяет версию в каталоге `.prev` перед заменой. При запросе прежнего формата без поля `version` панель закрепляет доступную версию. Прямой вызов CLI, автоматический возврат watchdog и старые файлы запроса без версии продолжают использовать доступный комплект.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-rollback-confirmation-2026-12-09-860a494f` |
| Кандидат | `860a494f7e310b6840b76edfc06a0882929c6c9d` |
| Родитель и предок бандла | `8dd19737a0863bd48ed211cef11395ea42bef584` |
| Ветка бандла | `refs/heads/test/p2-core-rollback-confirmation-20261209` |
| SHA-256 бандла | `c31b194a83c1384e43ae906cea3f8fc60075adda33bc3616f46b0ef1f6e8b60d` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, вход через консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=8dd19737a0863bd48ed211cef11395ea42bef584
candidate=860a494f7e310b6840b76edfc06a0882929c6c9d
ref=refs/heads/test/p2-core-rollback-confirmation-20261209
card=docs/handoff/P2-CORE-ROLLBACK-CONFIRMATION-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-rollback-confirmation.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-rollback-confirmation.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' c31b194a83c1384e43ae906cea3f8fc60075adda33bc3616f46b0ef1f6e8b60d \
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

## B. Подтверждение и выполнение возврата версии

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
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `CORES`. Подмените прежнюю версию между открытием карточки и подтверждением. Авторизованный запрос со старой версией получает отказ без файла задания и вызова systemd. Запрос с пустой версией также отклоняется. Новый запрос с версией из обновлённой карточки ставится в очередь. Прежний формат без `version` принимает текущую прежнюю версию.
- `CORES`. Подмените тестовый комплект `.prev` после постановки. Служба удаляет обработанный запрос и записывает отказ. Текущая версия, каталог `.prev` и счётчик перезапусков сохраняются. После нового подтверждения выполняется один возврат к указанной версии. Повторите старые сценарии CLI, watchdog и восстановления. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `WEB` и `QT`. Сверьте отправку показанной в диалоге версии и сохранение прежних команд карточки. В Web обновите строку карточки при открытом диалоге, проверьте один POST со старой версией, показ отказа и последующий запрос состояния. При отсутствии PyQt6 укажите `QT=NOT_RUN`.
- `PANEL`. Повторите контракты авторизации, чтения состояния и вызова команд.

Оформите один обезличенный отчёт `<UTC>_p2-core-rollback-confirmation.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
