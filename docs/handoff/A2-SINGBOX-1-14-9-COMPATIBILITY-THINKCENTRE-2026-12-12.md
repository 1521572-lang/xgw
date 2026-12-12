# ThinkCentre · A2 · совместимость sing-box 1.14.9

Проверка происхождения закончилась с PASS для обеих архитектур. В этом проходе Flash сравнивает 1.14.7 и 1.14.9 в отдельной Ubuntu 24.04 amd64, проверяет смену поколений с разными бинарниками и выполняет проверку arm64 через QEMU. Установка по умолчанию остаётся на 1.14.7. [Отчёт происхождения](https://github.com/1521572-lang/xgw/blob/2657879572b02d06736c87308255523638468cf8/docs/reports/2026-12-12T1630Z_a2-singbox-1-14-9-provenance.md) · [Выпуск 1.14.9](https://github.com/SagerNet/sing-box/releases/tag/v1.14.9)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `a2-singbox-1-14-9-compatibility-2026-12-12-3f6b8891` |
| Кандидат | `3f6b8891b18527f63adf0d72f6d57e0cfc5fb7bb` |
| Родитель и предок бандла | `5dbc85a8ca7e6be7ada56189f57840f76e9ff7c4` |
| Ссылка внутри бандла | `refs/heads/test/a2-singbox-1-14-9-compatibility-20261212` |
| SHA-256 бандла | `0d82776bec27015611f3fb4e001f04ef6c366bfeb0420c31fbf5152be06c3217` |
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
code=3f6b8891b18527f63adf0d72f6d57e0cfc5fb7bb
parent=5dbc85a8ca7e6be7ada56189f57840f76e9ff7c4
ref=refs/heads/test/a2-singbox-1-14-9-compatibility-20261212
card=docs/handoff/A2-SINGBOX-1-14-9-COMPATIBILITY-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-a2-singbox-1-14-9-compatibility.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-sb-compat.XXXXXXXX)
input="$pin_dir/input"
mkdir "$input"
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 0d82776bec27015611f3fb4e001f04ef6c366bfeb0420c31fbf5152be06c3217 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor 8176b597e847087b10291503575ef1614989fd27 "$code"
git -C "$repo" diff --quiet "$parent" "$code" -- src/xgw/config.py packaging/
git -C "$repo" archive -o "$input/source.tar" "$code"
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/image.sha256"
sha256sum --strict -c "$pin_dir/image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/compatibility.qcow2"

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
get_asset sing-box-1.14.9-linux-arm64.tar.gz \
    4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505 \
    https://github.com/SagerNet/sing-box/releases/download/v1.14.9/sing-box-1.14.9-linux-arm64.tar.gz
get_asset Xray-linux-64.zip \
    b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 \
    https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-64.zip
(cd "$input" && sha256sum --strict -c assets.sha256 && sha256sum source.tar >source.tar.sha256)
~~~

## B. Контракты и конфигурации

В VM укажите `XGW_A2_INPUT` для перенесённого каталога и `TEST_PY` для окружения с pytest. Все последующие блоки используют переменные этой оболочки. Отдельно запишите недостающую зависимость каждой заблокированной фазы и выполните остальные доступные фазы.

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
rc=0
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root" \
    PYTHONPATH="$PYTHONPATH" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 18m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -v --tb=short --junitxml="$work/contracts.xml" tests/test_singbox_attestation.py \
    tests/test_singbox.py tests/test_singbox_generations.py tests/test_freepool.py \
    >"$work/contracts.log" 2>&1 || rc=$?
printf 'CONTRACTS RC=%s\n' "$rc"
~~~

Проверьте конфигурацию временной пробы FreePool отдельно от основного моста. Здесь используется синтетический профиль Hysteria 2 и только команда проверки конфигурации.

~~~bash
for version in 1.14.7 1.14.9; do
    rc=0
    timeout -k 5s 45s "$TEST_PY" -B - "$work/sing-box-$version" <<'PY' || rc=$?
