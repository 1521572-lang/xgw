# ThinkCentre · P1 · Linux-архив с фильтром «Отвечают» в веб-панели

Flash, по [отчёту R3](https://github.com/1521572-lang/xgw/blob/ab5d12ce9ee4a11f9d5e2bd9e33b2eeda8f49b97/docs/reports/2026-12-21T1645Z_p2-freepool-web-replies-r3.md) фильтр и подсказки приняты на исходниках `09a60efb`. Проверьте собранную поставку, сравните её с [принятым архивом панели](https://github.com/1521572-lang/xgw/blob/43812c80063433bc578274d2d8ac5ba72b51b222/docs/reports/2026-12-21T1000Z_p1-panel-snapshot-archive.md) и v0.2.0. В кандидате проверки изменены только два помощника и их тесты. Требуются две независимые сборки, контракты помощников, Node.js на упакованных ресурсах, панель из временной установки и Firefox с Chromium. Для каждой фазы сохраните первый результат. Опубликуйте один отчёт при любом исходе.

На хосте обычный пользователь, тестовый клон, сохранённые архивы, локальная сборка без скачивания зависимостей, сравнение файлов, Node с имитацией fetch и QEMU со штатным приоритетом. Все прогоны pytest, установки во временный префикс, запуск демо-панели и браузеров выполняйте только в одноразовых VM. Не обращаться к рабочему XGW, панели, секретам, журналам, службам или копии для отката. На хосте без sudo, смены приоритета, systemctl и установки. Не выполнять внешних проб серверов, слияния, тега или выпуска. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Прежние архивы не заменять, у файлов одинаковое имя.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-web-archive-2026-12-21-bcb802ca` |
| Отчёт и ТЗ R3 | `ab5d12ce9ee4a11f9d5e2bd9e33b2eeda8f49b97` и `0cd5f8ba3d94e19771016f96f03df783c262b952` |
| Отметка о приёмке R3 | `5ad5c8ede10bf7ec25489dfebc947628a14557ad` |
| Кандидат проверки | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764` |
| Принятый код, родитель и предок бандла | `09a60efbe699b73be3785b60a2a52d975f04055b` |
| Ref бандла | `refs/heads/codex/freepool-web-archive-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p1-freepool-web-archive.bundle` |
| SHA-256 бандла | `f08d8a8b62fa61d0f6df9a794361ebdcfd12d39354fffef4c8fc57c7ee419cf2` |
| SHA-256 candidate.tar | `e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9` |
| База сравнения, 2 212 910 байт | `a25e235f6ffe66ff9d935928684194a5c3382c75`, SHA-256 `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6` |
| Отчёт и ТЗ базы сравнения | `43812c80063433bc578274d2d8ac5ba72b51b222` и `c3b551e497cf6ebfaadbff23b708bcfb308ee2b3` |
| Архив v0.2.0, 2 210 773 байта | `30bff0adb238e87b833bdc267fc7cb5741235d5e`, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| GCC и glibc | `13.3.0-6ubuntu2~24.04.2` и `2.39-0ubuntu8.13` |
| Контроль подсказок | `634390bc9552427ebcef983cc6840b268911a6c0` · `b89fb012b25f619e2deb305c76c3f58243ef67e7687183d95cbb966c0e4c75c6` |
| Контроль фильтра | `7c0037513ac079218b4b2eaabdfe1fe391e83b83` · `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9` |
| Контроль устройств | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64` · `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa` |
| Контроль вкладок | `3813c835d623d01432e82e911d01905f2371776f` · `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd` |
| Контроль списков серверов | `096cc5a133efba0de550b5d00a6b434d8e923d52` · `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26` |
| Контроль диалогов | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` · `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |

## A. Закрепление исходников

В полном тестовом клоне задайте `TASK_SHA` коммита публикации карточки и бандла из NEXT_STEP. При расхождении SHA или нарушении изоляции остановите зависимые шаги. Для независимых проверок укажите отдельные результаты. Запишите фактические головы main и integration, ожидается `30bff0ad`. При расхождении отметьте `TARGET_HEADS=CHANGED` и используйте закреплённые версии.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=bcb802ca4678ee87d10c05cf91ba3ee2e4a75764
parent=09a60efbe699b73be3785b60a2a52d975f04055b
report=ab5d12ce9ee4a11f9d5e2bd9e33b2eeda8f49b97
accepted=a25e235f6ffe66ff9d935928684194a5c3382c75
release=30bff0adb238e87b833bdc267fc7cb5741235d5e
tooltip=634390bc9552427ebcef983cc6840b268911a6c0
replies=7c0037513ac079218b4b2eaabdfe1fe391e83b83
keyboard=3813c835d623d01432e82e911d01905f2371776f
lists=096cc5a133efba0de550b5d00a6b434d8e923d52
dialogs=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
devices=e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64
ref=refs/heads/codex/freepool-web-archive-20261221
card=docs/handoff/P1-FREEPOOL-WEB-ARCHIVE-THINKCENTRE-2026-12-21.md
artifact=docs/handoff/artifacts/xgw-p1-freepool-web-archive.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-web-archive.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$tooltip" "$replies" "$accepted" "$release" "$keyboard" "$lists" "$dialogs" "$devices"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
test "$(git show -s --format=%P "$task")" = 5ad5c8ede10bf7ec25489dfebc947628a14557ad
test "$(git rev-parse "$task^^")" = "$report"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T1645Z_p2-freepool-web-replies-r3.md)" = "$report"
git merge-base --is-ancestor 0cd5f8ba3d94e19771016f96f03df783c262b952 "$report"
git show "$report:docs/reports/2026-12-21T1645Z_p2-freepool-web-replies-r3.md" | sha256sum | grep -Fx '5ed8b3cf7473833f43b971c43cdc1c7c8355402a49f73c238179846542314860  -'
git show 0cd5f8ba3d94e19771016f96f03df783c262b952:docs/handoff/artifacts/xgw-p2-freepool-web-replies-r3.bundle | sha256sum | grep -Fx '925e1c80711f438a3342ae1cba3bebed6a7c7726d323abeaa49c9816c23a9866  -'
git merge-base --is-ancestor c3b551e497cf6ebfaadbff23b708bcfb308ee2b3 43812c80063433bc578274d2d8ac5ba72b51b222
git merge-base --is-ancestor 43812c80063433bc578274d2d8ac5ba72b51b222 "$report"
git show 43812c80063433bc578274d2d8ac5ba72b51b222:docs/reports/2026-12-21T1000Z_p1-panel-snapshot-archive.md | sha256sum | grep -Fx '67c41d00c6c3c4ce026b2f3033fea24df820d514a17dc8e87542df061e0888d2  -'
git merge-base --is-ancestor "$accepted" "$parent"
test "$(git rev-parse "$parent^")" = "$tooltip"
test "$(git rev-parse "$tooltip^^")" = "$replies"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'ef4b88563d4fb6ba98d1ad09f6d2346a461e6d1fce506ca3c69fce7a3cc75ed4  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main \
    refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' f08d8a8b62fa61d0f6df9a794361ebdcfd12d39354fffef4c8fc57c7ee419cf2 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' docs/helpers/release_archive_{delta,web}.py tests/test_release_archive_{delta,web}.py \
    | diff - "$pin/changed-files.txt"
printf '%s  %s\n' 8b8187ccdfb13d92d2ba84a9e8a7886dfa55eb66ade1af00c59bb061349a91bb "$pin/changed-files.txt" | sha256sum --strict -c -
cat >"$pin/modules.sha256" <<'FILES'
9badc0afee73c19f422778bca04420d4129de110a79643aa41f6779254fc527c  src/xgw/gui/operations.py
7f0725b64886c9645e62e6d554421388383003df479cbb6014837e9eb3c8059a  src/xgw/gui/zapret2.py
57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544  src/xgw/ui/app.css
b780e86687563ae92b5183cb6abe77503866a6dc2c08c94298655daaba23ca6a  src/xgw/ui/app.js
c1828d0dfb47b1c5c085585cf518c06cff976b222201e9f6e163357061b7ccd5  src/xgw/ui/index.html
434f929fcc75c0df4fb1f80cd973fd8eb12e1b00e476011fd84df156c4fcaecd  src/xgw/ui/zapret2.css
4dcffe324eb453a4865927b1158fe3711195332c9e9b2a83b84e42049b4c0400  src/xgw/ui/zapret2.html
47d460d53a7b624aae40ddca3a101ff2400d6495454a3ebf03914b2f717473da  src/xgw/ui/zapret2.js
4132631a140733eedf92f3ce91bd06333926f7b102f4a57793cf4ec672f7a005  src/xgw/watch/panel.py
505b405823e8bfd0296c168621c808d8697b163ada3ef7344c21f0215d818419  src/xgw/watch/panel_netcheck.py
0bb8af6092d86d0507b938fc91d89567cef8a78b06def0f457b6847e4e3b0271  src/xgw/watch/zapret2_control.py
78656f88bad4aa067b19a7f484bafb0898461c7e30ecda672500401538fa6ffc  src/xgw/watch/zapret2_management.py
21c6f3f9849363cd0d6bfbb5d0c42f5b942077d509024a50fcac98d13aa7f818  vpn_ui/xgw/catalog.py
09eab1c29cb64512dec4b1da98f006f9d37f6fb055a8f8e41da12fbd416c3cec  vpn_ui/xgw/sidebar.py
FILES
cut -c67- "$pin/modules.sha256" >"$pin/names"
printf '%s\n' src/xgw/ui/app.{css,js} src/xgw/ui/index.html >"$pin/web-names"
paths=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --name-only "$release" "$code" -- "${paths[@]}" | diff - "$pin/names"
git diff --name-only "$accepted" "$code" -- "${paths[@]}" | diff - "$pin/web-names"
git diff --exit-code "$parent" "$code" -- "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
ui_archive() {
    git -c tar.umask=0002 archive --format=tar -o "$pin/input/$1.tar" "$2" -- \
        src/xgw/ui/index.html src/xgw/ui/app.js src/xgw/ui/app.css
}
ui_archive tooltip-baseline "$tooltip"
ui_archive replies-baseline "$replies"
ui_archive device-baseline "$devices"
ui_archive keyboard-baseline "$keyboard"
ui_archive list-baseline "$lists"
ui_archive dialog-baseline "$dialogs"
printf '%s  %s\n' \
    e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9 candidate.tar \
    b89fb012b25f619e2deb305c76c3f58243ef67e7687183d95cbb966c0e4c75c6 tooltip-baseline.tar \
    67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9 replies-baseline.tar \
    4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa device-baseline.tar \
    8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd keyboard-baseline.tar \
    796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26 list-baseline.tar \
    2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c dialog-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
(cd "$pin/candidate" && sha256sum --strict -c - <<'FILES'
4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  docs/helpers/release_archive_delta.py
4760af447c2f2306942bfac4910b7ae2dcf4f4673fb1110dce013295f45544b9  docs/helpers/release_archive_web.py
e91fa1542305160d9f02742a662df5c2133ed30356ef4381b94b567a8a0d7473  tests/test_release_archive_delta.py
8709fbfc92efa655518260c0bbaf430f3c10e05a2dad9545f852244cdc9c7362  tests/test_release_archive_web.py
e884e7ef9c522a2e95e04a3ce0d49dfbe666a4a3c1a8ac4e559730e4736a6e08  android/app/src/main/assets/app.js
6f6bb662b2d14de7d68dcd727c93bbf4fb9a5fa035b3b6386a407580375564cc  tests/test_panel_reads_web.cjs
86cc440545aa284a85df075d82771a9ebddef97aa462622ff1cb3c9f52def893  tests/test_zapret2_web_refresh.cjs
fc4b0d5babfb0a54794eaaf4a1d831124b8f132449e20ed607509ca572b355db  tests/panel_server_tabs_browser.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  docs/helpers/noble_vm_shutdown.py
FILES
)
(cd "$pin/candidate" && sha256sum --strict -c -- "$pin/modules.sha256")
printf 'PIN=PASS\n'
~~~

## B. Воспроизводимость, состав архивов и Node.js

В переменных `XGW_UPGRADE_ARCHIVE` и `XGW_BASELINE_ARCHIVE` укажите абсолютные пути к сохранённым копиям `7925cdf1…` и `ae5c6b30…`. Используйте принятую среду Ubuntu 24.04 x86_64. Сборки из двух отдельных распаковок с разными umask должны совпасть. Затем проверьте точный состав каждого изменения до передачи архива гостям.

~~~bash
(
    set -euo pipefail
    . /etc/os-release
    [[ "$EUID" != 0 && "$(uname -m)" = x86_64 && "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    gcc_version='13.3.0-6ubuntu2~24.04.2'
    [[ "$(cc --version)" = *"Ubuntu $gcc_version)"* ]]
    test "$(dpkg-query -W -f='${Version}' gcc-13)" = "$gcc_version"
    for package in libc6 libc6-dev libc-bin; do
        test "$(dpkg-query -W -f='${Version}' "$package")" = '2.39-0ubuntu8.13'
    done
    printf 'TOOLCHAIN=PASS\n'
    (cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
    previous=${XGW_UPGRADE_ARCHIVE:?Укажите сохранённый архив 7925cdf1}
    public=${XGW_BASELINE_ARCHIVE:?Укажите архив v0.2.0}
    [[ "$previous" = /* && "$public" = /* && -f "$previous" && -f "$public" ]]
    printf '%s  %s\n' 7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6 "$previous" \
        ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$public" >"$pin/previous.sha256"
    sha256sum --strict -c -- "$pin/previous.sha256"
    for pass in a b; do
        mkdir -p -- "$pin/$pass/source" "$pin/$pass/tmp"
        tar -xf "$pin/input/candidate.tar" -C "$pin/$pass/source"
        (
            cd "$pin/$pass/source"
            if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
            TMPDIR="$pin/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
                packaging/build_release.py --output "$pin/$pass/dist"
        ) 2>&1 | tee "$pin/BUILD-$pass.log"
        (
            cd "$pin/$pass/dist"
            archives=(*-zapret2.tar.gz)
            [[ "${#archives[@]}" -eq 1 && -f "${archives[0]}" ]]
            sha256sum --strict -c -- "${archives[0]}.sha256"
            printf '%s\n' "${archives[0]}" >"$pin/ARCHIVE-$pass"
        )
    done
    archive=$(cat "$pin/ARCHIVE-a")
    test "$archive" = "$(cat "$pin/ARCHIVE-b")"
    cmp -- "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    sha256sum -- "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    stat -c '%s %n' "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    test "$archive" = xgw-0.2.0-linux-x86_64-zapret2.tar.gz
    cmp -- "$pin/a/dist/$archive.sha256" "$pin/b/dist/$archive.sha256"
    release_sha=$(sha256sum "$pin/a/dist/$archive" | cut -d' ' -f1)
    cd "$pin/candidate"
    check_release_delta() {
        local label=$1 previous_file=$2 previous_sha=$3 names_file=$4 count=$5
        local -a changed
        mapfile -t changed <"$names_file"
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
            --previous "$previous_file" --previous-sha256 "$previous_sha" \
            --archive "$pin/a/dist/$archive" --sha256 "$release_sha" \
            --source "$pin/candidate" "${changed[@]}" | tee "$pin/DELTA-$label.log"
        grep -Fx "ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=$count" "$pin/DELTA-$label.log"
    }
    check_release_delta PANEL "$previous" 7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6 "$pin/web-names" 3
    check_release_delta V020 "$public" ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$pin/names" 14
    sha256sum --strict -c -- "$pin/previous.sha256"
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/$archive"
    install -m 0400 -- "$pin/a/dist/$archive.sha256" "$pin/input/archive.sha256"
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256 sources.sha256)
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS RELEASE_SHA256=%s\n' "$release_sha"
)
~~~

Ожидается 766 членов в каждом архиве. Сравнение с `7925cdf1…` должно обнаружить изменения только `app.css`, `app.js` и `index.html`. Относительно v0.2.0 изменены 14 файлов. Нужны неизменные пути, порядок и метаданные, точное совпадение изменённых файлов с закреплёнными исходниками, сохранность `nfqws2`, `bundle.json` и остальных файлов. При расхождении не передавайте сборку гостям и не запускайте её во временном префиксе. Передайте значение `RELEASE_SHA256` отдельно. Обе сборки с суммами сохраните раздельно для следующей репетиции в VM.

В Node.js проверяйте веб-ресурсы **из архива**. Набор также содержит проверки Android, для них отдельно скопируйте только закреплённый файл мобильного клиента. Не относите его к составу Linux-архива. Ожидается 66/66, включая четыре `FreePool replies` и `FreePool tips reopen`. При отсутствии Node продолжите независимые проверки.

~~~bash
(
    set -euo pipefail
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256)
    read -r digest archive <"$pin/input/archive.sha256"
    test "$archive" = xgw-0.2.0-linux-x86_64-zapret2.tar.gz
    mkdir -m 700 -- "$pin/packed-web"
    tar -xzf "$pin/input/$archive" -C "$pin/packed-web" --strip-components=1 xgw/src/xgw/ui
    for path in tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs android/app/src/main/assets/app.js; do
        install -D -m 0400 -- "$pin/candidate/$path" "$pin/packed-web/$path"
    done
    cd "$pin/packed-web"
    grep '  src/xgw/ui/' "$pin/modules.sha256" | sha256sum --strict -c -
    mkdir -m 700 -- "$pin/home" "$pin/tmp"
    node_bin=$(command -v node)
    [[ "$node_bin" = /* && -x "$node_bin" ]]
    node_rc=0
    env -i HOME="$pin/home" TMPDIR="$pin/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        "$node_bin" --version
    env -i HOME="$pin/home" TMPDIR="$pin/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        timeout -k 5s 5m "$node_bin" --test --test-reporter=tap \
        tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        2>&1 | tee "$pin/PACKED-NODE.log" || node_rc=$?
    sha256sum "$pin/PACKED-NODE.log"
    printf 'PACKED_NODE RC=%s\n' "$node_rc"
)
~~~

## C. Изоляция трёх гостей

На хосте задайте абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_QT_CACHE_DIR` и `BROWSER_CACHE_DIR`. Блоки подготовки дисков панели и браузеров независимы. При недоступности одного кеша отметьте BLOCKED для соответствующей группы и продолжайте доступные проверки. Подготовьте все доступные диски до подключения входов. Входы `$pin/input` с `readonly=on` смонтируйте `ro,noatime`. Запускайте гостей по очереди с `-nic none` и отдельными журналами последовательного порта с момента загрузки. В каждом госте передайте `XGW_INPUT_DIR` и отдельно `XGW_RELEASE_SHA256` из раздела B. Временный префикс находится только в госте. После каждой VM выполняйте раздел F даже при отказе.

~~~bash
set -euo pipefail
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый Noble}
[[ "$EUID" != 0 && "$image" = /* ]]
accepted_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
printf '%s  %s\n' "$accepted_sha" "$image" | sha256sum --strict -c -
(cd "$pin/input" && sha256sum --strict -c -- archive.sha256 sources.sha256)
~~~

Диск для контрактов и проверки панели.

~~~bash
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$cache_dir" = /* && -d "$cache_dir" ]]
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin/cache.sha256"
sha256sum --strict -c -- "$pin/cache.sha256"
install -m 0400 -- "$cache_dir/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(
    cd "$pin/candidate"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
        --work "$pin/panel" | tee "$pin/TRIAL.json"
)
~~~

Два диска браузеров.

~~~bash
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша браузеров}
[[ "$cache" = /* && -d "$cache" ]]
printf '%s  %s\n' "$accepted_sha" "$image" \
    41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8 "$cache/browser-base.qcow2" \
    f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad "$cache/browser-base.json" >"$pin/images.sha256"
sha256sum --strict -c -- "$pin/images.sha256"
(
    cd "$pin/candidate"
    for engine in firefox chromium; do
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image overlay \
            --accepted-sha256 "$accepted_sha" --cache "$cache" --work "$pin/$engine" \
            | tee "$pin/OVERLAY-$engine.json"
    done
)
/usr/bin/python3 -I -B - "$cache/browser-base.json" <<'PY'
import json
import sys
from pathlib import Path

record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("BROWSER_ROOT=" + record["browser_root"])
PY
~~~

## D. Контракты и панель в госте panel

Для `$pin/panel/trial.qcow2` используйте обычного пользователя и абсолютный `TEST_PY` из принятого кеша Qt. Сохраните коды завершения и JUnit независимо. До и после проверьте инвентарь окружения.

~~~bash
set -euo pipefail
umask 077
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
release_sha=${XGW_RELEASE_SHA256:?Укажите SHA-256 двух совпавших сборок}
[[ "$EUID" != 0 && "$inputs" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
boot_id=$(cat /proc/sys/kernel/random/boot_id)
printf 'GUEST_BOOT_ID=%s\n' "$boot_id"
date -u
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
printf '%s  %s\n' e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9 "$inputs/candidate.tar" | sha256sum --strict -c -
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
work=$(mktemp -d /var/tmp/xgw-web-archive-contracts.XXXXXXXX)
tar -xf "$inputs/candidate.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$inputs/unit-qt-environment.txt"
target_rc=0
regression_rc=0
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTHONPATH=.:src:tests
timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_release_archive_delta.py tests/test_release_archive_web.py \
    2>&1 | tee "$work/TARGET.log" || target_rc=$?
timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/REGRESSION.xml" tests/test_noble_browser_image.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
build_contract_rc=0
timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/BUILD-CONTRACT.xml" tests/test_build_release.py \
    2>&1 | tee "$work/BUILD-CONTRACT.log" || build_contract_rc=$?
panel_rc=0
timeout -k 5s 15m "$TEST_PY" -B -P -m docs.helpers.release_archive_panel \
    --archive "$inputs/$archive" --sha256 "$release_sha" --output "$work/packed-panel" \
    2>&1 | tee "$work/PACKED-PANEL.log" || panel_rc=$?
printf 'PACKED_PANEL RC=%s\n' "$panel_rc"
printf 'TARGET RC=%s\nREGRESSION RC=%s\nBUILD_CONTRACT RC=%s\n' "$target_rc" "$regression_rc" "$build_contract_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$inputs/unit-qt-environment.txt"
printf 'ENVIRONMENT=PASS\n'
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
test "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)"
date -u
sha256sum "$work"/{TARGET,REGRESSION,BUILD-CONTRACT}.xml "$work/packed-panel/PACKED_PANEL.xml"
[[ "$panel_rc" = 0 && "$target_rc" = 0 && "$regression_rc" = 0 && "$build_contract_rc" = 0 ]]
~~~

Ожидаются нулевые RC без пропусков. Для TARGET нужны 29/29, включая 17 проверок сравнения и 12 проверок запуска браузеров. Проверьте обнаружение подмены SHA-256, расхождения с исходниками, лишнего или пропавшего изменения, изменения метаданных или порядка, повторного и недопустимого пути, ссылки. Подтвердите раздельную и совместную передачу двух каталогов FreePool, возможность запуска без этих аргументов и сохранение изоляции импортов. Для REGRESSION нужны 9/9, для BUILD_CONTRACT 33/33.

Для новой поставки обязательны `ARCHIVE=PASS` с верным SHA-256, `MANIFEST=MATCH FILES=636`, `PACKED_PANEL_BYTES=MATCH FILES=2` и `PACKED_PANEL=PASS CASES=18`. В `packed-panel/PACKED_PANEL.log` подтвердите `IMPORTS=INSTALLED_PREFIX`. Полный цикл Qt не повторяйте, его байты относительно `7925cdf1…` остаются прежними. До выключения убедитесь в отсутствии остатков временного префикса.

## E. Firefox и Chromium из временной установки

В двух отдельных гостях задайте `BROWSER_ENGINE` и `BROWSER_ROOT` по записи кеша. Используйте `docs.helpers.release_archive_web` с SHA-256 совпавших сборок. Помощник проверяет архив, разворачивает его во временный префикс и передаёт браузеру только установленную библиотеку и три файла стенда. Для полного комплекта контролей лимит внутреннего процесса 420 с. Проверка исходников из R3 не заменяет проверку установленной версии.

~~~bash
set -euo pipefail
umask 077
engine=${BROWSER_ENGINE:?Укажите firefox или chromium}
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "$EUID" != 0 && "$inputs" = /* && "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
release_sha=${XGW_RELEASE_SHA256:?Укажите SHA-256 двух совпавших сборок}
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
printf '%s  %s\n' e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9 "$inputs/candidate.tar" | sha256sum --strict -c -
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
work=$(mktemp -d /var/tmp/xgw-browser-pool.XXXXXXXX)
for part in candidate tooltip-baseline replies-baseline device-baseline keyboard-baseline list-baseline dialog-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
unset PYTHONOPTIMIZE
mkdir -m 700 -- "$work/output"
browser_rc=0
PYTHONPATH=.:src timeout -k 10s 15m "$BROWSER_ROOT/venv/bin/python" -B -P \
    -m docs.helpers.release_archive_web --archive "$inputs/$archive" --sha256 "$release_sha" \
    --browser "$engine" --noble-browser-root "$BROWSER_ROOT" --output "$work/output" \
    --baseline "$work/keyboard-baseline/src/xgw/ui" \
    --pool-replies-baseline "$work/replies-baseline/src/xgw/ui" \
    --pool-tooltip-baseline "$work/tooltip-baseline/src/xgw/ui" \
    --focus-baseline "$work/list-baseline/src/xgw/ui" \
    --source-focus-baseline "$work/dialog-baseline/src/xgw/ui" \
    --device-focus-baseline "$work/device-baseline/src/xgw/ui" \
    2>&1 | tee "$work/BROWSER-$engine.log" || browser_rc=$?
printf 'BROWSER_%s RC=%s\n' "$engine" "$browser_rc"
cleanup_rc=0
/usr/bin/python3 -I -B - "$BROWSER_ROOT" <<'PY' | tee "$work/CLEANUP-$engine.log" || cleanup_rc=$?
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve(strict=True)
names = {"firefox", "firefox-bin", "chromium", "chrome", "chrome-headless",
         "headless_shell", "playwright", "chrome_crashpad"}


def remaining():
    count = 0
    for task in Path("/proc").glob("[0-9]*"):
        try:
            if task.joinpath("comm").read_text().strip() in names:
                count += 1
            elif task.joinpath("exe").readlink().is_relative_to(root):
                count += 1
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return count


start = time.monotonic()
first = left = remaining()
while left and time.monotonic() - start < 15:
    time.sleep(0.25)
    left = remaining()
elapsed = time.monotonic() - start
print(f"CLEANUP_FIRST={first} CLEANUP_FINAL={left} WAIT_S={elapsed:.2f}")
sys.exit(1 if left else 0)
PY
markers_rc=0
/usr/bin/python3 -I -B - "$work" "$engine" "$release_sha" <<'PY' | tee "$work/MARKERS-$engine.log" || markers_rc=$?
import hashlib
import sys
from pathlib import Path

work = Path(sys.argv[1])
lines = (work / f"BROWSER-{sys.argv[2]}.log").read_text().splitlines()
checks = [
    ("baseline", "keyboard"), ("candidate", None),
    ("action_tooltips", None), ("pool_status", None),
]
for case, old in [
    ("pool_replies", "replies"), ("pool_tooltip_focus", "tooltip"),
    ("pool_focus_refresh", "list"),
    ("subscription_focus_refresh", "list"), ("subscription_dialog_focus", "dialog"),
    ("link_dialog_focus", "dialog"), ("device_focus_refresh", "device"),
]:
    checks.extend([(case, old), (case, None)])
expected = []
for case, old in checks:
    if old:
        ui = work / f"{old}-baseline/src/xgw/ui"
        files = ("index.html", "app.js", "app.css")
        expected.append("BASELINE_ASSETS=PASS FILES=3 " + " ".join(
            f"{name}={hashlib.sha256((ui / name).read_bytes()).hexdigest()}" for name in files
        ))
    role = "BASELINE" if old else "CANDIDATE"
    expected.append(f"CASE=check_{case} ROLE={role} RESULT=PASS")
actual = [line for line in lines if line.startswith(("CASE=", "BASELINE_ASSETS="))]
print(f"CASES={sum(s.startswith('CASE=') for s in actual)} "
      f"BASELINE_ASSETS={sum(s.startswith('BASELINE_ASSETS=PASS') for s in actual)}")
if actual != expected:
    raise SystemExit("CASES_OR_ASSETS=FAIL")
for marker in (
    f"ARCHIVE=PASS SHA256={sys.argv[3]}",
    "MANIFEST=MATCH FILES=636",
    "INSTALLED_ASSETS=PASS FILES=10",
    "IMPORTS=INSTALLED_PREFIX",
    "SERVED_ASSETS=PASS FILES=8",
    "POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES",
    "POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS "
    "MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS",
    "POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN",
    "POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1 NO_WRITES=PASS",
):
    if lines.count(marker) != 1:
        raise SystemExit(f"MARKER=FAIL {marker.split('=')[0]}")
print("MARKERS=PASS CONTROLS=8 CANDIDATE_CASES=10")
PY
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
test -z "$(find "$work/output" -mindepth 1 -print -quit)"
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
sha256sum "$work"/{BROWSER,CLEANUP,MARKERS}-"$engine".log
printf 'BROWSER_RC=%s MARKERS_RC=%s CLEANUP_RC=%s\n' "$browser_rc" "$markers_rc" "$cleanup_rc"
[[ "$browser_rc" = 0 && "$markers_rc" = 0 && "$cleanup_rc" = 0 ]]
~~~

В каждом браузере нужны `CASES=18 BASELINE_ASSETS=8`, `MARKERS=PASS CONTROLS=8 CANDIDATE_CASES=10` и нулевые RC. Каждый контроль сверяет байты трёх ответов из браузера. Различайте две версии для FreePool.

| Ответ браузера | Без фильтра `7c003751` | До исправления подсказки `634390bc` |
| --- | --- | --- |
| `index.html` | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` | `c1828d0dfb47b1c5c085585cf518c06cff976b222201e9f6e163357061b7ccd5` |
| `app.js` | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` | `a35b3bc1208d71e0a69ce0af2c487f80209f120938e7e7820a2686d69f73bdfd` |
| `app.css` | `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8` | `57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544` |

Для `check_pool_tooltip_focus` при ширине 390 px фокус на «Отвечают», указатель над «Все». Escape закрывает подсказки и сохраняет фокус. После Tab кнопка «Все» должна оставаться под указателем и получить фокус. На `634390bc` подсказка скрыта (`POOL_TOOLTIP_BASELINE=REPRODUCED`). На установленном кандидате подсказка видна. После второго Escape, Shift+Tab и Tab подсказка открывается повторно. Выбранным остаётся фильтр «Отвечают». Нужен `POOL_TOOLTIP_FOCUS=PASS`. Смена положения мыши или отсутствие контроля не закрывают проверку. В каждом из сценариев `check_pool_replies` и `check_pool_tooltip_focus` на кандидате ровно один GET списка и нет записей.

В обоих браузерах на ресурсах `7c003751` ожидается `POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`. На кандидате нужен RC=0, `POOL_REPLIES=PASS` и следующие результаты.

- При открытии видны три замера из шести. Порядок по всем источникам — 12, 23 и 40 мс. Xray заменяет старое значение 99 мс свежим 23 мс. Скорость 17 Мбит/с есть только у измеренного участника.
- Ответ сервера без допуска не открывает «Выбрать». Явный отказ Xray перекрывает прошлую успешную пробу. Для скрытого ручного выбора остаётся «Автовыбор».
- Обе подсказки при ширине 390 px доступны с клавиатуры и закрываются по Escape. Пробел открывает «Все» с двумя источниками и шестью строками. Сервер в очереди можно увидеть, раскрыв список. Мышь возвращает «Отвечают».
- После сдвига времени на секунду остаётся один ответ. Фокус с исчезнувшего действия возвращается к вкладке. Затем показано отсутствие свежих проверок. Во всём новом сценарии ровно один GET `/api/pool`, без записи, браузерных ошибок и внешнего трафика.
- Сохранены сверка восьми ресурсов по HTTP, прежние сценарии вкладок, ошибок чтения, подсказок, устройств, подписок, диалогов и фокуса. В существующей проверке обновления списка время зафиксировано так, чтобы проверяемая строка имела свежую пробу. Контроли на старых версиях должны воспроизвести прежние дефекты. Не считать ожидаемый контроль отказом кандидата.

Сохраните первый и итоговый счёт процессов. Допустимо штатное завершение в течение 15 с после возврата сценария. Если к концу интервала остались процессы браузера или Playwright, это `CLEANUP=FAIL`. Не завершайте их принудительно для получения PASS. В обоих гостях отдельно проверьте остатки процессов и каталогов перед выключением. При отказе проверки ресурсов отметьте конкретное имя файла и фазу, при отказе сценария запишите `CASE` и `ROLE`. Успех кандидата при неудачном контроле не закрывает приёмку.

## F. Выключение VM и единый отчёт

В каждом госте сохраните локальные свидетельства, проверьте отсутствие установки XGW и очистку рабочего каталога этого задания. Даже при отказе выключите гостя одним `sudo -n systemctl poweroff` внутри VM. Дождитесь завершения QEMU до 480 секунд. На хосте по очереди укажите `GUEST_NAME` (panel, firefox или chromium), `QEMU_RC` и `XGW_SERIAL_LOG` для остановленного гостя.

~~~bash
set -euo pipefail
engine=${GUEST_NAME:?}
[[ "$engine" = panel || "$engine" = firefox || "$engine" = chromium ]]
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum "$XGW_SERIAL_LOG" >"$pin/serial-$engine.sha256"
shutdown_rc=0
image_rc=0
qemu-img check -f qcow2 "$pin/$engine/trial.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK-$engine.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN-$engine.json" || shutdown_rc=$?
printf 'SHUTDOWN_%s RC=%s\n' "$engine" "$shutdown_rc"
sha256sum --strict -c -- "$pin/serial-$engine.sha256"
if [[ "$engine" = panel ]]; then
    sha256sum --strict -c -- "$pin/cache.sha256"
else
    sha256sum --strict -c -- "$pin/images.sha256"
fi
sha256sum --strict -c -- "$pin/previous.sha256"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" | sha256sum --strict -c -
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

Опубликуйте в `docs/thinkcentre-updates` один обезличенный `docs/reports/<UTC>_p1-freepool-web-archive.md` при любом исходе. Укажите ID, полные SHA ТЗ, отчёта, кандидата, родителя и архивов сравнения. Запишите SHA-256 бандла, tar, обеих новых сборок, их точный размер, SHA-256 образов, кешей, JUnit и журналов. Нужны PIN, TARGET_HEADS, TOOLCHAIN, BUILD_NATIVE, REPRODUCIBLE, обе ARCHIVE_DELTA с числом членов и списками изменений, PACKED_NODE, TARGET, REGRESSION, BUILD_CONTRACT, PACKED_PANEL, FIREFOX, CHROMIUM, BASELINE_ASSETS, MARKERS, OFFLINE_GUEST, ENVIRONMENT, CLEANUP, SHUTDOWN и FINAL_DIGESTS. Укажите версии, числа проверок по ролям, длительности, RC, первый отказ и доступные независимые результаты. По каждому браузеру подтвердите источник импортов, состав и порядок списка, число GET, отсутствие POST и оба контроля FreePool.

Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, XML, пути, идентификаторы загрузки, cookie и параметры входа оставьте локально. После выключения и сверки входов уберите только временные материалы этого задания. Сохраните обе совпавшие сборки и суммы отдельно от прежних архивов. Системную репетицию обновления и отката в VM назначит разработчик после приёмки. Рабочий шлюз остаётся без изменений.
