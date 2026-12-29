# ThinkCentre · P1 · Подписка без отвечающих серверов в Qt

**Flash · задание `p1-gui-subscription-visibility-2026-12-29-cbe58946` · 29 декабря 2026 года.**

[Flash](https://github.com/1521572-lang/xgw/blob/3da72489865ab4ecbd6f65a69eddac4c47206481/docs/reports/p2-gui-active-mobile-2026-12-29-e5a56e9a.md) приняла прежний кандидат, 158/158 и 9/9 повторов X11. Владелец видит в списке только одну из двух подписок. Встроенный Qt скрывал раздел целиком при нуле ответов. Proton при наличии источника показывал его, но не объяснял отдельный учёт мобильных серверов. По прошлому отчёту состав рабочих подписок неизвестен. Проверьте два окна и управление подписками на синтетических данных.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка сохранённых входов и результатов, временные файлы и управление одноразовой VM. Все прогоны только в госте без сети, с фикстурой панели и отдельным XGW_ROOT. Вне визуальной сверки открытого окна исключены доступ к рабочему шлюзу и его изменение, sudo на хосте, сетевых проб, запросов к панели, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Кандидат меняет только Qt и тесты относительно родителя. Архивы R2 и R3 служат ориентирами для сравнения исходников.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `cbe58946a6cb4c5f5d86fe843351f182f97cb4d8` |
| Родитель и основа | `e5a56e9aca6ca595c17d51b4396129e364d6dfed` |
| Ref | `refs/heads/codex/gui-subscription-visibility-20261229` |
| SHA-256 бандла | `898b35bcb07f0456b545b1b6f1bd0ad5c2ebf8257516dc877913d6cb22c3c45a` |
| candidate.tar | `c1a30c1e0f143321ec2743b3c4184cb5fcdc972f6617cd164b7ed5253f41409f` |
| parent.tar | `d7191e6a2c4efd4ea0aed0c39fbf06563326c147af7d27ccabfd1ee19872a78b` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R3 · 2 231 833 байта | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R3 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |

## Обращение владельца по установленной R2

Если на ThinkCentre у Flash уже открыто окно XGW в сеансе владельца, разрешена только визуальная сверка штатных списков через «Подписки» (Ctrl+3) → «Изменить». Запишите лишь количество действующих и убранных подписок и наличие второй карточки, ошибки обновления и нулевого каталога. Отделите одиночные ссылки от подписок. Только просмотр уже загруженных данных. Не открывайте редактор и другие окна, не вводите учётные данные, не нажимайте «Вернуть», «Обновить», «Добавить», переключатели и кнопки серверов. Не считывайте файлы шлюза, журналы, переменные или ответы API. Не копируйте снимки экрана, имена, ссылки, адреса и тексты ошибок. При отсутствии такого доступа укажите DIRECTORY=UNAVAILABLE и продолжите VM. Если видна ровно одна активная запись и нет убранных, зафиксируйте ONE_CONFIGURED. При двух активных — TWO_CONFIGURED, при убранной второй — SECOND_HIDDEN. Результат VM отдельно от причины на R2.

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=cbe58946a6cb4c5f5d86fe843351f182f97cb4d8
parent=e5a56e9aca6ca595c17d51b4396129e364d6dfed
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/gui-subscription-visibility-20261229
card=docs/handoff/P1-GUI-SUBSCRIPTION-VISIBILITY-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-gui-subscription-visibility.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-subscriptions.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-gui-subscription-visibility-2026-12-29-cbe58946' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.{md,json})"
test "$(git rev-parse "$task^")" = 3da72489865ab4ecbd6f65a69eddac4c47206481
test "$(git rev-parse "$task^^")" = d99ee65801ec2bffdc26a5e70aa702c71ff3824d
test "$(git rev-parse "$task^^^")" = bfd334d089398a68d064379daf9aa70e665f77e9
test "$(git rev-parse "$task^^^^")" = dcc46d212877a8f4f10a386ec87778dd8218080a
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "bfd334d089398a68d064379daf9aa70e665f77e9:docs/handoff/P2-GUI-ACTIVE-MOBILE-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '526045a895d444950179c6142c75dab7bd139b6f14858e5782cb7083353d22fc  -'
git show "bfd334d089398a68d064379daf9aa70e665f77e9:docs/handoff/artifacts/xgw-p2-gui-active-mobile.bundle" | sha256sum | grep -Fx '06b4140f3a4ffbb4c79c793af044299fd95a427c713d3a6f3a678e310d5b2f30  -'
git show "3da72489865ab4ecbd6f65a69eddac4c47206481:docs/reports/p2-gui-active-mobile-2026-12-29-e5a56e9a.md" | sha256sum | grep -Fx 'a43796373ea0d17738719238ea2d5e80396db0a9af9644c93d0d2ca3e114e84d  -'
git show "3da72489865ab4ecbd6f65a69eddac4c47206481:docs/reports/p2-gui-active-mobile-2026-12-29-e5a56e9a.json" | sha256sum | grep -Fx 'b35111f6c1d170e47fc69b6cb6316098209af74f8649e2932cd2801131cdd6de  -'
git show "dcc46d212877a8f4f10a386ec87778dd8218080a:docs/reports/p1-selective-pair-window-2026-12-29-f4d6a3dd.json" | sha256sum | grep -Fx 'f44139903ae3b064445f119d30cc518486818635222298a700bf78c37caa5956  -'
git show "f0045af883b2565c4dec1264f0056b53ab7958d3:docs/handoff/P1-MOBILE-STATUS-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'c8e480a98a21f8a4690f563ebed5d8ab07c898e74b91ea5c0a93866e6b499c34  -'
git show "0f44e7c6309ffb70f2e41d6353583dce3488a8f9:docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.json" | sha256sum | grep -Fx '9d024567966514a72cadf6e6d7617f342e2f7909d75de70ec58e0d7e8e709e36  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t103')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t43')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\ntests/test_gui_listing.py\ntests/test_gui_qt.py\ntests/test_vpn_ui_dashboard.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$parent" "$code" -- "${ship[@]}" >"$pin/gui"
test "$(cat "$pin/gui")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
898b35bcb07f0456b545b1b6f1bd0ad5c2ebf8257516dc877913d6cb22c3c45a  code.bundle
c1a30c1e0f143321ec2743b3c4184cb5fcdc972f6617cd164b7ed5253f41409f  candidate.tar
d7191e6a2c4efd4ea0aed0c39fbf06563326c147af7d27ccabfd1ee19872a78b  parent.tar
ef64724d95559b677e2614ffef3999b20c178a196435d5830ef815c6becf7231  files
d0be885e3846f4e279f2e04d6b116b9ed7090e0a0d46728284227ffc15c64c09  gui
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
~~~


