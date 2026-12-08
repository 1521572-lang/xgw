# ThinkCentre · P2 · результат и событие проверки сети

Приёмка статуса CLI на `84ad1245` завершена. Повтор watchdog дал 212/212. Новый кандидат касается действия «Проверить сеть» и полей `netcheck` и `events` в `/api/state`. Итог и его событие записываются вместе. Отказ вставки события возвращает прежний результат. Панель читает обе части из одного снимка SQLite. [Отчёт повтора watchdog](https://github.com/1521572-lang/xgw/blob/522a2b4e376f1ce9c596e530810f3dbe4c46e100/docs/reports/2026-12-08T0708Z_p2-cli-status-watchdog-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-netcheck-event-snapshot-2026-12-08-404c053f` |
| Кандидат | `404c053fb7bfd4370f706618cb921a687681c1eb` |
| Родитель и предок бандла | `3d05beafc44db9a16ec925995a17a85f1f4924fe` |
| Ветка бандла | `refs/heads/test/p2-netcheck-event-snapshot-20261208` |
| SHA-256 бандла | `0a286b25791dc578304d55bd4e571d91293c8f7b11623eac765e41a2d4148235` |

## A. Закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и абсолютный `TEST_PY` с pytest. Укажите полный `TASK_SHA` новой карточки. Клиенты используют синтетическую базу и панель на loopback. Установленный шлюз в прогоне не участвует.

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
parent=3d05beafc44db9a16ec925995a17a85f1f4924fe
candidate=404c053fb7bfd4370f706618cb921a687681c1eb
ref=refs/heads/test/p2-netcheck-event-snapshot-20261208
card=docs/handoff/P2-NETCHECK-EVENT-SNAPSHOT-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-netcheck-event-snapshot.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-netcheck.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0a286b25791dc578304d55bd4e571d91293c8f7b11623eac765e41a2d4148235 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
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

## B. Диагностика, панель и Qt

В той же оболочке прогоните фазы. После ошибки продолжайте остальные фазы и сохраните первый сбой.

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
phase NETCHECK 240s tests/test_netcheck.py tests/test_store.py
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py tests/test_usage.py \
    tests/test_appapi.py::test_paired_phone_reads_the_state_without_secrets
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 180s tests/test_gui_qt.py::test_diagnostics_and_extra_use_panel_actions_and_confirm_changes
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `NETCHECK`. Кнопка запускает один фоновый проход. При отказе записи события прежние результат и событие сохраняются, успешный повтор публикует оба. Во время чтения из WAL обновление из другого соединения видно только в следующем опросе. При потере одной таблицы доступная часть ответа сохраняется. Повторите контракт `xgw diag --netcheck`.
- `PANEL`. Проверьте прежний HTTP-контракт панели, включая вход и чтение после ошибки базы. Подтвердите показ состояния через синтетическую подписанную сессию мобильного клиента.
- `QT`. Проверьте, что диагностический раздел получает результат и пишет команды через установленный API панели в демонстрационной сцене.

Опубликуйте один обезличенный отчёт `<UTC>_p2-netcheck-event-snapshot.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `NETCHECK`, `PANEL` и `QT`, версии среды, числа тестов и первую ошибку. Журналы и базы оставьте в закрытой VM. При недоступной фазе укажите причину и результаты доступных фаз.