import sys
from pathlib import Path
from xgw.config import Config
from xgw.freepool.models import Backend, Variant
from xgw.freepool.probe import singbox_config
from xgw.generator.singbox import validate_config
from xgw.parsers.hysteria2 import parse

raw = parse("hy2://fixture-token@pool.test:443?sni=pool.test")
assert raw.singbox is not None
variant = Variant(
    provider="fixture", backend=Backend.SINGBOX, protocol="hysteria2", host="pool.test",
    address="", port=443, transport="udp", name="fixture", country_hint="",
    singbox={"main": raw.singbox.main, "extra": raw.singbox.extra},
)
config = singbox_config(variant, Config(), 18080, "fixture-secret", {"pool.test": ["192.0.2.10"]})
assert config is not None
ok, detail = validate_config(config, Path(sys.argv[1]))
assert ok, detail
PY
    printf 'FREEPOOL_CONFIG_%s RC=%s\n' "$version" "$rc"
done
~~~

Прогоны реальных протоколов используют лишь отдельное сетевое пространство имён. Локальный адрес из тестового диапазона даёт WireGuard тестовый адрес вне 127.0.0.0/8. В каждой версии выполните 9 из 9 случаев, включая конфигурацию только с WireGuard endpoint, передачу через туннель WireGuard и отклонение неверной конфигурации.

~~~bash
for version in 1.14.7 1.14.9; do
    rc=0
    sudo -n env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PYTHONPATH" \
        XGW_XRAY_BIN="$xray" XGW_SINGBOX_BIN="$work/sing-box-$version" \
        XGW_SINGBOX_TEST_VERSION="$version" \
        timeout -k 10s 12m unshare --net --mount --pid --fork --kill-child=KILL --mount-proc \
        /bin/bash -euc '
            ip link set lo up
            ip address add 192.0.2.10/24 dev lo
            exec "$1" -B -P -u -m pytest -o addopts= -p no:cacheprovider -v -rs \
                --basetemp="$2/pytest-live-$3" --junitxml="$2/live-$3.xml" tests/test_singbox_live.py
        ' xgw-sb-live "$TEST_PY" "$work" "$version" >"$work/live-$version.log" 2>&1 || rc=$?
    printf 'LIVE_%s RC=%s\n' "$version" "$rc"
done
~~~

## C. Переход между версиями и восстановление

Проверьте передачу через действующий 1.14.7, переход на 1.14.9 и обратный переход на 1.14.7. Помощник подтверждает реальный ELF каждого запущенного поколения через `/proc`. Два обычных периода завершения старых соединений составляют 300 секунд каждый. В отдельных запусках с теми же бинарниками проверьте восстановление при потере подтверждения от тестового Xray. `ROLLBACK_REMOVED` подтверждает очистку. `ROLLBACK_PRESENT` и `ROLLBACK_UNREADABLE` подтверждают сохранение нужного поколения при неопределённом состоянии и очистку процессов по выходе из стенда.

