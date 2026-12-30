# ThinkCentre · P1 · Выбор второй подписки из архива R4

**Flash · задание `p1-subscription-installed-2026-12-30-8291158c` · 30 декабря 2026 года.**

[Flash](https://github.com/1521572-lang/xgw/blob/113606bf87f664a3243b34549e3b94456ed551f3/docs/reports/p1-subscription-click-2026-12-30-8a352eee.md) подтвердила выбор второй подписки мышью и клавиатурой из исходников. Теперь проверьте те же события на модулях, установленных во временный каталог из [принятого архива R4](https://github.com/1521572-lang/xgw/blob/99d9505f82e682fe6cce13f351123fb663d3987c/docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.json). Сверьте число серверов и число свежих ответов, сохранение выбора после свежего замера и отсутствие управляющих запросов.

**Границы.** Только Flash в одноразовой VM Qt без сети. Синтетические каталоги. Запросы панели подменены, POST запрещён. Рабочий шлюз, реальные подписки, служебные файлы шлюза и удалённая карточка исключены. Запрещены CI, новый допуск, наблюдение, установка, откат, выпуск и слияние. Отдельное согласие владельца на изменение рабочего R2 отсутствует.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `8291158c2c0127573a74254b724a433c3f3f93f4` |
| Родитель и основа | `8a352eee889b4424e62babbe6d7f9b185e602817` |
| Ref | `refs/heads/codex/subscription-installed-20261230` |
| SHA-256 бандла | `35ec79b79441815332a364c965f8f8dfb1d180c1a0906d81253143997a8407ae` |
| candidate.tar | `3bd1fcf9749ede6ffe637beee7a042847875c5c7bc09b42df27dc139ccdb68c1` |
| parent.tar | `327e62d882660f0d562100db3889b249e46f9bc739edc6230fbc1258dbcbac83` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| Отчёт о выборе подписки | `113606bf87f664a3243b34549e3b94456ed551f3` |
| Основа проверки R4 | `bd7db5096bd5e89d73625d618e2bc06cd36da648` |
| Отчёт о переключателе | `53f65afc2fe198f08a465b9722555dec61cabc9e` |
| SHA-256 DASHBOARD.xml | `424fa1dff3e87f9fdfa8fb09c8b76e0ce7a45c98a288e484a726d3a7bda19707` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=8291158c2c0127573a74254b724a433c3f3f93f4
parent=8a352eee889b4424e62babbe6d7f9b185e602817
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-installed-20261230
card=docs/handoff/P1-SUBSCRIPTION-INSTALLED-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-installed.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-installed.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-installed-2026-12-30-8291158c' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-installed-2026-12-30-8291158c.{md,json})"
test "$(git rev-parse "$task^")" = 113606bf87f664a3243b34549e3b94456ed551f3
test "$(git rev-parse "$task^^")" = ee78d0766e9ff4a1d2578c077214119adb0ae6c1
test "$(git rev-parse "$task^^^")" = 33926cfa3256fe26c3d79382d0d0be309d3d3150
test "$(git rev-parse "$task^^^^")" = 2089e0c71227b25237bfb541cdfc1d04d0cefe81
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "33926cfa3256fe26c3d79382d0d0be309d3d3150:docs/handoff/P1-SUBSCRIPTION-CLICK-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'b70dc1b94e9d3b1d8a90c01f8f4266d5240a14d55c8ec3545c08fa2db7b4820a  -'
git show "33926cfa3256fe26c3d79382d0d0be309d3d3150:docs/handoff/artifacts/xgw-p1-subscription-click.bundle" | sha256sum | grep -Fx 'dc6ec1171969caccf89b3bac7e09d497250cfd67a7196235fab361e1211476c0  -'
git show "113606bf87f664a3243b34549e3b94456ed551f3:docs/reports/p1-subscription-click-2026-12-30-8a352eee.md" | sha256sum | grep -Fx 'ecc8c5808708c270f619e450f1c63479fba92d70502e98a353100ab35405a7e6  -'
git show "113606bf87f664a3243b34549e3b94456ed551f3:docs/reports/p1-subscription-click-2026-12-30-8a352eee.json" | sha256sum | grep -Fx '4b7a099ce784d9b760c3bb4ece1eb765711521f3e34acf9de45d207d828784be  -'
git show "99d9505f82e682fe6cce13f351123fb663d3987c:docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.json" | sha256sum | grep -Fx '52f0db1b91fd16184c835c97573df2dacffce529f687108403ea69d09d7900b3  -'
git show "99d9505f82e682fe6cce13f351123fb663d3987c:docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.md" | sha256sum | grep -Fx 'e6a842d38e0c6b1962508f2dc9036187564beedc708ad74fa9a11c85267b6adb  -'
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
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t114')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t54')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_archive_gui.py\ntests/test_release_archive_gui.py')"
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
35ec79b79441815332a364c965f8f8dfb1d180c1a0906d81253143997a8407ae  code.bundle
3bd1fcf9749ede6ffe637beee7a042847875c5c7bc09b42df27dc139ccdb68c1  candidate.tar
327e62d882660f0d562100db3889b249e46f9bc739edc6230fbc1258dbcbac83  parent.tar
d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a  files
fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c  control.tar
d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4  dashboard.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2  gui
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
~~~

