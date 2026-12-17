# ThinkCentre · P1 · Встроенный комплект zapret2 1.0.9

Проверьте 70 исходных файлов по закреплённому тегу издателя, соберите два одинаковых архива
и проверьте манифест комплекта, признак PIE и совместимость явно заданных путей 1.0.7 и 1.0.8.
Проверка пакета выполняется в изолированной VM или в непривилегированном каталоге сборки
по условию раздела D. Рабочие службы, сетевые правила и файлы шлюза вне этого задания.
[Выпуск zapret2 v1.0.9](https://github.com/bol-van/zapret2/releases/tag/v1.0.9) ·
[Приёмка предыдущего комплекта](https://github.com/1521572-lang/xgw/blob/144d7ce48d05c0351e703a3700ae965a3b824c1a/docs/reports/2026-12-05T230700Z_a2-zapret2-1-0-8.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-zapret2-1-0-9-2026-12-17-325e1e2c` |
| Предыдущий отчёт очереди | `65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f` |
| Кандидат | `325e1e2c0bdf777e507decbe7d4eced56675401e` |
| Родитель и предок бандла | `ecb8f6a0c3200945f3795eec5670f5a65bf831f6` |
| Ветка бандла | `refs/heads/codex/zapret2-1-0-9-20261217` |
| SHA-256 бандла | `7aa874cc697496a4f5c2caec56f0d6e9325ba1cd6f03ebba6ec2dc58ca56a07d` |
| SHA-256 candidate.tar | `5f1541b283414be083ea01724605037c8632f5c5cfcbfbebf3dae657ff3e3cb6` |
| SHA-256 списка изменённых путей | `25d9533f14dac281762aa6727a1d50c829f4acc62e33c08108834a492e66f8a5` |
| Тег, коммит и время коммита zapret2 | `v1.0.9`, `7ed891086e276c9b749825d4d4b4d4e23180a593`, `1797168838` |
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
code=325e1e2c0bdf777e507decbe7d4eced56675401e
parent=ecb8f6a0c3200945f3795eec5670f5a65bf831f6
report=65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f
ref=refs/heads/codex/zapret2-1-0-9-20261217
card=docs/handoff/P1-ZAPRET2-1-0-9-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-zapret2-1-0-9.bundle
pin_dir=$(mktemp -d /tmp/xgw-zapret2-109-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 7aa874cc697496a4f5c2caec56f0d6e9325ba1cd6f03ebba6ec2dc58ca56a07d "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
test "$(wc -l <"$pin_dir/changed-files.txt")" -eq 31
printf '%s  %s\n' 25d9533f14dac281762aa6727a1d50c829f4acc62e33c08108834a492e66f8a5 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 5f1541b283414be083ea01724605037c8632f5c5cfcbfbebf3dae657ff3e3cb6 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-zapret2-109.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Объекты тега издателя

На хосте загрузите только закреплённый тег. Передайте гостю `candidate.tar`,
`sources.sha256`, `upstream.tar` и `upstream.sha256` на отдельном диске только для чтения.
При недоступности тега укажите `UPSTREAM_SOURCE=BLOCKED` и выполните независимые тесты.
Git-объекты и метаданные подтверждают соответствие закреплённому тегу.

~~~bash
git init -q --bare "$pin_dir/upstream.git"
git --git-dir "$pin_dir/upstream.git" fetch --no-tags --depth=1 \
    https://github.com/bol-van/zapret2 refs/tags/v1.0.9:refs/tags/v1.0.9
test "$(git --git-dir "$pin_dir/upstream.git" rev-parse 'refs/tags/v1.0.9^{commit}')" = \
    7ed891086e276c9b749825d4d4b4d4e23180a593
test "$(git --git-dir "$pin_dir/upstream.git" show -s --format=%ct refs/tags/v1.0.9)" = 1797168838
tar -C "$pin_dir" -cf "$pin_dir/upstream.tar" upstream.git
(cd "$pin_dir" && sha256sum upstream.tar >upstream.sha256)
~~~

## C. Исходники и тесты в госте

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на точку
монтирования диска со входами. Все команды этого раздела выполняются от обычного пользователя.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(uname -m)" == x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-zapret2-109.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
packages_rc=0
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log" || packages_rc=$?
printf 'PACKAGES RC=%s\n' "$packages_rc"

if [[ -f "$XGW_INPUT_DIR/upstream.sha256" ]] &&
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- upstream.sha256); then
    tar -xf "$XGW_INPUT_DIR/upstream.tar" -C "$work"
    source_rc=0
    "$TEST_PY" -I -B packaging/build_release.py --check-upstream "$work/upstream.git" \
        2>&1 | tee "$work/UPSTREAM.log" || source_rc=$?
    printf 'UPSTREAM_SOURCE RC=%s\n' "$source_rc"
else
    printf 'UPSTREAM_SOURCE=BLOCKED\n'
fi

export PYTHONPATH=.:src:tests
unset XGW_R33_TRUST_DIR
run() {
    local phase=$1 duration=$2 rc=0
    shift 2
    timeout -k 5s "$duration" "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run TARGET 5m tests/test_zapret2_bundle.py tests/test_desync_worker.py \
    -k 'test_managed_lua_pins_match_the_build_inputs or test_install_keeps_the_previous_version_at_its_original_path or test_explicit_external_paths_survive_config_loading or test_managed_legacy_binary_requires_its_own_lua'
run REGRESSION 15m tests/test_build_release.py tests/test_zapret2_bundle.py \
    tests/test_desync_worker.py tests/test_nfqws2.py tests/test_desync_schema.py tests/test_install.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Ожидаются `files=70` и `TARGET` 8/8. Проверьте прежние версии со своей Lua-библиотекой
и отказ при выборе Lua новой версии для прежнего бинарника. Повтор установки новой версии
и проверка сохранности соседнего каталога выполняются на временных файлах.
Укажите количество штатных пропусков в `REGRESSION`.

## D. Нативная сборка и проверка архива

Выполните секцию в VM с уже доступными инструментами и пакетами разработки. Если их в госте нет,
используйте имеющуюся Ubuntu 24.04 amd64 с зависимостями, обычного пользователя и временный каталог.
Укажите, где выполнены сборки. На сборочной машине задайте `XGW_INPUT_DIR` на каталог с тем же
закреплённым `candidate.tar` и `sources.sha256`. Если необходимые пакеты недоступны на обеих
машинах, укажите `BUILD_NATIVE=BLOCKED` и перечислите отсутствующие зависимости.
Сборка использует штатный сценарий упаковки и его проверки при пустом сетевом окружении гостя.
[Требования сборки](https://github.com/1521572-lang/xgw/blob/325e1e2c0bdf777e507decbe7d4eced56675401e/packaging/README.md).

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 && "$(uname -m)" == x86_64 ]]
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 ]]
command -v cc make pkg-config readelf
pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
work_build=$(mktemp -d /var/tmp/xgw-zapret2-109-build.XXXXXXXX)
printf 'BUILD_WORK=%s\n' "$work_build"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for pass in a b; do
    mkdir -p -- "$work_build/$pass/source" "$work_build/$pass/tmp"
    tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work_build/$pass/source"
    (
        cd "$work_build/$pass/source"
        if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
        TMPDIR="$work_build/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
            packaging/build_release.py --output "$work_build/$pass/dist"
    ) 2>&1 | tee "$work_build/BUILD-$pass.log"
    (
        cd "$work_build/$pass/dist"
        files=(*-zapret2.tar.gz)
        [[ "${#files[@]}" -eq 1 && -f "${files[0]}" ]]
        sha256sum --strict -c -- "${files[0]}.sha256"
        printf '%s\n' "${files[0]}" >"$work_build/ARCHIVE-$pass"
    )
