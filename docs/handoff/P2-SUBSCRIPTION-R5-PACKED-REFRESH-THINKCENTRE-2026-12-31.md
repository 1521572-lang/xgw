# ThinkCentre · P2 · Проверка обновления списка подписок из Linux-архива R5

**Flash · задание `p2-subscription-r5-packed-refresh-2026-12-31-580d2c91` · 31 декабря 2026 года.**

[Отчёт о выборе подписки](https://github.com/1521572-lang/xgw/blob/71aed928d0405fd816f6ff19c0916f2026f22dd8/docs/reports/p2-subscription-r5-popup-import-2026-12-31-68413ab0.md) подтвердил 12 сценариев кнопки и восемь сценариев открытого списка в каждом режиме. Прежняя проверка архива с --subscription-switch охватывала 35 случаев. Новый параметр --subscription-refresh добавляет проверку выбора во время обновления и повторного выбора после отмены. Сравните обе команды на одном архиве R5 в разных временных префиксах.

**Границы.** Только Flash. На ThinkCentre разрешены операции Git, сверка SHA и временные файлы для переноса в VM. Запуск Qt, сбор сигналов, диагностику и сверку XML выполняйте только в одноразовой Ubuntu 24.04 amd64 без сети, обычным пользователем. Для каждого архива используйте отдельное временное дерево. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку на шлюз, откат, выпуск или слияние. Установка R5 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `580d2c91702bb183476f72d3f76bd6e6aa898004` |
| Родитель | `68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc` |
| Ref | `refs/heads/codex/subscription-r5-packed-refresh-20261231` |
| SHA-256 бандла | `f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf` |
| candidate.tar | `88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b` |
| parent.tar | `426eeab45e059835e60e020fc23a616277d5338c4ee13f1830dfdcbe6ed95774` |
| files | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| test_vpn_ui_dashboard.py | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| Родительский release_archive_gui.py | `301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389` |
| Родительский test_release_archive_gui.py | `6229b2f042c129ac48cca14ffab5731d6aa4567f9d223d770f6308758ba8979c` |
| release_archive_gui.py | `6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb` |
| test_release_archive_gui.py | `c53ebdf8eab71eafc779b7e2d31fa49201001672465a08bb724fe432d694f4cb` |
| gui_dashboard_prefix.py | `baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1` |
| release_handoff_bundle.py | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Отчёт о проверке Qt | `71aed928d0405fd816f6ff19c0916f2026f22dd8` |
| MD | `bdf8085d07850a788d0354cc8aaaa050e57d3fff834e61fc2c0020beec21f79a` |
| JSON | `073595b90e0c679e4f53eecf7ec28f7133f66767d1535dbdb7b0c4e56f129b3e` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| Архив R4 для сравнения поставки | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| sidebar.py · R4 | `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| sidebar.py · R5 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| Отчёт Qt для сравнения ключей | `71aed928d0405fd816f6ff19c0916f2026f22dd8` |
| Отчёт о проверке архива | `67477abbeb553bc166d58e08dad152ed45578ed8` |
| DASHBOARD.xml | `bf1d2cb6c5854cb528440657e6c8d2c87c33b61b285d2b79a4ae53d316fd43da` |
| X11.xml | `dcf75210c8817e917bb12998880c01f413963cbc0854ea21aec67c4be4bb62b2` |
| HELPER.xml | `36477ae781273e9da373d00e8140b34d1e2d74c4197b86b170325c07386246a9` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=580d2c91702bb183476f72d3f76bd6e6aa898004
parent=68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-packed-refresh-20261231
card=docs/handoff/P2-SUBSCRIPTION-R5-PACKED-REFRESH-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p2-subscription-r5-packed-refresh.bundle
pin=$(mktemp -d /var/tmp/xgw-r5-packed-refresh.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "5823730c3e242799343a09dde2ca24706f88320b" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p2-subscription-r5-packed-refresh-2026-12-31-580d2c91' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.{md,json})"
test "$(git rev-parse "$task^")" = 71aed928d0405fd816f6ff19c0916f2026f22dd8
test "$(git rev-parse "$task^^")" = dc071b19e1c7798321f39190e25c4cdb7b70d614
test "$(git rev-parse "$task^^^")" = dd3b43f640f4eae5f01921fcedc2df84690338b9
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx 'f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r5-popup-import-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-popup-import-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "dd3b43f640f4eae5f01921fcedc2df84690338b9:docs/handoff/P2-SUBSCRIPTION-R5-POPUP-IMPORT-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '509d3296ad6fe3142e294a1ae394befa571bb8f5d3d0d4243ab2f5fcd63c6d32  -'
git show "dd3b43f640f4eae5f01921fcedc2df84690338b9:docs/handoff/artifacts/xgw-p2-subscription-r5-popup-import.bundle" | sha256sum | grep -Fx 'd93c26585b1439704e757ffb93e289151c82cd3295c64b15f33934c37af86e4c  -'
git show "71aed928d0405fd816f6ff19c0916f2026f22dd8:docs/reports/p2-subscription-r5-popup-import-2026-12-31-68413ab0.md" | sha256sum | grep -Fx 'bdf8085d07850a788d0354cc8aaaa050e57d3fff834e61fc2c0020beec21f79a  -'
git show "71aed928d0405fd816f6ff19c0916f2026f22dd8:docs/reports/p2-subscription-r5-popup-import-2026-12-31-68413ab0.json" | sha256sum | grep -Fx '073595b90e0c679e4f53eecf7ec28f7133f66767d1535dbdb7b0c4e56f129b3e  -'
git show "4b3cea20ce02e710bbedd6dcb4eaafdb282c2793:docs/handoff/P1-SUBSCRIPTION-PACKED-ORDER-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'b75e31f6ec2b048dc549e3c0bf9734de8fee004cf5fa5dfda62dfbb30951dd27  -'
git show "4b3cea20ce02e710bbedd6dcb4eaafdb282c2793:docs/handoff/artifacts/xgw-p1-subscription-packed-order.bundle" | sha256sum | grep -Fx '55f82770e77c942951ed8b3f23bd621762606816053868d8697c0ef23f2e5a8d  -'
git show "67477abbeb553bc166d58e08dad152ed45578ed8:docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.md" | sha256sum | grep -Fx 'c97c83f1c4dd0f8a69893ad6fb7d9e01d91b2d6eb62080b26aa46e3a934337b7  -'
git show "67477abbeb553bc166d58e08dad152ed45578ed8:docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.json" | sha256sum | grep -Fx '06328cd05a13625be89b76befc96aae99a14aaadb50ac7bf5341e49c2b813e7b  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  -'
git show "68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:tests/test_release_archive_gui.py" | sha256sum | grep -Fx 'c53ebdf8eab71eafc779b7e2d31fa49201001672465a08bb724fe432d694f4cb  -'
git show "68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc:tests/test_release_archive_gui.py" | sha256sum | grep -Fx '6229b2f042c129ac48cca14ffab5731d6aa4567f9d223d770f6308758ba8979c  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:tests/conftest.py" | sha256sum | grep -Fx '47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:tests/fixtures/gui/state-work.json" | sha256sum | grep -Fx '3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '8248057b6bf76055c1c4c48703e4c189d1f75717ec575ed7799e90bfc697b8ce  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'

git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t132')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t72')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row retry dcdaabedfb40fcbdb655c62d82115b24345db772 130 70
    count_row import "$parent" 131 71
    count_row packed "$code" 132 72
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 7ea72b61e7e981764804a287ae1cd50eda1a47aa47387e7b0e0348c6a9051af9 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_archive_gui.py\ntests/test_release_archive_gui.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py docs/helpers/release_subscription_prefix.py tests/test_vpn_ui_dashboard.py tests/test_subscription_pipeline.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf  code.bundle
88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b  candidate.tar
426eeab45e059835e60e020fc23a616277d5338c4ee13f1830dfdcbe6ed95774  parent.tar
d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. Для ancestry.txt сохраните три строки в порядке retry, import, packed. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

## B. Входы и подготовка VM

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar delta delta4 names input/
copy_input() {
    local src=$1 name=$2 digest=$3
    [[ "$src" = /* && -f "$src" && ! -L "$src" ]]
    printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -
    install -m 0400 -- "$src" "input/$name"
}
copy_input "${XGW_R5_ARCHIVE:?}" candidate.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:?}" candidate.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
copy_input "${XGW_R4_ARCHIVE:?}" reference.tar.gz d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
copy_input "${XGW_R4_SIDECAR:?}" reference.sha256 cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599
if [[ -n ${PRIOR_DASHBOARD:-} ]]; then
    copy_input "$PRIOR_DASHBOARD" prior-DASHBOARD.xml bf1d2cb6c5854cb528440657e6c8d2c87c33b61b285d2b79a4ae53d316fd43da
fi
if [[ -n ${PRIOR_X11:-} ]]; then
    copy_input "$PRIOR_X11" prior-X11.xml dcf75210c8817e917bb12998880c01f413963cbc0854ea21aec67c4be4bb62b2
fi
if [[ -n ${PRIOR_HELPER:-} ]]; then
    copy_input "$PRIOR_HELPER" prior-HELPER.xml 36477ae781273e9da373d00e8140b34d1e2d74c4197b86b170325c07386246a9
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
entries=$(wc -l <input/sources.sha256)
(( entries >= 9 && entries <= 12 ))
printf 'INPUTS=%s MANIFEST=1 TOTAL=%s\n' "$entries" "$((entries + 1))"
sha256sum input/sources.sha256
~~~

Используйте сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, без установки пакетов. Зафиксируйте UTC и SHA-256 образа до и после. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Обязательны девять файлов. При наличии добавьте DASHBOARD.xml и X11.xml из отчёта `71aed928d0405fd816f6ff19c0916f2026f22dd8` и HELPER.xml из `67477abbeb553bc166d58e08dad152ed45578ed8`. В sources.sha256 должно быть 9–12 строк. При наличии всех трёх XML это 12 строк и 13 файлов вместе со списком. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

## C. Проверки в VM

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
pin=$(mktemp -d /var/tmp/xgw-r5-packed-refresh.XXXXXXXX)
out="$XGW_RESULT_DIR/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91"
mkdir -m 700 "$out" "$pin"/{candidate,parent,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 426eeab45e059835e60e020fc23a616277d5338c4ee13f1830dfdcbe6ed95774 "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/parent"
cd "$pin/candidate"
verify_sources() {
    sha256sum --strict -c - <<FILES
6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  docs/helpers/release_archive_gui.py
c53ebdf8eab71eafc779b7e2d31fa49201001672465a08bb724fe432d694f4cb  tests/test_release_archive_gui.py
301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389  $pin/parent/docs/helpers/release_archive_gui.py
6229b2f042c129ac48cca14ffab5731d6aa4567f9d223d770f6308758ba8979c  $pin/parent/tests/test_release_archive_gui.py
fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  tests/test_vpn_ui_dashboard.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  tests/conftest.py
3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  tests/fixtures/gui/state-work.json
baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  docs/helpers/gui_dashboard_prefix.py
d1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  docs/helpers/acceptance_test_gate.py
FILES
    for name in tests/test_vpn_ui_dashboard.py tests/conftest.py tests/fixtures/gui/state-work.json \
        docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py; do
        cmp "$pin/parent/$name" "$name"
    done
}
verify_sources
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2233002
test "$(stat -c %s "$pin/input/reference.tar.gz")" = 2232428
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 | cmp - "$pin/input/candidate.sha256"
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee | cmp - "$pin/input/reference.sha256"
printf '%s  %s\n' a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd vpn_ui/xgw/sidebar.py | sha256sum --strict -c -
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/reference.tar.gz" --previous-sha256 d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --source "$pin/candidate" vpn_ui/xgw/sidebar.py | tee "$pin/delta.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/delta.log"
mkdir -m 700 "$pin/runtime"
run_phase() (
    phase=$1 tree=$2
    shift 2
    cd "$pin/$tree"
    mkdir -m 700 "$pin/contract-home/$phase" "$pin/contract-tmp/$phase" "$pin/runtime/$phase" || return 2
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home/$phase" \
        XDG_RUNTIME_DIR="$pin/runtime/$phase" TMPDIR="$pin/contract-tmp/$phase" \
        PYTHONPATH="$pin/$tree" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 XGW_UI_QT=PyQt6 \
        "$test_py" -B -P "$@" 2>&1 | tee "$pin/$phase.log"
)
record() {
    local rc=0
    run_phase "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$pin/steps.log"
}
for tree in parent candidate; do
    label=HELPER
    if [[ $tree == parent ]]; then label=PARENT_HELPER; fi
    record "$label" "$tree" -m pytest -c /dev/null --rootdir="$pin/$tree" \
        --import-mode=importlib -p no:cacheprovider --tb=short -ra \
        --junitxml="$pin/$label.xml" tests/test_release_archive_gui.py
done
record SWITCH parent -m docs.helpers.release_archive_gui \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --output "$out/switch" --subscription-switch
record REFRESH candidate -m docs.helpers.release_archive_gui \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --output "$out/refresh" --subscription-refresh
verify_sources
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
(cd "$out" && sha256sum switch/*.{xml,log} refresh/*.{xml,log} >packed.sha256 && sha256sum --strict -c packed.sha256)
sha256sum "$out/packed.sha256"
~~~

В PARENT_HELPER ожидаются 83 успешных случая, в HELPER 88. Пять добавлений должны относиться только к subscription-refresh. Проверьте прежний режим на родителе и расширенный на кандидате. В SWITCH ожидаются 18 групп и 35 проверок, в REFRESH 22 группы и 75 проверок. В обоих режимах сравните ключи, временные префиксы, импорт модулей и свойства выбора из JUnit. При сбое сохраните результаты всех доступных фаз. Диагностика только в VM.

## D. Сверка результатов

~~~bash
set -euo pipefail
cd "$pin/candidate"
gate_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" "$out" <<'PY' 2>&1 | tee "$pin/contract-check.log" || gate_rc=$?
from pathlib import Path
import json
import sys
import xml.etree.ElementTree as ET
from docs.helpers.acceptance_test_gate import read

pin, out = map(Path, sys.argv[1:])
steps = (pin / "steps.log").read_text().splitlines()
print("STEPS", steps)
assert steps == [f"{name} RC=0" for name in ("PARENT_HELPER", "HELPER", "SWITCH", "REFRESH")]

def passed(path, count):
    rows = read(path, Path.cwd())
    assert len(rows) == count and all(v["outcome"] == "passed" for v in rows.values()), path.name
    return set(rows)

parent = passed(pin / "PARENT_HELPER.xml", 83)
current = passed(pin / "HELPER.xml", 88)
assert parent <= current
added = current - parent
assert len(added) == 5 and all("subscription-refresh" in name for name in added)
print("HELPER=PASS PARENT=83 CURRENT=88 NEW=5")
old = pin / "input/prior-HELPER.xml"
if old.is_file():
    assert passed(old, 83) == parent
    print("PRIOR_HELPER=PASS 83/83")
else:
    print("PRIOR_HELPER=NOT_AVAILABLE")

def names(keys):
    return {key.partition("::")[2] for key in keys}

def packed(label, phases, count):
    directory = out / label.lower()
    summary = (out / (label + ".log")).read_text().splitlines()
    assert summary.count("PACKED_GUI=PASS") == 1
    assert summary.count("PREFIX=PASS") == 1
    assert summary.count("MANIFEST=MATCH FILES=636") == 1
    assert summary.count("ARCHIVE=PASS SHA256=d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634") == 1
    for module in ("SIDEBAR", "CATALOG", "SUBSCRIPTION"):
        assert summary.count(f"PACKED_{module}_BYTES=MATCH") == 1
    expected_files = {tag + ext for tag in phases for ext in (".xml", ".log")}
    assert {file.name for file in directory.iterdir()} == expected_files
    actual = {}
    for tag, nodes in phases.items():
        log = (directory / (tag + ".log")).read_text()
        assert log.splitlines().count("IMPORTS=INSTALLED_PREFIX") == 1, tag
        assert summary.count(f"{tag}=PASS CASES={len(nodes)}") == 1, tag
        rows = passed(directory / (tag + ".xml"), len(nodes))
        assert names(rows) == nodes and len(rows) == len(nodes), tag
        assert all(key.split("::")[-2].split(".")[-1] == "test_vpn_ui_dashboard" for key in rows), tag
        actual[tag] = rows
    assert sum(map(len, actual.values())) == count
    print(label, "PASS", len(actual), count)
    return actual

manifest = {
    "PACKED_DEGRADED": {f"test_degraded_gateway_exposes_member_probe_counts[{arg}]" for arg in ("known", "pending", "no-results", "invalid-members")},
    "PACKED_MOUSE_HANDOFF": {f"test_f1_tooltip_yields_to_mouse_help[{arg}]" for arg in ("same", "other", "empty")},
    "PACKED_SUBSCRIPTION_COUNT": {"test_subscription_picker_never_counts_enabled_rows_as_live"},
    "PACKED_SUBSCRIPTION_MAP": {"test_subscription_map_tracks_fresh_replies_and_label_changes"},
    "PACKED_SUBSCRIPTION_PICKER": {"test_subscription_picker_shows_both_catalogs_with_one_reply"},
    "PACKED_SUBSCRIPTION_INPUT": {f"test_subscription_input_reaches_second_catalog[{arg}]" for arg in ("live-keyboard", "live-mouse", "stale-keyboard", "stale-mouse", "unmeasured-keyboard", "unmeasured-mouse")},
    "PACKED_SUBSCRIPTION_SWITCH": {f"test_other_subscription_switches_without_opening_popup[{arg}]" for arg in ("mouse", "keyboard")},
    "PACKED_SUBSCRIPTION_IDENTITY": {"test_other_subscription_tracks_identity_across_refresh"},
    "PACKED_SUBSCRIPTION_NAME": {"test_other_subscription_fits_and_keeps_literal_name"},
    "PACKED_SUBSCRIPTION_DIRECTORY": {"test_subscription_directory_distinguishes_mobile_only_from_hidden"},
}
press = "PACKED_SUBSCRIPTION_PRESS"
popup = "PACKED_SUBSCRIPTION_POPUP"
manifest[press] = {f"test_other_subscription_refresh_during_press[{change}-{method}]"
                   for change in ("details", "reorder", "replacement", "hidden", "third", "manual")
                   for method in ("mouse", "keyboard")}
manifest[popup] = {f"test_subscription_popup_refresh_during_choice[{change}-{method}]"
                   for change in ("details", "reorder", "replacement", "hidden")
                   for method in ("mouse", "keyboard")}
switch = dict(list(manifest.items())[:2])
refresh = dict(switch)
for suffix in ("", "_X11"):
    for tag, nodes in list(manifest.items())[2:]:
        refresh[tag + suffix] = nodes
        if tag not in (press, popup):
            switch[tag + suffix] = nodes
baseline = packed("SWITCH", switch, 35)
expanded = packed("REFRESH", refresh, 75)
assert len(baseline) == 18 and len(expanded) == 22
assert all(expanded[tag] == keys for tag, keys in baseline.items())
assert set(expanded) - set(baseline) == {press, press+"_X11", popup, popup+"_X11"}
for tag in list(manifest)[2:]:
    assert expanded[tag] == expanded[tag + "_X11"]
base_keys = set().union(*baseline.values())
all_keys = set().union(*expanded.values())
assert len(base_keys) == 21 and len(all_keys) == 41
assert all_keys - base_keys == expanded[press] | expanded[popup]
assert not (all_keys & current)

def traces(path):
    records = {}
    for case in ET.parse(path).iter("testcase"):
        name = case.get("name")
        if name not in manifest[popup]:
            continue
        props = {}
        for prop in case.findall("./properties/property"):
            key = prop.get("name")
            if key in {"popup_choice", "popup_retry"}:
                assert key not in props
                props[key] = json.loads(prop.get("value"))
        assert name not in records
        records[name] = props
    assert records.keys() == manifest[popup]
    return records

for label, suffix, count in (("DASHBOARD", "", 136), ("X11", "_X11", 42)):
    records = traces(out / "refresh" / f"{popup}{suffix}.xml")
    retries = 0
    for name, props in sorted(records.items()):
        scenario = name.rsplit("[", 1)[-1].split("-")[0]
        first = props["popup_choice"]
        assert first["row"] == first["index"] and first["filter"] == 1
        assert first["row"] == (1 if scenario in ("details", "reorder") else 0)
        if scenario == "details":
            assert props.keys() == {"popup_choice"}
            assert first["activated"] == ["sub:backup"] and first["source"] == "sub:backup"
            assert first["search"] == "" and first["visible"] is False
        else:
            assert first["activated"] == [] and first["source"] == "sub:primary"
            assert first["search"] == "NL" and first["visible"] is True
            assert props.keys() == {"popup_choice", "popup_retry"}
            retry = props["popup_retry"]
            target = "sub:new" if scenario == "replacement" else "sub:backup"
            assert retry["activated"] == [target] and retry["source"] == target
            assert retry["row"] == retry["index"] == (0 if scenario == "reorder" else 1)
            assert retry["search"] == "" and retry["filter"] == 1 and retry["visible"] is False
            retries += 1
        print(label, name, json.dumps(props, sort_keys=True))
    assert retries == 6
    print(label, "CHOICES=8 RETRIES=6")
    prior = pin / "input" / f"prior-{label}.xml"
    if prior.is_file():
        old = passed(prior, count)
        selected = all_keys
        if suffix:
            tags = ("INPUT", "SWITCH", "IDENTITY", "NAME", "PRESS", "POPUP")
            selected = set().union(*(expanded[f"PACKED_SUBSCRIPTION_{tag}_X11"] for tag in tags))
            assert len(selected) == 30
        assert selected <= old and records == traces(prior)
        print(f"PRIOR_{label}=MATCH KEYS={len(selected)} CHOICES=8 RETRIES=6")
    else:
        print(f"PRIOR_{label}=NOT_AVAILABLE")
assert len((out / "packed.sha256").read_text().splitlines()) == 80
print("PACKED=PASS SWITCH=35 REFRESH=75 DISTINCT=41 EXTRA=20 BACKENDS=2")
print("CONTRACT=PASS HELPERS=88 PACKED=41 UNIQUE=129")
PY
for name in environment.txt delta.log steps.log contract-check.log PARENT_HELPER.xml PARENT_HELPER.log \
    HELPER.xml HELPER.log SWITCH.log REFRESH.log; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum environment.txt delta.log steps.log contract-check.log PARENT_HELPER.xml PARENT_HELPER.log \
    HELPER.xml HELPER.log SWITCH.log REFRESH.log packed.sha256 >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
exit "$gate_rc"
~~~

В каждом режиме Qt проверьте 12 сценариев нажатия кнопки и восемь сценариев открытого списка. При изменении сведений выбор подтверждается. При перестановке, замене и скрытии сравните отмену и повторный выбор с отчётом по R5. После перестановки нужна исходная подписка в первой строке, после замены новая во второй, после восстановления скрытой исходная во второй. Ожидаются шесть повторов на режим. Если поведение отличается, укажите первую разницу по ключу, способу выбора и свойствам. При сбое сохраните доступные свидетельства и код возврата. Завершите гостя штатно и сверьте хеш образа.

## E. Отчёт Flash

Опубликуйте `docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, archive_gui_sha256, parent_archive_gui_sha256, helper_tests_sha256, parent_helper_tests_sha256, dashboard_py_sha256, stage_sha256, exporter_sha256, delta_sha256, delta4_sha256 и names_sha256. Укажите prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 для проверки Qt и prior_gui_report_sha для прежней проверки архива. Привяжите к этим отчётам prior_dashboard_sha256, prior_x11_sha256 и prior_helper_sha256 при наличии соответствующих XML. Для R2 укажите r2_sha256 `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` по прежнему отчёту. Укажите r4_archive_sha256, r4_sidecar_sha256, r5_archive_sha256, r5_sidecar_sha256, reference_sidebar_sha256 и upgrade_sidebar_sha256.

Приведите строки ancestry.txt, хеши образа до и после, окружения, каждого входа, sources.sha256, 80 вложенных файлов по packed.sha256 и 11 верхних по SHA256SUMS. Укажите хеши обоих списков выходов. Для каждой фазы сообщите результат, RC, локальные поправки команд и первое отклонение. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, DELTA_R4, PARENT_HELPER, HELPER, PRIOR_HELPER, SWITCH, REFRESH, PRIOR_DASHBOARD, PRIOR_X11, PACKED, CONTRACT, SHUTDOWN и OVERALL. Укажите число строк источников и число входов со списком. В случае отсутствия прежнего XML укажите NOT_AVAILABLE для его сравнения.

Приведите для каждой из 18 и 22 групп число случаев и результат проверки импорта. Сравните 83 и 88 ключей тестов помощника, перечислите пять добавлений. Проверьте совпадение 35 прежних проверок и добавление 40 запусков по 20 ключам в двух режимах. Укажите 21 и 41 уникальный случай, 129 уникальных с учётом тестов помощника. Для прежних XML сравните 83 ключа HELPER, 41 из 136 DASHBOARD и 30 из 42 X11. В JSON передайте значения popup_choice и popup_retry по каждому ключу из гостевого JUnit отдельно для offscreen и X11. Укажите число повторов и отсутствие POST. При сбое приведите первую ошибку без приватных данных.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
