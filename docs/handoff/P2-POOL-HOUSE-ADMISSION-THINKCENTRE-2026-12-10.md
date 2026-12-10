# ThinkCentre · P2 · допуск режима «Весь дом» FreePool

Выключение FreePool и маршруты устройств приняты на `a187b89e`. Прошли 217 уникальных проверок без пропусков. Подтверждены оба порядка параллельной записи, сохранность маршрута и повтор. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/9a53aabf9c13a2acbc5623b56ff041723dd07612/docs/reports/2026-12-10T1856Z_p2-pool-mode-route-lock.md)

При переходе на режим «Весь дом» панель читает сохранённые режим и регион под блокировкой `panel.json` перед записью. Проверка использует локальные данные о допущенных выходах. Если наблюдение выключено, в сохранённом регионе нет допущенных выходов или настройки нечитаемы, режим сохраняется прежним. CLI сохраняет право включить режим с предупреждением.

Запрос веб-панели остаётся `POST /api/freepool/mode` с полем `mode`. Действуют прежние проверки сессии и источника запроса. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-pool-house-admission-2026-12-10-3fa5af1b` |
| Кандидат | `3fa5af1b10b0ded22554a387b6e6c368cd44d71b` |
| Родитель и предок бандла | `cd7f020864bf252084296915fad12f6d5ed5936a` |
| Ветка бандла | `refs/heads/test/p2-pool-house-admission-20261210` |
| SHA-256 бандла | `985c9e00cb060fef8817211cda3de34d101858c696d8807e25c75b780d04e423` |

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
parent=cd7f020864bf252084296915fad12f6d5ed5936a
candidate=3fa5af1b10b0ded22554a387b6e6c368cd44d71b
ref=refs/heads/test/p2-pool-house-admission-20261210
card=docs/handoff/P2-POOL-HOUSE-ADMISSION-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-pool-house-admission.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-pool-house-admission.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 985c9e00cb060fef8817211cda3de34d101858c696d8807e25c75b780d04e423 \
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

## B. Актуальная политика допуска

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
phase FOCUSED 240s tests/test_panel.py -k test_pool_house_admission
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase POOL 300s tests/test_freepool_traffic.py \
    -k 'test_admitted_are_fresh or test_whole_house_is_not_switched_on or test_the_working_config_follows_the_mode or test_panel_route_to_the_pool'
~~~

- **FOCUSED и PANEL.** Смените регион до запроса и перед записью режима. Отдельно выключите пул перед записью. Если активной сохранённой политике не соответствует ни один выход, сверьте отказ без записи режима, события или пробуждения. После возврата наблюдения и региона с допущенным выходом повторите включение.
- **FOCUSED и PANEL.** Проверьте отказ при повреждённой сохранённой конфигурации и включение после её восстановления.
- **MANAGED и POOL.** Сверьте фильтрацию допущенных выходов, режим всего дома, маршруты устройств и прежний результат принудительного включения из CLI с предупреждением.

Оформите один обезличенный отчёт `<UTC>_p2-pool-house-admission.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
