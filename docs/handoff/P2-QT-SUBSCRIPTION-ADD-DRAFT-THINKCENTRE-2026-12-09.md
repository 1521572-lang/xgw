# ThinkCentre · P2 · черновик добавления подписки в Qt

На `2984590a` принято подтверждение операций в сеансе Qt. Все 170 проверок прошли без пропусков. Подтверждено, что после повторного входа старый диалог не отправляет команду обновления или возврата ядра, а новое подтверждение даёт один запрос. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/f8a3ce4f25c2755dc3575fa329821d8c0495f476/docs/reports/2026-12-09T1939Z_p2-qt-operation-confirmation-session.md)

В разделе «Подписки» подтверждение HTTP относится к текущему сеансу и черновику. Успешный ответ на добавление очищает отправленные поля, если пользователь после отправки их не менял. Следующий черновик можно ввести до получения ответа.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-qt-subscription-add-draft-2026-12-09-6c8f3164` |
| Кандидат | `6c8f3164117c426b2d22da9d1208d8bbb930c046` |
| Родитель и предок бандла | `f2badc10e1ec5a604fe6ab087769222cefe69744` |
| Ветка бандла | `refs/heads/test/p2-qt-subscription-add-draft-20261209` |
| SHA-256 бандла | `0e81265a69199b9ffa13c38ce3a423bd3ede3491fcc3cb03accfc2635957edd9` |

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
parent=f2badc10e1ec5a604fe6ab087769222cefe69744
candidate=6c8f3164117c426b2d22da9d1208d8bbb930c046
ref=refs/heads/test/p2-qt-subscription-add-draft-20261209
card=docs/handoff/P2-QT-SUBSCRIPTION-ADD-DRAFT-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-qt-subscription-add-draft.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-qt-subscription-add-draft.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0e81265a69199b9ffa13c38ce3a423bd3ede3491fcc3cb03accfc2635957edd9 \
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

## B. Подтверждение HTTP и ответ на добавление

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

- `QT`. Откройте подтверждение HTTP. Проверьте отмену, смену сеанса с тем же cookie и изменение адреса до закрытия диалога. В каждом случае ожидается ноль POST и сохранение ввода. После нового подтверждения ожидается один запрос с введённым адресом, `allow_http` и выбранным профилем клиента.
- `QT`. Задержите успешный ответ на первый запрос и заполните второй черновик. Сверьте сохранение адреса, имени, User-Agent и переключателя Happ после первого ответа. Затем отправьте второй черновик и проверьте его очистку после подтверждённого успеха. Существующая проверка неуспешного добавления должна сохранить текст. Если Qt недоступен, укажите `QT=NOT_RUN` и продолжите доступные фазы. Для приёмки нужен успешный прогон Qt.
- `GUI` и `PANEL`. Сверьте опрос состояния, обработку отказов сеанса и контракт добавления подписки и отдельных ссылок, включая явное разрешение HTTP в запросе прежнего клиента.

Оформите один обезличенный отчёт `<UTC>_p2-qt-subscription-add-draft.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
