# ThinkCentre · P1 · Версия Go в официальных сборках sing-box

Снимите метаданные четырёх закреплённых архивов sing-box 1.14.7 и 1.14.9 для Linux amd64 и arm64.
Помощник сверяет SHA-256, запускает проверенный `go version -m -json` и сопоставляет
пакет, архитектуру и коммит сборки. Файлы sing-box читаются как данные в одноразовой VM.
Проверка поддерживает решение о базовой версии при уже принятой совместимости и смене поколений.
[Предыдущая приёмка sing-box](https://github.com/1521572-lang/xgw/blob/9cde32f3980b75b3f9ec69232f3d65d6cfa72760/docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md) ·
[Команда Go version](https://pkg.go.dev/cmd/go#hdr-Print_Go_version) ·
[Бюллетень Go от 8 декабря](https://groups.google.com/g/golang-announce/c/m-SiZ8ZdQyI/m/aUSQXs10AQAJ).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-singbox-go-inventory-2026-12-17-80b3fe0e` |
| Предыдущий отчёт очереди | `1042711d4d2efe22b59d2d6984215093ba2230a1` |
| Кандидат | `80b3fe0e29ded040a637b85b44d35aec1fdd5017` |
| Родитель и предок бандла | `52f1fcb842a47f2f49f18594b17d89f4f19dd9b5` |
| Ветка бандла | `refs/heads/codex/singbox-go-inventory-20261217` |
| SHA-256 бандла | `c10b8541be435228b65aee977833f0b105f03360ea45b9c0445743a059755ae1` |
| SHA-256 candidate.tar | `2359c5d58104c05ffef039f59acd4d9539c3ad9aad7635238d4d4bfa9ebc83ec` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки
и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Запустите копию VM без сетевого адаптера.
Ведите последовательный журнал с загрузки. Входы из разделов A и B передайте на отдельном диске
только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=80b3fe0e29ded040a637b85b44d35aec1fdd5017
parent=52f1fcb842a47f2f49f18594b17d89f4f19dd9b5
report=1042711d4d2efe22b59d2d6984215093ba2230a1
ref=refs/heads/codex/singbox-go-inventory-20261217
card=docs/handoff/P1-SINGBOX-GO-INVENTORY-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-singbox-go-inventory.bundle
pin_dir=$(mktemp -d /tmp/xgw-singbox-go-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' c10b8541be435228b65aee977833f0b105f03360ea45b9c0445743a059755ae1 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/singbox_go_inventory.py tests/test_singbox_go_inventory.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 2359c5d58104c05ffef039f59acd4d9539c3ad9aad7635238d4d4bfa9ebc83ec candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-singbox-go.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Публичные архивы на хосте

Передайте гостю `candidate.tar`, `sources.sha256`, `assets.sha256` и доступные файлы из последнего списка.
Если загрузка или сверка не прошла, укажите `ASSETS=BLOCKED` и выполните независимые тесты.
Распаковывается только архив Go внутри гостя после сверки хеша.
[SHA-256 архива Go](https://go.dev/dl/#go1.26.12) ·
[Релиз sing-box 1.14.7](https://github.com/SagerNet/sing-box/releases/tag/v1.14.7) ·
[Релиз sing-box 1.14.9](https://github.com/SagerNet/sing-box/releases/tag/v1.14.9).

~~~bash
download() {
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 180 --retry 1 --max-filesize 83886080 --remove-on-error \
        --output "$pin_dir/$2" "$1"
}
assets_rc=0
go_asset=go1.26.12.linux-amd64.tar.gz
download "https://go.dev/dl/$go_asset" "$go_asset" || assets_rc=1
for version in 1.14.7 1.14.9; do
    for arch in amd64 arm64; do
        file=sing-box-$version-linux-$arch.tar.gz
        download "https://github.com/SagerNet/sing-box/releases/download/v$version/$file" "$file" \
            || assets_rc=1
    done
done
cat >"$pin_dir/assets.sha256" <<'SUMS'
625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f  go1.26.12.linux-amd64.tar.gz
f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a  sing-box-1.14.7-linux-amd64.tar.gz
281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a  sing-box-1.14.7-linux-arm64.tar.gz
24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33  sing-box-1.14.9-linux-amd64.tar.gz
4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505  sing-box-1.14.9-linux-arm64.tar.gz
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- assets.sha256) || assets_rc=1
if (( assets_rc == 0 )); then printf 'ASSETS=PASS\n'; else printf 'ASSETS=BLOCKED\n'; fi
~~~

## C. Контракты и сведения о Go в Ubuntu 24.04 VM

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на диск
со входами. Контракты используют фикстуры. Для четырёх настоящих файлов ожидается успешная
сверка хеша, платформы и исходного коммита, а также строка `go_version` на каждый архив.
Сравните с предыдущим замером `go1.26.11`. Для этого значения ожидается
`below_bulletin_floor`, поскольку минимальные версии бюллетеня для двух веток —
Go 1.26.12 и 1.27.5. Если метаданные расходятся с прежним замером, зафиксируйте фактические
значения и укажите расхождение. [История выпусков Go](https://go.dev/doc/devel/release#go1.26.12).

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(uname -m)" == x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-singbox-go.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
packages_rc=0
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log" || packages_rc=$?
printf 'PACKAGES RC=%s\n' "$packages_rc"

export PYTHONPATH=.:src:tests
run() {
    local phase=$1 duration=$2 rc=0
    shift 2
    timeout -k 5s "$duration" "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run TARGET 5m tests/test_singbox_go_inventory.py
run REGRESSION 15m tests/test_singbox_attestation.py tests/test_cores.py tests/test_singbox.py

check_asset() (
    cd "$XGW_INPUT_DIR" || exit 1
    local entry
    entry=$(awk -v file="$1" '$2 == file { print }' assets.sha256) || exit 1
    [[ -n "$entry" ]] && printf '%s\n' "$entry" | sha256sum --strict -c -
)
unset GOROOT
export GOENV=off GOFLAGS='' GOTOOLCHAIN=local GOWORK=off
go_asset=go1.26.12.linux-amd64.tar.gz
go_sha=625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f
go="$work/go/bin/go"
if (cd "$XGW_INPUT_DIR" && printf '%s  %s\n' "$go_sha" "$go_asset" | sha256sum --strict -c -) &&
    tar -xzf "$XGW_INPUT_DIR/$go_asset" -C "$work" &&
    [[ "$("$go" version)" == 'go version go1.26.12 linux/amd64' ]]; then
    printf 'GO_TOOL=PASS go1.26.12 linux/amd64\n'
    for version in 1.14.7 1.14.9; do
        for arch in amd64 arm64; do
            file=sing-box-$version-linux-$arch.tar.gz
            phase="METADATA-$version-$arch"
            rc=0
            if check_asset "$file"; then
                timeout -k 2s 40s "$TEST_PY" -B -P -m docs.helpers.singbox_go_inventory \
                    --go "$go" "$version" "$arch" "$XGW_INPUT_DIR/$file" \
                    >"$work/$phase.json" 2>"$work/$phase.log" || rc=$?
                printf '%s RC=%s\n' "$phase" "$rc"
            else
                printf '%s=BLOCKED\n' "$phase"
            fi
        done
    done
else
    printf 'GO_TOOL=BLOCKED\nMETADATA=BLOCKED\n'
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

`TARGET` ожидает 15 проверок без пропусков. Подтвердите проверку подпороговой версии,
граничных версий обеих веток и неизвестных версий, отказ при изменении архива и несовпадении
платформы или коммита. В `REGRESSION` ждём ноль ошибок. Для `METADATA` приведите четыре
результата с версией Go, SHA-256 архива и ревизией сборки. Если оба релиза остаются ниже
порога, отметьте, что переход на 1.14.9 сам по себе не закрывает декабрьский бюллетень.

Добавьте короткую статическую сверку применимости по кандидату. Укажите привязку и
аутентификацию Clash API в `src/xgw/generator/singbox.py` и наличие отдельной конфигурации
проб в `src/xgw/freepool/probe.py`. Отметьте, какие выводы подтверждает конфигурация
генератора и для каких требуется дополнительная информация о рабочих профилях. Для оценки
достаточно исходников и опубликованного бюллетеня. Сведения из ELF задают версию Go.
Рабочие конфиги, пробы по бюллетеню, запуск ядер и изменение шлюза в задание не входят.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-singbox-go.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-singbox-go-inventory.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите `PIN`, `IMAGE`,
`PACKAGES`, `ASSETS`, `GO_TOOL`, `TARGET`, `REGRESSION`, четыре результата `METADATA`,
вывод по бюллетеню и результат статической сверки, `SHUTDOWN` и `APPLY=SKIPPED`.
Логи, JSON и JUnit сохраните локально. Решение о рабочей базовой версии остаётся за владельцем.
