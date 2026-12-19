# ThinkCentre · P2 · Повторное использование подготовленной VM для Unit and Qt

Полная приёмка 15:43 UTC заняла 2 ч 12 мин, подготовка гостя — 5 мин 50 с. Проверьте повторное использование одного закрытого образа Noble с зависимостями Unit and Qt. Сохраните прежний интерфейс помощника для браузеров. Две отдельные VM должны получить одинаковый инвентарь пакетов и запустить проверки Qt без установки зависимостей. Рабочий шлюз — APPLY=SKIPPED.

[Полная приёмка](https://github.com/1521572-lang/xgw/blob/ac4ac69c38a87157d3c3bd41bbd0f53fbc560371/docs/reports/2026-12-19T1543Z_p1-noble-unit-qt-baseline.md) · [Принятая схема кеша браузеров](https://github.com/1521572-lang/xgw/blob/b484ceb1c22bb25e79186ff43c94bea95eb87bfc/docs/reports/2026-12-17T2007Z_p2-noble-browser-image-reuse.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-noble-qt-image-reuse-2026-12-19-af0aa32c |
| Предыдущий отчёт очереди | ac4ac69c38a87157d3c3bd41bbd0f53fbc560371 |
| Кандидат | af0aa32cf9a04b5a60e4845e87f3a5548ea82f58 |
| Родитель и предок бандла | 5c95948bab73a094a4f14274bc0f318435340a52 |
| Ветка бандла | refs/heads/codex/noble-qt-image-reuse-20261219 |
| SHA-256 бандла | 201a068a39a8af68c5e4e42e8c8b175969da9702fa83a93cbaf84c01d471617a |
| SHA-256 candidate.tar | 36eaf1be7b2ba0ba7a4385249cef521b7a0eba732b83603a4e3b698740e50fb9 |
| SHA-256 списка изменённых путей | b12749f59c4b7bdc5ba04b2e7af313ad2ec16477b3bfbb34704815d6f0941139 |
| Принятый Linux-архив, ревизия | a8046707e2c342f6b88f372a8ddee0c4e2516e44 |
| SHA-256 принятого Linux-архива | c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| Помощник завершения VM | 5644b5528aecd11b822af64de93e36363aadd1c9 |

## A. Закрепление исходников и контракты

На хосте задайте TASK_SHA из NEXT_STEP, TEST_PY (Python с pytest для локальных контрактов) и XGW_ACCEPTED_VM_IMAGE. В A нужны 8/8 новых проверок и 9/9 регрессий прежнего кеша и завершения VM. Контракты создают маленькие временные qcow2. Проверьте отсутствие пропусков.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
code=af0aa32cf9a04b5a60e4845e87f3a5548ea82f58
parent=5c95948bab73a094a4f14274bc0f318435340a52
report=ac4ac69c38a87157d3c3bd41bbd0f53fbc560371
release=a8046707e2c342f6b88f372a8ddee0c4e2516e44
ref=refs/heads/codex/noble-qt-image-reuse-20261219
card=docs/handoff/P2-NOBLE-QT-IMAGE-REUSE-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p2-noble-qt-image-reuse.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-noble-qt-image.XXXXXXXX)
printf 'WORK=%s\n' "$pin_dir"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 201a068a39a8af68c5e4e42e8c8b175969da9702fa83a93cbaf84c01d471617a "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/noble_browser_image.py docs/helpers/noble_image_cache.py \
    docs/helpers/noble_qt_environment.sh docs/helpers/noble_qt_image.py \
    tests/test_noble_qt_image.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' b12749f59c4b7bdc5ba04b2e7af313ad2ec16477b3bfbb34704815d6f0941139 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 36eaf1be7b2ba0ba7a4385249cef521b7a0eba732b83603a4e3b698740e50fb9 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$pin_dir/candidate"
tar -xf "$pin_dir/candidate.tar" -C "$pin_dir/candidate"
mkdir -m 700 -- "$pin_dir/prep-input"
for name in noble_vm_baseline.sh noble_qt_environment.sh; do
    install -m 0400 -- "$pin_dir/candidate/docs/helpers/$name" "$pin_dir/prep-input/$name"
done
(cd "$pin_dir/prep-input" && sha256sum -- noble_vm_baseline.sh noble_qt_environment.sh >prep-sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$(realpath "$image")" "$pin_dir/qt-prepared.qcow2"
printf 'IMAGE=PASS\n'
cd "$pin_dir/candidate"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 5m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$pin_dir/$phase.xml" "$@" 2>&1 | tee "$pin_dir/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    return "$rc"
}
target_rc=0
regression_rc=0
run_tests TARGET tests/test_noble_qt_image.py || target_rc=$?
run_tests REGRESSION tests/test_noble_browser_image.py tests/test_noble_vm_shutdown.py || regression_rc=$?
[[ "$target_rc" -eq 0 && "$regression_rc" -eq 0 ]]
~~~

## B. Подготовка гостя