~~~bash
handoff() {
    local phase=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        PYTHONPATH="$PYTHONPATH" \
        timeout -k 15s 14m "$TEST_PY" -B -P -u -m docs.helpers.singbox_loopback_handoff \
        "$work/$phase" "$xray" "$work/sing-box-1.14.7" \
        --next-singbox "$work/sing-box-1.14.9" "$@" >"$work/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
handoff mixed --full-drain
for state in removed present unreadable; do
    handoff "rollback-$state" --rollback "$state"
done
~~~

Для `HANDOFF=PASS` требуются подтверждения ELF обоих поколений, `HANDOFF_BLUE_PATH`, `HANDOFF_GREEN_PATH`, `RETURN_BLUE_PATH`, очистка обоих поколений и `FULL_DRAIN=PASS`. Проверьте прежний Xray PID, обратный переход и отсутствие оставшихся тестовых процессов.

## D. Hysteria 2 и Linux arm64

Выполните принятый сценарий M1 для обеих версий в той же VM. Сравните только пары с совпадающей скоростью отправки и положительным результатом локального UDP. Укажите число сопоставимых пар, скорость приёма, потери, джиттер и загрузку CPU. Замер локальный. [Предыдущий сценарий M1](https://github.com/1521572-lang/xgw/blob/a75827f9fa3b98797ac7aca1b399a30ad4e3120b/docs/handoff/M1-HYSTERIA2-GRO-VM-THINKCENTRE-2026-12-08.md#c-hysteria-2) · [Описание выхода Hysteria 2](https://sing-box.sagernet.org/configuration/outbound/hysteria2/)

~~~bash
for version in 1.14.7 1.14.9; do
    rc=0
    sudo -n env LC_ALL=C "PYTHONPATH=$PWD/src:$PWD/docs/helpers" \
        timeout --signal=INT --kill-after=20s 360s unshare --net --mount --propagation private -- \
        /usr/bin/python3 -P -B docs/helpers/m1_hysteria2_gro_vm.py \
        --sing-box "$work/sing-box-$version" --sing-box-version "$version" \
        >"$work/hy2-$version.json" 2>"$work/hy2-$version.log" || rc=$?
    printf 'HY2_%s RC=%s\n' "$version" "$rc"
done
~~~

Для arm64 используйте доверенный `QEMU_BIN` из принятого стенда. Укажите `XGW_ARM64_SYSROOT` с абсолютным путём к чистому AArch64 sysroot, если бинарнику нужен динамический загрузчик. Для статического ELF проверьте `version`, принятие корректного конфига и отклонение ошибочного прямо в QEMU. [Настройка sysroot](https://github.com/1521572-lang/xgw/blob/2f2575c1ef0a9e75bc5b7a291ec1388dc416fa4e/docs/reports/2026-12-06T1935Z_a2-arm64-qemu-sysroot-layout.md)

~~~bash
[[ "${QEMU_BIN:?Укажите абсолютный путь к QEMU AArch64}" = /* && -x "$QEMU_BIN" ]]
sysroot=()
if [[ -n "${XGW_ARM64_SYSROOT:-}" ]]; then
    [[ "$XGW_ARM64_SYSROOT" = /* && -d "$XGW_ARM64_SYSROOT" ]]
    sysroot=(--sysroot "$XGW_ARM64_SYSROOT")
fi
rc=0
timeout -k 5s 160s "$TEST_PY" -B docs/helpers/arm64_core_smoke.py sing-box \
    "$XGW_A2_INPUT/sing-box-1.14.9-linux-arm64.tar.gz" --singbox-version 1.14.9 \
    --qemu "$QEMU_BIN" "${sysroot[@]}" >"$work/arm64.log" 2>&1 || rc=$?
printf 'ARM64 RC=%s\n' "$rc"
~~~

## E. Отчёт и отдельное решение о версии

Опубликуйте один обезличенный `<UTC>_a2-singbox-1-14-9-compatibility.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите ID, SHA ТЗ, кандидата, родителя и бандла, версии обоих sing-box, привязку каждого поколения к ELF, фазы `PIN`, `CONTRACTS`, обе `FREEPOOL_CONFIG`, обе `LIVE`, `HANDOFF`, `ROLLBACK`, обе `HY2` и `ARM64`. Укажите число тестов и первую ошибку. После остановки VM сверьте `sha256sum --strict -c "$pin_dir/image.sha256"` на хосте. Сохраните локально журналы, JUnit и сводки UDP, затем удалите временный производный диск.

Отдельно зафиксируйте, что в принятых ELF обеих архитектур указан Go 1.26.11, и запишите статус разбора применимости исправлений к используемым профилям. Проверка совместимости проходит на локальных фикстурах. Решение о переходе базовой версии принимается после неё с учётом бюллетеня Go. [Исправления Go 1.26.12](https://go.dev/doc/devel/release#go1.26.12)
