# ThinkCentre · P2 · защита обновления ядер при установке XGW

На `c1ae9557` принята общая блокировка штатных обновлений ядер. Прошли 328 проверок, включая штатные команды `update-xray`, `update-singbox` и пять нативных проверок. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d606cf6ceb3d856bb2ee01139fe8b66e0e205a14/docs/reports/2026-12-09T1813Z_p2-pinned-core-update-lock.md)

После подтверждения установщик берёт общую блокировку ядер, сверяет очередь и журналы восстановления и перечитывает установленные версии. Он удерживает блокировку во время системного этапа и освобождает её до сетевого этапа, который может запускать загрузочные службы. Если задание уже принято или требуется восстановление, установщик оставляет запрос и журналы для штатной обработки.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-install-core-guard-2026-12-09-7e68badb` |
| Кандидат | `7e68badbe8549cabb52a4bf9fcd7abeb4870e97e` |
| Родитель и предок бандла | `6c9a2d0cb92fa80698f19f0852f4dcb100949a20` |
| Ветка бандла | `refs/heads/test/p2-install-core-guard-20261209` |
| SHA-256 бандла | `f9497f50b8df23e44fa428278ef91229e92176beaa9ef47896419643743bd5bc` |

## A. Стенд и закрепление

Выполните три блока последовательно в одном сеансе Bash в одноразовой VM Ubuntu 24.04 amd64 с systemd. Войдите через консоль или cloud-init как обычный пользователь. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. При подготовке скрипта гостя сохраните первую строку `#!/usr/bin/env bash`.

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
parent=6c9a2d0cb92fa80698f19f0852f4dcb100949a20
candidate=7e68badbe8549cabb52a4bf9fcd7abeb4870e97e
ref=refs/heads/test/p2-install-core-guard-20261209
card=docs/handoff/P2-INSTALL-CORE-GUARD-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-install-core-guard.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-install-core-guard.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' f9497f50b8df23e44fa428278ef91229e92176beaa9ef47896419643743bd5bc \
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

## B. Установка и параллельные обновления

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_R05_HOST_NETNS -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase BINARY 240s tests/test_binary.py
phase OPS 480s tests/test_ops.py -k update
phase SINGBOX 480s tests/test_singbox.py
phase INSTALL 1800s tests/test_install.py
~~~

- `INSTALL`. В момент подтверждения создайте запрос панели или журнал прерванного обновления. Установка должна вернуть `1` до записи журнала установки и файлов ядер. Сверьте содержимое запроса или журнала с исходным.
- `INSTALL`. На фикстуре измените принятую версию во время подтверждения. Системный этап должен получить новую установленную версию, а параллельная постановка задания должна вернуть ответ о занятой блокировке. Сетевой этап должен снова иметь возможность взять блокировку. Повторите полный набор установки с лимитом 1800 секунд.
- `CORES`, `OPS`, `SINGBOX` и `BINARY`. Повторите ожидание задания, отказ параллельных команд, возврат после ошибки, штатные обновления и проверку архивов.

## C. Изолированная служба systemd

Укажите пути к архивам Linux amd64 в переменных `XRAY_ARCHIVE` и `SINGBOX_ARCHIVE`. Для запуска нужны `sudo -n` внутри гостя и интерпретатор с pytest, доступный службе без `CAP_DAC_OVERRIDE`. Если `TEST_PY` находится в закрытом домашнем каталоге, укажите такой интерпретатор через `NATIVE_PY`. [Xray 26.11.9](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9) · [sing-box 1.14.7](https://github.com/SagerNet/sing-box/releases/tag/v1.14.7)

~~~bash
native_rc=0
timeout -k 10s 300s bash -euo pipefail -s -- "$work" "${NATIVE_PY:-$TEST_PY}" "$PWD" \
    "${XRAY_ARCHIVE:-}" "${SINGBOX_ARCHIVE:-}" \
    >"$work/core-native.log" 2>&1 <<'NATIVE' || native_rc=$?
work=$1
native_py=$2
source=$3
[[ "$native_py" = /* && -x "$native_py" ]]
archive_xray=${4:?Укажите абсолютный путь к архиву Xray Linux amd64}
archive_singbox=${5:?Укажите абсолютный путь к архиву sing-box Linux amd64}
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
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
    /usr/bin/python3 -I -B "$source/docs/helpers/core_boot_native_vm.py" \
    --python "$native_py" --xray "$work/cores/xray" --sing-box "$work/cores/sing-box" \
    --junit "$work/core-native.root.xml"
NATIVE
cat "$work/core-native.log"
printf 'CORE_NATIVE RC=%s\n' "$native_rc"
if sudo -n test -s "$work/core-native.root.xml"; then
    sudo -n cat "$work/core-native.root.xml" >"$work/core-native.xml"
fi
~~~

Ожидаются `CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1` и `CLEANUP=PASS`. Повторите сохранение запроса другого ядра в фазе `verified`, пустую очередь в `activating` и проверку прав блокировки `0600`. Если фаза C упёрлась в зависимость среды, укажите её и приложите исходы доступных фаз.

Оформите один обезличенный отчёт `<UTC>_p2-install-core-guard.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, версии systemd и бинарников, результаты фаз, очистку временного каталога и юнита, первую ошибку. Журналы и JUnit оставьте в закрытом каталоге VM.
