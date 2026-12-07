# ThinkCentre · R‑06/R‑07 и R‑33 · нативные контракты в VM

На `61b5b8cd` приняты три фазы NFQUEUE и очистка. В локальных контрактах 279 тестов прошли, а 19 были пропущены из-за условий запуска. Проверьте эти 19 на `484c9f02` в одном изолированном прогоне. Сюда входят 15 проверок правил nftables и четыре проверки владельца и режима файла в предустановочной проверке обработчика. [Отчёт NFQUEUE](https://github.com/1521572-lang/xgw/blob/02b875fc481f84dbc93d53869b2c589897b7dfad/docs/reports/2026-12-07T2316Z_r06-r07-nfqueue-bypass-vm.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `r06-r07-native-contracts-vm-2026-12-08-484c9f02` |
| Кандидат | `484c9f027010175ccfb64c3f57e9bc7a6d3627c1` |
| Родитель и предок бандла | `ffb580571160319c251d903f3d8f788654dd95a4` |
| Ветка бандла | `refs/heads/test/r06-r07-native-contracts-vm-20261208` |
| SHA-256 бандла | `725df0ca349bbf753b46089e06c0d3b08af8e17d2668113afb55f0336d3e166b` |

## A. Закрепление и локальные контракты

Выполните блоки в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest и зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test -d /run/systemd/system
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=ffb580571160319c251d903f3d8f788654dd95a4
candidate=484c9f027010175ccfb64c3f57e9bc7a6d3627c1
card=docs/handoff/R06-R07-NATIVE-CONTRACTS-VM-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-r06-r07-native-contracts-vm.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r06-r07-nfqueue.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 725df0ca349bbf753b46089e06c0d3b08af8e17d2668113afb55f0336d3e166b \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r06-r07-native-contracts-vm-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    PYTHONPATH="$PWD/src" timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= \
    -p no:cacheprovider -q -rs --tb=short --basetemp "$work/contracts" \
    --junitxml "$work/contracts.xml" tests/test_desync_worker.py tests/test_zapret2_panel.py \
    tests/test_desync_monitor_queue.py tests/test_desync_event_socket.py \
    tests/test_cdn_queue_observation.py tests/test_nft.py || contracts_rc=$?
printf 'CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## B. Пропущенные контракты в отдельной VM

Требуются `nftables` и `unshare`. Помощник выполняет существующие проверки `nft -c` в пустом сетевом пространстве имён и сверяет правила до и после. Четыре проверки прав создают инертные файлы в приватном каталоге `/run`. Для запуска используется подставной исполнитель из теста. Проверка JUnit требует все 19 случаев без пропусков. [Режим проверки nftables](https://netfilter.org/projects/nftables/manpage.html)

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
test -x /usr/sbin/nft
command -v unshare >/dev/null
uname -r
/usr/sbin/nft --version
native_rc=0
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
    /usr/bin/timeout --signal=INT --kill-after=10s 150s \
    /usr/bin/unshare --net --mount --propagation private -- \
    /usr/bin/python3 -I -B "$PWD/docs/helpers/native_nft_preflight_vm.py" \
    --python "$TEST_PY" --junit "$work/native.root.xml" \
    >"$work/native.log" 2>&1 || native_rc=$?
cat "$work/native.log"
printf 'NATIVE_CONTRACTS RC=%s\n' "$native_rc"
if sudo -n test -s "$work/native.root.xml"; then
    sudo -n cat "$work/native.root.xml" >"$work/native.xml"
fi
~~~

| Фаза | Критерий |
|---|---|
| `CONTRACTS` | Локальные контракты пройдены, пропуски обычного пользователя объяснены по причинам. |
| `NATIVE_CONTRACTS` | 9 вариантов правил перехвата, 5 заблокированных конфигураций, 1 проверка правил QUIC и 4 проверки прав и владельца. Все 19 выполнены и прошли. |
| `RULESET` | Список правил пуст до и после проверки. |
| `CLEANUP` | Приватный каталог временных проверок под `/run` удалён. |

Опубликуйте один обезличенный `<UTC>_r06-r07-native-contracts-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, ОС, версию ядра, исходы `PIN`, `CONTRACTS`, `NATIVE_CONTRACTS`, `RULESET`, `CLEANUP` и первую ошибку. Приведите количества пройденных и пропущенных проверок для обеих фаз. Если задача заблокирована средой, укажите конкретную зависимость и выполните доступные фазы. Журналы и JUnit сохраните в закрытом каталоге VM.
