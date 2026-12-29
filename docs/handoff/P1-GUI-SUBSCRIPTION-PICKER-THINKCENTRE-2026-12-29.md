# ThinkCentre · P1 · Выбор второй подписки и подпись пустого каталога Qt

**Flash · задание `p1-gui-subscription-picker-2026-12-29-71c85e43` · 29 декабря 2026 года.**

[Отчёт Flash](https://github.com/1521572-lang/xgw/blob/3cd394fe706e79030e67fa01e20842ef753aeca1/docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md) показал две действующие подписки с непустыми каталогами и один раздел на главном экране R2. Убрана отдельная запись из config.toml. Почему владелец видит один источник, по этому наблюдению определить нельзя. В главном разделе стран при нескольких подписках слева от названия появится порядковый номер и общее количество, например «1/2 · Основная». Проверьте переход ко второй подписке, пока все её серверы молчат, и сохранение выбора после свежего ответа. Единственный отказ предыдущей VM связан с регистром подписи «Серверов нет». Существующий тест окна обязателен без изменений.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка сохранённых входов и результатов, временные файлы и управление одноразовой VM. Прогоны только в VM Qt без сети, с фикстурой панели и отдельным XGW_ROOT. Доступ к рабочему окну и шлюзу, sudo на хосте, сетевые пробы, запросы к панели, установка, откат, сборка, CI и выпуск исключены. Рабочая R2 уже установлена. Для сверки используйте DIRECTORY из предыдущего отчёта.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `71c85e435fd675504385b784789e14ffb08782b5` |
| Родитель и основа | `cbe58946a6cb4c5f5d86fe843351f182f97cb4d8` |
| Ref | `refs/heads/codex/gui-subscription-picker-20261229` |
| SHA-256 бандла | `f3018410e3ee8ca96d6975a6a62e10a395f750b44e6979a22fac940c88115d75` |
| candidate.tar | `6a53e7f94be9ff865b1f22036400ff2e9311b955c67d4a2ec49b02ab5914b8e0` |
| parent.tar | `c1a30c1e0f143321ec2743b3c4184cb5fcdc972f6617cd164b7ed5253f41409f` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R3 · 2 231 833 байта | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R3 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=71c85e435fd675504385b784789e14ffb08782b5
parent=cbe58946a6cb4c5f5d86fe843351f182f97cb4d8
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/gui-subscription-picker-20261229
card=docs/handoff/P1-GUI-SUBSCRIPTION-PICKER-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-gui-subscription-picker.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-picker.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-gui-subscription-picker-2026-12-29-71c85e43' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.{md,json})"
test "$(git rev-parse "$task^")" = 3cd394fe706e79030e67fa01e20842ef753aeca1
test "$(git rev-parse "$task^^")" = 309e96624e6218f4524c91d18b39263c1e7a8b8e
test "$(git rev-parse "$task^^^")" = 86f331f35a07f609a637d314463ee66b1b79525f
test "$(git rev-parse "$task^^^^")" = 3da72489865ab4ecbd6f65a69eddac4c47206481
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "86f331f35a07f609a637d314463ee66b1b79525f:docs/handoff/P1-GUI-SUBSCRIPTION-VISIBILITY-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '1d0070bbeb52a17d91b32881688e65558bdb434a7abb90f539782ac20328e3d3  -'
git show "86f331f35a07f609a637d314463ee66b1b79525f:docs/handoff/artifacts/xgw-p1-gui-subscription-visibility.bundle" | sha256sum | grep -Fx '898b35bcb07f0456b545b1b6f1bd0ad5c2ebf8257516dc877913d6cb22c3c45a  -'
git show "3cd394fe706e79030e67fa01e20842ef753aeca1:docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md" | sha256sum | grep -Fx '89acbab825bbf077d5a8637988004ae22513380666592d8ead06a94fddb76815  -'
git show "3cd394fe706e79030e67fa01e20842ef753aeca1:docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.json" | sha256sum | grep -Fx '71a35197a2f82914bd36811b6a322d107fd7711877044996a0e2f89d7bc3f737  -'
git show "3da72489865ab4ecbd6f65a69eddac4c47206481:docs/reports/p2-gui-active-mobile-2026-12-29-e5a56e9a.md" | sha256sum | grep -Fx 'a43796373ea0d17738719238ea2d5e80396db0a9af9644c93d0d2ca3e114e84d  -'
git show "3da72489865ab4ecbd6f65a69eddac4c47206481:docs/reports/p2-gui-active-mobile-2026-12-29-e5a56e9a.json" | sha256sum | grep -Fx 'b35111f6c1d170e47fc69b6cb6316098209af74f8649e2932cd2801131cdd6de  -'
git show "f0045af883b2565c4dec1264f0056b53ab7958d3:docs/handoff/P1-MOBILE-STATUS-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'c8e480a98a21f8a4690f563ebed5d8ab07c898e74b91ea5c0a93866e6b499c34  -'
git show "0f44e7c6309ffb70f2e41d6353583dce3488a8f9:docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.json" | sha256sum | grep -Fx '9d024567966514a72cadf6e6d7617f342e2f7909d75de70ec58e0d7e8e709e36  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t104')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t44')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'src/xgw/gui/listing.py\ntests/test_vpn_ui_dashboard.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$parent" "$code" -- "${ship[@]}" >"$pin/gui"
test "$(cat "$pin/gui")" = "$(printf 'src/xgw/gui/listing.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
f3018410e3ee8ca96d6975a6a62e10a395f750b44e6979a22fac940c88115d75  code.bundle
6a53e7f94be9ff865b1f22036400ff2e9311b955c67d4a2ec49b02ab5914b8e0  candidate.tar
c1a30c1e0f143321ec2743b3c4184cb5fcdc972f6617cd164b7ed5253f41409f  parent.tar
0e20a70d8a9606450834cd829fed84e20101b487bf33f33e8159fe9cebc904e0  files
42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2  gui
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
~~~


