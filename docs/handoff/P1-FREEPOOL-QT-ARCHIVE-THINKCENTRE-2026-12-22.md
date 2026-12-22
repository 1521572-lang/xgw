# ThinkCentre · P1 · Linux-архив с фильтром «Отвечают» в Qt и проверка отката

Flash, по [отчёту `d19d9170`](https://github.com/1521572-lang/xgw/blob/d19d9170e8613d21cc89b1c2cae8eb0cace1c930/docs/reports/p2-freepool-qt-replies-2026-12-22-1d414302.md) принята проверка обеих моделей Qt из исходников, TARGET 53/53 и REGRESSION 37/37. В этом задании выполните две независимые сборки, сравните три поставки и проверьте фильтр из новой поставки в VM. [Стенд](https://github.com/1521572-lang/xgw/blob/f6e5b0455847aafe9669dac2778f59561fb8ae54/tests/stand/test_machine.py) проверяет установленный код, 11 отказов неполного архива и оба варианта отката. Используйте [пробу моделей](https://github.com/1521572-lang/xgw/blob/f6e5b0455847aafe9669dac2778f59561fb8ae54/docs/helpers/release_pool_replies_probe.py) и [аудит](https://github.com/1521572-lang/xgw/blob/f6e5b0455847aafe9669dac2778f59561fb8ae54/docs/helpers/release_web_rollback.py) из указанного SHA. Живые серверы и воспроизведение YouTube в задание не входят.

Установка, перезагрузка контейнера, восстановление и удаление относятся только к вложенному стенду одноразовой Ubuntu 24.04 VM. На хосте не использовать sudo, не менять приоритет, не обращаться к рабочей установке, службам, панели, БД, журналам и резервной копии. Никаких запросов к реальным подпискам или сайтам для проверки трафика. `APPLY=SKIPPED`. Опубликуйте один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-qt-archive-2026-12-22-f6e5b045` |
| Предыдущий отчёт и ТЗ Qt | `d19d9170e8613d21cc89b1c2cae8eb0cace1c930` и `ff7efe3692c5a20f732471a78fc780e3b8bd7afc` |
| Код со стендом | `f6e5b0455847aafe9669dac2778f59561fb8ae54` |
| Родитель с принятым кодом Qt | `1d414302dc31b44a379a5fec536748c02f7b9a9a` |
| Ref бандла | `refs/heads/codex/freepool-qt-archive-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p1-freepool-qt-archive.bundle` |
| SHA-256 бандла | `c47b06154f7d25a327098d711478f1ff1b697ce41c49e07533646becff1a5369` |
| SHA-256 candidate.tar | `ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353` |
| SHA-256 sources.sha256 | `c4fabd1f8329f2dd65aacdbb473a2a90ff0ad3ca949b429be61359ae66092d98` |
| [Архив с Selective](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) для сравнения | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, 2 214 124 байта, Qt `cf5605a30c756242` |
| [Базовый архив v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0), SHA-256 и размер | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| База по последнему отчёту установки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Xray 26.11.9, SHA-256 исполняемого файла | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9, SHA-256 исполняемого файла | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| Qt после обновления | `91ea801b12aa92b0` по манифесту файлов исходного дерева `1d414302` |

Задание ручное до регистрации рецептуры и подписанной карточки на ThinkCentre. Установка в рабочую систему, перечитывание systemd хоста, слияние, тег и выпуск не назначены. Решение `SYSTEMD_RELOAD_PENDING` остаётся за владельцем.

## A. Закрепление

В полном тестовом клоне задайте `TASK_SHA` по NEXT_STEP и абсолютные пути `XGW_SELECTIVE_ARCHIVE` (архив `efb08763…`) и `XGW_BASELINE_ARCHIVE` (архив v0.2.0). Не перезаписывайте старые файлы. У всех трёх поставок одно имя. Оба старых архива берите из сохранённых материалов Flash. В разделах A–C используйте один Bash на хосте. Сохраните первый результат каждого этапа. Несовпадение контрольных сумм, состава файлов или нарушение изоляции останавливает зависимые шаги.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=f6e5b0455847aafe9669dac2778f59561fb8ae54
parent=1d414302dc31b44a379a5fec536748c02f7b9a9a
report=d19d9170e8613d21cc89b1c2cae8eb0cace1c930
release=30bff0adb238e87b833bdc267fc7cb5741235d5e
accepted=2c511d828a6972327407b59480b124e3420a3794
ref=refs/heads/codex/freepool-qt-archive-20261222
card=docs/handoff/P1-FREEPOOL-QT-ARCHIVE-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p1-freepool-qt-archive.bundle
pin=$(mktemp -d /var/tmp/xgw-qt-archive.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = fb0e58c71b4d0d06db6eb6e6b6da4b8f751209f7
test "$(git rev-parse "$report^^")" = ff7efe3692c5a20f732471a78fc780e3b8bd7afc
test "$(git rev-parse "$parent^")" = 9bbed8171543eea93450debc19a7aa0571e200e2
git merge-base --is-ancestor "$accepted" "$parent"
git merge-base --is-ancestor "$release" "$accepted"
pair=docs/reports/p2-freepool-qt-replies-2026-12-22-1d414302
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '6c8d06fe77f204400f67088b38f4cfea3572c4495577e1b0f0be1a3f55a96fb4  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '3ad25447f084f9055fd0fd7e1d2459a735e11bcb6b4798f27e0141091a3d4138  -'
git show ff7efe3692c5a20f732471a78fc780e3b8bd7afc:docs/handoff/P2-FREEPOOL-QT-REPLIES-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '3fa37f38f7fa5b625b493ba97104e95611826cfe27956ebfe0b0b3ea1edbf3c3  -'
git show ff7efe3692c5a20f732471a78fc780e3b8bd7afc:docs/handoff/artifacts/xgw-p2-freepool-qt-replies.bundle | sha256sum | grep -Fx '2915b1705068013f6700cc36b880bcb23ce769714f412058df5f448b91aa6e1a  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' c47b06154f7d25a327098d711478f1ff1b697ce41c49e07533646becff1a5369 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/release_pool_replies_probe.py
docs/helpers/release_web_rollback.py
tests/stand/test_machine.py
tests/test_release_pool_replies_probe.py
tests/test_release_web_rollback.py
CHANGED
while read -r sha name; do
    git show "$parent:$name" | sha256sum | grep -Fx "$sha  -"
done <<'BASE'
30b9a84c1c6a1d6f66c3d1f71805c0959bb56a98d08870a55d5c60af720db162  docs/helpers/release_web_rollback.py
af025ee7df88cef74735f350f41ca13a732aa70672f0917994294ed8995b23a2  tests/stand/test_machine.py
d8ffc1abd94e894dea40d509c6eef7291aef52a792841c80a4e5accbb1cc878b  tests/test_release_web_rollback.py
BASE
cat >"$pin/stand.sha256" <<'STAND'
cc87af218ec213725f182bac944284cbe98b09b55bcc1116c5973f9c3e791679  docs/helpers/release_pool_replies_probe.py
bdbf02ee05e958bde55bb341b8c097bb901e21a9019d3b16e1549f2c9461918a  docs/helpers/release_web_rollback.py
005f661d7ea051a4fe20b0f4fa988ba2c04439076337bd33e3738be213ae940e  tests/stand/test_machine.py
c531bbc25af9a4b857907bdf111a00c60a4c350f7a229559e2aaa084dda21645  tests/test_release_pool_replies_probe.py
8c6de00363b7aa8207bc4217ce8ed60fd8510ebd5bcd9ee9e208ddd2cb1766e1  tests/test_release_web_rollback.py
STAND
cat >"$pin/modules.sha256" <<'FILES'
39036839a4a79d391b9bb99749ea28e7d3534877875c38671f7b199319d1af57  src/xgw/generator/builder.py
57437058bfec322ec6c9718d121110bdef2a033c827f5ec40df2fb722c0b77cb  src/xgw/gui/listing.py
9badc0afee73c19f422778bca04420d4129de110a79643aa41f6779254fc527c  src/xgw/gui/operations.py
35187522ef1eeb8b18438a57517902124f2e011d6b03ef6b49cc4406ebf85126  src/xgw/gui/pages.py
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
c9661d270ec9d4831b7131424715a9a3d8b043fabf4420a18f75ea749cfd31f5  src/xgw/zapret2.py
12335bd5ac3cdb1b18ae8e59944cad4762a0f6e96e537a341669b93cc6cb0ef3  vpn_ui/xgw/catalog.py
09eab1c29cb64512dec4b1da98f006f9d37f6fb055a8f8e41da12fbd416c3cec  vpn_ui/xgw/sidebar.py
FILES
cut -c67- "$pin/modules.sha256" >"$pin/names"
printf '%s\n' src/xgw/gui/listing.py src/xgw/gui/pages.py vpn_ui/xgw/catalog.py >"$pin/qt-names"
paths=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --name-only "$release" "$code" -- "${paths[@]}" | diff - "$pin/names"
git diff --name-only "$accepted" "$code" -- "${paths[@]}" | diff - "$pin/qt-names"
git diff --exit-code "$parent" "$code" -- "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353 "$pin/input/candidate.tar" | sha256sum --strict -c -
mkdir -- "$pin/candidate"
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
(cd "$pin/candidate" && sha256sum --strict -c -- "$pin/stand.sha256" "$pin/modules.sha256")
printf 'PIN=PASS\n'
~~~

## B. Две сборки и проверка состава

Соберите два архива без sudo на Ubuntu 24.04 x86_64 в принятом окружении. Для сравнения используйте независимое дерево из раздела A. Каждую сборку распаковывайте из одного и того же проверенного candidate.tar в новый каталог.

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
    previous=${XGW_SELECTIVE_ARCHIVE:?Укажите архив Selective}
    public=${XGW_BASELINE_ARCHIVE:?Укажите архив v0.2.0}
    [[ "$previous" = /* && "$public" = /* && -f "$previous" && -f "$public" ]]
    printf '%s  %s\n' efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03 "$previous" \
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
    check_release_delta SELECTIVE "$previous" efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03 "$pin/qt-names" 3
    check_release_delta V020 "$public" ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$pin/names" 18
    sha256sum --strict -c -- "$pin/previous.sha256"
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/upgrade.tar.gz"
    printf '%s  %s\n' "$release_sha" "$pin/input/upgrade.tar.gz" | sha256sum --strict -c -
    printf '%s\n' "$release_sha" >"$pin/RELEASE_SHA256"
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS RELEASE_SHA256=%s\n' "$release_sha"
)
release_sha=$(cat "$pin/RELEASE_SHA256")
[[ "$release_sha" =~ ^[0-9a-f]{64}$ ]]
~~~

Ожидается по 766 элементов в архиве. Сравнение с `efb08763…` должно дать ровно три изменения, `src/xgw/gui/listing.py`, `src/xgw/gui/pages.py` и `vpn_ui/xgw/catalog.py`. Сравнение с v0.2.0 должно дать ровно 18 файлов по списку из раздела A. Порядок, метаданные, `nfqws2`, `bundle.json` и остальные файлы должны совпасть. Сохраните обе сборки, их размеры и суммы раздельно. Передайте полученный `RELEASE_SHA256` в VM отдельно от диска входов.

## C. Подготовка одноразовой VM

Для стенда нужны `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE_DIR`, `XGW_XRAY_BIN` и `XGW_SINGBOX_BIN` из предыдущей приёмки. Рядом с Xray нужны оба файла геоданных. Сохранённый архив Selective используется только для сравнения. База установки, отката и проверки локального восстановления — v0.2.0.

~~~bash
set -euo pipefail
cat >"$pin/input/sources.sha256" <<'SUMS'
ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f  sing-box
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
SUMS
printf '%s  %s\n' c4fabd1f8329f2dd65aacdbb473a2a90ff0ad3ca949b429be61359ae66092d98 "$pin/input/sources.sha256" | sha256sum --strict -c -
printf '%s  %s\n' "$release_sha" "$pin/input/upgrade.tar.gz" | sha256sum --strict -c -
[[ "$EUID" != 0 && "${XGW_NOBLE_IMAGE:?}" = /* && "${XGW_XRAY_BIN:?}" = /* ]]
install -m 0400 -- "${XGW_BASELINE_ARCHIVE:?}" "$pin/input/baseline.tar.gz"
install -m 0400 -- "${XGW_XRAY_BIN:?}" "$pin/input/xray"
for geo in geoip.dat geosite.dat; do
    install -m 0400 -- "${XGW_XRAY_BIN%/*}/$geo" "$pin/input/$geo"
done
install -m 0400 -- "${XGW_SINGBOX_BIN:?}" "$pin/input/sing-box"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2210773
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
cache_dir=${XGW_QT_CACHE_DIR:?Укажите ранее принятый кеш Qt}
[[ "$cache_dir" = /* && -d "$cache_dir" ]]
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin/cache.sha256"
sha256sum --strict -c -- "$pin/cache.sha256"
(
    cd "$pin/candidate"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
        --work "$pin/system" | tee "$pin/TRIAL.json"
)
test -s "$pin/system/trial.qcow2"
test -s "$pin/shutdown.py"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
sha256sum --strict -c -- "$pin/cache.sha256"
printf 'INPUTS=PASS IMAGE=PASS\n'
~~~

## D. Обновление и восстановление во вложенном стенде

Собирайте диск входов только после `INPUTS=PASS IMAGE=PASS`. Перед запуском проверьте наличие `shutdown.py` и журнала загрузки. Список `cache.sha256` содержит абсолютные пути. Коды подготовки пакетов и основного запуска VM сохраните раздельно.

При FRESH в базе нет записей `netcheck` и `zapret2_probe_budget`. При PREVIOUS один раз в существующую БД вложенного стенда вносятся две синтетические записи. Существующие ключи перезаписывать запрещено. Во всех дальнейших фазах требуется точное совпадение исходных строк и представления панели. Стенд сопоставляет уже полученный через HTTP ответ `GET /api/state` с метаданными через подключение SQLite только для чтения. Проверяются последняя длительность диагностики 0,125 с, расход 123 456 байт, остаток, лимит, время сброса, доступность событий и пустое закрепление. При переходе через полночь UTC ожидается `NEXT_DAY` с нулевым расходом в интерфейсе и сохранённой записью предыдущего дня в БД. Не менять часы. Отдельно проверяются пути и байты установленных `panel.py` и `panel_netcheck.py`.

При `XGW_TEST_RELEASE_FREEPOOL_WEB=1` стенд дополнительно запрашивает `/app.css` на каждом этапе, отдельно отклоняет неполную установку без `app.css` и без `app.js`. Отказ без `index.html` сохраняется. Сверяйте HTTP-ответы с установленными файлами и соответствующим архивом. Переход на новые ресурсы допустим только при FRESH и UPGRADE. В остальных состояниях нужны исходные ресурсы v0.2.0. Для проверки внешние подключения не нужны.

Для `XGW_TEST_RELEASE_SELECTIVE_ROUTES=1` стенд проверяет установленные модули из `/opt/xgw/lib` **только внутри контейнера**. В отдельном процессе Python на каждом этапе создаётся синтетическая конфигурация в памяти. Режим работающего сервиса остаётся выключенным. Проба сверяет порядок маршрутов с диапазоном 440–445, отдельным правилом для `http-in` и общим выходом VPN, сохранение выбора FreePool или блокировки, снятие клиентского правила и удаление служебного входа. На FRESH и UPGRADE ожидается `R2`. На PREVIOUS, при 11 отказах, RESTORE и LOCAL_RESTORE ожидается `V020`. Смешанная версия или неверный путь импорта означают FAIL.

При `XGW_TEST_RELEASE_POOL_REPLIES=1` отдельный процесс проверяет импорты установленной модели и каталога, шесть строк со свежими и старыми пробами, явный отказ ядра, ручной выбор и недопущенную строку. На FRESH и UPGRADE ожидается `FRESH_ONLY`. В первой сводке задержки 31, 42 и 120 мс, через секунду все три замера выходят за пределы 90 с и 3 ч. На остальных 14 этапах ожидается поведение `V020`. На всех 16 этапах проверяются хеши listing.py, pages.py и catalog.py. Здесь не требуется Qt внутри контейнера. В самой VM прогон ARCHIVE_QT в отдельном каталоге проверяет PyQt6 непосредственно из распакованной поставки с импортом трёх модулей по точным путям. Код тестов и conftest.py взяты от принятого родителя.

Используйте `$pin/system/trial.qcow2` по [схеме предыдущей репетиции](https://github.com/1521572-lang/xgw/blob/bbf9a2a1bc8853f49a8b31d9950990e2e23d7442/docs/reports/p1-freepool-web-rollback-2026-12-21-fd0bcdb4.md). Пакеты при необходимости подготовьте в этом дочернем образе до подключения диска входов. После подготовки штатно выключите гостя, дождитесь QEMU RC=0, проверьте `qemu-img check`. Основной сеанс VM запускайте с `-nic none`. Монтируйте отдельный диск входов с `readonly=on` и `ro,noatime`. Укажите `XGW_INPUT_DIR` на этом диске и абсолютный `TEST_PY` из принятого окружения. Вложенный стенд systemd-nspawn использует локальную имитацию сети. Команды sudo этого раздела относятся исключительно к гостю. Запускайте блоки целиком, не переносите проверку журнала в самодельный скрипт.

Передайте `RELEASE_SHA256` из раздела B гостю отдельно. Не вычисляйте ожидаемое значение по файлу на диске гостя.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-qt-archive.XXXXXXXX)
printf 'WORK=%s\n' "$work"
[[ "${RELEASE_SHA256:?Передайте результат раздела B}" =~ ^[0-9a-f]{64}$ ]]
printf '%s  %s\n' c4fabd1f8329f2dd65aacdbb473a2a90ff0ad3ca949b429be61359ae66092d98 "$XGW_INPUT_DIR/sources.sha256" | sha256sum --strict -c -
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
install -m 0700 -- "$XGW_INPUT_DIR/xray" "$work/xray/xray"
for geo in geoip.dat geosite.dat; do
    install -m 0600 -- "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    cmp -- "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
done
install -m 0700 -- "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
cd "$work/candidate"
sha256sum --strict -c - <<'FILES'
cc87af218ec213725f182bac944284cbe98b09b55bcc1116c5973f9c3e791679  docs/helpers/release_pool_replies_probe.py
bdbf02ee05e958bde55bb341b8c097bb901e21a9019d3b16e1549f2c9461918a  docs/helpers/release_web_rollback.py
005f661d7ea051a4fe20b0f4fa988ba2c04439076337bd33e3738be213ae940e  tests/stand/test_machine.py
c531bbc25af9a4b857907bdf111a00c60a4c350f7a229559e2aaa084dda21645  tests/test_release_pool_replies_probe.py
8c6de00363b7aa8207bc4217ce8ed60fd8510ebd5bcd9ee9e208ddd2cb1766e1  tests/test_release_web_rollback.py
9e28427c7f8bc8a9d783e1f8908eda4f8232e297f230021c78481bbfa8a57513  docs/helpers/release_selective_probe.py
a84beabc838952a7e40f9cbc86376d7f1c87946523617ea3f46a24c2ef8b7270  tests/test_release_selective_probe.py
f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  tests/test_gui_pool_replies.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  tests/conftest.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  docs/helpers/noble_vm_shutdown.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/PACKAGES.log"
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
test_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 180s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py tests/test_release_web_rollback.py \
    tests/test_release_selective_probe.py \
    tests/test_release_pool_replies_probe.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
qt_rc=0
mkdir -m 700 -- "$work/payload" "$work/replay" "$work/replay/tests" "$work/home" "$work/runtime"
tar -xzf "$XGW_INPUT_DIR/upgrade.tar.gz" -C "$work/payload"
for item in conftest.py test_gui_pool_replies.py; do
    install -m 0400 -- "tests/$item" "$work/replay/tests/$item"
    cmp -- "tests/$item" "$work/replay/tests/$item"
done
(
    cd "$work/replay" || exit 1
    env -i HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH="$work/payload/xgw:$work/payload/xgw/src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 XGW_ROOT="$work/qt-root" \
        timeout -k 10s 5m "$TEST_PY" -B -P - "$work/payload/xgw" "$work/ARCHIVE_QT.xml" <<'PY'
import sys
from pathlib import Path
import pytest
from xgw.gui import listing, pages
from vpn_ui.xgw import catalog

root = Path(sys.argv[1]).resolve()
for mod, rel in ((listing, "src/xgw/gui/listing.py"), (pages, "src/xgw/gui/pages.py"),
                 (catalog, "vpn_ui/xgw/catalog.py")):
    assert Path(mod.__file__).resolve() == root / rel
assert catalog.listing is pages.listing is listing
print("ARCHIVE_IMPORTS=PASS", flush=True)
raise SystemExit(pytest.main([
    "-o", "addopts=", "-p", "no:cacheprovider", "-v", "--tb=short",
    "--junitxml=" + sys.argv[2], "tests/test_gui_pool_replies.py",
]))
PY
) 2>&1 | tee "$work/ARCHIVE_QT.log" || qt_rc=$?
printf 'ARCHIVE_QT RC=%s\n' "$qt_rc"
machine_root="/var/lib/xgw-qt-archive.${work##*.}"
observer="$work/candidate/docs/helpers/noble_stand_cleanup.py"
sudo -n /usr/bin/machinectl --version >/dev/null
/usr/bin/python3 -I -B "$observer" --root "$machine_root" | tee "$work/CLEANUP-BEFORE.json"
[[ ! -e "$machine_root" ]]
system_rc=0
sudo -n /usr/bin/timeout -k 30s 45m /usr/bin/env \
    "PYTHONPATH=$work/candidate/src:$work/candidate" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "XGW_XRAY_BIN=$work/xray/xray" "XGW_SINGBOX_BIN=$work/sing-box/sing-box" \
    "XGW_MACHINE_DIR=$machine_root" "XGW_TEST_PREVIOUS_SOURCE=$work/baseline/xgw" \
    "XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/upgrade.tar.gz" XGW_TEST_RELEASE_PANEL_GATE=1 \
    XGW_TEST_ALLOW_NEWER_CORES=1 XGW_TEST_RELEASE_GUI_CATALOG=1 XGW_TEST_RELEASE_YOUTUBE_SELECTIVE=1 \
    XGW_TEST_RELEASE_PANEL_SNAPSHOT=1 XGW_TEST_RELEASE_PANEL_HTTP=1 XGW_TEST_RELEASE_UNIT_TRANSITION=1 \
    XGW_TEST_RELEASE_FREEPOOL_WEB=1 XGW_TEST_RELEASE_SELECTIVE_ROUTES=1 \
    XGW_TEST_RELEASE_POOL_REPLIES=1 \
    XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK=1 XGW_TEST_RELEASE_GUI_SIDEBAR=1 \
    XGW_TEST_RELEASE_GUI_ASSETS=1 XGW_TEST_RELEASE_GUI_WINDOW=1 XGW_TEST_RELEASE_GUI_LOCATIONS=1 \
    "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra -s --tb=short \
    --basetemp="$work/pytest" --junitxml="$work/SYSTEM-raw.xml" \
    tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore \
    2>&1 | tee "$work/SYSTEM.log" || system_rc=$?
printf 'SYSTEM RC=%s\n' "$system_rc"
cleanup_rc=0
timeout -k 5s 180s /usr/bin/python3 -I -B "$observer" --root "$machine_root" --wait-seconds 150 \
    | tee "$work/CLEANUP-AFTER.json" || cleanup_rc=$?
printf 'CLEANUP RC=%s\n' "$cleanup_rc"
if [[ "$cleanup_rc" = 0 && -d "$machine_root" && ! -L "$machine_root" ]]; then
    sudo -n /usr/bin/rmdir -- "$machine_root" || cleanup_rc=$?
fi
[[ ! -e "$machine_root" && ! -L "$machine_root" ]] || cleanup_rc=1
printf 'CLEANUP_FINAL RC=%s\n' "$cleanup_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
~~~

Ожидаются `TARGET` 81/81 (6 очистка, 4 выключение, 23 снимок панели, 20 аудит отката, 10 маршрутизация, 18 проба Qt и проверка свидетельств), `ARCHIVE_IMPORTS=PASS`, `ARCHIVE_QT` 53/53 и `SYSTEM` 1/1 без пропусков. Фиксируйте первый результат, затем завершайте независимые группы и очистку. Стенд проверяет пять основных состояний и одиннадцать отказов неполного архива. При каждом отказе нужны код возврата 1 с указанием отсутствующего файла, сохранение PID и состояний служб, конфигурации, юнитов и доступа через тестовый VPN. Проверьте восстановление локальных юнитов и их метаданных после перезагрузки контейнера. После успешного наблюдения за очисткой разрешено удалить только оставшийся пустой каталог стенда командой `rmdir` по точному пути. При остатках ресурсов сохраните отказ.

Проверьте три JUnit, оба архива и порядок маркеров с помощью `--selective-routes --pool-replies`. Для каждого из 16 этапов нужны 636 файлов, проверка SQLite, совпадение комплекта Zapret2, шесть HTTP-ответов с веб-ресурсами, состояние панели, 17 хешей модулей и ресурсов и метки поведения установленного кода. Поле `youtube_scope=true` допустимо только при FRESH и UPGRADE. При ошибке чтения журнала сохраните первый результат и повторите только аудит исходных свидетельств.

~~~bash
set -euo pipefail
cd "$work/candidate"
[[ "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id" ]]
if [[ -f "$work/SYSTEM-raw.xml" && ! -L "$work/SYSTEM-raw.xml" ]]; then
    if [[ -r "$work/SYSTEM-raw.xml" ]]; then
        cat -- "$work/SYSTEM-raw.xml" >"$work/SYSTEM.xml"
    else
        sudo -n /usr/bin/cat -- "$work/SYSTEM-raw.xml" >"$work/SYSTEM.xml"
    fi
fi
audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_web_rollback \
    --selective-routes --pool-replies \
    --log "$work/SYSTEM.log" --inputs "$XGW_INPUT_DIR" \
    --baseline-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --upgrade-sha256 "$RELEASE_SHA256" \
    --baseline-stamp 567839ff1b755248 --upgrade-stamp 91ea801b12aa92b0 \
    2>&1 | tee "$work/AUDIT.log" || audit_rc=$?
printf 'AUDIT RC=%s\n' "$audit_rc"
for output in TARGET.xml ARCHIVE_QT.xml ARCHIVE_QT.log SYSTEM.xml SYSTEM.log TARGET.log AUDIT.log CLEANUP-AFTER.json; do
    if [[ -s "$work/$output" ]]; then sha256sum -- "$work/$output"; fi
done
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
[[ "$test_rc" = 0 && "$qt_rc" = 0 && "$system_rc" = 0 && "$cleanup_rc" = 0 && "$audit_rc" = 0 ]]
~~~

## E. Завершение VM

Выполните очистку и выключение при любом исходе. Проверьте отсутствие остатков стенда по `CLEANUP-AFTER.json`, сохраните JUnit, логи и итог аудита локально. Только в одноразовой VM запросите выключение один раз командой `sudo -n systemctl poweroff`. На хосте дождитесь выхода QEMU до 480 секунд, сохраните фактический код и последовательный журнал. После остановки QEMU выполните на хосте следующие команды.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/system/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' "$release_sha" "$pin/input/upgrade.tar.gz" | sha256sum --strict -c -
sha256sum --strict -c -- "$pin/previous.sha256"
sha256sum --strict -c "$pin/serial.sha256"
sha256sum --strict -c -- "$pin/cache.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$shutdown_rc" = 0 && "$image_rc" = 0 && "$QEMU_RC" = 0 ]]
~~~

## F. Один отчёт

Опубликуйте одну пару `docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045.json` и `docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045.md` в одном коммите ветки `docs/thinkcentre-updates`. Используйте [формат отчёта Flash](https://github.com/1521572-lang/xgw/blob/d19d9170e8613d21cc89b1c2cae8eb0cace1c930/docs/reports/p2-freepool-qt-replies-2026-12-22-1d414302.json) с `schema=1`. Укажите `job_id=p1-freepool-qt-archive-2026-12-22-f6e5b045`, `candidate`, `parent`, `task_sha` (полный SHA коммита этой карточки и бандла), `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=d19d9170e8613d21cc89b1c2cae8eb0cace1c930`, `prior_task_sha=ff7efe3692c5a20f732471a78fc780e3b8bd7afc`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `release_sha256`, `release_bytes`, `gui_stamp`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими кодами и длительностями. Если сборка не получена, укажите null. Не подставляйте прошлую сумму.

В Markdown нужны SHA отчёта Qt, ТЗ, бандла, исходников, обоих контрольных архивов, обеих сборок с размерами, бинарников ядер, геоданных, образов, трёх JUnit и журналов. Запишите PIN, TOOLCHAIN, BUILD_NATIVE, REPRODUCIBLE, DELTA_SELECTIVE, DELTA_V020, INPUTS, IMAGE, PACKAGES, OFFLINE_GUEST, TARGET, ARCHIVE_IMPORTS, ARCHIVE_QT, SYSTEM, AUDIT, FILES, ROUTE_POLICY, POOL_REPLIES, PANEL_STATE, REJECTED, GUI, WEB, YOUTUBE_SCOPE, LAN, DB, ROLLBACK, CLEANUP и SHUTDOWN. Для JUnit дайте total, passed, failed, errors и skipped отдельно. Сверьте `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272 PANEL_STATE=16`, распределение EMPTY/PRESERVED/NEXT_DAY и `ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53`. Укажите R2 и FRESH_ONLY 2/2 и V020 14/14 для обеих проб, оба отпечатка Qt, возврат к исходным байтам и удаление стенда. Для boot_id сообщите только факт совпадения. Укажите первый результат, отклонения обвязки и причину каждой блокировки. Реальное воспроизведение YouTube и готовность рабочего шлюза по этому прогону не оцениваются.

`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. Рабочая установка и слияние в задание не входят. Сохраните обе сборки и контрольные архивы и их суммы вне временного каталога для следующего этапа. Закройте стенды и удалите только временные материалы этого задания после сохранения результатов. Логи, конфигурации, URL входа и данные учётных записей оставьте локально.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "f6e5b0455847aafe9669dac2778f59561fb8ae54"
assert row["parent"] == "1d414302dc31b44a379a5fec536748c02f7b9a9a" and row["prior_report_sha"] == "d19d9170e8613d21cc89b1c2cae8eb0cace1c930"
assert row["bundle_sha256"] == "c47b06154f7d25a327098d711478f1ff1b697ce41c49e07533646becff1a5369"
assert row["prior_task_sha"] == "ff7efe3692c5a20f732471a78fc780e3b8bd7afc" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353"
    assert row["parent_tar_sha256"] == "3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138"
    for label, count in (("TARGET", 81), ("ARCHIVE_QT", 53), ("SYSTEM", 1)):
        phase = row["phases"][label]
        assert phase["rc"] == phase["failed"] == phase["errors"] == phase["skipped"] == 0
        assert phase["total"] == phase["passed"] == count
    assert row["gui_stamp"] == "91ea801b12aa92b0"
    assert row["release_bytes"] > 0 and len(row["release_sha256"]) == 64
    assert row["release_sha256"] in md and int(row["release_sha256"], 16) > 0
    assert row["release_sha256"] not in ("efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03", "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236")
    for label in ("AUDIT", "CLEANUP", "SHUTDOWN"):
        assert row["phases"][label]["rc"] == 0
    for label in ("PIN", "TOOLCHAIN", "BUILD_NATIVE", "REPRODUCIBLE", "DELTA_V020",
                  "DELTA_SELECTIVE", "SYSTEM", "ARCHIVE_IMPORTS", "ARCHIVE_QT", "TARGET",
                  "ROLLBACK", "POOL_REPLIES", "ROUTE_POLICY", "AUDIT", "CLEANUP", "SHUTDOWN"):
        assert row["outcomes"][label] == "PASS", label
    assert row["outcomes"]["APPLY"] == "SKIPPED"
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
