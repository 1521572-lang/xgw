# ThinkCentre · P1 · Обновление R2 до R5 и возврат к R2 в изолированной VM

**Flash · задание `p1-subscription-r5-rollback-2026-12-30-63330a0b` · 30 декабря 2026 года.**

[Отчёт Flash о проверке R5](https://github.com/1521572-lang/xgw/blob/67477abbeb553bc166d58e08dad152ed45578ed8/docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.md) подтвердил обе подписи в закрытом списке, выбор мышью и клавишей пробела и 261 уникальный сценарий. Проверьте обновление с R2 на R5 и возврат. Отдельно воспроизведите четыре проверки кнопки на временных установках R4 и R5 в той же VM. R4 и R5 дают одинаковые номера подписок. Однозначно различайте их по SHA-256 sidebar.py и отпечатку Qt.

**Границы.** На ThinkCentre разрешены Git, сверка сохранённых входов и результатов, временные файлы и управление одноразовой VM. Запуски тестов только в изолированной Ubuntu 24.04 amd64, без внешнего сетевого адаптера. Установка и возврат только внутри дочерней машины systemd-nspawn штатного стенда. Для команд с повышенными правами внутри гостя сначала используйте sudo -n. Не обращаться к рабочему шлюзу, его конфигурации, БД, журналам или службам. Не запускать внешний CI, не пересобирать архивы, не менять код, не выполнять слияние или выпуск. Установка на рабочий шлюз требует отдельного согласования.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `63330a0b4baa4cc22de64bd60e3319e4f3c220f6` |
| Родитель и основа бандла | `5823730c3e242799343a09dde2ca24706f88320b` |
| Ref | `refs/heads/codex/subscription-r5-rollback-20261230` |
| SHA-256 бандла | `d18d87b3c7eacc314e3142a5ba04839348a62ee6acf49311658f3a34525fb609` |
| candidate.tar | `8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e` |
| parent.tar | `3d001a677a07b1ab739b929450f1cab455019aa8be9ee817c0c26abef4c28824` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R5 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| SHA-256 пробы | `078e142e6b7c363cdbb6ab05e883a81b1007360a19dc11ee8a5a37cb93650d5c` |
| Отчёт R5 | `67477abbeb553bc166d58e08dad152ed45578ed8` |
| Архив R4 для контроля · 2 232 428 байт | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| sidebar.py · R2 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` |
| sidebar.py · R4 | `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| sidebar.py · R5 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| Проверка отката | `83f3b320c7648601ae2fe4572ac8d857701bb859ff9f85fd870fee5248936687` |
| Тесты отката | `218c91d2a3e6fa6fea78b1e9db4bae2cfa5dbcffe7b6d6cfd03ac8e9fdd2d7bf` |
| Префикс Qt | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` |
| Проверки Qt | `326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f` |
| Отчёт стенда R3 | `0f44e7c6309ffb70f2e41d6353583dce3488a8f9` |
| Отчёт стенда R4 | `a82f35739424fd4d6124d263b64513a6af682696` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=63330a0b4baa4cc22de64bd60e3319e4f3c220f6
parent=5823730c3e242799343a09dde2ca24706f88320b
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-rollback-20261230
card=docs/handoff/P1-SUBSCRIPTION-R5-ROLLBACK-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r5-rollback.bundle
pin=$(mktemp -d /var/tmp/xgw-status-rollback.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r5-rollback-2026-12-30-63330a0b' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.{md,json})"
test "$(git rev-parse "$task^")" = 67477abbeb553bc166d58e08dad152ed45578ed8
test "$(git rev-parse "$task^^")" = 76cc0eb643b34c9563838e4e16127f8acc0492af
test "$(git rev-parse "$task^^^")" = 4b3cea20ce02e710bbedd6dcb4eaafdb282c2793

for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "4b3cea20ce02e710bbedd6dcb4eaafdb282c2793:docs/handoff/P1-SUBSCRIPTION-PACKED-ORDER-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'b75e31f6ec2b048dc549e3c0bf9734de8fee004cf5fa5dfda62dfbb30951dd27  -'
git show "4b3cea20ce02e710bbedd6dcb4eaafdb282c2793:docs/handoff/artifacts/xgw-p1-subscription-packed-order.bundle" | sha256sum | grep -Fx '55f82770e77c942951ed8b3f23bd621762606816053868d8697c0ef23f2e5a8d  -'
git show "67477abbeb553bc166d58e08dad152ed45578ed8:docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.md" | sha256sum | grep -Fx 'c97c83f1c4dd0f8a69893ad6fb7d9e01d91b2d6eb62080b26aa46e3a934337b7  -'
git show "67477abbeb553bc166d58e08dad152ed45578ed8:docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.json" | sha256sum | grep -Fx '06328cd05a13625be89b76befc96aae99a14aaadb50ac7bf5341e49c2b813e7b  -'
git show "25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb:docs/handoff/P1-GUI-SUBSCRIPTION-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '478892d23eee9cfd6daa2c46ea66144e4b5b107ed0d9d639b8b3c35f73fecb58  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.md" | sha256sum | grep -Fx '5a49036d43e45b85d267d190e41568908c51972518c356842e796ddf88acd6ef  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.json" | sha256sum | grep -Fx 'f166a1f45ecbb721fe2ebb6a256fd3603e01bee30f43eae9aa2681dba7057382  -'

git show "53f65afc2fe198f08a465b9722555dec61cabc9e:docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.md" | sha256sum | grep -Fx '550ca569ceb267b6e238c9a33aaf55435b25d9ea8767c973ce6648c81a110990  -'
git show "53f65afc2fe198f08a465b9722555dec61cabc9e:docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.json" | sha256sum | grep -Fx '265b6d991c311040f70c85d2691ccde47a3a66dbe13dfdaffce8dce295bf8534  -'
git show "f0045af883b2565c4dec1264f0056b53ab7958d3:docs/handoff/P1-MOBILE-STATUS-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'c8e480a98a21f8a4690f563ebed5d8ab07c898e74b91ea5c0a93866e6b499c34  -'
git show "0f44e7c6309ffb70f2e41d6353583dce3488a8f9:docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.md" | sha256sum | grep -Fx '9d73c86d7ceacb824a63e3318455726995c4ca63699ce4b6ab6c3c9280c46bbe  -'
git show "0f44e7c6309ffb70f2e41d6353583dce3488a8f9:docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.json" | sha256sum | grep -Fx '9d024567966514a72cadf6e6d7617f342e2f7909d75de70ec58e0d7e8e709e36  -'
git show "aceb54f995540ef37c1caf81a525fc5a5656a9f8:docs/handoff/P1-MOBILE-LIVE-ARCHIVE-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'ef4ca4cd16eb15650984a32ff8d202eb519e921291921485aa60e0b4cf7aee3c  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t122')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t62')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/codex/subscription-packed-order-20261230 | grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-packed-order-20261230')"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_web_rollback.py\ntests/test_release_subscription_rollback.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git show "$code:docs/helpers/release_subscription_probe.py" | sha256sum | grep -Fx '078e142e6b7c363cdbb6ab05e883a81b1007360a19dc11ee8a5a37cb93650d5c  -'
git show "$code:docs/helpers/release_web_rollback.py" | sha256sum | grep -Fx '83f3b320c7648601ae2fe4572ac8d857701bb859ff9f85fd870fee5248936687  -'
git show "$code:tests/test_release_subscription_rollback.py" | sha256sum | grep -Fx '218c91d2a3e6fa6fea78b1e9db4bae2cfa5dbcffe7b6d6cfd03ac8e9fdd2d7bf  -'
git show "$code:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  -'
git show "$code:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx '326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f  -'
git show "$code:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389  -'
git show "$source_r2:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "$code:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only e5eff1514539483285310849b5f8f01f40e1cbde "$code" -- "${ship[@]}" >"$pin/qt"
test "$(wc -l <"$pin/qt")" -eq 6
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
d18d87b3c7eacc314e3142a5ba04839348a62ee6acf49311658f3a34525fb609  code.bundle
8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e  candidate.tar
3d001a677a07b1ab739b929450f1cab455019aa8be9ee817c0c26abef4c28824  parent.tar
7059530b989735833f243a48a2745d37d8248e519e34ae4f8343630e5a131b73  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
ca19f63c7b5ef207fd6c891fc553e23f2b445d3364c4d61b305926b60a8f3ac2  qt
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Кандидат меняет два файла стенда. Поставка совпадает с принятой R5. Относительно R2 изменены status.py и шесть файлов GUI. Относительно R4 изменён только sidebar.py.

## B. Входы для VM

Возьмите сохранённые архивы R2, R4 и R5 и оба файла контрольных сумм из предыдущей приёмки. При отсутствии любого совпадающего входа зафиксируйте BLOCKED до загрузки VM. Входы проверяйте повторно после копирования. Подменять архивы или подставлять локальную сборку нельзя.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar delta4 delta names input/
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a inputs.log
        return
    fi
    [[ "$src" = /* && ! -L "$src" ]]
    printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -
    install -m 0400 -- "$src" "input/$name"
}
copy_input "${XGW_R2_ARCHIVE:-}" baseline.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_R5_ARCHIVE:-}" upgrade.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:-}" upgrade.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
copy_input "${XGW_R4_ARCHIVE:-}" reference.tar.gz d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
copy_input "${XGW_R4_SIDECAR:-}" reference.sha256 cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599
copy_input "${XGW_QT_CACHE:+$XGW_QT_CACHE/unit-qt-environment.txt}" unit-qt-environment.txt cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
copy_input "${XGW_XRAY_BIN:-}" xray e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d
copy_input "${XGW_SINGBOX_BIN:-}" sing-box 82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f
copy_input "${XGW_XRAY_BIN:+${XGW_XRAY_BIN%/*}/geoip.dat}" geoip.dat 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4
copy_input "${XGW_XRAY_BIN:+${XGW_XRAY_BIN%/*}/geosite.dat}" geosite.dat daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7
test ! -e inputs.log
test "$(find input -type f | wc -l)" -eq 14
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
~~~

Передайте input в VM только для чтения. В отчёте укажите SHA-256 всех входов, образа, окружения, Xray, sing-box и обеих баз.

## C. Изолированная VM

Используйте одноразовый оверлей подготовленного образа Qt из R4, SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, запись `db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c`, основание `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`. Создайте новый instance-id. Используйте KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Задайте XGW_INPUT_DIR и XGW_RESULT_DIR. Предусмотрите время для запуска стенда и штатного выключения. Все блоки C–D выполняйте в одной сессии гостя. Используйте подготовленное в [стендовой проверке R3](https://github.com/1521572-lang/xgw/blob/0f44e7c6309ffb70f2e41d6353583dce3488a8f9/docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.md) окружение nspawn из сохранённого локального снимка или закреплённого офлайн-кеша. На одноразовом оверлее установлены 16 дополнительных пакетов. Сравните с исходным окружением Qt, затем проверьте точную сумму подготовленного окружения. Восстанавливайте его только из проверенных локальных входов до передачи кандидата. Если нет совпадающего стенда, укажите ENVIRONMENT=BLOCKED. Не подключайте сеть.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
boot_id=$(cat /proc/sys/kernel/random/boot_id)
work=$(mktemp -d /var/tmp/xgw-r5-rollback.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r5-rollback-2026-12-30-63330a0b"
mkdir -m 700 "$out" "$work"/{candidate,baseline,xray,sing-box}
ip netns list >"$work/ns-before"
test ! -s "$work/ns-before"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$work/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment.txt"
printf '%s  %s\n' b24d6f102cef82cb86a49e6fdf42c9b50d1c8b07fd5fb54936d09d240c9a890e "$work/environment.txt" | sha256sum --strict -c -
diff -u "$XGW_INPUT_DIR/unit-qt-environment.txt" "$work/environment.txt" >"$work/environment.diff" || [[ $? = 1 ]]
test "$(grep -c '^+[^+]' "$work/environment.diff")" = 30
test "$(grep -c '^-[^-]' "$work/environment.diff")" = 18
test_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py tests/test_release_web_rollback.py \
    tests/test_release_selective_probe.py tests/test_release_pool_replies_probe.py \
    tests/test_release_mobile_probe.py tests/test_release_status_rollback.py \
    tests/test_release_subscription_rollback.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
~~~

Требуются TARGET 119/119. Повторите 109 прежних сценариев R4 и 10 новых по SHA-256 sidebar.py. Укажите по отдельности совпавшую пару хешей, отказы при чужом R2, замене R5 на R4, совпадении двух хешей, отсутствии режима подписок и пять случаев подмены в журнале FRESH, UPGRADE, RESTORE, LOCAL_RESTORE и REJECTED_SIDEBAR. Блоки C и D последовательны. При отказе остановите зависимые этапы, сохраните доступные свидетельства и выполните очистку и выключение.

~~~bash
set -euo pipefail
RELEASE_SHA256=d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2233002
printf '%s  %s\n' 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e "$XGW_INPUT_DIR/baseline.tar.gz" | sha256sum --strict -c -
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' "$RELEASE_SHA256" | cmp - "$XGW_INPUT_DIR/upgrade.sha256"
mapfile -t delta <"$XGW_INPUT_DIR/delta"
test "${#delta[@]}" = 7
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_INPUT_DIR/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 "$RELEASE_SHA256" \
    --source "$work/candidate" "${delta[@]}" | tee "$work/DELTA-R2-R5.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7' "$work/DELTA-R2-R5.log"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
reference_sha=d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
printf '%s  %s\n' "$reference_sha" "$XGW_INPUT_DIR/reference.tar.gz" | sha256sum --strict -c -
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' "$reference_sha" | cmp - "$XGW_INPUT_DIR/reference.sha256"
test "$(stat -c %s "$XGW_INPUT_DIR/reference.tar.gz")" = 2232428
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_INPUT_DIR/reference.tar.gz" --previous-sha256 "$reference_sha" \
    --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 "$RELEASE_SHA256" \
    --source "$work/candidate" vpn_ui/xgw/sidebar.py | tee "$work/DELTA-R4-R5.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$work/DELTA-R4-R5.log"
for name in baseline reference upgrade; do
    case "$name" in
        baseline) sum=0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603 ;;
        reference) sum=9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16 ;;
        upgrade) sum=a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd ;;
    esac
    tar -xOzf "$XGW_INPUT_DIR/$name.tar.gz" xgw/vpn_ui/xgw/sidebar.py | sha256sum | grep -Fx "$sum  -"
done
printf 'SIDEBARS=PASS R2 R4 R5\n' | tee "$work/SIDEBARS.log"
install -m 0700 "$XGW_INPUT_DIR/xray" "$work/xray/xray"
install -m 0700 "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
for geo in geoip.dat geosite.dat; do
    install -m 0600 "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    cmp "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
done
qt_rc=0
mkdir -m 700 -- "$work/payload" "$work/replay" "$work/replay/tests" "$work/home" "$work/runtime"
tar -xzf "$XGW_INPUT_DIR/upgrade.tar.gz" -C "$work/payload"
stamp_rc=0
PYTHONPATH=. "$TEST_PY" -B -P - "$work" <<'PY' | tee "$work/STAMPS.log" || stamp_rc=$?
import os, subprocess, sys
from pathlib import Path
from docs.helpers.gui_dashboard_prefix import stage
root = Path(sys.argv[1]).resolve()
stamps = {}
for name in ("baseline", "payload"):
    prefix = root / ("prefix-" + name)
    prefix.mkdir(mode=0o700)
    env = dict(PATH=os.defpath, LANG="C.UTF-8", HOME=str(root / "home"), XGW_ROOT=str(prefix))
    stage(root / name / "xgw", prefix, env)
    lib = prefix / "opt/xgw/lib"
    stamp = subprocess.check_output([sys.executable, "-I", "-B", "-c",
        "import sys; sys.path[:0] = sys.argv[1:]; from vpn_ui import main_xgw; "
        "print(main_xgw._instance_stamp(False))", str(lib), str(lib / "xgw/_desktop")],
        cwd=root, env=env, text=True, timeout=30).strip()
    assert len(stamp) == 16 and all(c in "0123456789abcdef" for c in stamp)
    print(f"{name}={stamp}")
    stamps[name] = stamp
assert stamps["baseline"] == "0ca812dfc4852181" and stamps["payload"] != stamps["baseline"]
assert stamps["payload"] != "9943a97600b3efca"
assert stamps["payload"] != "8a10ed936a9ecde5"
PY
upgrade_stamp=$(sed -n 's/^payload=//p' "$work/STAMPS.log")
[[ "$upgrade_stamp" =~ ^[0-9a-f]{16}$ ]] || stamp_rc=1
printf 'STAMPS RC=%s\n' "$stamp_rc"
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
~~~

STAMPS должен получить `0ca812dfc4852181` у R2 и новый отпечаток R5, отличный от R3 и R4. ARCHIVE_QT должен дать все 53 проверки из архива, без пропусков. Запишите фактический отпечаток R5.

### Проверка кнопки в двух временных установках

Сохраните отдельно результаты CONTROL для R4, SWITCH для R5 без дисплея и SWITCH_X11 для R5 на Xvfb. Во всех трёх фазах используйте одни и те же четыре сценария. На R4 ожидаются четыре отказа из-за отсутствующей кнопки. На R5 проверьте обе подписи при закрытом выборе, переключение мышью и пробелом при нуле ответов, перестановку и удаление ручного источника, длинное имя. Ноль POST. Сравните идентификаторы сценариев, проверьте импорт и сохранность временных установок. Проверки Qt выполняются отдельными процессами с синтетическим состоянием.

~~~bash
set -euo pipefail
switch_rc=BLOCKED
if [[ "$test_rc" = 0 && "$qt_rc" = 0 && "$stamp_rc" = 0 ]]; then
set +e
(
    set -euo pipefail
    mkdir -m 700 "$work/switch"
    cd "$work/switch"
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
    for version in reference upgrade; do
        digest=$reference_sha
        if [[ "$version" = upgrade ]]; then digest=$RELEASE_SHA256; fi
        timeout -k 15s 8m env -i HOME="$work/home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
            XDG_RUNTIME_DIR="$work/runtime" "$TEST_PY" -I -B -c "$setup" "$work/candidate" \
            "$XGW_INPUT_DIR/$version.tar.gz" "$digest" "$work/switch/$version" \
            2>&1 | tee "$work/$version-stage.log"
        grep -Fx PREFIX=PASS "$work/$version-stage.log"
        grep -Fx 'MANIFEST=MATCH FILES=636' "$work/$version-stage.log"
    done
    for phase in CONTROL SWITCH SWITCH_X11; do
        tree=upgrade
        platform=offscreen
        launcher=()
        if [[ "$phase" = CONTROL ]]; then tree=reference; fi
        if [[ "$phase" = SWITCH_X11 ]]; then
            platform=xcb
            launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
        fi
        mkdir -m 700 "$work/switch/$phase" "$work/switch/$phase/runtime"
        rc=0
        timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/switch/$phase" \
            XDG_RUNTIME_DIR="$work/switch/$phase/runtime" TMPDIR="$work/switch/$phase" \
            XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            "${launcher[@]}" "$TEST_PY" -I -B -c "$driver" "$work/candidate" "$work/switch/$tree" \
            "$work/$phase.xml" -k test_other_subscription_ tests/test_vpn_ui_dashboard.py \
            2>&1 | tee "$work/$phase.log" || rc=$?
        printf '%s RC=%s\n' "$phase" "$rc" | tee -a "$work/SWITCH-rc.log"
        grep -Fx IMPORTS=PREFIX "$work/$phase.log"
        if [[ "$phase" = CONTROL ]]; then test "$rc" = 1; else test "$rc" = 0; fi
    done
    "$TEST_PY" -I -B - "$work" <<'PY' | tee "$work/SWITCH-CHECK.log"
import hashlib
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

root = Path(sys.argv[1])
expected = {
    "test_other_subscription_switches_without_opening_popup[mouse]",
    "test_other_subscription_switches_without_opening_popup[keyboard]",
    "test_other_subscription_tracks_identity_across_refresh",
    "test_other_subscription_fits_and_keeps_literal_name",
}
for phase in ("CONTROL", "SWITCH", "SWITCH_X11"):
    rows = list(ET.parse(root / (phase + ".xml")).iter("testcase"))
    assert len(rows) == 4 and {row.attrib["name"] for row in rows} == expected
    for row in rows:
        assert row.attrib["classname"].split(".")[-1] == "test_vpn_ui_dashboard"
        assert not row.findall("error") and not row.findall("skipped")
        failures = row.findall("failure")
        if phase == "CONTROL":
            assert len(failures) == 1
            assert "missing second subscription button" in "".join(failures[0].itertext())
        else:
            assert not failures
    print(phase, "EXPECTED_FAILURES=4" if phase == "CONTROL" else "PASS=4")
for tree, checksum in (("reference", "9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16"), ("upgrade", "a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd")):
    folder = root / "switch" / tree
    installed = folder / "prefix/opt/xgw/lib/xgw/_desktop/vpn_ui/xgw/sidebar.py"
    assert hashlib.sha256(installed.read_bytes()).hexdigest() == checksum
    assert (folder / "checks/tests/test_vpn_ui_dashboard.py").read_bytes() == (
        root / "candidate/tests/test_vpn_ui_dashboard.py").read_bytes()
print("SWITCH_CHECK=PASS")
PY
)
switch_rc=$?
set -e
fi
printf 'SWITCH_CHECK RC=%s\n' "$switch_rc"
~~~

## D. Обновление и возврат в systemd-nspawn

Используйте только штатный тест установки. Убедитесь, что исходная машина чистая, а каталог стенда отсутствует. При сбое сохраните журнал и выполните проверку очистки. В конце проверьте, что загрузка гостя не сменилась. В режиме проверки R2 и R5 поддерживают мобильную группу, выборочную маршрутизацию и фильтр свежих ответов. Для всех 16 фаз проверяются содержимое 636 файлов, активный комплект 1.0.9, метаданные панели, ответ HTTP, хеш status.py и состояние счётчиков. Дополнительно проверьте GUI_BACKEND, GUI_OVERVIEW и установленную логику выбора подписки в каждой фазе. При ошибке любой предварительной проверки пропустите SYSTEM.

~~~bash
set -euo pipefail
system_rc=BLOCKED
cleanup_rc=BLOCKED
audit_rc=BLOCKED
if [[ "$switch_rc" = 0 && "$test_rc" = 0 && "$qt_rc" = 0 && "$stamp_rc" = 0 ]] &&
   [[ -x "$work/xray/xray" && -x "$work/sing-box/sing-box" ]] && command -v systemd-nspawn; then
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
machine_root="/var/lib/xgw-r5-rollback.${work##*.}"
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
    XGW_TEST_RELEASE_POOL_REPLIES=1 XGW_TEST_RELEASE_MOBILE_GROUP=1 XGW_TEST_RELEASE_SUBSCRIPTION_PICKER=1 \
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
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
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
if [[ "$stamp_rc" = 0 && "$system_rc" = 0 && "$cleanup_rc" = 0 ]]; then
audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_web_rollback \
    --subscription-picker \
    --log "$work/SYSTEM.log" --inputs "$XGW_INPUT_DIR" \
    --subscription-sidebars 0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603 a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd \
    --baseline-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --upgrade-sha256 "$RELEASE_SHA256" \
    --baseline-stamp 0ca812dfc4852181 --upgrade-stamp "$upgrade_stamp" \
    2>&1 | tee "$work/AUDIT.log" || audit_rc=$?
fi
printf 'AUDIT RC=%s\n' "$audit_rc"
fi
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
ip netns list >"$work/ns-after"
cmp "$work/ns-before" "$work/ns-after"
printf 'TARGET=%s STAMPS=%s SWITCH_CHECK=%s ARCHIVE_QT=%s SYSTEM=%s CLEANUP=%s AUDIT=%s\n' \
    "$test_rc" "$stamp_rc" "$switch_rc" "$qt_rc" "$system_rc" "$cleanup_rc" "$audit_rc" | tee "$work/rc.log"
for file in environment.txt PACKAGES.log TARGET.xml TARGET.log ARCHIVE_QT.xml ARCHIVE_QT.log STAMPS.log DELTA-R2-R5.log \
    DELTA-R4-R5.log SIDEBARS.log reference-stage.log upgrade-stage.log CONTROL.log CONTROL.xml \
    SWITCH.log SWITCH.xml SWITCH_X11.log SWITCH_X11.xml SWITCH-rc.log SWITCH-CHECK.log \
    SYSTEM.xml SYSTEM.log AUDIT.log CLEANUP-BEFORE.json CLEANUP-AFTER.json rc.log; do
    if [[ -s "$work/$file" ]]; then
        install -m 0400 "$work/$file" "$out/$file"
    fi
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
~~~

Требуются SYSTEM 1/1, 11 отклонённых неполных обновлений с сохранением R2, FRESH и UPGRADE с R5, PREVIOUS, RESTORE и LOCAL_RESTORE с R2. Укажите оба отпечатка, совпадение 10 юнитов, возврат локальных фрагментов после перезагрузки, целостность настроек, quick_check, состояние служб, проход через тестовый LAN и sing-box, удаление и восстановление состояния стенда. Для каждого этапа укажите SHA-256 status.py и RELEASE_STATUS_COUNTS. FRESH и UPGRADE должны дать MATCH. Для R2 фиксируйте фактическое наблюдение MATCH или STALE. Проверяйте 3/58 только в синтетическом сценарии предыдущего отчёта. У стенда свой состав. AUDIT должен дать PHASES=16, REJECTED=11, HTTP=96, FILE_HASHES=320, PANEL_STATE=16, ROUTE_POLICY=16, POOL_REPLIES=16, ARCHIVE_QT=53, MOBILE_GROUP=16, STATUS_COUNTS=16, SUBSCRIPTION_PICKER=16. Границу UTC учитывайте по фактическому счётчику NEXT_DAY. Укажите в порядке фаз все 16 строк RELEASE_SIDEBAR с полными хешами. В FRESH и UPGRADE ожидается R5, в остальных 14 фазах R2. Требуются SIDEBAR_BASE=14, SIDEBAR_UPGRADE=2. В журнале каждой фазы отдельно проверьте отпечаток Qt. Сохраните оба способа отката и контроль 11 отказов.

Для FRESH и UPGRADE требуется NUMBERED. В основном списке каталог даёт 1/2 и 2/2. Во встроенном списке при фильтре ответивших B видна без серверов, после нового ответа появляется одна строка. В предыдущей версии ожидается LEGACY во всех остальных 14 фазах, включая отказы и оба способа возврата. Укажите последовательность всех 16 значений и результаты проверки идентификаторов A и B для синтетического состояния. Проба работает с синтетическими данными внутри машины, без сессии панели. Она проверяет установленные модули. Проверьте видимость и переключение отдельно на временных установках.

После любого исхода проверьте завершение стенда, отсутствие пространств имён, процессов, временных монтирований и каталогов. Выключите гостя штатно. Сохраните код возврата QEMU, признак выключения, отсутствие ошибок ввода-вывода и результат qemu-img check. Извлеките свидетельства из носителя результатов после остановки VM. Временный оверлей и приватные данные не публикуйте.

## E. Один отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, delta4_sha256, names_sha256, qt_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, входные хеши, результаты и SHA-256 доступных артефактов. Включите PIN, TARGET_HEADS, INPUTS, ENVIRONMENT, TARGET, DELTA_R2, DELTA_R4, SIDEBARS, STAMPS, ARCHIVE_QT, CONTROL, SWITCH, SWITCH_X11, SWITCH_CHECK, SYSTEM, STATUS_COUNTS, SUBSCRIPTION_PICKER, AUDIT, CLEANUP, SHUTDOWN, OVERALL. Укажите r2_sha256, r5_archive_sha256, r5_sidecar_sha256, r4_archive_sha256, r4_sidecar_sha256, baseline_sidebar_sha256, reference_sidebar_sha256, upgrade_sidebar_sha256, audit_sha256, tests_sha256, driver_sha256, dashboard_py_sha256 и probe_sha256. Сохраните первый сбой и RC каждой фазы. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED. Для установки R5 потребуется отдельное согласование владельца. Не публикуйте сырые конфигурации, логи, XML, пути, токены и ссылки подписок. Укажите APPLY=SKIPPED, update_started=false, install_possible=false для рабочего шлюза. Завершите работу после отчёта.

Для связывания с приёмкой R5 укажите SHA-256 `sources.sha256`, `packed.sha256`, `results.sha256` предыдущего отчёта, отдельно от входов и результатов этой VM. Для предыдущей приёмки это `2249d71cc73733eaed6d359216d85f2dd259c54d9683dde2e662b606379bb7e9`, `e1b15479398211fd064326243de1ffabd09b8a0fcd91fcbf6be24dfbadb39b56` и `f8b06f19246ea67439a00c062d98be0bfa25407978f4d582e6a603136d30dfe7` соответственно. Укажите полный перечень файлов из SHA256SUMS, включая все XML и журналы. Опубликуйте один JSON с `"candidate": "63330a0b4baa4cc22de64bd60e3319e4f3c220f6"`, повторите SHA в candidate_sha. Укажите OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, HOST_SUDO=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. При локальной поправке команд сохраните исходный результат и точное изменение.