## B. Входы и образ

Используйте подготовленный образ Qt из принятой проверки R3. Укажите абсолютный XGW_ACCEPTED_VM_IMAGE и при наличии сохранённый PRIOR_XML по cbe58946. Для проверки прошлого XML нужен именно протокол 105/105. При его отсутствии укажите NOT_AVAILABLE. Сверьте образ и его основание по карточке стенда. Создайте новый instance-id. Передайте input через диск только для чтения и отдельный диск для результатов. KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Запишите последовательную консоль от запуска до выключения.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar gui delta names input/
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    [[ "$PRIOR_XML" = /* && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' f57080b573215cc6c5634c10712ee0af9d0b98305e43862f1def4a0fac95c077 "$PRIOR_XML" | sha256sum --strict -c -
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

В распаковку родителя перенесите только tests/test_vpn_ui_dashboard.py. Файл tests/test_vpn_ui_window.py у обеих ревизий совпадает. На родителе ожидаются два отказа. В WINDOW прежняя подпись начинается со строчной буквы, а в новом сценарии у первого источника отсутствует указатель 1/2. Укажите первые несовпадения. Окружение, импорт, отсутствие фикстуры или сбой Qt не засчитывать. Выполните доступные фазы кандидата независимо от результата родителя.

В гостевой консоли задайте XGW_INPUT_DIR и XGW_RESULT_DIR. При необходимости используйте ранее подготовленное окружение Qt. Сохраните версии пакетов и сравните с принятым стендом. Выполняйте тесты в одном сеансе обычного пользователя. Временная остановка фоновых обновлений через `--prepare-offline-guest` допустима только внутри проверенного одноразового гостя без сети. При отсутствии готового образа укажите IMAGE=BLOCKED. При отсутствии Xvfb или dbus-run-session выполните все доступные фазы offscreen, а для X11 укажите BLOCKED.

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
work=$(mktemp -d /var/tmp/xgw-gui-picker.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-gui-subscription-picker-2026-12-29-71c85e43"
mkdir -m 700 "$out" "$work"/{candidate,parent,home,runtime,root}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate parent; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
install -m 0600 tests/test_vpn_ui_dashboard.py "$work/parent/tests/test_vpn_ui_dashboard.py"
cmp tests/test_vpn_ui_dashboard.py "$work/parent/tests/test_vpn_ui_dashboard.py"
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
record BASELINE "$work/parent" offscreen "${target[3]}" "$window_case"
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
record X11 "$work/candidate" xcb "${target[@]}" "$window_case" \
    tests/test_vpn_ui_dashboard.py::test_hidden_server_cannot_be_current \
    tests/test_vpn_ui_dashboard.py::test_mobile_group_stays_separate_and_restores_subscription_filter \
    tests/test_vpn_ui_window.py::test_map_tracks_a_pin_change_and_restoration_from_gateway_state
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

out, inputs = map(Path, sys.argv[1:])
expected = {"TARGET": 8, "DASHBOARD": 106, "SIDEBAR": 44, "WINDOW": 9, "MAP": 1,
            "LISTING": 13, "BUILTIN": 3, "ACCESS": 2, "X11": 18}
data = {name: read(out / (name + ".xml"), Path.cwd()) for name in expected}
for name, cases in data.items():
    assert len(cases) == expected[name] and all(row["outcome"] == "passed" for row in cases.values())
    print(name, len(cases), "PASS")
baseline = read(out / "BASELINE.xml", Path.cwd().parent / "parent")
picker = {k for k in data["DASHBOARD"] if k.endswith("::test_subscription_picker_shows_both_catalogs_with_one_reply")}
window = {k for k in data["WINDOW"] if k.endswith("::test_sidebar_source_note_reserves_wrapped_height")}
assert len(picker) == len(window) == 1
assert baseline.keys() == picker | window
assert picker <= data["TARGET"].keys() and window <= data["X11"].keys()
assert all(row["outcome"] == "failure" for row in baseline.values())
print("BASELINE", sorted(baseline))
assert (out / "steps.log").read_text().splitlines() == [
    "BASELINE RC=1", "TARGET RC=0", "LISTING RC=0", "BUILTIN RC=0", "ACCESS RC=0",
    "DASHBOARD RC=0", "SIDEBAR RC=0", "WINDOW RC=0", "MAP RC=0", "X11 RC=0",
]
full = set().union(*(data[name] for name in expected if name not in ("TARGET", "X11")))
assert len(full) == 178 and data["TARGET"].keys() <= full
assert data["TARGET"].keys() <= data["X11"].keys() <= full
print("UNIQUE", len(full))
prior = inputs / "prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 105 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == data["DASHBOARD"].keys() - picker
    print("PRIOR_XML=PASS PREVIOUS=105/105")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
PY
sha256sum "$out"/*.xml "$out"/*.log
~~~

На фикстуре VM сначала откройте «Страны» при двух настроенных подписках с непустыми каталогами и одном отвечающем источнике. В узком окне проверьте указатель 1/2, имя и подсказку. Откройте список и выберите второй источник с 0 ответов. После свежего ответа выбор остаётся на 2/2. Перейдите в «Подписки» через Ctrl+3 и сверьте обе строки и выделение. Убедитесь, что ручные ссылки, убранная запись, общий мобильный сервер и пул не увеличивают число подписок. После удаления первой подписки из снимка вторая остаётся выбранной, дробь и подсказка исчезают. Проверьте прежнее «Серверов нет» без изменения теста, обе темы и высоту после 280→200→280. Повторы X11 включают оба прежних расхождения и предыдущие 16 проверок. Сверьте отсутствие POST и отсутствие мобильных узлов в обычных строках. Ответы и смену состава моделируйте только подачей фиктивных снимков. Не инициируйте реальный опрос. Укажите результаты только по выполненным действиям.

## D. Завершение и отчёт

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

Опубликуйте `docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, gui_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, BASELINE, TARGET, LISTING, BUILTIN, ACCESS, DASHBOARD, SIDEBAR, WINDOW, MAP, X11, PRIOR_XML, SHUTDOWN и OVERALL укажите исход и первую причину отказа. Укажите расхождения с предыдущим окружением, фактическое число успешных и отклонённых сценариев на родителе, отсутствие пропусков на кандидате, 178 уникальных идентификаторов и результат 18 повторов X11. Сохраните локально DASHBOARD.xml и WINDOW.xml для следующей сверки. Укажите полные 64 символа каждого доступного SHA-256. Не публикуйте приватные материалы, адреса, настройки, пути, журналы, XML, токены и идентификаторы устройств. Укажите DIRECTORY=NOT_RECHECKED и отдельно prior_directory=TWO_CONFIGURED со ссылкой на предыдущий отчёт. Для нового результата обязательна штатная проверка contract-check без обхода. Укажите точное множество пересечений, доступность прошлого XML и первое расхождение для каждой ошибки. Для фаз обновления OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN.
