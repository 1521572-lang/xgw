# ThinkCentre · P1 · Комплект актуального GUI для окна установки

Flash, подготовьте комплект окна установки для уже проверенного Linux-архива. Проверьте закрепление выпуска, отказ при изменении архива и возврат в одноразовом префиксе. Отдельно сверьте рабочую базу и существующую копию в режиме чтения, если они доступны. Этот проход заканчивается комплектом и отчётом перед согласованием окна. [Отчёт по двум одинаковым сборкам и возврату](https://github.com/1521572-lang/xgw/blob/edc632b833dae88ea4b649a66e66525c10e678c0/docs/reports/2026-12-14T0119Z_p1-gui-release-fixture.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-release-window-preflight-2026-12-14-3f9256d0` |
| Кандидат помощника окна | `3f9256d03c17c9eda2a4a1f1b985f64602a15c8c` |
| Родитель и предок бандла | `2f665242ddb279499686bd6d76a2d0d61c86824f` |
| Принятый исходник Linux-архива и значение `--candidate` | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Ветка бандла | `refs/heads/test/p1-gui-release-window-preflight-20261214` |
| SHA-256 бандла | `c97283e5b4111d93fba205d5e9f5a31e02a389c36d9481fb8911e6b04648f836` |
| SHA-256 Linux-архива | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| SHA-256 `window.tar` | `883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя три исходных архива, `window.tar`, `sources.sha256` и принятый Linux-архив. Запустите производный диск без сетевого адаптера, например с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=3f9256d03c17c9eda2a4a1f1b985f64602a15c8c
parent=2f665242ddb279499686bd6d76a2d0d61c86824f
previous=d5026fb925b52c9f11c6c9590cfd45a9f559ad9e
ref=refs/heads/test/p1-gui-release-window-preflight-20261214
card=docs/handoff/P1-GUI-RELEASE-WINDOW-PREFLIGHT-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-release-window-preflight.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-window-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' c97283e5b4111d93fba205d5e9f5a31e02a389c36d9481fb8911e6b04648f836 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github docs/helpers
expected=$(printf '%s\n' docs/helpers/proton_code_live.py tests/test_proton_code_live.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet "$previous" "$code" -- src vpn_ui packaging config.example.toml pyproject.toml
git -C "$repo" archive --format=tar --output="$pin_dir/window.tar" "$code" \
    src docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
printf '%s  %s\n' 883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb "$pin_dir/window.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "1914cda32d140b71616a1557dafd83abffc46d3e"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar installed-base.tar window.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-window-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам и `TEST_PY` из принятой среды Python 3.12 с pytest и PyQt6/QtSvg. Локальный HTTP работает через loopback. Каждая группа запускается в своём процессе и временном окружении.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?Укажите абсолютный путь к Python}" = /* && -x "$TEST_PY" ]]
[[ "${XGW_INPUT_DIR:?Укажите абсолютный путь к архивам}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-window.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent installed-base; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
~~~

## B. Проверка принятых байтов и тесты

В госте задайте `XGW_RELEASE_ARCHIVE` абсолютным путём к архиву из предыдущего отчёта. Если архив отсутствует, используйте повторную сборку из исходника `d5026fb9` только после совпадения её SHA-256 с заданием. В отдельной распаковке проверьте, что помощник из `window.tar` принимает именно этот архив. Предыдущий режим запуска и изменённый архив должны получить отказ до извлечения.

~~~bash
archive=${XGW_RELEASE_ARCHIVE:?Укажите абсолютный путь к принятому архиву}
[[ "$archive" = /* && -f "$archive" ]]
printf '%s  %s\n' 0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63 "$archive" | sha256sum --strict -c -
mkdir "$work/launcher" "$work/current" "$work/legacy-mode" "$work/tampered"
tar -xf "$XGW_INPUT_DIR/window.tar" -C "$work/launcher"
cp -- "$archive" "$work/current/release.tar.gz"
cp -- "$archive" "$work/legacy-mode/release.tar.gz"
cp -- "$archive" "$work/tampered/release.tar.gz"
printf 'changed' >>"$work/tampered/release.tar.gz"
(
    cd "$work"
    PYTHONPATH="$work/launcher:$work/launcher/src" "$TEST_PY" -B -P - \
        "$work" "d5026fb925b52c9f11c6c9590cfd45a9f559ad9e" <<'PY'
import sys
from pathlib import Path
from docs.helpers import install_code_readiness as readiness
from docs.helpers import proton_code_live as window

work, candidate = Path(sys.argv[1]), sys.argv[2]
assert Path(window.__file__).is_relative_to(work / "launcher")
source = window.unpack_release(work / "current", candidate=candidate)
assert len(readiness.manifest(source)) == 635
assert readiness.manifest(source) == readiness.manifest(work / "candidate")
for name, selected in (("legacy-mode", None), ("tampered", candidate)):
    stage = work / name
    try:
        window.unpack_release(stage, candidate=selected)
    except window.live.WindowError as exc:
        assert str(exc) == "release archive SHA-256 mismatch", exc
        assert not (stage / "xgw").exists()
    else:
        raise AssertionError(f"unmatched archive accepted: {name}")
print("ARCHIVE=PASS LEGACY_MISMATCH=PASS TAMPER=PASS FILES=635")
PY
)
mkdir -m 700 -- "$work/test-root"
(
    cd "$work/candidate"
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/test-root" TMPDIR="$work/test-root" \
        XGW_ROOT="$work/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 15s 15m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q \
        --junitxml="$work/window-contracts.xml" tests/test_proton_code_live.py \
        tests/test_install.py tests/test_build_release.py
) >"$work/window-contracts.log" 2>&1
~~~

## C. Точный возврат и проверка рабочей базы

В госте создайте тестовый исходный архив из `installed-base.tar` командами фазы C предыдущего ТЗ `d9e24472`. Для `proton_code_rehearsal --source` возьмите `$work/current/xgw`, проверенный в B. Ожидаются 635 файлов, совпадение сохранённых настроек, юнита и `PRAGMA quick_check` после возврата.

На ThinkCentre используйте готовый приватный `CURRENT_PAYLOAD` от предыдущего окна и независимую ранее сохранённую сумму этой копии. Сверьте архив с рабочими файлами через `tar --compare --numeric-owner --directory=/` и `install_code_readiness` с базой `1914cda3`, принятой распаковкой и `--root /`. Ожидается `BASELINE` и 631 совпавший файл. Если копия, сумма или чтение недоступны, отметьте HOST=BLOCKED с точной причиной. Сохраните локально проверенные `window.tar`, Linux-архив и запись о готовности. В этом проходе команды установки, службы и рабочий конфиг не используются для внесения изменений.

## D. Отчёт

В `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p1-gui-release-window-preflight.md` при любом исходе. Укажите оба SHA кандидатов, SHA ТЗ, родителя и базы, SHA-256 бандла, Linux-архива, `window.tar` и qcow2. Запишите PIN, IMAGE, PACKAGES, ARCHIVE, LEGACY_MISMATCH, TAMPER, WINDOW_CONTRACTS, EXACT_ROLLBACK и HOST. Отдельно отметьте, что рабочее окно установки ожидает согласования. Пути к рабочим и приватным файлам, сами файлы, содержимое конфигурации и данные SQLite оставьте локально.
