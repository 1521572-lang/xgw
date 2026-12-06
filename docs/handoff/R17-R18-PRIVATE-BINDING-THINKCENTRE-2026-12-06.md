# ThinkCentre · R-17/R-18 · привязка HTTP-слушателей в сетевой изоляции

DeepSeek Harness проверяет адреса привязки страницы статуса и панели на ThinkCentre с Ubuntu 24.04 LTS. В предыдущем проходе три HTTP-контракта прошли, а системный стенд остался заблокирован из-за отсутствия отдельной VM. Этот проход использует два IPv4-адреса из диапазонов для документации в новом сетевом пространстве имён с одним loopback-интерфейсом. Системная установка и правила фильтрации LAN/WAN остаются отдельным критерием. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/f2d1bc5f4d526d38696db66f5502e46f9419ba74/docs/reports/2026-12-06T034500Z_r17-r18-lan-wan.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r17-r18-private-binding-2026-12-06-62036bec` |
| Кандидат | `62036bec9a551de3fde268e1abe6265bf30e3cfe` |
| Родитель | `7575f4259d4f722af06ba1ec64ec21830482f03f` |
| Принятый предок R-17/R-18 | `56ac9dce348b42c4fefcd5d157ebd39fb94fa11f` |
| Ветка бандла | `refs/heads/test/r08-panel-status-path-r12-20261206` |
| SHA-256 бандла | `9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f` |

[Закреплённый бандл](https://github.com/1521572-lang/xgw/blob/584a5a42d804ab19fedc568511df9a93cec8a7cb/docs/handoff/artifacts/xgw-r08-panel-status-path.bundle)

## Подготовка

Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на это ТЗ и `TEST_PY` как абсолютный путь к локальному Python с зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r17-bind.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r08-panel-status-path.bundle" >"$work/code.bundle"
printf '%s  %s\n' 9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r08-panel-status-path-r12-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 62036bec9a551de3fde268e1abe6265bf30e3cfe
test "$(git -C "$work/git" rev-parse "$sha^")" = 7575f4259d4f722af06ba1ec64ec21830482f03f
git -C "$work/git" merge-base --is-ancestor 56ac9dce348b42c4fefcd5d157ebd39fb94fa11f "$sha"
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## Проверка привязки

~~~bash
cat >"$work/bindings.py" <<'PYTHON'
import http.client
import os
from pathlib import Path
import socket
from urllib.parse import urlencode

from xgw.config import Config
from xgw.paths import Paths
from xgw.watch import panel, status_page

STATUS_ADDR = "192.0.2.1"
OTHER_ADDR = "198.51.100.1"
TOKEN = "fixture-status-token"
assert os.geteuid() != 0


def request(address, port, path, *, method="GET", headers=None, body=None):
    client = http.client.HTTPConnection(address, port, timeout=3)
    try:
        client.request(method, path, body=body, headers=headers or {})
        reply = client.getresponse()
        return reply.status, dict(reply.getheaders()), reply.read()
    finally:
        client.close()


def assert_closed(address, port):
    try:
        with socket.create_connection((address, port), timeout=3):
            raise AssertionError("Слушатель доступен на дополнительном адресе")
    except ConnectionRefusedError:
        return


root = Path(os.environ["HOME"])
paths = Paths(root=root)
cfg = Config()
cfg.status.lan_page = True
cfg.status.token = TOKEN
cfg.network.lan_if = "lo"
cfg.network.lan_address = STATUS_ADDR + "/32"
page = status_page.StatusPage.from_config(cfg, paths)
assert page is not None and page.address == STATUS_ADDR
page.port = 18780
admin = panel.Panel(paths, root / "config.toml", "fixture-panel-token", port=18781)
try:
    page.start()
    admin.start()
    assert request(STATUS_ADDR, page.port, "/")[0] == 403
    code, headers, _ = request(
        STATUS_ADDR, page.port, "/login", method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        body=urlencode({"token": TOKEN}),
    )
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";", 1)[0]}
    assert request(STATUS_ADDR, page.port, "/status.json", headers=auth)[0] == 200
    assert_closed(OTHER_ADDR, page.port)
    print("STATUS_BIND=PASS")
    assert request("127.0.0.1", admin.port, "/api/state")[0] == 401
    for address in (STATUS_ADDR, OTHER_ADDR):
        assert_closed(address, admin.port)
    print("PANEL_BIND=PASS")
finally:
    admin.stop()
    page.stop()
PYTHON
tester_uid=$(id -u)
tester_gid=$(id -g)
host_ns=$(readlink /proc/self/ns/net)
if sudo -n /usr/bin/unshare --net -- /usr/bin/true; then
    sudo -n /usr/bin/unshare --net -- /bin/bash -c '
        set -euo pipefail
        work=$1; host_ns=$2; tester_uid=$3; tester_gid=$4; test_py=$5
        test "$(readlink /proc/self/ns/net)" != "$host_ns"
        test "$tester_uid" -ne 0
        test "$(ip -o link show | cut -d: -f2 | tr -d " ")" = lo
        test -z "$(ip -4 route show default)"
        test -z "$(ip -6 route show default)"
        ip link set lo up
        ip address add 192.0.2.1/32 dev lo
        ip address add 198.51.100.1/32 dev lo
        printf "%s\n" "NETNS=PASS"
        exec /usr/bin/setpriv --reuid "$tester_uid" --regid "$tester_gid" --clear-groups \
            --no-new-privs -- /usr/bin/env -i "HOME=$work" "PYTHONPATH=$work/source/src" \
            PATH=/usr/sbin:/usr/bin:/sbin:/bin "$test_py" -B "$work/bindings.py"
    ' bash "$work" "$host_ns" "$tester_uid" "$tester_gid" "$TEST_PY"
else
    printf '%s\n' 'NETNS=BLOCKED'
fi
~~~

Для `STATUS_BIND=PASS` нужны штатный вход и чтение JSON по заданному адресу, а также отказ соединения по второму адресу. Для `PANEL_BIND=PASS` панель должна отвечать на loopback и отклонять соединения по обоим дополнительным адресам. Рабочие интерфейсы, правила и службы остаются вне прогона.

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_r17-r18-private-binding.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ и кандидата, SHA-256 бандла, ОС, исходы `PIN`, `NETNS`, `STATUS_BIND`, `PANEL_BIND` и первую обезличенную ошибку. Для полной системной установки укажите `LAN_WAN_STAND=NOT_RUN`. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру проверки привязки HTTP в отдельном сетевом пространстве.
