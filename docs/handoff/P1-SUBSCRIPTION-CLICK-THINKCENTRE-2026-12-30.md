# ThinkCentre · P1 · Подтверждение второй подписки после щелчка по строке Qt

**Flash · задание `p1-subscription-click-2026-12-30-8a352eee` · 30 декабря 2026 года.**

[Отчёт Flash](https://github.com/1521572-lang/xgw/blob/2089e0c71227b25237bfb541cdfc1d04d0cefe81/docs/reports/p1-subscription-popup-2026-12-30-3f1c8f23.md) завершился BLOCKED. Вне экрана все сценарии прошли, а в X11 блокировка сработала ещё до щелчка по второй строке. Проверка требовала, чтобы наведение уже переключило текущий индекс списка. Это не обязательное условие для выбора мышью. Новый сценарий проверяет геометрию обеих строк и данные модели в точке ввода. После единственного щелчка обязательны закрытие списка, один сигнал выбора второй записи, обновление фильтра и сохранение подписки. По этому сбою нельзя заключить, что сломана поставка. Изменён только файл проверок. Три предварительно сверенных пути gui и исходники R4 совпадают с прошлой поставкой.

**Границы.** Только Flash в одноразовой VM Qt без сети. Синтетические каталоги. Запросы панели подменены, POST запрещён. Рабочий шлюз, реальные подписки, служебные файлы шлюза и удалённая карточка исключены. Запрещены CI, новый допуск, наблюдение, установка, откат, выпуск и слияние. Отдельное согласие владельца на изменение рабочего R2 отсутствует.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `8a352eee889b4424e62babbe6d7f9b185e602817` |
| Родитель и основа | `3f1c8f23009a95062307f16fa3f922c6378cdfa5` |
| Ref | `refs/heads/codex/subscription-click-20261230` |
| SHA-256 бандла | `dc6ec1171969caccf89b3bac7e09d497250cfd67a7196235fab361e1211476c0` |
| candidate.tar | `327e62d882660f0d562100db3889b249e46f9bc739edc6230fbc1258dbcbac83` |
| parent.tar | `a1267e7a1c9fba09a7655ade1e71fde26f891e7747b4a3e42b5a1084f4ba976b` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| Отчёт о наведении в X11 | `2089e0c71227b25237bfb541cdfc1d04d0cefe81` |
| Основа проверки R4 | `bd7db5096bd5e89d73625d618e2bc06cd36da648` |
| Отчёт о переключателе | `53f65afc2fe198f08a465b9722555dec61cabc9e` |
| SHA-256 DASHBOARD.xml | `464254bf2d3f46ee1db65aca7822a3f0b6c011fd9db838c1a12ce7e54ceb5e72` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=8a352eee889b4424e62babbe6d7f9b185e602817
parent=3f1c8f23009a95062307f16fa3f922c6378cdfa5
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-click-20261230
card=docs/handoff/P1-SUBSCRIPTION-CLICK-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-click.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-click.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-click-2026-12-30-8a352eee' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-click-2026-12-30-8a352eee.{md,json})"
test "$(git rev-parse "$task^")" = 2089e0c71227b25237bfb541cdfc1d04d0cefe81
test "$(git rev-parse "$task^^")" = 303937faaa859e24c198993b24ccfc27ad5c5de1
test "$(git rev-parse "$task^^^")" = 1ab4e5da3c42c9810f2e89fdd7a01e612b51640b
test "$(git rev-parse "$task^^^^")" = d13efbf4db55995e9434e15f312333bb6a00df1d
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "1ab4e5da3c42c9810f2e89fdd7a01e612b51640b:docs/handoff/P1-SUBSCRIPTION-POPUP-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'fd6759d25ac86e39eccb489c054eac4cff9d3a42f70bc705476e1039d88e8d21  -'
git show "1ab4e5da3c42c9810f2e89fdd7a01e612b51640b:docs/handoff/artifacts/xgw-p1-subscription-popup.bundle" | sha256sum | grep -Fx '79c40f990d826b3185cda65acf7554e92f1b11d4d769b24070324ae8994b10a5  -'
git show "2089e0c71227b25237bfb541cdfc1d04d0cefe81:docs/reports/p1-subscription-popup-2026-12-30-3f1c8f23.md" | sha256sum | grep -Fx '503e646529df6b6b3decf78378ee4037e52c724fdc63632296c629266f187552  -'
git show "2089e0c71227b25237bfb541cdfc1d04d0cefe81:docs/reports/p1-subscription-popup-2026-12-30-3f1c8f23.json" | sha256sum | grep -Fx 'f20717c18d84f95242c58f5eb2417d9c9be05f8c3f505b1643088fa7ff443dea  -'
git show "0b57647d6428aca7e368c46c2939c167a699f6d8:docs/handoff/P1-SUBSCRIPTION-INPUT-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '2dfdf95457b1e83ad92403d42027b13161dcee631d867b0c1786138d393396e2  -'
git show "0b57647d6428aca7e368c46c2939c167a699f6d8:docs/handoff/artifacts/xgw-p1-subscription-input.bundle" | sha256sum | grep -Fx '2e9606e378ec86b8075e5e5381b2e026a3241a195f1243e9aefb7ca1b4bd4728  -'
git show "d13efbf4db55995e9434e15f312333bb6a00df1d:docs/reports/p1-subscription-input-2026-12-30-726aacf2.md" | sha256sum | grep -Fx 'be7422335c5f1da3cd07d3c61e590196e29105e5af3f52ef80a6d71c1dbc7f5b  -'
git show "d13efbf4db55995e9434e15f312333bb6a00df1d:docs/reports/p1-subscription-input-2026-12-30-726aacf2.json" | sha256sum | grep -Fx '79fb6ed40f3cb89ea8b96464fe97e46fdea4b37bbf2bfc331c4576168d831a90  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t113')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t53')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "tests/test_vpn_ui_dashboard.py"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code bd7db5096bd5e89d73625d618e2bc06cd36da648 "$code" -- "${ship[@]}"
git diff --exit-code 71c85e435fd675504385b784789e14ffb08782b5 "$code" -- "${ship[@]}"
git show "53f65afc2fe198f08a465b9722555dec61cabc9e:docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.json" | sha256sum | grep -Fx '265b6d991c311040f70c85d2691ccde47a3a66dbe13dfdaffce8dce295bf8534  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.json" | sha256sum | grep -Fx 'f166a1f45ecbb721fe2ebb6a256fd3603e01bee30f43eae9aa2681dba7057382  -'
git show "$code:tests/test_vpn_ui_dashboard.py" >"$pin/dashboard.py"
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
git diff --name-only "$source_r2" "$code" -- src/xgw/gui/listing.py vpn_ui/xgw/catalog.py vpn_ui/xgw/sidebar.py >"$pin/gui"
test "$(wc -l <"$pin/gui")" -eq 3
test "$(cat "$pin/gui")" = "$(printf 'src/xgw/gui/listing.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git -c tar.umask=0002 archive --format=tar -o "$pin/control.tar" "$source_r2" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
dc6ec1171969caccf89b3bac7e09d497250cfd67a7196235fab361e1211476c0  code.bundle
327e62d882660f0d562100db3889b249e46f9bc739edc6230fbc1258dbcbac83  candidate.tar
a1267e7a1c9fba09a7655ade1e71fde26f891e7747b4a3e42b5a1084f4ba976b  parent.tar
8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0  files
fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c  control.tar
d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4  dashboard.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2  gui
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
Принимается точное совпадение всех SHA-256. Включая gui `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` и dashboard.py `d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4`. Любая ошибка означает PIN=BLOCKED. Применять исключения или подменять пины нельзя.

