# ThinkCentre · P1 · Свежесть снимка перед рабочим окном GUI

Flash, воспроизведите ситуацию, в которой демон записывает новый снимок между началом команды проверки и чтением файла. Прежняя команда могла сравнить его со временем, снятым до чтения, и ошибочно сообщить о несвежести. Кандидат сверяет время после чтения и добавляет поле `snapshot_time_state` со значениями `fresh`, `expired`, `future`, `missing`, `invalid`. Прежние причины отказа, порог 180 секунд и необходимость `HEALTHY` сохраняются. В рабочем отчёте два чтения разошлись по свежести. Связь того случая с порядком чтения предстоит проверить. [Предыдущие чтения](https://github.com/1521572-lang/xgw/blob/11e7aa7c82311cefcddeb9ee68edee4c1ceb779e/docs/reports/2026-12-14T2326Z_p1-gui-live-window-362c25dd-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-snapshot-clock-2026-12-15-7013d984` |
| Последний отчёт очереди | `11e7aa7c82311cefcddeb9ee68edee4c1ceb779e` |
| Помощник и исходник window.tar | `7013d9845e83416bad6e5cfe3f58944b6d2f9b85` |
| Родитель и предок бандла | `3a41253232d6922ae2d19e3ee7c271c4237929fd` |
| Рабочая ветка с тем же исправлением | `89c5a4898e7f4294c169bea135e1fdc2d6cbfa57` |
| Ветка бандла | `refs/heads/codex/gui-live-window-362c25dd-20261215` |
| SHA-256 бандла | `72e4a5009ad14c25e5dbebce5fb139b90d0f121586c6a3be9c0d58eb840b5f64` |
| SHA-256 window.tar | `b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6` |
| Исходник принятого пакета | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609` |
| SHA-256 принятого пакета | `018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление комплекта

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. При отсутствии кеша пересоберите пакет с прежним хешем по условиям приёмки. Передайте файлы из `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. [Приёмка пакета](https://github.com/1521572-lang/xgw/blob/1986584fa6c2719f6696621a5d4cf93ec4e7218d/docs/reports/2026-12-14T2303Z_p1-gui-packaged-keyboard.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите принятый пакет}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=7013d9845e83416bad6e5cfe3f58944b6d2f9b85
parent=3a41253232d6922ae2d19e3ee7c271c4237929fd
integration=89c5a4898e7f4294c169bea135e1fdc2d6cbfa57
integration_parent=62e7a2e4f8bf22ca11ec7a0e83dab11644695acd
package=362c25dd76f297508ca88ec6c2e9bb2c58a7c609
report=11e7aa7c82311cefcddeb9ee68edee4c1ceb779e
ref=refs/heads/codex/gui-live-window-362c25dd-20261215
card=docs/handoff/P1-GUI-LIVE-WINDOW-SNAPSHOT-CLOCK-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-snapshot-clock.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-snapshot-clock.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$integration" "$package"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 72e4a5009ad14c25e5dbebce5fb139b90d0f121586c6a3be9c0d58eb840b5f64 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
test "$(git -C "$repo" rev-parse "$integration^")" = "$integration_parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py tests/test_install_code_runtime.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
test "$(git -C "$repo" diff --name-only "$integration_parent" "$integration")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/worktree.tar" "$integration"
git -C "$repo" archive -o "$pin_dir/package-source.tar" "$package"
git -C "$repo" archive --format=tar -o "$pin_dir/window.tar" "$code" -- src \
    docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
install -m 0600 -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6 "$pin_dir/window.tar" \
    018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6 "$pin_dir/release.tar.gz" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar parent.tar worktree.tar package-source.tar window.tar release.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-snapshot-clock.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Модель опережающего обновления снимка

В госте работайте от обычного пользователя без сетевого адаптера. На родительском коде запустите только новый сценарий из файла тестов кандидата. Ожидается код 1 с причиной `XGW_SNAPSHOT_NOT_FRESH`. На кандидате сценарий должен дать `ready=true`, возраст 1 с. Проверьте прежние отказы для устаревшего, будущего и некорректного времени. В рабочей ветке те же условия проверяются через `gui-snapshot` и `rotation-snapshot`.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-snapshot-clock.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent worktree package-source window; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1 checkout=$2
    shift 2
    cd "$checkout"
    timeout -k 15s 12m env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
cp -- "$work/candidate/tests/test_install_code_runtime.py" "$work/parent/tests/test_install_code_runtime.py"
baseline_rc=0
run_suite BASELINE "$work/parent" tests/test_install_code_runtime.py \
    -k reads_clock_after_loading_status || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -F 'XGW_SNAPSHOT_NOT_FRESH' "$work/BASELINE.log"
run_suite SNAPSHOT "$work/candidate" tests/test_install_code_runtime.py
run_suite SNAPSHOT_WORKTREE "$work/worktree" tests/test_install_code_runtime.py
run_suite WINDOW_CONTRACTS "$work/candidate" tests/test_proton_code_live.py tests/test_proton_code_backup.py
~~~

## C. Принятый архив и повтор чтения ThinkCentre

В госте из сверенного `window.tar` проверьте, что `proton_code_live.unpack_release` принимает тот же архив `362c25dd`. Ожидается совпадение 635 файлов.

~~~bash
mkdir -m 700 -- "$work/release"
install -m 0600 -- "$XGW_INPUT_DIR/release.tar.gz" "$work/release/release.tar.gz"
PYTHONPATH="$work/window:$work/window/src" "$TEST_PY" -B -P - "$work" <<'PY'
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as readiness
from docs.helpers import proton_code_live as window

work = Path(sys.argv[1])
assert Path(window.__file__).resolve().is_relative_to(work / "window")
source = window.unpack_release(work / "release", candidate="362c25dd76f297508ca88ec6c2e9bb2c58a7c609")
actual = readiness.manifest(source)
assert len(actual) == 635 and actual == readiness.manifest(work / "package-source")
print("ARCHIVE=PASS PAYLOAD=MATCH FILES=635")
PY
~~~

На ThinkCentre используйте временную распаковку того же сверенного `window.tar`. Выполните три чтения с паузой 2 с из пользовательского сеанса. Допустим штатный код 1. Запишите по каждому чтению `snapshot_time_state`, возраст, код выхода, состояние и причины отказа. Если причина несвежести не повторится, так и укажите. Сопоставьте показания с предыдущим отчётом по времени наблюдения. Снимок записывает демон. Этот проход сохраняет `APPLY=SKIPPED` и не требует остановки или перезапуска.

~~~bash
view=$(mktemp -d /var/tmp/xgw-snapshot-clock-view.XXXXXXXX)
printf '%s  %s\n' b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6 "$pin_dir/window.tar" | sha256sum --strict -c -
tar -xf "$pin_dir/window.tar" -C "$view"
for attempt in 1 2 3; do
    rc=0
    PYTHONPATH="$view:$view/src" /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime \
        gui-snapshot >"$view/snapshot-$attempt.log" 2>&1 || rc=$?
    printf 'SNAPSHOT_HOST_%s RC=%s\n' "$attempt" "$rc"
    if [[ "$attempt" != 3 ]]; then sleep 2; fi
done
printf 'APPLY=SKIPPED\n'
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p1-gui-window-snapshot-clock.md` с SHA карточки, помощника, родителя и рабочей ветки, SHA-256 бандла, Linux-архива и window.tar. Укажите исход `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `SNAPSHOT`, `SNAPSHOT_WORKTREE`, `WINDOW_CONTRACTS`, `ARCHIVE`, `SNAPSHOT_HOST`, `APPLY`. Укажите, что подтверждено на модели и что наблюдалось на хосте. Установка ждёт свежего `HEALTHY` и согласования владельцем.
