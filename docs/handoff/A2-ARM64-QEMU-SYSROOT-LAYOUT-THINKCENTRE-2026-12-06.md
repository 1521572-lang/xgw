# ThinkCentre · A2 · подготовка AArch64 sysroot для QEMU

Flash повторяет запуск динамического sing-box из чистого временного каталога. В предыдущем проходе `dpkg-deb -x` не создал ссылку `lib → usr/lib`, и тестировщик добавил её вручную. Здесь команды готовят структуру sysroot и проверяют расположение загрузчика до запуска QEMU. Кандидат и бандл закреплены предыдущим ТЗ. [Отчёт A2](https://github.com/1521572-lang/xgw/blob/ad96d9603d2d88d6f3f3d66f7ca9f36dadd2ecda/docs/reports/2026-12-06T1914Z_a2-arm64-qemu-sysroot.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p0-a2-arm64-qemu-sysroot-layout-2026-12-06-46b55e5f |
| Кандидат | 46b55e5fee2686fcc66a6780d2b123787d8d6016 |
| Родитель | 0fd1fbe4da6cba20a7a861bceb10999e6ce4f997 |
| Коммит с бандлом | 87b6d1e3eaa40fb2c4d63c4c2d82bc706db3782a |
| Ветка бандла | refs/heads/test/a2-arm64-qemu-sysroot-20261206 |
| SHA-256 бандла | eb175b4527979121e86fc851eb9e4af961085f5a570765a925e218f4f71728fa |
| SHA-256 sing-box 1.14.7 Linux arm64 | 281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a |
| SHA-256 libc6 2.39-0ubuntu8 arm64 | 04d7cb73e608b41713b63ef915577f7f5d75e95b1b33174e82e05687fdb6cfaf |

Укажите `TASK_SHA` точным коммитом публикации этого ТЗ. Задайте абсолютные пути в `TEST_PY` и `QEMU_BIN` к Python 3.12 и доверенному QEMU AArch64 из предыдущего прогона. Выполняйте обычным пользователем на ThinkCentre amd64 из полного клона XGW. Пакеты распаковываются во временный каталог.

~~~bash
set -euo pipefail
umask 077
[[ "$(uname -m)" = x86_64 && "$EUID" -ne 0 ]]
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${QEMU_BIN:?}" = /* && -x "$QEMU_BIN" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-sysroot-layout.XXXXXXXX)
task=docs/handoff/A2-ARM64-QEMU-SYSROOT-LAYOUT-THINKCENTRE-2026-12-06.md
artifact=docs/handoff/artifacts/xgw-a2-arm64-qemu-sysroot.bundle
artifact_sha=87b6d1e3eaa40fb2c4d63c4c2d82bc706db3782a
candidate=46b55e5fee2686fcc66a6780d2b123787d8d6016
parent=0fd1fbe4da6cba20a7a861bceb10999e6ce4f997
ref=refs/heads/test/a2-arm64-qemu-sysroot-20261206
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git \
    refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" merge-base --is-ancestor "$artifact_sha" "$TASK_SHA"
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$artifact_sha:$artifact" > "$work/code.bundle"
printf '%s  %s\n' eb175b4527979121e86fc851eb9e4af961085f5a570765a925e218f4f71728fa \
    "$work/code.bundle" | sha256sum --strict -c -
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src" "$work/home" "$work/tmp"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
printf 'PIN=PASS\n'

get_asset() {
    local file=$1 url=$2 digest=$3
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 180 --max-filesize 83886080 --output "$file" "$url"
    printf '%s  %s\n' "$digest" "$file" | sha256sum --strict -c -
}

libc="$work/libc6_2.39-0ubuntu8_arm64.deb"
singbox="$work/sing-box-1.14.7-linux-arm64.tar.gz"
get_asset "$libc" \
    https://ports.ubuntu.com/ubuntu-ports/pool/main/g/glibc/libc6_2.39-0ubuntu8_arm64.deb \
    04d7cb73e608b41713b63ef915577f7f5d75e95b1b33174e82e05687fdb6cfaf
get_asset "$singbox" \
    https://github.com/SagerNet/sing-box/releases/download/v1.14.7/sing-box-1.14.7-linux-arm64.tar.gz \
    281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a
sysroot="$work/arm64 sysroot"
mkdir "$sysroot"
dpkg-deb -x "$libc" "$sysroot"
if [[ ! -e "$sysroot/lib" && ! -L "$sysroot/lib" ]]; then
    ln -s usr/lib "$sysroot/lib"
fi
loader=$(realpath -e -- "$sysroot/lib/ld-linux-aarch64.so.1")
[[ "$loader" = "$sysroot/"* && -f "$loader" ]]
printf 'SYSROOT_LAYOUT=PASS\n'
timeout -k 3s 15s "$QEMU_BIN" --version | sed -n '1p'
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    PYTHONPATH="$work/src/src" timeout -k 3s 160s "$TEST_PY" -B \
    "$work/src/docs/helpers/arm64_core_smoke.py" sing-box "$singbox" \
    --qemu "$QEMU_BIN" --sysroot "$sysroot"
~~~

`SYSROOT_LAYOUT=PASS` означает, что загрузчик разрешился в обычный файл внутри свежего sysroot. Для `SINGBOX_ARM64=PASS` нужны код 0 и отметки `QEMU_SYSROOT=EXPLICIT`, `VERSION=PASS` для 1.14.7, `VALID_CONFIG=PASS`, `INVALID_CONFIG=PASS` и `RUNTIME=PASS`. При недоступном артефакте или QEMU укажите `BLOCKED`. При несовпадении хеша или ожидаемого результата укажите `FAIL`. В отчёте `docs/reports/<UTC>_a2-arm64-qemu-sysroot-layout.md` запишите SHA ТЗ, кандидата, бандла и архивов, версию QEMU, результаты трёх фаз и первую обезличенную ошибку.
