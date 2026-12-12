# ThinkCentre · A2 · готовность процессов в живых тестах sing-box

Приёмка 1.14.9 подтвердила мост, обратный переход на 1.14.7, три отката и запуск arm64. Обе версии прошли девять локальных сценариев. В отдельных запусках были сбои готовности при запуске Xray и SIGHUP. Для WireGuard тестовой сети потребовался маршрут по умолчанию через loopback. [Отчёт совместимости](https://github.com/1521572-lang/xgw/blob/1aea780b89a8f9c33791581ee04554b4208fa530/docs/reports/2026-12-12T1645Z_a2-singbox-1-14-9-compatibility.md)

Кандидат меняет только `tests/test_singbox_live.py`. Тесты сверяют готовность TCP-входов при запуске, а перед SIGHUP выполняют два завершённых HTTP/1.1-запроса по одному сокету. После появления второго входа требуется фактическое закрытие прежнего соединения. Таймаут считается сбоем. Приёмка повторяет только живые тесты двух подтверждённых версий.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `a2-singbox-live-readiness-2026-12-12-95f365fa` |
| Кандидат | `95f365fa0944a60f39c34212ef3011c85dc8575e` |
| Родитель и предок бандла | `e909ec615cef199104e801ef5d7d3227154bcf5d` |
| Ссылка внутри бандла | `refs/heads/test/a2-singbox-live-readiness-20261212` |
| SHA-256 бандла | `a5c9ddab9c49736f64cdd5f348bbfa5bf6f76e7652a9ad48c1ff6805a4498b20` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление и подготовка

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE` с принятым qcow2. Используйте оригинальные архивы из A2. Если локальной копии нет, получите файл у издателя и сверьте хеш до переноса. Передайте каталог `input` в гостя через локальный обмен. Запустите производный диск без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=95f365fa0944a60f39c34212ef3011c85dc8575e
parent=e909ec615cef199104e801ef5d7d3227154bcf5d
ref=refs/heads/test/a2-singbox-live-readiness-20261212
card=docs/handoff/A2-SINGBOX-LIVE-READINESS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-a2-singbox-live-readiness.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-sb-compat.XXXXXXXX)
input="$pin_dir/input"
mkdir "$input"
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a5c9ddab9c49736f64cdd5f348bbfa5bf6f76e7652a9ad48c1ff6805a4498b20 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor 3f6b8891b18527f63adf0d72f6d57e0cfc5fb7bb "$code"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = tests/test_singbox_live.py
git -C "$repo" archive -o "$input/source.tar" "$code"
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/image.sha256"
sha256sum --strict -c "$pin_dir/image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/live-readiness.qcow2"

get_asset() {
    local file=$1 digest=$2 url=$3
    if [[ -n "${XGW_A2_ASSETS:-}" && -f "$XGW_A2_ASSETS/$file" ]]; then
        cp -- "$XGW_A2_ASSETS/$file" "$input/$file"
    else
        curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
            --max-time 180 --retry 1 --retry-max-time 365 --max-filesize 83886080 \
            -o "$input/$file" "$url"
    fi
    printf '%s  %s\n' "$digest" "$file" >>"$input/assets.sha256"
}
get_asset sing-box-1.14.7-linux-amd64.tar.gz \
    f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a \
    https://github.com/SagerNet/sing-box/releases/download/v1.14.7/sing-box-1.14.7-linux-amd64.tar.gz
get_asset sing-box-1.14.9-linux-amd64.tar.gz \
    24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33 \
    https://github.com/SagerNet/sing-box/releases/download/v1.14.9/sing-box-1.14.9-linux-amd64.tar.gz
get_asset Xray-linux-64.zip \
    b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 \
    https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-64.zip
(cd "$input" && sha256sum --strict -c assets.sha256 && sha256sum source.tar >source.tar.sha256)
~~~

## B. Запуск в принятой VM

В VM укажите `XGW_A2_INPUT` для перенесённого каталога и `TEST_PY` для окружения с pytest. Все последующие блоки используют переменные этой оболочки. Подготовьте тестовое окружение с pytest и инструменты curl, ip и unshare на производном диске.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "${XGW_A2_INPUT:?Укажите каталог переданных файлов}" = /* ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest}" = /* && -x "$TEST_PY" ]]
work=$(mktemp -d /var/tmp/xgw-sb-runtime.XXXXXXXX)
mkdir "$work/source" "$work/home" "$work/xray"
(cd "$XGW_A2_INPUT" && sha256sum --strict -c -- source.tar.sha256 assets.sha256)
tar -xf "$XGW_A2_INPUT/source.tar" -C "$work/source"
cd "$work/source"
bash docs/helpers/noble_vm_baseline.sh
export PYTHONPATH="$PWD:$PWD/src:$PWD/tests"
for version in 1.14.7 1.14.9; do
    name="sing-box-$version-linux-amd64"
    tar -xOf "$XGW_A2_INPUT/$name.tar.gz" -- "$name/sing-box" >"$work/sing-box-$version"
    chmod 0700 "$work/sing-box-$version"
    test "$("$work/sing-box-$version" version | sed -n '1p')" = "sing-box version $version"
done
"$TEST_PY" -B - "$XGW_A2_INPUT/Xray-linux-64.zip" "$work/xray" <<'PY'
import sys
from pathlib import Path
from xgw.xraycore.binary import _extract_release

source, dest = map(Path, sys.argv[1:])
_extract_release(source.read_bytes(), dest)
(dest / "xray").chmod(0o700)
PY
xray="$work/xray/xray"
"$xray" version | sed -n '1p'
~~~

## C. Повторы с холодным запуском

Выполните три полных прогона для каждой версии. Каждому запуску нужен собственный netns. Маршрут через `lo` действует только внутри namespace, чтобы WireGuard получил интерфейс по умолчанию. Запишите исход **каждой** попытки, включая остановленный по таймауту процесс. Критерий `LIVE=PASS` — 9 из 9 в каждом из шести запусков.

~~~bash
for version in 1.14.7 1.14.9; do
    for attempt in 1 2 3; do
        rc=0
        sudo -n env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PYTHONPATH" \
            XGW_XRAY_BIN="$xray" XGW_SINGBOX_BIN="$work/sing-box-$version" \
            XGW_SINGBOX_TEST_VERSION="$version" \
            timeout -k 10s 12m unshare --net --mount --pid --fork --kill-child=KILL --mount-proc \
            /bin/bash -euc '
                ip link set lo up
                ip address add 192.0.2.10/24 dev lo
                ip route replace default dev lo
                exec "$1" -B -P -u -m pytest -o addopts= -p no:cacheprovider -v -rs \
                    --basetemp="$2/pytest-live-$3-$4" --junitxml="$2/live-$3-$4.xml" \
                    tests/test_singbox_live.py
            ' xgw-sb-live "$TEST_PY" "$work" "$version" "$attempt" \
            >"$work/live-$version-$attempt.log" 2>&1 || rc=$?
        printf 'LIVE_%s_ATTEMPT_%s RC=%s\n' "$version" "$attempt" "$rc"
    done
done
~~~

Проверьте по каждому JUnit исходы `test_vless_over_tcp_goes_through_sing_box`, `test_sighup_reloads_the_config_but_cuts_every_open_connection` и `test_wireguard_server_description_connects_to_a_sing_box_wireguard_server`. Если SIGHUP сохраняет живое соединение, зафиксируйте фактическое поведение и версию.

## D. Отчёт

После остановки VM сверьте хеш принятого образа командой `sha256sum --strict -c "$pin_dir/image.sha256"` на хосте. Сохраните сведения об исходах и завершении процессов, затем удалите временный производный диск.

Опубликуйте один обезличенный `<UTC>_a2-singbox-live-readiness.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите ID, SHA ТЗ, кандидата, родителя и бандла. Укажите версии ядер, исход `PIN`, результат каждой фазы `LIVE`, числа успешных и пропущенных, первую ошибку и итог сверки образа. Журналы и JUnit оставьте локально. Совместимость поколений и ARM64 уже подтверждены в предыдущем отчёте. Базовая версия 1.14.7, решение о её изменении принимает владелец.
