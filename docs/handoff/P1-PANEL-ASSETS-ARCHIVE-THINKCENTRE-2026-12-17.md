# ThinkCentre · P1 · Допуск веб-ресурсов к публикации Linux-архива

Проверьте автоматическую проверку веб-ресурсов сборщиком. Отсутствие обязательного пути в манифесте должно остановить подготовку исходников. Отсутствующий или пустой веб-файл в готовом архиве должен остановить его публикацию и сохранить прежнюю пару архива и .sha256. Соберите два архива и сравните байты всех десяти веб-файлов с закреплёнными исходниками. HTML, CSS и JavaScript совпадают с уже принятой в браузерах сборкой `e3791c78`. [Приёмка веб-панели из архива](https://github.com/1521572-lang/xgw/blob/3773bc1334f61ebc675f0f92c9c80193297833ec/docs/reports/2026-12-17T1155Z_p1-panel-web-release.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-assets-archive-2026-12-17-ad22f8a7` |
| Предыдущий отчёт очереди | `3773bc1334f61ebc675f0f92c9c80193297833ec` |
| Кандидат | `ad22f8a7c1e90bfed01087fbdd95994fb3bb1b14` |
| Родитель и предок бандла | `c6271dbad273968a5b072dfee0eaa8e0a8f60b77` |
| Ветка бандла | `refs/heads/codex/panel-assets-archive-20261217` |
| SHA-256 бандла | `977c92a3df366a3b3b4267c8182099b023cd71758548fdc8d4578981bf0ccf16` |
| SHA-256 candidate.tar | `57c10147bbbf487e256993bf34486712b88bd05d9e37fb9894dcee29a637c20a` |
| SHA-256 списка изменённых путей | `5f63961f949ff7e8dfc8015edfbedc115b50d47e2c01660c61520a4b3a2a1552` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=ad22f8a7c1e90bfed01087fbdd95994fb3bb1b14
parent=c6271dbad273968a5b072dfee0eaa8e0a8f60b77
report=3773bc1334f61ebc675f0f92c9c80193297833ec
ref=refs/heads/codex/panel-assets-archive-20261217
card=docs/handoff/P1-PANEL-ASSETS-ARCHIVE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-panel-assets-archive.bundle
pin_dir=$(mktemp -d /tmp/xgw-panel-assets-archive-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
previous_release=e3791c789a214f7f90eed5b59a7a20632356aca6
for commit in "$parent" "$previous_release"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 977c92a3df366a3b3b4267c8182099b023cd71758548fdc8d4578981bf0ccf16 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 5f63961f949ff7e8dfc8015edfbedc115b50d47e2c01660c61520a4b3a2a1552 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$previous_release" "$code" -- src/xgw/ui vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 57c10147bbbf487e256993bf34486712b88bd05d9e37fb9894dcee29a637c20a candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-assets-archive.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `packaging/build_release.py`, `src/xgw/watch/panel.py` и `tests/test_build_release.py`.

## B. Контракты упаковки и панели

В госте задайте `TEST_PY` на Python 3.12 с pytest, а `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Ожидается 20/20 в TARGET. В REGRESSION приведите число всех исходов, включая штатные пропуски.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-panel-assets-archive.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 15m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_build_release.py \
    -k 'test_release_manifest_requires_runtime_files or test_invalid_archive_preserves_previous_release or test_release_archive_contains_only_declared_sources'
run_tests REGRESSION tests/test_build_release.py tests/test_panel.py tests/test_zapret2_panel.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

TARGET включает двенадцать проверок обязательных строк манифеста, шесть отказов при проверке готового архива и два сценария исправной публикации. Зафиксируйте отдельные отказы для отсутствующего `index.html`, пустого `app.js` и исключённой строки `zapret2.NOTICE.txt`. Для архивных отказов подтвердите сохранность прежних байтов архива и .sha256.

## C. Нативная сборка

В госте используйте сборочные зависимости, если они уже доступны. При их отсутствии соберите архив на ThinkCentre в обычной пользовательской среде Ubuntu 24.04 amd64, как в принятом прогоне. Передайте одну сборку и её .sha256 гостю на отдельном диске только для чтения. На машине сборки задайте `XGW_INPUT_DIR` на каталог с `candidate.tar` и `sources.sha256`. [Требования сборки](https://github.com/1521572-lang/xgw/blob/ad22f8a7c1e90bfed01087fbdd95994fb3bb1b14/packaging/README.md).

~~~bash
(
    set -euo pipefail
    umask 077
    [[ "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
    . /etc/os-release
    [[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
    build=$(mktemp -d /var/tmp/xgw-panel-assets-archive-build.XXXXXXXX)
    printf 'BUILD_WORK=%s\n' "$build"
    for pass in a b; do
        mkdir -p -- "$build/$pass/source" "$build/$pass/tmp"
        tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$build/$pass/source"
        (
            cd "$build/$pass/source"
            if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
            TMPDIR="$build/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
                packaging/build_release.py --output "$build/$pass/dist"
        ) 2>&1 | tee "$build/BUILD-$pass.log"
        (
            cd "$build/$pass/dist"
            files=(*-zapret2.tar.gz)
            [[ "${#files[@]}" -eq 1 && -f "${files[0]}" ]]
            sha256sum --strict -c -- "${files[0]}.sha256"
            printf '%s\n' "${files[0]}" >"$build/ARCHIVE-$pass"
        )
    done
    archive=$(cat "$build/ARCHIVE-a")
    test "$archive" = "$(cat "$build/ARCHIVE-b")"
    cmp -- "$build/a/dist/$archive" "$build/b/dist/$archive"
    sha256sum -- "$build/a/dist/$archive" "$build/b/dist/$archive"
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS\nPACKED_ARCHIVE=%s\n' "$build/a/dist/$archive"
)
~~~

## D. Файлы веб-панели в собранном архиве

В той же гостевой среде, что в B, задайте `PACKED_ARCHIVE` на абсолютный путь к первой сборке. Поместите её .sha256 рядом. Сверьте байты всех десяти ресурсов с исходниками кандидата и укажите фактические контрольные суммы `index.html`, `app.js` и `app.css`. Ожидается `ARCHIVE_UI=PASS FILES=10`.

~~~bash
set -euo pipefail
archive=${PACKED_ARCHIVE:?Укажите новый архив}
[[ "$archive" = /* && -f "$archive" && "$EUID" != 0 ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
cd "$work/candidate"
PYTHONPATH=src "$TEST_PY" -B -P - "$archive" <<'PY' 2>&1 | tee "$work/ARCHIVE-UI.log"
import hashlib
import sys
import tarfile
from pathlib import Path

from xgw.watch.panel import PANEL_UI_FILES

assert len(PANEL_UI_FILES) == 10
with tarfile.open(sys.argv[1], "r:gz") as payload:
    for name in sorted(PANEL_UI_FILES):
        relative = f"src/xgw/ui/{name}"
        member = payload.getmember("xgw/" + relative)
        assert member.isfile() and member.size > 0, name
        stream = payload.extractfile(member)
        assert stream is not None, name
        with stream:
            assets = stream.read()
        assert assets == Path(relative).read_bytes(), name
        if name in {"index.html", "app.js", "app.css"}:
            print(hashlib.sha256(assets).hexdigest(), name)
print(f"ARCHIVE_UI=PASS FILES={len(PANEL_UI_FILES)}")
PY
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## E. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-assets-archive.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-panel-assets-archive.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла и исходного tar, а также обеих сборок. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `ARCHIVE_UI`, `SHUTDOWN` и `APPLY=SKIPPED` для рабочего шлюза. Для первой незавершённой фазы укажите причину.
