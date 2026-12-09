# ThinkCentre · P2 · чтение списка LAN-устройств

Метка активного проверочного хоста принята на `7df8be7b`. Все 356 проверок прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/ffbfeda3576b7eb258eca164c2815fd250181e74/docs/reports/2026-12-09T0454Z_p2-status-active-probe-host.md)

Один ответ `GET /api/state` использует одну версию конфигурации для сведений о LAN и устройств, включая маршруты и статические аренды. Чтение файла dnsmasq пропускает строки с повреждённым временем или недействительным IPv4 и сохраняет остальные записи.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-panel-device-read-2026-12-09-b875c6d` |
| Кандидат | `b875c6d830c7bd54386457e9c65f1cfc90c339df` |
| Родитель и предок бандла | `736bf680ed8ad4a57a8abe11c885f9513daace00` |
| Ветка бандла | `refs/heads/test/p2-panel-device-read-20261209` |
| SHA-256 бандла | `efcf22331bd1fe09a94f9de3ba7c607cfc9b6a1cf29d3eba4d2b7342281f69ef` |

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
parent=736bf680ed8ad4a57a8abe11c885f9513daace00
candidate=b875c6d830c7bd54386457e9c65f1cfc90c339df
ref=refs/heads/test/p2-panel-device-read-20261209
card=docs/handoff/P2-PANEL-DEVICE-READ-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-panel-device-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-panel-device-read.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' efcf22331bd1fe09a94f9de3ba7c607cfc9b6a1cf29d3eba4d2b7342281f69ef \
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

## B. Проверка аренды и чтения панели

Выполните все фазы в одном госте. Используйте фикстуры DHCP и локальные HTTP-интерфейсы. Для фазы `LEASE` установите в госте пакет `dnsmasq-base`. Запускать службу DHCP для этого задания не требуется. Сохраните первую ошибку.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase LEASE 240s tests/test_ops.py::test_leases_are_read_and_sorted_by_address \
    tests/test_net.py tests/test_managed.py
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
phase USAGE 240s tests/test_usage.py
phase LAN 180s tests/test_notify_page.py
phase GUI 120s tests/test_gui_listing.py
~~~

- `PANEL`. При замене конфигурации в середине запроса первый ответ показывает LAN и маршрут устройства из старой конфигурации. Следующий ответ видит снятый LAN и пустой список устройств. При повреждении части аренды действительное устройство и события остаются доступны. Проверьте прежнюю форму устройства и права чтения.
- `LEASE`. Проверьте отсутствующий файл, неверный срок, адрес вне IPv4, действительные соседние строки, сортировку по IPv4, нулевой срок и канонический MAC. Проход чтения сохраняет байты файла.
- `CLI`, `USAGE`, `LAN` и `GUI`. Повторите прежние сценарии чтения статуса и устройств, учёта трафика по устройствам, LAN-страницы и представления устройств в модели GUI.

Опубликуйте один обезличенный отчёт `<UTC>_p2-panel-device-read.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
