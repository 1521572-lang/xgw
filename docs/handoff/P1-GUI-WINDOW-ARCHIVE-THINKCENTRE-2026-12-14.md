# ThinkCentre · P1 · Комплект окна установки нового GUI

Flash, подготовьте комплект окна для принятого архива GUI. В VM проверьте, что помощник из `window.tar` извлекает нужный выпуск, сверяет 635 файлов и отклоняет тот же архив при выборе прежней ревизии или изменении байтов. Точный откат к `1914cda3` уже принят. [Отчёт по сборкам и возврату](https://github.com/1521572-lang/xgw/blob/b959523cb65b3b58274420f203ea4570c2bb66f7/docs/reports/2026-12-14T0612Z_p1-gui-release-degraded.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-archive-2026-12-14-88ded7e6` |
| Кандидат помощника окна | `88ded7e6273168faa24699e3f27a98e626b7a38a` |
| Родитель и предок бандла | `65432ef3540c8d1c11c037da64b8ade22ae123e8` |
| Исходник принятой поставки, значение --candidate | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Внешний юнит и его SHA-256 | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` · `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Ветка бандла | `refs/heads/test/p1-gui-window-archive-20261214` |
| SHA-256 бандла | `b3dfa3923b9b1a58ab39f1f11d23c79859d15179fdfc045cc8066908d16810cc` |
| SHA-256 Linux-архива | `2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273` |
| SHA-256 window.tar | `a049de25a804d3fd74e524b3d204731a1d966daa422b3dce84d5c0a25188bbc1` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки, абсолютный путь XGW_ACCEPTED_VM_IMAGE и абсолютный XGW_RELEASE_ARCHIVE. Используйте архив, сохранённый после двух принятых сборок. При его отсутствии допустима повторная сборка из того же исходника с совпадением SHA-256. Передайте четыре файла из pin_dir, перечисленные в sources.sha256, и сам sources.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
archive=${XGW_RELEASE_ARCHIVE:?Укажите путь к принятому архиву}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=88ded7e6273168faa24699e3f27a98e626b7a38a
parent=65432ef3540c8d1c11c037da64b8ade22ae123e8
release=06fbbf65bd517adbe1fdcd47b5690b60ae564a6b
ref=refs/heads/test/p1-gui-window-archive-20261214
card=docs/handoff/P1-GUI-WINDOW-ARCHIVE-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-archive.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-window-archive-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b3dfa3923b9b1a58ab39f1f11d23c79859d15179fdfc045cc8066908d16810cc "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$release" "$parent"
git -C "$repo" diff --quiet "$release" "$code" -- src vpn_ui packaging third_party \
    pyproject.toml config.example.toml
expected=$(printf '%s\n' docs/helpers/proton_code_live.py tests/test_proton_code_live.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar --output="$pin_dir/window.tar" "$code" src \
    docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent" docs/helpers
cp -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' a049de25a804d3fd74e524b3d204731a1d966daa422b3dce84d5c0a25188bbc1 "$pin_dir/window.tar" \
    2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273 "$pin_dir/release.tar.gz" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar parent.tar window.tar release.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-window-archive.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Проверки в изолированной VM

Укажите абсолютные TEST_PY (Python с pytest) и XGW_INPUT_DIR. Положительные и отрицательные сценарии читают одни и те же исходные байты, за исключением отдельной копии для проверки изменения. Контрольный вызов на родителе проверяет отсутствие допуска для нового SHA. Контракты окна и резервной копии должны пройти 16/16, диагностика снимка 17/17.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-window-archive.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/launcher" "$work/parent"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xf "$XGW_INPUT_DIR/window.tar" -C "$work/launcher"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"

for phase in accepted parent-refusal wrong-revision legacy tampered; do
    mkdir -m 700 -- "$work/$phase"
    cp -- "$XGW_INPUT_DIR/release.tar.gz" "$work/$phase/release.tar.gz"
done
printf 'changed' >>"$work/tampered/release.tar.gz"

# Separate interpreters resolve the helper from each checkout.
check_release() (
    launcher=$1 phase=$2
    cd "$work"
    PYTHONPATH="$launcher:$work/launcher/src" "$TEST_PY" -B -P - "$phase" "$launcher" <<'PY'
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as readiness
from docs.helpers import proton_code_live as window

phase, launcher = sys.argv[1:]
work = Path.cwd()
assert Path(window.__file__).resolve().is_relative_to(Path(launcher))
current = "06fbbf65bd517adbe1fdcd47b5690b60ae564a6b"
previous = "d5026fb925b52c9f11c6c9590cfd45a9f559ad9e"
stage = work / phase
selected = {"wrong-revision": previous, "legacy": None}.get(phase, current)
if phase == "accepted":
    source = window.unpack_release(stage, candidate=current)
    found = readiness.manifest(source)
    assert len(found) == 635 and found == readiness.manifest(work / "candidate")
    print("ARCHIVE=PASS PAYLOAD=MATCH FILES=635")
else:
    expected = ("release candidate has no accepted archive" if phase == "parent-refusal"
                else "release archive SHA-256 mismatch")
    try:
        window.unpack_release(stage, candidate=selected)
    except window.live.WindowError as error:
        assert str(error) == expected
        assert not (stage / "xgw").exists()
    else:
        raise AssertionError(f"unmatched archive accepted: {phase}")
    print(f"{phase.upper().replace('-', '_')}=PASS")
PY
)
check_release "$work/parent" parent-refusal
for phase in accepted wrong-revision legacy tampered; do
    check_release "$work/launcher" "$phase"
done
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 15m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite WINDOW_CONTRACTS tests/test_proton_code_live.py tests/test_proton_code_backup.py
run_suite SNAPSHOT tests/test_install_code_runtime.py
~~~

## C. Отчёт и готовность рабочего окна

Проверьте хеш исходного qcow2 после завершения VM. Опубликуйте docs/reports/<UTC>_p1-gui-window-archive.md при любом исходе. Укажите SHA ТЗ, кандидата, родителя и исходника Linux-архива, ветку и SHA-256 бандла, SHA-256 обоих архивов. Запишите PIN, IMAGE, PACKAGES, ARCHIVE, PARENT_REFUSAL, WRONG_REVISION, LEGACY, TAMPERED, WINDOW_CONTRACTS и SNAPSHOT. Сохраните локально принятые release.tar.gz и window.tar.

При возможности один раз прочтите готовый статус шлюза без sudo из сверенной распаковки помощника командой PYTHONPATH=.:src python3 -B -P -m docs.helpers.install_code_runtime gui-snapshot. В отчёт допустимы только сводное состояние, свежесть, коды причин и счётчики этой команды. Если состояние менялось во время чтения, укажите свежий результат. Установка и перезапуски относятся к отдельному рабочему окну после свежего HEALTHY и согласования владельцем.
