# ThinkCentre · P1 · Две сборки R6 и проверка скрытых подписок из архива

**Flash · задание `p1-subscription-panel-archive-2026-12-31-a403ef1c` · 31 декабря 2026 года.**

[На стенде Flash](https://github.com/1521572-lang/xgw/blob/cdeea4970c7f9ce50935acd301249f964c01f265/docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.md) подтвердила, что на R5 скрытая подписка оставалась в списке или в мобильной группе в семи из восьми случаев. После замены panel.py все восемь прошли в обоих режимах Qt. Теперь соберите два независимых Linux-архива R6 с тем же исправлением. Сверьте каждый байт архивов и их sidecar. Проверьте R6 из распакованного архива с отдельным префиксом. Сравните с R5 на том же наборе данных. Для каждой фазы нужна проверка пути и SHA-256 импортированного модуля панели до и после pytest. В C запускайте только содержимое блока Bash. После C выполните D в той же сессии VM.

**Границы.** Только Flash. На ThinkCentre разрешены операции Git, сверка SHA и временные файлы для переноса в VM. Запуск Qt, сбор сигналов, диагностику и сверку XML выполняйте только в одноразовой Ubuntu 24.04 amd64 без сети, обычным пользователем. Для каждого архива используйте отдельное временное дерево. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку на шлюз, откат, выпуск или слияние. Установка R6 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `a403ef1c355bc9d479f0a18e4246342166754958` |
| Родитель | `392c53c7b7a6f36992337d1a9aff0b190c01f23a` |
| Ref | `refs/heads/codex/subscription-panel-archive-20261231` |
| SHA-256 бандла | `ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f` |
| candidate.tar | `24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b` |
| parent.tar | `e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b` |
| files | `1cfe9f84834a827f01fabdeea0270915f6b6f5383412bea326d6f3d231da11cb` |
| delta5 | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| src/xgw/watch/panel.py · R5 | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` |
| src/xgw/watch/panel.py · кандидат | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| Список девяти модулей · R5 | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| Список девяти модулей · кандидат | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| test_subscription_pipeline.py · кандидат | `4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965` |
| test_vpn_ui_dashboard.py | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| test_panel.py | `f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3` |
| release_subscription_prefix.py · родитель | `4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45` |
| release_subscription_prefix.py · кандидат | `5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62` |
| release_handoff_bundle.py | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Отчёт о скрытой подписке | `cdeea4970c7f9ce50935acd301249f964c01f265` |
| MD | `34a0e2cb4ea1964ba6a5f7728786ffa9f539e4bccf14c8b5ba4a84f50497863e` |
| JSON | `92c5012b4a44d770117dd69c368d609c87369a54d2ea9419efa15983975cd3cb` |
| Предыдущий отчёт о двух подписках | `98bc64d030f0b3de2bd46995b71623a236a473ee` |
| MD · две подписки | `7b0daa98d300230dcd8cbcb274a4080ff53baaa77da801e7c5cf82f01f74f54f` |
| JSON · две подписки | `92591b4312ea96b3a9d8e3515f8c3ffde3df37e8429c834dfe4ae8fc2d3274ee` |
| DASHBOARD.xml | `a8b9a22b87976664fd38b5d17e8e307365c028a27e6499a7b38a4d44027a689a` |
| X11.xml | `2bba05542bd91853f47ed3ad3dac8e6b2253d89392a0d7c9431a44e54ba49b8e` |
| PANEL_STATE.xml | `6d2536f847db240edc72738cf6a778389681d2b11d6ce693236e515d7fb5726f` |
| Linux v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| release_repack.py | `84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508` |
| build_release.py | `0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| Архив R4 для сравнения поставки | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| sidebar.py · R4 | `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| sidebar.py · R5 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=a403ef1c355bc9d479f0a18e4246342166754958
parent=392c53c7b7a6f36992337d1a9aff0b190c01f23a
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-panel-archive-20261231
card=docs/handoff/P1-SUBSCRIPTION-PANEL-ARCHIVE-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-panel-archive.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-panel-archive.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "64192ac2ea8c403872dfead09a3b854fb23ca4f9" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-panel-archive-2026-12-31-a403ef1c' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-panel-archive-2026-12-31-a403ef1c.{md,json})"
test "$(git rev-parse "$task^")" = cdeea4970c7f9ce50935acd301249f964c01f265
test "$(git rev-parse "$task^^")" = 80aa0fa303e3c2fb6012c81439f39aedc2fd8722
test "$(git rev-parse "$task^^^")" = 7e6ec0e80e0508761290db668b50129c74408678
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx 'ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-hidden-inventory-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-hidden-inventory-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "7e6ec0e80e0508761290db668b50129c74408678:docs/handoff/P2-SUBSCRIPTION-HIDDEN-INVENTORY-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '2a4f7374acf46a064dbd946346d53e3916ee4a5e54d509ae4ac05f2a46d06354  -'
git show "7e6ec0e80e0508761290db668b50129c74408678:docs/handoff/artifacts/xgw-p2-subscription-hidden-inventory.bundle" | sha256sum | grep -Fx 'f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4  -'
git show "cdeea4970c7f9ce50935acd301249f964c01f265:docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.md" | sha256sum | grep -Fx '34a0e2cb4ea1964ba6a5f7728786ffa9f539e4bccf14c8b5ba4a84f50497863e  -'
git show "cdeea4970c7f9ce50935acd301249f964c01f265:docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.json" | sha256sum | grep -Fx '92c5012b4a44d770117dd69c368d609c87369a54d2ea9419efa15983975cd3cb  -'
git show "13a4f73ceefaf56bc38ab9151f434ba0bd58cbb0:docs/handoff/P2-SUBSCRIPTION-R5-MOBILE-MIX-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '2f51574ced92505807a5e60221ab9304a3e9c7e8c3929b144bfd98a7b1414ccf  -'
git show "13a4f73ceefaf56bc38ab9151f434ba0bd58cbb0:docs/handoff/artifacts/xgw-p2-subscription-r5-mobile-mix.bundle" | sha256sum | grep -Fx '88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4  -'
git show "98bc64d030f0b3de2bd46995b71623a236a473ee:docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.md" | sha256sum | grep -Fx '7b0daa98d300230dcd8cbcb274a4080ff53baaa77da801e7c5cf82f01f74f54f  -'
git show "98bc64d030f0b3de2bd46995b71623a236a473ee:docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.json" | sha256sum | grep -Fx '92591b4312ea96b3a9d8e3515f8c3ffde3df37e8429c834dfe4ae8fc2d3274ee  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx '5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx '4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:src/xgw/watch/panel.py" | sha256sum | grep -Fx '957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:src/xgw/watch/panel.py" | sha256sum | grep -Fx '2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:tests/test_panel.py" | sha256sum | grep -Fx 'f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/release_repack.py" | sha256sum | grep -Fx '84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:packaging/build_release.py" | sha256sum | grep -Fx '0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26  -'
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t135')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t75')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row mobile 64192ac2ea8c403872dfead09a3b854fb23ca4f9 133 73
    count_row hidden "$parent" 134 74
    count_row archive "$code" 135 75
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 63976483303195755d44ef331db8f7b3f5677182d34a0636779cec1a2bd12c10 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "docs/helpers/release_subscription_prefix.py"
git diff --exit-code "$parent" "$code" -- "${ship[@]}" tests/test_subscription_pipeline.py
git diff --name-only 64192ac2ea8c403872dfead09a3b854fb23ca4f9 "$code" -- "${ship[@]}" >"$pin/delta5"
test "$(cat "$pin/delta5")" = src/xgw/watch/panel.py
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/panel.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d 64192ac2ea8c403872dfead09a3b854fb23ca4f9 -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py tests/test_vpn_ui_dashboard.py tests/test_panel.py tests/test_release_archive_gui.py docs/helpers/release_archive_gui.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f  code.bundle
24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b  candidate.tar
e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b  parent.tar
1cfe9f84834a827f01fabdeea0270915f6b6f5383412bea326d6f3d231da11cb  files
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f  delta5
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. delta4 сравнивает R4 и исходный R5. delta5 сравнивает R5 и кандидат. Для ancestry.txt сохраните три строки в порядке mobile, hidden, archive. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

## B. Входы и подготовка VM

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar delta delta4 delta5 names input/
copy_input() {
    local src=$1 name=$2 digest=$3
    [[ "$src" = /* && -f "$src" && ! -L "$src" ]]
    printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -
    install -m 0400 -- "$src" "input/$name"
}
copy_input "${XGW_BASELINE_ARCHIVE:?}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_R5_ARCHIVE:?}" candidate.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:?}" candidate.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
copy_input "${XGW_R4_ARCHIVE:?}" reference.tar.gz d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
copy_input "${XGW_R4_SIDECAR:?}" reference.sha256 cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599
if [[ -n ${PRIOR_DASHBOARD:-} ]]; then
    copy_input "$PRIOR_DASHBOARD" prior-DASHBOARD.xml a8b9a22b87976664fd38b5d17e8e307365c028a27e6499a7b38a4d44027a689a
fi
if [[ -n ${PRIOR_X11:-} ]]; then
    copy_input "$PRIOR_X11" prior-X11.xml 2bba05542bd91853f47ed3ad3dac8e6b2253d89392a0d7c9431a44e54ba49b8e
fi
if [[ -n ${PRIOR_PANEL_STATE:-} ]]; then
    copy_input "$PRIOR_PANEL_STATE" prior-PANEL_STATE.xml 6d2536f847db240edc72738cf6a778389681d2b11d6ce693236e515d7fb5726f
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
entries=$(wc -l <input/sources.sha256)
(( entries >= 11 && entries <= 14 ))
printf 'INPUTS=%s MANIFEST=1 TOTAL=%s\n' "$entries" "$((entries + 1))"
sha256sum input/sources.sha256
~~~

Используйте сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, без установки пакетов. Зафиксируйте UTC и SHA-256 образа до и после. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Обязательны одиннадцать файлов. При наличии добавьте DASHBOARD.xml, X11.xml и PANEL_STATE.xml из отчёта `cdeea4970c7f9ce50935acd301249f964c01f265`. В sources.sha256 должно быть 11–14 строк. При наличии всех трёх XML это 14 строк и 15 файлов вместе со списком. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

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
pin=$(mktemp -d /var/tmp/xgw-subscription-panel-archive.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-panel-archive-2026-12-31-a403ef1c"
mkdir -m 700 "$out" "$pin"/{candidate,parent,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/parent"
cd "$pin/candidate"
printf '%s  %s\n' 4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965 "$pin/parent/tests/test_subscription_pipeline.py" | sha256sum --strict -c -
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2233002
test "$(stat -c %s "$pin/input/reference.tar.gz")" = 2232428
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 | cmp - "$pin/input/candidate.sha256"
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee | cmp - "$pin/input/reference.sha256"
printf '%s  %s\n' fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b tests/test_vpn_ui_dashboard.py | sha256sum --strict -c -
printf '%s  %s\n' 4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965 tests/test_subscription_pipeline.py | sha256sum --strict -c -
cmp "$pin/parent/tests/test_vpn_ui_dashboard.py" tests/test_vpn_ui_dashboard.py
grep -Fq 'def test_hidden_subscription_stays_out_of_old_inventory(' tests/test_subscription_pipeline.py
cmp "$pin/parent/tests/test_subscription_pipeline.py" tests/test_subscription_pipeline.py
printf '%s  %s\n' f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3 tests/test_panel.py | sha256sum --strict -c -
cmp "$pin/parent/tests/test_panel.py" tests/test_panel.py
printf '%s  %s\n' 5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62 docs/helpers/release_subscription_prefix.py | sha256sum --strict -c -
printf '%s  %s\n' a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd vpn_ui/xgw/sidebar.py | sha256sum --strict -c -
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/reference.tar.gz" --previous-sha256 d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --source "$pin/parent" vpn_ui/xgw/sidebar.py | tee "$pin/delta.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/delta.log"
bootstrap='
from pathlib import Path
import sys
sys.path.insert(0, sys.argv.pop(1))
from docs.helpers.release_subscription_prefix import prepare, run
from docs.helpers.install_code_readiness import manifest, PACKAGE
sys.path.pop(0)
'
setup="$bootstrap"'
prepare(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
'
driver="$bootstrap"'
raise SystemExit(run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[4:], panel_sha256=sys.argv[3]))
'
mkdir -m 700 "$pin/runtime"
printf '%s  %s\n' 2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d "$pin/parent/src/xgw/watch/panel.py" | sha256sum --strict -c -
printf '%s  %s\n' 2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d src/xgw/watch/panel.py | sha256sum --strict -c -
printf '%s  %s\n' 4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45 "$pin/parent/docs/helpers/release_subscription_prefix.py" | sha256sum --strict -c -
printf '%s  %s\n' 5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f "$pin/input/delta5" | sha256sum --strict -c -
stage_gui() {
    local label=$1
    shift
    timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home" \
        TMPDIR="$pin/contract-tmp" XDG_RUNTIME_DIR="$pin/runtime" \
        "$test_py" -I -B -c "$@" 2>&1 | tee "$pin/$label-stage.log"
    grep -Fx PREFIX=PASS "$pin/$label-stage.log"
    grep -Fx 'MANIFEST=MATCH FILES=636' "$pin/$label-stage.log"
    for file in test_vpn_ui_dashboard.py test_panel.py test_subscription_pipeline.py; do
        cmp "$pin/candidate/tests/$file" "$pin/$label/checks/tests/$file"
    done
}
stage_gui r5 "$setup" "$pin/candidate" "$pin/input/candidate.tar.gz" d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 "$pin/r5"
original="$pin/r5/unpacked/xgw"
printf '%s  %s\n' 957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956 "$original/src/xgw/watch/panel.py" | sha256sum --strict -c -
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2210773
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$pin/input/baseline.tar.gz" | sha256sum --strict -c -
mkdir -m 700 "$pin/repeat"
tar -xf "$pin/input/candidate.tar" -C "$pin/repeat"
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
for tree in candidate repeat; do
    (
        cd "$pin/$tree"
        printf '%s  %s\n' 84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508 docs/helpers/release_repack.py \
            0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26 packaging/build_release.py | sha256sum --strict -c -
        mkdir -m 700 "$pin/home-$tree" "$pin/tmp-$tree"
        env -i HOME="$pin/home-$tree" TMPDIR="$pin/tmp-$tree" LANG=C.UTF-8 PATH=/usr/bin:/bin \
            timeout -k 10s 5m /usr/bin/python3 -I -B docs/helpers/release_repack.py \
            --baseline "$pin/input/baseline.tar.gz" --output "$pin/build-$tree" >"$pin/repack-$tree.log" 2>&1
    )
    (cd "$pin/build-$tree" && sha256sum --strict -c "$file.sha256")
done
r6="$pin/build-candidate/$file"
repeat="$pin/build-repeat/$file"
cmp "$r6" "$repeat"
cmp "$r6.sha256" "$repeat.sha256"
r6_sum=$(sha256sum "$r6" | cut -d' ' -f1)
[[ $r6_sum =~ ^[0-9a-f]{64}$ && $r6_sum != d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 ]]
printf '%s  %s\n' "$r6_sum" "$file" | cmp - "$r6.sha256"
printf 'REPACK=PASS SHA256=%s BYTES=%s\n' "$r6_sum" "$(stat -c %s "$r6")"
cp "$r6.sha256" "$pin/r6.sha256"
cp "$repeat.sha256" "$pin/r6-repeat.sha256"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/candidate.tar.gz" --previous-sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --archive "$r6" --sha256 "$r6_sum" --source "$pin/candidate" src/xgw/watch/panel.py | tee "$pin/delta-r6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/delta-r6.log"
stage_gui updated "$setup" "$pin/candidate" "$r6" "$r6_sum" "$pin/updated"
source_tree="$pin/updated/unpacked/xgw"
check_delta="$bootstrap"'
previous, updated = map(Path, sys.argv[1:])
old, new = manifest(previous), manifest(updated)
assert old.keys() == new.keys() and len(old) == 636
panel = PACKAGE / "watch/panel.py"
assert {path for path in old if old[path] != new[path]} == {panel}
assert old[panel] == "957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956"
assert new[panel] == "2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d"
print("DELTA_R5=PASS FILES=636 CHANGED=1 PATH=watch/panel.py")
'
"$test_py" -I -B -c "$check_delta" "$pin/candidate" "$original" "$source_tree" | tee "$pin/manifest-delta.log"
check_prefix() {
    local label pkg source path part
    for label in r5 updated; do
        pkg="$pin/$label/prefix/opt/xgw/lib/xgw"
        source="$original"
        if [[ $label == updated ]]; then source="$source_tree"; fi
        for path in model.py watch/panel.py gui/listing.py gui/pages.py watch/status.py; do
            cmp "$pkg/$path" "$source/src/xgw/$path"
        done
        for part in backend catalog overview sidebar; do
            cmp "$pkg/_desktop/vpn_ui/xgw/$part.py" "$source/vpn_ui/xgw/$part.py"
        done
        (
            cd "$pkg"
            sha256sum model.py watch/panel.py gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
        ) >"$pin/$label-modules-${1:?}.sha256"
        printf '%s  %s\n' a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd "$pkg/_desktop/vpn_ui/xgw/sidebar.py" | sha256sum --strict -c -
    done
    printf '%s  %s\n' d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534 "$pin/r5-modules-$1.sha256" | sha256sum --strict -c -
    printf '%s  %s\n' 8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56 "$pin/updated-modules-$1.sha256" | sha256sum --strict -c -
}
check_prefix before
run_suite() (
    phase=$1 tree=$2 platform=$3
    shift 3
    panel_hash=2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d
    if [[ $phase == CONTROL ]]; then panel_hash=957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956; fi
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    mkdir -m 700 "$pin/contract-home/$phase" "$pin/runtime/$phase" "$pin/contract-tmp/$phase" || return 2
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home/$phase" \
        XDG_RUNTIME_DIR="$pin/runtime/$phase" TMPDIR="$pin/contract-tmp/$phase" \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${launcher[@]}" "$test_py" -I -B -c "$driver" "$pin/candidate" "$tree" \
        "$pin/$phase.xml" "$panel_hash" -o junit_family=xunit1 "$@" 2>&1 | tee "$pin/$phase.log"
)
record() {
    local rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$pin/steps.log"
    grep -Fx IMPORTS=PREFIX "$pin/$1.log"
}
pipeline=tests/test_subscription_pipeline.py
dashboard=tests/test_vpn_ui_dashboard.py
press="$dashboard::test_other_subscription_refresh_during_press"
popup="$dashboard::test_subscription_popup_refresh_during_choice"
switches=("$dashboard::test_other_subscription_switches_without_opening_popup"
          "$dashboard::test_other_subscription_tracks_identity_across_refresh"
          "$dashboard::test_other_subscription_fits_and_keeps_literal_name")
mix="$pipeline::test_panel_switch_keeps_both_subscriptions"
hidden="$pipeline::test_hidden_subscription_stays_out_of_old_inventory"
record CONTROL "$pin/r5" offscreen "$hidden"
record PANEL_STATE "$pin/updated" offscreen "$pipeline"
record DASHBOARD "$pin/updated" offscreen "$dashboard"
record X11 "$pin/updated" xcb "$pipeline" "$dashboard::test_subscription_input_reaches_second_catalog" \
    "${switches[@]}" "$press" "$popup"
check_prefix after
for label in r5 updated; do
    cmp "$pin/$label-modules-before.sha256" "$pin/$label-modules-after.sha256"
    for file in test_vpn_ui_dashboard.py test_panel.py test_subscription_pipeline.py; do
        cmp "tests/$file" "$pin/$label/checks/tests/$file"
    done
done
printf '%s  %s\n' 957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956 "$original/src/xgw/watch/panel.py" | sha256sum --strict -c -
cmp "$source_tree/src/xgw/watch/panel.py" src/xgw/watch/panel.py
for tree in candidate repeat; do
    (cd "$pin/build-$tree" && sha256sum --strict -c "$file.sha256")
done
cmp "$r6" "$repeat"
cmp "$r6.sha256" "$repeat.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

## D. Сверка результатов

~~~bash
set -euo pipefail
cd "$pin/candidate"
gate_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' 2>&1 | tee "$pin/contract-check.log" || gate_rc=$?
from pathlib import Path
import json
import xml.etree.ElementTree as ET
import sys
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
expected_rc = {"CONTROL": 1, "PANEL_STATE": 0, "DASHBOARD": 0, "X11": 0}
steps = (pin / "steps.log").read_text().splitlines()
print("STEPS", steps)
assert steps == [f"{key} RC={value}" for key, value in expected_rc.items()], steps
cases = {key: read(pin / f"{key}.xml", Path.cwd()) for key in expected_rc}
for phase, rows in cases.items():
    exceptions = {key: row["outcome"] for key, row in rows.items() if row["outcome"] != "passed"}
    print(phase, "TOTAL", len(rows), "NON_PASS", exceptions)
for phase, count in (("CONTROL", 8), ("PANEL_STATE", 38), ("DASHBOARD", 136), ("X11", 68)):
    rows = cases[phase]
    assert len(rows) == count
    if phase != "CONTROL":
        assert all(v["outcome"] == "passed" for v in rows.values())
    lines = (pin / f"{phase}.log").read_text().splitlines()
    assert "IMPORTS=PREFIX" in lines
    expected_hash = "957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956" if phase == "CONTROL" else "2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d"
    assert [line for line in lines if line.startswith("PANEL=PREFIX ")] == [
        f"PANEL=PREFIX SHA256={expected_hash}"
    ] * 2
print("PANEL_IMPORT=PASS PHASES=4 CHECKS=8")
assert all("_click_second_subscription" not in (pin / f"{key}.log").read_text()
           for key in ("PANEL_STATE", "X11"))
assert sum("test_panel_state_reaches_second_subscription[" in name
           for name in cases["PANEL_STATE"]) == 8
assert sum("test_second_subscription_survives_filter_and_refresh[" in name
           for name in cases["PANEL_STATE"]) == 4
press = {name for name in cases["DASHBOARD"] if
         "test_vpn_ui_dashboard::test_other_subscription_refresh_during_press[" in name}
expected = {f"{refresh}-{method}" for refresh in
            ("details", "reorder", "replacement", "hidden", "third", "manual")
            for method in ("mouse", "keyboard")}
assert len(press) == 12 and {key.rsplit("[", 1)[-1][:-1] for key in press} == expected

popup = {name for name in cases["DASHBOARD"] if
         "test_vpn_ui_dashboard::test_subscription_popup_refresh_during_choice[" in name}
expected_popup = {f"{refresh}-{method}" for refresh in
                  ("details", "reorder", "replacement", "hidden")
                  for method in ("mouse", "keyboard")}
assert len(popup) == 8 and {key.rsplit("[", 1)[-1][:-1] for key in popup} == expected_popup
assert popup.isdisjoint(press)
assert popup <= cases["X11"].keys()
traces = {}
for phase in ("DASHBOARD", "X11"):
    records = {}
    for case in ET.parse(pin / f"{phase}.xml").iter("testcase"):
        key = case.get("classname") + "::" + case.get("name")
        if key not in popup:
            continue
        props = {}
        for prop in case.findall("./properties/property"):
            name = prop.get("name")
            if name in {"popup_choice", "popup_retry"}:
                assert name not in props
                props[name] = json.loads(prop.get("value"))
        records[key] = props
    assert records.keys() == popup
    traces[phase] = records
    retries = 0
    for key, props in sorted(records.items()):
        scenario = key.rsplit("[", 1)[-1].split("-")[0]
        first = props["popup_choice"]
        assert first["row"] == first["index"] and first["filter"] == 1
        assert type(first["visible"]) is bool
        if first["activated"]:
            assert scenario in {"details", "reorder"}
            assert first["activated"] == ["sub:backup"] and first["source"] == "sub:backup"
            assert first["search"] == "" and not first["visible"]
            assert props.keys() == {"popup_choice"}
        else:
            assert scenario in {"reorder", "replacement", "hidden"}
            assert first["activated"] == [] and first["source"] == "sub:primary"
            assert first["search"] == "NL"
            assert props.keys() == {"popup_choice", "popup_retry"}
            retry = props["popup_retry"]
            target = "sub:new" if scenario == "replacement" else "sub:backup"
            assert retry["activated"] == [target] and retry["source"] == target
            assert retry["search"] == "" and retry["visible"] is False
            assert retry["row"] == retry["index"] and retry["filter"] == 1
            assert retry["index"] == (0 if scenario == "reorder" else 1)
            retries += 1
        print(phase, key, json.dumps(props, sort_keys=True))
    assert retries == 6
    print(f"RETRY=PASS PHASE={phase} CHOICES=8 CANCELLED={retries} REPEATED={retries}")
assert cases["PANEL_STATE"].keys().isdisjoint(cases["DASHBOARD"])
assert cases["PANEL_STATE"].keys() <= cases["X11"].keys()
assert press <= cases["X11"].keys()
assert cases["X11"].keys() <= cases["DASHBOARD"].keys() | cases["PANEL_STATE"].keys()
assert len(cases["X11"].keys() - cases["PANEL_STATE"].keys() - press - popup) == 10
mix = {key for key in cases["PANEL_STATE"] if
       "test_subscription_pipeline::test_panel_switch_keeps_both_subscriptions[" in key}
assert len(mix) == 18
hidden = {key for key in cases["PANEL_STATE"] if
          "test_subscription_pipeline::test_hidden_subscription_stays_out_of_old_inventory[" in key}
assert len(hidden) == 8 and cases["CONTROL"].keys() == hidden
assert hidden <= cases["X11"].keys()
assert hidden.isdisjoint(mix)
assert {key.rsplit("[", 1)[-1][:-1] for key in hidden} == {
    f"{kind}-{scope}" for kind in ("live", "mobile", "withdrawn", "shared")
    for scope in ("complete", "partial")
}
assert sum(row["outcome"] == "failure" for row in cases["CONTROL"].values()) == 7

def hidden_trace(phase):
    observed = {}
    for case in ET.parse(pin / f"{phase}.xml").iter("testcase"):
        key = case.get("classname") + "::" + case.get("name")
        if key not in hidden:
            continue
        props = {}
        for prop in case.findall("./properties/property"):
            name = prop.get("name")
            if name in {"hidden_inventory", "hidden_transition"}:
                assert name not in props
                props[name] = json.loads(prop.get("value"))
        assert key not in observed
        observed[key] = props
        kind, scope = key.rsplit("[", 1)[-1][:-1].split("-")
        ordinary = kind == "live" or (kind == "withdrawn" and scope == "partial")
        mobile = kind in ("mobile", "shared")
        control = phase == "CONTROL"
        leaked = control and (ordinary or mobile)
        assert cases[phase][key]["outcome"] == ("failure" if leaked else "passed")
        assert props["hidden_inventory"] == {
            "backup_rows": int(control and ordinary), "mobile_refs": int(control and mobile),
            "in_picker": control and ordinary, "selected": control and ordinary,
        }
        if leaked:
            assert props.keys() == {"hidden_inventory"}
            failure = case.find("failure")
            message = failure.get("message", "") + "".join(failure.itertext())
            assert ("hidden[\"servers\"]" if ordinary else "hidden[\"mobile_servers\"]") in message
        else:
            assert props.keys() == {"hidden_inventory", "hidden_transition"}
            assert props["hidden_transition"] == {
                "hidden_sources": 1, "hidden_mobile": int(kind == "shared"),
                "restored_sources": 2, "restored_mobile": int(mobile),
                "restored_visible": int(ordinary),
            }
        print(phase, kind, scope, json.dumps(props, sort_keys=True))
    assert observed.keys() == hidden
    return observed

hidden_trace("CONTROL")
assert hidden_trace("PANEL_STATE") == hidden_trace("X11")
print("HIDDEN=PASS CONTROL=7/1 FIXED=8 X11=8")
expected = {f"{mobile}-{reply}-{method}" for mobile in (0, 110, 125)
            for reply in ("live", "mobile", "withdrawn") for method in ("mouse", "keyboard")}
assert {key.rsplit("[", 1)[-1][:-1] for key in mix} == expected

def panel_trace(phase):
    observed = {}
    for case in ET.parse(pin / f"{phase}.xml").iter("testcase"):
        key = case.get("classname") + "::" + case.get("name")
        if key not in mix:
            continue
        values = [json.loads(prop.get("value")) for prop in case.findall("./properties/property")
                  if prop.get("name") == "panel_switch"]
        assert len(values) == 1 and key not in observed
        count, reply, method = key.rsplit("[", 1)[-1][:-1].split("-")
        normal, live = 125 - int(count), int(reply == "live")
        first = min(normal, 15)
        assert values[0] == {
            "vpn": [normal, live], "mobile": int(count) + int(reply == "mobile"),
            "visible": [first, live, 1 - live, first], "changes": [1, 0], "source": "sub:main",
        }
        observed[key] = values[0]
        print(phase, count, reply, method, json.dumps(values[0], sort_keys=True))
    assert observed.keys() == mix
    return observed

assert panel_trace("PANEL_STATE") == panel_trace("X11")
print("PANEL_SWITCH=PASS CASES=18 PER_BACKEND=18")
for name, count in (("DASHBOARD", 136), ("X11", 68), ("PANEL_STATE", 38)):
    prior = pin / "input" / f"prior-{name}.xml"
    if not prior.is_file():
        print(f"PRIOR_{name}=NOT_AVAILABLE")
        continue
    old = read(prior, Path.cwd())
    assert len(old) == count and all(v["outcome"] == "passed" for v in old.values())
    assert old.keys() == cases[name].keys()
    if name != "DASHBOARD":
        def inventory_traces(xml):
            records = {}
            for case in ET.parse(xml).iter("testcase"):
                key = case.get("classname") + "::" + case.get("name")
                if key in mix or key in hidden:
                    records[key] = {prop.get("name"): json.loads(prop.get("value"))
                                    for prop in case.findall("./properties/property")
                                    if prop.get("name") in {"panel_switch", "hidden_inventory", "hidden_transition"}}
            assert records.keys() == mix | hidden
            return records

        assert inventory_traces(prior) == inventory_traces(pin / f"{name}.xml")
    if name != "PANEL_STATE":
        previous = {}
        for case in ET.parse(prior).iter("testcase"):
            key = case.get("classname") + "::" + case.get("name")
            if key in popup:
                previous[key] = {prop.get("name"): json.loads(prop.get("value"))
                                 for prop in case.findall("./properties/property")
                                 if prop.get("name") in {"popup_choice", "popup_retry"}}
        assert previous == traces[name]
    print(f"PRIOR_{name}=PASS {count}/{count}")
print("PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12")
print("POPUP=PASS MOUSE=4 KEYBOARD=4 X11=8")
print("CONTRACT=PASS DASHBOARD=136 PANEL_STATE=38 X11=68 UNIQUE=174")
PY
for name in environment.txt delta.log delta-r6.log repack-candidate.log repack-repeat.log r6.sha256 r6-repeat.sha256 \
    manifest-delta.log r5-stage.log updated-stage.log steps.log contract-check.log \
    r5-modules-before.sha256 r5-modules-after.sha256 updated-modules-before.sha256 updated-modules-after.sha256 \
    {CONTROL,PANEL_STATE,DASHBOARD,X11}.{xml,log}; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
test "$(wc -l <"$out/SHA256SUMS")" = 24
sha256sum "$out/SHA256SUMS"
exit "$gate_rc"
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Проверьте неизменность образа после остановки. Не публикуйте приватные файлы.

## E. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-panel-archive-2026-12-31-a403ef1c.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, dashboard_py_sha256, panel_py_sha256 для tests/test_panel.py, pipeline_sha256, parent_pipeline_sha256, driver_sha256, parent_driver_sha256, exporter_sha256, delta_sha256, delta4_sha256, delta5_sha256 и names_sha256. Для src/xgw/watch/panel.py используйте parent_watch_panel_sha256 и watch_panel_sha256, оба совпадают с исправленным файлом. Для R5 укажите r5_watch_panel_sha256. Укажите repack_sha256, build_release_sha256, baseline_sha256, r6_archive_sha256, r6_sidecar_sha256, repeat_archive_sha256, repeat_sidecar_sha256, r6_archive_bytes, repeat_archive_bytes. Сохраните оба архива и sidecar локально для следующей проверки. Укажите prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 для предыдущей проверки скрытых подписок. Привяжите к ней prior_dashboard_sha256, prior_x11_sha256 и prior_panel_state_sha256 при наличии соответствующих XML. Для R2 укажите r2_sha256 `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` по прежнему отчёту. Укажите r4_archive_sha256, r4_sidecar_sha256, r5_archive_sha256, r5_sidecar_sha256, upgrade_sidebar_sha256.

Приведите строки ancestry.txt, хеши образа до и после, окружения, каждого входа, sources.sha256, 24 выходов и SHA256SUMS. Укажите число строк списка источников и число входов со списком. При отсутствии предыдущих XML отметьте NOT_AVAILABLE для соответствующих сравнений. Для каждой фазы сообщите результат, RC, локальные поправки команд и первое отклонение. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, REPACK, DELTA_R4, DELTA_R6, DELTA_R5, PREFIX, PANEL_IMPORT, CONTROL, PANEL_STATE, DASHBOARD, X11, HIDDEN, PRESS, POPUP, RETRY, PANEL_SWITCH, PRIOR_DASHBOARD, PRIOR_X11, PRIOR_PANEL_STATE, CONTRACT, SHUTDOWN и OVERALL. Для REPACK укажите совпадение обеих сборок по байтам и хешам. Для DELTA_R4 и DELTA_R6 укажите по 766 элементов и одно изменение, соответственно sidebar.py и panel.py. Для PANEL_IMPORT укажите два отпечатка импортированного модуля для каждой из четырёх фаз. Для CONTROL укажите число и причины отказов, успешный ключ и соответствие ключей. Для двух временных деревьев укажите SHA-256 списков девяти модулей до и после. Сверьте 636 файлов в каждом префиксе и единственное различие watch/panel.py.

В JSON передайте значения hidden_inventory по каждому ключу отдельно для CONTROL, PANEL_STATE и X11. Для каждого успешного случая приложите hidden_transition. Укажите, когда старая строка отображалась в Qt и когда оставалась только ссылка в мобильной группе. Сверьте восемь пар значений на исправленном варианте и 18 пар panel_switch. Сравните ключи и свойства с предыдущими XML по 38 PANEL_STATE, 136 DASHBOARD и 68 X11. В CONTROL на R5 ожидаются семь отказов и один успешный случай withdrawn-complete. На R6 после скрытия обе группы должны исключать скрытый источник. Общий мобильный сервер должен остаться заблокированным. Проверьте возврат обеих подписок без правки каталога. Укажите число уникальных случаев, отсутствие POST, результаты сравнения popup_choice и popup_retry в обоих режимах. Берите данные из гостевого JUnit. Не распространяйте выводы по тестовым каталогам на рабочий шлюз.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