Контрольная копия использует файлы R2 из Git. В обеих копиях используйте один и тот же новый тест. Обновление рабочего шлюза и пересборка установщика в задание не входят.

## B. Входы и образ

Используйте подготовленный образ Qt из принятой проверки R3. Укажите абсолютный XGW_ACCEPTED_VM_IMAGE и при наличии сохранённый PRIOR_XML по 71c85e43. Для проверки прошлого XML нужен именно протокол 106/106. При его отсутствии укажите NOT_AVAILABLE. Сверьте образ и его основание по карточке стенда. Создайте новый instance-id. Передайте input через диск только для чтения и отдельный диск для результатов. KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Запишите последовательную консоль от запуска до выключения.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar control.tar dashboard.py gui delta names input/
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    [[ "$PRIOR_XML" = /* && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' 464254bf2d3f46ee1db65aca7822a3f0b6c011fd9db838c1a12ce7e54ceb5e72 "$PRIOR_XML" | sha256sum --strict -c -
    install -m 0400 -- "$PRIOR_XML" input/prior.xml
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
image=${XGW_ACCEPTED_VM_IMAGE:?}
[[ "$image" = /* && -f "$image" && ! -L "$image" ]]
printf '%s  %s\n' 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$image" >accepted-image.sha256
sha256sum --strict -c accepted-image.sha256
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/gui.qcow2"
~~~

## C. Изолированная VM

Каждая фаза должна дать отдельный протокол. Выполните доступные фазы независимо от результата контроля. В кандидате запрещены пропуски, падения и замена набора сценариев после запуска. Для выявления сбоев нужен один полный прогон по порядку карточки.

В родителе до подстановки ожидается SHA-256 исходного dashboard.py из INPUTS предыдущего отчёта. В parent и control поверх распакованного архива запускайте новый тест из кандидата. Сверьте байты перед запуском. PARENT требует 6/6 с новым сценарием ввода. Прошлый отказ исходного родителя зафиксирован в предыдущем отчёте. Контроль R2 должен дойти до отсутствия нумерации во всех шести случаях. Преждевременный отказ, в том числе по координатам или активации, блокирует приёмку.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
TEST_PY="${TEST_PY:-$HOME/dns-env/bin/python}"
[[ "$TEST_PY" = /* && -x "$TEST_PY" ]]
work=$(mktemp -d /var/tmp/xgw-input.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-click-2026-12-30-8a352eee"
mkdir -m 700 "$out" "$work"/{candidate,parent,control,home,runtime,root}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate parent; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
printf '%s  %s\n' 64d62f4339acdb03452de22be31ee79b71e6fdabd7ac37b50f28398e748fadfc "$work/parent/tests/test_vpn_ui_dashboard.py" | sha256sum --strict -c -
install -m 0600 tests/test_vpn_ui_dashboard.py "$work/parent/tests/test_vpn_ui_dashboard.py"
cmp tests/test_vpn_ui_dashboard.py "$XGW_INPUT_DIR/dashboard.py"
cp -a "$work/parent/." "$work/control/"
tar -xf "$XGW_INPUT_DIR/control.tar" -C "$work/control"
for tree in control parent candidate; do
    cmp "$work/$tree/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/dashboard.py"
done
cmp tests/test_vpn_ui_window.py "$work/parent/tests/test_vpn_ui_window.py"
run_suite() (
    phase=$1 checkout=$2 platform=$3
    shift 3
    cd "$checkout"
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    timeout -k 15s 15m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${launcher[@]}" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --tb=short --junitxml="$out/$phase.xml" "$@" 2>&1 | tee "$out/$phase.log"
)
record() {
    local rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$out/steps.log"
}
target=(
    tests/test_gui_listing.py::test_subscription_visibility_keeps_configured_sources
    tests/test_gui_qt.py::test_builtin_keeps_empty_subscription_until_hidden
    tests/test_vpn_ui_dashboard.py::test_subscription_directory_distinguishes_mobile_only_from_hidden
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_shows_both_catalogs_with_one_reply
)
window_case=tests/test_vpn_ui_window.py::test_sidebar_source_note_reserves_wrapped_height
selection=tests/test_vpn_ui_dashboard.py::test_subscription_input_reaches_second_catalog
record BASELINE "$work/control" offscreen "$selection"
record PARENT "$work/parent" offscreen "$selection"
record INPUT "$work/candidate" offscreen "$selection"
# Each call runs all six selections in one process. Do not retry individual cases.
reverse=()
for reply in unmeasured stale live; do
    for method in mouse keyboard; do
        reverse+=("$selection[$reply-$method]")
    done
done
record REVERSE "$work/candidate" offscreen "${reverse[@]}"
record REPEAT "$work/candidate" offscreen "$selection"
record X11_REVERSE "$work/candidate" xcb "${reverse[@]}"
record X11_REPEAT "$work/candidate" xcb "$selection"
record TARGET "$work/candidate" offscreen "${target[@]}"
record LISTING "$work/candidate" offscreen tests/test_gui_listing.py
record BUILTIN "$work/candidate" offscreen "${target[1]}" \
    tests/test_gui_qt.py::test_builtin_mobile_group_is_separate_and_requires_confirmation \
    tests/test_gui_qt.py::test_subscription_labels_preserve_literal_text_on_refresh
record ACCESS "$work/candidate" offscreen \
    tests/test_subscription_access.py::test_desktops_hide_dead_and_stale_by_default_and_never_show_labels \
    tests/test_subscription_access.py::test_picker_counts_fresh_replies_instead_of_125_enabled_rows
record DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py
record SIDEBAR "$work/candidate" offscreen tests/test_vpn_ui_sidebar.py
record WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py
record MAP "$work/candidate" offscreen tests/test_vpn_ui_map_visibility.py
record X11 "$work/candidate" xcb "$selection" "${target[@]}" "$window_case" \
    tests/test_vpn_ui_dashboard.py::test_hidden_server_cannot_be_current \
    tests/test_vpn_ui_dashboard.py::test_mobile_group_stays_separate_and_restores_subscription_filter \
    tests/test_vpn_ui_window.py::test_map_tracks_a_pin_change_and_restoration_from_gateway_state
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

out, inputs = map(Path, sys.argv[1:])
expected = {"TARGET": 8, "DASHBOARD": 112, "SIDEBAR": 44, "WINDOW": 9, "MAP": 1,
            "LISTING": 13, "BUILTIN": 3, "ACCESS": 2, "X11": 24, "INPUT": 6, "PARENT": 6,
            "REVERSE": 6, "REPEAT": 6, "X11_REVERSE": 6, "X11_REPEAT": 6}
data = {name: read(out / (name + ".xml"), Path.cwd()) for name in expected}
for name, cases in data.items():
    assert len(cases) == expected[name] and all(row["outcome"] == "passed" for row in cases.values())
    print(name, len(cases), "PASS")
baseline = read(out / "BASELINE.xml", Path.cwd().parent / "control")
picker = {k for k in data["DASHBOARD"] if k.endswith("::test_subscription_picker_shows_both_catalogs_with_one_reply")}
window = {k for k in data["WINDOW"] if k.endswith("::test_sidebar_source_note_reserves_wrapped_height")}
assert len(picker) == len(window) == 1
new = {k for k in data["DASHBOARD"] if "::test_subscription_input_reaches_second_catalog[" in k}
assert len(new) == 6 and baseline.keys() == new == data["INPUT"].keys() == data["PARENT"].keys()
assert new <= data["X11"].keys()
for phase in ("REVERSE", "REPEAT", "X11_REVERSE", "X11_REPEAT"):
    assert data[phase].keys() == new
sequence = list(data["INPUT"])
assert list(data["REPEAT"]) == list(data["PARENT"]) == list(baseline) == sequence
assert list(data["REVERSE"]) == list(data["X11_REVERSE"]) == sequence[::-1]
assert [key for key in data["DASHBOARD"] if key in new] == sequence
assert [key for key in data["X11"] if key in new] == sequence
assert list(data["X11_REPEAT"]) == sequence
for method in ("mouse", "keyboard"):
    assert sum(method in key for key in new) == 3
for reply in ("live", "stale", "unmeasured"):
    assert sum(reply in key for key in new) == 2
assert picker <= data["TARGET"].keys() and window <= data["X11"].keys()
assert all(row["outcome"] == "failure" for row in baseline.values())
import xml.etree.ElementTree as ET
failures = ET.parse(out / "BASELINE.xml").findall(".//testcase/failure")
assert len(failures) == 6
for failure in failures:
    detail = failure.text or ""
    assert "initial.startswith" in detail and "1/2" in detail
print("BASELINE", sorted(baseline), "NUMBERING=6/6")
print("ORDER=PASS FORWARD=6 REVERSE=6 REPEAT=6 X11_REVERSE=6 X11_REPEAT=6")
assert (out / "steps.log").read_text().splitlines() == [
    "BASELINE RC=1", "PARENT RC=0", "INPUT RC=0", "REVERSE RC=0", "REPEAT RC=0",
    "X11_REVERSE RC=0", "X11_REPEAT RC=0", "TARGET RC=0", "LISTING RC=0", "BUILTIN RC=0", "ACCESS RC=0",
    "DASHBOARD RC=0", "SIDEBAR RC=0", "WINDOW RC=0", "MAP RC=0", "X11 RC=0",
]
full = set().union(*(data[name] for name in expected if name not in ("TARGET", "X11", "PARENT", "INPUT", "REVERSE", "REPEAT", "X11_REVERSE", "X11_REPEAT")))
assert len(full) == 184 and data["TARGET"].keys() <= full
assert data["TARGET"].keys() <= data["X11"].keys() <= full
print("UNIQUE", len(full))
prior = inputs / "prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 106 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == data["DASHBOARD"].keys() - new
    print("PRIOR_XML=PASS PREVIOUS=106/106")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
PY
sha256sum "$out"/*.xml "$out"/*.log
~~~

**Проверка результата щелчка.** Использовать синтетическую VM без сети. Обязательны BASELINE, PARENT, INPUT, REVERSE, REPEAT, X11_REVERSE, X11_REPEAT, полные DASHBOARD и X11. Во всех фазах с шестью случаями запускать серию целиком в одном процессе. Не добирать успехи отдельными перезапусками. Проверять обычный и обратный порядок. Для мыши список должен открыться, вторая строка попасть под координаты щелчка и иметь ключ второй подписки. Наведение может сохранять текущую первую строку. Щёлкнуть один раз. Фактический результат должен дать одну активацию индекса 1, закрытие списка, ключ второй подписки и её каталог. Установка индекса кодом, отправка activated напрямую, повтор клика при ошибке, повторное использование результатов предыдущего запуска и изменение поставки запрещены. Если на xcb отказ меняет строку, зафиксируйте первую ошибку каждого случая и раздельно стадию до и после щелчка. Сбой на вызове или входах стенда не засчитывать.
Проверьте на синтетических данных две отдельные записи и 125 + 1 сервер. Сначала отвечают 15 из 125. Во второй подписке один сервер с тремя вариантами замера. Проверьте свежий ответ, ответ двухчасовой давности и отсутствие замера. Перейдите к ней клавишей ↓ и отдельно нажатием на видимую вторую строку выпадающего списка. В обоих случаях требуется одно событие выбора, отсутствие строк первой подписки и ноль POST. После обновления тот же источник показывает ровно один ответ и выбран в разделе «Подписки». Вне проверки нумерации требуются успешные нажатия и у контроля R2. Иные причины блокируют приёмку. Пропуски не допускаются. Контрольные ошибки R2 не устанавливают причину симптома на рабочем экране.
Для отчёта требуются отдельные результаты каждой группы в исходном порядке по XML. Сохраните коды возврата и хеши всех файлов даже при первом отказе. Не объединяйте логи разных процессов. Не используйте ранее отклонённое задание как резерв при сбое.

После любого исхода штатно выключите гостя. Дождитесь QEMU в запустившей его оболочке. Передайте фактический QEMU_RC и путь к журналу XGW_SERIAL_LOG. На хосте выполните контроль только после остановки гостя.

~~~bash
set -euo pipefail
cd "$pin"
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/gui.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c accepted-image.sha256
sha256sum IMAGE-CHECK.log SHUTDOWN.json
~~~

Опубликуйте `docs/reports/p1-subscription-click-2026-12-30-8a352eee.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, gui_sha256, control_tar_sha256, dashboard_py_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, BASELINE, PARENT, INPUT, REVERSE, REPEAT, X11_REVERSE, X11_REPEAT, ORDER, TARGET, LISTING, BUILTIN, ACCESS, DASHBOARD, SIDEBAR, WINDOW, MAP, X11, PRIOR_XML, SHUTDOWN и OVERALL укажите исход и первую причину отказа. Укажите расхождения с предыдущим окружением, фактическое число успешных и отклонённых сценариев в контрольной копии R2, отсутствие пропусков на кандидате, 184 уникальных идентификаторов и результат 24 повторов X11. Сохраните локально DASHBOARD.xml и WINDOW.xml для следующей сверки. Укажите полные 64 символа каждого доступного SHA-256. Не публикуйте приватные материалы, адреса, настройки, пути, журналы, XML, токены и идентификаторы устройств. Укажите 6/6 выборов второй подписки в каждом окружении кандидата, 6/6 у родителя, 0 управляющих запросов, сравнение поставки R4, prior_report_sha=2089e0c71227b25237bfb541cdfc1d04d0cefe81 и DIRECTORY=NOT_RECHECKED и отдельно prior_directory=TWO_CONFIGURED со ссылкой на предыдущий отчёт. Для нового результата обязательна штатная проверка contract-check без обхода. Укажите точное множество пересечений, доступность прошлого XML и первое расхождение для каждой ошибки. Для фаз обновления OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN.
