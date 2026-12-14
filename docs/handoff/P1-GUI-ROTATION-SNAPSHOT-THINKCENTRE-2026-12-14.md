# ThinkCentre · P1 · Снимок ротации перед установкой GUI

Flash, проверьте обезличенную сводку из одного готового снимка watchdog. В свежем отчёте шлюз был `DEGRADED`. Работали 2 из 5 участников, у 39 из 74 запасных последний скан имел результат OK или SLOW. При этом пригодность к замене определяется отдельно. Новый режим показывает уже рассчитанное демоном число пригодных запасных, длительность отказа, последнее применение замены и состояние сборки. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/82a6e0e52a014dc86947d98bf09bfcc04e0a9927/docs/reports/2026-12-14T0911Z_p1-gui-live-window-06fbbf65.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-rotation-snapshot-2026-12-14-a2ac4f7c` |
| Кандидат диагностики | `a2ac4f7cdffc2b32a0513188a3bd7f44ee912bc5` |
| Родитель и предок бандла | `5d9cd3c85525b896bd8bb8cba07d978b4d2507da` |
| Ветка бандла | `refs/heads/test/p1-gui-rotation-snapshot-20261214` |
| SHA-256 бандла | `a7a59229995e6be496da90a859d4819c02de598b2fb3c5e82fc4422dcb0397ce` |
| Исходник принятого выпуска GUI | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub укажите полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и candidate.tar.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=a2ac4f7cdffc2b32a0513188a3bd7f44ee912bc5
parent=5d9cd3c85525b896bd8bb8cba07d978b4d2507da
ref=refs/heads/test/p1-gui-rotation-snapshot-20261214
card=docs/handoff/P1-GUI-ROTATION-SNAPSHOT-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-rotation-snapshot.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-rotation-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a7a59229995e6be496da90a859d4819c02de598b2fb3c5e82fc4422dcb0397ce "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py tests/test_install_code_runtime.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet 06fbbf65bd517adbe1fdcd47b5690b60ae564a6b "$code" -- src vpn_ui packaging third_party \
    pyproject.toml config.example.toml
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-rotation-snapshot.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная проверка

Укажите TEST_PY как абсолютный путь к Python с pytest и XGW_INPUT_DIR как абсолютный путь к входным файлам. Ожидаются RUNTIME 21/21 и WINDOW_CONTRACTS 16/16. Проверьте, что при двух положительных последних сканах в синтетическом примере демон допускает одного запасного. При отсутствии данных связывайте null с неизвестным значением. Синтетические имена, пояснения и другие произвольные строки в сводке отсутствуют. Исходный режим gui-snapshot сохраняет прежний формат и коды выхода.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-rotation.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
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
run_suite RUNTIME tests/test_install_code_runtime.py
run_suite WINDOW_CONTRACTS tests/test_proton_code_live.py tests/test_proton_code_backup.py
~~~

## C. Чтение существующего снимка на ThinkCentre

Из отдельной сверенной распаковки выполните обычным пользователем `PYTHONPATH=.:src python3 -B -P -m docs.helpers.install_code_runtime rotation-snapshot`. При возможности снимите один свежий результат с фазой complete после штатного шага watchdog. Если доступен только промежуточный снимок checks либо снимок несвежий, отметьте это в отчёте. Код 1 ожидаем при `DEGRADED` с выведенной сводкой JSON. При свежем `HEALTHY` с подтверждёнными полями ожидается код 0.

Сопоставьте количество последних OK/SLOW и eligible_spares. Отметьте возраст известных отказов, последнее завершение замены, фазу watchdog и состояние сборки. История последней сборки может относиться к другой операции. Причина ротации считается неизвестной, если её невозможно установить по снимку. Для этого задания достаточно чтения status.json.

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-gui-rotation-snapshot.md в docs/thinkcentre-updates при любом исходе. Укажите SHA ТЗ, кандидата, родителя и ТЗ рабочего окна, ветку и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, RUNTIME, WINDOW_CONTRACTS, HOST_ROTATION и коды выхода. Приведите только поля обезличенной команды. Установка по-прежнему ведётся отдельно при свежем HEALTHY и согласовании владельцем. [ТЗ рабочего окна](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
