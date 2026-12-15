# ThinkCentre · P2 · График WAN после восстановления окна

Flash, проверьте, что первый отсчёт для графика WAN приходит из запроса, начатого после восстановления окна. Ответ на более ранний запрос по-прежнему обновляет состояние шлюза. График появляется после двух отсчётов из запросов, начатых при восстановленном окне. Проверьте два момента запуска задержанного запроса, до сворачивания и пока окно свёрнуто.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-wan-resume-2026-12-15-13f5b77c` |
| Последний отчёт очереди | `0a3a9c2ff732c5a19f5db28569827eddb47a65ab` |
| Кандидат | `13f5b77c8b18c44446fd6da22080e6a25df2edb9` |
| Родитель и предок бандла | `e436caebd497aef7aac1e80de30ecc64e744b605` |
| Ветка бандла | `refs/heads/test/p2-gui-wan-resume-20261215` |
| SHA-256 бандла | `c06faae40e7257d2446ef814a2523eb62426769af54a072dd536fa96640f4e78` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте оба архива и `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=13f5b77c8b18c44446fd6da22080e6a25df2edb9
parent=e436caebd497aef7aac1e80de30ecc64e744b605
report=0a3a9c2ff732c5a19f5db28569827eddb47a65ab
ref=refs/heads/test/p2-gui-wan-resume-20261215
card=docs/handoff/P2-GUI-WAN-RESUME-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-wan-resume.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-wan-resume.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' c06faae40e7257d2446ef814a2523eb62426769af54a072dd536fa96640f4e78 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/gui/client.py tests/test_gui_poll.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-wan-resume.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Проверки выполняются от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите её без адаптера перед прогоном.

На родительском коде с тестом кандидата каждый из двух сценариев должен упасть на проверке отсутствия WAN-отсчёта в задержанном ответе. На кандидате общий статус остаётся доступен, восстановление ставит ровно один немедленный опрос, первый ответ из нового видимого интервала содержит WAN-отсчёт, а повторное уведомление о видимости его не сбрасывает. Проверка сворачивания в DASHBOARD подтверждает, что первый новый отсчёт ещё не рисует линию и второй даёт скорость 1 Мбит/с.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-wan-resume.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/root"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1 checkout=$2 platform=$3
    shift 3
    cd "$checkout"
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    timeout -k 15s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${launcher[@]}" \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" \
        2>&1 | tee "$work/$phase.log"
)
cp -- "$work/candidate/tests/test_gui_poll.py" "$work/parent/tests/test_gui_poll.py"
late=tests/test_gui_poll.py::test_state_poll_omits_wan_sample_from_previous_visibility
minimize=tests/test_vpn_ui_dashboard.py::test_minimize_discards_wan_samples_until_two_fresh_readings
for case_id in before-hide while-hidden; do
    rc=0
    run_suite "BASELINE-$case_id" "$work/parent" offscreen "$late[$case_id]" || rc=$?
    if [[ "$rc" -eq 1 ]] && grep -Fq 'assert "wan_sample" not in states[-1]' \
        "$work/BASELINE-$case_id.log"; then
        printf 'BASELINE-%s=PASS\n' "$case_id"
    else
        printf 'BASELINE-%s=FAIL RC=%s\n' "$case_id" "$rc"
    fi
done
run_suite POLL "$work/candidate" offscreen tests/test_gui_poll.py || printf 'POLL RC=%s\n' "$?"
run_suite DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py || printf 'DASHBOARD RC=%s\n' "$?"
run_suite QT "$work/candidate" offscreen tests/test_gui_qt.py || printf 'QT RC=%s\n' "$?"
run_suite X11 "$work/candidate" xcb "$late" "$minimize" || printf 'X11 RC=%s\n' "$?"
~~~

## C. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p2-gui-wan-resume.md`. Укажите SHA ТЗ, кандидата, родителя и бандла, версии Python, pytest, PyQt6, Qt и Xvfb, результаты `PIN`, `IMAGE`, `PACKAGES`, обоих `BASELINE`, `POLL`, `DASHBOARD`, `QT`, `X11`, число тестов и причину каждого сбоя или пропуска. Зафиксируйте обновление статуса при задержанном ответе и момент появления графика. Пакет `362c25dd` и рабочий шлюз вне этой проверки.
