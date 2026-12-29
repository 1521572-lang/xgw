# ThinkCentre · P1 · Подписки и выбор источника из установленного архива R4

**Flash · задание `p1-gui-subscription-archive-2026-12-29-ac5ce458` · 29 декабря 2026 года.**

[Flash](https://github.com/1521572-lang/xgw/blob/53f65afc2fe198f08a465b9722555dec61cabc9e/docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.md) подтвердила 178 уникальных сценариев, WINDOW 9/9 и X11 18/18 из исходников. Два каталога видны, при 0 ответов второй источник доступен для просмотра, после ответа выбор сохраняется. [На R2](https://github.com/1521572-lang/xgw/blob/3cd394fe706e79030e67fa01e20842ef753aeca1/docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md) зафиксированы две действующие карточки при одном видимом разделе. Примите эту версию из архива, включая проверку высоты подписи, индикатор 1/2, раздельный учёт мобильных серверов, карту и счётчики R3. Причина на R2 остаётся предварительной.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка сохранённых входов и результатов, временные файлы и управление одноразовой VM. Обе перепаковки R4, контроль R3, временные префиксы и прогоны только в VM Noble без сети под обычным пользователем. Источник штатного компонента — проверенный архив v0.2.0. Не подключайте диски хоста и данные шлюза. Запрещены доступ к рабочему окну и шлюзу, sudo на хосте, сетевые пробы, сборка нативного компонента, установка на хост, публикация архива, откат, CI и выпуск. Не трогайте main и integration. Разрешение на R2 использовано. R4 — внутреннее имя артефакта приёмки.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `ac5ce458bd8874253071b2667b869bfea3d17c68` |
| Родитель и основа | `71c85e435fd675504385b784789e14ffb08782b5` |
| Ref | `refs/heads/codex/gui-subscription-archive-20261229` |
| SHA-256 бандла | `002fff6b3748cf56f610ed7358e457fe723baf79c76948df1fc6f627aee9b4db` |
| candidate.tar | `44d0653255481a10235207cbf2bc7f6b7916e6e02d5c547a503b36e77bdea7d2` |
| parent.tar | `6a53e7f94be9ff865b1f22036400ff2e9311b955c67d4a2ec49b02ab5914b8e0` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R3 · 2 231 833 байта | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R3 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| Исходники принятого R3 | `e5eff1514539483285310849b5f8f01f40e1cbde` |
| source-r3.tar | `f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7` |
| База v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| R3 sidecar | `b3f87f62bf65abe263a8d8a96d3df1f5272dec9e9524d3b031094cba741ff741` |
| Дельта к R3 | `ca19f63c7b5ef207fd6c891fc553e23f2b445d3364c4d61b305926b60a8f3ac2` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=ac5ce458bd8874253071b2667b869bfea3d17c68
parent=71c85e435fd675504385b784789e14ffb08782b5
source_r3=e5eff1514539483285310849b5f8f01f40e1cbde
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/gui-subscription-archive-20261229
card=docs/handoff/P1-GUI-SUBSCRIPTION-ARCHIVE-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-gui-subscription-archive.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-archive.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" "$source_r3" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-gui-subscription-archive-2026-12-29-ac5ce458' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.{md,json})"
test "$(git rev-parse "$task^")" = 53f65afc2fe198f08a465b9722555dec61cabc9e
test "$(git rev-parse "$task^^")" = 8bd76484303c5e845217a9a4b408df99ad2249c1
test "$(git rev-parse "$task^^^")" = 555efb8a6e03071331b4f7de72666df3b8816e54
test "$(git rev-parse "$task^^^^")" = 3cd394fe706e79030e67fa01e20842ef753aeca1
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "555efb8a6e03071331b4f7de72666df3b8816e54:docs/handoff/P1-GUI-SUBSCRIPTION-PICKER-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '54adaa05042f693d35231945ab815877cc4abd6b760b9d7834a006a538012b42  -'
git show "555efb8a6e03071331b4f7de72666df3b8816e54:docs/handoff/artifacts/xgw-p1-gui-subscription-picker.bundle" | sha256sum | grep -Fx 'f3018410e3ee8ca96d6975a6a62e10a395f750b44e6979a22fac940c88115d75  -'
git show "53f65afc2fe198f08a465b9722555dec61cabc9e:docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.md" | sha256sum | grep -Fx '550ca569ceb267b6e238c9a33aaf55435b25d9ea8767c973ce6648c81a110990  -'
git show "53f65afc2fe198f08a465b9722555dec61cabc9e:docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.json" | sha256sum | grep -Fx '265b6d991c311040f70c85d2691ccde47a3a66dbe13dfdaffce8dce295bf8534  -'
git show "3cd394fe706e79030e67fa01e20842ef753aeca1:docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md" | sha256sum | grep -Fx '89acbab825bbf077d5a8637988004ae22513380666592d8ead06a94fddb76815  -'
git show "3cd394fe706e79030e67fa01e20842ef753aeca1:docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.json" | sha256sum | grep -Fx '71a35197a2f82914bd36811b6a322d107fd7711877044996a0e2f89d7bc3f737  -'
git show "aceb54f995540ef37c1caf81a525fc5a5656a9f8:docs/handoff/P1-MOBILE-LIVE-ARCHIVE-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'ef4ca4cd16eb15650984a32ff8d202eb519e921291921485aa60e0b4cf7aee3c  -'
git show "f0045af883b2565c4dec1264f0056b53ab7958d3:docs/handoff/P1-MOBILE-STATUS-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'c8e480a98a21f8a4690f563ebed5d8ab07c898e74b91ea5c0a93866e6b499c34  -'
git show "0f44e7c6309ffb70f2e41d6353583dce3488a8f9:docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.json" | sha256sum | grep -Fx '9d024567966514a72cadf6e6d7617f342e2f7909d75de70ec58e0d7e8e709e36  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t105')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t45')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = docs/helpers/release_subscription_prefix.py
git diff --name-only "$parent" "$code" -- "${ship[@]}" >"$pin/gui"
test ! -s "$pin/gui"
test "$(git rev-list --left-right --count "$source_r3...$code")" = "$(printf '0\t21')"
git diff --name-only "$source_r3" "$code" -- "${ship[@]}" >"$pin/qt"
test "$(cat "$pin/qt")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --exit-code "$source_r3" "$code" -- docs/helpers/release_repack.py \
    docs/helpers/release_archive_delta.py docs/helpers/release_archive_gui.py \
    docs/helpers/install_code_readiness.py docs/helpers/gui_dashboard_prefix.py
