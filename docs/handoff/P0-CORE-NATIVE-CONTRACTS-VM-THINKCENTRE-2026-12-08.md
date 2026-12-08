# ThinkCentre · P0 / R‑05 · нативные контракты восстановления ядер

На `7214f842` приняты восстановление установки после аварийного сброса VM и три набора контрактов. В наборе CORES пять случаев пропущены по среде. На `6714de28` выполните четыре проверки восстановления Xray и sing-box в фазах `activating` и `verified`, а также проверку с настоящим Xray. [Отчёт сброса VM](https://github.com/1521572-lang/xgw/blob/0b53810eea5ea88a8fcad161e7cf8366aa75ba66/docs/reports/2026-12-08T0200Z_p0-code-install-durability-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-core-native-contracts-vm-2026-12-08-6714de28` |
| Кандидат | `6714de2870982e963a2b9867134a2094cad3fd8b` |
| Родитель и предок бандла | `1dd73eaffda93b458cc393774a4205e56853f769` |
| Ветка бандла | `refs/heads/test/p0-core-native-contracts-vm-20261208` |
| SHA-256 бандла | `f1ea662bb1f70afce425813b6ade7ff1449fea9c3237fc689c22cd9488ed1f24` |

## A. Закрепление и локальные контракты

Выполните оба блока в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest и зависимостями XGW. Для фазы B подготовьте проверяемые архивы Xray 26.11.9 и sing-box 1.14.7 Linux amd64 и укажите их абсолютные пути в `XRAY_ARCHIVE` и `SINGBOX_ARCHIVE`. [Выпуск Xray](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9) · [Выпуск sing-box](https://github.com/SagerNet/sing-box/releases/tag/v1.14.7)

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=1dd73eaffda93b458cc393774a4205e56853f769
candidate=6714de2870982e963a2b9867134a2094cad3fd8b
card=docs/handoff/P0-CORE-NATIVE-CONTRACTS-VM-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p0-core-native-contracts-vm.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p0-core-native.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' f1ea662bb1f70afce425813b6ade7ff1449fea9c3237fc689c22cd9488ed1f24 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/p0-core-native-contracts-vm-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'


contracts_rc=0
env -u XGW_R05_HOST_NETNS -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
    PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    timeout -k 5s 420s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q -rs --tb=short --basetemp "$work/contracts" --junitxml "$work/contracts.xml" \
    tests/test_cores.py || contracts_rc=$?
printf 'CORES RC=%s\n' "$contracts_rc"
~~~

## B. Временная служба с изоляцией штатного unit

Помощник читает параметры штатного `xgw-core-recover@.service` и переносит их во временную службу с отдельным каталогом записи. Четыре случая проверяют `UMask`, `NoNewPrivileges`, ограничение до `CAP_NET_ADMIN`, отдельное сетевое пространство имён, версии и конфигурации ядер. Пятый проверяет принятие закреплённой версии Xray и отказ при расхождении версии. `ProtectSystem` и `PrivateTmp` берутся из штатного unit. [Службы systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

~~~bash
archive_xray=${XRAY_ARCHIVE:?Укажите абсолютный путь к архиву Xray Linux amd64}
archive_singbox=${SINGBOX_ARCHIVE:?Укажите абсолютный путь к архиву sing-box Linux amd64}
[[ "$archive_xray" = /* && "$archive_singbox" = /* ]]
printf '%s  %s\n' b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 \
    "$archive_xray" | sha256sum --strict -c -
printf '%s  %s\n' f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a \
    "$archive_singbox" | sha256sum --strict -c -
mkdir "$work/cores"
unzip -p "$archive_xray" xray >"$work/cores/xray"
tar -xOzf "$archive_singbox" sing-box-1.14.7-linux-amd64/sing-box >"$work/cores/sing-box"
chmod 0700 "$work/cores/xray" "$work/cores/sing-box"
test "$("$work/cores/xray" version | awk 'NR == 1 {print $2}')" = 26.11.9
test "$("$work/cores/sing-box" version | sed -n '1p')" = 'sing-box version 1.14.7'
systemctl --version | sed -n '1p'
uname -r
native_rc=0
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
    /usr/bin/python3 -I -B "$PWD/docs/helpers/core_boot_native_vm.py" \
    --python "$TEST_PY" --xray "$work/cores/xray" --sing-box "$work/cores/sing-box" \
    --junit "$work/core-native.root.xml" >"$work/core-native.log" 2>&1 || native_rc=$?
cat "$work/core-native.log"
printf 'CORE_NATIVE RC=%s\n' "$native_rc"
if sudo -n test -s "$work/core-native.root.xml"; then
    sudo -n cat "$work/core-native.root.xml" >"$work/core-native.xml"
fi
~~~

Ожидаются `CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1` и `CLEANUP=PASS`. Проверьте в JUnit по одному исходу для каждой пары ядра и фазы, а также для реального Xray. Укажите, сохранились ли байты конфигураций, восстановились ли ожидаемые комплекты и удалены ли журналы операций.

Опубликуйте один обезличенный `<UTC>_p0-core-native-contracts-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, ОС, версии systemd и бинарников, результаты `PIN`, `CORES`, `CORE_NATIVE`, `CLEANUP` и первую ошибку. При недоступной зависимости, файловой системе с `noexec` или невозможности создать временную службу укажите конкретный блокер и выполните A. Журналы и JUnit оставьте в закрытом каталоге VM. Проверка относится к временной службе в госте.
