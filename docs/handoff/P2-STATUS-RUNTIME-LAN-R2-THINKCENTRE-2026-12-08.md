# ThinkCentre · P2 · повтор LAN и панели для снимка демона

На `2b6c8483` прошли все три новых LAN-сценария. В полном LAN-наборе прошли 26 из 27 тестов. `test_fetch_can_post` упал и на родителе: у имитации HTTP-ответа отсутствовал атрибут `chunked`. В первом полном прогоне панели прошли 87 из 88 тестов, при повторе — 88 из 88. Остальные фазы прошли. [Первый отчёт](https://github.com/1521572-lang/xgw/blob/3687411b4ab68c49ffc7a07c01d18b2194f00411/docs/reports/2026-12-08T1856Z_p2-status-runtime-sections.md)

Кандидат задаёт `chunked = False` для имитации обычного HTTP-ответа в `test_fetch_can_post`. Команды и проверки LAN-страницы входят в тот же файл.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-runtime-lan-r2-2026-12-08-cdcab9c0` |
| Кандидат | `cdcab9c03978625dd6f080ccc8ae8a9411edd820` |
| Родитель и предок бандла | `65c80e6d4018dc785a96432b99d5b43f725f67cd` |
| Ветка бандла | `refs/heads/test/p2-status-runtime-lan-r2-20261208` |
| SHA-256 бандла | `606845358108321edc450600673bf1f4ed40f1284c15f7b44e0bb93bc16998a9` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=65c80e6d4018dc785a96432b99d5b43f725f67cd
candidate=cdcab9c03978625dd6f080ccc8ae8a9411edd820
ref=refs/heads/test/p2-status-runtime-lan-r2-20261208
card=docs/handoff/P2-STATUS-RUNTIME-LAN-R2-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-status-runtime-lan-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-runtime-lan-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 606845358108321edc450600673bf1f4ed40f1284c15f7b44e0bb93bc16998a9 \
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

## B. Повтор LAN и панели

Выполните полный файл LAN вместе с проверкой GET/POST и полный набор HTTP-панели. Сохраните обе фазы и первую ошибку даже при успешном повторе.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
    return "$rc"
}
phase LAN 180s tests/test_notify_page.py || :
if ! phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py; then
    phase PANEL_OVERVIEW 180s \
        tests/test_panel.py::test_zapret2_overview_uses_panel_session_and_limits_state || :
    phase PANEL_RETRY 420s tests/test_panel.py tests/test_panel_read_http.py || :
fi
~~~

- `LAN`. Ожидается 27 пройденных проверок без пропусков. Подтвердите GET и POST, тело ответа и три сценария чтения секций перехвата и sing-box. Сверьте вход, HTML и JSON, HEAD и неизменность файла статуса.
- `PANEL`. Ожидается 88 пройденных проверок без пропусков. При сбое зафиксируйте первую ошибку, фактическое наблюдение и исход обоих повторов. Исход первого прогона укажите отдельно.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-runtime-lan-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