git diff --exit-code "$parent" "$code" -- tests
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/source-r3.tar" "$source_r3"
cd "$pin"
sha256sum --strict -c - <<'PINS'
002fff6b3748cf56f610ed7358e457fe723baf79c76948df1fc6f627aee9b4db  code.bundle
44d0653255481a10235207cbf2bc7f6b7916e6e02d5c547a503b36e77bdea7d2  candidate.tar
6a53e7f94be9ff865b1f22036400ff2e9311b955c67d4a2ec49b02ab5914b8e0  parent.tar
1cfe9f84834a827f01fabdeea0270915f6b6f5383412bea326d6f3d231da11cb  files
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  gui
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7  source-r3.tar
ca19f63c7b5ef207fd6c891fc553e23f2b445d3364c4d61b305926b60a8f3ac2  qt
PINS
~~~


## B. Входы и образ

Укажите абсолютные пути XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE к сохранённым проверенным архивам v0.2.0 и R2 на стенде. При отсутствии укажите INPUTS=BLOCKED, не ищите файлы вне предоставленного каталога. Для сверки принятых XML передайте PRIOR_DIR с файлами DASHBOARD.xml и WINDOW.xml предыдущей VM при наличии. Подмена хеша останавливает запуск. Используйте принятый образ XGW_ACCEPTED_VM_IMAGE с новым instance-id и чистым оверлеем, 4 vCPU, 4096 МБ, KVM, -nic none. Отдельные диски входов (только чтение) и результатов. Ведите последовательную консоль от старта до завершения без общих каталогов.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar source-r3.tar gui delta names qt input/
for spec in baseline r2; do
    if [[ "$spec" = baseline ]]; then
        path=${XGW_BASELINE_ARCHIVE:?}
        sum=ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
    else
        path=${XGW_R2_ARCHIVE:?}
        sum=2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
    fi
    [[ "$path" = /* && -f "$path" && ! -L "$path" ]]
    printf '%s  %s\n' "$sum" "$path" | sha256sum --strict -c -
    install -m 0400 -- "$path" "input/$spec.tar.gz"
done
for suite in DASHBOARD WINDOW; do
    xml=${PRIOR_DIR:-NOT_AVAILABLE}
    [[ "$xml" != NOT_AVAILABLE && -f "$xml/$suite.xml" ]] || continue
    [[ "$xml" = /* && ! -L "$xml" && ! -L "$xml/$suite.xml" ]]
    case "$suite" in
        DASHBOARD) expected=464254bf2d3f46ee1db65aca7822a3f0b6c011fd9db838c1a12ce7e54ceb5e72 ;;
        WINDOW) expected=d9e1abfc7c4044e9fa97e625b722d0768f00386179cffff366f449fb601ffaef ;;
    esac
    printf '%s  %s\n' "$expected" "$xml/$suite.xml" | sha256sum --strict -c -
    install -m 0400 "$xml/$suite.xml" "input/$suite.xml"
done
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
image=${XGW_ACCEPTED_VM_IMAGE:?}
[[ "$image" = /* && -f "$image" && ! -L "$image" ]]
printf '%s  %s\n' 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$image" >accepted-image.sha256
sha256sum --strict -c accepted-image.sha256
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/gui.qcow2"
~~~

## C. Два архива и два изолированных префикса

Обычный пользователь гостя. Параметры XGW_INPUT_DIR и XGW_RESULT_DIR — абсолютные точки монтирования. TEST_PY — принятый Python с Qt. Порядок фаз фиксирован. Штатный установщик только раскладывает файлы в одноразовые префиксы. В обоих случаях тесты взяты из кандидата. Соберите R3 по закреплённому исходнику и сверьте хеши принятого выпуска. Два архива R4 должны совпасть. При сбое привязки, состава, манифеста или происхождения импортов оформите отказ и выключите гостя. Все блоки C выполните одной сессией Bash.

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
work=$(mktemp -d /var/tmp/xgw-gui-archive.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-gui-subscription-archive-2026-12-29-ac5ce458"
mkdir -m 700 "$out" "$work"/{candidate,parent,source-r3,home,runtime,root,tmp,second}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate parent source-r3; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
IN=$XGW_INPUT_DIR
test "$(stat -c %s "$IN/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$IN/r2.tar.gz")" = 2231692
test ! -s "$IN/gui"
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
for tree in source-r3 candidate second; do
    if [[ "$tree" == second ]]; then
        tar -xf "$IN/candidate.tar" -C "$work/second"
    fi
    env -i HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
        timeout -k 10s 5m /usr/bin/python3 -I -B "$work/$tree/docs/helpers/release_repack.py" \
        --baseline "$IN/baseline.tar.gz" --output "$out/$tree" >"$out/$tree-build.log" 2>&1
    (cd "$out/$tree" && sha256sum --strict -c "$file.sha256")
done
r3="$out/source-r3/$file"
r4="$out/candidate/$file"
test "$(stat -c %s "$r3")" = 2231833
printf '%s  %s\n' 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b "$r3" \
    b3f87f62bf65abe263a8d8a96d3df1f5272dec9e9524d3b031094cba741ff741 "$r3.sha256" | sha256sum --strict -c -
cmp "$r4" "$out/second/$file"
cmp "$r4.sha256" "$out/second/$file.sha256"
r4_sha=$(sha256sum "$r4" | cut -d' ' -f1)
test "$r4_sha" != 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
test "$r4_sha" != 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
sha256sum "$r3" "$r3.sha256" "$r4" "$r4.sha256" >"$out/archives.sha256"
stat -c %s "$r4" >"$out/r4.size"
printf 'REPRODUCIBLE=PASS R4=%s BYTES=%s\n' "$r4_sha" "$(cat "$out/r4.size")"
delta_check() {
    local phase=$1 before=$2 sum=$3 list=$4 n=$5
    local changes=()
    mapfile -t changes <"$IN/$list"
    test "${#changes[@]}" -eq "$n"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
        --previous "$before" --previous-sha256 "$sum" --archive "$r4" --sha256 "$r4_sha" \
        --source "$work/candidate" "${changes[@]}" | tee "$out/$phase.log"
    grep -Fx "ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=$n" "$out/$phase.log"
}
delta_check DELTA_BASE "$IN/baseline.tar.gz" ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 names 39
delta_check DELTA_R2 "$IN/r2.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e delta 7
delta_check DELTA_R3 "$r3" 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b qt 6

bootstrap='
from pathlib import Path
import sys
sys.path.insert(0, sys.argv.pop(1))
from docs.helpers.release_subscription_prefix import prepare, run
sys.path.pop(0)
'
setup="$bootstrap"'
prepare(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
'
driver="$bootstrap"'
raise SystemExit(run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]))
'
for label in r3 r4; do
    archive="$r4"
    checksum="$r4_sha"
    if [[ "$label" == r3 ]]; then
        archive="$r3"
        checksum=9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
    fi
    timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        "$TEST_PY" -I -B -c "$setup" "$work/candidate" "$archive" "$checksum" "$work/$label" \
        2>&1 | tee "$out/$label-stage.log"
    grep -Fx PREFIX=PASS "$out/$label-stage.log"
    grep -E '^MANIFEST=MATCH FILES=[1-9][0-9]*$' "$out/$label-stage.log"
done
test "$(grep '^MANIFEST=MATCH' "$out/r3-stage.log")" = "$(grep '^MANIFEST=MATCH' "$out/r4-stage.log")"
check_prefix() {
    local label pkg path part
    for label in r3 r4; do
        pkg="$work/$label/prefix/opt/xgw/lib/xgw"
        for path in gui/listing.py gui/pages.py watch/status.py; do
            cmp "$pkg/$path" "$work/$label/unpacked/xgw/src/xgw/$path"
        done
        for part in backend catalog overview sidebar; do
            cmp "$pkg/_desktop/vpn_ui/xgw/$part.py" "$work/$label/unpacked/xgw/vpn_ui/xgw/$part.py"
        done
        printf '%s  %s\n' 85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb "$pkg/watch/status.py" | sha256sum --strict -c -
        (
            cd "$pkg"
            sha256sum gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
        ) >"$out/$label-modules-${1:?}.sha256"
    done
    sha256sum --strict -c "$out/archives.sha256"
}
check_prefix before
~~~

### Проверка установленного кода

В каждом дочернем процессе отдельный домашний каталог и корень XGW. Драйвер снимает путь исходников перед импортом приложения. Консоль статуса и панель используют фикстуры. Разрешены только локальные соединения с тестовым сервером внутри гостя. Не меняйте фильтр, подложив другие тесты или модули из checkout. Проверяйте все доступные фазы при обычных отказах тестов. При сбое окружения или проверки импорта укажите причину и точную фазу.

~~~bash
run_suite() (
    phase=$1 tree=$2 platform=$3
    shift 3
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    mkdir -m 700 "$work/home/$phase" "$work/runtime/$phase" "$work/tmp/$phase" || return 2
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home/$phase" \
        XDG_RUNTIME_DIR="$work/runtime/$phase" TMPDIR="$work/tmp/$phase" \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${launcher[@]}" "$TEST_PY" -I -B -c "$driver" "$work/candidate" "$tree" \
        "$out/$phase.xml" "$@" 2>&1 | tee "$out/$phase.log"
)
record() {
    local rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$out/steps.log"
    if ! grep -Fxq IMPORTS=PREFIX "$out/$1.log"; then
        printf '%s IMPORTS=UNVERIFIED\n' "$1" | tee -a "$out/steps.log"
    fi
}
target=(
    tests/test_gui_listing.py::test_subscription_visibility_keeps_configured_sources
    tests/test_gui_qt.py::test_builtin_keeps_empty_subscription_until_hidden
    tests/test_vpn_ui_dashboard.py::test_subscription_directory_distinguishes_mobile_only_from_hidden
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_shows_both_catalogs_with_one_reply
)
window_case=tests/test_vpn_ui_window.py::test_sidebar_source_note_reserves_wrapped_height
record R3_COMPARE "$work/r3" offscreen "${target[3]}" "${target[1]}" "$window_case"
record TARGET "$work/r4" offscreen "${target[@]}"
record LISTING "$work/r4" offscreen tests/test_gui_listing.py
record BUILTIN "$work/r4" offscreen "${target[1]}" \
    tests/test_gui_qt.py::test_builtin_mobile_group_is_separate_and_requires_confirmation \
    tests/test_gui_qt.py::test_subscription_labels_preserve_literal_text_on_refresh
record ACCESS "$work/r4" offscreen \
    tests/test_subscription_access.py::test_desktops_hide_dead_and_stale_by_default_and_never_show_labels \
    tests/test_subscription_access.py::test_picker_counts_fresh_replies_instead_of_125_enabled_rows
record DASHBOARD "$work/r4" offscreen tests/test_vpn_ui_dashboard.py
record SIDEBAR "$work/r4" offscreen tests/test_vpn_ui_sidebar.py
record WINDOW "$work/r4" offscreen tests/test_vpn_ui_window.py
record MAP "$work/r4" offscreen tests/test_vpn_ui_map_visibility.py
record X11 "$work/r4" xcb "${target[@]}" "$window_case" \
    tests/test_vpn_ui_dashboard.py::test_hidden_server_cannot_be_current \
    tests/test_vpn_ui_dashboard.py::test_mobile_group_stays_separate_and_restores_subscription_filter \
    tests/test_vpn_ui_window.py::test_map_tracks_a_pin_change_and_restoration_from_gateway_state
record STATUS "$work/r4" offscreen \
    tests/test_panel.py::test_state_counts_applied_servers_after_mobile_retirement \
    tests/test_runtime.py::test_status_summary_uses_applied_roles_after_mobile_retirement \
    tests/test_runtime.py::test_status_summary_handles_empty_view_and_missing_history \
    tests/test_panel.py::test_state_carries_the_probe_budget_the_node_summary_and_the_probe_url_warning \
    tests/test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions
check_prefix after
for label in r3 r4; do
    cmp "$out/$label-modules-before.sha256" "$out/$label-modules-after.sha256"
done
(cd "$IN" && sha256sum --strict -c sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

out, inputs = map(Path, sys.argv[1:])
r4 = Path.cwd().parent / "r4" / "checks"
r3 = Path.cwd().parent / "r3" / "checks"
expected = {"TARGET": 8, "DASHBOARD": 106, "SIDEBAR": 44, "WINDOW": 9, "MAP": 1,
            "LISTING": 13, "BUILTIN": 3, "ACCESS": 2, "X11": 18, "STATUS": 5}
data = {name: read(out / (name + ".xml"), r4) for name in expected}
for name, cases in data.items():
    assert len(cases) == expected[name], (name, len(cases))
    assert all(row["outcome"] == "passed" for row in cases.values()), name
    print(name, len(cases), "PASS")
status_cases = {
    "test_state_counts_applied_servers_after_mobile_retirement",
    "test_status_summary_uses_applied_roles_after_mobile_retirement",
    "test_status_summary_handles_empty_view_and_missing_history",
    "test_state_carries_the_probe_budget_the_node_summary_and_the_probe_url_warning",
    "test_mobile_group_consent_and_aliases_across_subscriptions",
}
assert {k.split("::")[-1] for k in data["STATUS"]} == status_cases
full = set().union(*(data[k] for k in expected if k not in ("TARGET", "X11")))
assert len(full) == 183
assert data["TARGET"].keys() <= data["X11"].keys() <= full
assert len(data["DASHBOARD"].keys() & data["TARGET"].keys()) == 2
assert len(data["LISTING"].keys() & data["TARGET"].keys()) == 5
assert len(data["BUILTIN"].keys() & data["TARGET"].keys()) == 1
assert len(data["X11"].keys() & data["WINDOW"].keys()) == 2
print("R4_UNIQUE=183 QT=178 STATUS=5 X11=18")
baseline = read(out / "R3_COMPARE.xml", r3)
picker = {k for k in full if k.endswith("::test_subscription_picker_shows_both_catalogs_with_one_reply")}
builtin = {k for k in full if k.endswith("::test_builtin_keeps_empty_subscription_until_hidden")}
window = {k for k in full if k.endswith("::test_sidebar_source_note_reserves_wrapped_height")}
assert len(picker) == len(builtin) == len(window) == 1
assert baseline.keys() == picker | builtin | window
assert picker | builtin <= data["TARGET"].keys() and window <= data["X11"].keys()
assert {k for k in baseline if baseline[k]["outcome"] == "failure"} == picker | builtin
assert baseline[next(iter(window))]["outcome"] == "passed"
assert (out / "steps.log").read_text().splitlines() == [
    "R3_COMPARE RC=1", "TARGET RC=0", "LISTING RC=0", "BUILTIN RC=0", "ACCESS RC=0",
    "DASHBOARD RC=0", "SIDEBAR RC=0", "WINDOW RC=0", "MAP RC=0", "X11 RC=0", "STATUS RC=0",
]
for name in ("DASHBOARD", "WINDOW"):
    prior = inputs / (name + ".xml")
    if prior.is_file():
        old = read(prior, Path.cwd().parent / "parent")
        assert old.keys() == data[name].keys()
        assert all(row["outcome"] == "passed" for row in old.values())
        print("PRIOR_" + name, "PASS", len(old))
    else:
        print("PRIOR_" + name, "NOT_AVAILABLE")
print("CONTRACT_CHECK=PASS")
PY
grep -Fx CONTRACT_CHECK=PASS "$out/contract-check.log"
sha256sum "$out"/*.xml "$out"/*.log
~~~

**Ожидаемые результаты.** Из временного префикса R3 воспроизведите отсутствие 1/2 и скрытие заголовка пустой подписки встроенным Qt при нуле ответов. Контроль WINDOW для пустого каталога R3 проходит. Сбой импорта, нехватка зависимостей или отказ Qt не засчитываются в ожидаемые расхождения. Сверьте первые причины. На R4 оба расхождения устранены. Вручную на фикстуре основной вкладки проверьте вторую подписку при нуле ответов, возврат ответа, смену состава без потери выбора, подпись при пустом каталоге и отсутствие мобильных адресов в обычном списке. Повторите в узком окне и обеих темах. На карте исключённый старый узел не должен отмечаться активным. Зафиксируйте отсутствие управляющих запросов в сценариях просмотра. В STATUS проверяйте только локальные сценарии панели и сводки R3, включая 3/58 по применённым строкам при сводке 5/243 в исходной фикстуре. Для R4 приложите хеши семи изменённых модулей в префиксе до и после тестов. Образ и журналы храните приватно.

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

Опубликуйте `docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, gui_sha256, delta_sha256, names_sha256 и qt_sha256. Сверьте prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 с 53f65afc2fe198f08a465b9722555dec61cabc9e. Для R3 укажите source_r3, source_r3_tar_sha256, r3_sha256 и r3_sidecar_sha256. Для R4 укажите r4_archive_sha256 и r4_sidecar_sha256, размер, оба сравнения и флаги сохранности. При несовпадении не назначайте итоговый архив. Укажите UTC, версии, фактическое число входов без sources.sha256, полный SHA-256 sources.sha256 и доступных XML, журналов и последовательной консоли. Хеши каждого файла — все 64 символа. Для PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, REPACK_R3, BUILD1, BUILD2, REPRODUCIBLE, DELTA_BASE, DELTA_R2, DELTA_R3, PREFIX_R3, PREFIX_R4, R3_COMPARE, TARGET, LISTING, BUILTIN, ACCESS, DASHBOARD, SIDEBAR, WINDOW, MAP, X11, STATUS, PRIOR_DASHBOARD, PRIOR_WINDOW, CONTRACT_CHECK, SHUTDOWN и OVERALL укажите исход, RC и первую причину отказа. Статус NOT_AVAILABLE только при отсутствии прошлого XML. Отделите 178 уникальных Qt и 5 проверок счётчиков от 8 целевых и 18 повторов. Требуется штатное CONTRACT_CHECK=PASS, ноль пропусков у R4 и ровно две ожидаемые причины расхождения R3. Сохраните два архива, два sidecar, XML и журналы в закрытом каталоге стенда. Измерьте SHA до и после. Сохраните исходные отчёты под уникальными именами. Не публикуйте конфигурацию, имена источников, адреса, данные доступа, пути, журналы, XML или частные изображения. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. При успехе следующий шаг — автономная сверка всего комплекта и репетиция возврата к R2 в VM. Закончите после отчёта. Любая установка потребует отдельного решения владельца, строгого допуска и свежей проверенной резервной копии.
