# ThinkCentre · P1 · Повтор ротации после ошибки подготовки sing-box

Flash, проверьте исправление частых повторов ротации после ошибки подготовки поколения sing-box. Предыдущий отчёт зафиксировал 542 ошибки подготовки и 542 ошибки сборки ротации за 2 213,9 с, без завершённой замены в прочитанных 5 000 строках. Кандидат выдерживает паузу в 60 секунд в состоянии DEGRADED после подтверждённой ошибки подготовки. В ALL_DEAD аварийная замена доступна сразу. Категории ошибки подготовки уточняются отдельным подсчётом журнала. [Отчёт по журналу](https://github.com/1521572-lang/xgw/blob/e8a193bc1a94a58afb02c1614ede2325b3e8b80c/docs/reports/2026-12-14T1004Z_p1-gui-rotation-journal.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-prepare-retry-2026-12-14-70dc62fb` |
| Кандидат | `70dc62fbe9c6b9268b9a2faa12275a455dbd0f6d` |
| Родитель и предок бандла | `85f942c8ed1fb5d8aa2d95d7e96850968ee9949b` |
| Ветка бандла | `refs/heads/test/p1-rotation-prepare-retry-20261214` |
| SHA-256 бандла | `6325733deaf64058746c8eb6a194a6110db56810eed10ffcab1c2b4217b34fa3` |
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
code=70dc62fbe9c6b9268b9a2faa12275a455dbd0f6d
parent=85f942c8ed1fb5d8aa2d95d7e96850968ee9949b
ref=refs/heads/test/p1-rotation-prepare-retry-20261214
card=docs/handoff/P1-ROTATION-PREPARE-RETRY-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-prepare-retry.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-prepare-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 6325733deaf64058746c8eb6a194a6110db56810eed10ffcab1c2b4217b34fa3 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/rotation_journal.py src/xgw/daemon.py \
    tests/test_daemon.py tests/test_rotation_journal.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-prepare-retry.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная проверка

Укажите TEST_PY как абсолютный путь к Python с pytest, а XGW_INPUT_DIR — к входным файлам. BASELINE должен воспроизвести повторную заявку в DEGRADED на 59-й секунде. На кандидате этот шаг должен пропустить ротацию, ALL_DEAD — подать срочную заявку, а граница 60 секунд — допустить обычный повтор. Рабочий конфиг в модели сохраняется после ошибки подготовки. JOURNAL 4/4, RUNTIME 21/21. В отчёте отметьте фактические результаты групп DAEMON и GENERATIONS.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-rotation-prepare.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for revision in candidate parent; do
    mkdir -m 700 -- "$work/$revision"
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
cp "$work/candidate/tests/test_daemon.py" "$work/parent/tests/test_daemon.py"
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
case_name=tests/test_daemon.py::test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency
run_suite BASELINE parent "$case_name"
run_suite TARGET candidate "$case_name"
run_suite DAEMON candidate tests/test_daemon.py -k 'rotation or background_build or generation'
run_suite GENERATIONS candidate tests/test_singbox_generations.py
run_suite JOURNAL candidate tests/test_rotation_journal.py
run_suite RUNTIME candidate tests/test_install_code_runtime.py
~~~

## C. Чтение существующего журнала на ThinkCentre

Повторите раздел C принятого ТЗ журнала из сверенной распаковки кандидата `70dc62fb`. В отчёт допустимы только счётчики `generation_prepare_failures`, общий охват, обезличенный снимок и коды выхода. Если категория `other` преобладает, оставьте причину неизвестной. По прочитанному журналу можно установить категорию отказа проверки, когда она распознаётся. Прочитанный журнал относится к рабочей ревизии, установленной до появления этого изменения. [ТЗ чтения журнала](https://github.com/1521572-lang/xgw/blob/2b1b2f03a9b6d7b4cc1192a9b020d1ad269eb2e2/docs/handoff/P1-GUI-ROTATION-JOURNAL-THINKCENTRE-2026-12-14.md#c-чтение-журнала-на-thinkcentre).

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-rotation-prepare-retry.md с SHA карточки, кандидата, родителя и ТЗ рабочего окна GUI, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, BASELINE, TARGET, DAEMON, GENERATIONS, JOURNAL, RUNTIME, JOURNAL_HOST и HOST_ROTATION. В этом проходе команды установки, изменения конфигурации и перезапуска на шлюзе не требуются.
