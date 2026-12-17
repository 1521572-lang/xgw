# ThinkCentre · P1 · Допуск веб-ресурсов при установке XGW

Проверьте веб-ресурсы до начала установки и в подготовленном дереве до остановки демона. Пропущенный, пустой файл или ссылка в исходниках должны остановить установку, в том числе с `--force`. Если файл потерян при копировании, прежняя установка остаётся доступной. Сборщик использует ту же проверку после распаковки архива. Проверьте два воспроизводимых архива и десять ресурсов. [Приёмка сборщика](https://github.com/1521572-lang/xgw/blob/8aa0b9128d520ac970d3193f421b98a91c065594/docs/reports/2026-12-17T1220Z_p1-panel-assets-archive.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-install-panel-assets-2026-12-17-23c5b49d` |
| Предыдущий отчёт очереди | `24cbdf45226fed600830b4262d4631fbbfa7ced7` |
| Кандидат | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Родитель и предок бандла | `8a0a81da3ea1276932ed905589cd038a90954314` |
| Ветка бандла | `refs/heads/codex/install-panel-assets-20261217` |
| SHA-256 бандла | `4ef5a732ed0f35f431521e27239825dfad663c0891cacbe11ccd3007b84d653c` |
| SHA-256 candidate.tar | `fd8d73c321100397edba58e47567871a09d41c8ef4b4ebdb2ffcc48022054bf1` |
| SHA-256 parent.tar | `84a590bcb69ba2a4ecfe6a38d36f1bc353a500460de5f22fdd47c7f1cc276fce` |
| SHA-256 списка изменённых путей | `0f7f0f5276c46a7964fa983a790b81bc6ff993b730be811665d3d11d71dbfc25` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733
parent=8a0a81da3ea1276932ed905589cd038a90954314
report=24cbdf45226fed600830b4262d4631fbbfa7ced7
ref=refs/heads/codex/install-panel-assets-20261217
card=docs/handoff/P1-INSTALL-PANEL-ASSETS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-install-panel-assets.bundle
pin_dir=$(mktemp -d /tmp/xgw-install-panel-assets-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 4ef5a732ed0f35f431521e27239825dfad663c0891cacbe11ccd3007b84d653c "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 0f7f0f5276c46a7964fa983a790b81bc6ff993b730be811665d3d11d71dbfc25 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
printf '%s  %s\n' fd8d73c321100397edba58e47567871a09d41c8ef4b4ebdb2ffcc48022054bf1 candidate.tar \
    84a590bcb69ba2a4ecfe6a38d36f1bc353a500460de5f22fdd47c7f1cc276fce parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-install-panel-assets.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменены `packaging/build_release.py`, `src/xgw/install.py`, `src/xgw/watch/panel.py` и `tests/test_install.py`.

## B. Воспроизведение и регрессия

В госте задайте TEST_PY на Python 3.12 с pytest, а XGW_INPUT_DIR на каталог диска входов. Выполните блок обычным пользователем. В BASELINE новые тесты переносятся в дерево родителя. Ожидаются четыре отказа родителя и TARGET 4/4 на кандидате. В INSTALL и REGRESSION приведите число всех исходов, включая штатные пропуски.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-install-panel-assets.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for revision in parent candidate; do
    mkdir -m 700 -- "$work/$revision"
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
cp -- "$work/candidate/tests/test_install.py" "$work/parent/tests/test_install.py"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() (
    revision=$1 phase=$2 rc=0
    shift 2
    cd "$work/$revision"
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
cases=(
    tests/test_install.py::test_install_rejects_incomplete_panel_before_preparing_machine
    tests/test_install.py::test_reinstall_rejects_missing_staged_panel_before_pausing_daemon
)
run_tests parent BASELINE "${cases[@]}"
run_tests candidate TARGET "${cases[@]}"
run_tests candidate INSTALL tests/test_install.py
run_tests candidate REGRESSION tests/test_build_release.py tests/test_panel.py tests/test_zapret2_panel.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Укажите отдельно отказы для отсутствующего `index.html`, пустого `app.js`, ссылки вместо `app.css` и удаления файла из подготовленного дерева. Подтвердите отсутствие остановки рабочей службы в фикстуре. При регрессии `test_invalid_archive_preserves_previous_release` проверьте, что предыдущая пара архива и контрольной суммы сохраняется.

## C. Нативная сборка

В госте используйте сборочные зависимости, если они уже доступны. При их отсутствии соберите архив на ThinkCentre в обычной пользовательской среде Ubuntu 24.04 amd64, как в принятом прогоне. Передайте одну сборку и её .sha256 гостю на отдельном диске только для чтения. На машине сборки задайте `XGW_INPUT_DIR` на каталог с `candidate.tar` и `sources.sha256`. [Требования сборки](https://github.com/1521572-lang/xgw/blob/23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733/packaging/README.md).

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
    build=$(mktemp -d /var/tmp/xgw-install-panel-assets-build.XXXXXXXX)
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
qemu-img check -f qcow2 "$pin_dir/noble-install-panel-assets.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-install-panel-assets.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла, обоих tar, списка путей и собранного архива. Приведите PIN, IMAGE, PACKAGES, BASELINE, TARGET, INSTALL, REGRESSION, BUILD_NATIVE, REPRODUCIBLE, ARCHIVE_UI, SHUTDOWN и APPLY=SKIPPED для рабочего шлюза. Для первой незавершённой фазы укажите причину.
