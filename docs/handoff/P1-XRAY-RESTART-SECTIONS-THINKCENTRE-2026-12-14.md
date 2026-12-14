# ThinkCentre · P1 · Секции Xray, блокирующие смену поколения sing-box

Flash, проверьте, какие секции Xray требуют перезапуска при подготовке поколения sing-box. Предыдущий отчёт отнёс 531 из 531 отказа подготовки к `xray_restart_required`. Кандидат добавляет к прежнему отказу фиксированные названия секций из штатного сравнения. Помощник чтения строит отдельно статическую часть ожидаемого конфига из текущих настроек и сверяет её с применённым файлом. [Отчёт по повтору ротации](https://github.com/1521572-lang/xgw/blob/21dfcbd200e30082e567c3da02adeb64b10fdc96/docs/reports/2026-12-14T1039Z_p1-rotation-prepare-retry.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-restart-sections-2026-12-14-b368cd64` |
| Кандидат | `b368cd647a12cbe7338d7027d688104ce2a16d9a` |
| Родитель и предок бандла | `8c1ce04a4650dc87bc8929e7df1fca564a53163e` |
| Ветка бандла | `refs/heads/test/p1-xray-restart-sections-20261214` |
| SHA-256 бандла | `d5c85fac6b5d61c82cf48c3cfe0f4e3f1084a23af3a0f8713218d9c13d70638e` |
| Принятый GUI, отдельный выпуск | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна GUI | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar, parent.tar и sources.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=b368cd647a12cbe7338d7027d688104ce2a16d9a
parent=8c1ce04a4650dc87bc8929e7df1fca564a53163e
ref=refs/heads/test/p1-xray-restart-sections-20261214
card=docs/handoff/P1-XRAY-RESTART-SECTIONS-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-restart-sections.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-restart-sections-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d5c85fac6b5d61c82cf48c3cfe0f4e3f1084a23af3a0f8713218d9c13d70638e "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py \
    src/xgw/apply/singbox_generation.py tests/test_singbox_generations.py \
    tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-restart-sections.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная проверка

Укажите TEST_PY как абсолютный путь к Python с pytest, а XGW_INPUT_DIR — к входным файлам. BASELINE с новым тестом должен воспроизвести прежнюю ошибку без списка секций. На кандидате подтверждаются точные названия секций, сохранение запуска рабочего ядра и отсутствие обращения к API или запуска кандидата при таком отказе. PROJECTION 3/3, GENERATIONS 91/91. Проверки DIFF, RETRY и JOURNAL подтверждают прежнее определение перезапуска, паузу в DEGRADED и обработку прежней формы сообщения.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-restart-sections.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for revision in candidate parent; do
    mkdir -m 700 -- "$work/$revision"
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
cp "$work/candidate/tests/test_singbox_generations.py" "$work/parent/tests/test_singbox_generations.py"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 tree=$2 rc=0 envdir="$work/$1-env"
    shift 2
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/$tree" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 25m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
case_name=tests/test_singbox_generations.py::test_prepare_reports_restart_sections_before_starting_candidate
run_suite BASELINE parent "$case_name"
run_suite PROJECTION candidate tests/test_xray_restart_sections.py
run_suite GENERATIONS candidate tests/test_singbox_generations.py
run_suite DIFF candidate tests/test_diff.py
run_suite RETRY candidate tests/test_daemon.py -k generation_prepare_failure_delays
run_suite JOURNAL candidate tests/test_rotation_journal.py
~~~

## C. Чтение на ThinkCentre

Из сверенной распаковки выполните `PYTHONPATH=.:src python3 -B -P -m docs.helpers.xray_restart_sections`. Если конфиги доступны только root, используйте разрешённый точный запуск `sudo -n /usr/bin/env PYTHONPATH="$PWD:$PWD/src" /usr/bin/python3 -B -P -m docs.helpers.xray_restart_sections` из того же каталога. При отсутствии доступа сохраните результаты B и отметьте HOST_SECTIONS=BLOCKED. При INPUTS_CHANGED один раз повторите чтение после очередного штатного обновления.

В отчёт допустимы только названия секций и полей, коды и сведения о доступности входов. Например, значение `destination` говорит, что отличается адрес проверки в burstObservatory, а сам адрес не публикуется. Сравнение использует статическую проекцию, поэтому пустой список не исключает различий реального, ещё не принятого кандидата. Изменения конфигурации, запуск ядер и сетевые пробы в этом задании не требуются.

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-xray-restart-sections.md с SHA карточки, кандидата, родителя и ТЗ рабочего окна GUI, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, BASELINE, PROJECTION, GENERATIONS, DIFF, RETRY, JOURNAL и HOST_SECTIONS. Укажите точное расхождение на родителе и список выявленных секций без значений из конфигов. [ТЗ рабочего окна](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