Принимается точное совпадение всех SHA-256. Включая gui `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` и dashboard.py `d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4`. Любая ошибка означает PIN=BLOCKED. Применять исключения или подменять пины нельзя.

Контрольный архив исходников R2 нужен для сверки дельты. Все запуски Qt с установленными модулями выполняются из одного архива R4. Две фазы упакованного интерфейса используют копии модулей из временного каталога внутри VM. Его SHA-256 и размер обязательны.

## B. Входы и образ

Используйте подготовленный образ Qt из принятой проверки R3. Укажите абсолютный XGW_ACCEPTED_VM_IMAGE и XGW_BASELINE_ARCHIVE к сохранённому v0.2.0. При отсутствии любого из них укажите INPUTS=BLOCKED. PRIOR_XML при наличии указывает на DASHBOARD.xml 112/112 из 113606bf. Сверьте образ и его основание по карточке стенда. Создайте новый instance-id. Передайте input через диск только для чтения и отдельный диск для результатов. KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Запишите последовательную консоль от запуска до выключения.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar control.tar dashboard.py gui delta names input/
baseline=${XGW_BASELINE_ARCHIVE:?}
[[ "$baseline" = /* && -f "$baseline" && ! -L "$baseline" ]]
test "$(stat -c %s "$baseline")" = 2210773
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$baseline" | sha256sum --strict -c -
install -m 0400 -- "$baseline" input/baseline.tar.gz
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    [[ "$PRIOR_XML" = /* && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' 424fa1dff3e87f9fdfa8fb09c8b76e0ce7a45c98a288e484a726d3a7bda19707 "$PRIOR_XML" | sha256sum --strict -c -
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

Контрольная версия использует прежний ключ --subscription-choices. Кандидат получает только --subscription-input. Оба используют один и тот же архив и идентичный файл dashboard.py. У каждой фазы свой новый каталог.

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
out="$XGW_RESULT_DIR/p1-subscription-installed-2026-12-30-8291158c"
mkdir -m 700 "$out" "$work"/{candidate,parent,tmp,home,runtime,root}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate parent; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
for tree in parent candidate; do
    cmp "$work/$tree/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/dashboard.py"
done
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
env -i HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
    timeout -k 10s 5m /usr/bin/python3 -I -B docs/helpers/release_repack.py \
    --baseline "$XGW_INPUT_DIR/baseline.tar.gz" --output "$out/archive" >"$out/REPACK.log" 2>&1
r4="$out/archive/$file"
sum=d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
test "$(stat -c %s "$r4")" = 2232428
printf '%s  %s\n' "$sum" "$r4" cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599 "$r4.sha256" | sha256sum --strict -c -
(cd "$out/archive" && sha256sum --strict -c "$file.sha256")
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
record PARENT "$work/parent" offscreen tests/test_release_archive_gui.py
record HELPER "$work/candidate" offscreen tests/test_release_archive_gui.py
record DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py

packed() (
    phase=$1 checkout=$2 option=$3
    cd "$checkout"
    timeout -k 15s 25m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH=. \
        "$TEST_PY" -P -B -m docs.helpers.release_archive_gui --archive "$r4" \
        --sha256 "$sum" --output "$out/$phase" "$option" 2>&1 | tee "$out/$phase.log"
)
for phase in CONTROL INSTALLED; do
    rc=0
    if [[ "$phase" == CONTROL ]]; then
        packed CONTROL "$work/parent" --subscription-choices || rc=$?
    else
        packed INSTALLED "$work/candidate" --subscription-input || rc=$?
    fi
    printf '%s RC=%s\n' "$phase" "$rc" | tee -a "$out/steps.log"
done
printf '%s  %s\n' "$sum" "$r4" cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599 "$r4.sha256" | sha256sum --strict -c -
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

out, inputs = map(Path, sys.argv[1:])
steps = (out / "steps.log").read_text().splitlines()
assert steps == [name + " RC=0" for name in ("PARENT", "HELPER", "DASHBOARD", "CONTROL", "INSTALLED")]

def passed(xml, count):
    rows = read(xml, Path.cwd())
    assert len(rows) == count and all(row["outcome"] == "passed" for row in rows.values()), xml
    return set(rows)

parent = passed(out / "PARENT.xml", 73)
helper = passed(out / "HELPER.xml", 78)
extra = helper - parent
assert parent < helper and len(extra) == 5 and all("subscription-input" in key for key in extra)
dashboard = passed(out / "DASHBOARD.xml", 112)
prior = inputs / "prior.xml"
if prior.is_file():
    assert dashboard == passed(prior, 112)
    print("PRIOR_XML=PASS 112/112")
else:
    print("PRIOR_XML=NOT_AVAILABLE")

base = {"PACKED_DEGRADED": 4, "PACKED_MOUSE_HANDOFF": 3}
cases = {"COUNT": ("test_subscription_picker_never_counts_enabled_rows_as_live", 1),
         "MAP": ("test_subscription_map_tracks_fresh_replies_and_label_changes", 1),
         "PICKER": ("test_subscription_picker_shows_both_catalogs_with_one_reply", 1),
         "INPUT": ("test_subscription_input_reaches_second_catalog", 6)}
previous = {}
for run, total in (("CONTROL", 11), ("INSTALLED", 25)):
    folder = out / run
    expected = dict(base)
    log = (out / (run + ".log")).read_text().splitlines()
    for marker in ("PACKED_SIDEBAR_BYTES=MATCH", "PACKED_CATALOG_BYTES=MATCH",
                   "PACKED_SUBSCRIPTION_BYTES=MATCH", "PACKED_GUI=PASS"):
        assert log.count(marker) == 1, (run, marker)
    for group, (node, size) in cases.items():
        if run == "CONTROL" and group in ("PICKER", "INPUT"):
            continue
        for suffix in ("", "_X11"):
            expected["PACKED_SUBSCRIPTION_" + group + suffix] = size
    assert {p.stem for p in folder.glob("*.xml")} == set(expected)
    assert sum(expected.values()) == total
    for phase, count in expected.items():
        rows = passed(folder / (phase + ".xml"), count)
        assert f"{phase}=PASS CASES={count}" in log
        assert "IMPORTS=INSTALLED_PREFIX" in (folder / (phase + ".log")).read_text().splitlines()
        if phase in previous:
            assert previous[phase] == rows
        previous[phase] = rows
        if phase in base:
            continue
        group = phase.removeprefix("PACKED_SUBSCRIPTION_").removesuffix("_X11")
        method = cases[group][0]
        wanted = {k for k in dashboard if k.endswith("::" + method) or "::" + method + "[" in k}
        assert rows == wanted, phase
    print(run, total, "PASS")
print("CONTRACT=PASS")
PY
sha256sum "$out"/*.xml "$out"/*.log "$out"/{CONTROL,INSTALLED}/*.{xml,log}
~~~

В HELPER нужны все пять вариантов subscription-input, включая код 77, отказ и расхождение каждого из пяти файлов. В INSTALLED проверьте 13 событий offscreen и 12 X11 в 10 XML. По каждому из двух режимов Qt зафиксируйте счётчики, карту, выбор 1/2 и 2/2 и шесть комбинаций мыши и клавиатуры со свежим, устаревшим и отсутствующим замером. При 125+1 строках второй источник доступен даже при нуле ответов. После свежего ответа в нём появляется ровно один сервер. Выбор сохраняется и при переходе в раздел подписок. Управляющих запросов должно быть ноль. Сверьте последовательность действий с утверждениями тестов. При любом расхождении укажите первый проблемный этап, точный сценарий и причину. Пропуски, отсутствие X11, импорты из checkout, дописывание отчётов вручную или повтор до успеха исключают PASS.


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

## D. Результат

Одним коммитом с `[skip ci]` опубликуйте `docs/reports/p1-subscription-installed-2026-12-30-8291158c.md` и одноимённый JSON в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, gui_sha256, control_tar_sha256, dashboard_py_sha256, delta_sha256, names_sha256, prior_report_sha=113606bf87f664a3243b34549e3b94456ed551f3, prior_report_md_sha256=ecc8c5808708c270f619e450f1c63479fba92d70502e98a353100ab35405a7e6, prior_report_json_sha256=4b7a099ce784d9b760c3bb4ece1eb765711521f3e34acf9de45d207d828784be. Укажите SHA-256 исходных данных, образа, архива R4 и его sidecar, размер, хеши всех XML и журналов, версии, расхождения окружения и фактические RC. Приложите исходы PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, REPACK, PARENT, HELPER, DASHBOARD, PRIOR_XML, CONTROL, INSTALLED, CONTRACT, SHUTDOWN, OVERALL. Для отсутствующего прежнего XML допустим NOT_AVAILABLE. Сохраните локально DASHBOARD.xml и XML установленных модулей. Публикуйте только обезличенные результаты и полные хеши без журналов, настроек, адресов и идентификаторов устройств.

DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED. OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Приёмка архива требует отдельного согласования владельца для любого изменения на рабочем шлюзе.
