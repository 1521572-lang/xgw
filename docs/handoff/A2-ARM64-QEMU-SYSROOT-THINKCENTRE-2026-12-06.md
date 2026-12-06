# ThinkCentre · A2 · AArch64 sysroot для QEMU

В принятом прогоне динамический sing-box запустился через временный AArch64 sysroot и обёртку QEMU. Кандидат принимает sysroot явным аргументом и передаёт QEMU параметр `-L`. Flash повторяет запуск с теми же артефактами и с самим исполняемым файлом QEMU. Проверка не требует установки пакетов или изменения шлюза. [Отчёт A2](https://github.com/1521572-lang/xgw/blob/069c06d4de3ae4da05326b36923bec997d0312d3/docs/reports/2026-12-06T1856Z_a2-arm64-core-smoke.md) · [Пакет Ubuntu arm64](https://packages.ubuntu.com/noble/arm64/libc6/download)

| Поле | Закреплённое значение |
|---|---|
| ID | p0-a2-arm64-qemu-sysroot-2026-12-06-46b55e5f |
| Кандидат | 46b55e5fee2686fcc66a6780d2b123787d8d6016 |
| Родитель | 0fd1fbe4da6cba20a7a861bceb10999e6ce4f997 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/a2-arm64-qemu-sysroot-20261206 |
| SHA-256 бандла | eb175b4527979121e86fc851eb9e4af961085f5a570765a925e218f4f71728fa |
| SHA-256 Xray 26.11.9 Linux arm64 | 64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be |
| SHA-256 sing-box 1.14.7 Linux arm64 | 281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a |
| SHA-256 libc6 2.39-0ubuntu8 arm64 | 04d7cb73e608b41713b63ef915577f7f5d75e95b1b33174e82e05687fdb6cfaf |

[Бандл](artifacts/xgw-a2-arm64-qemu-sysroot.bundle)

## Закрепление и запуск

Из полного клона задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12. Выполняйте обычным пользователем на ThinkCentre amd64. Используйте тот же доверенный QEMU AArch64, что и в предыдущем прогоне. Если бинарник находится вне PATH, задайте абсолютный `QEMU_BIN`. При проблеме с закреплением зафиксируйте `PIN=FAIL` или `PIN=BLOCKED`, а остальные фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-arm64-sysroot.XXXXXXXX)
task=docs/handoff/A2-ARM64-QEMU-SYSROOT-THINKCENTRE-2026-12-06.md
artifact=docs/handoff/artifacts/xgw-a2-arm64-qemu-sysroot.bundle
candidate=46b55e5fee2686fcc66a6780d2b123787d8d6016
parent=0fd1fbe4da6cba20a7a861bceb10999e6ce4f997
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/a2-arm64-qemu-sysroot-20261206
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git \
    refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$TASK_SHA:$artifact" > "$work/code.bundle"
printf '%s  %s\n' eb175b4527979121e86fc851eb9e4af961085f5a570765a925e218f4f71728fa \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src" "$work/assets" "$work/home" "$work/tmp"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"

qemu_bin=${QEMU_BIN:-}
if [[ -z "$qemu_bin" ]]; then
    qemu_bin=$(command -v qemu-aarch64-static || command -v qemu-aarch64 || :)
fi
if [[ "$(uname -m)" != x86_64 || "$qemu_bin" != /* || ! -x "$qemu_bin" ]]; then
    printf 'QEMU_USER=BLOCKED (amd64 with trusted qemu-aarch64 required)\n'
    exit 0
fi
if ! timeout -k 3s 15s "$qemu_bin" --version | sed -n '1p'; then
    printf 'QEMU_USER=BLOCKED (qemu-aarch64 version check failed)\n'
    exit 0
fi

get_asset() {
    local file=$1 url=$2 digest=$3
    if ! curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 180 --max-filesize 83886080 --output "$file" "$url"; then
        printf '%s DOWNLOAD=BLOCKED\n' "${file##*/}"
        return 2
    fi
    if ! printf '%s  %s\n' "$digest" "$file" | sha256sum --strict -c -; then
        printf '%s DIGEST=FAIL\n' "${file##*/}"
        return 1
    fi
}

invoke() {
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        PYTHONPATH="$work/src/src" timeout -k 3s 160s "$TEST_PY" -B \
        "$work/src/docs/helpers/arm64_core_smoke.py" "$@" --qemu "$qemu_bin"
}

xray="$work/assets/Xray-linux-arm64-v8a.zip"
singbox="$work/assets/sing-box-1.14.7-linux-arm64.tar.gz"
libc="$work/assets/libc6_2.39-0ubuntu8_arm64.deb"
sysroot="$work/arm64 sysroot"
if get_asset "$xray" \
    https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-arm64-v8a.zip \
    64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be; then
    rc=0
    invoke xray "$xray" > "$work/xray.log" 2>&1 || rc=$?
    cat "$work/xray.log"
    printf 'XRAY_ARM64_EXIT=%s\n' "$rc"
else
    printf 'XRAY_ARM64=NOT_RUN (asset unavailable or digest differs)\n'
fi

if ! get_asset "$singbox" \
    https://github.com/SagerNet/sing-box/releases/download/v1.14.7/sing-box-1.14.7-linux-arm64.tar.gz \
    281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a; then
    printf 'SINGBOX_ARM64=NOT_RUN (asset unavailable or digest differs)\n'
    exit 0
fi
rc=0
invoke sing-box "$singbox" --sysroot "$work/nonexistent" > "$work/invalid.log" 2>&1 || rc=$?
cat "$work/invalid.log"
if (( rc == 1 )) && grep -Fq -- '--sysroot must identify an existing directory' "$work/invalid.log"; then
    printf 'BAD_SYSROOT=PASS\n'
else
    printf 'BAD_SYSROOT=FAIL (exit %s)\n' "$rc"
fi

if ! get_asset "$libc" \
    https://ports.ubuntu.com/ubuntu-ports/pool/main/g/glibc/libc6_2.39-0ubuntu8_arm64.deb \
    04d7cb73e608b41713b63ef915577f7f5d75e95b1b33174e82e05687fdb6cfaf \
    || ! dpkg-deb -x "$libc" "$sysroot"; then
    printf 'SINGBOX_ARM64=NOT_RUN (sysroot unavailable)\n'
    exit 0
fi
rc=0
invoke sing-box "$singbox" --sysroot "$sysroot" > "$work/sing-box.log" 2>&1 || rc=$?
cat "$work/sing-box.log"
printf 'SINGBOX_ARM64_EXIT=%s\n' "$rc"
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Подтверждены коммит ТЗ, SHA-256 бандла, кандидат и родитель. |
| `XRAY_ARM64` | Xray стартует напрямую через QEMU, версия совпадает, корректный и ошибочный конфиги распознаны. |
| `BAD_SYSROOT` | Несуществующая директория отклоняется до запуска ядра с понятной диагностикой. |
| `SINGBOX_ARM64` | Хеш sysroot совпадает. Sing-box с аргументом `--sysroot` запускается в очищенном окружении, выдаёт `QEMU_SYSROOT=EXPLICIT` и проходит проверки версии и двух конфигов. Хеш ядра совпадает с ранее аттестованным. |

## Отчёт

Опубликуйте один обезличенный `docs/reports/<UTC>_a2-arm64-qemu-sysroot.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, архитектуру хоста, версии ОС, QEMU и Python, хеши всех трёх архивов, исходы четырёх фаз и первую обезличенную ошибку. Логи сохраните на ThinkCentre в закрытом каталоге.