## B. Входы и образ

Используйте подготовленный образ Qt из принятой проверки R3. Укажите абсолютный XGW_ACCEPTED_VM_IMAGE и при наличии сохранённый PRIOR_XML по e5a56e9a. Для проверки прошлого XML нужен именно протокол 104/104. При его отсутствии укажите NOT_AVAILABLE. Сверьте образ и его основание по карточке стенда. Создайте новый instance-id. Передайте input через диск только для чтения и отдельный диск для результатов. KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Запишите последовательную консоль от запуска до выключения.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar gui delta names input/
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    [[ "$PRIOR_XML" = /* && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' db35007071d50a3bf50094d6feaeef6738c6cd1af529283fd48f8ce9ae815b5d "$PRIOR_XML" | sha256sum --strict -c -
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

В родительскую распаковку перенесите только три тестовых файла кандидата. Все семь новых проверок должны воспроизвести расхождение на родителе. Причины — исчезновение пустых разделов и отсутствие счётчика подписок. Запишите первое расхождение каждого сценария. Ошибка импорта, фикстуры, окружения или сбой Qt требуют отдельного разбора. Продолжите доступные фазы на кандидате.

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
work=$(mktemp -d /var/tmp/xgw-gui-subscriptions.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-gui-subscription-visibility-2026-12-29-cbe58946"
mkdir -m 700 "$out" "$work"/{candidate,parent,home,runtime,root}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate parent; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
for file in tests/test_gui_listing.py tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py; do
    install -m 0600 "$file" "$work/parent/$file"
    cmp "$file" "$work/parent/$file"
done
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
)
record BASELINE "$work/parent" offscreen "${target[@]}"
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
record X11 "$work/candidate" xcb "${target[@]}" \
    tests/test_vpn_ui_dashboard.py::test_hidden_server_cannot_be_current \
    tests/test_vpn_ui_dashboard.py::test_mobile_group_stays_separate_and_restores_subscription_filter \
    tests/test_vpn_ui_window.py::test_map_tracks_a_pin_change_and_restoration_from_gateway_state
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

out, inputs = map(Path, sys.argv[1:])
expected = {"TARGET": 7, "DASHBOARD": 105, "SIDEBAR": 44, "WINDOW": 9, "MAP": 1,
            "LISTING": 13, "BUILTIN": 3, "ACCESS": 2, "X11": 16}
data = {name: read(out / (name + ".xml"), Path.cwd()) for name in expected}
for name, cases in data.items():
    assert len(cases) == expected[name] and all(row["outcome"] == "passed" for row in cases.values())
    print(name, len(cases), "PASS")
baseline = read(out / "BASELINE.xml", Path.cwd().parent / "parent")
assert baseline.keys() == data["TARGET"].keys()
assert all(row["outcome"] == "failure" for row in baseline.values())
print("BASELINE", sorted(baseline))
assert (out / "steps.log").read_text().splitlines() == [
    "BASELINE RC=1", "TARGET RC=0", "LISTING RC=0", "BUILTIN RC=0", "ACCESS RC=0",
    "DASHBOARD RC=0", "SIDEBAR RC=0", "WINDOW RC=0", "MAP RC=0", "X11 RC=0",
]
full = set().union(*(data[name] for name in expected if name not in ("TARGET", "X11")))
assert len(full) == 177 and data["TARGET"].keys() <= full
assert data["TARGET"].keys() <= data["X11"].keys() <= full
print("UNIQUE", len(full))
prior = inputs / "prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 104 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == data["DASHBOARD"].keys() - data["TARGET"].keys()
    print("PRIOR_XML=PASS PREVIOUS=104/104")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
PY
sha256sum "$out"/*.xml "$out"/*.log
~~~

В обеих версиях Qt проверьте основной источник и второй с нулём ответов, ошибкой получения, пустым каталогом и только мобильными адресами. Сверьте число подписок без ручных ссылок, пула и мобильной группы. Общий мобильный узел учитывается по одному разу у обеих подписок. Обычная выдача не получает недоступные и мобильные строки. Проверьте скрытие, отдельную строку «Вернуть», повторное появление при смене снимка и фильтр поиска. В Proton посмотрите исходный список Ctrl+3 и переход к управлению. На фикстуре журнал действий должен быть пуст. Для X11 повторите также девять сценариев предыдущего задания. Отдельно укажите оценку доступности названий и счётчика в узком окне.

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

Опубликуйте `docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, gui_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, BASELINE, TARGET, LISTING, BUILTIN, ACCESS, DASHBOARD, SIDEBAR, WINDOW, MAP, X11, PRIOR_XML, SHUTDOWN и OVERALL укажите исход и первую причину отказа. Укажите расхождения с предыдущим окружением, фактическое число успешных и отклонённых сценариев на родителе, отсутствие пропусков на кандидате, 177 уникальных идентификаторов и результат повторов X11. Не публикуйте приватные материалы, адреса, настройки, пути, журналы, XML, токены и идентификаторы устройств. Укажите DIRECTORY и счётчики при наличии. Для фаз обновления OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN.
