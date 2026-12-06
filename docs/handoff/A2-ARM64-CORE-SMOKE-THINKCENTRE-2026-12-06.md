# ThinkCentre · A2 · запуск Xray и sing-box для Linux arm64

Flash проверяет запуск двух закреплённых Linux arm64-артефактов. На машине AArch64 используются сами бинарники, на ThinkCentre amd64 используется QEMU user-mode. Это проверка ELF, запуска и разбора конфигурации. Для нативного ARM64 остаются отдельные системные проверки сети и производительности. Установка в рабочие каталоги и запуск служб не требуются. [Приёмка Xray](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md) · [Приёмка sing-box](https://github.com/1521572-lang/xgw/blob/a1276e909bd100dc8cc1db0dc2ff74f4e399aff7/docs/reports/2026-12-05T223800Z_a2-singbox-1-14-7.md) · [Документация QEMU](https://www.qemu.org/docs/master/user/main.html)

| Поле | Закреплённое значение |
|---|---|
| ID | p0-a2-arm64-core-smoke-2026-12-06-a614229e |
| Кандидат | a614229e791604b0883be53efced28b469858aac |
| Родитель | b18f55e56b0ea899715a82cd2cb9196bd4ad0dfa |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/a2-arm64-core-smoke-20261206 |
| SHA-256 бандла | 7d95f8524cd839878a70d56c1274f9da0a8ae42dce593a8a25854958dc1f0227 |
| SHA-256 Xray 26.11.9 Linux arm64 | 64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be |
| SHA-256 sing-box 1.14.7 Linux arm64 | 281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a |

[Бандл](artifacts/xgw-a2-arm64-core-smoke.bundle)

## Закрепление и запуск

Из полного клона задайте `TASK_SHA` точным коммитом публикации этой карточки и `TEST_PY` абсолютным путём к Python 3.12. При проблеме с закреплением зафиксируйте `PIN=FAIL` или `PIN=BLOCKED`, а остальные фазы отметьте `NOT_RUN`. Для уже доступного доверенного QEMU можно указать абсолютный `QEMU_BIN`. При использовании Ubuntu apt резервный путь только скачивает пакет по имеющимся метаданным и распаковывает его в закрытый временный каталог.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-arm64.XXXXXXXX)
task=docs/handoff/A2-ARM64-CORE-SMOKE-THINKCENTRE-2026-12-06.md
artifact=docs/handoff/artifacts/xgw-a2-arm64-core-smoke.bundle
candidate=a614229e791604b0883be53efced28b469858aac
parent=b18f55e56b0ea899715a82cd2cb9196bd4ad0dfa
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/a2-arm64-core-smoke-20261206
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git \
    refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$TASK_SHA:$artifact" > "$work/code.bundle"
printf '%s  %s\n' 7d95f8524cd839878a70d56c1274f9da0a8ae42dce593a8a25854958dc1f0227 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src" "$work/assets" "$work/home" "$work/tmp"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"

qemu_args=()
qemu_bin=${QEMU_BIN:-}
machine=$(uname -m)
if [[ "$machine" != aarch64 && "$machine" != arm64 ]]; then
    if [[ -z "$qemu_bin" ]]; then
        qemu_bin=$(command -v qemu-aarch64-static || command -v qemu-aarch64 || :)
    fi
    if [[ -z "$qemu_bin" && "$machine" = x86_64 ]] && command -v apt-get >/dev/null \
        && command -v dpkg-deb >/dev/null; then
        mkdir "$work/qemu-package"
        if (cd "$work/qemu-package" && timeout -k 3s 180s apt-get download qemu-user-static); then
            packages=("$work"/qemu-package/qemu-user-static_*.deb)
            if (( ${#packages[@]} == 1 )) && [[ -f "${packages[0]}" ]] \
                && dpkg-deb -x "${packages[0]}" "$work/qemu"; then
                qemu_bin="$work/qemu/usr/bin/qemu-aarch64-static"
            fi
        fi
    fi
    if [[ "$qemu_bin" = /* && -x "$qemu_bin" ]] \
        && timeout -k 3s 15s "$qemu_bin" --version | sed -n '1p'; then
        qemu_args=(--qemu "$qemu_bin")
    else
        printf 'QEMU_VERSION=UNAVAILABLE\n'
    fi
fi

run_smoke() {
    local core=$1 filename=$2 url=$3 digest=$4 rc=0
    local archive="$work/assets/$filename"
    if ! curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 180 --max-filesize 83886080 --output "$archive" "$url"; then
        printf '%s_DOWNLOAD=FAIL\n' "$core"
        return
    fi
    if ! printf '%s  %s\n' "$digest" "$archive" | sha256sum --strict -c -; then
        printf '%s_DIGEST=FAIL\n' "$core"
        return
    fi
    if [[ "$core" = sing-box ]] && command -v gh >/dev/null \
        && gh release verify-asset --help >/dev/null 2>&1 \
        && gh attestation verify --help >/dev/null 2>&1; then
        if ! "$TEST_PY" -I -B "$work/src/docs/helpers/verify_singbox_attestation.py" 1.14.7 "$archive"; then
            printf 'SINGBOX_ATTESTATIONS=FAIL\n'
            return
        fi
    elif [[ "$core" = sing-box ]]; then
        printf 'SINGBOX_ATTESTATIONS=PREVIOUS_REPORT_SAME_DIGEST\n'
    fi
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        PYTHONPATH="$work/src/src" timeout -k 3s 160s "$TEST_PY" -B \
        "$work/src/docs/helpers/arm64_core_smoke.py" "$core" "$archive" "${qemu_args[@]}" \
        > "$work/$core.log" 2>&1 || rc=$?
    cat "$work/$core.log"
    printf '%s_SMOKE_EXIT=%s\n' "$core" "$rc"
}

run_smoke xray Xray-linux-arm64-v8a.zip \
    https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-arm64-v8a.zip \
    64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be
run_smoke sing-box sing-box-1.14.7-linux-arm64.tar.gz \
    https://github.com/SagerNet/sing-box/releases/download/v1.14.7/sing-box-1.14.7-linux-arm64.tar.gz \
    281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Подтверждены коммит ТЗ, SHA-256 бандла, кандидат и родитель. |
| `XRAY_ARM64` | SHA-256 совпадает с закреплённым. Из архива извлечён ELF64 AArch64. Версия 26.11.9 запускается, принимает корректный конфиг и отклоняет неизвестный тип выхода. |
| `SINGBOX_ARM64` | SHA-256 совпадает с закреплённым и подтверждённым прежней аттестацией. Из архива извлечён ELF64 AArch64. Версия 1.14.7 запускается, принимает корректный конфиг и отклоняет неизвестный тип выхода. |

Укажите режим `NATIVE` или `QEMU_USER` и версию QEMU. При отсутствии исполняющей среды сохраните результаты хеша и заголовка ELF, а запуск отметьте `BLOCKED`. При ошибке загрузки одного архива выполните проверку второго.

## Отчёт

Опубликуйте один обезличенный `docs/reports/<UTC>_a2-arm64-core-smoke.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, версии ОС, Python, архитектуру машины и окружения запуска, хеши обоих архивов, исходы проверки ELF, версии и обоих конфигов. При ошибке приведите код и первую обезличенную диагностику. Логи сохраните на ThinkCentre в закрытом каталоге.