done
printf 'BUILD_NATIVE=PASS\n'
archive=$(cat "$work_build/ARCHIVE-a")
test "$archive" = "$(cat "$work_build/ARCHIVE-b")"
cmp -- "$work_build/a/dist/$archive" "$work_build/b/dist/$archive"
printf 'REPRODUCIBLE=PASS\n'
mkdir -- "$work_build/unpacked"
tar -xzf "$work_build/a/dist/$archive" -C "$work_build/unpacked"
export LC_ALL=C
elf="$work_build/unpacked/xgw/zapret2/1.0.9/nfqws2"
readelf -h "$elf" >"$work_build/elf-header.log"
readelf -l "$elf" >"$work_build/elf-segments.log"
readelf -d "$elf" >"$work_build/elf-dynamic.log"
grep -Eq 'Type:[[:space:]]+DYN' "$work_build/elf-header.log"
grep -Eq '\bINTERP\b' "$work_build/elf-segments.log"
grep -Eq 'FLAGS_1.*\bPIE\b' "$work_build/elf-dynamic.log"
printf 'PIE=PASS\n'
/usr/bin/python3 -I -B - "$work_build/unpacked/xgw" <<'PY'
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "src"))
from xgw import zapret2_bundle
from xgw.desync import preflight

directory = root / zapret2_bundle.RELATIVE
info = zapret2_bundle.validate(directory)
assert (info["version"], info["commit"], info["source_date_epoch"]) == (
    "1.0.9", "7ed891086e276c9b749825d4d4b4d4e23180a593", 1797168838,
)
upstream = json.loads((root / "third_party/zapret2/UPSTREAM.json").read_text())
assert len(upstream["files"]) == 70
assert preflight.MANAGED_RELEASES[info["version"]] == (
    info["commit"],
    {name: info["files"][f"lua/{name}"] for name in ("zapret-antidpi.lua", "zapret-lib.lua")},
)
print("PACKAGE_VALIDATE=PASS")
PY
~~~

## E. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-zapret2-109.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-zapret2-1-0-9.md` с SHA ТЗ, кандидата,
родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите `PIN`, `IMAGE`,
`PACKAGES`, `UPSTREAM_SOURCE`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`,
`PIE`, `PACKAGE_VALIDATE`, `SHUTDOWN` и `APPLY=SKIPPED`. Сохраните локально логи,
JUnit, архивы и SHA-256. При блокировке сборки укажите первое отсутствующее условие.
