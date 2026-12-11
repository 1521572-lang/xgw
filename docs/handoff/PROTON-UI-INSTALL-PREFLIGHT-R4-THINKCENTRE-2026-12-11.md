# ThinkCentre · Proton · повтор проверки описания

На `fb0674ca` зазор до вкладок и высота описания при 280 и 200 px сошлись. Проверка остановилась на смене источника: при показе окна мост пересобрал список по состоянию шлюза, и добавленная напрямую тестовая подписка исчезла. Установка и откат из архива прошли, сохранённый комплект рабочего шлюза и юнит повторно сверены. [Отчёт R3](https://github.com/1521572-lang/xgw/blob/221e85be9a8e70d0e87d30830535dad8b3ca8465/docs/reports/2026-12-11T0029Z_proton-ui-install-preflight-r3.md)

R4 меняет одну тестовую фикстуру. После показа окна тест передаёт шлюзовой снимок с подпиской и выключенным FreePool через `bridge.on_state`. Qt должен выбирать источники по их идентификаторам и возвращать прежнюю высоту при повторном выборе длинного описания. Двоичный архив должен совпасть с уже проверенной сборкой R3.

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-install-preflight-r4-2026-12-11-1914cda3` |
| Кандидат | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Родитель и предок бандла | `4be4b82dc00d7803d06ddfa441fdbdd566ac77d3` |
| Ветка бандла | `refs/heads/test/proton-ui-install-preflight-r4-20261211` |
| SHA-256 бандла | `24a01eee43cbe984fc66955b7182605704d2e655efa4a2a60b9eae75966d0626` |
| SHA-256 архива R3 | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление

Выполните A и B в одном сеансе Bash в одноразовой Ubuntu 24.04 amd64 от обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest, PyQt6 и QtSvg. Используйте те же зависимости сборки и Xvfb, что в R3.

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
parent=4be4b82dc00d7803d06ddfa441fdbdd566ac77d3
candidate=1914cda32d140b71616a1557dafd83abffc46d3e
ref=refs/heads/test/proton-ui-install-preflight-r4-20261211
card=docs/handoff/PROTON-UI-INSTALL-PREFLIGHT-R4-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-ui-install-preflight-r4.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-preflight-r4.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 24a01eee43cbe984fc66955b7182605704d2e655efa4a2a60b9eae75966d0626 \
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

## B. Визуальный повтор и побайтовая сверка

Начните с X11. Просмотрите `sidebar-note-dark-*.png` и `sidebar-note-light-*.png`. Сверьте полный текст, падение высоты на короткой подписи, возврат высоты на FreePool, зазор перед вкладками и целые кнопки. X11 повторяет проверки из DESKTOP. При несовпадении архива с R3 зафиксируйте сборочные версии и результат проверки содержимого. Рабочее применение остаётся отдельной фазой.

~~~bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    tail -n 50 "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
suite() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
        XGW_ROOT="$work/root-$label" QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        "$TEST_PY" -B -m pytest -o addopts= -o faulthandler_timeout=90 -p no:cacheprovider \
        -vv -rs --tb=short --durations=25 --basetemp "$work/pytest-$label" \
        --junitxml="$work/$label.xml" "$@"
}
mkdir "$work/screens"
phase X11_DESKTOP 360s xvfb-run -a -s '-screen 0 1600x1000x24' \
    env QT_QPA_PLATFORM=xcb XGW_UI_QT=PyQt6 XGW_ROOT="$work/root-x11" \
    XGW_SIDEBAR_SCREENSHOTS="$work/screens" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --basetemp "$work/x11" --junitxml="$work/X11_DESKTOP.xml" \
    tests/test_vpn_ui_window.py -k 'test_sidebar or test_embedded_sections'
suite DESKTOP 480s tests/test_vpn_ui_window.py tests/test_vpn_ui_sidebar.py tests/test_gui_qt.py
suite PACKAGE 360s tests/test_build_release.py tests/test_install_code_readiness.py
phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
if [[ -d "$work/dist" ]]; then
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- ./*.tar.gz.sha256)
    (cd "$work/dist" && phase ARCHIVE_DIGEST 90s sha256sum -- ./*.tar.gz)
    archive="$work/dist/xgw-0.2.0-linux-x86_64-zapret2.tar.gz"
    printf '%s  %s\n' bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b "$archive" \
        >"$work/r3-expected.sha256"
    phase ARCHIVE_R3_MATCH 90s sha256sum --strict -c -- "$work/r3-expected.sha256"
fi
~~~


Опубликуйте `<UTC>_proton-ui-install-preflight-r4.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, бандла, кандидата, родителя и релизного архива, число проверок по фазам, исходы Qt и `ARCHIVE_R3_MATCH`, первую ошибку и итог просмотра обеих тем. Проверьте читаемость сохранённого комплекта возврата из R2 перед подготовкой рабочего окна. Снимки, содержимое архива рабочего пакета и необработанные журналы оставьте внутри стенда.
