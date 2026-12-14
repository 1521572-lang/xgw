# ThinkCentre · P1 · Откат окна GUI при некорректном снимке статуса

Flash, проверьте регрессию в помощнике рабочего окна пакета `77877ecd`. В прежнем помощнике синтаксически корректный JSON с неожиданным типом целого снимка или секций `xray` и `capture` мог привести к `AttributeError` после замены файлов. Новый помощник использует проверенное чтение снимка и передаёт такой случай в штатную обработку `XGW_STATUS_UNREADY`. Применение проверяется на файловой фикстуре. Рабочий шлюз остаётся вне прогона. Последний рабочий снимок показал `DEGRADED`. [Отчёт о подготовке окна](https://github.com/1521572-lang/xgw/blob/cca6f0003b84d398ce4a999e30a1b749a8bcfad0/docs/reports/2026-12-14T1944Z_p1-gui-live-window-77877ecd-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-status-rollback-2026-12-14-44ac3e01` |
| Последний отчёт очереди | `cca6f0003b84d398ce4a999e30a1b749a8bcfad0` |
| Кандидат, помощник окна | `44ac3e01d2259f1ba81ac36baebfc071d9ef0dca` |
| Родитель и предок бандла | `48377dc895c5ed650b521e1982e05662298877df` |
| Ветка бандла | `refs/heads/codex/gui-live-window-77877ecd-20261214` |
| SHA-256 бандла | `b48d1697ede626db1730a623acb3c8cf4a2a78cc20aec091be2de8c79c4d6f4e` |
| SHA-256 window.tar | `0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb` |
| Исходник принятого пакета | `77877ecde63c46392c739c0f8c4e80df4706f88a` |
| SHA-256 принятого пакета | `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Используйте сохранённый пакет с принятым хешем. При отсутствии кеша сборка из того же исходника должна дать тот же хеш. Передайте файлы из `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. [Закрепление пакета](https://github.com/1521572-lang/xgw/blob/49afff47ba1d1e4146378610b48238752a0c7f62/docs/handoff/P1-GUI-PACKAGED-HANDOVER-TRAY-R2-THINKCENTRE-2026-12-14.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите принятый пакет}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=44ac3e01d2259f1ba81ac36baebfc071d9ef0dca
parent=48377dc895c5ed650b521e1982e05662298877df
report=cca6f0003b84d398ce4a999e30a1b749a8bcfad0
package=77877ecde63c46392c739c0f8c4e80df4706f88a
ref=refs/heads/codex/gui-live-window-77877ecd-20261214
card=docs/handoff/P1-GUI-LIVE-WINDOW-STATUS-ROLLBACK-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-status-rollback.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-status.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$package"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b48d1697ede626db1730a623acb3c8cf4a2a78cc20aec091be2de8c79c4d6f4e "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/proton_code_live.py tests/test_proton_code_live.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
for tree in candidate parent package-source; do
    case "$tree" in candidate) ref_sha=$code;; parent) ref_sha=$parent;; package-source) ref_sha=$package;; esac
    git -C "$repo" archive -o "$pin_dir/$tree.tar" "$ref_sha"
done
git -C "$repo" archive --format=tar -o "$pin_dir/window.tar" "$code" -- src \
    docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
install -m 0600 -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' 0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb "$pin_dir/window.tar" \
    02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$pin_dir/release.tar.gz" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar parent.tar package-source.tar window.tar release.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-window-status.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Модель отказа и отката

Работайте в одноразовой VM от обычного пользователя с отключённым сетевым адаптером. На родительском коде запустите только новый случай `malformed_status` из файла тестов кандидата. Ожидаются код 1 и `AttributeError`. Кандидат должен завершить четыре целевые проверки. На повреждённой фикстуре ожидаются `XGW_STATUS_UNREADY`, `ROLLBACK=PASS`, исходные байты, исходная метка времени и сохранённая копия отклонённого дерева. Проверьте прежние сценарии отката и чтения снимка.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-status.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent package-source window; do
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
cp -- "$work/candidate/tests/test_proton_code_live.py" "$work/parent/tests/test_proton_code_live.py"
baseline_rc=0
run_suite BASELINE "$work/parent" tests/test_proton_code_live.py -k malformed_status || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -F 'AttributeError' "$work/BASELINE.log"
printf 'BASELINE=REPRODUCED\n'
run_suite TARGET "$work/candidate" tests/test_proton_code_live.py \
    -k 'malformed_status or non_object_sections'
run_suite WINDOW_CONTRACTS "$work/candidate" tests/test_proton_code_live.py tests/test_proton_code_backup.py
run_suite SNAPSHOT "$work/candidate" tests/test_install_code_runtime.py
~~~

## C. Принятый архив и новый комплект

Проверьте входную точку из распакованного `window.tar`. Она должна принять прежние байты пакета и сохранить 635 файлов, совпадающих с исходником поставки. Помощник выполняет только проверку суммы и распаковку во временный каталог.

~~~bash
printf '%s  %s\n' 0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb "$XGW_INPUT_DIR/window.tar" \
    02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$XGW_INPUT_DIR/release.tar.gz" | sha256sum --strict -c -
mkdir -m 700 -- "$work/release"
install -m 0600 -- "$XGW_INPUT_DIR/release.tar.gz" "$work/release/release.tar.gz"
(
    cd "$work"
    PYTHONPATH="$work/window:$work/window/src" "$TEST_PY" -B -P - "$work" <<'PY'
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as readiness
from docs.helpers import proton_code_live as window

work = Path(sys.argv[1])
assert Path(window.__file__).resolve().is_relative_to(work / "window")
source = window.unpack_release(work / "release", candidate="77877ecde63c46392c739c0f8c4e80df4706f88a")
actual = readiness.manifest(source)
assert len(actual) == 635 and actual == readiness.manifest(work / "package-source")
print("ARCHIVE=PASS PAYLOAD=MATCH FILES=635")
PY
) | tee "$work/ARCHIVE.log"
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p1-gui-window-status-rollback.md`. Укажите SHA ТЗ, кандидата, родителя и пакета, SHA-256 бандла, Linux-архива и window.tar, а также `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `WINDOW_CONTRACTS`, `SNAPSHOT`, `ARCHIVE`. Запишите причину и код незавершённой фазы. Отдельно укажите исход отката файловой фикстуры. Настоящее рабочее окно ждёт свежего `HEALTHY` и согласования владельцем.