Запустите только одноразовую копию qt-prepared.qcow2 с временным сетевым адаптером. Передайте на отдельном диске только для чтения каталог prep-input из A и локальные колёса из принятой подготовки. Для выгрузки инвентаря используйте отдельный записываемый диск. Исходники утилиты и рабочие данные шлюза в подготовительный образ не копируйте. Сохраните время начала и завершения. В гостевой консоли задайте XGW_PREP_INPUT_DIR, XGW_PREP_OUTPUT_DIR и TEST_PY из принятого окружения Ubuntu 24.04.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
[[ "${XGW_PREP_INPUT_DIR:?}" = /* && "${XGW_PREP_OUTPUT_DIR:?}" = /* &&
   "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_PREP_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ "$(findmnt -n -o TARGET --target "$XGW_PREP_OUTPUT_DIR")" = "$XGW_PREP_OUTPUT_DIR" ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_PREP_OUTPUT_DIR")" =~ (^|,)rw(,|$) ]]
(cd "$XGW_PREP_INPUT_DIR" && sha256sum --strict -c -- prep-sources.sha256)
sudo -n systemctl mask --now unattended-upgrades.service apt-daily.service apt-daily.timer \
    apt-daily-upgrade.service apt-daily-upgrade.timer
sudo -n apt-get update
sudo -n apt-get install -y make gcc pkg-config liblua5.4-dev libnetfilter-queue-dev \
    libnfnetlink-dev libmnl-dev libcap-dev zlib1g-dev xvfb xauth dbus-x11 \
    libxcb-cursor0 libxcb-xinerama0 x11-utils libxkbcommon-x11-0 libgl1 libegl1 \
    trayer xdotool iproute2 openssl python3-pyqt6 python3-pyqt6.qtsvg
"$TEST_PY" -I -B -c 'import pytest, coverage; assert pytest.__version__ == "8.4.2" and coverage.__version__ == "7.10.7"' ||
    "$TEST_PY" -m pip install --no-index --find-links "$XGW_PREP_INPUT_DIR/wheels" \
        pytest==8.4.2 coverage==7.10.7
bash "$XGW_PREP_INPUT_DIR/noble_vm_baseline.sh"
bash "$XGW_PREP_INPUT_DIR/noble_qt_environment.sh" "$TEST_PY" \
    >"$XGW_PREP_OUTPUT_DIR/unit-qt-environment.txt"
sha256sum -- "$XGW_PREP_OUTPUT_DIR/unit-qt-environment.txt"
sync
printf 'PREPARE=PASS\n'
~~~

Проверьте версии Qt, pytest и coverage по инвентарю. Сохраните хеш и файл инвентаря локально после выключения. Выключите гостя одним sudo-вызовом systemctl poweroff. Дождитесь выхода QEMU и сохраните его код и последовательный журнал с загрузки. Установка пакетов происходит только в фазе B.

## C. Запечатывание кеша

На хосте задайте PREP_SERIAL_LOG, PREP_QEMU_RC, PREP_ENVIRONMENT (абсолютный путь сохранённого файла из B) и его полный PREP_ENVIRONMENT_SHA256. Хранилище кеша создаётся под новым временным каталогом /var/tmp и остаётся локально. Подтвердите совпадение исходного образа и подготовительной копии. Запускайте только созданные дочерние trial.qcow2.

~~~bash
set -euo pipefail
[[ "${PREP_SERIAL_LOG:?}" = /* && -f "$PREP_SERIAL_LOG" ]]
[[ "${PREP_QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${PREP_ENVIRONMENT:?}" = /* && -f "$PREP_ENVIRONMENT" ]]
[[ "${PREP_ENVIRONMENT_SHA256:?}" =~ ^[a-f0-9]{64}$ ]]
cache_parent=$(mktemp -d /var/tmp/xgw-unit-qt-cache.XXXXXXXX)
cache_dir=$cache_parent/cache
cd "$pin_dir/candidate"
helper=(env PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image)
sha256sum -- "$pin_dir/qt-prepared.qcow2" >"$pin_dir/prepared.sha256"
printf '%s  %s\n' "$PREP_ENVIRONMENT_SHA256" "$PREP_ENVIRONMENT" | sha256sum --strict -c -
seal_started=$(date +%s)
"${helper[@]}" seal --accepted "$image" --prepared "$pin_dir/qt-prepared.qcow2" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 --cache "$cache_dir" \
    --environment "$PREP_ENVIRONMENT" --environment-sha256 "$PREP_ENVIRONMENT_SHA256" \
    --serial-log "$PREP_SERIAL_LOG" --qemu-exit "$PREP_QEMU_RC" | tee "$pin_dir/SEALED.json"
printf 'SEAL_SECONDS=%s\n' "$(( $(date +%s) - seal_started ))"
image_sha=$(sha256sum -- "$cache_dir/unit-qt-base.qcow2" | cut -d' ' -f1)
sha256sum -- "$cache_dir/unit-qt-base.qcow2" "$cache_dir/unit-qt-base.json" \
    "$cache_dir/unit-qt-environment.txt" >"$pin_dir/cache.sha256"
for pass in a b; do
    start=$(date +%s)
    "${helper[@]}" overlay --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 "$image_sha" --environment-sha256 "$PREP_ENVIRONMENT_SHA256" \
        --work "$pin_dir/$pass" | tee "$pin_dir/TRIAL-$pass.json"
    printf 'OVERLAY_%s_SECONDS=%s\n' "$pass" "$(( $(date +%s) - start ))"
done
sha256sum --strict -c "$pin_dir/accepted-image.sha256" "$pin_dir/prepared.sha256" "$pin_dir/cache.sha256"
install -m 0400 -- "$cache_dir/unit-qt-environment.txt" "$pin_dir/unit-qt-environment.txt"
(cd "$pin_dir" && sha256sum -- unit-qt-environment.txt >>sources.sha256)
printf 'CACHE_DIR=%s\n' "$cache_dir"
~~~

## D. Две проверки без сети

Передайте candidate.tar, sources.sha256 и unit-qt-environment.txt на диск входов только для чтения. Запустите сначала trial a, затем независимо trial b с -nic none. Задайте PASS_ID, XGW_INPUT_DIR и абсолютный TEST_PY подготовленного окружения. В a ожидаются 135/135 (Dashboard 86, Window 9, Sidebar 40), в b ожидаются 18/18 в X11 (переход к результатам 6, Escape 3, Ctrl+F 3 и фокус компактной панели 6). Сверьте инвентарь до и после в обеих VM, зафиксируйте различные boot_id. Пакеты и venv в этих запусках не обновляются.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${PASS_ID:?}" =~ ^[ab]$ && "${XGW_INPUT_DIR:?}" = /* &&
   "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
cat /proc/sys/kernel/random/boot_id
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
work=$(mktemp -d /tmp/xgw-noble-qt-image.XXXXXXXX)
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
run_suite() (
    phase=$1 platform=$2
    shift 2
    sandbox=$work/$phase
    mkdir -m 700 -- "$sandbox" "$sandbox/home" "$sandbox/runtime" "$sandbox/root"
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    timeout -k 10s 35m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" \
        XDG_RUNTIME_DIR="$sandbox/runtime" XGW_ROOT="$sandbox/root" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${launcher[@]}" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
test_rc=0
if [[ "$PASS_ID" == b ]]; then
    run_suite X11 xcb \
        tests/test_vpn_ui_dashboard.py::test_search_down_focuses_first_result \
        tests/test_vpn_ui_dashboard.py::test_search_escape_clears_only_focused_query \
        tests/test_vpn_ui_dashboard.py::test_search_shortcut_reselects_current_query \
        tests/test_vpn_ui_dashboard.py::test_compact_server_pane_restores_focus || test_rc=$?
else
    run_suite DASHBOARD offscreen tests/test_vpn_ui_dashboard.py || test_rc=$?
    run_suite WINDOW offscreen tests/test_vpn_ui_window.py || test_rc=$?
    run_suite SIDEBAR offscreen tests/test_vpn_ui_sidebar.py || test_rc=$?
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf 'ENVIRONMENT=PASS TRIAL_%s_RC=%s\n' "$PASS_ID" "$test_rc"
[[ "$test_rc" -eq 0 ]]
~~~

## E. Завершение и отчёт

Выключите каждого гостя одним sudo-вызовом systemctl poweroff, дождитесь QEMU в том же Bash и задайте на хосте PASS_ID, QEMU_RC и XGW_SERIAL_LOG. Сохраните подготовленный кеш с его инвентарём. Новые испытания используют дочерние копии. До повторного использования нужны закреплённые SHA-256 исходного образа, кеша и инвентаря из отчёта.

~~~bash
set -euo pipefail
[[ "${PASS_ID:?}" =~ ^[ab]$ && "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/$PASS_ID/trial.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK-$PASS_ID.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN-$PASS_ID.json"
sha256sum --strict -c "$pin_dir/accepted-image.sha256" "$pin_dir/prepared.sha256" "$pin_dir/cache.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
~~~

Опубликуйте один обезличенный docs/reports/<UTC>_p2-noble-qt-image-reuse.md при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и входов; PIN, TARGET, REGRESSION, PREPARE, SEAL, OVERLAY_A/B, ENVIRONMENT_A/B, QT_A/B, SHUTDOWN_A/B и APPLY=SKIPPED. Приведите полные SHA-256 принятых исходного образа, запечатанного кеша и инвентаря, версии Python/PyQt/Qt/pytest/coverage, длительности подготовки, запечатывания, создания копий и проверок, счётчики JUnit и два boot_id. Подтвердите, что кеш остался локально. Закрытые образы, приватные данные и пути локального пользователя на GitHub не публикуются. Для первого незавершённого этапа укажите причину.
