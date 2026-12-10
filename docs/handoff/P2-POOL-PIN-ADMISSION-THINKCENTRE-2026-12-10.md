# ThinkCentre · P2 · закрепление выхода FreePool

Допуск режима «Весь дом» FreePool принят на `3fa5af1b`. Прошла 221 уникальная проверка без пропусков. Подтверждены проверка сохранённых региона и режима, отказ при нечитаемых настройках и успешный повтор. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/f9cb7c58aa7efa6acebe3c39470666a3db3e04c3/docs/reports/2026-12-10T1916Z_p2-pool-house-admission.md)

Веб-панель и `xgw pool pin` выбирают выход из локального списка допущенных серверов по сохранённой политике под блокировкой `panel.json`. Выход можно указать полным ID или уникальным началом из шести и более знаков. Панель принимает прежний запрос `POST /api/freepool/pin` с полем `id`.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-pool-pin-admission-2026-12-10-d93ca804` |
| Кандидат | `d93ca804f87ccc564a902219d406d3f1316b61f2` |
| Родитель и предок бандла | `93d022f061986864d9bc0023a374625d32839c48` |
| Ветка бандла | `refs/heads/test/p2-pool-pin-admission-20261210` |
| SHA-256 бандла | `16fad7c910b91b8e3114951edd99fabbde3c391dfcf7b7f531521081ca15ac1d` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя, локальные HTTP-фикстуры панели и данные тестового пула.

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
parent=93d022f061986864d9bc0023a374625d32839c48
candidate=d93ca804f87ccc564a902219d406d3f1316b61f2
ref=refs/heads/test/p2-pool-pin-admission-20261210
card=docs/handoff/P2-POOL-PIN-ADMISSION-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-pool-pin-admission.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-pool-pin-admission.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 16fad7c910b91b8e3114951edd99fabbde3c391dfcf7b7f531521081ca15ac1d \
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

## B. Актуальный регион и возврат к автовыбору

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Все четыре проверки FOCUSED входят в PANEL. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py -k test_pool_pin_
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase POOL 300s tests/test_freepool_traffic.py \
    -k 'test_pool_server_chosen_by_hand or test_pinned_pool_server_that_is_gone_is_released or test_admitted_are_fresh'
~~~

- **FOCUSED и PANEL.** Смените регион до запроса и перед записью. Если выход не допущен по сохранённой политике, сверьте отказ, прежнее закрепление, байты `panel.json`, журнал событий и сигнал демону. Верните исходный регион, закрепите выход по сокращённому ID и проверьте, что повтор с полным ID не дублирует запись, событие или сигнал.
- **FOCUSED и PANEL.** При нечитаемом TOML проверьте отказ от нового закрепления и успешный возврат к автовыбору через панель. Повтор с пустым ID должен сохранить автовыбор.
- **FOCUSED, MANAGED и POOL.** Через CLI проверьте неоднозначный префикс после смены региона, полное ID и `auto`. Сверьте фильтрацию допущенных выходов и прежнее поведение демона после исчезновения закреплённого сервера.

Оформите один обезличенный отчёт `<UTC>_p2-pool-pin-admission.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
